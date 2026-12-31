---
name: in-this-town-master-skill
description: Master production skill for the owner's original "IN THIS TOWN" Roblox vertical story-short series on low-end Windows hardware. Covers story structure and five style profiles, the Studio-via-MCP rendering pipeline, voice/captions/audio/FFmpeg, measured QA, creator-defined protagonist onboarding, free local Sculta character builds with GLB validation, Blockbench props/sets, capability lint, benchmarking and an integration test. Use when planning, building, rendering, fixing or reviewing IN THIS TOWN episodes or Roblox story shorts with the ITTown toolkit; when editing style profiles, character profiles, protagonist assets or QA thresholds; or when creating low-poly Roblox characters/props without paid ForgeGUI.
license: Proprietary — owner's internal project skill. No third-party code or text is redistributed; see docs/REFERENCES.md.
compatibility: Built and tested on OpenCode V2 (2.6.1) on Windows 10 with the local ITTown project. Claude Code and Codex follow the Agent Skills format but were not tested here. Full pipeline needs the project root, Python 3.12, FFmpeg 9.1 and Roblox Studio; character work optionally needs Sculta 0.4.7 and Blockbench 5.2.4.
metadata:
  version: "2.0.0"
  project: in-this-town
  updated: "2026-12-31"
---

# IN THIS TOWN — Master Skill (v2.0.0)

Single entry point for producing **IN THIS TOWN** episodes and reusable assets: story → voice → plan → captions → audio → Studio capture → FFmpeg assembly → measured QA, plus owner-driven protagonist onboarding, free Sculta character builds, Blockbench props, capability lint, benchmarks and an integration test.

If any document disagrees with [docs/STATUS.md](docs/STATUS.md), **STATUS.md wins** — it is the single source of truth for what is implemented and tested.

### Evidence and status vocabulary

| Tag | Meaning |
|---|---|
| **[V]** | Verified on this machine — read in a file, measured, or executed (2026-12-31 unless dated). |
| **[I]** | Inference from verified facts; logical but not executed end to end. |
| **[A]** | Assumption, author claim or external convention not verified here. |
| **[E]** | Open experiment. Never present as done. |

Feature labels (fixed): **IMPLEMENTED AND TESTED** · **IMPLEMENTED BUT UNTESTED** · **PARTIALLY IMPLEMENTED** · **DOCUMENTATION ONLY** · **NOT IMPLEMENTED**. Details per feature: [docs/STATUS.md](docs/STATUS.md).

Project root on this machine: `D:\AI-Shorts\In THis town` (yes, that capitalisation). Everything produced stays on **D:**. New helper scripts resolve the project in this order: `--project DIR` → `ITTOWN_PROJECT` env var → `ittown.project.json` pointer file → default `D:\AI-Shorts\In THis town`. Runtime env overrides: `SCULTA_EXE`, `BLOCKBENCH_EXE`.

---

## 1. What this skill does — and does not claim

**Enables [V unless marked]:**

- Writing, planning and linting a story against Studio capabilities before rendering.
- Voice-first pipeline: narration timestamps drive shots, captions, SFX and cuts.
- Five data-driven style profiles (`horror`, `sad`, `rant`, `sigma`, `series`).
- Studio scenes through Studio MCP: 9 place builders, 9 lighting moods, 38 face textures (19 expressions × 2 genders), procedural R6 cast and poses.
- 9:16 previews/finals, phone copy ≤ 30 MB, procedural audio and loudness normalisation.
- 20 measured QA checks on the encoded MP4 and an explicit `--approved` gate.
- Owner-approved protagonist lock with a non-inventing onboarding script.
- Creator-defined character profiles → compiled Studio bridge → live verify; free Sculta GLB builds validated locally.
- Blockbench v5.2.4 installed for **props/sets only**, with a spec → validate → register workflow script (not GUI automation).
- Measured benchmark + 16-step integration test + read-only environment doctor.

**Does not claim:**

- No permanent protagonist exists yet: the lock is `awaiting_owner_references`, `approved: false`. Never invent identity. See [docs/PROTAGONIST-ONBOARDING.md](docs/PROTAGONIST-ONBOARDING.md).
- Sculta GLB → Roblox Studio import/rig/animation is **unverified** (`[E]`); documented direction only.
- Blockbench GUI was not automated and no real Blockbench-authored GLB export was produced in this pass.
- Five-style validation was run in **stills mode only** (real voice/plan/lint/captions/audio/Studio stills). Full-mode per-style clip renders + QA are implemented but **not executed**.
- No third-party code/text is bundled; this is not a public-licence redistribution.

