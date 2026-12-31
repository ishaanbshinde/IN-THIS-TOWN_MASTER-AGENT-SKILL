# REFERENCES — sources, revisions, licences, attributions

Compiled 2026-12-31 while packaging **IN THIS TOWN — Master Agent Skill v1.0.0**; updated for **v2.0.0** (see §7 for sources/tools added during the repair).

**Licence status of this package:** internal project skill, no public licence granted. It contains only the owner's own material (toolkit summaries, docs, style data, templates, doctor example) and first-party scripts written for this package. **No third-party code, text, binaries, models, images or audio are bundled.** Third-party tools and repositories named below remain the property of their authors.

Tags: **[V]** verified here by reading/executing, **[A]** external claim/convention taken from the source but not independently re-verified for this package, **[E]** open.

---

## 1. Primary project sources (owner's work)

| Source | Path | Used for |
|---|---|---|
| Toolkit (28 files) | `D:\AI-Shorts\In THis town\toolkit\` | CLI contracts, stage behaviour, QA formulas, config shape |
| Style profiles | `style\{horror,sad,rant,sigma,series}.json` | All numbers in `STYLE-PROFILES.md`, `templates/style-profile-template.json` |
| Series bible | `series\in_this_town\bible.json` | Cast policy, places/moods, recap/episode card, protagonist unlock rule |
| Protagonist lock + manifest | `assets\protagonist\identity_lock.json`, `asset_manifest.json`, `README.md` | Identity-lock rules, manifest split, template shape |
| Studio modules (8 Luau) | `studio\` (`core`, `light`, `cast`, `camera`, `town`, `scene`, `singing*`) | Character/camera/scene/light behaviour in `ARCHITECTURE.md` |
| Project docs | `docs\STORY_BIBLE.md`, `PRODUCTION_PIPELINE.md`, `TOOLS.md`, `CONFIG.md`, `QUALITY_CHECKLIST.md`, `VOICEOVER_GUIDE.md`, `KNOWN-ISSUES.md`, `REFERENCE-REVIEW.md`, `FINAL-REPORT.md`, `BIBLE-COMPLIANCE.md`, `INSTALLATION_REPORT.md`, `MCP-CONNECTIONS.md`, `STAGE4_CONCEPTS.md` | Story doctrine, pipeline facts, pitfalls, measured performance |
| ep01 project (repaired v2) | `projects\ep01_my_family_are_spies\` (`script.txt`, `plan.json`, `words.json`, `out\qa_report_final.*`, `out\_v1_archive_20261231\`) | v2 PASS 20/20 evidence, caption chunk test input (64 words), first-cut/phone-copy fix demonstration; v1 failures archived |
| Integration test | `projects\test_two_sentence\out\qa_report_final.*` | Passing preview/final QA evidence |
| Toolkit config | `toolkit\config.json` | Tool paths, versions, safety flags (no secrets included in package) |
| Sculta doctor work | `D:\temp\sculta-test\doctor.sculta`, `doctor.glb`, `doctor_front.png`, `doctor_iso.png` | Character pipeline example (copied into `characters/`) |
| Coarse project reports | `D:\AI-Shorts\In THis town\docs\` vs root `*.md` (`FINAL-REPORT.md`, `KNOWN-ISSUES.md`, etc.) | Only paths actually read during packaging are cited above |

Project root on this machine: `D:\AI-Shorts\In THis town`. The package's runtime scripts reference that root by default but do not copy the toolkit.

---

## 2. Standards and platform documentation

| Reference | Revision / date | Licence / status | What was used |
|---|---|---|---|
| **Agent Skills specification** — `agentskills/agentskills`, `docs/specification.mdx` (`D:\Apps\OpenCode\downloads\skill-research\agentskills\`) | Repo snapshot commit `83021e2`, 2026-11-04 (as recorded in earlier research) **[V]** read | Open documentation; repo licence not re-audited for this package **[A]** | Required frontmatter fields, naming rules (lowercase kebab-case, ≤64 chars, directory name = skill name), description ≤1024, compatibility ≤500, optional `scripts/`/`references/`/`assets/`, progressive disclosure |
| **Adding skills support** — same repo, `docs/client-implementation/adding-skills-support.mdx` | same snapshot **[V]** read | as above | Project `<client>/skills` + `.agents/skills`; user `~/.<client>/skills` + `~/.agents/skills` conventions |
| **skills-ref validator** — same repo, `skills-ref\src\skills_ref\{validator,parser,models}.py` | same snapshot **[V]** read | as above | Cross-check of naming/frontmatter rules; used as an upstream validator on the lowercase install copy if runnable |
| **OpenCode V2 skills documentation** | https://opencode.ai/docs/skills/ — accessed via earlier research report **[A]** | Public docs | OpenCode skills directory, discovery and loading model |
| **OpenCode V2.6.1 local research** | `D:\Apps\OpenCode\outputs\agent-skills-discovery\REPORT.md`, `PROGRESS.md`, `tests\run_test.py` **[V]** read | Owner's earlier research notes | `/api/skill` discovery endpoint, 98 initial entries (95 skills + 3 built-ins), auto-invocation test method with free model, `~/.config/opencode` junction to `D:\Apps\OpenCode\config` |
| **OpenCode CLI executable** | `D:\Apps\OpenCode\app\opencode-cli.exe` (v2.6.1) | Proprietary app; not bundled | Install/verify commands in `INSTALLATION.md` |

---

## 3. Reference skills and archives reviewed (ideas only unless noted)

| Material | Where it lives | Licence found | Use in this package |
|---|---|---|---|
| **roblox-story-shorts** (Nafay 3D) | `D:\temp\skill-analysis\roblox-story-shorts\roblox-story-shorts\` (extracted from owner archive) | **No licence file found** in supplied archive/extract **[V]** → ideas only, no code/text copied | Free-route (B) concepts, Studio MCP gotchas (10 fps/30 s `video_capture`, no Client `execute_luau` during a take, changing `studio_id`, cached `screen_capture`, no localhost HTTP, `Lighting.Technology` capability limit), shot-recipe framing vocabulary. All wording in this package is our own; its paid ForgeGUI route (A) and R15 rig conventions were not adopted. |
| **ai-video-editor.zip** (Nafay 3D) | `D:\Ishan downloads\HI Ishan\ai-video-editor.zip` | No licence found in supplied material **[A]** → ideas only | No code/text; only general "named styles + headless preview" sanity check. |
| **`HI Ishan\roblox-story-shorts\SKILL.txt`** | `D:\Ishan downloads\HI Ishan\` | None found **[A]** → ideas only | Found to be a garbled copy of a Three.js/Vite/edge-tts/headless-Chrome workflow, not a Studio MCP skill; not used. Name collision with the Nafay skill noted. |
| **Viral Shorts Toolkit with Free DeepSeek** (11 skills + PDF) | Owner archive (`D:\temp\skill-analysis\viral`) | No licence found in supplied material **[A]** → ideas only | Nothing adopted beyond high-level story-hook principles already in the project's own docs; Three.js stack rejected. |
| **faceless-shorts-skill.zip** | Owner archive | No licence file found in supplied material/installed skill **[V]** — ideas only | No workflow or code adopted. Its isolated virtualenv hosts the optional `faster-whisper small.en` ASR dependency under `D:\Apps\OpenCode\skills-deps\faceless-shorts\` (separate tool install, not bundled). |
| **voxel-song-video / voxel-lyric-video** | Owner skill archive | No licence file found in supplied material **[A]** | Not used; Gemini upload workflow outside scope. |
| **Edit-Kit.zip**, **Motion Design Skill.zip**, **reachmora-2d-longform.zip**, **cartoon-short-kit.zip**, **gemini cartoon-short-kit** | Owner archives | Not audited in depth; not used | Reviewed as possible references only; nothing copied. |
| **`roblox-in-this-town`** (installed skill) | `D:\Apps\OpenCode\config\skills\roblox-in-this-town\` | **MIT** — `LICENSE`: "Copyright (c) 2026 the roblox-in-this-town contributors" **[V]** | Separate installed skill; referenced as a complementary resource. No code/text copied into this package. |
| **`roblox-characters`, `roblox-studio-workflow`, other `roblox-*`** (gamedev-skills) | `D:\Apps\OpenCode\config\skills\roblox-*\` | **Apache-2.0** with `NOTICE` (`awesome-gamedev-agent-skills`, Copyright 2026 Abhishek Barali and contributors) and `ATTRIBUTION.md` (upstream `https://github.com/gamedev-skills/awesome-gamedev-agent-skills`, revision `87a50afff22be42be0deb8f60c85fac1189794e4`) **[V]** | Separate installed skills; referenced for Roblox API context, not copied or modified. |
| **Reference video "Last Meal" / owner reels** | Analysed in project `docs\REFERENCE-REVIEW.md`; reel URLs in OpenCode research report | Third-party videos **[A]** | Analysis only; no footage, audio, characters, story or assets reused. |

