# STYLE PROFILES — five data-driven looks for IN THIS TOWN

Status date: 2026-12-31. All numbers below were read from `style/<id>.json` in the project and re-checked with `python toolkit/style.py --list` / `--show <id>`. Tags: **[V]** verified, **[I]** inference, **[A]** assumption, **[E]** open experiment.

---

## 1. How profiles work

- **Profiles are data, not code.** Each `style/<id>.json` is deep-merged over `BUILTIN_BASE` in `toolkit/style.py`. Unknown keys are carried through; missing keys fall back to the built-in base. **[V]** read in `toolkit/style.py`.
- **Selection order:** `project.json` → `plan.json` → default `horror`.
  ```json
  { "style": "series", "style_overrides": { "voice": { "rate": 1.28 } } }
  ```
  `style_overrides` is deep-merged last. **[V]**
- **Consumers:** `voice.py` (voice, rate, pitch, gaps), `story_plan.py` + `pipeline.py plan` (story/camera/look gates and warnings), `captions.py` (style/words/chars), `assemble.py` (caption font/size/y/width/colours), `audio_mix.py` (levels, music style, loudness target), `qa.py` (thresholds), `series.py` (recap/episode cards from the series bible).
- **Sections:** `id`, `label`, `story`, `voice`, `captions`, `camera`, `look`, `audio`, `qa`.
- **Validate a profile before using it:** `python toolkit/style.py --show <id>` must print merged JSON; then run a throwaway pilot (captions → audio → preview → QA).

### Evidence for all five (measured 2026-12-31)

| Check | Result | Tag |
|---|---|---|
| `python toolkit/style.py --list` | Lists `horror`, `rant`, `sad`, `series`, `sigma`; `--show horror` prints merged JSON | [V] |
| Caption chunks on the 64-word ep01 script for each profile | `horror` 33, `sad` 32, `rant` 64, `sigma` 64, `series` 32; every chunk passes `assert_caption_sync`; max words per chunk equals profile max (3 / 3 / 1 / 1 / 3) | [V] re-measured 2026-12-31 (`captions.build_chunks`) |
| Procedural music synthesis | 4 s test WAV for each style: `horror_pad`, `soft_piano_pad`, `percussive_pulse`, `sparse_bass_pulse`, `series_theme` all generated (384,044 bytes each, 2.1 s total for all five) | [V] re-measured 2026-12-31 (`audio_mix._generate_music`) |
| Plan validator gates | story/camera/look/voice warnings implemented in `story_plan.py` | [V] read |
| End-to-end rendered episode per profile | Only `horror` has rendered episodes (`test_two_sentence` PASS; legacy `ep01` fails 2 QA checks) | [V] |
| `sad`, `rant`, `sigma`, `series` full episodes | **None rendered** — do not claim these looks have been visually proven in a final | [E] |

---

## 2. Profile comparison

### 2.1 Story, voice, captions

| Field | `horror` | `sad` | `rant` | `sigma` | `series` |
|---|---|---|---|---|---|
| Label | Horror | Sad / emotional | Rant (talk-driven, no parkour) | Sigma (stoic, cinematic) | Episodic series |
| `story.hook_window_s` | 1.5 | 1.8 | 1.2 | 1.5 | 3.0 |
| `story.first_cut_max_s` | 1.5 | 2.0 | 1.2 | 1.5 | 3.0 |
| `story.length_band_s` | 45–90 | 60–120 | 40–75 | 45–75 | 45–120 |
| `story.allow_holds` | false | true (`hold`) | false | true (`hold`) | true (`hold`) |
| Extra story field | — | — | — | — | `recap_max_s: 3.0` |
| `beat_template` | `docs/STORY_BIBLE.md` | `docs/STORY_TEMPLATE.md` | `docs/STORY_TEMPLATE.md` | `docs/STORY_TEMPLATE.md` | `docs/STORY_BIBLE.md` |
| Voice | `en-US-BrianNeural` | same | same | same | same |
| `voice.rate` | 1.35 | 1.22 | 1.48 | 1.24 | 1.30 |
| `voice.pitch` | −3 Hz | −5 Hz | −1 Hz | −8 Hz | −3 Hz |
| `voice.wps_target` | 4.0–4.5 | 3.6–4.1 | 4.4–4.8 | 3.4–4.0 | 3.8–4.4 |
| `sentence_gap_s` / `line_gap_s` | 0.18 / 0.10 | 0.30 / 0.18 | 0.14 / 0.08 | 0.34 / 0.20 | 0.22 / 0.12 |
| Caption style | `phrase_lower` | `phrase_lower` | `single_centre` | `single_centre` | `phrase_lower` |
| `max_words` / `max_chars` | 3 / 16 | 3 / 18 | 1 / 14 | 2 / 14 | 3 / 18 |
| `pause_split` | 0.24 | 0.28 | 0.20 | 0.30 | 0.24 |
| Case | upper | lower | upper | upper | upper |
| Font size / y / max width | 104 / 0.765 / 0.84 | 92 / 0.78 / 0.82 | 128 / 0.52 / 0.80 | 112 / 0.56 / 0.82 | 98 / 0.77 / 0.84 |
| Text / highlight / stroke | `#f6f6f8` / `#ff4c44` / `#0c0c10` | `#fff4e6` / `#ffb86b` / `#1a120e` | `#ffffff` / `#ffd21f` / `#08080a` | `#eef0f2` / `#c9d2d9` / `#07080a` | `#f7f4ec` / `#66d9e8` / `#0b1014` |
| Stroke px / shadow | 8 / true | 7 / true | 10 / true | 7 / true | 8 / true |

