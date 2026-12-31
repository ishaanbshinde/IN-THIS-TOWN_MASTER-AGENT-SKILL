---
name: in-this-town-master-skill
description: Master production skill for the owner's original "IN THIS TOWN" Roblox vertical story-short series on low-end Windows hardware. Covers story structure and five style profiles, the Studio-via-MCP rendering pipeline, voice/captions/audio/FFmpeg, QA gates, permanent protagonist identity lock, and the free Sculta-to-GLB-to-Roblox character workflow. Use when planning, building, rendering, fixing or reviewing IN THIS TOWN episodes or Roblox story shorts with the ITTown toolkit; when editing style profiles, protagonist assets or QA thresholds; or when creating a low-poly Roblox character without paying for ForgeGUI.
license: Proprietary — owner's internal project skill. No third-party code or text is redistributed; see docs/REFERENCES.md.
compatibility: Built and tested on OpenCode V2 (2.6.1) on Windows with the local ITTown project. Claude Code and Codex are addressed by the Agent Skills format but were not tested here. Full pipeline needs the local project root, Python 3.12, FFmpeg and Roblox Studio.
metadata:
  version: "1.0.0"
  project: in-this-town
  updated: "2026-12-31"
---

# IN THIS TOWN — Master Skill

This is the single entry point for producing **IN THIS TOWN** episodes and reusable character assets. It is an original project skill built from our own toolkit, our own measurements, and reviewed references. It is not a copy of any downloaded skill.

Evidence tags used everywhere in this package:

| Tag | Meaning |
|---|---|
| **[V]** | Verified here — read in a file, measured, or executed on this machine (2026-12-31 unless dated otherwise). |
| **[I]** | Inference from verified facts. Logical but not executed end to end. |
| **[A]** | Assumption, author claim, or external convention not verified on this machine. |
| **[E]** | Experiment still open. Never present as done. |

Project root for this machine: `D:\AI-Shorts\In THis town` (the folder name really has that capitalisation). All assets, renders and caches stay on **D:**.

---

## 1. Purpose and capabilities

What this skill enables:

- Write, plan and validate an IN THIS TOWN story from an impossible town rule.
- Run the voice-first pipeline: narration is the clock; every shot, caption, SFX and cut is timed from real word timestamps.
- Select and tune one of five visual style profiles (`horror`, `sad`, `rant`, `sigma`, `series`).
- Build and light Roblox scenes in Studio through Studio MCP, pose the R6 cast procedurally, and render frames into disk-based JPEGs.
- Assemble 9:16 previews/finals with captions, procedural music/SFX and loudness normalisation through FFmpeg.
- Gate every delivery with measured QA and an explicit preview approval step.
- Protect one permanent protagonist through an owner-approved identity lock.
- Build low-poly 3D characters for free in **Sculta** (no paid ForgeGUI plan) and prepare them for Roblox import.

What this skill does **not** claim:

- It is not a public-licence redistribution of third-party skills. See `docs/REFERENCES.md`.
- It does not include a finished permanent protagonist; that is awaiting owner references.
- Sculta → Roblox import and rigging is documented as a direction only; the on-machine import test was not completed. **[E]**

## 2. Activation instructions

When this skill is loaded:

1. **Read this file first.** Load only the supporting docs a task needs (map in §3).
2. **Locate the project root** (`D:\AI-Shorts\In THis town` on this machine). Run `python toolkit/pipeline.py doctor` for a read-only preflight when the task touches rendering, media or Studio.
3. **Classify the request** and follow the matching route in §4.
4. **Check the protagonist lock** before touching any protagonist asset: if `python toolkit/protagonist.py status` says `approved: false` / `ready_for_model_work: false`, do not invent, finalise or bind a protagonist. Work on examples, episode cast, or infrastructure only.
5. **Report evidence, not vibes.** Quote measured values and name what is still unverified. Use the tags above in docs and summaries.
6. **Stop and ask** before any paid ForgeGUI generation, any Roblox upload/publish, any destructive delete or overwrite, any global config change, or installing/overwriting a skill. Never print secrets.

