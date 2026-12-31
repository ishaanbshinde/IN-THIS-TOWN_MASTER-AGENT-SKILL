#!/usr/bin/env python3
"""Blockbench prop / set workflow helper: specs, GLB validation, catalog.

Scope contract (do not blur it):
  * Blockbench is used for PROPS, SET PIECES and reference models only.
  * It is NOT the character route. Characters come from Sculta profiles
    (scripts/sculta_character.py). A Blockbench export that is not one of the
    six R6 part nodes will be rejected by scripts/validate_character.py.
  * Blockbench 5.2.4 is a desktop GUI application. This script does NOT drive
    its GUI or claim headless automation. The artist authors and exports the
    GLB/OBJ in Blockbench, then validates the real exported file here.

Commands:
  instructions                       print the manual Blockbench export checklist
  new --id <id> --name "<name>" [--category prop|set] [--max-triangles N] [--max-bytes N]
                                     write assets/props/specs/<id>.json (no geometry invented)
  validate --glb <file> [--spec assets/props/specs/<id>.json] [--max-triangles N] [--max-bytes N]
                                     validate a real exported GLB with check_glb.py
  register --spec ... --glb ...      record a validated GLB in assets/props/catalog.json
  list                               list catalog entries

Defaults for budgets: prop 1500 tris / 300 KiB; set piece 6000 tris / 800 KiB.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_glb  # noqa: E402
from ittown_env import project_root  # noqa: E402

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,40}$")
DEFAULTS = {"prop": {"max_triangles": 1500, "max_bytes": 307200}, "set": {"max_triangles": 6000, "max_bytes": 819200}}
MAX_EXTENT_M = 16.0  # generous sanity bound in metres (a set piece, not a whole map)

INSTRUCTIONS = """\
Blockbench prop / set checklist (manual, artist-in-the-loop)
1. Open Blockbench (portable build: D:\\Apps\\Tools\\blockbench\\Blockbench_5.2.4_portable.exe).
2. New project: 'Generic Model' (GLB export) or 'Bedrock Entity' for blocky props; keep 1 unit = 1 m or document your unit scale.
3. Model ONLY props/set dressing (sign, mailbox, lamp, cake, locker, desk...). Do not model characters here.
4. Use a small material palette; avoid external textures that you cannot license. Record every reference's creator/URL.
5. Export as GLB (File > Export > GLB). Save the export under the project, e.g. assets/props/exports/<id>.glb.
6. Validate the exported file:
     python scripts/blockbench_prop.py validate --glb assets/props/exports/<id>.glb --spec assets/props/specs/<id>.json
7. If it passes, register it:
     python scripts/blockbench_prop.py register --spec assets/props/specs/<id>.json --glb assets/props/exports/<id>.glb
