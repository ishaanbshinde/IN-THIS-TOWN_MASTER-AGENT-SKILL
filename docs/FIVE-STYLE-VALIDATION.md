# FIVE-STYLE VALIDATION — real Studio stills for every style profile

Harness: `toolkit/style_validation.py` (project runtime). It creates a throwaway project per style under `projects/_style_tests/<style>/`, generates real narration with the profile's voice settings, builds a 3-shot plan with the profile's own places/moods/cameras, lints it, writes captions and the audio mix, then renders in Studio and (in full mode) assembles a 540×960 preview and runs QA.

**What was executed in this pass:** `--mode stills` for all five styles — real voice synthesis, plan resolution, capability lint, captions, audio mix and **real Studio stills** (3 per style = **15 stills** from the final runs; 17 JPEG files exist on disk because two earlier horror iterations left 2 extra files).
**What was NOT executed:** full mode (every frame → preview MP4 → QA per style). It is implemented in the same script but was not run in this pass; status **PARTIALLY IMPLEMENTED** in `STATUS.md`. The recordings below are therefore staging/voice/caption evidence, not final QA passes.

```powershell
python toolkit\style_validation.py --styles horror,sad,rant,sigma,series --mode stills
python toolkit\style_validation.py                 # full mode: renders every frame + preview + QA (slow on HDD)
python toolkit\style_validation.py --styles sigma --mode stills --force   # single style
```

---

## 1. Results (all five styles, stills mode)

All five report `steps`: `voice ok, plan ok, plan_lint ok, captions ok, audio ok, stills ok` and `error: null`.

| Style | Script line | Places × mood chain | Voice (edge-tts `en-US-BrianNeural`) | Plan | Captions | Still times (s) → files |
|---|---|---|---|---|---|---|
| `horror` | "In this town, the lights go out at \*midnight\*." | `quiet_street`/`bluehour` → `family_dining`/`bluehour` → `secret_room`/`cold` | 2.473 s, 4.80 w/s | 3 shots: 0–1.307–1.731–2.473; median 0.742 s; first cut 1.307 s; camera moving 1.0 | 3 chunks / 9 words | 0.653, 1.519, 2.102 → 3 current (+2 earlier leftover files on disk) |
| `sad` | "I kept the last \*letter\* she wrote me." | `forest_road`/`warm` → `cafe`/`warm` → `forest_road`/`warm` | 2.334 s, 4.61 w/s | 3 shots: 0–1.289–1.634–2.334; median 0.700 s; first cut 1.289 s; moving 1.0 | 3 chunks / 8 words | 0.644, 1.462, 1.984 → 3 files |
| `rant` | "Stop calling this a \*story\*. It is a warning." | `cafe`/`daylight` → `school_corridor`/`daylight` → `cafe`/`daylight` | 2.602 s, 4.49 w/s | 3 shots: 0–0.706–1.489–2.602; median 0.783 s; first cut 0.706 s; moving 1.0 | 9 chunks / 9 words | 0.353, 1.098, 2.046 → 3 files |
| `sigma` | "The city never \*sleeps\*. Neither do I." | `rooftop`/`sigma_night` → `quiet_street`/`sigma_night` → `rooftop`/`sigma_night` | 2.811 s, 3.17 w/s | 3 shots: 0–1.342–1.743–2.811; median 1.068 s; first cut 1.342 s; moving 1.0 | 7 chunks / 7 words | 0.671, 1.542, 2.277 → 3 files |
| `series` | "Previously, the town forgot my \*name\*. Tonight, it \*remembers\*." | `bedroom`/`bluehour` → `school_corridor`/`bluehour` → `bedroom`/`bluehour` | 3.630 s, 2.97 w/s | 3 shots: 0–2.314–2.614–3.630; median 1.016 s; first cut 2.314 s; moving 1.0 | 5 chunks / 9 words | 1.157, 2.464, 3.122 → 3 files |

Source reports: `projects/_style_tests/stills_report_115714.json` (horror, sad, rant, series) and `stills_report_115908.json` (sigma retry). First sigma attempt failed at voice synthesis with `ClientConnectorDNSError … speech.platform.bing.com` (transient network/DNS); the retry succeeded with identical parameters — not a code fault. Each style test used a preset: `mira_test` (compiled character profile) for `sad`/`series`, `protagonist_m` for `rant`/`sigma`, `protagonist_f` for `horror` (with long hair).

## 2. Which profiles were exercised and how

| Profile aspect | horror | sad | rant | sigma | series |
|---|---|---|---|---|---|
| New places | `secret_room` | `forest_road` | `cafe`, `school_corridor` | `rooftop` | `bedroom`, `school_corridor` |
| New moods | – | – | `daylight` | `sigma_night` | – |
| Lit mood used | bluehour / cold | warm | daylight | sigma_night | bluehour |
| First cut vs profile limit | 1.307 ≤ 1.5 | 1.289 ≤ 2.0 | 0.706 ≤ 1.2 | 1.342 ≤ 1.5 | 2.314 ≤ 3.0 |

All five style profiles therefore exercised the previously missing Studio builders/moods, and 5/5 plans passed the capability lint.

## 3. Why stills mode is reported separately from QA

The smoke clips are 2.3–3.6 s long with 3 shots. Several profile gates are length-dependent — e.g. `median_shot_within_profile`, duration bands (45–90 s for horror), voice words-per-second targets — and **cannot** be satisfied by a 3-second clip. The harness therefore treats only `median_shot_within_profile` as an explicitly listed exemption in `SMOKE_EXEMPT` for full-mode QA; any other failed check counts as a hard failure. Until full mode is actually run, no per-style QA result is claimed.

## 4. What would make this "fully validated"

1. Run `python toolkit/style_validation.py` in full mode (5 × 3–4 s clips = ~500 frames total; on this laptop Studio capture runs at ~1 fps → roughly 8–15 minutes of capture plus voice/assemble/QA).
2. Review `projects/_style_tests/<style>/out/qa_report_preview.md/.json` and contact sheets; then update `STATUS.md` item 7 and this page with the measured numbers.