Do not claim a render, test or install succeeded unless a command in this session showed it.

## 3. Documentation map

| Need | Read |
|---|---|
| Research, evidence, usefulness of each reference, licence table | `docs/RESEARCH.md` |
| System layers, file layout, data flow, conventions | `docs/ARCHITECTURE.md` |
| Story, voice, plan, gate, render, assemble, QA command flow | §5–§9 here; `docs/ARCHITECTURE.md` |
| Character research → Sculta → GLB → Roblox import direction | `docs/CHARACTER-PIPELINE.md` |
| The five style profiles compared and how to tune them | `docs/STYLE-PROFILES.md` |
| QA gates, 20 checks, thresholds, current results | `docs/QA-GUIDE.md` |
| Install, preflight, verify discovery | `docs/INSTALLATION.md` |
| Agent portability and limits | `docs/COMPATIBILITY.md` |
| Version history | `docs/CHANGELOG.md` |
| Sources, commits, licences | `docs/REFERENCES.md` |
| Ready-to-copy JSON / checklist | `templates/` |
| Tested helper scripts | `scripts/` |
| Validated non-canon character example | `characters/doctor.sculta` + preview PNGs |

## 4. Production routes

| Route | Use when | First step |
|---|---|---|
| **A. New episode** | User wants a new IN THIS TOWN story/short | Pick style profile → write script (§5) → run pipeline |
| **B. Fix or review an existing episode** | A project under `projects/` fails QA or looks wrong | Read its `out/qa_report_*.md` and logs → diagnose by §10 |
| **C. Style work** | Add/tune a profile or compare tones | Copy `templates/style-profile-template.json` to `style/<id>.json`; validate with `python toolkit/style.py --show <id>` |
| **D. Character work** | New character/protagonist implementation | `docs/CHARACTER-PIPELINE.md`; lock check first |
| **E. Toolkit / skill maintenance** | Change toolkit, docs, QA thresholds, package | Back up first; rerun the matching tests in §11 |

### Core project facts

| Item | Value | Evidence |
|---|---|---|
| Machine | Intel i3-4005U, 4 GB RAM, HDD, 1366×768 display | [V] docs |
| Python | 3.12.10 (Windows) | [V] |
| FFmpeg / FFprobe | 9.1 full build at `D:/Apps/Tools/ffmpeg/ffmpeg-9.1-full_build/bin/` | [V] `toolkit/config.json` |
| Caption font | `C:/Windows/Fonts/impact.ttf` | [V] |
| Render speed | **0.66 fps** (1.52 s/frame), 222 frames = 337.6 s at a 1096×520 viewport | [V] 2026-12-17 test |
| Preview / final | 540×960 CRF 24 / 1080×1920 CRF 18, 30 fps, H.264 yuv420p + AAC 192k 48 kHz | [V] |
| Final assembly | 56.3 s for 7.4 s of video (frames reused) | [V] |
| Sculta | CLI 0.4.7 at `D:\Apps\sculta\bin\sculta.exe`; MCP server `sculta-mcp.exe` | [V] |
| Doctor example export | 6 nodes, 4,914 triangles, 184,220-byte GLB, ~0.1–0.8 s eval | [V] 2026-12-31 |
| Studio MCP | `StudioMCP.exe` launched by `C:\Users\Admin\AppData\Local\Roblox\mcp.bat` (OpenCode MCP `Roblox_Studio`); Python toolkit spawns its own copy | [V] |

## 5. Story, voice and planning

### 5.1 Story rules (horror is the series spine)