Note: `beat_template` points at `docs/STORY_TEMPLATE.md` for three profiles, but the live project only ships `docs/STORY_BIBLE.md` (and this package has no `STORY_TEMPLATE.md`). Treat the field as a label unless that file exists; the story rules in `SKILL.md` §5.1 and `docs/STORY_BIBLE.md` still apply. **[V]** file listing checked; gap recorded as an observation.

### 2.2 Camera, look, audio, QA

| Field | `horror` | `sad` | `rant` | `sigma` | `series` |
|---|---|---|---|---|---|
| `camera.median_shot_s` | 1.4–2.4 | 2.0–3.2 | 1.2–1.9 | 2.0–3.0 | 1.5–2.8 |
| `max_shot_s` / `min_shot_s` | 3.5 / 0.6 | 6.0 / 0.9 | 2.8 / 0.5 | 4.5 / 0.9 | 5.0 / 0.6 |
| `static_max_s` | 3.0 | 4.0 | 2.4 | 4.0 | 4.0 |
| `cu_share` | 0.20–0.65 | 0.25–0.75 | 0.35–0.85 | 0.15–0.60 | 0.20–0.65 |
| `two_shot_share` | 0.0–0.6 | 0.10–0.70 | 0.0–0.35 | 0.0–0.4 | 0.05–0.65 |
| `camera_moving_share` | 0.4–1.0 | 0.2–0.8 | 0.4–1.0 | 0.5–1.0 | 0.3–1.0 |
| `default_sizes` | wide, medium, cu | medium, cu, full | mcu, cu, medium | player, medium, cu | wide, medium, cu, two_shot |
| `look.mood_default` | `bluehour` | `warm` | `daylight` | `sigma_night` | `bluehour` |
| `post_limits` flash / black | 2 / 0.15 | 0 / 0.25 | 4 / 0.05 | 1 / 0.20 | 2 / 0.20 |
| `audio.lufs_target` / `tp_max` | −15.0 / −1.5 | −15.0 / −1.5 | −14.0 / −1.5 | −15.0 / −1.5 | −15.0 / −1.5 |
| `audio.music_db` / ambience / sfx | −27 / −21 / −13 | −22 / −24 / −16 | −25 / −28 / −11 | −24 / −23 / −14 | −25 / −22 / −13 |
| `audio.music_style` | `horror_pad` | `soft_piano_pad` | `percussive_pulse` | `sparse_bass_pulse` | `series_theme` |
| `qa.first_cut_max_s` | 1.5 | 2.0 | 1.2 | 1.5 | 3.0 |
| `qa.median_sat_range` | 0.18–0.72 | 0.10–0.58 | 0.18–0.70 | 0.03–0.42 | 0.12–0.72 |
| `qa.max_black_ratio` | 0.35 | 0.30 | 0.10 | 0.50 | 0.35 |
| `qa.flash_fail` / `phone_copy_mb` | true / 30 | true / 30 | true / 30 | true / 30 | true / 30 |

`mood_overrides` is `{}` in all five. `qa.flash_fail: true` means any *unplanned* single-frame flash fails QA; `look.post_limits.flash_max` is the plan-side allowance (planned flashes) and `black_max` is the plan-side fade/black guidance. QA's measured full-frame near-black ratio uses `qa.max_black_ratio`.

