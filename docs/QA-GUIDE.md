# QA GUIDE — gates, measured checks, current results, failure playbook

Status date: 2026-12-31. Source of truth for formulas: `toolkit/qa.py` and `toolkit/story_plan.py` in the project (re-read when building this package). Tags: **[V]** verified, **[I]** inference, **[A]** assumption, **[E]** open.

---

## 1. Quality philosophy

1. **Measure the finished file, not the intention.** `qa.py` probes the encoded MP4 and reads the project artifacts (`words.json`, `captions.json`, `voice.wav`, `audio_mix.wav`, `plan_resolved.json`, `voice_meta.json`). It does not trust plan values for measured cuts/saturation.
2. **Gates before pixels are cheap.** `pipeline.py plan` warnings and `pipeline.py plan --gate` (composition projection + reverse-seek determinism in Studio) run before rendering; stills (`pipeline.py stills --times …`) catch framing and face errors before minutes of frame capture.
3. **A result is "done" only when QA passes or every failure is explained and explicitly accepted by the owner.** Failed checks are never hidden or re-labelled.
4. **Preview approval is mandatory.** `pipeline.py final` refuses to run without `--approved`. Show the owner the preview, QA report and contact sheets first.
5. **Profiles change thresholds.** Always compare a report against the profile shown in the report itself (`style`, `thresholds`), not against an older report.

---

## 2. Gates and their order

| Gate | Command | What it catches | Cost |
|---|---|---|---|
| **Preflight doctor** | `python toolkit/pipeline.py doctor` | Missing Python deps, FFmpeg, Studio MCP path, config issues | seconds, read-only |
| **Plan validation** | `python toolkit/pipeline.py plan <project>` | Bad durations, unknown actors, missing `why`, profile pacing/share/wps/black/flash warnings | seconds |
| **Pre-pixel gate (optional, needs open Studio)** | `python toolkit/pipeline.py plan <project> --gate` | 9:16 composition projection, non-deterministic reverse-seek state | seconds–minute in Studio |
| **Stills review** | `python toolkit/pipeline.py stills <project> --times 0,1.5,3` | Framing, face/texture warm-up, lighting, caption placement in samples | partial render |
| **Preview QA** | `pipeline.py preview <project> --seconds N` or `qa.py --mode preview` | 19 measured checks on 540×960 preview | preview assembly + QA |
| **Owner approval** | human sign-off | Whether the story/look is good | — |
| **Final assembly + QA** | `pipeline.py final <project> --approved` or `qa.py --mode final` | 20 measured checks including phone copy budget | final assembly + QA |

### Plan validator rules (`story_plan.py`) — **[V]** read

- **Errors:** non-positive shot duration; unknown actor referenced in a station.
- **Warnings:** missing `why`; `hold` on a profile whose `allow_holds` is false; static single station longer than `static_max_s`; close-up directly after close-up; late first shot; short last shot; plus profile gates for hook cut, duration band, median/min/max shot length, close-up share, two-shot share, moving-camera share, voice wps, flash count and black/fade ratio.
- Resolve anchor-based times through `pipeline.py plan` → `plan_resolved.json`; never hand-edit that file.

### Pre-pixel gate (`gate.py`) — **[V]** code exists, results depend on the open Studio scene

- Projects 9:16 composition (visible actors, head share) without capturing pixels.
- Checks reverse-seek determinism by seeking to a time twice and comparing scene state.
- Requires a live Studio session; if Studio is not connected, fix Studio first (see `ARCHITECTURE.md` §10).

---

## 3. The 20 measured QA checks (`qa.py`)

`run_qa(project_dir, video_path, mode="preview"|"final")` writes `out/qa_report_<mode>.json` + `.md`, `qa_contact_sheet_<mode>.jpg`, `qa_shots_<mode>.jpg`, `qa_hook_<mode>.jpg`. **Preview runs 19 checks; final adds check #20.** **[V]** code read + ep01/test_two_sentence reports.

