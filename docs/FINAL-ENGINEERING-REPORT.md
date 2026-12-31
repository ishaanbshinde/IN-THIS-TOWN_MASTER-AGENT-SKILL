# FINAL ENGINEERING REPORT — IN THIS TOWN Master Skill v2.0.0

Date: 2026-12-31. Package: **`IN-THIS-TOWN-MASTER-SKILL`** (skill name `in-this-town-master-skill`, version **2.0.0**). Runtime project: `D:\AI-Shorts\In THis town`. Everything below was executed on this machine in this repair session; where something was not executed it is named in §8.

**Bottom line:** the v1 defects in the runtime (Studio wiring, face pack, missing Studio places/moods, missing capability lint, ep01 hook/phone-copy failures, no runtime character profiles) are fixed and verified; the skill package gained 7 scripts, 1 template and 14 docs; ep01 final passes 20/20; all five styles have real Studio stills; measurements and tests are recorded. No paid ForgeGUI calls, no Roblox uploads/publishing, no GitHub push.

---

## 1. Runtime project changes (all in the project, not docs-only)

| Change | Evidence | Detail doc |
|---|---|---|
| Studio wiring → installed build `version-0f7d2691d8c34f57`; live Studio connected | `scripts/doctor.py` `studio_version_wiring` PASS; `pipeline.py doctor` `ok: true`, `studio_connected: true` | `REPAIR-BASELINE.md` B1, `ROBLOX-COMPATIBILITY.md` |
| Face pack repaired: 38 PNGs (19 expressions × m/f) in `assets/faces` + Studio `content/textures/ittown_faces` + `cast.luau` expression list | `toolkit/faces.py --check` → 38/38 local, 38/38 Studio, no missing/mismatch; doctor `faces_ok: true` | `REPAIR-BASELINE.md` B2 |
| Studio places 5 → 9 (`bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe` + 4 existing); moods 7 → 9 (`daylight`, `sigma_night` added) | Live smoke test built all 9 places + applied all 9 moods; bad names rejected with valid-value lists; `pipeline.py doctor` `studio_places: 9`, 9 moods | `ROBLOX-COMPATIBILITY.md` |
| Capability registry + pre-render lint | `studio/capabilities.json` (`ittown.studio.capabilities.v1`); `toolkit/plan_lint.py`; `story_plan.resolve_plan()` lint; ep01 + 5 style plans lint OK; `capabilities_match: true` | `REPAIR-BASELINE.md` B3/B4/B5 |
| ep01 repaired and re-finalised | `out/qa_report_final.json` **PASS 20/20**, 21.667 s, first cut 1.467 s, phone copy 2,110,747 bytes, 19,117,053-byte final; stale v1 files archived under `out/_v1_archive_20261231/` | `EP01-QA-REPORT.md` |
| Runtime character profiles + Studio bridge | `toolkit/characters.py`; `studio/cast.luau` profile API; `characters/profiles/mira_test.json` (non-canon); generated `studio/cast_profiles.luau`; live `verify` → `presets=6`, `torso=true hair=true collar=true face=true rig=true scale=1.00` | `SCULTA-WORKFLOW.md` |
| Style validation harness | `toolkit/style_validation.py`; stills mode run for all 5 styles (15 stills from final runs) | `FIVE-STYLE-VALIDATION.md` |
| Benchmark harness | `toolkit/benchmark.py`; real numbers in `benchmarks/benchmark_latest.json` | `HARDWARE-BENCHMARK.md` |
| All R6 cinematic working behaviour preserved | Existing ep01 frames/assembly re-used except s01/s02 re-rendered; final QA passes; 5 style tests staged/rendered in live Studio | `EP01-QA-REPORT.md`, `FIVE-STYLE-VALIDATION.md` |

---

## 2. Skill package contents (v2.0.0)