---

## 2. Activation instructions

1. **Read this file first**, then load only the docs a task needs (§3).
2. **Classify the route** (§4) and state which one you are taking.
3. **Run a read-only preflight** when the task touches rendering, media, Studio or characters: `python toolkit/pipeline.py doctor` inside the project; in the package, `python scripts/doctor.py`.
4. **Check the protagonist lock** before any protagonist asset work: `python toolkit/protagonist.py status` (or `scripts/onboard_protagonist.py status`). If `approved: false` / `ready_for_model_work: false`, do not invent, finalise, model or bind the protagonist. Work on examples, episode cast or infrastructure only.
5. **Lint before rendering:** `python toolkit/plan_lint.py <project>` rejects unknown places/moods before Studio is touched.
6. **Report evidence, not vibes.** Quote measured numbers and status labels; distinguish tested from untested.
7. **Stop and ask** before paid ForgeGUI generation, any Roblox upload/publish, destructive deletes/overwrites, global config changes, or installing/overwriting a skill. Never print secrets.
8. Do not claim a render, test or install succeeded unless a command in this session showed it.

---

## 3. Documentation map

| Need | Read |
|---|---|
| **Truth about what works** | [docs/STATUS.md](docs/STATUS.md) |
| What was broken at v1 and how it was fixed | [docs/REPAIR-BASELINE.md](docs/REPAIR-BASELINE.md) |
| Final evidence, ZIP hash/install, 16-step test | [docs/FINAL-ENGINEERING-REPORT.md](docs/FINAL-ENGINEERING-REPORT.md) |
| Dependency install/verification record | [docs/DEPENDENCY-INSTALLATION-REPORT.md](docs/DEPENDENCY-INSTALLATION-REPORT.md) |
| Portable install, validate, upgrade | [docs/INSTALLATION.md](docs/INSTALLATION.md), [docs/PORTABLE-INSTALLATION.md](docs/PORTABLE-INSTALLATION.md) |
| System layers, file layout, module contracts | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Style profiles compared + tuning | [docs/STYLE-PROFILES.md](docs/STYLE-PROFILES.md) |
| Five-style stills evidence | [docs/FIVE-STYLE-VALIDATION.md](docs/FIVE-STYLE-VALIDATION.md) |
| QA gates, 20 checks, failure playbook | [docs/QA-GUIDE.md](docs/QA-GUIDE.md) |
| ep01 repair + final 20/20 result | [docs/EP01-QA-REPORT.md](docs/EP01-QA-REPORT.md) |
| Studio compatibility: places, moods, capabilities | [docs/ROBLOX-COMPATIBILITY.md](docs/ROBLOX-COMPATIBILITY.md) |
| Protagonist owner onboarding and approval | [docs/PROTAGONIST-ONBOARDING.md](docs/PROTAGONIST-ONBOARDING.md) |
| Character research with provenance | [docs/AGENT-REACH-WORKFLOW.md](docs/AGENT-REACH-WORKFLOW.md) |
| Character profiles, Sculta build, Studio bridge | [docs/SCULTA-WORKFLOW.md](docs/SCULTA-WORKFLOW.md), [docs/CHARACTER-PIPELINE.md](docs/CHARACTER-PIPELINE.md) |
| GLB/character validation rules | [docs/CHARACTER-VALIDATION.md](docs/CHARACTER-VALIDATION.md) |
| Blockbench props/sets workflow | [docs/BLOCKBENCH-WORKFLOW.md](docs/BLOCKBENCH-WORKFLOW.md) |
| Measured low-end hardware numbers | [docs/HARDWARE-BENCHMARK.md](docs/HARDWARE-BENCHMARK.md) |
| Agent portability and limits | [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) |
| Research, references, licences | [docs/RESEARCH.md](docs/RESEARCH.md), [docs/REFERENCES.md](docs/REFERENCES.md) |
| Version history | [docs/CHANGELOG.md](docs/CHANGELOG.md) |
| Templates | `templates/` (incl. `character-profile-template.json`) |
| Helper scripts | `scripts/` |
| Non-canon validated example | `characters/doctor.sculta` + `.glb` + previews |

---

## 4. Production routes

