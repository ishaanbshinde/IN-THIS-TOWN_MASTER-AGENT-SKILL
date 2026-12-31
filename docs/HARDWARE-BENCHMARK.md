# HARDWARE BENCHMARK — measured on the 4 GB laptop (2026-12-31)

Every number below is from `toolkit/benchmark.py` run on this machine; raw data is `D:\AI-Shorts\In THis town\benchmarks\benchmark_latest.json` (schema `ittown.benchmark.v1`). Nothing is estimated or copied from a spec sheet. The benchmark was run with Roblox Studio idle (not closed) and no other heavy job.

---

## 1. Test machine (read from the benchmark JSON)

| Field | Value |
|---|---|
| CPU | Intel Core i3-4005U @ 1.70 GHz (4 logical threads; `Intel64 Family 6 Model 69 Stepping 1`) |
| RAM | 4,028 MB total; 666 MB available at freeze; 83% load |
| OS / Python | Windows 10 (10.0.19045); Python 3.12.10 |
| Project drive | D: 472.4 GB total, 292.85 GB free at freeze; HDD |
| FFmpeg | `D:\Apps\Tools\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe`, 9.1-full_build (gyan.dev) |
| Screenshot time | 2026-12-31T12:01:03 (local) |
| Studio | Roblox Studio build `version-0f7d2691d8c34f57` installed and connected during the stills/verify work; idle during benchmarks |

---

## 2. Measured results

| Test | What was run | Measured | Derived |
|---|---|---|---|
| CPU single-thread loop | 6,000,000 Python integer iterations | 3.834 s (checksum 12,000,001) | **1,565,049 iter/s** |
| Sequential disk | 128 MB write then read on D: | write 1.68 s, read 0.24 s | **write 76.2 MB/s**, **read 540.0 MB/s** (read partly from cache) |
| FFmpeg encode 1080×1920 | 240 synthetic frames, H.264, `preset veryfast`, CRF 20 | 10.55 s, output 7.38 MB | **22.74 fps** |
| FFmpeg encode 540×960 | 240 frames, same settings | 3.41 s, output 1.86 MB | **70.28 fps** |
| Pillow overlay 1080×1920 | 60 frames: copy + caption text draw + raw RGB bytes | 2.25 s | **26.62 fps** (copy/caption only; assembly adds FFmpeg encode time) |

### Studio frame capture (real render logs, not synthetic)

`studio_render_capture` reads every render job in `projects/*/logs/runlog.jsonl` where `rendered > 0` and `elapsed_s > 0`. Two real jobs exist on this machine (both ep01 preview capture at viewport 1096×429, quality 21):

| Job | Frames | Elapsed | FPS | s / frame |
|---|---|---|---|---|
| `ep01_my_family_are_spies` preview @ 2026-12-17 23:20:01 | 70 | 74.34 s | 0.942 | 1.062 |
| `ep01_my_family_are_spies` preview @ 2026-12-17 23:29:56 | 70 | 70.67 s | 0.991 | 1.010 |
| **Aggregate** | **140** | **145.0 s** | **0.965** | **1.036** |

**Bottleneck: Studio `screen_capture` (~1 fps), not encoding (~23 fps), not disk.** A 60 s 30 fps short (1,800 frames) is therefore roughly 30–35 minutes of Studio capture on this laptop; encoding adds only ~80 s at 1080×1920.

The ep01 repair re-rendered 100 frames (`render.py --shots s01,s02`: 44 + 56 frames). At the measured ~1 fps capture rate plus Studio foregrounding/warm-up this is roughly 2–5 minutes; unlike the full-job preview runs, per-shot renders were not added to `runlog.jsonl`.

Recorded full-job costs from `runlog.jsonl` (same project): final assembly of 650 frames at 1080×1920 CRF 18 took **175.75 s** on 2026-12-31 (includes caption overlay + FFmpeg encode + phone copy); preview assembly of 650 frames at 540×960 CRF 24 took **47.97 s** on 2026-12-17. A final that skips frame rendering (`rendered: 0`, `skipped: 650`) still spent **9.13 s** checking/foregrounding Studio.

---

## 3. What the numbers mean for planning

| Budget item | Planning number | Basis |
|---|---|---|
| Hook/story iteration | Use plan lint + `--gate` + stills; never burn capture time on unchecked plans. | capture ~1 fps |
| Preview render (540×960, partial) | Frames needed × ~1.0 s + warm-up ≈ 10–20 s per job + assembly 3–10 s | measured capture + encode |
| Full 60 s short | 1,800 frames ≈ 31 min capture + ~1–2 min assembly/QA | measured |
| Full 20 s short | 650 frames ≈ 11 min capture + assembly | measured |
| Phone copy | FFmpeg 540×960 encode of 240 frames takes 3.41 s → a 650-frame copy ≈ 10 s, output ~2 MB | measured (ep01 phone copy is 2.11 MB) |
| Memory headroom | Only ~0.7 GB free with Studio open → run one heavy stage at a time; no local LLM/ASR alongside Studio. | memory reading |

---

## 4. Re-run

```powershell
cd "D:\AI-Shorts\In THis town"
python toolkit\benchmark.py                       # full (~1–2 min), writes benchmarks\benchmark_*.json + benchmark_latest.json
python toolkit\benchmark.py --quick --json-out D:\temp\bench.json
python toolkit\benchmark.py --frames              # also measures a real Studio still-render window (needs Studio open)
```

From the skill package: `python scripts\benchmark.py --quick` calls the project toolkit with portable path resolution.

The integration test runs `benchmark.py --quick` as step 15 and reports its own measured pass/fail (see `FINAL-ENGINEERING-REPORT.md`).