- Open with **"IN THIS TOWN…"** and one impossible, visual, testable rule. **[V]** `docs/STORY_BIBLE.md`.
- A story uses ~3–5 of these ingredient families: psychological, environmental, social, mystery, audio, reality distortion.
- The protagonist has a concrete want; the rule blocks it; escalation comes from the rule.
- Plant clues on screen before the twist; the twist recontextualises the opening rule.
- Part 2 is optional. Only end on a choice when the story genuinely branches, and then the two options must lead to different Part 2 outcomes.
- Originality: never reuse the same plot with new names; never use copyrighted characters, brands, music or copied stories.
- Other styles adjust tone and pacing (see `docs/STYLE-PROFILES.md`) but keep the same narrative discipline.

### 5.2 Voice is the master clock

```powershell
python toolkit/pipeline.py voice projects/<name>
```

- `edge-tts` (`en-US-BrianNeural`) produces real `WordBoundary` timestamps; FFmpeg applies `atempo` at the profile rate; timestamps are rescaled by the measured ratio; `0.6 s` tail silence is appended. **[V]**
- Outputs: `voice.wav`, `words.json` (word, start, end, sentence, optional stress), `voice_meta.json`.
- `*word*` in `script.txt` marks the stressed caption word. Numbers are written as spoken words.
- Imported narration: `--audio file.wav` plus optional `--words-json`; ASR fallback (faster-whisper `small.en` in the `faceless-shorts` venv) is implemented but **was never run end to end** — run with Studio closed and expect ~500 MB RAM. **[E]**
- Captions alone are never accepted as voiceover.

### 5.3 Plan rules

- Author `plan.json` with shots using word anchors (`word#N`, `word#N+0.2`, `@S0`, `@S0_end-0.2`, `start`, `end`) or explicit seconds. `pipeline.py plan` writes `plan_resolved.json`; never hand-edit resolved times.
- Every shot needs `why`; every shot starts/ends on an anchor or explicit time; the last shot reaches `end`.
- The validator raises errors on non-positive duration or unknown actors, and emits warnings for: missing `why`, hold when the profile forbids holds, static single station longer than `static_max_s`, close-up directly after close-up, late first shot, short last shot, plus profile gates for hook cut, duration band, median/max/min shot length, CU/two-shot/moving share, voice wps, flash count and black/fade ratio. **[V]** `toolkit/story_plan.py`.
- `python toolkit/pipeline.py plan projects/<name> --gate` also runs pre-pixel gates via `toolkit/gate.py`: 9:16 composition projection and reverse-seek determinism inside Studio, without capturing frames. **[V]** code exists; gate results depend on the open Studio scene.

## 6. Style profiles (summary)

Select in `projects/<name>/project.json`: `{"style": "horror", "style_overrides": {...}}` (falls back to `plan.json`, then default `horror`). Details: `docs/STYLE-PROFILES.md`.

| id | Label / use | Length | First cut ≤ | Voice rate | Captions | Shot median / max | CU share | Mood default | Audio target / music |
|---|---|---|---|---|---|---|---|---|---|
| `horror` | Classic IN THIS TOWN horror | 45–90 s | 1.5 s | 1.35×, −3 Hz | phrase lower-third, max 3 words/16 chars, upper, `#ff4c44` highlight | 1.4–2.4 s / 3.5 s | 0.20–0.65 | bluehour | −15 LUFS, `horror_pad` |
| `sad` | Emotional / melancholic | 60–120 s | 2.0 s | 1.22×, −5 Hz | phrase, 3 words/18 chars, lower | 2.0–3.2 s / 6.0 s | 0.25–0.75 | warm | −15 LUFS, `soft_piano_pad` |
| `rant` | Fast talk-driven, no parkour | 40–75 s | 1.2 s | 1.48×, −1 Hz | single centre, 1 word/14 chars, upper, yellow | 1.2–1.9 s / 2.8 s | 0.35–0.85 | daylight | −14 LUFS, `percussive_pulse` |
| `sigma` | Stoic, cinematic | 45–75 s | 1.5 s | 1.24×, −8 Hz | single centre, 2 words/14 chars, upper, grey | 2.0–3.0 s / 4.5 s | 0.15–0.60 | sigma_night | −15 LUFS, `sparse_bass_pulse` |
| `series` | Episodic continuity | 45–120 s | 3.0 s | 1.30×, −3 Hz | phrase, 3 words/18 chars, upper, cyan | 1.5–2.8 s / 5.0 s | 0.20–0.65 | bluehour | −15 LUFS, `series_theme` |

