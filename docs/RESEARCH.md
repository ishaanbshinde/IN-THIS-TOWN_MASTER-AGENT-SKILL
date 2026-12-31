# RESEARCH — What this skill is built on

Consolidated 2026-12-31 from the owner's project files, the owner-supplied skill archives and reference videos, our earlier GitHub / Agent Skills research, and fresh tests run while building this package. Every claim is tagged:

| Tag | Meaning |
|---|---|
| **[V]** | Verified here — read in the source file, measured, or executed in this session/project. |
| **[I]** | Technical inference from verified facts; logical, not executed end to end. |
| **[A]** | Assumption, author claim or external convention not verified on this machine. |
| **[E]** | Open experiment; logged in §7. Never presented as done. |

Nothing in this skill was copied from a third-party skill. Where a reference had no licence, only general ideas were used and the wording/code here is our own.

---

## 1. Sources consolidated

| Group | Sources | How it was used |
|---|---|---|
| Owner's live project | `D:\AI-Shorts\In THis town\` — `toolkit/` (28 files), `studio/` (8 Luau modules), `style/` (5 JSON), `series/in_this_town/bible.json`, `assets/`, `projects/ep01_my_family_are_spies/`, `docs/` (16 reports), `toolkit/config.json` | Primary verified evidence: architecture, measured numbers, current QA state, open issues. |
| Owner-supplied skill archives | `roblox-story-shorts.zip` (Nafay 3D, 35,042 B); `HI Ishan\roblox-story-shorts\SKILL.txt`; `ai-video-editor.zip` (Nafay 3D); `Viral Shorts Toolkit with Free DeepSeek.zip` (11 skills); `faceless-shorts-skill.zip`; `voxel-song-video`, `voxel-lyric-video.skill`; `Edit-Kit.zip`; `gemini\cartoon-short-kit.zip`; `Motion Design Skill.zip`; `reachmora-2d-longform.zip` | Reviewed for useful ideas and licence status (§3). Only licence-clean ideas were adapted. |
| Reference video | "Last Meal" ("In this town…" Roblox story short) analysed earlier in `docs/REFERENCE-REVIEW.md` | Analysis only; nothing copied. |
| Owner's Agent Skills / OpenCode research | `D:\Apps\OpenCode\outputs\agent-skills-discovery\REPORT.md`, `PROGRESS.md`, `tests\run_test.py`, event logs; `D:\Apps\OpenCode\downloads\skill-research\` clones | Format rules, OpenCode V2 discovery/loading facts, test harness pattern, installed-skill inventory and licence/attribution metadata. |
| Agent Skills specification | `agentskills/agentskills` repo mirror (commit `83021e2`, 2026-11-04): `docs/specification.mdx`, `docs/client-implementation/adding-skills-support.mdx`, `skills-ref` validator source | Frontmatter schema, naming constraints, directory-matching rule, discovery conventions. |
| GitHub skill repos | `vercel-labs/agent-skills` (`18e8440`), `anthropics/skills` (`719bc4d`), `obra/superpowers` (`522986d`), `mattpocock/skills` (`558baad`), `DietrichGebert/ponytail` (`c018488`), `gamedev-skills/awesome-gamedev-agent-skills` (`87a50af`) | Format/quality patterns and the Roblox knowledge skills installed 2026-12-30 (Apache-2.0). No text copied. |
| Tools on this machine | Sculta 0.4.7 (`D:\Apps\sculta\bin\sculta.exe`, `sculta-mcp.exe`); Roblox Studio 0.751.0.7511608 (`version-0f7d2691d8c34f57`); FFmpeg 9.1; Python 3.12.10; edge-tts 7.4.2; Pillow 13.0.0; numpy 2.5.5; scipy 1.18.1; soundfile 0.14.0; faster-whisper 1.2.1 in an isolated venv | Verified capabilities and commands (§4). |

### 1.1 Owner's Instagram reference reels (from the earlier ecosystem research)