- **44 files** (before packaging): `SKILL.md`, `README.md`, **23 docs** in `docs/`, **11 scripts** in `scripts/`, **4 templates** in `templates/`, 4 files in `characters/` (doctor `.sculta`, `.glb`, 2 preview PNGs).
- **New scripts:** `ittown_env.py`, `sculta_character.py`, `validate_character.py`, `onboard_protagonist.py`, `blockbench_prop.py`, `benchmark.py`, `integration_test.py`.
- **New template:** `templates/character-profile-template.json` (`ittown.character_profile.v1`, `canon: false`).
- **New docs (14):** `STATUS.md`, `REPAIR-BASELINE.md`, `DEPENDENCY-INSTALLATION-REPORT.md`, `AGENT-REACH-WORKFLOW.md`, `PROTAGONIST-ONBOARDING.md`, `SCULTA-WORKFLOW.md`, `CHARACTER-VALIDATION.md`, `BLOCKBENCH-WORKFLOW.md`, `ROBLOX-COMPATIBILITY.md`, `FIVE-STYLE-VALIDATION.md`, `EP01-QA-REPORT.md`, `HARDWARE-BENCHMARK.md`, `PORTABLE-INSTALLATION.md`, this report.
- **Updated core docs:** `SKILL.md` (v2.0.0, 719-char description, 311-char compatibility), `README.md`, `doctor.py`, `validate_skill.py`, and v2 addenda on `ARCHITECTURE.md`, `STYLE-PROFILES.md`, `QA-GUIDE.md`, `COMPATIBILITY.md`, `INSTALLATION.md`, `CHARACTER-PIPELINE.md`, `REFERENCES.md`, `RESEARCH.md`, `CHANGELOG.md`.
- **Validator contract:** `scripts/validate_skill.py` now requires all of the above (44 files at package root; JSON/Python/links/secrets checked).
- **No third-party binaries/code/assets bundled.**

---

## 3. Feature status summary

Full table: `STATUS.md`. Highlights:

- **IMPLEMENTED AND TESTED:** pipeline; Studio wiring; faces; 9 places/moods; capability lint; five profiles as data; ep01 repair; character profile bridge; Sculta build + validation on fixture; onboarding helper on temp lock copy (real lock untouched); Blockbench install/hash + prop script on generic probe; benchmark; doctor; 16-step integration test; ZIP/installer/live reinstall.
- **PARTIALLY IMPLEMENTED:** five-style validation harness (stills executed; full clip+QA not run); Agent-Reach research (channels verified, sources logged; no owner refs yet); Blockbench prop workflow (script tested on probe; no real Blockbench-authored export/import).
- **IMPLEMENTED BUT UNTESTED:** `characters.py from-lock` (needs owner-approved lock).
- **DOCUMENTATION ONLY:** Sculta GLB → Roblox Studio import/rig/animation.
- **NOT IMPLEMENTED (by policy):** paid ForgeGUI generation, Roblox upload/publishing.

---

## 4. Validation and integration tests

### 4.1 Package validator

Command: `python scripts\validate_skill.py` from the package root (2026-12-31):

```
Package root : D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL
Skill name   : in-this-town-master-skill
Description  : 719 chars | compatibility 311 chars
Inventory    : 44 files | SKILL.md body 31815 chars/347 lines
Checked      : 3 JSON, 11 Python, 56 relative links, 41 text files for secrets
WARN  directory case differs from skill name: folder is 'IN-THIS-TOWN-MASTER-SKILL', skill name is
      'in-this-town-master-skill' (portable ZIP folder). Install into a directory named exactly the
      lowercase skill name.
RESULT: PASS
```

- **0 errors, 0 secret findings.** The only warning is the expected portable-ZIP folder case; the installed lowercase copy is validated with `--strict-dir` (no warnings) by `scripts/install_skill.py`.
- `scripts\doctor.py`: **24 PASS, 0 WARN, 0 FAIL, 2 INFO** (the 2 INFO lines are optional character-profile/Blockbench notes).
- Contract checks: required files (44), frontmatter allowed keys / lowercase name ≤ 64 / description ≤ 1024 / compatibility ≤ 500, `SKILL.md` body under the 32,000-char guideline, `TODO`/`TBD` absent, JSON parses, Python compiles, every relative Markdown link resolves, secret-pattern scan clean.

### 4.2 16-step integration test

Command: `python scripts/integration_test.py --project "D:\AI-Shorts\In THis town"`; report: `D:\AI-Shorts\In THis town\benchmarks\integration_test_report.json`.

