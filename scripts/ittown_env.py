"""Shared path/config resolution for the IN THIS TOWN master-skill scripts.

Nothing here is machine-locked: every script accepts ``--project`` and falls
back to, in order:

  1. --project argument
  2. environment variable ITTOWN_PROJECT
  3. ``ittown.project.json`` next to the skill folder (optional, not shipped)
  4. the documented default ``D:\\AI-Shorts\\In THis town``

Everything must stay on D: — callers never write under C:\\Users.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PROJECT = Path(r"D:\AI-Shorts\In THis town")
LOCAL_POINTER = SKILL_DIR / "ittown.project.json"


def project_root(explicit: str | os.PathLike | None = None) -> Path:
    """Resolve the runtime toolkit/project root without hard-coding it into logic."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("ITTOWN_PROJECT")
    if env:
        candidates.append(Path(env))
    if LOCAL_POINTER.is_file():
        try:
            data = json.loads(LOCAL_POINTER.read_text(encoding="utf-8"))
            if data.get("project_root"):
                candidates.append(Path(data["project_root"]))
        except Exception:
            pass
    candidates.append(DEFAULT_PROJECT)
    for c in candidates:
        if c.is_dir():
            return c.resolve()
    return candidates[0]


def toolkit_path(root: Path, script: str) -> Path:
    return root / "toolkit" / script


def load_config(root: Path) -> dict:
    p = root / "toolkit" / "config.json"
    if not p.is_file():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def sculta_exe(root: Path | None = None) -> Path:
    env = os.environ.get("SCULTA_EXE")
    if env:
        return Path(env)
    return Path(r"D:\Apps\sculta\bin\sculta.exe")


def blockbench_exe() -> Path:
    env = os.environ.get("BLOCKBENCH_EXE")
    if env:
        return Path(env)
    return Path(r"D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe")


def run_toolkit(root: Path, script: str, args: list[str], timeout: int = 7200) -> subprocess.CompletedProcess:
    """Run one toolkit module (e.g. pipeline.py) with the project as cwd."""
    cmd = [sys.executable, str(toolkit_path(root, script))] + args
    return subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
