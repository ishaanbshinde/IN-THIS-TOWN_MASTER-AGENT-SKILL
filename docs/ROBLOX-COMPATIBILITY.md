# ROBLOX COMPATIBILITY — what the Studio side supports and how it was verified

Date: 2026-12-31. This page documents the Studio-side fixes made during the v2.0.0 repair and how to re-verify them. It does **not** claim anything about Roblox uploads (none were made) or about importing Sculta GLBs into Studio (unverified).

---

## 1. Studio build wiring

| Item | Value |
|---|---|
| Installed build | `version-0f7d2691d8c34f57` |
| `toolkit/config.json` | `studio.mcp_exe` → `C:\Users\Admin\AppData\Local\Roblox\Versions\version-0f7d2691d8c34f57\StudioMCP.exe`; `studio.content_version` → same |
| Live place used for tests | `InThisTown.rbxlx` (studio id `0f12682a-f29c-47e0-ba7b-7d98d9899d96`) |
| Face pack link | `studio.facepack_link` = `ittown_faces` → `…\version-0f7d2691d8c34f57\content\textures\ittown_faces` (38 PNGs) |

Re-verify:

```powershell
python toolkit\studio_mcp.py check
python toolkit\pipeline.py doctor          # expects studio_connected: true, capabilities_match: true
python "D:\AI-Shorts\skill-build\IN-THIS-TOWN-MASTER-SKILL\scripts\doctor.py"
```

Studio must be open and visible for renders; `render.py` foregrounds it (`ensure_studio_visible`). A stale `InThisTown.rbxlx.lock` only blocks reopening when Studio is not running.

---

## 2. Studio modules changed (and why)

| File | Change | Verified by |
|---|---|---|
| `studio/light.luau` | Added moods `daylight` and `sigma_night`; added `Light.list()` / `Light.MOODS`; unknown mood error now lists valid moods. | Live smoke test: all 9 moods apply; invalid mood errors with list. Doctor `studio_moods` = 9 names. |
| `studio/town.luau` | Added builders `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe` (5 new, 9 total); added `Town.PLACES` / `Town.places()`; unknown place error lists valid places. | Live smoke test: all 9 builders build (parts + anchor folder populated); smoke script created and destroyed `ITTown_AnchorProbe`. |
| `studio/cast.luau` | Added `PROFILE_FIELDS`, `Cast.registerProfile(name, spec)` (validates gender m/f, hairStyle none/short/long, colours 0–255 as triplets, scale 0.75–1.25; merges into `PRESETS`), `Cast.listPresets()`, profile-aware `scale`/hair. | `toolkit/characters.py verify` in live Studio: `mira_test=ok torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`. |
| `studio/capabilities.json` (new) | Static registry: 9 places, 9 moods, 5 built-in cast presets, 19 expressions. | Doctor live cross-check `capabilities_match: true`; `plan_lint.py`. |

Full place list: `quiet_street`, `porch_hall`, `family_dining`, `secret_room`, `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe`.
Full mood list: `bluehour`, `cold`, `danger`, `day`, `daylight`, `golden`, `night`, `sigma_night`, `warm`.
Built-in cast presets: `protagonist_m`, `protagonist_f`, `townsperson_coat`, `father`, `watcher` (+ compiled profiles).
Expressions (19): neutral, happy, sad, angry, scared, surprised, smirk, cry, shock, suspicious, determined, nervous, relieved, disgust, awe, sleepy, blink, smile, pain.

All R6 cinematic behaviour that worked before (camera stations, poses, captions, faces) was kept; the changes are additive and covered by the ep01 re-render (20/20 QA) and the five-style stills.

---

## 3. Toolkit-side Studio changes

| File | Change |
|---|---|
| `toolkit/faces.py` | Single reliable verification: local `assets/faces`, installed Studio `content/textures/ittown_faces`, and `studio/cast.luau` expression list; `--check` exits non-zero on any mismatch. Output: 38/38 local, 38/38 Studio, `missing_*: []`. |
| `toolkit/plan_lint.py` (new) | `lint_plan_support(plan, caps)` + CLI; validates `places[]` names/moods, shot-level `place`/`mood` when present, stations, `moodOverrides`. Exit 0/2. |
| `toolkit/story_plan.py` | `resolve_plan()` calls capability lint and raises `ValueError` listing unsupported places/moods (warns if lint import unavailable). |
| `toolkit/pipeline.py` | `doctor`: `faces_local`, `faces_studio`, `faces_ok`; live cross-check of places/moods against `capabilities.json` → `studio_places`, `studio_moods`, `capabilities_match` (sets `ok: false` on mismatch). |
| `toolkit/characters.py` (new) | Creator-defined profiles → compiled `studio/cast_profiles.luau` → Studio spawn verification. See `SCULTA-WORKFLOW.md`. |
| `toolkit/style_validation.py` (new) | Five-style harness (stills + full modes). See `FIVE-STYLE-VALIDATION.md`. |
| `toolkit/benchmark.py` (new) | Real hardware benchmarks incl. Studio capture samples from `logs/runlog.jsonl`. See `HARDWARE-BENCHMARK.md`. |

---

## 4. Studio smoke-test record

Run on 2026-12-31 against live Studio (via `toolkit/studio_mcp.py` session, `load_luau_modules`):

- 9/9 places built: every builder returned anchors (e.g. `quiet_street`: `curb_start`, `lamp_post`, `notice_board`, `alley_mouth`, `alley_deep`, `doorstep`, `crosswalk`, `street_far`, `south_curb`, `walker_a_start`, `walker_a_end`; `bedroom`, `school_corridor`, `forest_road`, `rooftop`, `cafe` returned their own anchors).
- Moods `daylight`, `sigma_night`, `bluehour` applied; an invalid mood name returned the valid-mood list.
- `characters.py verify` spawned `mira_test` with a face card (`ITTown_FaceCard`), hair, accent collar, R6 rig and scale 1.00; test folder removed afterwards.
- 15 real Studio stills from the final runs (3 per style) were rendered across the 5 style test projects (17 JPEGs on disk incl. 2 earlier horror leftovers; see `FIVE-STYLE-VALIDATION.md`).

---

## 5. Limits (honest)

- The OpenCode `Roblox_Studio` MCP namespace reported no studios in this environment; all Studio work used the project's own `toolkit/studio_mcp.py` connection. That is a harness quirk, not a Studio limitation.
- No Roblox upload, publishing, asset moderation or in-experience test was done.
- Sculta GLB → Studio import/rig/animation is **not verified**.
- Studio capture speed on this laptop is ~1 fps at 1096×429 viewport (see `HARDWARE-BENCHMARK.md`); render time is the bottleneck, not QA.
