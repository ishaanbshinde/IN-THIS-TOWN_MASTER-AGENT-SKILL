# IN THIS TOWN — Master Agent Skill

**Package:** `IN-THIS-TOWN-MASTER-SKILL` · **Skill name:** `in-this-town-master-skill` · **Version:** 2.0.0 · **Date:** 2026-12-31

An original, project-specific Agent Skill for producing episodes of the owner's Roblox vertical story series **IN THIS TOWN** on a low-end Windows laptop — with a voice-first Studio pipeline, measured QA, owner-driven protagonist onboarding, free Sculta character builds, Blockbench props/sets, capability lint, benchmarks and a 16-step integration test.

> This ZIP is the portable master copy. The skill installs under the lowercase folder name `in-this-town-master-skill`, because the Agent Skills specification requires the directory name to equal frontmatter `name`. The ZIP's top folder is the uppercase display name; on a case-sensitive filesystem rename it to lowercase (or let `scripts/install_skill.py` do it). See [docs/INSTALLATION.md](docs/INSTALLATION.md) and [docs/PORTABLE-INSTALLATION.md](docs/PORTABLE-INSTALLATION.md).

**Read [docs/STATUS.md](docs/STATUS.md) for the honest feature-by-feature status table. It overrides any older claim in any other file.**

## What is inside

```
IN-THIS-TOWN-MASTER-SKILL/
├── SKILL.md                              Master instructions (load this first)
├── README.md                             This file
├── docs/
│   ├── STATUS.md                         Feature status register — source of truth
│   ├── REPAIR-BASELINE.md                v1 defects vs fixes vs evidence
│   ├── FINAL-ENGINEERING-REPORT.md       Delivered results, tests, ZIP/install record
│   ├── DEPENDENCY-INSTALLATION-REPORT.md Tool/dependency versions and verification
│   ├── RESEARCH.md / REFERENCES.md       Research consolidation, sources, licences
│   ├── ARCHITECTURE.md                   Layers, data flow, file layout, error playbook
│   ├── STYLE-PROFILES.md                 Five profiles compared and how to tune them
│   ├── FIVE-STYLE-VALIDATION.md          Real Studio stills evidence for all 5 styles
│   ├── QA-GUIDE.md                       Gates, 20 checks, thresholds, failure playbook
│   ├── EP01-QA-REPORT.md                 ep01 repair + final 20/20 PASS evidence
│   ├── ROBLOX-COMPATIBILITY.md           9 places, 9 moods, capabilities, Studio wiring
│   ├── PROTAGONIST-ONBOARDING.md         Owner-only identity lock workflow
│   ├── AGENT-REACH-WORKFLOW.md           Research workflow + real search log
│   ├── SCULTA-WORKFLOW.md                Profile → Sculta → GLB → runtime bridge
│   ├── CHARACTER-PIPELINE.md             Identity lock + character direction
│   ├── CHARACTER-VALIDATION.md           GLB/profile validation rules + results
│   ├── BLOCKBENCH-WORKFLOW.md            Props/sets only: spec → validate → register
│   ├── HARDWARE-BENCHMARK.md             Measured low-end laptop numbers
│   ├── INSTALLATION.md / PORTABLE-INSTALLATION.md   Validate, install, upgrade, portability
│   ├── COMPATIBILITY.md                  Agent/client compatibility and limits
│   └── CHANGELOG.md                      Versions and open items
├── templates/
│   ├── style-profile-template.json       Copy to style/<id>.json
│   ├── character-profile-template.json   Runtime R6 profile (ittown.character_profile.v1)
│   ├── character-spec-template.json      Identity-safe build spec (starts null/unapproved)
│   └── qa-checklist.md                   Human sign-off checklist
├── scripts/
│   ├── validate_skill.py                 Package contract validator (stdlib)
│   ├── install_skill.py                  Safe installer: validates, lowercases, backs up, verifies
│   ├── doctor.py                         Read-only environment/project preflight
│   ├── check_glb.py                      Stdlib GLB inspector
│   ├── ittown_env.py                     Portable project/tool path resolution
│   ├── integration_test.py               16-step end-to-end integration test
│   ├── benchmark.py                      Wrapper for the project benchmark harness
│   ├── onboard_protagonist.py            Owner-driven identity lock helper (never approves/invents)
│   ├── sculta_character.py               Profile → Sculta source → GLB + previews + validation
│   ├── validate_character.py             Character GLB/profile gate (R6 parts, pivots, budgets)
│   └── blockbench_prop.py                Prop/set spec → validate → register → list
└── characters/
    ├── doctor.sculta                     Validated non-canon example (blocky R6-style doctor)
    ├── doctor.glb                        Export: 6 nodes, 4,914 tris, 184,220 bytes
    ├── doctor_front.png                  Front preview
    └── doctor_iso.png                    Three-quarter preview
```

## Quick start

1. Extract the ZIP to a temporary folder on **D:**.
2. Validate and preflight from the package folder:

   ```powershell
   python scripts\validate_skill.py
   python scripts\doctor.py
   python scripts\integration_test.py
   ```

