# BLOCKBENCH WORKFLOW — props and set pieces only

Blockbench is used for **props and set dressing** (signs, mailboxes, lamps, lockers, desks, cakes, …) or as a reference modeler. It is **never** the character route: characters come from Sculta profiles (`SCULTA-WORKFLOW.md`) or runtime R6 presets. A Blockbench export will not pass `validate_character.py` unless it happens to contain the six R6 part nodes, and it should not.

Status in one line: Blockbench 5.2.4 is **installed and integrity-verified**; the helper script is **tested on a generic GLB probe**; a real Blockbench-authored export and GUI automation were **not** done in this pass.

---

## 1. Installation (verified)

| Field | Value |
|---|---|
| File | `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe` |
| Source | GitHub release `JannisX11/blockbench` v5.2.4 (portable asset) |
| Size | 105,336,904 bytes |
| SHA-256 | `9cc9d6a0a1fdf0b6489cce543f370d26c67f1f4e6ae218e07d8624bdde7db4cd` (matches the release asset digest) |
| Env override | `BLOCKBENCH_EXE` |
| Preflight | `scripts/doctor.py` reports `PASS blockbench` when the file exists |

Blockbench is a desktop GUI (Electron) application. This skill does **not** claim headless automation of its GUI; the artist authors and exports interactively.

---

## 2. Manual authoring checklist

```powershell
python scripts\blockbench_prop.py instructions
```

1. Open Blockbench, create a project (Generic Model for a GLB prop).
2. Document the unit scale — the validator reads the GLB as metres.
3. Model only props/set dressing with a small material palette. Do not download textures you cannot license; record every reference's creator/URL in the spec.
4. Export **GLB** into the project, e.g. `assets/props/exports/<id>.glb`.
5. Validate the real export, then register it:

```powershell
python scripts\blockbench_prop.py new --id mailbox_red --name "Red Mailbox" --category prop --creator "<artist>"
python scripts\blockbench_prop.py validate --glb assets/props/exports/mailbox_red.glb --spec assets/props/specs/mailbox_red.json
python scripts\blockbench_prop.py register --spec assets/props/specs/mailbox_red.json --glb assets/props/exports/mailbox_red.glb
python scripts\blockbench_prop.py list
```

All commands accept `--project DIR` (default: `ittown_env` resolution: `--project` → `ITTOWN_PROJECT` → optional `ittown.project.json` → `D:\AI-Shorts\IN THIS TOWN` default `D:\AI-Shorts\In THis town`).

---

## 3. Commands and rules

| Command | Behaviour |
|---|---|
| `new --id --name [--category prop|set] [--max-triangles N] [--max-bytes N] [--creator] [--notes] [--force]` | writes `assets/props/specs/<id>.json` (schema `ittown.prop_spec.v1`, status `spec_only_not_built`). Id regex `^[a-z][a-z0-9_]{1,40}$`. Nothing is invented about geometry. |
| `validate --glb <file> [--spec ...] [--max-triangles] [--max-bytes] [--json] [--out]` | reads the GLB with `check_glb.py`; checks: readable, glTF 2.0, has mesh nodes, no unreachable nodes, > 0 triangles, triangle budget, byte budget, bounds available, non-degenerate bounds, largest dimension ≤ 16 m. Exit 0 pass / 2 fail / 1 missing file. |
| `register --spec --glb` | re-validates; on failure exits 2 and registers nothing. On success updates the spec (`status: export_validated_not_imported`, sha256, stats) and upserts `assets/props/catalog.json` (`ittown.prop_catalog.v1`). |
| `list` | prints the catalog (or an empty list with a note). |
| `instructions` | prints the manual checklist. |

Default budgets: **prop** 1,500 triangles / 300 KiB; **set** 6,000 triangles / 800 KiB. Override per spec.

---

## 4. Recorded test (generic GLB probe, not a Blockbench export)

Run in a scratch project `D:\temp\itt_skill_tests\bbproj` using `characters/doctor.glb` as a stand-in GLB:

| Step | Result |
|---|---|
| `new --id mailbox_red --category prop --max-triangles 6000 --max-bytes 512000` | rc 0, spec written, status `spec_only_not_built` |
| `validate --glb <probe> --spec … --json` | rc 0, `ok: true`, all 10 checks PASS (4,914 tris, 184,220 bytes, bounds 1.29 × 2.07 × 0.59 m) |
| `register` | rc 0, catalog entry written with SHA-256, spec status `export_validated_not_imported` |
| `list` | rc 0, `count: 1` |
| `validate --glb nope.glb` | rc 1, `FAIL glb not found` |
| `validate` on a text file | rc 2, `glb_readable: file too small to be a GLB` |

**Not tested:** authoring/exporting a real prop in the Blockbench GUI; Roblox Studio import of a Blockbench GLB (manual, unverified — see `ROBLOX-COMPATIBILITY.md`). Status: **PARTIALLY IMPLEMENTED** in `STATUS.md`.