| Route | Use when | First steps |
|---|---|---|
| **A. New episode** | User wants a new story/short | Pick style (§6) → script → `pipeline.py voice/plan/check/captions/audio` → lint/gate/stills → preview → owner approval → final |
| **B. Fix/review an episode** | Project fails QA or looks wrong | Read `out/qa_report_*.json`, `logs/runlog.jsonl` → fix plan/profile/assembly → targeted re-render (`--shots`) → re-QA |
| **C. Style work** | Add/tune a profile | Copy `templates/style-profile-template.json` → `style/<id>.json`; `toolkit/style.py --show <id>`; run `toolkit/style_validation.py --styles <id> --mode stills --force` |
| **D. Protagonist** | Permanent hero identity/approval | Lock check → owner supplies fields/references via `scripts/onboard_protagonist.py` → owner approves → `characters.py from-lock` → compile/verify → Sculta |
| **E. Episode cast / character build** | New non-canon character | Write profile (or `characters.py new`) → Sculta `scripts/sculta_character.py build` → `scripts/validate_character.py` → `characters.py compile/verify` |
| **F. Props / sets** | A prop or set piece is needed | `scripts/blockbench_prop.py` spec → model/export in Blockbench GUI → validate → register |
| **G. Toolkit / skill maintenance** | Editing toolkit, docs, thresholds, package | Back up → change → `doctor.py` → `validate_skill.py` → installer temp test → `scripts/integration_test.py` |

### Core project facts (2026-12-31)

| Item | Value | Evidence |
|---|---|---|
| Machine | Intel i3-4005U (4 threads), 4,028 MB RAM, HDD on D:, 1366×768 display | [V] benchmark |
| Python / FFmpeg | 3.12.10; FFmpeg/FFprobe 9.1 at `D:/Apps/Tools/ffmpeg/ffmpeg-9.1-full_build/bin/` | [V] |
| Studio | build `version-0f7d2691d8c34f57`; `StudioMCP.exe`; live place `InThisTown.rbxlx` | [V] doctor + live connect |
| Studio capabilities | 9 places, 9 moods, 5 built-in cast presets, 19 expressions, 38 face PNGs (local + Studio) | [V] `faces.py --check`, `pipeline.py doctor` |
| Capture speed | **0.965 fps** aggregate (1.036 s/frame) from two real preview jobs; encoder 22.74 fps at 1080×1920 | [V] benchmark |
| ep01 final | **PASS 20/20**, 21.667 s, 1080×1920, 19,117,053 bytes, phone copy 2,110,747 bytes, first cut 1.467 s | [V] `out/qa_report_final.json` |
| Doctor | 24 PASS, 0 WARN, 0 FAIL, 2 INFO | [V] `scripts/doctor.py` |
| Sculta | 0.4.7 at `D:\Apps\sculta\bin\sculta.exe`; fixture build 3,066 tris / 127,152 bytes, validation PASS | [V] |
| Blockbench | 5.2.4 portable at `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe`, 105,336,904 bytes, SHA-256 verified | [V] |
| Agent-Reach | 1.6.1; `web search` (exa) and `youtube search` channels verified | [V] |
| Protagonist lock | `awaiting_owner_references`, `owner_approved: false` (intentional) | [V] |

---

## 5. Story, voice, plan commands

### 5.1 Story rules (horror is the series spine)

- Open with **"IN THIS TOWN…"** and one impossible, visual, testable rule; use ~3–5 ingredient families (psychological, environmental, social, mystery, audio, reality distortion).
- The protagonist has a concrete want; the rule blocks it; escalation comes from the rule; plant clues before the twist, which recontextualises the opening rule.
- Part 2 only when the story genuinely branches into different outcomes. Original only: no copyrighted characters, brands, music or copied plots. Other styles change tone/pacing, not narrative discipline.

### 5.2 Voice is the clock

```powershell
python toolkit/pipeline.py voice projects/<name>
```

- `edge-tts` (`en-US-BrianNeural`) yields real `WordBoundary` timestamps; FFmpeg `atempo` applies profile rate; timestamps rescaled; 0.6 s tail silence. Output `voice.wav`, `words.json`, `voice_meta.json`.
- `*word*` marks the stressed caption word; write numbers as spoken words.
- Imported narration: `--audio file.wav` + optional `--words-json`. ASR fallback (faster-whisper `small.en`) is implemented but **never run end-to-end** — run with Studio closed; needs ~500 MB RAM. **[E]**
- Captions alone are never accepted as voiceover. `edge-tts` needs network; transient DNS errors happen — retry.

### 5.3 Plan rules and capability lint

```powershell
python toolkit/pipeline.py plan  projects/<name> [--gate]
python toolkit/plan_lint.py      projects/<name>
python toolkit/pipeline.py check projects/<name>
```

