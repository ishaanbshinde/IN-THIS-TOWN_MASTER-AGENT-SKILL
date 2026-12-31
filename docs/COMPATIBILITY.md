# COMPATIBILITY — clients, formats, what was tested, what was not

Package version 2.0.0 · 2026-12-31 · skill ID / name `in-this-town-master-skill`. (Format checks below re-measured for v2.0.0; client-matrix results from the v1 packaging session are historical but unchanged — v2 was re-installed and statically validated, not re-load-tested through a model.)

Legend: **[V]** verified on this machine · **[A]** external claim/convention, not tested here · **[I]** inference · **[E]** open.

---

## 1. Format compliance (Agent Skills specification)

Source: `agentskills/agentskills` snapshot (`docs/specification.mdx`, `skills-ref/src/skills_ref/validator.py`, commit `83021e2`, 2026-11-04 per earlier research). **[V]** rules read.

| Rule | This package | Status |
|---|---|---|
| `SKILL.md` at skill root with YAML frontmatter | Present | [V] |
| Allowed top-level keys: `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility` | Uses `name`, `description`, `license`, `compatibility`, `metadata`; no unsupported keys | [V] `validate_skill.py` |
| `name` lowercase letters/digits/hyphens, ≤64 chars, no leading/trailing/double hyphen | `in-this-town-master-skill` (26 chars) | [V] |
| Directory name equals `name` | Installed dir `in-this-town-master-skill`; ZIP top folder is uppercase `IN-THIS-TOWN-MASTER-SKILL` (differs only by case) | [V] installer writes exact lowercase; strict validation on installed copy |
| `description` present, ≤1024 chars | 719 chars | [V] v2 validator output |
| `compatibility` ≤500 chars (optional) | 311 chars | [V] v2 validator output |
| `license` string (optional) | Present (proprietary internal project skill) | [V] |
| `metadata` mapping (optional) | `version`, `project`, `updated` | [V] |
| Progressive disclosure: lean `SKILL.md`, details in linked files | `SKILL.md` body under the 32,000-char validator guideline (exact v2 count in `FINAL-ENGINEERING-REPORT.md`); deep detail in `docs/` (23 files) + `scripts/` + `templates/` | [V] validator output; token count not machine-measured |
| Optional dirs: `scripts/`, `references/`, `assets/` | Uses `scripts/`, `docs/`, `templates/`, `characters/` (docs/templates/characters are plain resource dirs; only `scripts/` is a spec-named folder) | [I] works in clients that read linked files by path |

**Frontmatter values are descriptive.** OpenCode V2 treats `name` as a display label and derives the skill ID from the folder path (IDs are exact and case-sensitive). The Agent Skills validator expects name == folder. Keeping both equal avoids surprises.

---

## 2. Client matrix

### 2.1 Tested client: OpenCode V2 (desktop 2.6.1, Windows)