3. Test the installer into a throwaway skills directory, then install for real (never test `--replace` against the live directory):

   ```powershell
   python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-skill-test\skills"
   python scripts\install_skill.py --package . --skills-dir "D:\Apps\OpenCode\config\skills"
   ```

   On this machine the global OpenCode skills directory is `D:\Apps\OpenCode\config\skills`. Existing targets are refused unless `--replace` is passed; replaced copies are moved OUT of the scanned skills directory to a sibling `skills-backups\in-this-town-master-skill.backup-<timestamp>` folder (never deleted, and never discovered as a second skill).
4. Confirm the installed skill is discovered (`GET /api/skill` through `opencode-cli.exe`, or restart/reload OpenCode), then describe an IN THIS TOWN task or explicitly ask to load `in-this-town-master-skill`.
5. The runtime toolkit lives in the project, not in this package: `D:\AI-Shorts\In THis town\toolkit`. Point scripts elsewhere with `--project DIR`, `ITTOWN_PROJECT`, or an optional `ittown.project.json` pointer file.

## Status at a glance (2026-12-31, v2.0.0)

| Area | State |
|---|---|
| Voice → plan → captions → audio → Studio render → FFmpeg → QA pipeline | **Implemented and tested**; ep01 final **PASS 20/20** (first cut 1.467 s, phone copy 2.01 MB) |
| Studio capabilities | **9 places / 9 moods / 5 presets / 19 expressions**, capability registry + pre-render lint; doctor `capabilities_match: true` |
| Face pack | 38 PNGs (19 expressions × 2 genders) verified locally and in Studio |
| Five style profiles | All 5 parsed and exercised in **stills mode** with real Studio stills (15 stills from final runs). Full-mode per-style clip render + QA implemented but **not executed** |
| Character profiles + Studio bridge | `characters.py validate/compile/verify` PASS on non-canon fixture (`presets=6`) |
| Sculta build + GLB validation | Fixture build 3,066 tris / 127,152 bytes, previews 3/3, validation 12/12; doctor example 4,914 tris / 184,220 bytes, 11/11 |
| Protagonist lock / onboarding | Lock untouched (`awaiting_owner_references`, not approved). Onboarding tested on a temp copy; real approval and `from-lock` untested by design |
| Blockbench | 5.2.4 portable installed, size + SHA-256 verified. Prop workflow script tested on a generic GLB probe; real Blockbench export + GUI automation **not done** |
| Agent-Reach research | 1.6.1; `web search` and `youtube search` verified; sources logged; no owner references registered yet |
| Sculta GLB → Roblox Studio import/rig/animation | **Not verified** — documented direction only |
| Benchmark (measured) | Studio capture 0.965 fps; FFmpeg 1080×1920 22.74 fps; 540×960 70.28 fps; disk write 76.2 MB/s |
| Package checks | `validate_skill.py` PASS, `doctor.py` 24 PASS / 0 WARN / 0 FAIL / 2 INFO, 16-step `integration_test.py` (see FINAL-ENGINEERING-REPORT) |
| Paid ForgeGUI / Roblox uploads / GitHub push | **None** |

**Read next:** [STATUS](docs/STATUS.md) · [FINAL-ENGINEERING-REPORT](docs/FINAL-ENGINEERING-REPORT.md) · [REPAIR-BASELINE](docs/REPAIR-BASELINE.md) · [INSTALLATION](docs/INSTALLATION.md) · [ARCHITECTURE](docs/ARCHITECTURE.md) · [STYLE-PROFILES](docs/STYLE-PROFILES.md) · [FIVE-STYLE-VALIDATION](docs/FIVE-STYLE-VALIDATION.md) · [QA-GUIDE](docs/QA-GUIDE.md) · [EP01-QA-REPORT](docs/EP01-QA-REPORT.md) · [CHARACTER-PIPELINE](docs/CHARACTER-PIPELINE.md) · [SCULTA-WORKFLOW](docs/SCULTA-WORKFLOW.md) · [REFERENCES](docs/REFERENCES.md)

## Ground rules

- Everything the project produces lives on **D:** (only junctions/shortcuts on C:).
- No paid ForgeGUI generations, Roblox uploads or publishing without explicit owner approval.
- Never print credentials; never bundle secrets. The package validator scans for secret-like strings.
- Reference skills without a licence are **ideas only** — no code or text copied. See [docs/REFERENCES.md](docs/REFERENCES.md).
- The permanent protagonist is the owner's design. Do not invent, model or bind it.
- A preview/final is "done" only when QA passes or every failure is explicitly explained and accepted by the owner.
- Character generation uses **Sculta** (free, local); **Blockbench** is for props/sets only.

## Licence / ownership

Internal project skill. No public licence is granted. Third-party names, repositories and tools referenced in `docs/REFERENCES.md` remain the property of their authors; no third-party code, binaries or assets are bundled.