- Author `plan.json` with word anchors (`word#N`, `word#N±s`, `@S0`, `@S0_end-s`, `start`, `end`) or explicit seconds. `pipeline.py plan` writes `plan_resolved.json`; never hand-edit resolved times.
- Plan validation raises errors on non-positive durations/unknown actors and warns on missing `why`, forbidden holds, long static single station, CU→CU, late first shot, short last shot, plus profile gates for hook, duration band, shot lengths, CU/two-shot/moving share, voice wps, flash and black/fade.
- **Capability lint [V]:** `plan_lint.py` / `story_plan.resolve_plan()` reject places/moods not in `studio/capabilities.json` before rendering. Unknown names raise `ValueError` listing valid values.
- `--gate` runs pre-pixel 9:16 composition projection + reverse-seek determinism in Studio when connected. **[V]** code; scene-dependent.
- **Pitfall (fixed in ep01):** apostrophes inside anchor words broke anchors (`family's#1+0.1`); use words actually spoken (`their#1-0.10`).

---

## 6. Style profiles

Selection: `project.json` `{"style": "horror", "style_overrides": {...}}` → `plan.json` → default `horror`. Details + tuning: [docs/STYLE-PROFILES.md](docs/STYLE-PROFILES.md); real stills evidence: [docs/FIVE-STYLE-VALIDATION.md](docs/FIVE-STYLE-VALIDATION.md).

| id | Label / use | Length | First cut ≤ | Voice rate / pitch | Captions | Shot median / max | CU share | Mood default | Audio target / music |
|---|---|---|---|---|---|---|---|---|---|
| `horror` | Classic series spine | 45–90 s | 1.5 s | 1.35×, −3 Hz | phrase lower-third, ≤3 words/16 chars, highlight `#ff4c44` | 1.4–2.4 / 3.5 s | 0.20–0.65 | bluehour | −15 LUFS, `horror_pad` |
| `sad` | Emotional / melancholic | 60–120 s | 2.0 s | 1.22×, −5 Hz | phrase, ≤3 words/18 chars | 2.0–3.2 / 6.0 s | 0.25–0.75 | warm | −15 LUFS, `soft_piano_pad` |
| `rant` | Fast talk-driven, no holds | 40–75 s | 1.2 s | 1.48×, −1 Hz | single centre, 1 word/14 chars, yellow | 1.2–1.9 / 2.8 s | 0.35–0.85 | daylight | −14 LUFS, `percussive_pulse` |
| `sigma` | Stoic, cinematic | 45–75 s | 1.5 s | 1.24×, −8 Hz | single centre, ≤2 words/14 chars, grey | 2.0–3.0 / 4.5 s | 0.15–0.60 | sigma_night | −15 LUFS, `sparse_bass_pulse` |
| `series` | Episodic continuity | 45–120 s | 3.0 s | 1.30×, −3 Hz | phrase, ≤3 words/18 chars, cyan | 1.5–2.8 / 5.0 s | 0.20–0.65 | bluehour | −15 LUFS, `series_theme` |

- Profiles are data, not code: `style/<id>.json` holds `story`, `voice`, `captions`, `camera`, `look`, `audio`, `qa`; `toolkit/style.py` deep-merges over built-in defaults.
- Holds allowed in `sad`, `sigma`, `series`; forbidden in `horror`, `rant`.
- `series` uses recap/episode cards and `series/in_this_town/bible.json`; `toolkit/series.py --lint <project> in_this_town` checks canon/places/moods.
- **Evidence:** all 5 profiles parsed; all 5 passed real stills mode (voice, plan, lint, captions, audio, 3 real Studio stills each = 15 stills from the final runs; 17 JPEG files on disk including 2 earlier horror leftovers). Full per-style rendered clip + QA is **not yet executed** (`PARTIALLY IMPLEMENTED`).
- **Capability names added in v2.0.0:** places `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe` (+ existing `quiet_street`, `porch_hall`, `family_dining`, `secret_room`); moods `daylight`, `sigma_night` (+ `bluehour`, `cold`, `danger`, `day`, `golden`, `night`, `warm`).

---

## 7. Architecture and conventions

```
script.txt + style/<id>.json
   └─ voice.py ──► voice.wav + words.json + voice_meta.json
          └─ story_plan.py + plan.json ──► plan_resolved.json (+ plan_lint + gate.py)
                 └─ captions.py ──► captions.json
                 └─ audio_mix.py ──► audio_mix.wav (procedural music/ambience/SFX + loudnorm)
                        └─ render.py ──► frames/f_XXXXX.jpg  (Studio MCP screen_capture, resumable)
                               └─ assemble.py ──► preview_540x960.mp4 / final_1080x1920.mp4 (+ phone copy)
                                      └─ qa.py ──► qa_report_*.json/.md + contact sheets
```

