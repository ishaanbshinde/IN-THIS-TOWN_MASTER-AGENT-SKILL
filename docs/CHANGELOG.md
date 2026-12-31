# CHANGELOG

All dates are local (2026-12-31 unless stated). Evidence tags: **[V]** verified on this machine, **[E]** open, **[A]** assumption.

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
