# INSTALLATION — validate, test, install, verify, upgrade

Package: **IN-THIS-TOWN-MASTER-SKILL** (ZIP top folder) · skill name / install directory: **`in-this-town-master-skill`** · version **2.0.0** (2026-12-31). Sections 1–7 are the v1 record (kept for history); **v2.0.0 changes, new scripts and the current verification record are in §8 and `FINAL-ENGINEERING-REPORT.md`.**

The package is **instructions + docs + templates + small helper scripts + a non-canon doctor example**. The production toolkit stays in the project at `D:\AI-Shorts\In THis town` and is not copied by this package.

---

## 1. Requirements

| Need | Needed for | Notes |
|---|---|---|
| An Agent Skills–compatible client (tested: OpenCode V2.6.1 on Windows) | Loading `SKILL.md` | Claude Code / Codex paths are documented in `COMPATIBILITY.md` but untested here |
| Python 3.10+ (3.12.10 tested) | Package scripts | Scripts use the standard library only |
| The local project at `D:\AI-Shorts\In THis town` | Running the production pipeline | Default project path in the docs; override with `--project` for `doctor.py` |
| FFmpeg 9.1 + FFprobe | Audio/assembly/QA | Paths come from `toolkit/config.json` |
| Roblox Studio with Studio MCP + a visible window | Rendering and pre-pixel gates | Studio must be running and connected |
| Sculta 0.4.7 at `D:\Apps\sculta\bin\sculta.exe` | Building 3D characters (optional) | Only for the character route; override `SCULTA_EXE` |
| Blockbench 5.2.4 portable at `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe` | Props/sets only (optional) | Manual GUI tool; override `BLOCKBENCH_EXE` |
| Agent-Reach 1.6.1 | Read-only character research (optional) | `agent-reach help`; `--version` is not a valid command |

Everything is stored on **D:**. The examples use PowerShell; paths with spaces are quoted.

---

## 2. Folder name and case rule (read first)

The Agent Skills specification requires the skill directory name to equal frontmatter `name`. Frontmatter `name` must be lowercase kebab-case. Therefore:

- **ZIP top folder:** `IN-THIS-TOWN-MASTER-SKILL/` (portable archive display name).
- **frontmatter `name`:** `in-this-town-master-skill`.
- **Installed directory name:** `in-this-town-master-skill` (exact lowercase).

On Windows/macOS (case-insensitive filesystems) extracting the ZIP and renaming the folder case is enough. On a case-sensitive filesystem (Linux), `IN-THIS-TOWN-MASTER-SKILL/` is **not** a valid skill directory name — rename it to lowercase or install with `scripts/install_skill.py`, which always writes the lowercase directory. `scripts/validate_skill.py` accepts the uppercase portable folder with a WARN and reports an error under `--strict-dir` until the case matches.

---

## 3. Extract, validate, preflight

Extract the ZIP into a temporary D: folder, for example `D:\temp\itt-skill\`, then from inside `IN-THIS-TOWN-MASTER-SKILL`:

```powershell
python scripts\validate_skill.py
python scripts\validate_skill.py --strict-dir   # fails on the uppercase portable folder (expected)
python scripts\doctor.py                        # read-only project preflight
python scripts\check_glb.py characters\doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR
```

- `validate_skill.py` checks frontmatter keys/limits, name rules, required files, JSON, Python syntax, relative Markdown links and secret-like strings. Exit 0 = pass (warnings allowed).
- `doctor.py` reads the project and local tool folders; it **never launches Studio, FFmpeg or a paid service**. Exit 1 only on FAIL (missing required project/tool); WARN items are fixes to schedule.
- `check_glb.py` inspects the example GLB with the standard library only.

Optional stricter check with the upstream reference validator (if you have the `agentskills` repo checked out, e.g. `D:\Apps\OpenCode\downloads\skill-research\agentskills\skills-ref`):

```powershell
python -m skills_ref.cli validate <path>\in-this-town-master-skill
```

That validator expects the **exact** directory name and is run on a lowercase validation or installed copy, not on the uppercase portable folder.

---

## 4. Install into OpenCode

The global OpenCode skills directory on this machine is:

```
D:\Apps\OpenCode\config\skills        (reached via C:\Users\Admin\.config\opencode\skills junction)
```

### 4.1 Test install into a separate temporary skills directory first

Never test `--replace` on the live directory. Use a throwaway D: target:

```powershell
python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-skill-test\skills"
```

This validates the package, copies it to `D:\temp\itt-skill-test\skills\in-this-town-master-skill`, re-validates the installed copy with `--strict-dir`, and compares a SHA-256 manifest. It does not touch the live skills directory or any other skill.

### 4.2 Real OpenCode global install (only if no same-name skill exists)

```powershell
# check first
Test-Path "D:\Apps\OpenCode\config\skills\in-this-town-master-skill"