- **Toolkit** (`toolkit/`): `pipeline.py`, `voice.py`, `story_plan.py`, `captions.py`, `audio_mix.py`, `render.py`, `assemble.py`, `qa.py`, `gate.py`, `style.py`, `series.py`, `protagonist.py`, `studio_mcp.py`, `faces.py`, `viewer_choice.py`, `query.py` + v2 modules `plan_lint.py`, `characters.py`, `style_validation.py`, `benchmark.py`.
- **Studio** (`studio/`): modules loaded into `_G.ITTown`: `core`, `light`, `cast`, `camera`, `town`, `scene`, plus generated `cast_profiles.luau` (auto-loaded; `*.client.luau` excluded). `scene.frame(t)` is a pure function of time; call `_G.frame(t)`. Cast poses are procedural on `Motor6D.C0`; no Roblox animation assets required. `light.luau` exposes `Light.list()`/`MOODS`; `town.luau` exposes `Town.PLACES`/`places()`; `cast.luau` exposes `Cast.registerProfile`, `Cast.listPresets`, `Cast.PROFILE_FIELDS`.
- **Capabilities:** `studio/capabilities.json` (`ittown.studio.capabilities.v1`) is the static registry cross-checked against live Studio by `pipeline.py doctor` (`capabilities_match`).
- **Assets:** `assets/faces` (38 PNGs, installed to Studio `content/textures/ittown_faces`), `assets/sfx`, `assets/protagonist/identity_lock.json` + `asset_manifest.json`, `assets/props` (specs/catalog for Blockbench props).
- **Characters:** `characters/profiles/*.json` (runtime R6 profiles), `studio/cast_profiles.luau` (compiled), `characters/doctor.*` (non-canon example).
- **Config:** `toolkit/config.json` is the single source for paths, Studio, voice, audio, video, ASR. No credentials. ForgeGUI flags `allow_paid_generation`, `allow_upload`, `allow_publish` stay `false` unless the owner explicitly approves.
- **Conventions:** Python 3.12 stdlib + Pillow/numpy/scipy/soundfile/edge-tts; Windows PowerShell; JSON UTF-8; everything on D:; generated files never hand-edited; back up before substantial edits; never delete approved/backup material; secrets never printed.

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) before changing module boundaries.

---

## 8. Rendering, assembly and QA

```powershell
python toolkit/pipeline.py doctor
python toolkit/pipeline.py voice    projects/<name>
python toolkit/pipeline.py plan     projects/<name> [--gate]
python toolkit/pipeline.py check    projects/<name>
python toolkit/pipeline.py captions projects/<name>
python toolkit/pipeline.py audio    projects/<name>
python toolkit/pipeline.py stills   projects/<name> --times 0,1.5,3
python toolkit/pipeline.py preview  projects/<name> --seconds 10
# show preview + QA + contact sheets to the owner and wait for approval
python toolkit/pipeline.py final    projects/<name> --approved
```

- **Studio session:** `studio_mcp.py` spawns one `StudioMCP.exe`, resolves Studio by `place_name`, loads Luau modules, keeps the scene. If `studio_id` changes it re-resolves. Studio must be **visible and foreground** during capture (minimized/covered yields black frames; `render.py` foregrounds). `screen_capture` uses `datamodel_type: "Edit"`. The OpenCode `Roblox_Studio` MCP namespace may list no studios; use the project's own `toolkit/studio_mcp.py`.
- **Frames:** `frames/f_00000.jpg`, resumable (existing > 1.5 KB skipped unless `--force`); partial `--start/--end` or `--shots`; state in `render_meta.json`; never holds whole video in RAM.
- **Assembly:** crops 9:16 from measured frame height, scales, overlays captions per frame (Pillow), applies post FX/titles, pipes RGB to FFmpeg (H.264 High yuv420p 30 fps `+faststart`, `veryfast`, AAC 192k). Final also writes `out/phone_540x960.mp4` and checks ≤ 30 MB.
- **QA:** `python toolkit/qa.py projects/<name> --video <mp4> --mode preview|final` → `out/qa_report_<mode>.json/.md` + contact sheets. 19 checks preview, 20 final (adds phone copy budget): codecs, 9:16, 30 fps, yuv420p, duration, audio not silent, loudness ±2 LU, true peak, captions exact/no overlap/max words, voice/audio files exist, near-black ratio, full-black ratio, hook first cut ≤ profile, median shot within profile, saturation range, no unplanned flash, voice-to-bed ≥ 10 dB, phone copy.
- A result is "done" only when QA passes **or** every failure is explained and accepted by the owner. Never hide failures or loosen thresholds silently.
- **Current evidence:** ep01 final **PASS 20/20** (`docs/EP01-QA-REPORT.md`): first cut 1.467 s, median shot 1.500 s, loudness −16.21 LUFS, TP −4.18 dBTP, saturation 0.615, voice-to-bed 13.31 dB, captions 33 chunks/64 words exact, 0 flashes, phone copy 2.01 MB. `test_two_sentence` final PASS (7.40 s, −15.95 LUFS, TP −4.39 dBTP). v1 ep01 18/20 is historical and archived under `out/_v1_archive_20261231/`.