> If any future maintainer wants to copy code/text from an unlicensed reference, they must first obtain the author's permission in writing and record it here. "No licence file" means all rights reserved by default; ideas and facts are not copyrightable, expression is.

---

## 4. Open-source repositories referenced by the earlier research (not bundled)

These were studied in the owner's earlier Agent Skills research (`agent-skills-discovery\REPORT.md`) for format, quality and packaging patterns. Commits as recorded there; none of their code or text is included in this package.

| Repository | Revision (as recorded) | Purpose in research |
|---|---|---|
| `https://github.com/agentskills/agentskills` | `83021e2` (2026-11-04) | Specification, validator, client support guide |
| `https://github.com/vercel-labs/agent-skills` | `18e8440` | Skill packaging/quality patterns |
| `https://github.com/anthropics/skills` | `719bc4d` | Skill structure/format patterns |
| `https://github.com/obra/superpowers` | `522986d` | Skill workflow patterns |
| `https://github.com/mattpocock/skills` | `558baad` | Skill authoring patterns |
| `https://github.com/DietrichGebert/ponytail` | `c018488` | Minimalism / "laziest correct change" review heuristics |
| `https://github.com/gamedev-skills/awesome-gamedev-agent-skills` | `87a50af` | Source of installed Apache-2.0 Roblox knowledge skills |
| `https://github.com/Roblox/studio-rust-mcp-server` | not pinned here **[A]** | Studio MCP server context |
| `https://github.com/thedotmack/claude-mem`, `https://github.com/headroomlabs-ai/headroom`, `https://github.com/vercel-labs/skills`, `https://github.com/NVIDIA/SkillSpector`, `https://github.com/RinDig/Interpretable-Context-Methodology`, `https://github.com/MadStudioRoblox/ProfileStore`, `https://github.com/rojo-rbx/rojo`, `https://github.com/Kampfkarren/selene`, `https://github.com/dphfox/Fusion`, `https://github.com/VuxSussy/EasyVFX`, `https://github.com/openai/skills` | not pinned here | Ecosystem context from earlier research; not used in this package |

