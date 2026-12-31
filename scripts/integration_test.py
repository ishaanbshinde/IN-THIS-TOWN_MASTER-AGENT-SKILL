#!/usr/bin/env python3
"""16-step integration test for the IN THIS TOWN master skill + runtime toolkit.

Design goals:
  * Every step executes a real command and records its measured result; no step
    is hard-coded to pass. Missing optional tools or unavailable external
    services produce SKIP/WARN only where the feature is genuinely optional.
  * Lightweight: no full video render and no Studio page reload. Steps that need
    Studio (5) expect Roblox Studio to be open with the project place, as for
    any render work; everything else runs without Studio.
  * Temporary artifacts stay under <project>/benchmarks/_integration_tmp/ (D:).

Steps:
   1 package_validate        validate_skill.py passes on this package
   2 env_and_paths           ittown_env resolves project root + key paths exist
   3 doctor_readonly         scripts/doctor.py exit 0, no FAIL
   4 runtime_toolkit         every REQUIRED_TOOLKIT module present in project
   5 studio_live_doctor      toolkit/pipeline.py doctor ok + capabilities_match
   6 capabilities_registry   studio/capabilities.json counts + schema
   7 face_pack               toolkit/faces.py --check (local + Studio textures)
   8 style_profiles          5 style JSONs parse with qa thresholds + phone_copy_mb
   9 plan_lint               toolkit/plan_lint.py passes for ep01 (or --plan-project)
  10 character_profiles      toolkit/characters.py validate + compiled bridge file
  11 character_glb           check_glb + validate_character on characters/doctor.glb
  12 sculta_roundtrip        sculta_character.py build of a non-canon fixture + validation
  13 blockbench_prop         Blockbench exe present + blockbench_prop.py list runs
  14 ep01_qa_evidence        ep01 final QA report: passed, 20 checks, hook + phone copy + files
  15 benchmark_quick         toolkit/benchmark.py --quick writes a measured report
  16 install_dry_run         install_skill.py --dry-run preflight succeeds

Usage:
  python scripts/integration_test.py [--project DIR] [--json-out PATH] [--skip-benchmark]
Exit code 0 when no step FAILed (SKIP allowed and reported separately).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ittown_env import blockbench_exe, project_root  # noqa: E402
from doctor import REQUIRED_TOOLKIT  # noqa: E402

PACKAGE = HERE.parent
TOTAL_STEPS = 16


def _run(args: list[str], timeout: int = 1800, cwd: Path | None = None) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    try:
        r = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, cwd=str(cwd) if cwd else None)
        return r.returncode, r.stdout, r.stderr, time.perf_counter() - t0
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout}s", time.perf_counter() - t0


def _json_stdout(out: str):
    out = (out or "").strip()
    i, j = out.find("{"), out.rfind("}")
    if i >= 0 and j > i:
        try:
            return json.loads(out[i:j + 1])
        except Exception:
            return None
    return None


def _tail(text: str, n: int = 260) -> str:
    return (text or "").strip()[-n:]


def run_all(project: Path, skip_benchmark: bool = False) -> dict:
    tmp_root = project / "benchmarks" / "_integration_tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)
    run_tmp = Path(tempfile.mkdtemp(prefix="itt_int_", dir=str(tmp_root)))
    results: list[dict] = []

    def add(step: int, sid: str, status: str, detail: str, elapsed: float = 0.0, data=None) -> None:
        results.append({"step": step, "id": sid, "status": status, "detail": detail, "elapsed_s": round(elapsed, 2),
                        **({"data": data} if data is not None else {})})

    # 1 ---------------------------------------------------------------- package_validate
    rc, out, err, dt = _run([str(HERE / "validate_skill.py"), "--root", str(PACKAGE), "--json"])
    rep = _json_stdout(out) or {}
    add(1, "package_validate", "PASS" if rc == 0 and rep.get("ok") else "FAIL",
        f"ok={rep.get('ok')} errors={len(rep.get('errors') or [])} warnings={len(rep.get('warnings') or [])}", dt,
        data={"errors": rep.get("errors"), "warnings": rep.get("warnings")})

    # 2 ---------------------------------------------------------------- env_and_paths
    needed = [project / "toolkit" / "pipeline.py", project / "toolkit" / "config.json", project / "style", project / "studio", project / "series"]
    missing = [str(p) for p in needed if not p.exists()]
    add(2, "env_and_paths", "PASS" if project.is_dir() and not missing else "FAIL",
        f"project={project}; missing={missing}", data={"project": str(project)})

    # 3 ---------------------------------------------------------------- doctor_readonly
    rc, out, err, dt = _run([str(HERE / "doctor.py"), "--project", str(project), "--json"])
    doc = _json_stdout(out) or {}
    counts = doc.get("counts") or {}
    fails = [i["id"] for i in doc.get("items", []) if i.get("status") == "FAIL"]
    add(3, "doctor_readonly", "PASS" if rc == 0 and not fails else "FAIL",
        f"rc={rc} PASS={counts.get('PASS')} WARN={counts.get('WARN')} FAIL={counts.get('FAIL')} INFO={counts.get('INFO')} fails={fails}", dt)

    # 4 ---------------------------------------------------------------- runtime_toolkit
    missing_mods = [m for m in REQUIRED_TOOLKIT if not (project / "toolkit" / m).is_file()]
    add(4, "runtime_toolkit", "PASS" if not missing_mods else "FAIL",
        f"{len(REQUIRED_TOOLKIT) - len(missing_mods)}/{len(REQUIRED_TOOLKIT)} modules present" + (f"; missing={missing_mods}" if missing_mods else ""))

    # 5 ---------------------------------------------------------------- studio_live_doctor
    rc, out, err, dt = _run([str(project / "toolkit" / "pipeline.py"), "doctor"], timeout=180, cwd=project)
    live = _json_stdout(out) or {}
    chk = live.get("checks") or {}
    live_ok = rc == 0 and live.get("ok") is True and chk.get("capabilities_match") is True
    add(5, "studio_live_doctor", "PASS" if live_ok else "FAIL",
        f"rc={rc} ok={live.get('ok')} studio_connected={chk.get('studio_connected')} capabilities_match={chk.get('capabilities_match')} "
        f"places={chk.get('studio_places')} moods={len(chk.get('studio_moods') or [])} faces_ok={chk.get('faces_ok')}"
        + ("" if live_ok else f" | {_tail(err or out)}"), dt)

    # 6 ---------------------------------------------------------------- capabilities_registry
    caps_p = project / "studio" / "capabilities.json"
    try:
        caps = json.loads(caps_p.read_text(encoding="utf-8"))
        ok6 = (caps.get("schema") == "ittown.studio.capabilities.v1" and len(caps.get("places") or []) >= 9
               and len(caps.get("moods") or []) >= 9 and len(caps.get("cast_presets") or []) >= 5
               and len(caps.get("expressions") or []) == 19)
        add(6, "capabilities_registry", "PASS" if ok6 else "FAIL",
            f"places={len(caps.get('places') or [])} moods={len(caps.get('moods') or [])} presets={len(caps.get('cast_presets') or [])} expressions={len(caps.get('expressions') or [])}")
    except Exception as exc:  # noqa: BLE001
        add(6, "capabilities_registry", "FAIL", f"cannot read {caps_p}: {exc}")

    # 7 ---------------------------------------------------------------- face_pack
    rc, out, err, dt = _run([str(project / "toolkit" / "faces.py"), "--check"], timeout=120, cwd=project)
    last = _tail(out.splitlines()[-1] if out.strip() else (err or ""), 200)
    add(7, "face_pack", "PASS" if rc == 0 else "FAIL", f"rc={rc} {last}", dt)

    # 8 ---------------------------------------------------------------- style_profiles
    style_ids = ["horror", "sad", "rant", "sigma", "series"]
    style_rows = {}
    for sid in style_ids:
        p = project / "style" / f"{sid}.json"
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            qa = d.get("qa") or {}
            style_rows[sid] = {
                "ok": bool(qa) and float((qa.get("phone_copy_mb") or 0)) <= 30,
                "first_cut_max_s": qa.get("first_cut_max_s"),
                "sat": qa.get("saturation_range") or qa.get("mean_saturation_range"),
                "max_black": qa.get("max_black_frame_ratio") or qa.get("black_ratio_max"),
                "phone_copy_mb": qa.get("phone_copy_mb"),
            }
        except Exception as exc:  # noqa: BLE001
            style_rows[sid] = {"ok": False, "error": str(exc)}
    ok8 = all(v.get("ok") for v in style_rows.values())
    add(8, "style_profiles", "PASS" if ok8 else "FAIL", "; ".join(f"{k}:{'ok' if v.get('ok') else 'BAD'}" for k, v in style_rows.items()), data=style_rows)

    # 9 ---------------------------------------------------------------- plan_lint
    lint_proj = project / "projects" / "ep01_my_family_are_spies"
    rc, out, err, dt = _run([str(project / "toolkit" / "plan_lint.py"), str(lint_proj)], timeout=120, cwd=project)
    lj = _json_stdout(out) or {}
    add(9, "plan_lint", "PASS" if rc == 0 and lj.get("ok") else "FAIL",
        f"project={lint_proj.name} ok={lj.get('ok')} places={lj.get('places')} moods={lj.get('moods')} errors={lj.get('errors')}", dt)

    # 10 ---------------------------------------------------------------- character_profiles
    rc, out, err, dt = _run([str(project / "toolkit" / "characters.py"), "validate"], timeout=120, cwd=project)
    cj = _json_stdout(out) or {}
    profs = [p.get("id") for p in cj.get("profiles") or [] if p.get("ok")]
    compiled = (project / "studio" / "cast_profiles.luau").is_file()
    add(10, "character_profiles", "PASS" if rc == 0 and cj.get("ok") and compiled else "FAIL",
        f"rc={rc} valid_profiles={profs} cast_profiles_luau_present={compiled}", dt)

    # 11 ---------------------------------------------------------------- character_glb
    glb = PACKAGE / "characters" / "doctor.glb"
    rc, out, err, dt = _run([str(HERE / "check_glb.py"), str(glb), "--expect-nodes", "Head,Torso,ArmL,ArmR,LegL,LegR", "--max-triangles", "8000", "--json"])
    gj = _json_stdout(out) or {}
    rc2, out2, err2, dt2 = _run([str(HERE / "validate_character.py"), "--glb", str(glb), "--source", str(PACKAGE / "characters" / "doctor.sculta"), "--json"])
    vj = _json_stdout(out2) or {}
    add(11, "character_glb", "PASS" if rc == 0 and gj.get("ok") and rc2 == 0 and vj.get("ok") else "FAIL",
        f"check_glb ok={gj.get('ok')} tris={gj.get('total_triangles')} bytes={gj.get('size_bytes')}; validate_character ok={vj.get('ok')} checks={vj.get('checks')}",
        dt + dt2)

    # 12 ---------------------------------------------------------------- sculta_roundtrip
    sculta = Path(os.environ.get("SCULTA_EXE", r"D:\Apps\sculta\bin\sculta.exe"))
    if not sculta.is_file():
        add(12, "sculta_roundtrip", "SKIP", f"sculta not found at {sculta} (optional character build tool)")
    else:
        fixture = {
            "schema": "ittown.character_profile.v1", "id": "integration_fixture", "display_name": "Integration Fixture",
            "status": "test_fixture", "canon": False, "rig": "r6", "gender": "m",
            "skin": [214, 176, 146], "torso": [52, 70, 92], "arms": [52, 70, 92],
            "legs": [32, 34, 42], "shoes": [16, 16, 20], "hairColor": [34, 28, 24],
            "hairStyle": "short", "accent": [196, 150, 70], "scale": 1.0,
            "notes": "Non-canon fixture generated by integration_test.py; not the permanent protagonist.",
        }
        fp = run_tmp / "integration_fixture.json"
        fp.write_text(json.dumps(fixture, indent=2), encoding="utf-8")
        out_dir = run_tmp / "fixture_build"
        rc, out, err, dt = _run([str(HERE / "sculta_character.py"), "build", "--profile", str(fp), "--out-dir", str(out_dir)], timeout=300)
        rep12 = _json_stdout(out) or {}
        val = rep12.get("validation") or {}
        glb12 = out_dir / "integration_fixture.glb"
        add(12, "sculta_roundtrip", "PASS" if rc == 0 and rep12.get("ok") and glb12.is_file() and val.get("ok") else "FAIL",
            f"rc={rc} build_ok={rep12.get('ok')} glb={glb12.name if glb12.is_file() else None} "
            f"tris={(val.get('stats') or {}).get('triangles')} previews={[(p.get('view'), p.get('ok')) for p in rep12.get('previews') or []]} "
            f"validation_ok={val.get('ok')} {_tail(err, 160)}", dt)

    # 13 ---------------------------------------------------------------- blockbench_prop
    bb = blockbench_exe()
    rc, out, err, dt = _run([str(HERE / "blockbench_prop.py"), "list", "--project", str(project)], timeout=60)
    lj13 = _json_stdout(out) or {}
    bb_ok = bb.is_file()
    add(13, "blockbench_prop", "PASS" if bb_ok and rc == 0 and lj13.get("ok") is True else ("SKIP" if not bb_ok else "FAIL"),
        f"blockbench_exe={bb if bb_ok else 'NOT FOUND (' + str(bb) + ')'} size_mb={round(bb.stat().st_size / 1048576, 1) if bb_ok else None}; "
        f"catalog_list_rc={rc} registered_props={lj13.get('count', 0)}")

    # 14 ---------------------------------------------------------------- ep01_qa_evidence
    ep = project / "projects" / "ep01_my_family_are_spies"
    qa_p = ep / "out" / "qa_report_final.json"
    try:
        q = json.loads(qa_p.read_text(encoding="utf-8"))
        checks = q.get("checks") or {}
        passed_n = sum(1 for v in checks.values() if v)
        profile = json.loads((project / "style" / f"{q.get('style', 'horror')}.json").read_text(encoding="utf-8"))
        first_cut_lim = float((profile.get("qa") or {}).get("first_cut_max_s") or 1.5)
        phone_mb_lim = float((profile.get("qa") or {}).get("phone_copy_mb") or 30)
        first_cut = float((q.get("cuts") or {}).get("first_cut_s") or 99)
        final_mp4 = ep / "out" / "final_1080x1920.mp4"
        phone_mp4 = ep / "out" / "phone_540x960.mp4"
        phone_mb = phone_mp4.stat().st_size / 1e6 if phone_mp4.is_file() else 999
        ok14 = (q.get("passed") is True and passed_n == len(checks) and len(checks) == 20
                and first_cut <= first_cut_lim + 1e-6 and phone_mb <= phone_mb_lim and final_mp4.is_file() and phone_mp4.is_file())
        add(14, "ep01_qa_evidence", "PASS" if ok14 else "FAIL",
            f"passed={q.get('passed')} checks={passed_n}/{len(checks)} first_cut_s={first_cut} (max {first_cut_lim}) "
            f"phone_copy_mb={round(phone_mb, 2)} (max {phone_mb_lim}) final_mp4={final_mp4.is_file()} phone_mp4={phone_mp4.is_file()} "
            f"duration_s={(q.get('container') or {}).get('duration_s')} style={q.get('style')}",
            data={"report": str(qa_p), "generated_by": "toolkit/pipeline.py final (separate earlier run)"})
    except Exception as exc:  # noqa: BLE001
        add(14, "ep01_qa_evidence", "FAIL", f"cannot read ep01 QA evidence: {exc}")

    # 15 ---------------------------------------------------------------- benchmark_quick
    if skip_benchmark:
        add(15, "benchmark_quick", "SKIP", "--skip-benchmark was passed")
    else:
        bench_out = run_tmp / "benchmark_quick.json"
        rc, out, err, dt = _run([str(project / "toolkit" / "benchmark.py"), "--quick", "--json-out", str(bench_out)], timeout=900, cwd=project)
        bj = {}
        if bench_out.is_file():
            try:
                bj = json.loads(bench_out.read_text(encoding="utf-8"))
            except Exception:
                bj = {}
        ok15 = rc == 0 and bj.get("schema") == "ittown.benchmark.v1" and (bj.get("ffmpeg_encode_1080x1920") or {}).get("ok") is True
        add(15, "benchmark_quick", "PASS" if ok15 else "FAIL",
            f"rc={rc} schema={bj.get('schema')} cpu={(bj.get('system') or {}).get('cpu_name')} "
            f"ffmpeg_1080={(bj.get('ffmpeg_encode_1080x1920') or {}).get('fps')} fps "
            f"disk_write={(bj.get('disk_sequential') or {}).get('write_mb_s')} MB/s report={bench_out}", dt)

    # 16 ---------------------------------------------------------------- install_dry_run
    skills_tmp = run_tmp / "dryrun_skills"
    rc, out, err, dt = _run([str(HERE / "install_skill.py"), "--package", str(PACKAGE), "--skills-dir", str(skills_tmp), "--dry-run"], timeout=120)
    ok16 = rc == 0 and "Dry run" in (out or "")
    add(16, "install_dry_run", "PASS" if ok16 else "FAIL", f"rc={rc} {_tail(out or err, 180)}", dt)

    counts = {s: sum(1 for r in results if r["status"] == s) for s in ("PASS", "FAIL", "SKIP")}
    return {
        "schema": "ittown.integration_test.v1",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "project": str(project),
        "package": str(PACKAGE),
        "total_steps": TOTAL_STEPS,
        "executed": len(results),
        "counts": counts,
        "ok": counts["FAIL"] == 0 and len(results) == TOTAL_STEPS,
        "all_pass": counts["PASS"] == TOTAL_STEPS,
        "tmp_dir": str(run_tmp),
        "steps": results,
    }


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="16-step integration test for the ITTown master skill")
    ap.add_argument("--project", default=None)
    ap.add_argument("--json-out", type=Path, default=None)
    ap.add_argument("--skip-benchmark", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    project = project_root(args.project)
    rep = run_all(project, skip_benchmark=args.skip_benchmark)
    out_path = args.json_out or (project / "benchmarks" / "integration_test_report.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"Integration test: {rep['package']}")
        print(f"Project         : {rep['project']}")
        for r in rep["steps"]:
            print(f"{r['step']:2d}. {r['status']:4s} {r['id']:22s} {r['detail'][:210]}")
        print(f"Summary         : {rep['counts']['PASS']} PASS, {rep['counts']['FAIL']} FAIL, {rep['counts']['SKIP']} SKIP "
              f"(of {rep['total_steps']}) | ok={rep['ok']} all_pass={rep['all_pass']}")
        print(f"Report          : {out_path}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