---

## 9. Audio and FFmpeg

- `audio_mix.py` synthesises locally with numpy/scipy/soundfile: ambience bed, SFX (`thud`, `sting`, `tick`, `whoosh` in `assets/sfx/`), one procedural music bed per profile (`horror_pad`, `soft_piano_pad`, `percussive_pulse`, `sparse_bass_pulse`, `series_theme`). Mixes voice + beds + SFX then FFmpeg `loudnorm` to profile target (TP ceiling −1.5 dBTP).
- Voice stays dominant; QA enforces voice-to-bed ≥ 10 dB. Profile levels: music −27…−22 dB, ambience −28…−21 dB, SFX −16…−11 dB.
- FFmpeg/FFprobe paths come from `toolkit/config.json` (absolute paths preferred over PATH). If missing, fix config rather than downloading tools onto C:.
- If licensed third-party music/SFX is ever supplied: ~−18 to −22 dB under voice, record licence, update credits, never use random downloads.

---

## 10. Character workflow (three separate tracks)

### Track 1 — Episode cast at runtime (working today)

`studio/cast.luau` spawns R6 characters from built-in presets (`protagonist_m`, `protagonist_f`, `townsperson_coat`, `father`, `watcher`) plus compiled creator profiles, with drawn face cards (38 PNGs) and procedural poses. `cast_profiles.luau` holds profile-derived presets.

### Track 2 — Creator-defined profiles + Sculta build (v2.0.0)

```powershell
# 1. Define a non-canon profile (template: templates/character-profile-template.json)
python toolkit/characters.py new <id> --name "<Display>" --gender m|f --note "<note>"   # in project
# or edit characters/profiles/<id>.json by hand

# 2. Validate → compile → verify in live Studio
python toolkit/characters.py validate
python toolkit/characters.py compile        # writes studio/cast_profiles.luau
python toolkit/characters.py verify         # spawns each profile in Studio, checks colours/hair/collar/face/rig/scale, cleans up

# 3. Build a real 6-part GLB locally with Sculta (free, offline)
python scripts\sculta_character.py build --profile D:\path\profile.json --out-dir D:\path\build
python scripts\validate_character.py --glb D:\path\build\<id>.glb --profile D:\path\profile.json --source D:\path\build\<id>.sculta
```

- **Profile schema** `ittown.character_profile.v1`: `id` `^[a-z][a-z0-9_]{2,30}$` not colliding with built-in presets; `gender m|f`; RGB triplets 0–255 for `skin`, `torso`, `arms`, `legs`, `shoes`, `hairColor`, optional `accent`; `hairStyle none|short|long`; `rig "r6"`; `scale 0.75–1.25`; `canon: true` only for `id == "protagonist"` with an owner-approved lock.
- **Sculta script** (`scripts/sculta_character.py`) generates Sculta-Pipe source (Head, Torso, ArmL, ArmR, LegL, LegR; R6 pivots in Sculta Z-up coordinates: Head 1.50 m, Torso 1.09 m, shoulders ±0.50 m @ 1.44 m, hips ±0.18 m @ 0.73 m), runs `sculta.exe eval --scene --json --out <glb>`, renders `quad/front/iso` previews, validates with `validate_character.py`. `generate` writes only `.sculta`.
- **GLB validation** (`scripts/validate_character.py`, stdlib): profile rules, GLB readable/glTF 2.0, no unreachable nodes, six part nodes each with mesh, triangle budget 8,000, byte budget 512,000, bounds available, height 1.55–2.35 m × scale, pivots within 0.03 m × scale of the six R6 joints. `characters/doctor.glb` passes 11/11 (4,914 tris, 184,220 bytes); Sculta fixture passes 12/12 (3,066 tris, 127,152 bytes).
- **Verified fixture:** `characters/profiles/mira_test.json` (non-canon) → compile → verify: `torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`.
- **Honest limits:** Sculta builds static rigid parts (no armature/skinning). `sculta lint` reports informational warnings (part intersections, multi-shell torso). Sculta axes: +Z up, front −Y; GLB is Y-up; `sculta inspect` uses Z-up. `--scale` outside 0.75–1.25 is rejected. **GLB → Roblox Studio import/rig/animation is NOT verified.**