Reference reel URLs recorded in the earlier report (analysis only): `https://www.instagram.com/reel/DhkGMyEBEdi/`, `https://www.instagram.com/reel/Dhkrr5iukNF/`, `https://www.instagram.com/reel/DhigqbTTii4/`, `https://www.instagram.com/reel/Dhhe-navNoo/`.

---

## 5. Tools and versions observed on this machine

| Tool | Version / path | Licence / handling | Evidence |
|---|---|---|---|
| Python | 3.12.10 (Windows) | PSF licence | [V] earlier project docs/session |
| FFmpeg / FFprobe | 9.1 full build at `D:/Apps/Tools/ffmpeg/ffmpeg-9.1-full_build/bin/` | LGPL/GPL depending on build; not redistributed | [V] `toolkit/config.json`; path existence checked by package `doctor.py` |
| edge-tts | 7.4.2 | Third-party Python package; network TTS service terms apply **[A]** | [V] earlier session; used via project venv |
| Pillow | 13.0.0 | HPND licence | [V] earlier session |
| numpy / scipy / soundfile | 2.5.5 / 1.18.1 / 0.14.0 | BSD-style licences | [V] earlier session |
| faster-whisper | 1.2.1 (`small.en`) in isolated venv under `skills-deps\faceless-shorts\venv` | MIT; model weights under their own terms **[A]** | [V] path in `toolkit/config.json`; ASR path untested end-to-end **[E]** |
| Roblox Studio | 0.751.0.7511608 (`version-0f7d2691d8c34f57` observed 2026-12-31); `mcp.bat` in `%LOCALAPPDATA%\Roblox\` | Proprietary; not bundled | [V] session notes; Studio did not connect during the Sculta import test window |
| StudioMCP.exe | `Versions\version-0f7d2691d8c34f57\StudioMCP.exe` | Part of Roblox Studio / MCP server; not bundled | [V] v2: `toolkit/config.json` rewired to the installed build; live Studio connected; v1 named `version-f4c79f07a7ec40d0` (historical) |
| Sculta | 0.4.7 at `D:\Apps\sculta\bin\sculta.exe`; `sculta-mcp.exe` | Proprietary/third-party tool; licence not audited here; binaries not redistributed | [V] `sculta.exe --help`, eval/render/inspect; doctor export |
| OpenCode | V2 desktop 2.6.1 (`D:\Apps\OpenCode\app\opencode-cli.exe`) | Proprietary; not bundled | [V] earlier session + packaging tests |

---

## 6. Attribution and takedown stance

- No attribution is legally required for this package's own content beyond the references above, because no third-party expression is included.
- If a future version adapts MIT/Apache-2.0 material (e.g. from `roblox-in-this-town` or the gamedev-skills `roblox-*` skills), include the upstream `LICENSE`, `NOTICE` and attribution text alongside the adapted portion and record the exact files here.
- Third-party names (Roblox, Sculta, OpenCode, FFmpeg, etc.) are used descriptively; no endorsement or affiliation is implied.
- Corrections to source/revision attribution should be recorded in `CHANGELOG.md`.

---

## 7. v2.0.0 additions (2026-12-31 repair)

| Source / tool | Version / URL | Licence / handling | Evidence |
|---|---|---|---|
| Roblox Creator Hub — Resources (avatar references, mannequins) | https://create.roblox.com/docs/avatar/resources (markdown `.../docs/en-us/avatar/resources.md`, page `last_updated: 2026-12-18T21:25:01Z`) | Roblox documentation; linked model downloads are **reference-only**, nothing downloaded or bundled | [V] fetched 2026-12-31; general proportions observation only, no asset/text copied (`AGENT-REACH-WORKFLOW.md` §3) |
| Agent-Reach `web search` results | backend `exa`; 5 results for "Roblox R6 blocky character design reference sheet proportions" recorded in `AGENT-REACH-WORKFLOW.md` §3 | Third-party community pages; ideas only, licence unknown unless stated; no code/text/files copied | [V] query `ok: true`, 1.75 s |
| Agent-Reach | 1.6.1; `web search` (exa), `youtube search` verified | Third-party tool; not bundled; no paid search API used (`websearch` returned HTTP 402 and was not used) | [V] commands in `DEPENDENCY-INSTALLATION-REPORT.md` |
| Blockbench | v5.2.4 portable (`Blockbench_5.2.4_portable.exe`) from GitHub release `JannisX11/blockbench` | Third-party tool; not bundled; used for props/sets only | [V] 105,336,904 bytes, SHA-256 `9cc9d6a0a1fdf0b6489cce543f370d26c67f1f4e6ae218e07d8624bdde7db4cd` matches release asset digest |
| Sculta | 0.4.7 at `D:\Apps\sculta\bin\sculta.exe` | Third-party tool; not bundled; free local use for character builds | [V] fixture build + previews + validate; doctor example re-inspected |
| sculta_character / validate_character / onboard_protagonist / blockbench_prop / ittown_env / benchmark / integration_test | First-party scripts written for this package v2.0.0 | Owner's project; stdlib Python | [V] results in `FINAL-ENGINEERING-REPORT.md` |

No third-party code, text, binaries, models, images, audio or fonts were added to the package in v2.0.0.
