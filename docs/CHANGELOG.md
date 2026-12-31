# CHANGELOG

All dates are local (2026-12-31 unless stated). Evidence tags: **[V]** verified on this machine, **[E]** open, **[A]** assumption. The `1.0.0` entry below is **historical**; where it says ep01 FAIL 18/20 or Studio wiring WARN, those items were fixed in `2.0.0` (see `EP01-QA-REPORT.md`, `REPAIR-BASELINE.md`, `STATUS.md`).

## 2.0.0 — 2026-12-31 — repair, runtime hardening, owner onboarding, character/prop tooling and evidence

### Runtime project changes (not only docs)

- **Studio wiring:** `toolkit/config.json` rewired to installed build `version-0f7d2691d8c34f57`; live Studio connected to `InThisTown.rbxlx`.
- **Face pack:** `toolkit/faces.py` repaired to verify 38 PNGs (19 expressions × m/f) across local `assets/faces`, Studio `content/textures/ittown_faces` and `studio/cast.luau`; 38/38 installed and checked. **[V]**
- **Studio compatibility:** `studio/light.luau` +2 moods (`daylight`, `sigma_night`, list API) = 9; `studio/town.luau` +5 builders (`bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe`, list API) = 9. Live smoke test all places/moods. **[V]**
- **Capabilities + lint:** new `studio/capabilities.json`; new `toolkit/plan_lint.py`; `story_plan.resolve_plan()` lints before rendering; `pipeline.py doctor` live cross-check (`capabilities_match`). **[V]**
- **ep01 repair:** malformed anchors fixed to `their#1-0.10`; `style: horror`; shots s01/s02 re-rendered; re-finalised with phone copy; stale v1 outputs moved to `out/_v1_archive_20261231/`. **Final QA PASS 20/20**, first cut 1.467 s, phone copy 2,110,747 bytes. **[V]**
- **Character profiles:** `studio/cast.luau` gains `PROFILE_FIELDS`, `Cast.registerProfile`, `Cast.listPresets`; new `toolkit/characters.py` (`list/new/from-lock/validate/compile/verify`); non-canon `characters/profiles/mira_test.json`; generated `studio/cast_profiles.luau`. Live verify `torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`. **[V]**
- **Validation/benchmark harnesses:** `toolkit/style_validation.py` (stills + full modes), `toolkit/benchmark.py` (real CPU/disk/FFmpeg/Pillow/Studio-capture measurements). **[V]** stills mode all 5 styles; benchmark numbers recorded.
- **`characters.py from-lock`** implemented; untested until the owner approves a real lock (`IMPLEMENTED BUT UNTESTED`).

### Skill package additions