| # | Check key | Pass condition (exact from `qa.py`) | Mode |
|---|---|---|---|
| 1 | `video_stream_h264` | A video stream exists with codec `h264` | both |
| 2 | `audio_stream_aac` | An audio stream exists with codec `aac` | both |
| 3 | `resolution_9_16` | `abs(width/height − 9/16) < 0.01` | both |
| 4 | `fps_30` | `abs(fps − 30.0) < 0.05` | both |
| 5 | `pix_fmt_yuv420p` | Video pixel format is `yuv420p` | both |
| 6 | `duration_positive` | Container duration > 0.5 s | both |
| 7 | `audio_not_silent` | `silence_count < 50` and measured integrated loudness > −40 LUFS | both |
| 8 | `loudness_near_target` | `abs(input_i − profile.audio.lufs_target) ≤ 2.0 LU` | both |
| 9 | `true_peak_safe` | `input_tp ≤ profile.audio.tp_max + 0.5` (default −1.5 → ceiling −1.0 dBTP) | both |
| 10 | `captions_ok` | `words.json` + `captions.json` exist; flattened caption words equal spoken words exactly; no overlapping chunks (`chunks[i].s ≥ chunks[i-1].e − 1e-4`); max words per chunk ≤ profile `captions.max_words` | both |
| 11 | `voice_wav_exists` | `voice.wav` exists in project | both |
| 12 | `audio_mix_exists` | `audio_mix.wav` exists in project | both |
| 13 | `frames_not_mostly_black` | 2 fps sampled `near_black_frame_ratio < max(0.35, profile.qa.max_black_ratio)` | both |
| 14 | `full_black_ratio_within_profile` | full-frame near-black ratio (<0.05 luma) ≤ `profile.qa.max_black_ratio` | both |
| 15 | `hook_first_cut_within_profile` | first detected cut ≤ `profile.qa.first_cut_max_s` + 1e-6 (or no cut and duration ≤ limit) | both |
| 16 | `median_shot_within_profile` | measured median shot within `profile.camera.median_shot_s` ± 0.05 s | both |
| 17 | `saturation_within_profile` | mean sampled frame saturation within `profile.qa.median_sat_range` (inclusive) | both |
| 18 | `no_unplanned_single_frame_flash` | no unplanned flashes when `profile.qa.flash_fail` is true | both |
| 19 | `voice_to_bed_ratio_ok` | voice-to-mix analysis ok and `voice_to_bed_db ≥ profile.qa.voice_bed_min_db` (default 10.0 dB) | both |
| 20 | `phone_copy_within_budget` | `out/phone_540x960.mp4` exists and size ≤ `profile.qa.phone_copy_mb` (30 MB) | **final only** |

Additional measured evidence written to the report even where it is not a pass/fail check: container/stream details, loudness LRA, sampled brightness/saturation, cut count vs plan, missed/unplanned cuts, shot durations, flashed frames, caption chunk/word stats, `within_duration`, voice engine/rate/wps, contact sheet paths. **[V]** report keys inspected.

Notes:

- `qa.py` CLI prints selected JSON; the Markdown/JSON reports are the authoritative artifacts.
- A final assembled *without* `--phone` leaves `phone_540x960.mp4` absent → check 20 fails with `"phone_540x960.mp4 missing (run assemble final with --phone)"`.
- The check for planned flashes uses the resolved plan; flashes present in the plan are allowed up to plan rules, flashes added by encoding/assembly are "unplanned".
- Changing `story.first_cut_max_s` alone is not enough: QA reads `qa.first_cut_max_s` first, then falls back to `story.first_cut_max_s`.
- `profile.look.post_limits.black_max` is a plan-side guide; QA uses `qa.max_black_ratio` (they are not always identical, e.g. horror look 0.15 vs QA 0.35).

---

## 4. Current measured results (2026-12-31)

### 4.1 `test_two_sentence` — integration test, PASS

| Item | Value |
|---|---|
| Preview | **PASS**, `projects/test_two_sentence/out/preview_540x960.mp4` |
| Final | **PASS**, 7.40 s, 1080×1920 @ 30.00 fps, 7,061 KB, 7,230,585 bytes |
| Loudness | −15.95 LUFS (target −15.0), TP −4.39 dBTP, LRA 2.0 |
| Frames | 15 sampled, mean brightness 52.11, mean saturation 0.601, near-black ratio 0.0 |
| Captions | 12 chunks, 32 words, exact coverage, 0 overlaps |
| Voice | `edge-tts:en-US-BrianNeural`, rate 1.35×, speech 6.813 s, 4.7 w/s |
| Assembly | 222 frames; final assembly 56.3 s when frames reused |