---

## 3. What each look is for — and how to direct it

These are directing recommendations built from the profile values plus our story doctrine. They are **[I]** until a rendered episode validates each look.

### `horror` — the series spine
- **Use for:** impossible-town-rule horror, watchers, rules that turn on you.
- **Feel:** fast hook (cut inside 1.5 s), short shots (median ~1.4–2.4 s), lower-third phrase captions in upper-case, red highlight, blue-hour palette, low sustained pad, deep red/black fades.
- **Pitfalls:** `allow_holds: false` — sustained holds warn. First cut must really happen by 1.5 s (the legacy ep01 epilogue cut at 1.867 s and fails QA). Keep mean saturation inside 0.18–0.72; the old narrower [0.10, 0.55] band no longer applies.
- **Evidence:** `test_two_sentence` final PASS; legacy `ep01_my_family_are_spies` final 18/20 under current horror (first cut, missing phone copy).

### `sad` — emotional / melancholic
- **Use for:** loss, memory, sacrifice, endings that sit with the viewer.
- **Feel:** slower voice (1.22×, −5 Hz), longer sentence gaps, longest length band (60–120 s), longer shots (median 2.0–3.2 s, max 6.0 s), holds allowed, warm palette, sentence-case lower-third captions with amber highlight, soft piano pad, gentle SFX (−16 dB).
- **Pitfalls:** no flashes (`flash_max: 0`); moving-share floor is lower (0.2) so stillness is acceptable inside `static_max_s: 4.0`; captions stay within 3 words / 18 chars.

### `rant` — fast talk-driven, no parkour
- **Use for:** furious rule-rants, ticking-off the town's absurd logic, direct-address commentary.
- **Feel:** fastest voice (1.48×, −1 Hz), shortest hook (1.2 s), shortest shots (median 1.2–1.9 s, max 2.8 s), **no holds**, high close-up share (0.35–0.85), daylight mood, one-word centre captions (max 1 word / 14 chars) in big type (128 px) at y 0.52 with yellow highlight, percussive pulse bed, loudest target (−14 LUFS) and hottest SFX (−11 dB).
- **Pitfalls:** single-word captions mean 64 chunks for a 64-word script — budget caption padding time; holds are forbidden; black ratio min (`max_black_ratio: 0.10`) is strict.

### `sigma` — stoic, cinematic
- **Use for:** quiet, controlled, "he just walks away" moments; power without shouting.
- **Feel:** slowest/deepest voice in the set (1.24×, −8 Hz), long gaps, holds allowed, longer shots (median 2.0–3.0 s, max 4.5 s), most camera movement (0.5–1.0), sigma-night mood, low saturation (0.03–0.42), centre captions with max 2 words / 14 chars at y 0.56 in grey highlight, sparse bass pulse, low music (−24 dB).
- **Pitfalls:** low saturation band is narrow — bright props or daylight sets can break it; centre captions at y 0.56 overlay the subject's chest/face region, so frame faces above centre.

### `series` — episodic continuity
- **Use for:** multi-episode arcs with the same cast and places, recaps and episode cards.
- **Feel:** slightly relaxed hook (3.0 s) to make room for `PREVIOUSLY` recap (2.2 s from series bible, max 3.0 s) and `EPISODE {episode}` card (1.8 s), voice 1.30× / −3 Hz, median shots 1.5–2.8 s, holds allowed, blue-hour mood, phrase captions in upper-case with cyan highlight, `series_theme` music.
- **Series layer:** `series/in_this_town/bible.json` defines cast policy `canon_only`, places and moods (`quiet_street` bluehour, `porch_hall` bluehour, `family_dining` bluehour, `secret_room` danger; extras allowed: bedroom, school_corridor, forest_road, rooftop, cafe), recap and episode card styling. `python toolkit/series.py --lint <project> in_this_town` warns on out-of-bible places/moods or unlocked canon cast used without `canon_override`. **[V]** CLI exists; read from code/bible.
- **Pitfalls:** the protagonist entry `protagonist_hero` is intentionally unlocked (`locked: false`, `required: false`); using it without approval triggers lint/director warnings. `echo` is the ep01 prototype lead, not the final protagonist.

---

## 4. Add or tune a profile