- **Scripts (7 new):** `ittown_env.py` (portable project/tool path resolution), `sculta_character.py` (profile → Sculta source → eval GLB + previews + validation), `validate_character.py` (stdlib GLB/profile gate), `onboard_protagonist.py` (owner-driven lock helper; never invents/approves), `blockbench_prop.py` (props/sets spec/validate/register/list), `benchmark.py` (portable wrapper), `integration_test.py` (16-step test).
- **Template:** `templates/character-profile-template.json` (`ittown.character_profile.v1`, `canon: false`).
- **Docs (14 new):** `STATUS.md`, `REPAIR-BASELINE.md`, `DEPENDENCY-INSTALLATION-REPORT.md`, `AGENT-REACH-WORKFLOW.md`, `PROTAGONIST-ONBOARDING.md`, `SCULTA-WORKFLOW.md`, `CHARACTER-VALIDATION.md`, `BLOCKBENCH-WORKFLOW.md`, `ROBLOX-COMPATIBILITY.md`, `FIVE-STYLE-VALIDATION.md`, `EP01-QA-REPORT.md`, `HARDWARE-BENCHMARK.md`, `PORTABLE-INSTALLATION.md`, `FINAL-ENGINEERING-REPORT.md`.
- **Updated:** `SKILL.md` (v2.0.0, status-led), `README.md`, `doctor.py` (19 required toolkit modules; capabilities/profile/blockbench checks; 24 PASS), `validate_skill.py` (new required-file contract), and addenda on the original docs.
- **Installer hardening (v2.0.0 fix):** `install_skill.py` now stages the copy and stores `--replace` backups in the sibling `<skills-dir>-backups` folder, outside the scanned skills directory. Reason: the v1 behaviour (backup inside `skills\`) made OpenCode discover the backup as a duplicate skill during the first live v2 reinstall; that backup folder was removed on the owner's instruction and the installer was fixed so it cannot recur. The scanned skills dir now contains only the new skill after a replace.

### Tools installed / verified this session

- **Sculta 0.4.7** at `D:\Apps\sculta\bin\sculta.exe`: fixture build 3,066 tris / 127,152 bytes, 3 previews, validation PASS 12/12. **[V]**
- **Blockbench 5.2.4 portable** at `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe`: 105,336,904 bytes, SHA-256 match; GUI not automated, no real prop export yet. **[V]** install/hash; **[E]** real export.
- **Agent-Reach 1.6.1:** `web search` (exa) + `youtube search` verified; real research log in `AGENT-REACH-WORKFLOW.md`; no owner references registered yet. **[V]**

### Measured evidence

- **Benchmark (`benchmarks/benchmark_latest.json`, 2026-12-31T12:01:03):** CPU 1,565,049 iter/s; disk write 76.2 MB/s / read 540.0 MB/s; FFmpeg 1080×1920 22.74 fps, 540×960 70.28 fps; Pillow overlay 26.62 fps; Studio capture 0.965 fps (140 frames / 145.0 s, 2 real jobs). **[V]**
- **Five-style stills:** 5/5 styles: voice, plan, plan lint, captions, audio and 3 real Studio stills each = 15 stills from final runs. Sigma passed on retry after a transient `speech.platform.bing.com` DNS failure. Full clip render + QA per style not run. **[V]** stills / **[E]** full.
- **Integration test:** 16 steps recorded in `FINAL-ENGINEERING-REPORT.md`. **[V]**
- **Dependency and install records:** `DEPENDENCY-INSTALLATION-REPORT.md`, `FINAL-ENGINEERING-REPORT.md`; final ZIP SHA-256 kept beside the archive.

### Still open / intentionally not done

- Permanent protagonist approval (owner action) and `characters.py from-lock` test.
- Full-mode five-style clips + QA.
- Sculta GLB → Roblox Studio import/rig/animation.
- Real Blockbench-authored `.bbmodel` → GLB export/import.
- Imported-narration ASR fallback end to end; higher-resolution Studio capture.
- No paid ForgeGUI calls, no Roblox uploads/publishing, no GitHub push.

## 1.0.0 — 2026-12-31 — first packaged release

### Added

- `SKILL.md` — master instructions: purpose, activation, routes, story rules, voice-first pipeline, style profiles, architecture, rendering/assembly, QA, audio/FFmpeg, hardware constraints, Sculta character route, protagonist identity lock, licensing rules, known limitations.
- `README.md` — package overview, layout, quick start, status at a glance.
- `docs/` — `RESEARCH.md`, `ARCHITECTURE.md`, `CHARACTER-PIPELINE.md`, `STYLE-PROFILES.md`, `QA-GUIDE.md`, `INSTALLATION.md`, `COMPATIBILITY.md`, `CHANGELOG.md`, `REFERENCES.md`.
- `templates/` — `style-profile-template.json` (full profile shape based on `style/horror.json`), `character-spec-template.json` (identity-safe build spec), `qa-checklist.md`.
- `scripts/` — `validate_skill.py` (stdlib frontmatter/files/JSON/Python/links/secret validator), `install_skill.py` (safe installer, refuses overwrite, backup on `--replace`, manifest check), `doctor.py` (read-only project/tool preflight), `check_glb.py` (stdlib GLB inspector).
- `characters/` — non-canon `doctor.sculta` example, exported `doctor.glb` (6 nodes, 13 materials, 4,914 triangles, 184,220 bytes), `doctor_front.png`, `doctor_iso.png`.

### Consolidated from existing project work

- Verified toolkit/CLI facts: pipeline subcommands, `style.py`, `protagonist.py status` (lock closed: `awaiting_owner_references`, `approved: false`), `series.py`.
- Five style profiles captured verbatim into `STYLE-PROFILES.md` and summarised in `SKILL.md`.
- QA evidence: `test_two_sentence` final PASS (−15.95 LUFS, TP −4.39 dBTP, 12 chunks/32 words, 7.40 s); legacy `ep01_my_family_are_spies` final re-run against current `horror` profile → **FAIL 18/20** (first cut 1.867 s > 1.5 s; `phone_540x960.mp4` missing; −16.21 LUFS, TP −4.18 dBTP, 11/11 cuts matched, 33 chunks/64 words exact).
- Fresh checks during packaging (2026-12-31):
  - all five profiles load; style-aware caption chunks on the 64-word ep01 script: horror 33, sad 32, rant 64, sigma 64, series 32, all passing exact-coverage sync; **[V]**
  - all five procedural music beds synthesised for 4 s: each 384,044-byte WAV, 2.1 s total; **[V]**
  - Sculta doctor GLB re-inspected by `scripts/check_glb.py`: glTF 2.0, chunks JSON+BIN, 6 nodes / 6 meshes / 24 primitives / 4,914 triangles / 13 materials, pivots at neck (1.50 m), shoulders (1.44 m), hips (0.73 m), bounds ≈ 1.29 × 2.0675 × 0.5905 m; **[V]**
  - `doctor.py` preflight: 15/15 toolkit modules, 5/5 profiles, FFmpeg/FFprobe and Sculta present, D: free space ~272.7 GB; WARN: `toolkit/config.json` points at `version-f4c79f07a7ec40d0` while the newest `RobloxStudioBeta.exe` is in `version-0f7d2691d8c34f57`; no `ittown_faces` face-pack PNGs found in either Studio folder (rerun `faces.py` after fixing config); **[V]**

### Packaging and installation verification (2026-12-31)

Full command transcript is in `docs/INSTALLATION.md` §7. The final archive SHA-256 and the installed manifest digest are kept **beside** the ZIP (`IN-THIS-TOWN-MASTER-SKILL.zip.sha256`) and in the hand-off report, because embedding a hash inside the archive would change the hash.

- `scripts/validate_skill.py` on the portable folder: **PASS** (1 expected WARN: uppercase `IN-THIS-TOWN-MASTER-SKILL` folder vs lowercase skill name; 22 files, 2 JSON, 4 Python, 8 relative Markdown links, 19 text files secret-scanned, 0 secrets). **[V]**
- `scripts/validate_skill.py --strict-dir` on the lowercase installed copy: **PASS**. **[V]**
- Upstream `skills-ref` validator (via `uv run --no-project --with click --with strictyaml`): **PASS**, `errors: []`, on the lowercase installed copy; **FAIL** on the uppercase portable folder with only `Directory name 'IN-THIS-TOWN-MASTER-SKILL' must match skill name 'in-this-town-master-skill'` (expected, confirms the case rule). **[V]**
- Installer tests in temporary D: directories: first install **OK**; second run **REFUSED** (exit 2, no files changed); `--replace` **OK** with the previous copy kept as `in-this-town-master-skill.backup-20261231-092032`; each installed copy passed `--strict-dir` and matched the source manifest. **[V]**
- OpenCode project-level load tests (`D:\temp\itt-project-test\.opencode\skills`, `openrouter/recursive/flint-v1.1:free`): explicit "load the skill" prompt → `skill` call `{"id":"in-this-town-master-skill"}` completed with `<skill_content…>` in 18.6 s and an answer followed; natural IN THIS TOWN horror prompt (skill not named) → the model auto-invoked the skill in 35.4 s, call completed with `<skill_content…>` (the small free model's answer was only "Skill loaded. Now let me locate the project root…"). **[V]**
- Live global install at `D:\Apps\OpenCode\config\skills\in-this-town-master-skill` (target absent beforehand): **OK**, strict validator PASS, manifest matched source. `GET /api/skill` went 98 → 99 entries; entry `id`/`name` `in-this-town-master-skill`, `autoinvoke: null`, 25,241-char content containing `# IN THIS TOWN`, and the skill appeared in the running session's available-skills list. No pre-existing skill folder was modified. **[V]**
- Live global CLI load via the free model from an empty cwd stalled before any model output on 3 attempts (80 s, 80 s, 100 s `--standalone`) and on a control prompt "Reply with OK" (70 s): only `step_start` events arrived. Treated as a provider stall, not a skill failure; the positive load evidence is the project-level test above. **[V]** observation / **[E]** global CLI load via that provider.
- ZIP `IN-THIS-TOWN-MASTER-SKILL.zip`: single top folder `IN-THIS-TOWN-MASTER-SKILL/`, 22 files, `ZipFile.testzip()` clean. Extracted to a fresh temp folder under `D:\temp`: portable validator **PASS** (case WARN), fresh temp skills-dir install **OK** (strict PASS, manifest equal to live install), second install **REFUSED** (exit 2), extracted `doctor.py` / `check_glb.py` re-run. A repeat `opencode run` load test from the extracted copy could not run: the OpenRouter free daily quota (HTTP 429 `free-models-per-day`) and the OpenCode free tier (`provider.free-limit`, `retryAfterMs` 3,808,000) were both exhausted; the positive project-level load tests above used byte-identical `SKILL.md` content. Exact archive size/SHA-256 are in the companion `IN-THIS-TOWN-MASTER-SKILL.zip.sha256` and the hand-off report. **[V]** archive/install; **[E]** repeat model load on the extracted copy (quota).

### Open experiments (not claimed done)

- **[E]** Sculta GLB → Roblox Studio import, scale/orientation/material check, rigging and animation. Studio MCP returned no studios during the 2026-12-31 launch attempt; the Studio process exited. Manual `File → Import 3D` is the first candidate route.
- **[E]** Auto-invocation in normal day-to-day OpenCode sessions (live global install, other models). Only the temp project-level tests with one free model are positive evidence; the live global CLI test stalled at the provider even on a control prompt. See `docs/RESEARCH.md` E7.
- **[E]** End-to-end rendered episodes for `sad`, `rant`, `sigma`, `series` (only profile load, caption chunking and music synthesis verified).
- **[E]** Imported narration without a word sidecar (faster-whisper ASR fallback) never run end-to-end.
- **[E]** Higher-resolution Studio capture (current small viewport gives a narrow 9:16 crop, so 1080×1920 finals are soft).
- **[E]** Studio config wiring update (`mcp_exe` / `content_version` → current `RobloxStudioBeta.exe` folder) and `faces.py` reinstall — detected as WARN by `doctor.py`, not changed by this package.
- **[A]** Loading in Claude Code, Codex or other Agent Skills clients — format-compatible by spec, untested.

### Known gaps intentionally left visible

- `style/sad.json`, `rant.json`, `sigma.json` reference `docs/STORY_TEMPLATE.md` as `beat_template`; project docs do not ship a file with that exact name (the live guide is `docs/STORY_BIBLE.md`). Not edited by this package.
- The legacy ep01 QA failures are recorded truthfully; the package does not fix the episode or loosen thresholds.
- `doctor.py`'s face-pack check found no installed PNGs in either candidate Studio version folder; treated as a real WARN to resolve before rendering.

### Not included / not changed

- No project files under `D:\AI-Shorts\In THis town` were modified by packaging.
- No third-party code, text, binaries, models, audio, images or fonts are bundled.
- No paid ForgeGUI calls; no Roblox uploads or publishing.