Source: `projects/test_two_sentence/out/qa_report_final.md` / `.json` and `docs/FINAL-REPORT.md`. **[V]** Earlier-style report labels loudness check `loudness_near_minus15`; current code key is `loudness_near_target`.

### 4.2 `ep01_my_family_are_spies` — FIXED in v2.0.0; now PASS 20/20 (v1 FAIL 18/20 kept below as history)

> **v2.0.0 update:** the two failures below were fixed in the project (plan anchors `their#1-0.10`, `style: horror`, shots s01/s02 re-rendered, final re-assembled with the phone copy). Current result: **PASS 20/20**, first cut 1.467 s, phone copy 2,110,747 bytes, 19,117,053-byte final. Full evidence: `EP01-QA-REPORT.md`. The table below records the *v1* state and is kept for history only.

Re-ran `python toolkit/qa.py projects/ep01_my_family_are_spies --video projects/ep01_my_family_are_spies/out/final_1080x1920.mp4 --mode final` on 2026-12-31 (v1 state). **[V]**

| Metric | Measured | Threshold | Result |
|---|---|---|---|
| Duration / format | 21.67 s, 1080×1920 @ 30 fps, H.264 yuv420p + AAC 48 kHz stereo, 18,658 KB | — | — |
| Loudness | −16.21 LUFS, TP −4.18 dBTP, LRA 3.7 | target −15.0 ±2.0, TP ≤ −1.0 | PASS |
| Cuts | 11 measured = 11 planned, 11 matched, 0 missed, 0 unplanned; median shot 1.783 s | median 1.4–2.4 s | PASS |
| **First cut** | **1.867 s** | ≤ 1.5 s | **FAIL** `hook_first_cut_within_profile` |
| Flashes / black | 0 flashes; full-frame black ratio 0.0154; 2 fps near-black ratio 0.0 | max black 0.35; flashes 0 | PASS |
| Saturation | 0.615 | 0.18–0.72 (current horror QA) | PASS |
| Voice-to-bed | 13.31 dB (303 active windows; bed −29.27 dB, voice −16.99 dB) | ≥ 10 dB | PASS |
| Captions | 33 chunks, 64 words, exact coverage, 0 overlaps, max 3 words/chunk | allowed 3 | PASS |
| Voice | imported `narration_original.wav`, 1.0×, 20.156 s, 3.18 w/s | — | measured |
| **Phone copy** | **missing** (`phone_540x960.mp4` not produced; legacy final assembled before `--phone`) | exists, ≤30 MB | **FAIL** `phone_copy_within_budget` |

**Why the older report showed 3 failures:** the earlier `qa_report_final` run used a narrower horror saturation band [0.10, 0.55], so saturation 0.615 failed too. The current `style/horror.json` uses [0.18, 0.72]. Re-running against the current profile clears saturation; the two real issues remain. **[V]** compared old JSON threshold block with current style JSON.

**To make ep01 pass:** bring the first cut to ≤1.5 s (move shot 2 earlier / shorten shot 1) and re-assemble the final including the phone copy (`pipeline.py final … --approved`, or assembly with `--phone`), then rerun QA. Do not mask the failures by loosening thresholds without the owner's decision.

### 4.3 Other evidence

- Plan validator warnings and pre-pixel gates: implemented; gate output is scene-dependent and not archived for ep01. **[V]** code / **[E]** archived run.
- `sad`/`rant`/`sigma`/`series` rendered QA: not run. **[E]**
- Style data checks: all five load; captions sync on the 64-word test script; all five music beds synthesise (see `STYLE-PROFILES.md`). **[V]**

---

## 5. Failure playbook

