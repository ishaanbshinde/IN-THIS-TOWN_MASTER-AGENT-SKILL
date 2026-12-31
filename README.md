# IN THIS TOWN — Master Agent Skill

**Package:** `IN-THIS-TOWN-MASTER-SKILL` · **Skill name:** `in-this-town-master-skill` · **Version:** 1.0.0 · **Date:** 2026-12-31

An original, project-specific Agent Skill for producing episodes of the owner's Roblox vertical story series **IN THIS TOWN** on a low-end Windows laptop, plus the free **Sculta → GLB → Roblox** character direction that replaces paid ForgeGUI asset generation.

> This ZIP is the portable master copy. The skill installs under the lowercase folder name `in-this-town-master-skill`, because the Agent Skills specification requires the directory name to equal the frontmatter `name`. The ZIP's top folder is the uppercase display name; on a case-sensitive filesystem rename it to lowercase (or let `scripts/install_skill.py` do it). See `docs/INSTALLATION.md`.

## What is inside

```
IN-THIS-TOWN-MASTER-SKILL/
├── SKILL.md                         Master instructions (load this first)
├── README.md                        This file
├── docs/
│   ├── RESEARCH.md                  Research consolidation: verified / experimental / recommendations / assumptions
│   ├── ARCHITECTURE.md              Layers, data flow, file layout, conventions, error playbook
│   ├── CHARACTER-PIPELINE.md        Identity lock + research → Sculta → GLB → Roblox import direction
│   ├── STYLE-PROFILES.md            Five profiles compared, selection, tuning, evidence
│   ├── QA-GUIDE.md                  Gates, 20 checks, thresholds, failure playbook, current results
│   ├── INSTALLATION.md              Preflight, install, verify discovery, upgrade/uninstall
│   ├── COMPATIBILITY.md             Agent compatibility matrix, tested vs untested, limits
│   ├── CHANGELOG.md                 Versions and open work
│   └── REFERENCES.md                Sources, commits, licences, attributions
├── templates/
│   ├── style-profile-template.json  Copy to style/<id>.json
│   ├── character-spec-template.json Identity + Sculta build spec (starts null/unapproved)
│   └── qa-checklist.md              Human sign-off checklist
├── scripts/
│   ├── validate_skill.py            Stdlib validator: frontmatter, links, JSON, files, secret scan
│   ├── install_skill.py             Safe installer (validates, renames to skill name, no overwrite by default)
│   ├── doctor.py                    Read-only environment preflight for this project
│   └── check_glb.py                 Stdlib GLB inspector for Sculta character exports
└── characters/
    ├── doctor.sculta                Validated non-canon example (blocky Roblox-style doctor)
    ├── doctor.glb                   Export of the example: 6 nodes, 4,914 tris, 184,220 bytes
    ├── doctor_front.png             Preview of the example (front)
    └── doctor_iso.png               Preview of the example (three-quarter)
```

## Quick start

1. Extract the ZIP to a temporary folder on **D:**.
2. Validate and install into OpenCode (never overwrites an existing skill):

   ```powershell
   python scripts/validate_skill.py
   python scripts/install_skill.py --package . --skills-dir "D:\Apps\OpenCode\config\skills"
   ```

   On this machine the global OpenCode skills directory is `D:\Apps\OpenCode\config\skills` (reached through the junction `C:\Users\Admin\.config\opencode`).
3. Confirm the installed skill is discovered, then start a session and ask for something the description covers, e.g. *"Plan and validate an IN THIS TOWN horror short about a town where every house counts you"* or *"Build a low-poly Roblox character in Sculta following the character pipeline."*
4. The runtime toolkit lives in the project, not in this package: `D:\AI-Shorts\In THis town\toolkit`. Run `python scripts/doctor.py` from the package (or `python toolkit/pipeline.py doctor` in the project) to check it.

## Evidence legend

| Tag | Meaning |
|---|---|
| **[V]** | Verified on this machine by reading, measuring or executing |
| **[I]** | Inference from verified facts, not executed end to end |
| **[A]** | External convention, author claim or assumption — unverified here |
| **[E]** | Open experiment; never report as done |

## Status at a glance (2026-12-31)

| Area | State |
|---|---|
| Toolkit: voice, plan, captions, audio, render, assemble, QA, style, series, protagonist, gate | Implemented; stages measured as documented in `docs/QA-GUIDE.md` and `docs/RESEARCH.md` |
| Five style profiles | Present and loadable; captions + music synthesis tested; only `horror` has a rendered episode (predating the style layer) |
| Legacy ep01 final under current `horror` QA | **FAIL 18/20** — first cut 1.867 s > 1.5 s; phone copy missing (assembled before `--phone`); −16.21 LUFS, TP −4.18 dBTP, captions exact |
| `test_two_sentence` integration test | Preview and final QA PASS; −15.95 LUFS, TP −4.39 dBTP |
| Permanent protagonist | Locked out on purpose: `awaiting_owner_references`, `approved: false`; no identity invented |
| Sculta doctor example | Built and previewed; GLB 6 nodes, 4,914 tris, 184,220 bytes |
| Sculta GLB → Roblox Studio import/rig | **Not verified** — Studio did not connect during the launch test |
| Package validation | `scripts/validate_skill.py` PASS on the portable folder; upstream `skills-ref` validator PASS on the lowercase installed copy (fails the uppercase portable folder only on directory-name case, as intended) |
| OpenCode install / discovery | Installed at `D:\Apps\OpenCode\config\skills\in-this-town-master-skill`; `/api/skill` went 98 → 99 entries and shows the skill; commands/results in `docs/INSTALLATION.md` §7 |
| OpenCode loading test | Project-level temp install (`.opencode/skills`): explicit load and auto-invocation both loaded `in-this-town-master-skill` (`<skill_content…>`); global live load via free model stalled at provider level even on a control prompt (documented, not claimed) |

**Read next:** [INSTALLATION](docs/INSTALLATION.md) · [COMPATIBILITY](docs/COMPATIBILITY.md) · [RESEARCH](docs/RESEARCH.md) · [ARCHITECTURE](docs/ARCHITECTURE.md) · [CHARACTER-PIPELINE](docs/CHARACTER-PIPELINE.md) · [STYLE-PROFILES](docs/STYLE-PROFILES.md) · [QA-GUIDE](docs/QA-GUIDE.md) · [REFERENCES](docs/REFERENCES.md)

## Ground rules

- Everything lives on **D:**. Never put projects, renders or caches under `C:\Users\...`.
- No paid ForgeGUI generations, Roblox uploads or publishing without explicit owner approval.
- Never print credentials; never bundle secrets.
- Reference skills without a licence are **ideas only** — no code or text copied. See `docs/REFERENCES.md`.
- A preview/final is "done" only when QA passes or every failure is explicitly explained and accepted by the owner.
- The permanent protagonist is the owner's design. Do not invent it.

## Licence / ownership

Internal project skill. No public licence is granted. Third-party names, repositories and tools referenced in `docs/REFERENCES.md` remain the property of their authors; no third-party code, binaries or assets are bundled.
