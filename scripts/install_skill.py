#!/usr/bin/env python3
"""Safely install the IN-THIS-TOWN-MASTER-SKILL package into an Agent Skills directory.

Behaviour:
  * validates the package first (scripts/validate_skill.py)
  * installs under the exact lowercase frontmatter `name` (empties the ZIP's uppercase folder difference)
  * NEVER overwrites an existing skill unless --replace is passed explicitly
  * with --replace, moves the existing skill OUT of the scanned skills directory into a sibling
    <skills-dir>-backups/<name>.backup-<timestamp> folder (never deleted, never discovered as a second skill)
  * stages the copy outside the scanned skills directory, renames it into place atomically
  * verifies the installed copy with strict directory-name validation and a file hash manifest

Examples:
  python scripts/install_skill.py --package . --skills-dir "D:\\Apps\\OpenCode\\config\\skills"
  python scripts/install_skill.py --package . --skills-dir D:\\temp\\skills-test --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".git", ".DS_Store", "Thumbs.db")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _files(root: Path) -> list[Path]:
    return sorted(
        p
        for p in root.rglob("*")
        if p.is_file() and not any(part in {"__pycache__", ".git"} for part in p.relative_to(root).parts)
    )


def manifest(root: Path) -> tuple[str, int, int]:
    """Return (digest, file_count, total_bytes) for the deterministic content manifest."""
    h = hashlib.sha256()
    count = 0
    total = 0
    for p in _files(root):
        rel = p.relative_to(root).as_posix()
        size = p.stat().st_size
        h.update(f"{rel}\0{size}\0{_sha256(p)}\n".encode("utf-8"))
        count += 1
        total += size
    return h.hexdigest(), count, total


def _run_validator(script: Path, root: Path, strict: bool) -> tuple[int, str]:
    cmd = [sys.executable, str(script), "--root", str(root)]
    if strict:
        cmd.append("--strict-dir")
    cmd.append("--json")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def _skill_name(validator_out: str) -> str | None:
    try:
        return json.loads(validator_out).get("info", {}).get("name")
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    default_skills = os.environ.get("OPENCODE_SKILLS_DIR") or str(Path.home() / ".config" / "opencode" / "skills")
    ap = argparse.ArgumentParser(description="Install the IN-THIS-TOWN-MASTER-SKILL package safely")
    ap.add_argument("--package", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--skills-dir", type=Path, default=Path(default_skills), help="target skills directory (default: OPENCODE_SKILLS_DIR or ~/.config/opencode/skills)")
    ap.add_argument("--replace", action="store_true", help="move the existing skill to a sibling <skills-dir>-backups folder and replace it (only with owner consent)")
    ap.add_argument("--dry-run", action="store_true", help="validate and report what would happen without writing anything")
    args = ap.parse_args()

    package = args.package.resolve()
    skills_dir = args.skills_dir.expanduser().resolve()
    validator = package / "scripts" / "validate_skill.py"
    if not validator.is_file():
        print(f"FAIL  validator not found: {validator}")
        return 1

    # 1) validate source package (case-insensitive folder match accepted for the portable ZIP folder)
    rc, out = _run_validator(validator, package, strict=False)
    if rc != 0:
        print("FAIL  package validation failed; nothing installed")
        print(out.strip())
        return 1
    name = _skill_name(out)
    if not name:
        print("FAIL  could not read skill name from validator output")
        print(out.strip())
        return 1
    if not (package.name == name or package.name.lower() == name.lower()):
        print(f"FAIL  package folder '{package.name}' does not match skill name '{name}' (case-insensitive folder match required)")
        return 1

    target = skills_dir / name
    src_digest, src_count, src_bytes = manifest(package)
    print(f"Package      : {package}")
    print(f"Skill name   : {name}")
    print(f"Target       : {target}")
    print(f"Source hash  : {src_digest[:16]}… ({src_count} files, {src_bytes} bytes)")

    # Backups and staging live OUTSIDE the scanned skills directory (sibling folder),
    # so a backup can never be discovered as a second skill and a half-copied skill is never visible.
    backup_root = skills_dir.parent / f"{skills_dir.name}-backups"

    if args.dry_run:
        state = f"EXISTS — would refuse without --replace; with --replace the old copy would move to {backup_root}" if target.exists() else "available"
        print(f"Dry run      : target {state}; no files written")
        return 0

    if target.exists() and not args.replace:
        print("REFUSED      : target already exists and --replace was not given. No files changed.")
        print("               Ask the owner before replacing; re-run with --replace to keep a timestamped backup.")
        return 2

    # 2) prepare skills dir, staging copy and backup root (sibling of skills_dir, same volume)
    skills_dir.mkdir(parents=True, exist_ok=True)
    backup_root.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    staging = backup_root / f".{name}.installing-{os.getpid()}-{stamp}"
    backup: Path | None = None
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(package, staging, ignore=IGNORE)

    target_is_ours = False
    try:
        if target.exists():
            backup = backup_root / f"{name}.backup-{stamp}"
            n = 1
            while backup.exists():
                backup = backup_root / f"{name}.backup-{stamp}-{n}"
                n += 1
            target.rename(backup)
            print(f"Backup       : existing skill moved out of the skills dir to {backup}")

        staging.rename(target)
        target_is_ours = True

        # 3) verify installed copy strictly (directory case must equal skill name)
        rc2, out2 = _run_validator(target / "scripts" / "validate_skill.py", target, strict=True)
        if rc2 != 0:
            raise RuntimeError("strict validation of installed copy failed:\n" + out2.strip())

        dst_digest, dst_count, dst_bytes = manifest(target)
        if (dst_digest, dst_count, dst_bytes) != (src_digest, src_count, src_bytes):
            raise RuntimeError("installed file manifest differs from source package")

        print(f"Installed    : OK — {target}")
        print(f"Verified     : strict validator PASS | {dst_count} files, {dst_bytes} bytes | sha256 {dst_digest}")
        if backup:
            print(f"Previous copy kept at: {backup}")
            print(f"             (outside the scanned skills dir {skills_dir}; never discovered as a skill)")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL  install rolled back: {exc}")
        try:
            if target_is_ours and target.exists():
                shutil.rmtree(target)
            if staging.exists():
                shutil.rmtree(staging, ignore_errors=True)
            if backup is not None and backup.exists() and not target.exists():
                backup.rename(target)
                print("Restored     : previous skill put back in place")
        except Exception as cleanup_exc:  # noqa: BLE001
            print(f"WARN  rollback problem: {cleanup_exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
