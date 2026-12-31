#!/usr/bin/env python3
"""Owner-driven onboarding for the permanent protagonist identity lock.

The agent must NEVER invent the protagonist. This helper only records values
the owner explicitly supplies, registers owner-supplied references with
provenance, backs up the lock before every write, and tells the owner when the
lock is ready for the explicit approval command.

Commands:
  status                          show lock state and exactly what is missing
  set --field face.skin_tone=#DAB696 --field identity...   (or --from-json file.json)
  add-reference --path <file> --kind sketch|photo|screenshot|design_sheet|description|other
                --creator "<who made it>" [--source-url URL] [--license-note TEXT] [--notes TEXT]
  request-approval                check readiness; never approves by itself

Every command accepts --project (default: ittown_env resolution), --lock and --manifest.

The actual approval stays a separate, explicit owner action:
  python <project>/toolkit/protagonist.py approve --owner "<owner name>" --confirm
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ittown_env import project_root  # noqa: E402

IDENTITY_TOP_KEYS = [
    "display_name", "role", "age_read", "gender_presentation", "silhouette",
    "body_proportions", "face", "hair", "outfit", "voice", "personality_read",
    "do_not_change", "allowed_variations",
]
REFERENCE_KINDS = ["sketch", "photo", "screenshot", "design_sheet", "description", "other"]
# Convenience flags -> dotted paths inside lock["identity"]
FIELD_FLAGS = {
    "display_name": "display_name",
    "age_read": "age_read",
    "gender_presentation": "gender_presentation",
    "silhouette": "silhouette",
    "rig_type": "body_proportions.rig_type",
    "height_studs": "body_proportions.height_studs",
    "build": "body_proportions.build",
    "head_shape": "body_proportions.head_shape",
    "face_shape": "face.shape",
    "skin_tone": "face.skin_tone",
    "eye_shape": "face.eyes.shape",
    "eye_color": "face.eyes.color",
    "eye_lashes": "face.eyes.lashes",
    "eye_brows": "face.eyes.brows",
    "nose": "face.nose",
    "mouth": "face.mouth",
    "hair_style": "hair.style",
    "hair_color": "hair.color",
    "hair_length": "hair.length",
    "hair_texture": "hair.texture",
    "outfit_top": "outfit.top",
    "outfit_bottom": "outfit.bottom",
    "outfit_shoes": "outfit.shoes",
    "outfit_outerwear": "outfit.outerwear",
    "voice_profile": "voice.preferred_profile",
    "voice_pitch": "voice.pitch",
    "voice_rate": "voice.rate",
    "personality_read": "personality_read",
}
LIST_FLAGS = {"palette": "outfit.palette_hex", "accessories": "outfit.accessories", "marks": "face.distinguishing_marks",
              "do_not_change": "do_not_change", "allowed_variations": "allowed_variations"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_toolkit_protagonist(project: Path):
    mod_path = project / "toolkit" / "protagonist.py"
    spec = importlib.util.spec_from_file_location("ittown_toolkit_protagonist", str(mod_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _paths(args) -> tuple[Path, Path, Path]:
    project = project_root(getattr(args, "project", None))
    lock = Path(args.lock) if getattr(args, "lock", None) else project / "assets" / "protagonist" / "identity_lock.json"
    manifest = Path(args.manifest) if getattr(args, "manifest", None) else lock.parent / "asset_manifest.json"
    return project, lock, manifest


def _deep_set(target: dict, dotted: str, value) -> None:
    parts = dotted.split(".")
    if parts[0] not in IDENTITY_TOP_KEYS:
        raise SystemExit(f"unknown identity field '{dotted}' (allowed top-level keys: {', '.join(IDENTITY_TOP_KEYS)})")
    cur = target
    for p in parts[:-1]:
        if p not in cur or not isinstance(cur[p], dict):
            cur[p] = {}
        cur = cur[p]
    cur[parts[-1]] = value


def _parse_value(raw: str):
    raw = raw.strip()
    if raw.startswith(("#",)):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return raw


def _backup_lock(lock: Path) -> Path:
    bdir = lock.parent / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    dst = bdir / f"{lock.stem}.{time.strftime('%Y%m%d_%H%M%S')}.json"
    n = 1
    while dst.exists():
        dst = bdir / f"{lock.stem}.{time.strftime('%Y%m%d_%H%M%S')}-{n}.json"
        n += 1
    shutil.copy2(lock, dst)
    return dst


def cmd_status(args) -> int:
    project, lock, manifest = _paths(args)
    if not lock.is_file():
        print(json.dumps({"ok": False, "error": f"identity lock not found: {lock}"}, indent=2))
        return 1
    mod = _load_toolkit_protagonist(project)
    val = mod.validate(lock, manifest) if manifest.is_file() else {"ok": False, "errors": [f"manifest missing: {manifest}"], "missing_identity_fields": [], "approved": False}
    info = {
        "lock": str(lock),
        "status": val.get("status"),
        "approved": val.get("approved"),
        "missing_identity_fields": val.get("missing_identity_fields"),
        "errors": val.get("errors"),
        "reference_count": val.get("reference_count"),
        "ready_for_approval": bool(not val.get("missing_identity_fields") and not val.get("errors") and (val.get("reference_count") or 0) > 0),
        "note": "Never invent these fields. Ask the owner; record only what they supply.",
    }
    print(json.dumps(info, indent=2))
    return 0


def cmd_set(args) -> int:
    project, lock, manifest = _paths(args)
    if not lock.is_file():
        raise SystemExit(f"identity lock not found: {lock}")
    lock_data = json.loads(lock.read_text(encoding="utf-8"))
    ident = lock_data.setdefault("identity", {})
    updates: list[tuple[str, object]] = []
    if args.from_json:
        src = json.loads(Path(args.from_json).read_text(encoding="utf-8"))
        for k, v in (src.get("identity", src) if isinstance(src, dict) else {}).items():
            if v is None or v == "" or v == []:
                continue  # never write blank values
            updates.append((k, v))
    for dotted, attr in FIELD_FLAGS.items():
        val = getattr(args, attr, None)
        if val is not None:
            updates.append((attr_path(dotted), val))
    for key, attr in LIST_FLAGS.items():
        val = getattr(args, attr, None)
        if val is not None:
            items = [x.strip() for x in val.split(",") if x.strip()]
            updates.append((attr_path(attr), items))
    for raw in args.field or []:
        if "=" not in raw:
            raise SystemExit(f"--field must be dotted.path=value, got {raw!r}")
        k, v = raw.split("=", 1)
        updates.append((k.strip(), _parse_value(v)))
    if not updates:
        raise SystemExit("nothing to set: pass --field dotted.path=value, --from-json FILE, or one of the named flags. Nothing was invented.")
    for k, v in updates:
        _deep_set(ident, k, v)
    was_approved = bool((lock_data.get("approval") or {}).get("owner_approved"))
    if was_approved:
        lock_data["status"] = "needs_reapproval"
        lock_data["approval"] = {"owner_approved": False, "approved_by": None, "approved_at": None,
                                 "notes": "identity edited after previous approval; owner must re-approve", "lock_sha256": None}
    bak = _backup_lock(lock)
    lock.write_text(json.dumps(lock_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ok": True, "set": [k for k, _ in updates], "backup": str(bak),
                      "reapproval_required": was_approved, "lock": str(lock)}, indent=2))
    return 0


def attr_path(flag_key: str) -> str:
    return FIELD_FLAGS.get(flag_key, flag_key)


def cmd_add_reference(args) -> int:
    project, lock, manifest = _paths(args)
    if not lock.is_file():
        raise SystemExit(f"identity lock not found: {lock}")
    src = Path(args.path)
    if not src.is_absolute():
        src = (project / src).resolve()
    if not src.is_file():
        raise SystemExit(f"reference file not found: {src}")
    if not args.creator or not args.creator.strip():
        raise SystemExit("--creator is required: record who made this reference (provenance is mandatory)")
    if src.drive.upper().startswith("C") and not args.allow_c_drive:
        raise SystemExit("reference is on C:. Copy it to the D: project first (storage policy: D: only) or pass --allow-c-drive for a read-only external reference.")
    lock_data = json.loads(lock.read_text(encoding="utf-8"))
    refs = lock_data.setdefault("reference_files", [])
    digest = _sha256(src)
    for r in refs:
        if r.get("sha256") == digest:
            print(json.dumps({"ok": True, "already_registered": True, "path": r.get("path"), "sha256": digest}, indent=2))
            return 0
    # copy into the project's protagonist references folder when the lock lives inside the project
    refs_dir = lock.parent / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)
    dest = refs_dir / src.name
    n = 1
    while dest.exists() and _sha256(dest) != digest:
        dest = refs_dir / f"{src.stem}_{n}{src.suffix}"
        n += 1
    if not dest.exists():
        shutil.copy2(src, dest)
    try:
        stored = dest.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        stored = str(dest.resolve())
    entry = {
        "path": stored, "kind": args.kind, "creator": args.creator.strip(),
        "source_url": args.source_url, "license_note": args.license_note, "notes": args.notes or "",
        "added_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "sha256": digest,
    }
    refs.append(entry)
    _backup_lock(lock)
    lock.write_text(json.dumps(lock_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ok": True, "registered": entry, "reference_count": len(refs)}, indent=2))
    return 0


def cmd_request_approval(args) -> int:
    project, lock, manifest = _paths(args)
    mod = _load_toolkit_protagonist(project)
    val = mod.validate(lock, manifest)
    ready = not val.get("missing_identity_fields") and not val.get("errors") and (val.get("reference_count") or 0) > 0
    out = {
        "ready_for_owner_approval": ready,
        "missing_identity_fields": val.get("missing_identity_fields"),
        "errors": val.get("errors"),
        "reference_count": val.get("reference_count"),
        "approved": val.get("approved"),
        "next_step": (f'python "{project / "toolkit" / "protagonist.py"}" approve --owner "<owner name>" --confirm' if ready and not val.get("approved")
                      else "supply the missing items with `onboard_protagonist.py set` / `add-reference`, or nothing to do if already approved"),
        "warning": "Run the approval command only when the owner has directly and explicitly approved the design.",
    }
    print(json.dumps(out, indent=2))
    return 0 if ready else 2


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--project", default=None)
    common.add_argument("--lock", type=Path, default=None)
    common.add_argument("--manifest", type=Path, default=None)

    ap = argparse.ArgumentParser(description="Owner-driven protagonist onboarding (records only owner-supplied data)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", parents=[common])
    sub.add_parser("request-approval", parents=[common])
    s = sub.add_parser("set", parents=[common])
    s.add_argument("--from-json", default=None, help="JSON object of identity fields (same shape as identity_lock.identity)")
    s.add_argument("--field", action="append", default=[], help="dotted.path=value (value parsed as JSON when possible)")
    for flag, attr in FIELD_FLAGS.items():
        # named flags use the same spelling as identity fields except dots -> underscores
        s.add_argument("--" + attr.replace(".", "-"), dest=attr.replace(".", "_"), default=None, help=f"sets {attr}")
    for key, attr in LIST_FLAGS.items():
        s.add_argument("--" + key, dest=attr.replace(".", "_"), default=None, help=f"comma-separated; sets {attr}")
    s.add_argument("--http-bridge", dest="http_bridge", default=None, help=argparse.SUPPRESS)
    s.add_argument("--covers", dest="covers", default=None, help=argparse.SUPPRESS)
    r = sub.add_parser("add-reference", parents=[common])
    r.add_argument("--path", required=True)
    r.add_argument("--kind", choices=REFERENCE_KINDS, default="other")
    r.add_argument("--creator", required=True)
    r.add_argument("--source-url", default=None)
    r.add_argument("--license-note", default=None)
    r.add_argument("--notes", default=None)
    r.add_argument("--allow-c-drive", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "set":
        return cmd_set(args)
    if args.cmd == "add-reference":
        return cmd_add_reference(args)
    if args.cmd == "request-approval":
        return cmd_request_approval(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