- Profiles are data, not code: `style/<id>.json` holds `story`, `voice`, `captions`, `camera`, `look`, `audio`, `qa`. `toolkit/style.py` deep-merges with built-in defaults.
- `sad`, `sigma`, `series` (and `horror`) allow `hold` shots; `rant` does not.
- `series` adds recap (`PREVIOUSLY`, max 3 s) and episode cards from `series/<name>/bible.json`; `toolkit/series.py --lint <project> in_this_town` enforces canon, places and moods.
- Verified so far: all five profiles load; caption chunks build with exact sync on the 64-word ep01 script (horror 33, sad 32, rant 64, sigma 64, series 32); all five music styles synthesise. Only horror has a finished rendered episode, and that episode predates the style layer. **[V]**

## 7. Architecture and development conventions

Text diagram:

```
script.txt + style/<id>.json
   └─ voice.py ──► voice.wav + words.json + voice_meta.json
          └─ story_plan.py + plan.json ──► plan_resolved.json (+ gate.py pre-pixel gates)
                 └─ captions.py ──► captions.json
                 └─ audio_mix.py ──► audio_mix.wav (procedural music/ambience/SFX + loudnorm)
                        └─ render.py ──► frames/f_XXXXX.jpg  (Studio MCP screen_capture, resumable)
                               └─ assemble.py ──► preview_540x960.mp4 / final_1080x1920.mp4 (+ phone copy)
                                      └─ qa.py ──► qa_report_*.json/.md + contact sheets
```