### Track 3 — Permanent protagonist (owner-driven only)

- Source of truth: `assets/protagonist/identity_lock.json` (`ittown.protagonist.identity_lock.v1`). Current: `status: awaiting_owner_references`, `owner_approved: false`, all identity fields `null`, `reference_files: []`.
- Workflow: `scripts/onboard_protagonist.py status` → `set` owner-supplied fields only → `add-reference --creator ...` (copies into `assets/protagonist/references/`, hashes, dedupes; refuses C: unless explicitly allowed) → `request-approval` (reports readiness only, **never approves**) → owner runs `toolkit/protagonist.py approve --owner "<owner>" --notes "<notes>" --confirm` themselves.
- Editing an already-approved lock resets it to `needs_reapproval` and backs up the previous lock first.
- `toolkit/characters.py from-lock --id protagonist` derives a profile only from an approved lock (refuses otherwise). Status: **IMPLEMENTED BUT UNTESTED** until the owner approves a real lock.
- Forbidden: inventing/guessing fields, generating a "candidate protagonist" as canon, flipping `series/in_this_town/bible.json` `protagonist_hero.locked`, or binding a non-canon example.

### Research and Blockbench (support tools)

- **Research:** use `agent-reach web search "<query>"` / `agent-reach youtube search` (read-only), record title/URL/author/licence/what was learned in a reference table; never copy another creator's assets, text or code. Agent-Reach `--version` is invalid; use `agent-reach help`. Details + real search log: [docs/AGENT-REACH-WORKFLOW.md](docs/AGENT-REACH-WORKFLOW.md).
- **Blockbench = props and sets only, never characters.** Blockbench 5.2.4 portable is installed and SHA-256 verified. The GUI is manual (no GUI automation claimed). Workflow: `scripts/blockbench_prop.py new --id <id> --name "<Name>" --category prop|set` → model/export GLB in Blockbench → `validate --glb ... --spec ...` → `register --spec ... --glb ...` → `list`. Default budgets: prop 1,500 tris / 300 KiB; set 6,000 tris / 800 KiB. A real Blockbench-authored export has **not** been produced yet; the script was tested on a generic GLB probe. Details: [docs/BLOCKBENCH-WORKFLOW.md](docs/BLOCKBENCH-WORKFLOW.md).

---

## 11. Testing, maintenance and package commands

Run from the **skill package root** unless noted:

```powershell
python scripts\validate_skill.py                 # package contract: files, frontmatter, JSON, Python, links, secrets
python scripts\doctor.py                         # read-only project/tool preflight (expects 24 PASS, 0 WARN, 0 FAIL, 2 INFO here)
python scripts\check_glb.py characters\doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR
python scripts\validate_character.py --glb characters\doctor.glb --source characters\doctor.sculta
python scripts\integration_test.py               # 16-step end-to-end test; --skip-benchmark for speed; --json-out PATH
python scripts\benchmark.py --quick              # wrapper for <project>\toolkit\benchmark.py
python scripts\install_skill.py --package . --skills-dir "<temp>" [--dry-run]   # never test --replace on the live dir
```

Runtime tests (inside the project):

```powershell
python toolkit\pipeline.py doctor                # ok + capabilities_match + faces_ok
python toolkit\faces.py --check                 # 38/38 local + Studio, expression list match
python toolkit\plan_lint.py projects\ep01_my_family_are_spies
python toolkit\characters.py validate
python toolkit\characters.py verify             # needs live Studio
python toolkit\style_validation.py --styles horror,sad,rant,sigma,series --mode stills --force
python toolkit\benchmark.py                     # ~1–2 min, writes benchmarks\benchmark_latest.json
```