| Failing check / symptom | Likely cause | Fix |
|---|---|---|
| `hook_first_cut_within_profile` | Shot 2 starts after profile limit (ep01: 1.867 s > 1.5 s) | Move first cut earlier, shorten shot 1, or choose a profile with a later hook (`series` 3.0, `sad` 2.0); adjust `story.first_cut_max_s` + `qa.first_cut_max_s` only with intent |
| `phone_copy_within_budget` | Final assembled without phone copy, or file >30 MB | Re-assemble final with phone copy enabled; check size; raise CRF or trim if genuinely over budget (owner decision) |
| `loudness_near_target` | Mix not normalised or wrong profile target | Rerun `pipeline.py audio`; check FFmpeg `loudnorm` ran; compare measured LUFS against `audio.lufs_target` |
| `true_peak_safe` | Peaks over ceiling after AAC encode | Lower limiter ceiling in mix / rerun audio; keep some headroom (target ≤ −1.5 dBTP before encode) |
| `audio_not_silent` | Empty or near-silent mix, wrong audio stream mapping | Check `voice.wav`, `audio_mix.wav`, FFmpeg mapping; rerun audio and assemble |
| `captions_ok` | `captions.json` stale vs `words.json`, chunk exceeds profile words, overlap | Rerun `pipeline.py captions`; inspect max words per chunk; rebuild profile captions if over limit |
| `frames_not_mostly_black` / `full_black_ratio_within_profile` | Studio minimized/covered, black capture frames, too many fades | Keep Studio visible; resume render for black frames; reduce fades/black post; ensure `datamodel_type: "Edit"` |
| `median_shot_within_profile` | Cut rhythm off profile | Adjust shot durations toward `camera.median_shot_s`; re-plan; rerun preview QA |
| `saturation_within_profile` | Mood/palette mismatch (too grey or too vivid) | Change `look.mood_default`, set colours, or adjust tint/post; check frames; re-render affected shots |
| `no_unplanned_single_frame_flash` | Stray flash frame in render/assembly or unplanned post flash | Find frame in contact sheets/QA `cuts` data; remove stray frame or plan the flash; rerun QA |
| `voice_to_bed_ratio_ok` | Music/ambience/SFX drowning voice, or no voice detected | Lower music/ambience/SFX dB in profile; ensure voice track is in the mix; rerun audio |
| `resolution_9_16` / `fps_30` / `pix_fmt_yuv420p` | Wrong assemble arguments or upscaled source | Use `assemble.py`/`pipeline.py` defaults; probe the MP4; re-assemble |
| QA passes but video looks wrong | QA cannot judge story, acting, taste or softness | Review contact sheets and hook strip yourself and with the owner; QA is a floor, not a substitute for looking |

---

## 6. Human sign-off (use `templates/qa-checklist.md`)

Before showing the owner:

- [ ] Run QA and read the report; list every PASS/FAIL factually.
- [ ] Open `qa_contact_sheet_<mode>.jpg`, `qa_shots_<mode>.jpg`, `qa_hook_<mode>.jpg`; check faces, captions inside safe area, no black frames at hook, no leftover debug geometry, no stray UI.
- [ ] Confirm captions readable on a phone-sized frame.
- [ ] Confirm protagonist identity rule respected (no invented permanent protagonist).
- [ ] Confirm audio: voice clear above bed, no clipping, SFX on visual beats.
- [ ] Confirm no third-party unlicensed asset/music/text was added.

Owner approval is recorded by running `pipeline.py final … --approved` deliberately; there is no auto-approval.

---

## 7. v2.0.0 update (2026-12-31)

- **ep01 is now PASS 20/20** — see §4.2 note and `EP01-QA-REPORT.md`. §4.2's table is the v1 historical failure state.
- **New pre-render gate:** `python toolkit/plan_lint.py <project>` (and automatic inside `story_plan.resolve_plan()`) rejects places/moods not in `studio/capabilities.json`. `pipeline.py doctor` now also verifies live Studio faces, places, moods and `capabilities_match`.
- **Five styles:** real Studio stills mode was run for all five profiles (`FIVE-STYLE-VALIDATION.md`); full-mode per-style preview/QA is implemented but not run, so §4.3's "not run" remains true for rendered clips. Stills-mode QA does not produce a preview QA report.
- **`test_two_sentence`** v1 PASS result (§4.1) stands as historical evidence; it was not re-run in this pass.
- **Benchmarks** for planning render time are in `HARDWARE-BENCHMARK.md` (measured Studio capture 0.965 fps; FFmpeg 1080×1920 22.74 fps).
- **Smoke exemption:** `toolkit/style_validation.py` full mode exempts only `median_shot_within_profile` for 3-second smoke clips (length-dependent profile gates cannot be met by a 3 s clip); any other failed check is a hard failure. This exemption does not touch ep01/production QA thresholds.