Four reels were transcribed and analysed in `agent-skills-discovery/REPORT.md` §3: `DhkGMyEBEdi` (free GitHub tools), `Dhkrr5iukNF` (Roblox game dev with Claude Code), `DhigqbTTii4` (five problems / five tools) and `Dhhe-navNoo`; a fifth URL duplicated reel #3. Only the findings relevant to skills and Roblox workflows were carried into this skill:

- Skills are plain folders with `SKILL.md` and optional resources; discovery and progressive disclosure matter more than a big prompt. **[V]** (spec + OpenCode docs)
- Do not run unvetted repository installer scripts; copy only audited content or write first-party adaptations. **[V]** (applied in the earlier research; applied here by shipping our own scripts)
- Preserve existing skills and configurations; never overwrite an id silently. **[V]** (enforced by `scripts/install_skill.py`)
- Roblox development benefits from a disciplined Studio + MCP loop with small verified steps. **[V]** (project's own pipeline; see `ARCHITECTURE.md`)

---

## 2. Verified facts about this project (measured or read)

### 2.1 Pipeline and performance

| Fact | Value | Source / evidence |
|---|---|---|
| Render throughput on i3-4005U, 4 GB RAM, HDD, Studio visible | **0.66 fps** (1.52 s/frame); 222 frames = 337.6 s at viewport 1096×520 | [V] `docs/FINAL-REPORT.md`, `docs/TOOLS.md` |
| Preview assembly (540×960, 7.4 s) | 15.2 s, ~1.04 MB | [V] 2026-12-17 test |
| Final assembly (1080×1920, 7.4 s, frames reused) | 56.3 s, ~7.06 MB | [V] 2026-12-17 test |
| Captions for the 64-word ep01 script across all 5 profiles | horror 33 chunks, sad 32, rant 64, sigma 64, series 32; every chunk passes `assert_caption_sync`; single-word modes produce 64 chunks | [V] re-measured 2026-12-31 (`captions.build_chunks`) |
| Five procedural music styles | `horror_pad`, `soft_piano_pad`, `percussive_pulse`, `sparse_bass_pulse`, `series_theme` synthesised locally | [V] earlier this session, `toolkit/audio_mix.py` |
| Plan validator | errors on non-positive shot duration / unknown actor; warnings for missing `why`, forbidden holds, static station over `static_max_s`, consecutive close-ups, late first shot, short tail, and profile gates (hook cut, duration band, shot min/median/max, CU/two-shot/moving share, wps, flash, black/fade) | [V] read `toolkit/story_plan.py` |
| QA engine | 19 checks preview + `phone_copy_within_budget` on final; measures the encoded MP4, not source files | [V] read `toolkit/qa.py`; results below |
| `test_two_sentence` integration test | Preview + final **PASS**; −15.95 LUFS, TP −4.39 dBTP, 32/32 caption words in 12 chunks; 222 frames | [V] 2026-12-17, `projects/test_two_sentence/out/` |
| Legacy `ep01_my_family_are_spies` final under current `horror` profile | **FAIL 18/20**: `hook_first_cut_within_profile` (1.867 s > 1.5 s) and `phone_copy_within_budget` (file missing; final was assembled without `--phone`). −16.21 LUFS, TP −4.18 dBTP, LRA 3.7, 33 chunks / 64 words exact, cuts 11/11 matched, median 1.783 s, saturation 0.615 inside [0.18, 0.72] | [V] re-ran `qa.py` 2026-12-31; `projects/ep01_my_family_are_spies/out/qa_report_final.{json,md}` |
| `qa.py` run that produced the prior report used the older horror saturation range [0.10, 0.55] | Legacy report threshold block showed [0.1, 0.55]; current `style/horror.json` is [0.18, 0.72], which is why the 2026-12-31 re-run clears saturation | [V] compared old JSON threshold to current style JSON |
| Style profile selection | `project.json` `style` + `style_overrides` → `plan.json` `style` → default `horror`; deep merge over built-in base | [V] read `toolkit/style.py` |
| Protagonist lock | `status: awaiting_owner_references`; `approved: false`; missing identity fields listed; 0 references; components `not_started` / `template_only` | [V] `python toolkit/protagonist.py status`, 2026-12-31 |

### 2.2 Studio / MCP pitfalls (project-measured, aligned with the free-route reference)

- `screen_capture` requires `datamodel_type: "Edit"` in the current build; minimized or covered Studio returns black frames, so the renderer restores and foregrounds the window. **[V]** `docs/KNOWN-ISSUES.md`
- Bare `frame(t)` is nil in `execute_luau`; use `_G.frame(t)`. **[V]**
- `studio_id` changes after Studio reconnects/reopens; re-resolve by place name instead of trusting the stored id. **[V]**
- `StarterPlayer.AvatarJointUpgrade` cannot be read/set from plugin Luau; the project sidesteps this by posing R6 rigs procedurally on `Motor6D.C0` with a fixed rest table. **[V]**
- Face textures are installed into Studio's local `content/textures/ittown_faces/` and loaded via `rbxasset://textures/…`; a Studio update changes the `version-*` folder, so rerun `faces.py`. No Roblox upload is used. **[V]**
- Face sets can lag one capture; preload all expressions via `ContentProvider:PreloadAsync` with parented ImageLabels and warm up before rendering. **[V]**
- `screen_capture` with identical camera parameters can return a cached image; nudge the camera. **[V]** (both project and reference gotchas)
- Viewport size varies with window size (1360×500, 1182×460, 1096×520 observed); assembly always crops 9:16 from the measured frame. **[V]**
- Studio viewport is small on the 1366×768 laptop → 9:16 crop ≈ 292–337 px wide → 1080×1920 final is upscaled and soft. **[V]** measured, unsolved.
- `Lighting.Technology` cannot be set/read through the plugin API; the owner changes it manually if needed. **[V]** (reference gotchas; consistent with project practice).
- Update state at packaging time (2026-12-31): Studio on this machine is `version-0f7d2691d8c34f57` and `mcp.bat` points there, while `toolkit/config.json` `studio.mcp_exe` / `content_version` still name `version-f4c79f07a7ec40d0`; the toolkit has a fallback scan. `opencode mcp list` showed `forgegui`, `Roblox_Studio`, `sculta` connected, but the last launch attempt's Studio process exited before the MCP server listed any Studio (`list_roblox_studios` → `[]`). **[V]** session notes.

### 2.3 Sculta verification (2026-12-31)

| Check | Result | Tag |
|---|---|---|
| CLI | `D:\Apps\sculta\bin\sculta.exe` version 0.4.7; MCP server `sculta-mcp.exe` reachable via `tools.sculta` (`eval`, `export`, `inspect`, `tx`) | [V] |
| Coordinate probe | Sculta is `+Z` up, front = `−Y`, units metres; exported GLB is glTF Y-up `(x, z, −y)` with front `+Z`; confirmed by a probe model rendered from front/back/left/right | [V] |
| Syntax findings | `mat()` works only as a pipe step; `bevel(all, w, segs=n)` (no `edges` argument); `rot(...)` rotates around the world origin, so rotate first then `move(...)`; `add()` unions and keeps multiple materials as separate primitives; `cut(b, at=...)`; identifiers starting with `_` are hidden from `--scene` export; `pivot((x,y,z))` last sets the GLB node translation; `group()` alongside part names duplicated node names and was dropped | [V] trial and error, then re-export verified |
| Doctor example | `D:\temp\sculta-test\doctor.sculta`: 6 root mesh nodes `Head, Torso, ArmL, ArmR, LegL, LegR`; 13 materials; total height ≈ 2.07 m; pivots at neck/shoulder/hip joints; **4,914 triangles**; GLB 184,220 bytes (≈180.1 KiB); eval ~0.1–0.8 s | [V] |
| Previews | `doctor_front.png`, `doctor_iso.png`, `doctor_back.png` rendered with `sculta.exe render --scene -o … --view … --size 720` and visually checked | [V] |
| Roblox import | Not tested. Studio launch test spawned `RobloxStudioBeta.exe` (PID 11712, ~338 MB working set) but MCP listed no studios and the process exited before a second capture | [E] |

### 2.4 Agent Skills / OpenCode facts

- `SKILL.md` needs YAML frontmatter with `name` (≤64 chars, lowercase letters/digits/hyphens, no leading/trailing/double hyphens, **must equal the directory name**) and `description` (≤1024 chars); optional `license`, `compatibility` (≤500), `allowed-tools`, `metadata`. **[V]** `skills-ref/src/skills_ref/validator.py`, `docs/specification.mdx`.
- Recommended structure: `skill-name/SKILL.md`, `scripts/`, `references/`, `assets/`; progressive disclosure tier 1 = name+description, tier 2 = SKILL.md body (guideline < 5000 tokens), tier 3 = linked resources. **[V]** spec + client guide.
- Cross-client discovery conventions (per spec guide): project `<project>/.<client>/skills/` and `<project>/.agents/skills/`; user `~/.<client>/skills/` and `~/.agents/skills/`. OpenCode V2 scans its config skills folder (`~/.config/opencode/skills`, here junctioned to `D:\Apps\OpenCode\config\skills`) and project skills. **[V]** guide + OpenCode docs summary in `agent-skills-discovery/REPORT.md` §5.1.
- OpenCode V2.6.1 on this machine exposes discovered skills through the running server: `opencode-cli.exe api get /api/skill`. The earlier research found 98 entries (95 skills + 3 built-ins), 37 newly installed skills appeared immediately without restart, folder ID = skill name, `disable-model-invocation: true` maps to `autoinvoke: false`, and `license`/`compatibility`/`metadata` are accepted without interpretation. **[V]** `REPORT.md` §5.1, §7.1.
- Auto-invocation was demonstrated for 8 skills using real `opencode run --format json` sessions with a free model (`tests/run_test.py`), while free tiers rate-limit and small models sometimes load a skill without finishing an answer. **[V]** `REPORT.md` §7.2.
- The earlier research installed 37 skills adapted for OpenCode from open, licensed sources (Superpowers, Vercel, Anthropic, etc.) and backed them up before install; existing 48 skills + 10 pre-existing files were hash-verified unchanged. **[V]** `REPORT.md` §1, §6.

---

## 3. Usefulness analysis of owner-supplied skills

Legend: **Borrow** = worthwhile idea adopted in our own words/code · **Adapt** = partially useful after rework · **Avoid** = not used. Licence column reflects what was found in the supplied material.

| Reference / what it is | Licence found | Useful parts (Borrow / Adapt) | Rejected or unsafe parts (Avoid) |
|---|---|---|---|
| **roblox-story-shorts** (Nafay 3D; `roblox-story-shorts.zip`) — full Roblox story-short skill on Studio MCP | **None found** → ideas only | **Route B free path**: Creator Store free models via `search_asset`, delete every script, anchor; catalog ClassicShirts/ClassicPants ids for clothing; code-drawn faces; local music/SFX for the edit. **Gotchas**: Studio MCP `video_capture` ~10 fps and 30 s cap (never for finals); don't run Client `execute_luau` during a take; studio id changes; cached `screen_capture`; no localhost HTTP from Studio; upload_image needs http URLs; heavy builds in chunks. **14 shot recipes** as a framing vocabulary. **Local voice** (Kokoro + faster-whisper) with its PyAV decode workaround. | Route A paid ForgeGUI generation (3D props, clothing/face sheets, music, SFX) — replaced by our own procedural assets and the free Sculta character route. Code/text not copied. Its R15 `AnimationConstraint` rig conventions differ from our R6 `Motor6D` approach and were not adopted. |
| **`HI Ishan\roblox-story-shorts\SKILL.txt`** (9,776 B) | None found | Nothing new: it is a garbled copy of `roblox_style_3d` (Three.js/Vite/edge-tts/headless Chrome), not the ForgeGUI skill. | Not used as a source; its tools cannot drive Roblox Studio. |
| **ai-video-editor.zip** (Nafay 3D; 7 style library, local Whisper + headless Chromium) | None found | General idea of named visual styles and a headless preview loop. | Not a Roblox Studio pipeline; code/text not used. |
| **Viral Shorts Toolkit with Free DeepSeek** (Azou; 11 Three.js-heavy skills + PDF) | None found | High-level structural ideas (hook first, one visual metaphor per beat, cinematic framing) already present in our own STORY_BIBLE/REFERENCE-REVIEW. | Three.js/HTML rendering stack, code and text not used. |
| **faceless-shorts-skill.zip** (187 files, 6 styles, local AI voice) | None found in the material used | Its isolated virtualenv is what hosts our optional `faster-whisper small.en` ASR dependency (`D:\Apps\OpenCode\skills-deps\faceless-shorts\venv`). | None of its video styles/workflows adopted; no code copied. |
| **voxel-song-video / voxel-lyric-video** (Gemini upload workflow) | None found | Nothing needed for the current pipeline. | Gemini upload/authoring workflow not used. |
| **Edit-Kit.zip**, **Motion Design Skill.zip**, **reachmora-2d-longform.zip**, **cartoon-short-kit.zip** | Varies; not used | Reviewed only. | Not applicable to Roblox Studio production; not copied. |
| **`roblox-in-this-town`** (laSenu, installed) | **MIT** | General viral-story baseline and troubleshooting mindset; can be adapted with attribution. Our skill references it as a separate installed skill rather than duplicating it. | No code or text copied into this package. |
| **`roblox-characters`, `roblox-studio-workflow`, other `roblox-*`** (gamedev-skills, installed) | **Apache-2.0** (with NOTICE/ATTRIBUTION) | Roblox API knowledge (R6/R15, Humanoid, Studio MCP usage) available as separate skills; referenced, not bundled. | No text copied. |
| **Reference video "Last Meal"** | Third-party video | Analysed earlier for pacing/framing lessons recorded in `docs/REFERENCE-REVIEW.md`. | No footage, audio, characters, story or assets reused. |

---

## 4. Experimental findings from building this package

These are new results from 2026-12-31, not claims inherited from earlier reports:

1. **Sculta can build a rig-ready blocky character for free** — six named root nodes with joint pivots, multi-material, ~4.9k triangles, exported to GLB in under a second of eval time. **[V]**
2. **Style-aware captions work across all five profiles** — 33 / 32 / 64 / 64 / 32 chunks for the same 64-word script, all passing exact-coverage sync. **[V]**
3. **Current-horror QA on the legacy ep01 final is 18/20, not a pass** — the two real issues are a 1.867 s first cut and a missing phone copy; saturation now passes because the horror saturation band was widened to [0.18, 0.72]. **[V]**
4. **OpenCode V2 can discover a newly installed skill via `/api/skill`** — verified again for this package: after installing `in-this-town-master-skill`, `GET /api/skill` went 98 → 99 entries and returned the skill's path and 25,241-char content. Details in `docs/INSTALLATION.md` §7. **[V]**
5. **Studio MCP was not reachable during the Sculta import test window** — `list_roblox_studios` returned empty and the Studio process exited. This is an environment/timing failure, not proof that import cannot work. **[V]** observation; import remains **[E]**.

---

## 5. Recommendations (ranked)

1. **Keep the voice-first pipeline.** Every timing decision comes from real word timestamps; do not move to caption-estimated timing.
2. **Render previews, never full finals, until the owner approves.** On this laptop a 60 s short is roughly a 45-minute render; previews and `--shots` partial renders are the iteration loop.
3. **Fix the two legacy ep01 QA failures before treating that episode as a template**: cut to shot 2 by 1.5 s (or adjust the opening shot) and assemble finals with `--phone`.
4. **Finish one episode per new style only after a cheap pilot**: a 5–15 s pilot through voice → plan → captions → audio → preview proves the profile's pacing/audio before a full render.
5. **Treat Sculta as the default free character path.** Keep the example doctor as a quality bar; prototype one real import into Studio manually (File → Import 3D) and record the result before automating.
6. **Do not add paid ForgeGUI generation.** Procedural audio, drawn faces, self-built sets and Sculta characters cover the pipeline without credits; if art is ever bought, require explicit approval and log the job id.
7. **Keep the protagonist lock closed** until the owner supplies references; use episode cast or the non-canon doctor for tests.
8. **When Studio updates**, refresh `config.json` `mcp_exe` / `content_version` and rerun `faces.py` before rendering.
9. **Validate every future edit to this package** with `scripts/validate_skill.py` and install into a temp skills dir first.

---

## 6. Unverified assumptions (do not present as facts)

- **[A]** Claude Code (`~/.claude/skills/`, `.claude/skills/`) and Codex (`.agents/skills/` convention) will discover and load this skill. The format follows the spec, but neither client was available to test.
- **[A]** Studio's manual **File → Import 3D** accepts the Sculta GLB with a sensible default scale and orientation. The Sculta GLB is valid glTF, but Roblox's importer behaviour on this machine is untested.
- **[A]** Roblox Studio MCP's `auto_setup_avatar` or Open Cloud import can rig the imported mesh; these tools were discovered in the tool catalogue but not executed.
- **[A]** `sculta-mcp` remains stable across long sessions; it was only used for short eval/export calls here.
- **[A]** The `edge-tts` cloud endpoint stays free and available; if it fails, the imported-audio path is the fallback (sidecar timestamp path tested, ASR path not).

---

## 7. Open experiments and gaps

| # | Experiment | Pass criteria | Current state |
|---|---|---|---|
| E1 | Sculta GLB → Roblox Studio import | Imported model appears in Workspace at expected scale/orientation with 6 named parts and 13 materials | **Not run** (Studio MCP unavailable during test window) |
| E2 | Rig/animate imported character | Parts pivot correctly at neck/shoulders/hips in an R6/R15 or custom rig; one test pose renders | **Not run**; direction only |
| E3 | End-to-end episode in `sad`, `rant`, `sigma`, `series` | Profile-tuned preview + QA pass or explained failures | **Not run**; only profile load, captions, music tested |
| E4 | Imported narration without word sidecar (faster-whisper ASR) | `words.json` accepted and aligned under 4 GB RAM with Studio closed | **Not run** |
| E5 | Current Studio version wiring | `pipeline.py doctor` passes with updated `mcp_exe`/`content_version` and `faces.py` reinstalled | **Open**; config still names the older version folder |
| E6 | Higher-resolution capture | A 9:16 crop wide enough to avoid soft 1080×1920 upscaling | **Open**; depends on viewport size / device emulation |
| E7 | Auto-invocation of `in-this-town-master-skill` in a fresh OpenCode session | Real session loads the skill for an IN THIS TOWN prompt | **Partial / [V]**: temp project-level install (`D:\temp\itt-project-test\.opencode\skills`, `openrouter/recursive/flint-v1.1:free`): explicit load completed in 18.6 s; a natural IN THIS TOWN horror prompt auto-invoked the skill in 35.4 s, both returning `<skill_content…>`. A live global-install CLI test stalled before any output on 3 attempts plus a control prompt (provider stall, inconclusive). Day-to-day invocation with other models remains a judgement call, not a guarantee. See `docs/INSTALLATION.md` §7. |

---

## 8. What changed in our thinking after research

- The earlier plan assumed paid ForgeGUI asset generation was the only way to get characters. The reference's own **Route B** plus the verified Sculta build show a free path exists; paid generation is now an explicit opt-in, not a dependency.
- The earlier single "horror" pacing was generalised into five **data-driven style profiles**, because the same pipeline can serve sad, rant, sigma and serialised formats with different pacing, captions and audio.
- Identity handling moved from "pick a preset" to an **owner-approved lock**; nothing in the toolkit auto-creates the protagonist.
- QA moved from subjective checks to a **measured 20-check report** tied to the style profile, with the rule that unexplained failures block "done".
- The reference material's main value turned out to be its **field notes on Studio MCP limits**, not its code; those notes now inform our own guardrails.

---

## 9. v2.0.0 addendum (2026-12-31 repair) — status of the open experiments

The v1 sections above are kept as the packaging record. After the repair session:

| # | Experiment | v2 state |
|---|---|---|
| E1 | Sculta GLB → Roblox Studio import | **Still not run** — unverified (`[E]`); no upload |
| E2 | Rig/animate imported character | **Still not run** — direction only |
| E3 | End-to-end episode in `sad`, `rant`, `sigma`, `series` | **Partially advanced:** all five styles passed real **stills mode** (voice, plan, lint, captions, audio, 3 real Studio stills each = 15 stills). Full-mode preview + QA per style is implemented but **not run**; no final-length episode for these four |
| E4 | Imported narration ASR fallback | **Still not run** |
| E5 | Current Studio version wiring | **Resolved [V]:** `config.json` → `version-0f7d2691d8c34f57`; `pipeline.py doctor` `ok: true`, `faces_ok: true`; 38/38 face PNGs in Studio; `pipeline.py doctor` `capabilities_match: true` |
| E6 | Higher-resolution capture | **Open** (`[E]`) |
| E7 | Auto-invocation in OpenCode | v1 project-level evidence stands; v2 live copy reinstalled/validated statically, no new model-load test claimed |
| E8 | ep01 under current horror profile | **Resolved [V]:** final PASS 20/20 after anchor/style fix + targeted re-render + phone copy (`EP01-QA-REPORT.md`) |
| E9 | Capability drift between style data and Studio | **Resolved [V]:** `studio/capabilities.json` (9 places / 9 moods / 5 presets / 19 expressions), `plan_lint.py`, live `capabilities_match` check; all 5 style-test plans linted OK |
| E10 | Creator-defined runtime characters | **Resolved [V]:** `characters.py` profile store + compiled `cast_profiles.luau`; non-canon fixture verified in live Studio (`presets=6`) |
| E11 | Free character/prop tooling | **Partially verified:** Sculta fixture build 3,066 tris validated 12/12; Blockbench 5.2.4 installed/hash-verified, prop script tested on generic GLB probe only, no real Blockbench export; `from-lock` untested until owner approval |
| E12 | Low-end performance numbers | **Measured [V]:** `benchmarks/benchmark_latest.json` (Studio capture 0.965 fps; FFmpeg 1080×1920 22.74 fps; 540×960 70.28 fps; disk write 76.2 MB/s; CPU 1,565,049 iter/s) |

Key v2 findings that changed practice:

1. **Studio capability drift is a real failure mode** — style files referenced places/moods Studio did not implement; a registry + lint + live doctor cross-check now prevents silent render-time failures.
2. **Anchor tokens must match spoken words** — an apostrophe inside `family's#1` made the planned cut late; use tokens exactly as they appear in `words.json`.
3. **Profile bridge works** — runtime R6 presets can be extended from JSON profiles without editing Luau by hand; `Cast.registerProfile` loads compiled profiles automatically.
4. **Render capture (~1 fps) dominates cost**, not encoding or QA; planning should always go through lint → stills → preview before full capture.
5. **Stills are not QA** — five-style stills prove staging/lighting/voice/caption/audio plumbing for every profile, but not profile QA gates; report them as such.