Result: **16/16 PASS, 0 FAIL, 0 SKIP** (`ok: true`, `all_pass: true`), report timestamp `2026-12-31T12:11:54`, schema `ittown.integration_test.v1`.

| # | Step id | Status | Evidence recorded in the report |
|---|---|---|---|
| 1 | `package_validate` | PASS | `validate_skill` ok=True, errors=0, warnings=1 (expected folder-case warning) |
| 2 | `env_and_paths` | PASS | project resolved to `D:\AI-Shorts\In THis town`; missing=[] |
| 3 | `doctor_readonly` | PASS | `scripts/doctor.py` rc=0; 24 PASS / 0 WARN / 0 FAIL / 2 INFO |
| 4 | `runtime_toolkit` | PASS | 19/19 required runtime modules present |
| 5 | `studio_live_doctor` | PASS | `pipeline.py doctor` rc=0; ok=True; studio_connected=True; capabilities_match=True; places=9; moods=9; faces_ok=True |
| 6 | `capabilities_registry` | PASS | 9 places, 9 moods, 5 built-in cast presets, 19 expressions |
| 7 | `face_pack` | PASS | `faces.py --check` rc=0; 38 files in `assets/faces` and in Studio `content/textures/ittown_faces` |
| 8 | `style_profiles` | PASS | horror/sad/rant/sigma/series all parse ok (profile thresholds loaded: first cut max 1.5/2.0/1.2/1.5/3.0 s) |
| 9 | `plan_lint` | PASS | ep01 plan ok; places `family_dining`, `quiet_street`, `secret_room`; moods `cold`, `day`, `warm`; errors=[] |
| 10 | `character_profiles` | PASS | `characters.py validate` rc=0; valid profiles `mira_test`; `studio/cast_profiles.luau` present |
| 11 | `character_glb` | PASS | `check_glb` ok (4,914 tris, 184,220 bytes); `validate_character` ok on all 11 doctor checks |
| 12 | `sculta_roundtrip` | PASS | fixture build ok (`integration_fixture.glb`, 2,778 tris); previews quad/front/iso all true; character validation ok |
| 13 | `blockbench_prop` | PASS | Blockbench exe found (100.5 MB); `blockbench_prop.py list` rc=0; 0 registered props (honest: none exported yet) |
| 14 | `ep01_qa_evidence` | PASS | final QA passed 20/20; first cut 1.467 s ≤ 1.5; phone copy 2.11 MB ≤ 30; final + phone MP4 exist; 21.667 s; style horror |
| 15 | `benchmark_quick` | PASS | rc=0; schema `ittown.benchmark.v1`; ffmpeg 1080×1920 18.53 fps; disk write 72.0 MB/s (quick run, does not overwrite `benchmark_latest.json`) |
| 16 | `install_dry_run` | PASS | dry-run target available, no files written; source 44 files, 767,283 bytes, hash prefix `2608b54b…` |

