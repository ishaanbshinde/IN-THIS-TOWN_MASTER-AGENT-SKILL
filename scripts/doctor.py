#!/usr/bin/env python3
"""Read-only environment preflight for the local IN THIS TOWN project.

Checks Python, the project toolkit, config.json, FFmpeg, optional Python packages,
Sculta, the protagonist lock state, Roblox Studio / StudioMCP versions, face-pack
installation and free space on D:. It never launches Studio, FFmpeg, TTS or
paid services and never writes to the project.

Usage:
  python scripts/doctor.py [--project "D:\\AI-Shorts\\In THis town"] [--json]

Exit code 0: no FAIL items (WARN/INFO allowed). Exit code 1: at least one FAIL.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import sys
from pathlib import Path

DEFAULT_PROJECT = Path(r"D:\AI-Shorts\In THis town")
REQUIRED_TOOLKIT = [
    "pipeline.py", "voice.py", "story_plan.py", "captions.py", "audio_mix.py",
    "render.py", "assemble.py", "qa.py", "gate.py", "style.py", "series.py",
    "protagonist.py", "studio_mcp.py", "faces.py", "viewer_choice.py",
    "characters.py", "plan_lint.py", "style_validation.py", "benchmark.py",
]
STYLE_IDS = ["horror", "sad", "rant", "sigma", "series"]
SCULTA_DEFAULT = Path(r"D:\Apps\sculta\bin\sculta.exe")
BLOCKBENCH_DEFAULT = Path(r"D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe")
PACKAGES = [("edge_tts", "edge-tts"), ("PIL", "Pillow"), ("numpy", "numpy"),
            ("scipy", "scipy"), ("soundfile", "soundfile")]


def _ver_tuple(name: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", name)[:3] or [0])


def _roblox_version_dirs() -> list[Path]:
    local = os.environ.get("LOCALAPPDATA", "")
    root = Path(local) / "Roblox" / "Versions" if local else Path.home() / "AppData" / "Local" / "Roblox" / "Versions"
    if not root.is_dir():
        return []
    dirs = [p for p in root.iterdir() if p.is_dir() and p.name.startswith("version-")]
    return sorted(dirs, key=lambda p: p.stat().st_mtime, reverse=True)


def run_checks(project: Path) -> list[dict]:
    items: list[dict] = []

    def add(status: str, cid: str, detail: str) -> None:
        items.append({"status": status, "id": cid, "detail": detail})

    # Python
    py_ok = sys.version_info >= (3, 10)
    add("PASS" if py_ok else "FAIL", "python",
        f"{sys.version.split()[0]} at {sys.executable} (need >=3.10, project tested on 3.12)")

    # Packages (current interpreter)
    for mod, label in PACKAGES:
        try:
            found = importlib.util.find_spec(mod) is not None
        except Exception:  # noqa: BLE001
            found = False
        add("PASS" if found else "WARN", f"python_pkg_{mod}",
            f"{label}: {'importable' if found else 'not importable in this interpreter (needed for full pipeline)'}")

    # Project + config
    if not project.is_dir():
        add("FAIL", "project_root", f"not found: {project}")
        return items
    add("PASS", "project_root", str(project))

    cfg_p = project / "toolkit" / "config.json"
    cfg: dict = {}
    if cfg_p.is_file():
        try:
            cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
            add("PASS", "config_json", f"parsed {cfg_p}")
        except Exception as exc:  # noqa: BLE001
            add("FAIL", "config_json", f"parse error: {exc}")
    else:
        add("FAIL", "config_json", f"missing: {cfg_p}")

    # Toolkit + styles + key dirs
    toolkit = project / "toolkit"
    missing = [n for n in REQUIRED_TOOLKIT if not (toolkit / n).is_file()]
    add("PASS" if not missing else "FAIL", "toolkit_files",
        f"{len(REQUIRED_TOOLKIT) - len(missing)}/{len(REQUIRED_TOOLKIT)} modules present" + (f"; missing: {', '.join(missing)}" if missing else ""))

    bad_styles = []
    for sid in STYLE_IDS:
        p = project / "style" / f"{sid}.json"
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            bad_styles.append(f"{sid} ({type(exc).__name__})")
    add("PASS" if not bad_styles else "FAIL", "style_profiles",
        f"{len(STYLE_IDS) - len(bad_styles)}/{len(STYLE_IDS)} profiles parse" + (f"; bad: {', '.join(bad_styles)}" if bad_styles else ""))

    for rel in ["studio", "series/in_this_town/bible.json", "assets/protagonist/identity_lock.json",
                "assets/protagonist/asset_manifest.json", "assets/faces"]:
        add("PASS" if (project / rel).exists() else "WARN", f"path_{rel.replace('/', '_')}", str(project / rel))

    # Studio capability registry (cross-checked against live Studio by toolkit/pipeline.py doctor)
    caps_p = project / "studio" / "capabilities.json"
    if caps_p.is_file():
        try:
            caps = json.loads(caps_p.read_text(encoding="utf-8"))
            places = caps.get("places") or []
            moods = caps.get("moods") or []
            ok = len(places) >= 9 and len(moods) >= 9 and caps.get("schema") == "ittown.studio.capabilities.v1"
            add("PASS" if ok else "FAIL", "capabilities_registry",
                f"{len(places)} places, {len(moods)} moods, {len(caps.get('cast_presets') or [])} cast presets, {len(caps.get('expressions') or [])} expressions"
                + ("" if ok else " (expected >=9 places and >=9 moods, schema ittown.studio.capabilities.v1)"))
        except Exception as exc:  # noqa: BLE001
            add("FAIL", "capabilities_registry", f"parse error: {exc}")
    else:
        add("FAIL", "capabilities_registry", f"missing: {caps_p}")

    # Creator-defined character profile bridge
    prof_dir = project / "characters" / "profiles"
    profs = sorted(prof_dir.glob("*.json")) if prof_dir.is_dir() else []
    compiled = project / "studio" / "cast_profiles.luau"
    add("INFO", "character_profiles",
        f"{len(profs)} profile(s) in characters/profiles; compiled bridge present: {compiled.is_file()} "
        f"(run `python toolkit/characters.py compile` after editing profiles)")

    # Blockbench (optional prop/set tool; not the character route)
    bb = Path(os.environ.get("BLOCKBENCH_EXE", str(BLOCKBENCH_DEFAULT)))
    if bb.is_file():
        add("PASS", "blockbench", f"{bb} ({bb.stat().st_size / 1048576:.1f} MB; GUI tool for props/sets, optional)")
    else:
        add("WARN", "blockbench", f"{bb} not found (optional; only needed for Blockbench prop/set authoring)")

    # FFmpeg
    for key in ("ffmpeg", "ffprobe"):
        raw = cfg.get(key)
        p = Path(raw) if raw else None
        if p is None:
            add("WARN", key, "not configured in toolkit/config.json")
        elif p.is_file():
            add("PASS", key, str(p))
        else:
            fb = cfg.get(f"{key}_fallback")
            add("WARN" if (fb and Path(fb).is_file()) else "FAIL", key,
                f"configured path missing: {p}" + (f"; fallback present: {fb}" if fb and Path(fb).is_file() else "; no working fallback"))

    # Sculta
    sculta = Path(os.environ.get("SCULTA_EXE", str(SCULTA_DEFAULT)))
    add("PASS" if sculta.is_file() else "WARN", "sculta", f"{sculta}" + ("" if sculta.is_file() else " (not found; optional character route)"))

    # Protagonist lock (read-only)
    lock_p = project / "assets" / "protagonist" / "identity_lock.json"
    if lock_p.is_file():
        try:
            lock = json.loads(lock_p.read_text(encoding="utf-8"))
            approved = bool((lock.get("approval") or {}).get("owner_approved"))
            status = lock.get("status")
            if approved:
                add("INFO", "protagonist_lock", f"owner_approved=True status={status} (identity lock open)")
            else:
                add("INFO", "protagonist_lock",
                    f"owner_approved=False status={status} — expected: do not invent, model or bind the permanent protagonist")
        except Exception as exc:  # noqa: BLE001
            add("WARN", "protagonist_lock", f"cannot parse {lock_p}: {exc}")

    # Studio / MCP
    studio = cfg.get("studio") or {}
    mcp_exe = Path(studio.get("mcp_exe", "")) if studio.get("mcp_exe") else None
    if mcp_exe and mcp_exe.is_file():
        add("PASS", "studio_mcp_exe", str(mcp_exe))
    else:
        add("WARN", "studio_mcp_exe", f"configured StudioMCP.exe not found at {mcp_exe}")

    vdirs = _roblox_version_dirs()
    studio_dirs = [d for d in vdirs if (d / "RobloxStudioBeta.exe").is_file()]
    cfg_ver = studio.get("content_version") or ""
    if studio_dirs:
        current = studio_dirs[0]
        has_mcp = (current / "StudioMCP.exe").is_file()
        if cfg_ver == current.name and (studio.get("mcp_exe") and Path(studio["mcp_exe"]).parent.name == current.name) and has_mcp:
            add("PASS", "studio_version_wiring", f"config points at the current Roblox Studio folder {current.name} (StudioMCP.exe present)")
        else:
            add("WARN", "studio_version_wiring",
                f"config points at content_version={cfg_ver!r}, but the newest RobloxStudioBeta.exe is in {current.name} "
                f"(StudioMCP.exe there: {has_mcp}). Update toolkit/config.json mcp_exe/content_version and rerun toolkit/faces.py after confirming")
    elif any((d / "StudioMCP.exe").is_file() for d in vdirs):
        add("WARN", "studio_version_wiring",
            "no RobloxStudioBeta.exe found in Roblox Versions; MCP-only version folders exist. Open the current Roblox Studio and confirm the folder before updating config")
    else:
        add("WARN", "studio_version_wiring",
            f"no StudioMCP.exe or RobloxStudioBeta.exe found under Roblox Versions ({len(vdirs)} version folders inspected)")

    face_link = studio.get("facepack_link") or "ittown_faces"
    local = os.environ.get("LOCALAPPDATA", "")
    versions_root = Path(local) / "Roblox" / "Versions" if local else Path.home() / "AppData" / "Local" / "Roblox" / "Versions"
    search_dirs: list[Path] = []
    for d in studio_dirs[:1] + ([next((x for x in vdirs if x.name == cfg_ver), None)] if cfg_ver else []):
        if d is not None and d not in search_dirs:
            search_dirs.append(d)
    found_face = None
    for d in search_dirs:
        cand = d / "content" / "textures" / face_link
        if cand.is_dir():
            found_face = (d.name, cand, len(list(cand.glob("*.png"))))
            break
    if found_face:
        add("PASS" if found_face[2] > 0 else "WARN", "studio_facepack",
            f"{found_face[1]} ({found_face[2]} PNGs, Studio folder {found_face[0]})")
    else:
        checked = ", ".join(d.name for d in search_dirs) or "no Studio folders found"
        add("WARN", "studio_facepack",
            f"No installed face-pack PNGs for '{face_link}' (checked {checked}). After fixing studio_version_wiring run: python toolkit/faces.py — faces are required for renders")

    # Disk free space (D: target)
    try:
        target_drive = project.drive or "D:"
        usage = shutil.disk_usage(target_drive + "\\" if len(target_drive) == 2 else project)
        free_gb = usage.free / (1024 ** 3)
        add("PASS" if free_gb >= 10 else "WARN", "disk_free",
            f"{free_gb:.1f} GB free on {target_drive} (recommended >= 10 GB before long renders)")
    except Exception as exc:  # noqa: BLE001
        add("WARN", "disk_free", f"could not read disk usage: {exc}")

    return items


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Read-only environment preflight for the ITTown project")
    ap.add_argument("--project", type=Path, default=Path(os.environ.get("ITTOWN_PROJECT", str(DEFAULT_PROJECT))))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    items = run_checks(args.project.resolve())
    counts = {s: sum(1 for i in items if i["status"] == s) for s in ("PASS", "WARN", "FAIL", "INFO")}
    if args.json:
        print(json.dumps({"project": str(args.project.resolve()), "counts": counts, "items": items}, indent=2, ensure_ascii=False))
    else:
        print(f"Project: {args.project.resolve()}")
        for it in items:
            print(f"{it['status']:4s}  {it['id']}: {it['detail']}")
        print(f"Summary: {counts['PASS']} PASS, {counts['WARN']} WARN, {counts['FAIL']} FAIL, {counts['INFO']} INFO")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
