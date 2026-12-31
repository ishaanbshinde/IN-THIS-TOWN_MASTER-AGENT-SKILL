# EP01 QA REPORT — `ep01_my_family_are_spies` after repair

Date: 2026-12-31. Project: `D:\AI-Shorts\In THis town\projects\ep01_my_family_are_spies`. Report: `out/qa_report_final.json` / `.md`. **Result: PASS — 20/20 checks, `passed: true`.** **[V]**

This replaces the v1.0.0 status ("FAIL 18/20", recorded in the v1 CHANGELOG and old docs). The failures were real and were fixed in the project, not hidden by loosening thresholds: the horror profile still requires first cut ≤ 1.5 s and a phone copy ≤ 30 MB.

---

## 1. What was wrong and what changed

| # | Defect at v1.0.0 | Change made | Result |
|---|---|---|---|
| 1 | `plan.json` had two malformed anchor tokens `family's#1+0.1` (apostrophe in the anchor word plus offset), so the planned cut landed late. | Anchors replaced with `their#1-0.10` (the word actually spoken). | First planned cut now resolves to 1.467 s; shots `s01` (44 frames) and `s02` (56 frames) re-rendered in Studio. |
| 2 | No `style` key in the plan; the horror profile was not the declared threshold source. | `"style": "horror"` added to the plan / project. | QA report shows `style: horror`, thresholds match `style/horror.json`. |
| 3 | Final assembled before the phone copy existed → `phone_540x960.mp4` missing (check #20 failed). | Re-ran `pipeline.py final --approved` (after preview review); assembly produced the phone copy. | `out/phone_540x960.mp4` = 2,110,747 bytes (2.01 MB) ≤ 30 MB. |
| 4 | Old v1 reports mixed into `out/`. | Superseded v1 files moved (not deleted) to `out/_v1_archive_20261231/`. | `out/` now holds only the v2 final artifacts (plus the archive subfolder). |

Changed plan anchors also shifted the measured cut grid; the re-finalised edit has 12 measured cuts (11 planned + 1 unplanned at 1.867 s); the hook (first cut 1.467 s) passes. See `REPAIR-BASELINE.md` items B6–B8.

---

## 2. Final measured QA — 20/20

Report `out/qa_report_final.json` (mode `final`, scene `final_1080x1920.mp4` = 19,117,053 bytes, 21.667 s). Full per-check table:

| # | Check | Measured | Threshold | Result |
|---|---|---|---|---|
| 1 | video stream H.264 | `h264`, 1080×1920, 30 fps, yuv420p | H.264 | PASS |
| 2 | audio stream AAC | `aac`, 48 kHz stereo, 21.656 s | AAC | PASS |
| 3 | 9:16 aspect | 1080×1920 | 9:16 | PASS |
| 4 | 30 fps | 30.0 | 30 ± 0.05 | PASS |
| 5 | pixel format | `yuv420p` | yuv420p | PASS |
| 6 | duration positive | 21.667 s | > 0.5 s | PASS |
| 7 | audio not silent | 0 silences; −16.21 LUFS | > −40 LUFS, < 50 silences | PASS |
| 8 | loudness near target | −16.21 LUFS | −15.0 ± 2.0 LU | PASS |
| 9 | true peak safe | −4.18 dBTP (LRA 3.7) | ≤ −1.0 dBTP | PASS |
| 10 | captions | 33 chunks / 64 words, exact coverage, 0 overlaps, max 3 words/chunk | exact, no overlap, ≤ 3 | PASS |
| 11 | voice WAV exists | 2,079,052 bytes | exists | PASS |
| 12 | audio mix exists | `audio_mix.wav` | exists | PASS |
| 13 | frames not mostly black | 2 fps near-black ratio 0.0 (43 sampled frames) | < 0.35 | PASS |
| 14 | full black ratio | 0.0154 | ≤ 0.35 | PASS |
| 15 | **hook first cut** | **1.467 s** (measured) | **≤ 1.50 s** | **PASS** |
| 16 | median shot | 1.500 s | 1.4–2.4 s | PASS |
| 17 | saturation | 0.615 | 0.18–0.72 | PASS |
| 18 | no unplanned single-frame flash | 0 flashes, 0 unplanned | 0 unplanned | PASS |
| 19 | voice-to-bed ratio | 13.31 dB (bed −29.27 dB, voice −16.99 dB) | ≥ 10 dB | PASS |
| 20 | **phone copy budget** | **2.01 MB** (`out/phone_540x960.mp4`, 2,110,747 bytes) | **exists, ≤ 30 MB** | **PASS** |

Additional measured detail from the report:

| Metric | Value |
|---|---|
| Container | 19,117,053 bytes, 21.667 s, bit rate 7,058,604 bps, 650 video frames |
| Frame sampling | 43 samples: mean brightness 67.18 / 255; min 16.53, max 146.74; mean saturation 0.615; near-black ratio 0.0 |
| Cut analysis | 650 frames decoded; threshold 0.25; flash delta 0.22; 12 cuts at 1.467, 1.867, 3.367, 4.5, 6.867, 8.567, 10.067, 13.567, 15.567, 16.667, 17.767, 19.633 s |
| Shots | durations 1.467, 0.4, 1.5, 1.133, 2.367, 1.7, 1.5, 3.5, 2.0, 1.1, 1.1, 1.866, 2.034 s; median 1.5, mean 1.667, min 0.4, max 3.5 s |
| Planned vs measured | 11 planned cuts, 11 matched, 0 missed, 1 unplanned (1.867 s) |
| Voice | imported `narration_original.wav`, `en-US-BrianNeural`, pitch −3 Hz, rate 1.0×, speech 20.156 s, 64 words, 3.18 w/s, longest pause 0.66 s |
| Voice-to-bed windows | 303 active of 433 windows; median window ratio 13.46 dB |
| Contact sheets | `out/qa_contact_sheet_final.jpg`, `out/qa_shots_final.jpg` (13/13 shots), `out/qa_hook_final.jpg` (13 frames every 0.25 s) |

---

## 3. Artifacts in `out/`

| File | Size (bytes) | Note |
|---|---|---|
| `final_1080x1920.mp4` | 19,117,053 | Final deliverable, 1080×1920 |
| `phone_540x960.mp4` | 2,110,747 | Phone copy, 2.01 MB |
| `preview_540x960.mp4` | 2,607,475 | Preview used for the approval step |
| `qa_report_final.json` / `.md` | 6,025 / 1,922 | 20/20 PASS |
| `qa_report_preview.json` / `.md` | 3,551 / 989 | Preview checks |
| `qa_contact_sheet_final.jpg`, `qa_shots_final.jpg`, `qa_hook_final.jpg` | 114,584 / 225,586 / 147,657 | Visual review sheets |
| `stills_sheet.jpg`, `final_review.jpg` | 75,201 / 310,990 | Review images |
| `_v1_archive_20261231/` | 11 files | Superseded v1 outputs/reports, kept |

`out/` also contains `assemble_final.json`, `assemble_preview.json` (assembly timings/config).

---

## 4. Honest reading of this result

- QA is a **measured floor** (20 checks); it does not judge storytelling, acting or taste. The contact sheets exist for the owner's visual review.
- Render speed remains the low-end bottleneck: ~1 fps capture (see `HARDWARE-BENCHMARK.md`). The 100 re-rendered frames took ~287 s (44 frames + 56 frames across two shots plus warm-up); final assembly reused frames.
- One unplanned cut at 1.867 s is within plan tolerances (not a flash) and is recorded in the report.
- No thresholds were edited to make the episode pass.
