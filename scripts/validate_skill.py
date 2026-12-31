#!/usr/bin/env python3
"""Validate the IN-THIS-TOWN-MASTER-SKILL package with the Python standard library only.

Checks:
  * SKILL.md frontmatter: allowed keys, name rules, directory name, description / compatibility limits
  * required package files
  * JSON files parse; Python files compile
  * relative Markdown links resolve to real files
  * secret-like strings are absent
  * SKILL.md body size guideline (warning only)

Usage:
  python scripts/validate_skill.py [--root DIR] [--strict-dir] [--json]

Exit code 0 when there are no errors (warnings allowed), 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ALLOWED_TOP_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SECRET_PATTERNS = [
    ("forgui_token", re.compile(r"fgmcp_[A-Za-z0-9]{8,}")),
    ("openai_like_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("github_token", re.compile(r"\bghp_[A-Za-z0-9]{20,}")),
    ("aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer_token", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}")),
    (
        "quoted_secret_assignment",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|access[_-]?token|auth[_-]?token|password)\b\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"
        ),
    ),
]

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    # --- core docs (v1.0.0, updated for v2.0.0)
    "docs/RESEARCH.md",
    "docs/ARCHITECTURE.md",
    "docs/CHARACTER-PIPELINE.md",
    "docs/STYLE-PROFILES.md",
    "docs/QA-GUIDE.md",
    "docs/INSTALLATION.md",
    "docs/COMPATIBILITY.md",
    "docs/CHANGELOG.md",
    "docs/REFERENCES.md",
    # --- v2.0.0 engineering, workflow and evidence reports
    "docs/STATUS.md",
    "docs/REPAIR-BASELINE.md",
    "docs/DEPENDENCY-INSTALLATION-REPORT.md",
    "docs/AGENT-REACH-WORKFLOW.md",
    "docs/PROTAGONIST-ONBOARDING.md",
    "docs/SCULTA-WORKFLOW.md",
    "docs/CHARACTER-VALIDATION.md",
    "docs/BLOCKBENCH-WORKFLOW.md",
    "docs/ROBLOX-COMPATIBILITY.md",
    "docs/FIVE-STYLE-VALIDATION.md",
    "docs/EP01-QA-REPORT.md",
    "docs/HARDWARE-BENCHMARK.md",
    "docs/PORTABLE-INSTALLATION.md",
    "docs/FINAL-ENGINEERING-REPORT.md",
    # --- templates
    "templates/style-profile-template.json",
    "templates/character-spec-template.json",
    "templates/character-profile-template.json",
    "templates/qa-checklist.md",
    # --- scripts
    "scripts/validate_skill.py",
    "scripts/install_skill.py",
    "scripts/doctor.py",
    "scripts/check_glb.py",
    "scripts/ittown_env.py",
    "scripts/sculta_character.py",
    "scripts/validate_character.py",
    "scripts/onboard_protagonist.py",
    "scripts/blockbench_prop.py",
    "scripts/benchmark.py",
    "scripts/integration_test.py",
    # --- validated non-canon example character
    "characters/doctor.sculta",
    "characters/doctor.glb",
    "characters/doctor_front.png",
    "characters/doctor_iso.png",
]

TEXT_SUFFIXES = {".md", ".py", ".json", ".txt", ".sculta", ".luau", ".yaml", ".yml", ".toml", ".cfg", ".ini"}
SKIP_DIRS = {"__pycache__", ".git", ".venv", "node_modules"}
SKIP_FILES = {"doctor.glb", "doctor_front.png", "doctor_iso.png"}


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        if value[0] == '"':
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                pass
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    """Return (frontmatter, body, errors). Supports top-level scalars and one nested metadata map."""
    errors: list[str] = []
    text = text.lstrip("\ufeff")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["SKILL.md must start with a YAML frontmatter block delimited by ---"]
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text, ["SKILL.md frontmatter has no closing ---"]
    fm: dict = {}
    current_nested: str | None = None
    for ln in lines[1:end]:
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ln.startswith((" ", "\t")):
            if current_nested is None:
                errors.append(f"frontmatter: unexpected indented line: {ln!r}")
                continue
            m = re.match(r"^\s+([A-Za-z0-9_.-]+):\s*(.*)$", ln)
            if not m:
                errors.append(f"frontmatter: cannot parse nested line: {ln!r}")
                continue
            fm.setdefault(current_nested, {})[m.group(1)] = _unquote(m.group(2))
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", ln)
        if not m:
            errors.append(f"frontmatter: cannot parse line: {ln!r}")
            current_nested = None
            continue
        key, val = m.group(1), m.group(2)
        if val.strip() == "":
            fm[key] = {}
            current_nested = key
        else:
            fm[key] = _unquote(val)
            current_nested = None
    body = "\n".join(lines[end + 1 :])
    return fm, body, errors


def _iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


def _check_secrets(root: Path, errors: list[str]) -> int:
    scanned = 0
    for p in _iter_files(root):
        if p.suffix.lower() not in TEXT_SUFFIXES or p.name in SKIP_FILES:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        for i, line in enumerate(txt.splitlines(), 1):
            for label, rx in SECRET_PATTERNS:
                if rx.search(line):
                    errors.append(f"secret-like content ({label}) in {p.relative_to(root)}:{i}")
    return scanned


def _strip_code_fences(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return "\n".join(out)


def _check_links(root: Path, errors: list[str]) -> int:
    checked = 0
    for p in _iter_files(root):
        if p.suffix.lower() != ".md" or p.name in SKIP_FILES:
            continue
        text = _strip_code_fences(p.read_text(encoding="utf-8"))
        for m in LINK_RE.finditer(text):
            target = m.group(2).strip().strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (p.parent / path_part).resolve()
            checked += 1
            if not resolved.exists():
                errors.append(f"broken relative link in {p.relative_to(root)}: ({target})")
    return checked


def validate_package(root: Path, strict_dir: bool = False) -> dict:
    root = Path(root).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"root": str(root), "name": None, "frontmatter": {}, "counts": {}}

    if not root.is_dir():
        return {"ok": False, "errors": [f"package root is not a directory: {root}"], "warnings": [], "info": info}

    # --- required files -------------------------------------------------
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"missing required file: {rel}")

    # --- SKILL.md -------------------------------------------------------
    skill_path = root / "SKILL.md"
    if skill_path.is_file():
        try:
            text = skill_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"SKILL.md is not valid UTF-8: {exc}")
            text = ""
        fm, body, fm_errors = parse_frontmatter(text)
        errors.extend(f"SKILL.md {e}" for e in fm_errors)
        info["frontmatter"] = fm
        info["counts"]["frontmatter_keys"] = len(fm)

        unknown = sorted(set(fm) - ALLOWED_TOP_KEYS)
        if unknown:
            errors.append(f"frontmatter has keys outside the Agent Skills schema: {unknown}")

        name = fm.get("name")
        info["name"] = name if isinstance(name, str) else None
        if not isinstance(name, str) or not name:
            errors.append("frontmatter.name is required and must be a string")
        else:
            if len(name) > 64:
                errors.append(f"frontmatter.name is {len(name)} chars (max 64)")
            if not NAME_RE.match(name):
                errors.append("frontmatter.name must be lowercase letters/digits/hyphens, no leading/trailing/double hyphens")
            if root.name == name:
                pass
            elif root.name.lower() == name.lower():
                msg = (
                    f"directory case differs from skill name: folder is '{root.name}', skill name is '{name}' "
                    "(portable ZIP folder). Install into a directory named exactly the lowercase skill name."
                )
                if strict_dir:
                    errors.append(msg + " [strict-dir]")
                else:
                    warnings.append(msg)
            else:
                errors.append(
                    f"directory name '{root.name}' must equal frontmatter.name '{name}' "
                    "(case-insensitive match is accepted only for the portable ZIP folder)"
                )

        desc = fm.get("description")
        if not isinstance(desc, str) or not desc.strip():
            errors.append("frontmatter.description is required and must be a non-empty string")
        else:
            info["description_chars"] = len(desc)
            if len(desc) > 1024:
                errors.append(f"frontmatter.description is {len(desc)} chars (max 1024)")
            if len(desc) < 40:
                warnings.append("frontmatter.description is very short; activation quality may suffer")

        compat = fm.get("compatibility")
        if compat is not None:
            if not isinstance(compat, str):
                errors.append("frontmatter.compatibility must be a string when present")
            elif len(compat) > 500:
                errors.append(f"frontmatter.compatibility is {len(compat)} chars (max 500)")

        if "license" in fm and not isinstance(fm["license"], str):
            errors.append("frontmatter.license must be a string when present")
        if "metadata" in fm and not isinstance(fm["metadata"], dict):
            errors.append("frontmatter.metadata must be a mapping when present")
        if "allowed-tools" in fm and not isinstance(fm["allowed-tools"], (str, list)):
            errors.append("frontmatter.allowed-tools must be a string or list when present")

        body_chars = len(body)
        info["counts"]["skill_md_body_chars"] = body_chars
        info["counts"]["skill_md_body_lines"] = len(body.splitlines())
        if body_chars > 32000:
            warnings.append(f"SKILL.md body is {body_chars} chars; keep detail in docs/ (progressive disclosure)")
        if "TODO" in body or "TBD" in body:
            warnings.append("SKILL.md still contains TODO/TBD markers")

    # --- JSON files -----------------------------------------------------
    json_checked = 0
    for p in _iter_files(root):
        if p.suffix.lower() == ".json":
            json_checked += 1
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"invalid JSON in {p.relative_to(root)}: {exc}")
    info["counts"]["json_files"] = json_checked

    # --- Python files compile ------------------------------------------
    py_checked = 0
    for p in _iter_files(root):
        if p.suffix.lower() == ".py":
            py_checked += 1
            try:
                compile(p.read_text(encoding="utf-8"), str(p), "exec")
            except SyntaxError as exc:
                errors.append(f"Python syntax error in {p.relative_to(root)}:{exc.lineno}: {exc.msg}")
    info["counts"]["python_files"] = py_checked

    # --- links and secrets ---------------------------------------------
    info["counts"]["relative_links_checked"] = _check_links(root, errors)
    info["counts"]["text_files_secret_scanned"] = _check_secrets(root, errors)

    # --- file inventory -------------------------------------------------
    files = [p for p in _iter_files(root)]
    info["counts"]["files_total"] = len(files)
    info["counts"]["bytes_total"] = sum(p.stat().st_size for p in files)

    return {"ok": not errors, "errors": errors, "warnings": warnings, "info": info}


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Validate the IN-THIS-TOWN-MASTER-SKILL package")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--strict-dir", action="store_true", help="require exact case match between folder and skill name")
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = ap.parse_args()

    result = validate_package(args.root, strict_dir=args.strict_dir)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        info = result["info"]
        print(f"Package root : {info['root']}")
        print(f"Skill name   : {info['name']}")
        fm = info.get("frontmatter", {})
        if fm:
            print(f"Description  : {info.get('description_chars', 0)} chars | compatibility {len(fm.get('compatibility', '') or '')} chars")
        c = info.get("counts", {})
        if c:
            print(
                "Inventory    : {files_total} files, {bytes_total} bytes | SKILL.md body {skill_md_body_chars} chars/{skill_md_body_lines} lines".format(
                    **{**c, "skill_md_body_chars": c.get("skill_md_body_chars", 0), "skill_md_body_lines": c.get("skill_md_body_lines", 0)}
                )
            )
            print(
                f"Checked      : {c.get('json_files', 0)} JSON, {c.get('python_files', 0)} Python, "
                f"{c.get('relative_links_checked', 0)} relative links, {c.get('text_files_secret_scanned', 0)} text files for secrets"
            )
        for w in result["warnings"]:
            print(f"WARN  {w}")
        for e in result["errors"]:
            print(f"FAIL  {e}")
        print("RESULT: PASS" if result["ok"] else "RESULT: FAIL")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
