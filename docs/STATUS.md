# STATUS — feature status register (v2.0.0)

Package: **in-this-town-master-skill v2.0.0** (2026-12-31). Runtime project: `D:\AI-Shorts\In THis town` (this machine).
This page is the **single source of truth for what is actually implemented and tested**. Other docs explain details; if any doc and this table disagree, this table wins.

Status vocabulary (fixed, no other labels are used):

| Label | Meaning |
|---|---|
| **IMPLEMENTED AND TESTED** | Code exists and was executed on this machine with the recorded result. |
| **IMPLEMENTED BUT UNTESTED** | Code exists but was not executed end to end in this pass. |
| **PARTIALLY IMPLEMENTED** | Some real parts work and were executed; named parts are still missing or untested. |
| **DOCUMENTATION ONLY** | Described here, no working implementation on this machine. |
| **NOT IMPLEMENTED** | Not built and not planned as working. |

Evidence tags used across the docs: **[V]** verified on this machine, **[I]** inference, **[A]** external convention/assumption, **[E]** open experiment.

---

## 1. Status table

| # | Capability | Status | Evidence (2026-12-31) |
|---|---|---|---|
| 1 | Voice-first pipeline: script → voice → plan → captions → audio → Studio frame capture → FFmpeg assembly → QA (`toolkit/pipeline.py`, `render.py`, `assemble.py`, `qa.py`) | **IMPLEMENTED AND TESTED** | ep01 final: `qa_passed: true`, 20/20 checks, 650 frames, 21.667 s, see `EP01-QA-REPORT.md`. |
| 2 | Roblox Studio wiring (config → current Studio version + `StudioMCP.exe`) | **IMPLEMENTED AND TESTED** | `toolkit/config.json` points at `version-0f7d2691d8c34f57`; doctor `studio_version_wiring` PASS; live Studio connected (`InThisTown.rbxlx`). |
| 3 | Face pack: 19 expressions × 2 genders = 38 PNGs, local + Studio texture folder, `cast.luau` list check | **IMPLEMENTED AND TESTED** | `python toolkit/faces.py --check` → 38/38 local, 38/38 Studio, no mismatches; doctor `faces_ok: true`. |
| 4 | Nine Studio place builders and nine lighting moods | **IMPLEMENTED AND TESTED** | 9 places built in live Studio with anchors; moods incl. new `daylight` / `sigma_night` applied; invalid names return errors listing valid values. |
| 5 | Capability registry + pre-render lint (reject unknown places/moods before rendering) | **IMPLEMENTED AND TESTED** | `studio/capabilities.json`; `toolkit/plan_lint.py`; `story_plan.resolve_plan()` lint; doctor `capabilities_match: true`; ep01 plan lint OK; 5 style-test plans linted OK. |
| 6 | Five style profiles (`horror`, `sad`, `rant`, `sigma`, `series`) as data | **IMPLEMENTED AND TESTED** | 5/5 parse; ep01 re-finalised under `horror`; all 5 profiles used in real Studio still renders. |
| 7 | Five-style validation harness with real renders (`toolkit/style_validation.py`) | **PARTIALLY IMPLEMENTED** | Stills mode ran for all 5 styles: voice, plan, plan lint, captions, audio and 15 real Studio stills (3 per style; 17 JPEGs on disk incl. 2 earlier horror leftovers) OK (`FIVE-STYLE-VALIDATION.md`). Full mode (every frame → preview MP4 → QA per style) is implemented but **not executed** in this pass; smoke-length QA exemption documented. |
| 8 | ep01 repair and re-finalisation (plan anchors, style profile, hook ≤ 1.5 s, phone copy ≤ 30 MB, stale reports archived) | **IMPLEMENTED AND TESTED** | `out/qa_report_final.json` passed 20/20; first measured cut 1.467 s; `out/phone_540x960.mp4` 2,110,747 bytes (2.01 MB); v1 reports in `out/_v1_archive_20261231/`. |
| 9 | Creator-defined character profiles + R6 Studio bridge (`toolkit/characters.py`, `studio/cast_profiles.luau`, `Cast.registerProfile`, `Cast.listPresets`) | **IMPLEMENTED AND TESTED** | Non-canon fixture `mira_test`: validate → compile → `characters.py verify` in Studio → `torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`. |
| 10 | Derive a canonical protagonist profile from the owner-approved identity lock (`characters.py from-lock`) | **IMPLEMENTED BUT UNTESTED** | Code exists and refuses an unapproved lock; cannot be exercised until the owner approves a real identity lock (still template). |
| 11 | Sculta character generation and build (`scripts/sculta_character.py`) | **IMPLEMENTED AND TESTED** | Fixture profile built: 3,066 triangles, 127,152 bytes, 6 part nodes, 13 materials, `quad/front/iso` previews OK, validation PASS. `characters/doctor.sculta` also re-verified (4,914 tris, 184,220 bytes). |
| 12 | Character GLB validation (`scripts/validate_character.py`) | **IMPLEMENTED AND TESTED** | `characters/doctor.glb` 11/11 checks PASS; Sculta fixture 12/12 PASS; negative profile case rejected (see `CHARACTER-VALIDATION.md`). |
| 13 | Protagonist identity lock + owner-driven onboarding (`scripts/onboard_protagonist.py` + `toolkit/protagonist.py`) | **IMPLEMENTED AND TESTED** | Exercised on a temp copy of the lock: status, set fields, add reference (with duplicate detection), reject unknown field, request-approval → ready. Real lock untouched: status `awaiting_owner_references`, `owner_approved: false`. Approval itself is reserved for the owner. |
| 14 | Character research via Agent-Reach (real sources, provenance recorded) | **PARTIALLY IMPLEMENTED** | Agent-Reach 1.6.1 installed; `web search` (exa) verified with real results recorded in `AGENT-REACH-WORKFLOW.md`. No owner reference images registered yet; no third-party assets downloaded or copied. |
| 15 | Sculta GLB → Roblox Studio import, rigging, animation | **DOCUMENTATION ONLY** | Not attempted; no upload or import test on this machine. See `CHARACTER-PIPELINE.md` and `ROBLOX-COMPATIBILITY.md`. |
| 16 | Blockbench v5.2.4 installation (portable) | **IMPLEMENTED AND TESTED** | `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe`: 105,336,904 bytes, SHA-256 matches the release asset digest. |
| 17 | Blockbench prop/set workflow (`scripts/blockbench_prop.py`: spec → validate → register → list) | **PARTIALLY IMPLEMENTED** | Script commands executed on a generic GLB probe (`characters/doctor.glb`): new, validate, register, list PASS; missing file fails cleanly. A real Blockbench-authored `.bbmodel` → GLB export was **not** produced in this pass, and the GUI was not driven. |
| 18 | Low-end hardware benchmark harness + measured numbers (`toolkit/benchmark.py`) | **IMPLEMENTED AND TESTED** | `benchmarks/benchmark_latest.json` (frozen 2026-12-31T12:01:03): FFmpeg 1080×1920 22.74 fps, 540×960 70.28 fps, Studio capture 0.942–0.991 fps. See `HARDWARE-BENCHMARK.md`. |
| 19 | 16-step integration test (`scripts/integration_test.py`) | **IMPLEMENTED AND TESTED** | Full run 2026-12-31T12:11:54: **16/16 PASS, 0 FAIL, 0 SKIP** (`benchmarks/integration_test_report.json`); details in `FINAL-ENGINEERING-REPORT.md` §4.2. |
| 20 | Read-only environment preflight (`scripts/doctor.py`) | **IMPLEMENTED AND TESTED** | 24 PASS, 0 WARN, 0 FAIL, 2 INFO. |
| 21 | Portable toolkit path resolution (`scripts/ittown_env.py`: `--project` > `ITTOWN_PROJECT` > `ittown.project.json` > default) | **IMPLEMENTED AND TESTED** | Used by every new script; integration step 2 checks the resolved project and required paths. |
| 22 | Distributable ZIP + SHA-256, installer safety (refuse overwrite / backup outside scanned skills dir / manifest verify), live skill reinstall | **IMPLEMENTED AND TESTED** | Installer temp test: dry-run rc0, install rc0 (strict PASS), re-run refused rc2 with no files changed, `--replace` moved the old copy to the sibling `skills-backups` folder and reinstalled strictly verified; scanned `skills` dir held only the new copy. ZIP extracted + validated + installed to temp OK. Live copy reinstalled with backup kept in `D:\Apps\OpenCode\config\skills-backups\`; exact ZIP SHA-256/size in the companion `.zip.sha256` and hand-off message; details in `FINAL-ENGINEERING-REPORT.md` §6. |
| 23 | Paid ForgeGUI generation | **NOT IMPLEMENTED** (by policy) | Not called; no credits spent. Characters are built locally with Sculta / runtime R6 presets. |
| 24 | Roblox upload / publishing | **NOT IMPLEMENTED** (by policy) | Nothing uploaded or published. |

---

## 2. What changed in v2.0.0 at a glance

- **Runtime fixes** (project, not only docs): face pack repaired and verified; Studio mood + place modules extended to 9 moods / 9 places with a capability registry; capability lint wired into planning and doctor; doctor cross-checks live Studio; ep01 plan fixed and re-finalised (20/20 QA, phone copy); character profile store + compiled R6 bridge verified in Studio; style-validation and benchmark harnesses added.
- **Skill package**: 7 new scripts (`ittown_env.py`, `sculta_character.py`, `validate_character.py`, `onboard_protagonist.py`, `blockbench_prop.py`, `benchmark.py`, `integration_test.py`), 1 new template (`character-profile-template.json`), 14 new docs (this file plus the reports), updated `SKILL.md`, `README.md`, `doctor.py`, `validate_skill.py` and addenda on the original docs.
- **No** GitHub push, **no** Roblox upload, **no** paid generation, **no** deletion of user deliverables (superseded ep01 reports were moved to `out/_v1_archive_20261231/`).

---

## 3. Open items (honest)

1. Owner must supply the permanent protagonist's identity fields and references, then explicitly approve the lock before any canonical character work (`PROTAGONIST-ONBOARDING.md`).
2. Full-mode five-style clip validation (render → assemble → QA per style) has not been executed; only stills mode with real Studio renders was run.
3. Sculta GLB → Roblox Studio import/rig/animation remains unverified and is not automated.
4. A real Blockbench-authored prop export has not been produced yet; the validator/registry was only exercised on a generic GLB probe.
5. `characters.py from-lock` is untested until step 1 is done.