1. **Copy the template:** `templates/style-profile-template.json` → `D:\AI-Shorts\In THis town\style\<id>.json`.
2. **Set `id` to the filename stem** (lowercase, e.g. `"my_style"`), label, and every section you want; missing keys inherit `BUILTIN_BASE`.
3. **Keep paired fields consistent:**
   - `story.first_cut_max_s` and `qa.first_cut_max_s` (QA reads `qa`, plan reads `story`) — keep equal.
   - `qa.median_sat_range` and `look.mood_default` — check a still's measured saturation fits before committing.
   - `captions.max_chars` / `max_words` — small values produce more chunks; `assert_caption_sync` must still pass.
   - `story.allow_holds` vs plan holds — `false` emits a warning if a shot sets `hold: true`.
   - `audio.music_style` — choose one of the five synthesised beds: `horror_pad`, `soft_piano_pad`, `percussive_pulse`, `sparse_bass_pulse`, `series_theme`.
4. **Validate:** `python toolkit/style.py --show <id>` (merged JSON). If `style.py --list` does not show it, the JSON failed to parse or is in the wrong folder.
5. **Pilot:** in a throwaway project under `D:\temp\`, set `project.json` `{ "style": "<id>" }`, run `pipeline.py voice/plan/captions/audio/preview`, then `qa.py`. Only call the profile proven after QA passes or failures are accepted.
6. **Never edit generated outputs** (`plan_resolved.json`, `captions.json`, `audio_mix.wav`); change the profile/plan and rerun.

### Useful overrides

```json
{
  "style": "horror",
  "style_overrides": {
    "voice": { "rate": 1.30 },
    "camera": { "max_shot_s": 4.0 },
    "audio": { "music_db": -28.0 },
    "qa": { "median_sat_range": [0.15, 0.70] }
  }
}
```

Avoid scattering ad-hoc overrides across many projects; if a change is right for the look, fold it into `style/<id>.json` and record why in the project notes.

---

## 5. Common profile mistakes

| Mistake | Effect | Fix |
|---|---|---|
| Editing only `story.first_cut_max_s` | QA still enforces the old `qa.first_cut_max_s` | Update both (or rely on profile template pairing) |
| Using `single_centre` with 3–4 words | Crowds centre / overflows 14 chars | Respect `max_words`/`max_chars` or switch to `phrase_lower` |
| Forgetting holds are off in horror and rant | Plan warnings, static-feeling shots | Cut faster or switch profile |
| Choosing a music style name not in the five | Unverified synthesis feedback/fallback behaviour | Use one of the five validated names |
| Expecting `sad`/`rant`/`sigma`/`series` to be pixel-proven | Only data/captions/music tested | Run a pilot and QA before promising a look |
| Comparing an old QA report to a new profile | Threshold blocks may differ (ep01's old horror report used [0.1, 0.55]) | Re-run `qa.py` with the current profile before judging |

---

## 6. v2.0.0 update (2026-12-31) — supersedes the v1 evidence rows in §1

- **All five profiles now have real Studio evidence in stills mode:** `python toolkit/style_validation.py --styles horror,sad,rant,sigma,series --mode stills` ran voice synthesis (edge-tts `en-US-BrianNeural`), plan resolution, capability lint, captions, audio mix and 3 Studio stills per style. 5/5 styles passed; 15 stills from final runs (plus 2 earlier horror leftovers on disk). Details: `FIVE-STYLE-VALIDATION.md`.
- **Previously missing Studio capabilities were added so the profiles' own places/moods work:** `daylight`, `sigma_night`; `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe`. Every style test exercised at least one new place/mood and passed `plan_lint`.
- **`horror` ep01 is now PASS 20/20** after the plan anchor and style-key fix (`EP01-QA-REPORT.md`). The v1 statement "legacy ep01 fails 2 QA checks" is historical.
- **What is still not proven:** a full-length final episode rendered end to end for `sad`, `rant`, `sigma` or `series`, and full-mode `style_validation.py` (every frame → preview MP4 → QA per style). Treat the five looks as **stills-proven, not final-render-proven**.
- **Pilot command for a new/tuned style:** `python toolkit/style_validation.py --styles <id> --mode stills --force` for staging, then `--mode full` when the owner is ready to spend render time. `doctor.py` and `plan_lint.py` catch capability mismatches before rendering.
- **Minor known project gap (unchanged):** some profiles name `docs/STORY_TEMPLATE.md` as `beat_template`; the live project guide is `docs/STORY_BIBLE.md`. This does not affect code or QA.