# install without overwriting anything
python scripts\install_skill.py --package . --skills-dir "D:\Apps\OpenCode\config\skills"
```

- **If the target already exists the installer refuses (exit 2) and changes nothing.** Ask the owner before replacing; only then use `--replace`, which moves the old folder to `in-this-town-master-skill.backup-<timestamp>` and never deletes it.
- Never install over `roblox-in-this-town` or any other existing skill; the ID here is unique.
- Use `--dry-run` to preview the target without writing.

### 4.3 Verify discovery and loading in OpenCode

1. **Discovery endpoint** (with the OpenCode app/server running):

   ```powershell
   & 'D:\Apps\OpenCode\app\opencode-cli.exe' api get /api/skill | Select-String 'in-this-town-master-skill'
   & 'D:\Apps\OpenCode\app\opencode-cli.exe' reload
   ```

   `GET /api/skill` returns the discovered skills with IDs from folder names. If the entry is missing after install, run `reload` (or restart the app) and retry. IDs are case-sensitive; the ID must be `in-this-town-master-skill`.

2. **Project-level test (no global install needed)** — OpenCode searches `<project>\.opencode\skills`, `<project>\.agents\skills`, `<project>\.claude\skills` and ancestors:

   ```powershell
   python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-project-test\.opencode\skills"
   cd "D:\temp\itt-project-test"
   & 'D:\Apps\OpenCode\app\opencode-cli.exe' run --format json --archived --title skill-test-ittown -s ses_skilltest_ittown --model openrouter/recursive/flint-v1.1:free "Use the skill tool to load the in-this-town-master-skill skill, then state in one sentence what this skill is for and stop."
   ```

   Watch the JSON event stream for `"tool":"skill"` with `"id":"in-this-town-master-skill"` and a state output starting with `<skill_content`. Free models can rate-limit or stop early (the earlier research saw HTTP 429 on the default free model and incomplete answers on small free models); a timeout is not proof the skill failed to load if the skill event shows `completed`.

3. **Normal use:** start a session and describe an IN THIS TOWN task in your own words, e.g. *"Plan a horror IN THIS TOWN short about a town where every house counts you"* or *"Build a low-poly character in Sculta for my series and export it as GLB."* The model sees only the ID, name and description until it calls the `skill` tool. There is no guarantee any particular model will choose to invoke a skill; explicitly asking it to load `in-this-town-master-skill` is the reliable fallback.

### 4.4 Other clients

See `docs/COMPATIBILITY.md` for Claude Code, Codex and generic Agent Skills paths (untested here). The same lowercase folder is what every client needs.

---

## 5. Upgrade and uninstall

**Upgrade:**

1. `validate_skill.py` and `doctor.py` on the new package; read `docs/CHANGELOG.md`.
2. `--dry-run` against the live skills dir; confirm the target is this skill only.
3. `install_skill.py ... --replace` (owner consent needed) — old copy is kept as `in-this-town-master-skill.backup-<timestamp>`.
4. Re-verify `/api/skill` discovery; optionally run one load test.
5. Keep or archive the backup; don't delete it unless the owner asks.

**Uninstall:**

1. Confirm the folder is `in-this-town-master-skill` (not `roblox-in-this-town` or any other skill).
2. Move it out of the skills directory (e.g. to `D:\Apps\OpenCode\backups\`) or delete only with explicit owner consent.
3. Run `opencode-cli.exe reload` if needed.

---

## 6. What installation does **not** do

- It does not copy the runtime toolkit into the skill folder; the toolkit remains at `D:\AI-Shorts\In THis town\toolkit`.
- It does not modify `opencode.json`, MCP connections, other skills, or the project.
- It does not launch Studio, render frames, generate voice, upload to Roblox, or spend ForgeGUI credits.
- It does not install the optional `skills-ref` validator; it is only an optional external check.

---

## 7. Verification record (2026-12-31, packaging session)

The final archive SHA-256, archive size and installed manifest digest are kept beside the ZIP in `IN-THIS-TOWN-MASTER-SKILL.zip.sha256` and in the hand-off report; they are not embedded here because editing a file changes the package hash. The package itself contains 22 files.

| Check | Command (from package root unless noted) | Result |
|---|---|---|
| Package validator, portable folder | `python scripts\validate_skill.py` | **PASS** with 1 expected WARN: folder is uppercase `IN-THIS-TOWN-MASTER-SKILL`, skill name is lowercase. Frontmatter: description 617 chars, compatibility 253 chars. |
| Package validator, strict case | `python scripts\validate_skill.py --strict-dir` | Fails on the uppercase portable folder by design; use a lowercase validation/install copy. |
| Upstream `skills-ref` validator, installed lowercase copy | `skills_ref.validator.validate(r"D:\Apps\OpenCode\config\skills\in-this-town-master-skill")` via `uv run --no-project --with click --with strictyaml` | **PASS**, `errors: []` |
| Upstream `skills-ref` validator, uppercase portable folder | same call on `D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL` | **FAIL** with only: `Directory name 'IN-THIS-TOWN-MASTER-SKILL' must match skill name 'in-this-town-master-skill'` — confirms the case rule and why the installer lowercases |
| `doctor.py` preflight | `python scripts\doctor.py` | 20 PASS, 2 WARN, 0 FAIL, 1 INFO (exit 0). WARN: `toolkit/config.json` content_version `version-f4c79f07a7ec40d0` vs current `RobloxStudioBeta.exe` folder `version-0f7d2691d8c34f57`; no installed `ittown_faces` PNGs in either Studio folder. INFO: protagonist lock closed. |
| `check_glb.py` on doctor example | `python scripts\check_glb.py characters\doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR` | **PASS**: 6 nodes, 6 meshes, 24 primitives, 4,914 triangles, 13 materials, 184,220 bytes; bounds 1.29 × 2.0675 × 0.5905 m; pivots Head (0, 0, 1.5), shoulders ±0.5 / 1.44, hips ±0.18 / 0.73 in glTF Y-up axes |
| Temp skills dir install | `python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-skill-test\skills"` | **OK** at `D:\temp\itt-skill-test\skills\in-this-town-master-skill`; strict validator PASS; manifest equals source |
| Overwrite refusal | rerun the same install command | **REFUSED**, exit 2, "No files changed" |
| Replace with backup (temp dir only) | add `--replace` | **OK**; previous copy moved to `in-this-town-master-skill.backup-20261231-092032`; new copy verified |
| Project-level OpenCode temp install | `--skills-dir "D:\temp\itt-project-test\.opencode\skills"` | **OK**, strict validator PASS |
| OpenCode load test — explicit | `opencode run --format json --archived -s ses_ittown_proj_explicit --model openrouter/recursive/flint-v1.1:free "Use the skill tool to load the in-this-town-master-skill skill…"` in `D:\temp\itt-project-test` | **PASS**: 18.6 s, `skill` call `{"id":"in-this-town-master-skill"}` completed, output started `<skill_content name=…>`, answer followed |
| OpenCode load test — auto-invocation | same way, prompt describing an IN THIS TOWN horror short without naming the skill | **PASS**: 35.4 s, model itself called `skill` with `in-this-town-master-skill`, completed and loaded `<skill_content…>`; the small free model's answer was only "Skill loaded. Now let me locate the project root…" |
| Live global install | `python scripts\install_skill.py --package . --skills-dir "D:\Apps\OpenCode\config\skills"` (target absent beforehand) | **OK** at `D:\Apps\OpenCode\config\skills\in-this-town-master-skill`; strict validator PASS; manifest equals source; no existing skill overwritten |
| `/api/skill` discovery before/after | `opencode-cli.exe api get /api/skill` | Before: 98 entries, 0 hits. After: **99 entries**, entry `id: in-this-town-master-skill`, `autoinvoke: null`, `path: C:\Users\Admin\.config\opencode\skills\in-this-town-master-skill\SKILL.md`, `content` 25,241 chars containing `# IN THIS TOWN`. New skill also appeared in the running session's available-skills advertisement. |
| Live global load test via free model | explicit load prompt from an empty temp cwd; 3 attempts (80 s, 80 s, 100 s `--standalone`) + control prompt "Reply with OK" (70 s) | **Inconclusive / provider stall**: processes only emitted `step_start` and no model output, including the control prompt with no skill requested. Not counted as a failure of the skill; project-level loading above is the positive load evidence. |
| ZIP packaging | `IN-THIS-TOWN-MASTER-SKILL.zip`: single top folder `IN-THIS-TOWN-MASTER-SKILL/`, 22 files; `ZipFile.testzip()` clean; extracted to a fresh temp folder under `D:\temp`: portable validator PASS (case WARN), `install_skill.py` into a fresh temp skills dir OK (strict PASS, manifest equal to live install), second install REFUSED (exit 2), extracted `doctor.py` and `check_glb.py` re-run; archive size/SHA-256 in the companion `IN-THIS-TOWN-MASTER-SKILL.zip.sha256` | **PASS** (archive + install); repeat model load on extracted copy **not run** |
| Repeat OpenCode load test from extracted ZIP copy | `opencode run` explicit load prompt | **Not run — quota exhausted**: OpenRouter free daily limit (HTTP 429 `free-models-per-day`) and OpenCode free tier (HTTP 429 `provider.free-limit`, retry in ~63 min) both blocked any model call. The earlier project-level load tests used byte-identical `SKILL.md` (25,241 chars); no second model run is claimed. |