Test after every change: style JSON → `style.py --show <id>` + `style_validation.py --styles <id> --mode stills --force`; captions/voice/plan/audio → that stage in a throwaway `D:\temp\` copy (never edit production inputs in place); render/assembly/QA → short preview + `qa.py` parsed from the report, targeted `render.py --shots` for fixes; character profile → `characters.py validate/compile/verify` + Sculta build + `validate_character.py`; toolkit → `scripts/doctor.py` + `pipeline.py doctor` + affected stage + `scripts/integration_test.py`; package → `validate_skill.py`, temp install, `integration_test.py`, rebuild ZIP + `.sha256`, live reinstall with backup.

- **4 GB RAM:** one heavy stage at a time; never local LLM/heavy ASR/browser stack with Studio. No extra shadow-casting lights or DepthOfField; imported models need scripts removed and anchored.
- **HDD / slow CPU:** frames on disk; use stills/gates/previews; render in background; keep >10 GB free on D:.
- **Studio updates** change `Versions/version-*`: update `toolkit/config.json` `mcp_exe`/`content_version`, rerun `python toolkit/faces.py`; `doctor.py` checks wiring. Don't kill the user's Studio or other apps.

---

## 12. Hardware reality (measured, not guessed)

- Studio capture ≈ **0.965 fps** (1.036 s/frame) at 1096×429 viewport → 60 s short ≈ 30–35 min capture; 20 s ≈ 11 min. Encoder is not the bottleneck: 22.74 fps at 1080×1920, 70.28 fps at 540×960, Pillow overlay 26.62 fps. Disk 76.2 MB/s write, 540 MB/s cached read. Full table: [docs/HARDWARE-BENCHMARK.md](docs/HARDWARE-BENCHMARK.md).
- Use previews, partial renders, `--shots`, stills and `benchmark.py --frames` (real still-capture window) to size jobs. No invented performance numbers.

---

## 13. Licensing, safety and privacy rules

| Material | Licence / status | Rule |
|---|---|---|
| Our toolkit, docs, styles, Studio scripts, generated faces, SFX, music | Own project work | Free inside the project; no third-party code/text copied |
| `roblox-in-this-town` (laSenu) | MIT | Ideas may be adapted with attribution; keep licence text with any copied portion |
| `roblox-story-shorts` / Nafay 3D, Viral Shorts Toolkit, reference reels | No licence found | Ideas only; never copy code, text, images or assets |
| Roblox docs/mannequins; free Creator Store models | Documentation/creator terms; reference-only | Prefer building our own; if used, check licence, strip scripts, anchor, record id/creator; never re-upload or redistribute |
| ForgeGUI | Paid service | No credits spent without explicit owner approval; no `upload_image`/`artifact_publish` without consent |
| Sculta / Blockbench / Agent-Reach | Separate tools installed on D: | Do not redistribute binaries; licences not audited for redistribution here |

- Store all assets/outputs/caches on **D:** (only junctions/shortcuts on C:; pre-existing tool installs under `C:\Users\Admin\AppData\Local\...` are the machine's own). Never write project data under `C:\Users\...`.
- No secrets/tokens/API keys in docs, zips, logs or output. No Roblox uploads or publishing; no automatic YouTube/TikTok/Instagram posting. `viewer_choice.py` only prepares poll text for manual counts.

---

## 14. Known limitations and open items

- **[E]** Permanent protagonist: awaiting the owner's identity fields + references and explicit approval. `from-lock` untested until then.
- **[E]** Full-mode five-style validation (render every frame → preview → QA) not run; only stills mode (real Studio stills) was executed.
- **[E]** Sculta GLB → Roblox Studio import, scale, materials, rigging, animation: no end-to-end test. Manual `File → Import 3D` is the first candidate; get owner consent before any upload.
- **[E]** Real Blockbench-authored prop export + integration: not yet done; script tested on a generic GLB probe only.
- **[E]** Imported narration without word sidecar (ASR fallback) never run end to end.
- **[E]** Higher-resolution Studio capture (current viewport gives a narrow 9:16 crop; 1080×1920 finals are soft) not solved.
- **[A]** Agent portability beyond OpenCode 2.6.1 is by spec, not by test.
- **[E]** Repeat model-load tests via free providers can stall on quotas; package validation, installer and integration test are the reliable gates.
- Protagonist lock and `out/_v1_archive_20261231/` are intentional states/archives — not defects.

For symptoms (black capture, blank faces, stale Studio id, missing ffmpeg, QA failures, capability lint errors), read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) §10, [docs/QA-GUIDE.md](docs/QA-GUIDE.md) §5, and [docs/REPAIR-BASELINE.md](docs/REPAIR-BASELINE.md).