- **Toolkit** (`toolkit/`): Python orchestrator and stages (`pipeline.py`, `voice.py`, `story_plan.py`, `captions.py`, `audio_mix.py`, `render.py`, `assemble.py`, `qa.py`, `gate.py`, `style.py`, `series.py`, `protagonist.py`, `studio_mcp.py`, `faces.py`, `viewer_choice.py`, `query.py`).
- **Studio** (`studio/`): Luau modules loaded into `_G.ITTown`: `core`, `light`, `cast`, `camera`, `town`, `scene`; `scene.frame(t)` is a pure function of time; `render.py` calls `_G.frame(t)` (bare `frame` is nil). Cast poses are procedural on `Motor6D.C0`; no Roblox animation assets are required.
- **Assets** (`assets/`): generated R6 face PNGs (`faces/`, 16 expressions × 2 genders, installed into Studio's local `content/textures/ittown_faces/` — no upload), original SFX WAVs (`sfx/`), protagonist lock (`protagonist/`), verification images.
- **Config**: `toolkit/config.json` is the single source for paths, Studio, voice, audio, video, ASR. No credentials in it. ForgeGUI flags `allow_paid_generation`, `allow_upload`, `allow_publish` stay `false` unless the owner explicitly approves.
- **Projects**: `projects/<name>/` holds inputs (`script.txt`, `plan.json`, `project.json`) and generated artifacts (`voice.*`, `words.json`, `captions.json`, `audio_mix.wav`, `frames/`, `stills/`, `out/`, `logs/runlog.jsonl`).
- **Conventions**: Python 3.12, standard library + Pillow/numpy/scipy/soundfile/edge-tts; Windows PowerShell; JSON UTF-8; all outputs on D:; generated files never hand-edited (regenerate instead); backup before substantial edits; never delete approved or backup material; secrets never printed.

Read `docs/ARCHITECTURE.md` before changing module boundaries or adding a stage.

## 8. Rendering and assembly pipeline

```powershell
python toolkit/pipeline.py doctor                                  # preflight
python toolkit/pipeline.py voice   projects/<name>                 # §5.2
python toolkit/pipeline.py plan    projects/<name> [--gate]        # resolve anchors + warnings (+ gates)
python toolkit/pipeline.py check   projects/<name>
python toolkit/pipeline.py captions projects/<name>
python toolkit/pipeline.py audio   projects/<name>
python toolkit/pipeline.py stills  projects/<name> --times 0,1.5,3 # 9:16 stills + contact sheet
python toolkit/pipeline.py preview projects/<name> --seconds 10    # render + assemble 540x960 + QA
# show preview to the owner and wait for approval
python toolkit/pipeline.py final   projects/<name> --approved      # 1080x1920 + phone copy + QA
```

- **Studio session**: `studio_mcp.py` spawns one `StudioMCP.exe`, resolves Studio by `place_name`, loads Luau modules, and keeps the scene. If the `studio_id` changed, it re-resolves. Studio must be **visible and foreground** during capture; minimized/covered Studio yields black frames (`render.py` restores/foregrounds it). `screen_capture` is sent with `datamodel_type: "Edit"`.
- **Frames**: `projects/<name>/frames/f_00000.jpg`, global index, resumable (existing > 1.5 KB skipped unless `--force`). Partial re-renders: `--start/--end` or `--shots` in `render.py`. Frame render state is in `render_meta.json`. No full video is held in RAM.
- **Assembly**: `assemble.py` crops 9:16 from the **measured** frame height, scales to preview/final, overlays captions per frame (Pillow), applies post FX (flash/black/tint/desat/fade) and titles, pipes raw RGB to FFmpeg; H.264 High, yuv420p, 30 fps, `+faststart`, `veryfast` preset, AAC 192k. Final mode also writes `out/phone_540x960.mp4` (checked against a ≤30 MB budget).
- **Pre-pixel gates first**: composition/framing mistakes and non-deterministic state should be caught by `gate.py` or stills before spending 45+ minutes rendering.
- **Time budget**: 60 s short ≈ 1,800 frames ≈ 45 min render on this laptop. Use previews, partial renders and background runs.

## 9. QA procedures

`python toolkit/qa.py projects/<name> --video <mp4> --mode preview|final` measures the encoded MP4 and writes `out/qa_report_<mode>.json/.md`, `qa_contact_sheet_<mode>.jpg`, `qa_shots_<mode>.jpg`, `qa_hook_<mode>.jpg`. **[V]**

- 19 checks for preview, 20 for final (adds `phone_copy_within_budget`): codecs, 9:16, 30 fps, yuv420p, duration, audio not silent, loudness ±2 LU of profile target, true peak, captions, voice/audio files exist, near-black ratio, full-black ratio, hook first cut within profile, median shot within profile, saturation within profile range, no unplanned flash, voice-to-bed ≥ 10 dB, phone copy budget. Exact list and formulas: `docs/QA-GUIDE.md`.
- A result is only "done" when QA passes **or** every failure is explained and accepted. Failed checks are never hidden.
- **Approval gate**: `pipeline.py final` refuses without `--approved`. Show the preview (and contact sheets) to the owner first.
- **Current evidence**: `test_two_sentence` preview/final PASS (e.g. −15.95 LUFS, true peak −4.39 dBTP, 32/32 caption words in 12 chunks). Legacy `ep01_my_family_are_spies` final under the current `horror` profile: **FAIL 18/20** — first cut 1.867 s > 1.5 s, and `phone_540x960.mp4` is missing because that earlier final was assembled without `--phone`; loudness −16.21 LUFS, true peak −4.18 dBTP, captions 33 chunks / 64 words exact. **[V] 2026-12-31 re-run.**

## 10. Audio and FFmpeg workflow

- `audio_mix.py` synthesises everything locally with numpy/scipy/soundfile — no copyrighted or downloaded audio: ambience bed, SFX bank (`thud`, `sting`, `tick`, `whoosh` in `assets/sfx/`), and one procedural music bed selected by the profile (`horror_pad`, `soft_piano_pad`, `percussive_pulse`, `sparse_bass_pulse`, `series_theme`). Then it mixes voice + beds + SFX cues and runs FFmpeg `loudnorm` to the profile target (true peak −1.5 dBTP). **[V]**
- Voice stays dominant; `qa.py` enforces voice-to-bed ≥ 10 dB. Profile levels: music −27…−22 dB, ambience −28…−21 dB, SFX −16…−11 dB.
- FFmpeg lives at the absolute path in `toolkit/config.json` (`ffmpeg`/`ffprobe`); prefer `config.json` paths over PATH. If FFmpeg is missing, configure the fallback path rather than downloading tools onto C:.
- If licensed third-party music/SFX is ever supplied, keep it at roughly −18 to −22 dB under voice, record its licence, and update credits; never feed it from a random download.

## 11. Hardware constraints and testing rules

- **4 GB RAM**: never run a local LLM, heavy ASR, a browser stack and Studio at once. ASR runs with Studio closed. Avoid extra shadow-casting lights (one shadow key per mood; practicals do not cast shadows). Avoid DepthOfField/blur. Free models must have all scripts removed and be anchored before use.
- **HDD / slow CPU**: work in small steps; keep frames on disk; use `--shots`/`--start/--end`; render in background; check disk free space on D: before long renders (>10 GB recommended).
- **Studio updates** change `Versions/version-*`: keep `toolkit/config.json` `mcp_exe`/`content_version` current, then rerun `python toolkit/faces.py` so faces resolve again. Stale `StudioMCP.exe` processes are harmless; do not kill Studio or the user's other apps.
- **Test after every change**:
  - style JSON → `python toolkit/style.py --show <id>`;
  - captions/voice/plan/audio → run that pipeline stage in a throwaway project copy under `D:\temp\` (never edit production inputs in place);
  - render/assembly/QA → a short preview plus `qa.py`; parse the report rather than eyeballing;
  - package changes → `python scripts/validate_skill.py` from this package + `python scripts/install_skill.py` into a temp skills dir;
  - Sculta/GLB → `sculta.exe eval ... --out` then `python scripts/check_glb.py <glb>` and render a front/iso preview PNG.
- Re-run the skinning/Studio capture only while watching the Studio window; if Studio drops, stop and report instead of assuming.

## 12. Character creation and Sculta integration

Two separate things, never confuse them:

1. **Episode cast** — built at runtime in Studio from R6 presets (`cast.luau`: `protagonist_m`, `protagonist_f`, `townsperson_coat`, `watcher`) with drawn face cards and procedural poses. This is what the existing renders use. **[V]**
2. **Permanent protagonist** — owner-designed only. `assets/protagonist/identity_lock.json` is the source of truth; all identity fields start `null`. The asset is decomposed into identity / model / materials / rig / animation / lighting / camera components (`asset_manifest.json`). Do not fill identity, generate a candidate, approve, or flip `series/in_this_town/bible.json` `protagonist_hero.locked` without the owner's references and explicit sign-off. `python toolkit/protagonist.py approve --owner ... --confirm` is the only approval path. **[V]**

### Sculta route (free; replaces paid ForgeGUI character generation)

1. **Research the look** from free public references (Roblox catalog/wardrobe, Creator Store previews) and record sources; never copy another creator's asset, image, script or character.
2. **Spec** the character with `templates/character-spec-template.json` (identity fields only from approved lock or owner notes; palette; six body parts; joint pivots; triangle budget).
3. **Model in Sculta** (`D:\Apps\sculta\bin\sculta.exe` 0.4.7; MCP `sculta.eval` available). Sculta axes: `+Z` up, **front = −Y**, metres. Pipe syntax only: `mat(...)` as a pipe step, `bevel(all, w, segs=n)`, `rot` rotates about the origin then `move` to place, `add` unions keeping materials, `cut(b, at=...)`, `_name` hides helpers from `--scene`, finish each exposed part with `| pivot((x,y,z))` and list parts in `out = [...]`. Do not mix `group()` with part names (it duplicated node names). See `characters/doctor.sculta`.
4. **Preview**: `sculta.exe render --scene -o preview.png --view front|iso|left|right|back|top|quad --size 720 character.sculta`; inspect PNGs and iterate.
5. **Export GLB**: `sculta.exe eval --scene --out character.glb character.sculta`. Check node names `Head, Torso, ArmL, ArmR, LegL, LegR`, pivots at joints, triangle count and bounds with `scripts/check_glb.py`. Example doctor: 4,914 tris, 184,220-byte GLB, ~2.07 m tall. **[V]**
6. **Import into Roblox Studio** — **not yet verified on this machine [E]**. Candidate routes: Studio's manual **File → Import 3D** and/or Open Cloud asset import (FBX/glTF) with explicit owner approval; automated avatar helpers (`auto_setup_avatar`, `generate_mesh`) exist in the Roblox Studio MCP tool catalog but were not executed here. After import, verify scale (metres → studs), orientation (GLB front +Z), material fidelity and naming. Do not upload anything to Roblox without consent.
7. **Rig and animate**: map the six parts to R6/R15 or custom rig joints; verify pivots allow head turn, arm/leg swing. Until tested, treat as direction only.
8. **Verify against the lock** with turnaround/stills and owner review; only then mark the manifest component approved.

Full commands, pitfalls and a worked example: `docs/CHARACTER-PIPELINE.md`. The doctor is a **non-canon example**, not the permanent protagonist.

## 13. Licensing and asset-management rules

| Material | Licence / status | Rule |
|---|---|---|
| Our toolkit, docs, styles, studio scripts, generated faces, SFX, music | Own project work | Free to use inside the project; no third-party code/text copied. |
| `roblox-in-this-town` (laSenu) | MIT | Ideas may be adapted with attribution; keep its licence text with any copied portion. |
| `roblox-story-shorts` / Nafay 3D skills, Viral Shorts Toolkit, reference reels | No licence found | **Ideas only. Never copy code, text, images or assets.** Re-implement in our own words/code. |
| Free Creator Store models / catalog clothing | Roblox platform terms + creator rights | Prefer building our own; if used, check thumbnail, delete every script, anchor, record asset id and creator. Never re-upload others' assets. |
| ForgeGUI | Paid service | Do not spend credits or call paid generation without explicit owner approval; free reads only. Never `upload_image`/`artifact_publish` without consent. |
| Sculta | Tool installed at `D:\Apps\sculta` | Separate tool; its licence was not audited here. Do not redistribute its binaries. |

- Store every asset/output on **D:**; never bundle secrets, API keys, tokens, or ForgeGUI key files in docs, zips or logs.
- No automatic publishing to YouTube/TikTok/Instagram and no Roblox uploads. `viewer_choice.py` only prepares poll text and manual counts.

## 14. Known limitations and open experiments

- **[E]** Sculta GLB → Roblox Studio import, scale, materials, rigging and animation: no end-to-end test. A launch attempt on 2026-12-31 did not connect to Studio MCP (`list_roblox_studios` returned `[]`; the Studio process exited before capture).
- **[E]** `sad`, `rant`, `sigma`, `series` have no end-to-end rendered episode; only profile load, caption chunking and music synthesis are verified.
- **[E]** Imported-voice ASR fallback without a sidecar is implemented but never run.
- **[E]** Live hooks: `toolkit/config.json` `studio.mcp_exe` still names an older Studio version folder; update it (and `content_version`) after confirming the current `Versions/version-*` folder.
- **[I]** Studio viewport (~1096×520 observed) gives a ~292–337 px wide 9:16 crop, so 1080×1920 finals look soft. Larger viewport or high-res device emulation would help; not solved.
- **[A]** Agent portability beyond OpenCode is by spec, not by test.

For troubleshooting symptoms (black capture, blank faces, stale Studio id, missing ffmpeg, QA failures), read `docs/ARCHITECTURE.md` §Errors and `docs/QA-GUIDE.md` §Failure playbook.
