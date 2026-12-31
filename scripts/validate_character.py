#!/usr/bin/env python3
"""Validate a Sculta character build (GLB + optional profile/source).

Standard library only. Wraps check_glb.parse_glb/inspect and checks the
conventions this project's R6 characters follow:

  * GLB container: glTF 2.0, complete chunks, no unreachable nodes
  * required part nodes exist and each carries a mesh:
        Head, Torso, ArmL, ArmR, LegL, LegR
  * triangle budget and byte budget (defaults 8000 tris / 500 KiB)
  * standing height: largest Y (glTF up) dimension within 1.55..2.35 m
    multiplied by the profile scale when a profile is supplied
  * joint pivots (node translations, glTF Y-up = x, z_sculta, -y_sculta)
    close to the R6-style joint positions used by scripts/sculta_character.py:
        Head (0, 1.50, 0)  Torso (0, 1.09, 0)
        ArmL (-0.50, 1.44, 0)  ArmR (0.50, 1.44, 0)
        LegL (-0.18, 0.73, 0)  LegR (0.18, 0.73, 0)
    scaled by profile.scale; tolerance 0.03 m * scale
  * optional profile JSON: colour triplets 0..255, gender m|f, hairStyle
    none|short|long, scale 0.75..1.25; canonical protagonist profile must
    come from an owner-approved identity lock (canon=true requires approval)

This validates structure only. It does NOT import into Roblox, rig, animate
or upload anything, and it does not judge art quality.

Usage:
  python scripts/validate_character.py --glb characters/doctor.glb
  python scripts/validate_character.py --glb build/mira/mira.glb --profile characters/profiles/mira.json --source build/mira/mira.sculta --json
Exit code 0 = all checks pass, 2 = at least one failure, 1 = unreadable input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_glb  # noqa: E402

PARTS = ["Head", "Torso", "ArmL", "ArmR", "LegL", "LegR"]
# glTF Y-up pivots (x, y, z) at scale 1.0 (Sculta x, z, -y)
EXPECTED_PIVOTS = {
    "Head": (0.0, 1.50, 0.0), "Torso": (0.0, 1.09, 0.0),
    "ArmL": (-0.50, 1.44, 0.0), "ArmR": (0.50, 1.44, 0.0),
    "LegL": (-0.18, 0.73, 0.0), "LegR": (0.18, 0.73, 0.0),
}
DEFAULT_MAX_TRIS = 8000
DEFAULT_MAX_BYTES = 512000
COLOR_KEYS = ["skin", "torso", "arms", "legs", "shoes", "hairColor"]


def _profile_errors(profile: dict) -> list[str]:
    errors: list[str] = []
    if profile.get("schema") != "ittown.character_profile.v1":
        errors.append("profile schema must be ittown.character_profile.v1")
    if profile.get("rig", "r6") != "r6":
        errors.append("profile rig must be r6")
    if profile.get("gender") not in ("m", "f"):
        errors.append("profile gender must be m or f")
    if profile.get("hairStyle", "short") not in ("none", "short", "long"):
        errors.append("profile hairStyle must be none|short|long")
    for k in COLOR_KEYS + (["accent"] if profile.get("accent") is not None else []):
        v = profile.get(k)
        if not (isinstance(v, list) and len(v) == 3 and all(isinstance(c, int) and not isinstance(c, bool) and 0 <= c <= 255 for c in v)):
            errors.append(f"profile colour '{k}' must be three integers 0..255")
    sc = profile.get("scale", 1.0)
    if not isinstance(sc, (int, float)) or isinstance(sc, bool) or not (0.75 <= float(sc) <= 1.25):
        errors.append("profile scale must be 0.75..1.25")
    return errors


def validate(glb: Path, profile: dict | None = None, source: Path | None = None,
             max_tris: int = DEFAULT_MAX_TRIS, max_bytes: int = DEFAULT_MAX_BYTES,
             pivot_tol: float = 0.03) -> dict:
    glb = Path(glb)
    checks: dict[str, bool] = {}
    failures: list[str] = []
    warnings: list[str] = []

    def check(name: str, ok: bool, msg: str = "") -> None:
        checks[name] = bool(ok)
        if not ok:
            failures.append(f"{name}: {msg}" if msg else name)

    # ---- profile -----------------------------------------------------------
    scale = 1.0
    if profile is not None:
        perrs = _profile_errors(profile)
        check("profile_valid", not perrs, "; ".join(perrs))
        if isinstance(profile.get("scale"), (int, float)):
            scale = float(profile["scale"])
        if profile.get("canon") is True:
            warnings.append("profile is marked canon=true: confirm the identity lock was owner-approved (check with scripts/onboard_protagonist.py status)")
    if source is not None:
        check("source_exists", Path(source).is_file(), f"not found: {source}")

    # ---- GLB ---------------------------------------------------------------
    try:
        parsed = check_glb.parse_glb(glb)
        rep = check_glb.inspect(parsed["doc"])
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "glb": str(glb), "checks": {"glb_readable": False}, "failures": [f"glb_readable: {exc}"], "warnings": warnings}

    check("glb_readable", True)
    check("gltf_version_2", rep["asset"].get("version") == "2.0", f"asset.version={rep['asset'].get('version')!r}")
    check("no_unreachable_nodes", not rep["unreachable_nodes"], f"unreachable: {rep['unreachable_nodes']}")

    nodes = {n["name"]: n for n in rep["nodes"]}
    missing = [p for p in PARTS if p not in nodes]
    no_mesh = [p for p in PARTS if p in nodes and nodes[p].get("mesh") is None]
    check("required_parts_present", not missing, "missing nodes: " + ", ".join(missing))
    check("parts_have_mesh", not no_mesh, "nodes without mesh: " + ", ".join(no_mesh))

    tris = int(rep["total_triangles"])
    size = int(parsed["size"])
    check("triangle_budget", tris <= max_tris, f"{tris} > {max_tris}")
    check("byte_budget", size <= max_bytes, f"{size} > {max_bytes} bytes")

    bounds = rep.get("bounds_world_approx")
    if bounds is None:
        check("bounds_available", False, "no POSITION min/max in accessors")
        bounds_ok = False
    else:
        check("bounds_available", True)
        sx, sy, sz = bounds["size"]
        bounds_ok = True
        lo, hi = 1.55 * scale, 2.35 * scale
        check("height_in_range", lo <= sy <= hi, f"height {sy} m outside {lo:.3f}..{hi:.3f} m (scale {scale})")
        if min(sx, sy, sz) <= 0.01:
            warnings.append(f"degenerate bounds: size {bounds['size']}")

    # ---- pivots ------------------------------------------------------------
    pivot_rows = {}
    pivot_ok = True
    for p in PARTS:
        n = nodes.get(p)
        if n is None or not n.get("translation"):
            pivot_rows[p] = {"ok": False, "reason": "node or translation missing"}
            pivot_ok = False
            continue
        t = n["translation"]
        want = [c * scale for c in EXPECTED_PIVOTS[p]]
        delta = max(abs(float(t[i]) - want[i]) for i in range(3))
        good = delta <= pivot_tol * scale + 1e-9
        pivot_rows[p] = {"actual": t, "expected": [round(v, 4) for v in want], "max_delta": round(delta, 4), "ok": good}
        pivot_ok = pivot_ok and good
    check("pivots_at_r6_joints", pivot_ok, "one or more pivots deviate from expected joint positions: " +
          ", ".join(k for k, v in pivot_rows.items() if not v.get("ok")))

    # ---- advice ------------------------------------------------------------
    if not checks.get("required_parts_present", False):
        warnings.append("missing part nodes often means the .sculta `out = [Head, Torso, ArmL, ArmR, LegL, LegR]` line was not used")
    if tris > max_tris:
        warnings.append("reduce bevel segments or cylinder segments in the .sculta source")

    return {
        "schema": "ittown.character_validation.v1",
        "ok": not failures,
        "glb": str(glb),
        "source": str(source) if source else None,
        "checks": checks,
        "failures": failures,
        "warnings": warnings,
        "stats": {
            "triangles": tris, "bytes": size, "kib": round(size / 1024.0, 1),
            "nodes": rep["nodes_total"], "meshes": rep["meshes"], "primitives": rep["primitives"],
            "materials": rep["material_count"], "material_names": rep["materials"],
            "bounds": bounds, "scale": scale, "pivots": pivot_rows,
            "node_names": [n["name"] for n in rep["nodes"]],
        },
    }


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Validate a Sculta character GLB (stdlib only)")
    ap.add_argument("--glb", type=Path, required=True)
    ap.add_argument("--profile", type=Path, default=None, help="character profile JSON (schema ittown.character_profile.v1)")
    ap.add_argument("--source", type=Path, default=None, help="optional .sculta source to confirm it exists")
    ap.add_argument("--max-triangles", type=int, default=DEFAULT_MAX_TRIS)
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    ap.add_argument("--pivot-tol", type=float, default=0.03)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", type=Path, default=None, help="write the JSON report to this file")
    args = ap.parse_args()

    glb = args.glb if args.glb.is_file() else None
    if glb is None:
        print(f"FAIL  glb not found: {args.glb}")
        return 1
    profile = None
    if args.profile:
        try:
            profile = json.loads(args.profile.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL  profile unreadable: {exc}")
            return 1
    rep = validate(glb, profile=profile, source=args.source, max_tris=args.max_triangles,
                   max_bytes=args.max_bytes, pivot_tol=args.pivot_tol)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        st = rep.get("stats") or {}
        print(f"GLB      : {rep['glb']}")
        print(f"Stats    : {st.get('triangles')} tris | {st.get('bytes')} bytes ({st.get('kib')} KiB) | {st.get('nodes')} nodes | {st.get('materials')} materials")
        b = st.get("bounds")
        if b:
            print(f"Bounds   : size {b['size']} min {b['min']} max {b['max']}")
        for k, v in rep["checks"].items():
            print(f"  {'PASS' if v else 'FAIL'}  {k}")
        for w in rep.get("warnings", []):
            print(f"  WARN  {w}")
        for f in rep.get("failures", []):
            print(f"  FAIL  {f}")
        print("RESULT: PASS" if rep["ok"] else "RESULT: FAIL")
    return 0 if rep["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
