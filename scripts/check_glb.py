#!/usr/bin/env python3
"""Standard-library GLB inspector for Sculta character exports.

Reads the GLB container directly (no trimesh/Blender dependency), checks the
glTF 2.0 header, and reports mesh nodes, triangle counts, materials, pivot
translations and approximate world bounds from accessor min/max boxes.

Usage:
  python scripts/check_glb.py characters/doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR
  python scripts/check_glb.py model.glb --max-triangles 12000 --json
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
from pathlib import Path

GLB_MAGIC = b"glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942
MODE_TRIANGLES = 4


def _identity() -> list[list[float]]:
    return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def _local_matrix(node: dict) -> list[list[float]]:
    if "matrix" in node:
        m = node["matrix"]
        return [[float(m[c * 4 + r]) for c in range(4)] for r in range(4)]
    t = node.get("translation", [0.0, 0.0, 0.0])
    q = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    s = node.get("scale", [1.0, 1.0, 1.0])
    x, y, z, w = [float(v) for v in q]
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    x, y, z, w = x / n, y / n, z / n, w / n
    rot = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0.0],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0.0],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]
    for r in range(3):
        for c in range(3):
            rot[r][c] *= float(s[c])
    for r in range(3):
        rot[r][3] = float(t[r])
    return rot


def _transform_point(m: list[list[float]], p: tuple[float, float, float]) -> tuple[float, float, float]:
    x, y, z = p
    return (
        m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
        m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
        m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
    )


def parse_glb(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError("file too small to be a GLB")
    magic, version, declared = struct.unpack_from("<4sII", data, 0)
    if magic != GLB_MAGIC:
        raise ValueError("not a GLB file (bad magic)")
    if version != 2:
        raise ValueError(f"unsupported GLB container version {version} (expected 2)")
    if declared != len(data):
        raise ValueError(f"declared length {declared} != actual file size {len(data)}")
    offset = 12
    doc = None
    bin_len = 0
    chunk_types: list[str] = []
    while offset + 8 <= len(data):
        clen, ctype = struct.unpack_from("<II", data, offset)
        offset += 8
        payload = data[offset : offset + clen]
        offset += clen
        if len(payload) != clen:
            raise ValueError("truncated GLB chunk")
        if ctype == CHUNK_JSON:
            chunk_types.append("JSON")
            doc = json.loads(payload.decode("utf-8").rstrip("\x00 "))
        elif ctype == CHUNK_BIN:
            chunk_types.append("BIN")
            bin_len = clen
        else:
            chunk_types.append(f"0x{ctype:08X}")
    if doc is None:
        raise ValueError("GLB has no JSON chunk")
    return {"size": len(data), "version": version, "declared": declared, "chunks": chunk_types, "bin_len": bin_len, "doc": doc}


def _acc_count(doc: dict, idx) -> int:
    try:
        return int(doc["accessors"][idx].get("count", 0))
    except Exception:  # noqa: BLE001
        return 0


def _primitive_triangles(doc: dict, prim: dict) -> int:
    mode = prim.get("mode", MODE_TRIANGLES)
    if mode != MODE_TRIANGLES:
        return 0
    if "indices" in prim:
        return _acc_count(doc, prim["indices"]) // 3
    pos = (prim.get("attributes") or {}).get("POSITION")
    return _acc_count(doc, pos) // 3 if pos is not None else 0


def inspect(doc: dict) -> dict:
    nodes = doc.get("nodes", [])
    meshes = doc.get("meshes", [])
    materials = doc.get("materials", [])
    accessors = doc.get("accessors", [])

    # world transforms from scene roots (or parentless nodes)
    children_of: set[int] = set()
    for n in nodes:
        for c in n.get("children", []) or []:
            children_of.add(int(c))
    roots: list[int] = []
    if doc.get("scenes"):
        for sc in doc["scenes"]:
            roots.extend(int(i) for i in (sc.get("nodes") or []))
    else:
        roots = [i for i in range(len(nodes)) if i not in children_of]
    if not roots:
        roots = [i for i in range(len(nodes)) if i not in children_of]

    world: dict[int, list[list[float]]] = {}

    def walk(idx: int, parent: list[list[float]]) -> None:
        if idx < 0 or idx >= len(nodes) or idx in world:
            return
        m = _mul(parent, _local_matrix(nodes[idx]))
        world[idx] = m
        for c in nodes[idx].get("children", []) or []:
            walk(int(c), m)

    for r in roots:
        walk(r, _identity())
    # any nodes not reachable through scenes still count (report separately)
    unreachable = [i for i in range(len(nodes)) if i not in world]

    mesh_tris: dict[int, int] = {}
    mesh_prims: dict[int, int] = {}
    for mi, mesh in enumerate(meshes):
        prims = mesh.get("primitives") or []
        mesh_tris[mi] = sum(_primitive_triangles(doc, p) for p in prims)
        mesh_prims[mi] = len(prims)

    node_rows = []
    total_tris = 0
    used_meshes: set[int] = set()
    mins = [math.inf, math.inf, math.inf]
    maxs = [-math.inf, -math.inf, -math.inf]
    bounds_ok = False
    for i, n in enumerate(nodes):
        name = n.get("name") or f"<node {i}>"
        row = {
            "index": i,
            "name": name,
            "mesh": n.get("mesh"),
            "translation": [round(float(v), 4) for v in n.get("translation", [0.0, 0.0, 0.0])] if "translation" in n or "matrix" not in n else None,
            "triangles": 0,
            "primitives": 0,
        }
        if "matrix" in n and "translation" not in n:
            m = n["matrix"]
            row["translation"] = [round(float(m[12]), 4), round(float(m[13]), 4), round(float(m[14]), 4)]
        if "mesh" in n and 0 <= int(n["mesh"]) < len(meshes):
            mi = int(n["mesh"])
            used_meshes.add(mi)
            row["triangles"] = mesh_tris.get(mi, 0)
            row["primitives"] = mesh_prims.get(mi, 0)
            total_tris += row["triangles"]
            wm = world.get(i)
            if wm is not None:
                for p in meshes[mi].get("primitives") or []:
                    pos_idx = (p.get("attributes") or {}).get("POSITION")
                    if pos_idx is None or not (0 <= int(pos_idx) < len(accessors)):
                        continue
                    acc = accessors[int(pos_idx)]
                    if "min" not in acc or "max" not in acc or len(acc["min"]) != 3 or len(acc["max"]) != 3:
                        continue
                    lo, hi = acc["min"], acc["max"]
                    for cx in (lo[0], hi[0]):
                        for cy in (lo[1], hi[1]):
                            for cz in (lo[2], hi[2]):
                                wx, wy, wz = _transform_point(wm, (float(cx), float(cy), float(cz)))
                                for k, v in enumerate((wx, wy, wz)):
                                    mins[k] = min(mins[k], v)
                                    maxs[k] = max(maxs[k], v)
                    bounds_ok = True
        node_rows.append(row)

    bounds = None
    if bounds_ok and all(math.isfinite(v) for v in mins + maxs):
        bounds = {
            "min": [round(v, 4) for v in mins],
            "max": [round(v, 4) for v in maxs],
            "size": [round(maxs[k] - mins[k], 4) for k in range(3)],
        }

    return {
        "asset": doc.get("asset", {}),
        "extensions_used": doc.get("extensionsUsed", []),
        "extensions_required": doc.get("extensionsRequired", []),
        "scenes": len(doc.get("scenes", []) or []),
        "nodes": node_rows,
        "nodes_total": len(nodes),
        "unreachable_nodes": unreachable,
        "meshes": len(meshes),
        "unique_meshes_used_by_nodes": len(used_meshes),
        "primitives": sum(mesh_prims.values()),
        "total_triangles": total_tris,
        "materials": [m.get("name") or f"<material {i}>" for i, m in enumerate(materials)],
        "material_count": len(materials),
        "bounds_world_approx": bounds,
        "bounds_note": "Accessor min/max boxes transformed by node world matrices; exact vertex bounds may be slightly tighter." if bounds else "No POSITION min/max available.",
    }


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Inspect a GLB file (stdlib only)")
    ap.add_argument("glb", type=Path)
    ap.add_argument("--expect-nodes", default="", help="comma-separated node names that must exist")
    ap.add_argument("--max-triangles", type=int, default=0, help="fail if total triangles exceed this budget")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    path = args.glb.resolve()
    failures: list[str] = []
    try:
        parsed = parse_glb(path)
        doc = parsed["doc"]
        rep = inspect(doc)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL  {path}: {exc}")
        return 1

    expected = [x.strip() for x in args.expect_nodes.split(",") if x.strip()]
    names = [n["name"] for n in rep["nodes"]]
    missing = [x for x in expected if x not in names]
    if missing:
        failures.append(f"missing expected nodes: {', '.join(missing)}")
    if args.max_triangles and rep["total_triangles"] > args.max_triangles:
        failures.append(f"triangle budget exceeded: {rep['total_triangles']} > {args.max_triangles}")
    if rep["unreachable_nodes"]:
        failures.append(f"nodes not reachable from scene roots: {rep['unreachable_nodes']}")
    if rep["asset"].get("version") != "2.0":
        failures.append(f"unexpected glTF asset.version: {rep['asset'].get('version')!r}")

    out = {
        "file": str(path),
        "size_bytes": parsed["size"],
        "size_kib": round(parsed["size"] / 1024.0, 1),
        "container_version": parsed["version"],
        "chunks": parsed["chunks"],
        "bin_chunk_bytes": parsed["bin_len"],
        "ok": not failures,
        "failures": failures,
        **rep,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"File         : {path} ({out['size_bytes']} bytes / {out['size_kib']} KiB)")
        print(f"Container    : glTF {parsed['version']}, chunks {parsed['chunks']}, BIN {parsed['bin_len']} bytes")
        print(f"Asset        : version {rep['asset'].get('version')} generator {rep['asset'].get('generator', 'n/a')!r}")
        print(f"Counts       : {rep['nodes_total']} nodes, {rep['meshes']} meshes, {rep['primitives']} primitives, {rep['total_triangles']} triangles, {rep['material_count']} materials")
        print("Materials    : " + ", ".join(rep["materials"]))
        print("Nodes        :")
        for n in rep["nodes"]:
            tr = n["translation"]
            tr_s = "[" + ", ".join(f"{v:.3f}" for v in tr) + "]" if tr else "n/a"
            print(f"  - {n['name']:<12s} mesh={n['mesh']} tris={n['triangles']:<5d} prims={n['primitives']} pivot/translation={tr_s}")
        if rep["bounds_world_approx"]:
            b = rep["bounds_world_approx"]
            print(f"Bounds (m)   : min {b['min']} max {b['max']} size {b['size']} (m)")
        else:
            print("Bounds (m)   : n/a")
        if expected:
            print(f"Expected     : {', '.join(expected)} -> {'all present' if not missing else 'MISSING ' + ', '.join(missing)}")
        if failures:
            for f in failures:
                print(f"FAIL  {f}")
        print("RESULT: PASS" if not failures else "RESULT: FAIL")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
