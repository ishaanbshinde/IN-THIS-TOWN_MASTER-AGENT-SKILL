#!/usr/bin/env python3
"""Run the real, measured low-end hardware benchmark for this project.

Thin, portable wrapper around <project>/toolkit/benchmark.py. Every number is
measured live on the running machine (no estimates). Reports are written to
<project>/benchmarks/benchmark_<timestamp>.json and benchmark_latest.json.

Usage:
  python scripts/benchmark.py [--project DIR] [--quick] [--frames 240] [--json-out PATH] [--print-json]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ittown_env import project_root  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Measured hardware benchmark wrapper")
    ap.add_argument("--project", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args(argv)
    project = project_root(args.project)
    mod = project / "toolkit" / "benchmark.py"
    if not mod.is_file():
        print(f"FAIL  benchmark module missing in project: {mod}")
        return 1
    cmd = [sys.executable, str(mod), "--frames", str(args.frames)]
    if args.quick:
        cmd.append("--quick")
    if args.json_out:
        cmd += ["--json-out", str(args.json_out)]
    proc = subprocess.run(cmd, cwd=str(project))
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
