# PORTABLE INSTALLATION — moving the skill and toolkit to another path or machine

Date: 2026-12-31. Package **in-this-town-master-skill v2.0.0**. This page explains how the package stays portable, how to install it into any skills directory, and what still has to exist locally.

---

## 1. What is portable and what is not

| Component | Portable? | Notes |
|---|---|---|
| `SKILL.md`, `docs/`, `templates/` | Yes | Plain UTF-8 Markdown/JSON, relative links, no network. Examples mention this machine's `D:\` paths; the logic does not depend on them. |
| `scripts/validate_skill.py`, `install_skill.py`, `check_glb.py`, `validate_character.py`, `ittown_env.py`, `onboard_protagonist.py`, `blockbench_prop.py`, `sculta_character.py`, `benchmark.py`, `integration_test.py` | Yes (stdlib-only path handling) | Use `pathlib`; accept `--project` / `--package` / `--skills-dir`. `sculta_character.py` needs the Sculta executable; everything else in this row runs without it except the build step. |
| `scripts/doctor.py` | Windows-oriented defaults | Roblox `%LOCALAPPDATA%`, `D:\` defaults; accepts `--project`; missing optional tools report WARN/SKIP, not crashes. |
| `characters/doctor.*` | Yes | `.sculta` source + glTF 2.0 `.glb` + PNG previews. Sculta binary is a separate install, not bundled. |
| Runtime toolkit (`<project>/toolkit`, `studio/`, `style/`, `assets/`) | **Not copied by this package** | Lives in the project (`D:\AI-Shorts\In THis town`). To move it, copy the whole project folder and point the scripts at it. |
| Rendering | Windows + Roblox Studio | Studio + StudioMCP, FFmpeg, Impact font, PowerShell examples. Cross-platform use is limited to reading docs, package validation, installing and GLB inspection. |
| Character import to Roblox | **Unverified** | No upload automation; see `ROBLOX-COMPATIBILITY.md`. |

Nothing in the package writes to `C:\Users\...` except the client's own install target if you choose one; this project keeps everything on **D:**.

---

## 2. Project path resolution (`scripts/ittown_env.py`)

Every new v2 script resolves the runtime project in this order:

1. `--project DIR` command-line argument (if given and it is a directory);
2. `ITTOWN_PROJECT` environment variable;
3. optional pointer file `<skill folder>/ittown.project.json` with `{"project_root": "D:\\path\\to\\project"}`;
4. the documented default `D:\AI-Shorts\In THis town`.

Tool paths:

- Sculta: `SCULTA_EXE` env var, else `D:\Apps\sculta\bin\sculta.exe`;
- Blockbench: `BLOCKBENCH_EXE` env var, else `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe`.

The pointer file and env vars are optional conveniences; nothing is machine-locked inside the scripts' logic. The runtime platform code (FFmpeg, FFprobe, Studio, font) still reads its absolute paths from `<project>/toolkit/config.json`, which is the intended single source on a new machine.

Example pointer file for a machine where the project lives at `E:\Shorts\InThisTown`:

```json
{ "project_root": "E:\\Shorts\\InThisTown" }
```

```powershell
# one-off
python scripts\doctor.py --project "E:\Shorts\InThisTown"
# or for the session
$env:ITTOWN_PROJECT = "E:\Shorts\InThisTown"
python scripts\integration_test.py
```

---

## 3. Install anywhere (Agent Skills layout)

The skill directory **must** be lowercase `in-this-town-master-skill` (exact case for case-sensitive filesystems and strict validators). The ZIP's top folder is the uppercase display name `IN-THIS-TOWN-MASTER-SKILL/`; the installer renames it.

```powershell
# 1. Validate the package
python scripts\validate_skill.py

# 2. Dry run against a target skills dir
python scripts\install_skill.py --package . --skills-dir "D:\temp\skills" --dry-run

# 3. Real install into a throwaway directory
python scripts\install_skill.py --package . --skills-dir "D:\temp\skills"
# -> D:\temp\skills\in-this-town-master-skill ; runs strict validator + manifest check

# 4. Second run without --replace must refuse and change nothing
python scripts\install_skill.py --package . --skills-dir "D:\temp\skills"      # exit 2, "No files changed"

# 5. Replace with backup (owner consent required for the live directory)
python scripts\install_skill.py --package . --skills-dir "D:\temp\skills" --replace
# -> old copy moved OUT of the skills dir to D:\temp\skills-backups\in-this-town-master-skill.backup-<timestamp>
# -> the scanned skills dir contains only the new in-this-town-master-skill
```

Live OpenCode skills directory on this machine: `D:\Apps\OpenCode\config\skills`. The external `skills-ref` validator, if available, must be run on the lowercase installed copy, not on the uppercase portable folder.

What the installer guarantees:

- Validates the source package before copying.
- Copies into `<skills-dir>/in-this-town-master-skill/`.
- Re-validates the installed copy with `--strict-dir`.
- Writes/compares a SHA-256 manifest of the copied files.
- Refuses to overwrite without `--replace`; on replace, the previous folder is moved to a timestamped backup in the sibling `<skills-dir>-backups` folder **outside** the scanned skills directory (never deleted, never discovered as a second skill).
- Stages the new copy in that sibling folder and renames it into place, so a partial skill is never visible in `--skills-dir`.
- Writes the skill only under `<skills-dir>\in-this-town-master-skill`; backups/staging go under the sibling `<skills-dir>-backups` folder. Nothing else is touched.

It does **not** copy the runtime toolkit, modify `opencode.json`, touch other skills, launch Studio/FFmpeg, generate voice, upload anything or spend credits.

---

## 4. Verification checklist after moving

```powershell
python scripts\validate_skill.py                 # PASS (+ case WARN on uppercase folder)
python scripts\doctor.py                         # 24 PASS, 0 FAIL on this machine
python scripts\integration_test.py               # 16 steps; needs Studio open for step 5
python scripts\install_skill.py --package . --skills-dir "D:\temp\skills" --dry-run
```

- `integration_test.py` step 12 needs `sculta.exe` (`SCULTA_EXE`); otherwise it reports SKIP (optional tool).
- Step 13 checks the Blockbench executable (`BLOCKBENCH_EXE`); missing Blockbench → SKIP, not FAIL.
- Step 5 (`pipeline.py doctor` live Studio check) expects Roblox Studio open with the place; without Studio it FAILs that step, which is the honest state for a machine that cannot render yet.
- Packages and test outputs stay under `D:\temp\` or `D:\AI-Shorts\skill-build\`; do not scatter them under `C:\Users\...`.

The final delivered ZIP, its SHA-256 and the live reinstall record are documented in `FINAL-ENGINEERING-REPORT.md`; the archive digest is also stored beside the archive as `IN-THIS-TOWN-MASTER-SKILL.zip.sha256` (a digest cannot be embedded inside the archive it hashes).