Step timings in the report: total ≈ 30 s excluding the pre-existing ep01 QA run; the quick benchmark ≈ 11 s; live Studio doctor ≈ 9 s. Temporary outputs live under `<project>\benchmarks\_integration_tmp\itt_int_r95mtp7i\`.

Notes: step 5 needs Roblox Studio open (`InThisTown.rbxlx`); step 12 skips cleanly if Sculta is absent; step 13 skips if Blockbench is absent; step 15 writes its quick benchmark inside the integration temp directory so the project's `benchmark_latest.json` is not overwritten.

---

## 5. Measured evidence summary

| Area | Result | Where |
|---|---|---|
| ep01 final QA | 20/20 PASS; 21.667 s; −16.21 LUFS; TP −4.18 dBTP; first cut 1.467 s; median 1.500 s; saturation 0.615; voice-bed 13.31 dB; 33 chunks/64 words exact; phone 2.01 MB | `EP01-QA-REPORT.md` |
| Doctor (`scripts/doctor.py`) | 24 PASS, 0 WARN, 0 FAIL, 2 INFO | §4.1 / `STATUS.md` |
| Faces | 38/38 local, 38/38 Studio | §4.1 |
| Five-style stills | 5/5 styles × 6 steps OK; 15 Studio stills from final runs | `FIVE-STYLE-VALIDATION.md` |
| Sculta fixture build | 3,066 tris, 127,152 bytes, 6 nodes, 13 materials, previews 3/3, validation 12/12 | `SCULTA-WORKFLOW.md`, `CHARACTER-VALIDATION.md` |
| Doctor example GLB | 4,914 tris, 184,220 bytes, validation 11/11 | `CHARACTER-VALIDATION.md` |
| Benchmark | CPU 1,565,049 iter/s; disk write 76.2 MB/s; FFmpeg 1080×1920 22.74 fps; 540×960 70.28 fps; Pillow 26.62 fps; Studio capture 0.965 fps | `HARDWARE-BENCHMARK.md` |
| Protagonist onboarding test | Temp copy only: status → add-ref → duplicate detected → set 9 fields (backups) → unknown field rejected → ready true. Real lock unchanged | `PROTAGONIST-ONBOARDING.md` |
| Dependency report | Python 3.12.10, Pillow 13.0.0, numpy 2.5.5, scipy 1.18.1, soundfile 0.14.0, edge-tts, FFmpeg 9.1, Studio build `version-0f7d2691d8c34f57`, Sculta 0.4.7, Blockbench 5.2.4, Agent-Reach 1.6.1 | `DEPENDENCY-INSTALLATION-REPORT.md` |

---

## 6. Distribution: ZIP, installer, live reinstall

### 6.1 Installer behaviour test (throwaway skills directory)

Target: fresh throwaway directory `D:\temp\itt_v2_install_test_20261231_b\skills` (not the live folder), tested on 2026-12-31 at 12:19 with the hardened installer (44 files):

| Test | Command | Result |
|---|---|---|
| Dry run | `install_skill.py --package . --skills-dir <tmp> --dry-run` | **rc=0** — "target available; no files written" |
| First install | `install_skill.py --package . --skills-dir <tmp>` | **rc=0** — installed to `<tmp>\in-this-town-master-skill`; verified with **strict validator PASS** (no warnings); manifest compared and matched; 44 files |
| Re-run without `--replace` | same command again | **rc=2 — REFUSED**, "target already exists and --replace was not given. No files changed." |
| Replace with backup | `install_skill.py --package . --skills-dir <tmp> --replace` | **rc=0** — previous copy moved OUT of the scanned skills dir to `<root>\skills-backups\in-this-town-master-skill.backup-20261231-121935`; new copy installed and strictly verified; `skills\` contains only the new `in-this-town-master-skill` folder and the backup sits beside it in `skills-backups\` |

An earlier run (12:16, before the installer hardening) showed why the change was needed: the old installer put the backup inside `skills\`, so OpenCode discovered `in-this-town-master-skill.backup-…` as a second skill. The installer now stages and backs up in the sibling `<skills-dir>-backups` folder.

### 6.2 Final archive

- **Path:** `D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL.zip`
- **Contents:** single top folder `IN-THIS-TOWN-MASTER-SKILL/` with the 44 package files (`SKILL.md`, `README.md`, 23 docs, 11 scripts, 4 templates, 4 character files). `.git/` and `__pycache__/` are excluded from the archive.
- **Integrity:** written with Python `zipfile` (deflate); `ZipFile.testzip()` returned clean (all CRCs OK); the extracted tree was compared file-by-file against the source package.
- **Digest and size:** recorded in the companion file **`D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL.zip.sha256`** (`<sha256>  IN-THIS-TOWN-MASTER-SKILL.zip`) and in the hand-off message. A hash cannot be embedded in the archive it hashes, so it is kept beside it.
- **Extracted-ZIP verification:** extracted to a fresh `D:\temp\itt_zip_verify_*` folder on D:; every extracted file hash equals the source package; `python scripts\validate_skill.py` from the extracted folder → **PASS** (only the expected folder-case WARN); `scripts\install_skill.py --package . --skills-dir <that folder>\skills` from the extracted folder → **rc=0**, strict validator PASS, manifest verified; its backup/staging root is the sibling `<that folder>\skills-backups`, not the scanned skills dir.

### 6.3 Live reinstall

- **v1 copy:** the first live install was at `D:\Apps\OpenCode\config\skills\in-this-town-master-skill` and matched the v1 package.
- **First v2 attempt (old installer, 12:17):** because the v1 installer kept backups inside the scanned skills directory, the live backup `D:\Apps\OpenCode\config\skills\in-this-town-master-skill.backup-20261231-121711` was discovered as a second skill. On the owner's explicit instruction ("delete the last one") that backup folder was deleted; v1 remains preserved in `D:\AI-Shorts\skill-build\.repair-backup-20261231\IN-THIS-TOWN-MASTER-SKILL.v1.zip` and git baseline `2ff63a9`. The installer was then hardened (§6.1) to keep staging and backups outside the scanned directory.
- **Final v2.0.0:** `python scripts\install_skill.py --package "D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL" --skills-dir "D:\Apps\OpenCode\config\skills" --replace` → the previous copy is moved out of the scanned skills directory to `D:\Apps\OpenCode\config\skills-backups\in-this-town-master-skill.backup-<timestamp>` (kept, not deleted, not discoverable as a skill); the new copy is installed; **strict validator PASS**; the installed manifest matches the source package and the ZIP-extracted copy. `D:\Apps\OpenCode\config\skills` contains exactly one `in-this-town-master-skill` folder. The exact backup timestamp and ZIP SHA-256 are in the hand-off message.
- **No overwrite without consent:** tested with `--replace` only after the owner's instruction to reinstall the skill; the throwaway-directory refusal test above confirms overwrite protection works.
- **Not repeated:** live model-load tests through a free provider (v1 stall; provider issue, not the skill). Discovery is expected through OpenCode's normal skill scan of `D:\Apps\OpenCode\config\skills`; static validation + live install + manifest are the evidence here.

---

## 7. Git state

- Package folder is a git repo; baseline `2ff63a9` on `main`; all v2.0.0 work committed on branch `repair/v2.0.0` with local user `ITTown Repair <ittown-repair@local>`.
- **No GitHub push** (offline/local only). The runtime project is not a git repo; its changes are in place with the pre-repair backup kept at `D:\AI-Shorts\skill-build\.repair-backup-20261231\`.

---

## 8. Honest open items / not executed

1. **Permanent protagonist:** real lock still `awaiting_owner_references`, `owner_approved: false`; owner must supply identity + references and approve; `characters.py from-lock` untested until then.
2. **Full-mode five-style clips:** not run; only stills mode (real Studio stills) was executed. Per-style preview MP4 + QA is implemented.
3. **Sculta GLB → Roblox Studio import/rig/animation:** never tested; no upload made.
4. **Blockbench-authored prop:** Blockbench GUI not automated; no real `.bbmodel` → GLB export or Studio import was produced; script tested on a generic GLB probe.
5. **ASR fallback** for imported narration without word sidecar: never run end to end.
6. **Higher-resolution Studio capture:** unresolved; 1080×1920 finals upscale a narrow viewport crop.
7. **Model load tests for v2:** not repeated; v1 project-level load tests are the only positive model-load evidence. v2 was validated statically (frontmatter, required files, links, JSON, Python) and installed live with strict/manifest checks.
8. **Paid ForgeGUI, Roblox upload/publishing, GitHub push:** intentionally not done.
9. **Owner references for research:** not registered; only public-source research notes recorded.

---

## 9. Safety and compliance checks

- No secrets in the package (validator secret scan, 0 findings) or in reports.
- No files deleted from the user's project: superseded ep01 v1 outputs moved to `out/_v1_archive_20261231/`; replacement installs keep timestamped backups in the sibling `skills-backups` folder. The only deletion was the duplicate live backup skill folder `in-this-town-master-skill.backup-20261231-121711`, done on the owner's explicit instruction after the old installer placed it inside the scanned skills directory; v1 is still preserved by the backup ZIP and git baseline.
- New outputs kept on D: (temp test folders under `D:\temp\itt_skill_tests\` and `benchmarks\_integration_tmp\`); only pre-existing/system tools live under `C:\Users\Admin\AppData\Local\...`, and the 38 face PNGs were installed into Studio's own `content\textures\ittown_faces` as required for Studio to load them.
- Budget: no paid API calls were made; `websearch` HTTP 402 was bypassed with free `agent-reach web search`; no ForgeGUI credits spent.