| Aspect | Finding | Evidence |
|---|---|---|
| Executable | `D:\Apps\OpenCode\app\opencode-cli.exe` (v2.6.1) | [V] `--version` |
| Global skills dir | `~/.config/opencode/skills` → `D:\Apps\OpenCode\config\skills` (junction) | [V] earlier research + `debug paths` |
| Project skills dirs | `.opencode/skills`, `.agents/skills`, `.claude/skills` (searched from cwd to filesystem root) | [A] official docs https://opencode.ai/docs/skills/; project-level test result below |
| Global compatibility dirs | `~/.claude/skills`, `~/.agents/skills` | [A] docs table |
| Skill ID | path-derived, exact/case-sensitive (folder `in-this-town-master-skill` → ID `in-this-town-master-skill`) | [A] docs; [V] `/api/skill` test below |
| Frontmatter extras | `license`, `compatibility`, `metadata` accepted and not interpreted | [A] docs; [V] earlier research §5.1 |
| Discovery endpoint | `opencode api get /api/skill` (lowercase `/api/skill`; `/api/Skill` / other casing may not work) | [V] earlier research; [V] this packaging session |
| Reload | `opencode reload` re-reads skills | [A] CLI help; used in test below |
| Invocation | Model calls `skill` tool with `{"id": "<id>"}`; body is returned as `<skill_content…>` | [V] earlier research + loading test below |
| Auto-invocation reliability | Small free models may skip loading, load without answering, time out, or rate-limit; not a property of the skill | [V] earlier research §7.2 |
| Windows requirement | Full pipeline is Windows-centric: `D:\` paths, PowerShell examples, Windows Roblox Studio, Sculta `.exe`, caption font `C:/Windows/Fonts/impact.ttf` | [V] project config |

**Packaging-session test results (details in `INSTALLATION.md` §7):**

- A temporary project install at `D:\temp\itt-project-test\.opencode\skills\in-this-town-master-skill` was discovered and loaded by `opencode run` with `openrouter/recursive/flint-v1.1:free`: an explicit "load the skill" prompt loaded it in 18.6 s (`skill` call completed, output `<skill_content…>`), and a natural IN THIS TOWN prompt auto-invoked it in 35.4 s. **[V]**
- The live global install at `D:\Apps\OpenCode\config\skills\in-this-town-master-skill` was immediately returned by `GET /api/skill` (98 → 99 entries; path via the `.config/opencode` junction; `autoinvoke: null`) and appeared in the running session's available-skills list. **[V]**
- A global-install free-model CLI load test from an empty cwd did not produce model output (3 attempts, plus a control "Reply with OK" prompt); all stalled at `step_start`. Treated as an inconclusive free-provider stall, not as a skill failure. **[V]** observation / **[E]** global load via CLI. Project-level loading above is the positive load evidence.
- `reload` was not required for `/api/skill` discovery in this test; it remains the fallback if a client caches its list.

### 2.2 Other Agent Skills clients — documented paths, **not tested here**

| Client | Expected skill locations (verify against your version) | Status in this project | Notes |
|---|---|---|---|
| **Claude Code** | User `~/.claude/skills/<name>/SKILL.md`; project `.claude/skills/<name>/SKILL.md` **[A]** (widely documented; the earlier research cited the Claude Agent SDK docs for `~/.claude/skills/`, not independently tested on this machine) | **Untested [A]** | Copy the lowercase `in-this-town-master-skill` folder there. Claude Code must be able to run PowerShell/Python and read `D:\AI-Shorts\In THis town` for the runtime steps; Windows paths and Studio MCP wiring are outside Claude Code's own setup. Agent Skills frontmatter should load; behavior of tool calls/permissions is client-specific. |
| **Codex (OpenAI)** | Agent Skills clients commonly scan `.agents/skills/<name>/SKILL.md` (project) and `~/.agents/skills/` (user), or a client-specific folder **[A]** | **Untested [A]** | Check the Codex version's own skills docs. The format follows the Agent Skills spec, but Codex's sandbox, approval and shell policies may block Studio/Python steps. |
| **Other spec-compliant clients** | Follow the client's Agent Skills loader; install the lowercase folder into its skills root | **Untested [A]** | No universal-compatibility claim is made. Only OpenCode 2.6.1 on this machine has been exercised. |

**No universal-compatibility claim:** the package is *formatted* to the Agent Skills spec and tested in OpenCode. Loading in Claude Code/Codex/other clients is expected by convention but not proven. Do not tell the owner "works everywhere".

---

## 3. Portability by component

| Component | Portable? | Limits |
|---|---|---|
| `SKILL.md`, `docs/`, `templates/` | Yes — plain Markdown/JSON, relative links, no network needed | Mentions machine-specific Windows paths for the live pipeline; on another machine update project root and paths |
| `scripts/validate_skill.py`, `scripts/install_skill.py` | Yes — stdlib Python, pathlib; should run on Windows/macOS/Linux | `install_skill.py` default skills dir uses `~/.config/opencode/skills`; pass `--skills-dir` for other clients |
| `scripts/check_glb.py` | Yes — stdlib Python | Reads GLB container + accessors; does not validate every glTF extension |
| `scripts/doctor.py` | Windows-oriented (Roblox `%LOCALAPPDATA%`, `D:\` defaults) | Accepts `--project`; Roblox-specific checks report WARN if absent elsewhere |
| Character pipeline (`characters/`) | `.sculta` source + `.glb` portable data; GLB is glTF 2.0 | Sculta binary itself is a separate Windows install not included; Roblox import unverified |
| Live production pipeline | **Not portable as-is** | Requires the local project, Python 3.12 with numpy/scipy/soundfile/Pillow/edge-tts, FFmpeg at config path, Roblox Studio + Studio MCP on Windows, Sculta for characters; references `D:/AI-Shorts/In THis town` and `C:/Windows/Fonts/impact.ttf` |
| Voice / network | `edge-tts` needs network access to Microsoft's TTS endpoint **[A]** | Imported narration path exists with `--audio` / `--words-json` |
| ForgeGUI | Not used by default; paid generation disabled in config | Never triggered by this skill |

---

## 4. Safety and side-effect profile

| Property | Behaviour |
|---|---|
| Network | Package helper scripts make **no** network calls. Pipeline `voice` uses `edge-tts` (external service) only when the agent runs that stage. |
| Paid services | No paid ForgeGUI calls are part of the skill; flags in `toolkit/config.json` keep `allow_paid_generation`, `allow_upload`, `allow_publish` false. Paid calls require explicit owner approval. |
| Roblox uploads/publishing | None; not performed, not automated. |
| Destructive actions | Helper scripts are read-only except `install_skill.py`, which writes `<skills-dir>\<name>` and — for staging and `--replace` backups — the sibling `<skills-dir>-backups` folder; it refuses to overwrite without `--replace` and never deletes the previous copy. |
| Secrets | No credentials/tokens in the package; `validate_skill.py` scans for secret-like strings. `doctor.py` never prints config key paths' contents. |
| License isolation | No third-party code/text/assets bundled; unlicensed references used as ideas only. See `REFERENCES.md`. |

---

## 5. Known compatibility limitations

1. **ZIP top folder case vs strict validators** — the requested archive folder is `IN-THIS-TOWN-MASTER-SKILL/`; strict directory-name validation (and case-sensitive filesystems) need the lowercase installed folder `in-this-town-master-skill`. Installer handles it; see `INSTALLATION.md` §2.
2. **OpenCode's `name` semantics** — OpenCode derives IDs from paths; other clients follow the spec where `name` is the identifier. Both match here, so the skill behaves the same as long as the folder stays lowercase.
3. **Free-model behaviour** — earlier tests rate-limited on `opencode/deepseek-v4.1-flash-free` (HTTP 429, free limit) and used `openrouter/recursive/flint-v1.1:free`; small free models sometimes load a skill without finishing an answer. Use a capable model for production.
4. **`@skill-id` mentions** — OpenCode docs present `@skill-id` as a prompt mention; earlier CLI research found `@handoff` in `opencode run` did not resolve and the model searched disk instead. Explicit "load the `<id>` skill" wording in the prompt was what made `mcp-builder` load.
5. **Windows runtime coupling** — full production steps (Studio MCP, PowerShell, Sculta `.exe`, FFmpeg path, Impact font) are Windows-specific; cross-platform use is limited to reading instructions, validating/installing the package and inspecting GLBs.
6. **Project version coupling** — pipeline commands match the project state on 2026-12-31 (`toolkit/`, five style JSONs). If the project changes, re-run `doctor.py`, `validate_skill.py` and the matching stage tests before trusting the docs.
7. **Untested clients** — Claude Code, Codex and other clients are addressed by format/paths only.

---

## 6. v2.0.0 compatibility update

- **New scripts run on stdlib Python 3.10+** (3.12.10 tested): `ittown_env.py`, `validate_character.py`, `onboard_protagonist.py`, `blockbench_prop.py`, `integration_test.py`, plus `validate_skill.py`/`install_skill.py`/`check_glb.py`. `sculta_character.py` shells out to the Sculta executable; `doctor.py` checks both project and optional tools.
- **Project path is no longer hard-coded in logic:** `--project` > `ITTOWN_PROJECT` > optional `<skill>/ittown.project.json` > default `D:\AI-Shorts\In THis town`. `SCULTA_EXE` and `BLOCKBENCH_EXE` override tool paths. Details: `PORTABLE-INSTALLATION.md`.
- **Live Studio wiring:** `toolkit/config.json` now points at `version-0f7d2691d8c34f57`; live Studio tests ran through the project's `toolkit/studio_mcp.py` (the OpenCode `Roblox_Studio` MCP namespace listed no studios in this environment). This is a harness/namespace observation, not a package compatibility claim.
- **Live v2 reinstall** to `D:\Apps\OpenCode\config\skills\in-this-town-master-skill` passed strict validation and manifest comparison; the previous v1 copy is kept as a timestamped backup in the sibling `D:\Apps\OpenCode\config\skills-backups\` folder (outside the scanned skills directory). Model-load tests were **not** repeated for v2 (v1 project-level load tests remain the only positive model-load evidence); see `FINAL-ENGINEERING-REPORT.md`.
- **New tools:** Sculta 0.4.7 (characters), Blockbench 5.2.4 (props/sets, GUI), Agent-Reach 1.6.1 (research). None are required to load the skill or run its validator/installer; missing optional tools produce SKIP/WARN in `integration_test.py`/`doctor.py`.