8. Roblox import of GLB props is a manual Studio step and is NOT automated or verified by this script.
"""


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve(project: Path, p: Path) -> Path:
    p = Path(p)
    if p.is_absolute():
        return p
    cand = project / p
    if cand.exists():
        return cand
    cwd_cand = Path.cwd() / p
    return cwd_cand if cwd_cand.exists() else cand


def validate_glb(glb: Path, max_tris: int, max_bytes: int) -> dict:
    checks: dict[str, bool] = {}
    failures: list[str] = []

    def check(name: str, ok: bool, msg: str = "") -> None:
        checks[name] = bool(ok)
        if not ok:
            failures.append(f"{name}: {msg}" if msg else name)

    try:
        parsed = check_glb.parse_glb(glb)
        rep = check_glb.inspect(parsed["doc"])
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "glb": str(glb), "checks": {"glb_readable": False}, "failures": [f"glb_readable: {exc}"]}
    check("glb_readable", True)
    check("gltf_version_2", rep["asset"].get("version") == "2.0", f"asset.version={rep['asset'].get('version')!r}")
    check("has_mesh_nodes", any(n.get("mesh") is not None for n in rep["nodes"]), "no node carries a mesh")
    check("no_unreachable_nodes", not rep["unreachable_nodes"], f"unreachable: {rep['unreachable_nodes']}")
    tris = int(rep["total_triangles"])
    size = int(parsed["size"])
    check("has_triangles", tris > 0, "0 triangles (mode not TRIANGLES or empty mesh)")
    check("triangle_budget", tris <= max_tris, f"{tris} > {max_tris}")
    check("byte_budget", size <= max_bytes, f"{size} > {max_bytes} bytes")
    b = rep.get("bounds_world_approx")
    if b is None:
        check("bounds_available", False, "no POSITION min/max accessors")
    else:
        check("bounds_available", True)
        largest = max(b["size"])
        check("bounds_nondegenerate", min(b["size"]) > 0.001, f"size {b['size']}")
        check("bounds_sane", 0 < largest <= MAX_EXTENT_M, f"largest dimension {largest} m > {MAX_EXTENT_M} m (check unit scale)")
    return {
        "schema": "ittown.prop_validation.v1",
        "ok": not failures,
        "glb": str(glb),
        "checks": checks,
        "failures": failures,
        "stats": {
            "triangles": tris, "bytes": size, "kib": round(size / 1024.0, 1),
            "nodes": rep["nodes_total"], "node_names": [n["name"] for n in rep["nodes"]],
            "meshes": rep["meshes"], "materials": rep["material_count"], "bounds": b,
            "max_triangles": max_tris, "max_bytes": max_bytes,
        },
    }


def cmd_instructions(_args) -> int:
    print(INSTRUCTIONS)
    return 0


def cmd_new(args) -> int:
    project = project_root(args.project)
    if not ID_RE.match(args.id):
        raise SystemExit("--id must match ^[a-z][a-z0-9_]{1,40}$")
    budgets = DEFAULTS[args.category]
    spec_dir = project / "assets" / "props" / "specs"
    spec_dir.mkdir(parents=True, exist_ok=True)
    path = spec_dir / f"{args.id}.json"
    if path.exists() and not args.force:
        raise SystemExit(f"spec already exists: {path} (use --force to overwrite)")
    spec = {
        "schema": "ittown.prop_spec.v1",
        "id": args.id, "name": args.name, "category": args.category,
        "tool": "blockbench", "status": "spec_only_not_built",
        "units_note": "Record the authored unit scale; GLB is read as metres.",
        "budgets": {"max_triangles": args.max_triangles or budgets["max_triangles"],
                    "max_bytes": args.max_bytes or budgets["max_bytes"]},
        "provenance": {"creator": args.creator, "source_urls": [], "license_note": None, "references": []},
        "export": {"bbmodel": None, "glb": None, "glb_sha256": None, "validated": False},
        "notes": args.notes or "",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "spec": str(path), "status": spec["status"]}, indent=2))
    return 0


def cmd_validate(args) -> int:
    project = project_root(args.project)
    glb = _resolve(project, args.glb)
    if not glb.is_file():
        print(f"FAIL  glb not found: {glb}")
        return 1
    spec = None
    if args.spec:
        sp = _resolve(project, args.spec)
        if not sp.is_file():
            print(f"FAIL  spec not found: {sp}")
            return 1
        spec = json.loads(sp.read_text(encoding="utf-8"))
    budgets = (spec or {}).get("budgets") or {}
    max_tris = args.max_triangles or int(budgets.get("max_triangles") or DEFAULTS["prop"]["max_triangles"])
    max_bytes = args.max_bytes or int(budgets.get("max_bytes") or DEFAULTS["prop"]["max_bytes"])
    rep = validate_glb(glb, max_tris, max_bytes)
    if spec:
        rep["spec"] = str(args.spec)
    if args.out:
        op = _resolve(project, args.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        st = rep.get("stats") or {}
        print(f"GLB   : {rep['glb']}")
        print(f"Stats : {st.get('triangles')} tris | {st.get('bytes')} bytes ({st.get('kib')} KiB) | nodes {st.get('node_names')} | materials {st.get('materials')}")
        for k, v in rep["checks"].items():
            print(f"  {'PASS' if v else 'FAIL'}  {k}")
        for f in rep["failures"]:
            print(f"  FAIL  {f}")
        print("RESULT: PASS" if rep["ok"] else "RESULT: FAIL")
    return 0 if rep["ok"] else 2


def cmd_register(args) -> int:
    project = project_root(args.project)
    sp = _resolve(project, args.spec)
    glb = _resolve(project, args.glb)
    if not sp.is_file() or not glb.is_file():
        raise SystemExit(f"spec or glb not found: {sp} / {glb}")
    spec = json.loads(sp.read_text(encoding="utf-8"))
    budgets = spec.get("budgets") or {}
    rep = validate_glb(glb, int(budgets.get("max_triangles") or DEFAULTS["prop"]["max_triangles"]),
                       int(budgets.get("max_bytes") or DEFAULTS["prop"]["max_bytes"]))
    if not rep["ok"]:
        print(json.dumps({"ok": False, "error": "GLB failed validation; not registered", "validation": rep}, indent=2))
        return 2
    digest = _sha256(glb)
    try:
        glb_rel = glb.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        glb_rel = str(glb.resolve())
    try:
        spec_rel = sp.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        spec_rel = str(sp.resolve())
    spec["export"] = {"glb": glb_rel, "glb_sha256": digest, "validated": True,
                      "validated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                      "stats": {k: rep["stats"][k] for k in ("triangles", "bytes", "nodes", "materials", "bounds")}}
    spec["status"] = "export_validated_not_imported"
    sp.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    cat_path = project / "assets" / "props" / "catalog.json"
    cat = {"schema": "ittown.prop_catalog.v1", "note": "Validated GLB exports. Roblox import is manual and not verified here.", "props": []}
    if cat_path.is_file():
        try:
            cat = json.loads(cat_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    cats = [p for p in cat.get("props", []) if p.get("id") != spec["id"]]
    cats.append({"id": spec["id"], "name": spec.get("name"), "category": spec.get("category", "prop"),
                 "spec": spec_rel, "glb": glb_rel, "glb_sha256": digest,
                 "triangles": rep["stats"]["triangles"], "bytes": rep["stats"]["bytes"],
                 "registered_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    cat["props"] = sorted(cats, key=lambda x: x["id"])
    cat_path.parent.mkdir(parents=True, exist_ok=True)
    cat_path.write_text(json.dumps(cat, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "registered": spec["id"], "catalog": str(cat_path), "glb": glb_rel, "sha256": digest}, indent=2))
    return 0


def cmd_list(args) -> int:
    project = project_root(args.project)
    cat_path = project / "assets" / "props" / "catalog.json"
    if not cat_path.is_file():
        print(json.dumps({"ok": True, "catalog": str(cat_path), "props": [], "note": "no Blockbench prop has been registered yet"}, indent=2))
        return 0
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    print(json.dumps({"ok": True, "catalog": str(cat_path), "count": len(cat.get("props", [])), "props": cat.get("props", [])}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--project", default=None, help="ITTown project root (default: env ITTOWN_PROJECT or D:\\AI-Shorts\\In THis town)")
    ap = argparse.ArgumentParser(description="Blockbench prop/set helper (specs, GLB validation, catalog)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("instructions")
    n = sub.add_parser("new", parents=[common])
    n.add_argument("--id", required=True)
    n.add_argument("--name", required=True)
    n.add_argument("--category", choices=["prop", "set"], default="prop")
    n.add_argument("--max-triangles", type=int, default=None)
    n.add_argument("--max-bytes", type=int, default=None)
    n.add_argument("--creator", default=None)
    n.add_argument("--notes", default=None)
    n.add_argument("--force", action="store_true")
    v = sub.add_parser("validate", parents=[common])
    v.add_argument("--glb", type=Path, required=True)
    v.add_argument("--spec", type=Path, default=None)
    v.add_argument("--max-triangles", type=int, default=None)
    v.add_argument("--max-bytes", type=int, default=None)
    v.add_argument("--json", action="store_true")
    v.add_argument("--out", type=Path, default=None)
    r = sub.add_parser("register", parents=[common])
    r.add_argument("--spec", type=Path, required=True)
    r.add_argument("--glb", type=Path, required=True)
    sub.add_parser("list", parents=[common])
    args = ap.parse_args(argv)
    if args.cmd == "instructions":
        return cmd_instructions(args)
    if args.cmd == "new":
        return cmd_new(args)
    if args.cmd == "validate":
        return cmd_validate(args)
    if args.cmd == "register":
        return cmd_register(args)
    if args.cmd == "list":
        return cmd_list(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