**Notes on the test environment:** all temporary tests used paths under `D:\temp\itt-*`; nothing was written to `C:\Users\...` except OpenCode's own runtime state. The live install was the only change to `D:\Apps\OpenCode\config\skills` and no pre-existing skill folder was touched. The `--replace` backup test was run only in the temp directory; the live install target did not exist before.

---

## 8. v2.0.0 update — validate, preflight, install

The package now contains 7 helper scripts beyond v1 (`ittown_env.py`, `sculta_character.py`, `validate_character.py`, `onboard_protagonist.py`, `blockbench_prop.py`, `benchmark.py`, `integration_test.py`), one extra template (`character-profile-template.json`) and 14 new docs. `scripts/validate_skill.py` enforces this expanded file contract.

```powershell
python scripts\validate_skill.py                 # PASS (+ expected case WARN on uppercase portable folder)
python scripts\validate_skill.py --strict-dir    # PASS only on a lowercase installed/validation copy
python scripts\doctor.py                         # 24 PASS, 0 WARN, 0 FAIL, 2 INFO (this machine)
python scripts\integration_test.py               # 16 steps; --json-out PATH; --skip-benchmark for speed
python scripts\benchmark.py --quick              # project benchmark wrapper
python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-v2-test\skills" --dry-run
python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-v2-test\skills"
python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-v2-test\skills"          # must refuse (exit 2)
python scripts\install_skill.py --package . --skills-dir "D:\temp\itt-v2-test\skills" --replace
```

- **Runtime project not included:** the toolkit stays in the project; helper scripts locate it via `--project` → `ITTOWN_PROJECT` → optional `<skill>/ittown.project.json` (`{"project_root": "..."}`) → default. See `PORTABLE-INSTALLATION.md`.
- **Live reinstall:** the existing live folder `D:\Apps\OpenCode\config\skills\in-this-town-master-skill` is replaced with `--replace`; the previous copy is moved out of the scanned skills directory to the sibling `D:\Apps\OpenCode\config\skills-backups\in-this-town-master-skill.backup-<timestamp>` (never deleted, not discoverable as a second skill). **v2.0.0 fix:** the v1 installer kept backups inside the skills directory; a live backup was discovered as a duplicate skill, so the installer now stages and backs up in `<skills-dir>-backups` instead. The duplicate backup folder from the first v2 attempt was removed on the owner's instruction; v1 remains preserved in the backup ZIP and git baseline.
- **Exact results, ZIP SHA-256 and live install record:** `FINAL-ENGINEERING-REPORT.md` and the companion `.zip.sha256` beside the archive.
