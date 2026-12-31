# REPAIR BASELINE — what was wrong at v1.0.0, what was done, and how it was verified

Date: 2026-12-31. Scope: the **IN THIS TOWN** runtime project (`D:\AI-Shorts\In THis town`) and the master skill package (`D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL`, v1.0.0 → v2.0.0).
Legend for the "Status now" column uses the project vocabulary from [STATUS.md](STATUS.md): **FIXED / PARTIALLY FIXED / STILL OPEN / NOT A DEFECT**.

## 1. Baseline capture and safety net

| Item | Value |
|---|---|
| Backup of pre-repair state | `D:\AI-Shorts\skill-build\.repair-backup-20261231\` (skill package, live skill copy, affected runtime files) |
| Skill package git | `git init` in the package folder; baseline commit `2ff63a9` "v1.0.0 baseline: published package as recovered (22 files)" on `main`; repair work on branch `repair/v2.0.0`; **no push** |
| Runtime project | not a git repo; changes made in place with backups kept |
| Storage rule | everything written on **D:** only (C: only holds the Roblox/Python installs that were already there) |
| Paid / publishing actions | none (no ForgeGUI calls, no Roblox uploads, no GitHub push) |

"Baseline" means the state in the backup + git commit `2ff63a9`. Nothing below is presented as a baseline claim unless it can be checked against those copies.

---

## 2. Findings, fixes and evidence

| ID | Finding (v1.0.0 / at repair start) | What was changed | Status now | Evidence |
|---|---|---|---|---|
| B1 | `toolkit/config.json` pointed Studio MCP at a stale Roblox Studio version folder; the toolkit could not rely on connecting to the installed Studio build. | Updated `studio.mcp_exe` and `studio.content_version` to the installed build `version-0f7d2691d8c34f57`. | **FIXED** | `scripts/doctor.py` → `studio_version_wiring` PASS, `studio_mcp_exe` PASS; live `toolkit/studio_mcp.py check` connected to `InThisTown.rbxlx`. |
| B2 | Face pack could not be trusted: local PNGs and the Studio texture folder `content/textures/ittown_faces` were out of sync / unverified, and `faces.py` did not give one reliable check. | Repaired `toolkit/faces.py` to verify the 38 expected PNGs (19 expressions × m/f) locally, in the installed Studio textures folder, and against the expression list in `studio/cast.luau`; installed all 38 to Studio. | **FIXED** | `python toolkit/faces.py --check` → 38/38 local, 38/38 Studio, `missing_local: []`, `missing_studio: []`, no list mismatch; doctor `faces_ok: true`. |
| B3 | Style profiles referenced lighting moods and places that Studio modules did not implement (e.g. `daylight`, `sigma_night`; `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe`). Any plan selecting them would fail only at render time. | Extended `studio/light.luau` (moods + `Light.list()`/`Light.MOODS`, clearer error listing valid moods) and `studio/town.luau` (5 new builders; `Town.PLACES`/`Town.places()`; clearer unknown-place error). | **FIXED** | Live Studio smoke test: all 9 places built with anchors/props; 9 moods applied; bad mood rejected with list. Final registries: 9 places, 9 moods. |
| B4 | No machine-readable studio capability registry and no pre-render lint, so an unsupported place/mood only surfaced inside Studio during a render. | Added `studio/capabilities.json` (9 places, 9 moods, 5 built-in cast presets, 19 expressions), `toolkit/plan_lint.py`, and a lint call inside `toolkit/story_plan.py resolve_plan()`. | **FIXED** | `python toolkit/plan_lint.py projects/ep01_my_family_are_spies` → `ok: true`; style-test plans linted OK; invalid names raise `ValueError` listing valid ones. |
| B5 | `pipeline.py doctor` reported a face PNG count and static config only; it could not detect drift between the registry and the live Studio modules. | Doctor now reports `faces_local`, `faces_studio`, `faces_ok`, `studio_places`, `studio_moods`, `capabilities_match` from live Studio and sets `ok: false` on mismatch. | **FIXED** | `python toolkit/pipeline.py doctor` → `ok: true`, `capabilities_match: true`, `faces_ok: true`, `studios: ["InThisTown.rbxlx"]`. |
| B6 | ep01 `plan.json` contained two anchor expressions `family's#1+0.1` (apostrophe inside the anchor word + offset) and had no `style` key, so the horror profile was not the declared threshold source. | Tokens replaced with `their#1-0.10` (the word actually spoken); `"style": "horror"` added. Shots `s01` and `s02` were re-rendered (100 frames). | **FIXED** | `plan_resolved.json` resolves 12 shots; `render.py --shots s01,s02` re-rendered 44 + 56 frames (≈116 s + 170 s); plan lint OK. |
| B7 | ep01 `out/` mixed stale v1 reports (`qa_report.md`, `production_report.md`, `README.md`) with newer outputs, making the folder look like the failed v1 state. | Moved superseded files to `out/_v1_archive_20261231/` (11 files, nothing deleted); new final QA reports written as `out/qa_report_final.md/.json`; added `out/PRODUCTION-NOTES.md`. | **FIXED** | `out/` no longer contains the stale report names; `out/_v1_archive_20261231/` holds them; `out/qa_report_final.json` → `passed: true`. |
| B8 | ep01 final QA failed the style hook gate and the project had no phone copy (≤ 30 MB requirement). | After B6, re-assembled final with `pipeline.py final --approved`; phone copy produced automatically. | **FIXED** | `out/qa_report_final.json`: 20/20 passed; measured first cut 1.467 s (profile max 1.5 s); `out/phone_540x960.mp4` = 2,110,747 bytes (2.01 MB ≤ 30 MB). |
| B9 | No runtime character-profile store or bridge: `studio/cast.luau` only had hard-coded presets, so creator-defined characters could not be spawned without editing Luau by hand. | Added `Cast.registerProfile(name, spec)` + `Cast.listPresets()` + profile-aware fields in `cast.luau`; new `toolkit/characters.py` (`list`, `new`, `from-lock`, `validate`, `compile`, `verify`); compiled bridge `studio/cast_profiles.luau`; non-canon test fixture `characters/profiles/mira_test.json`. | **FIXED** (profile bridge tested; `from-lock` untested until owner approval) | `characters.py verify` in Studio → `mira_test=ok torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`. |
| B10 | Master skill v1.0.0 had no tooling for protagonist onboarding, Sculta profile builds, character GLB validation, Blockbench props, benchmarking or integration testing, and its docs hard-coded paths with no env/config override. | Added 7 scripts + 1 template + 14 docs (see `STATUS.md`); `ittown_env.py` resolves the project from `--project` → `ITTOWN_PROJECT` → optional `ittown.project.json` → default; `doctor.py` and `validate_skill.py` updated for the new contract. | **FIXED** for the scripts that were executed; **PARTIALLY FIXED** for items 7, 14, 17 in `STATUS.md` | Each new script has recorded command results in `STATUS.md`, `SCULTA-WORKFLOW.md`, `CHARACTER-VALIDATION.md`, `BLOCKBENCH-WORKFLOW.md`, `PROTAGONIST-ONBOARDING.md`. |
| B11 | The five style profiles had no real Studio render evidence. | Added `toolkit/style_validation.py` and ran it in **stills mode** for all 5 styles (real voice, plan, lint, captions, audio, Studio stills). | **PARTIALLY FIXED** | 5/5 styles: 6/6 steps OK, 15 real Studio stills from the final runs (3 per style; 17 JPEGs on disk incl. 2 earlier horror leftovers). Full-mode clip render was intentionally not run in this pass (`FIVE-STYLE-VALIDATION.md`). |
| B12 | Sculta GLB → Roblox Studio import/rig/animation was, and is, unverified. | Documented as a manual, unverified direction; no claims added. | **STILL OPEN** | `CHARACTER-PIPELINE.md`, `ROBLOX-COMPATIBILITY.md`. |
| B13 | Protagonist identity lock is a template (`awaiting_owner_references`, all identity fields null, `owner_approved: false`). | Left untouched on purpose; added owner-driven onboarding tooling that refuses to invent data. | **NOT A DEFECT** (by design) | `python toolkit/protagonist.py status`; `PROTAGONIST-ONBOARDING.md`. |
| B14 | Tooling limits of this environment: OpenCode `websearch` returned HTTP 402 (paid), `npm` blocked by PowerShell execution policy, Roblox_Studio MCP namespace listed no studios. | Used `agent-reach web search` (exa), `npm.cmd` if ever needed, and the project's own `toolkit/studio_mcp.py` for Studio. | **NOT A DEFECT** of the project (environment workarounds) | `AGENT-REACH-WORKFLOW.md`, `DEPENDENCY-INSTALLATION-REPORT.md`. |

---

## 3. Verification commands (re-runnable)

```powershell
# runtime side (project root)
python toolkit\pipeline.py doctor
python toolkit\faces.py --check
python toolkit\plan_lint.py projects\ep01_my_family_are_spies
python toolkit\characters.py validate
python toolkit\characters.py verify
python toolkit\benchmark.py

# skill side (package root)
python scripts\doctor.py --project "D:\AI-Shorts\In THis town"
python scripts\validate_skill.py
python scripts\integration_test.py --project "D:\AI-Shorts\In THis town"
```

Exact results of the last runs are in [FINAL-ENGINEERING-REPORT.md](FINAL-ENGINEERING-REPORT.md), [EP01-QA-REPORT.md](EP01-QA-REPORT.md) and [HARDWARE-BENCHMARK.md](HARDWARE-BENCHMARK.md).
