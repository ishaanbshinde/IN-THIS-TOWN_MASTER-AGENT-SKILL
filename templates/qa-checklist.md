# QA sign-off checklist — IN THIS TOWN episode

Copy this file into `projects/<name>/qa_checklist.md` and fill it in. Never tick a box without evidence (command output, report line or image inspected).

- **Project:** `projects/__________`
- **Style profile:** `horror / sad / rant / sigma / series / other: ______`
- **Mode:** preview / final
- **Video checked:** `out/__________.mp4`
- **QA report:** `out/qa_report_____.md` + `.json` (report style: ______, result: PASS / FAIL)
- **Date / reviewer:** `__________`

---

## 1. Before rendering (cheap gates)

- [ ] `python toolkit/pipeline.py doctor` run; blocking FAIL items resolved.
- [ ] Studio is visible, working place `InThisTown.rbxlx` is open (not an AutoRecovery copy); `toolkit/config.json` `studio.mcp_exe` / `content_version` match the current `Versions/version-*` folder; `faces.py` rerun after any Studio update.
- [ ] `python toolkit/style.py --show <profile>` prints merged JSON; profile matches the intended tone.
- [ ] `python toolkit/pipeline.py plan projects/<name>` rerun; `plan_resolved.json` regenerated; no unexplained errors/warnings.
- [ ] `plan --gate` run if Studio is connected (composition + reverse-seek determinism).
- [ ] Stills reviewed (`pipeline.py stills --times …`): faces loaded, framing 9:16, lighting readable, no debug geometry.
- [ ] Story check: opens with "IN THIS TOWN…" + impossible rule; rule blocks a concrete want; escalation from the rule; clue planted; original plot; no copyrighted characters/music/brand text.
- [ ] Captions: `pipeline.py captions` rerun; chunks ≤ profile max words; highlight/stress words land on spoken stress.
- [ ] Audio: `pipeline.py audio` rerun; voice dominant, music bed present, SFX on intended visual beats, loudness target from profile.

## 2. Preview review (show before final)

- [ ] Preview encoded at 540×960, 9:16, 30 fps.
- [ ] Viewed full preview start to finish with sound.
- [ ] Hook lands inside `hook_window_s`; first cut visually happens by profile `first_cut_max_s`.
- [ ] Contact sheets opened: `qa_contact_sheet_preview.jpg`, `qa_shots_preview.jpg`, `qa_hook_preview.jpg`.
- [ ] Captions readable at phone size, not hidden behind UI zones or cut off.
- [ ] No flash/black frame problems beyond profile limits; no zoom/framing glitches.
- [ ] No third-party unlicensed asset, music, text or image introduced.
- [ ] Protagonist identity rule respected (no invented permanent protagonist; identity lock still closed unless owner approved it).
- [ ] **Owner approved the preview** — notes: `______________________________`

## 3. Final QA evidence (fill from `qa_report_final.md` / `.json`)

| Check | Measured / evidence | Pass? |
|---|---|---|
| 20 checks from `qa.py --mode final` | `____ / 20 PASS`; failures: `__________________` | PASS / FAIL |
| H.264 + AAC, 1080×1920, 30 fps, yuv420p | | |
| Loudness vs profile target (±2.0 LU) | measured `____ LUFS`, target `____` | |
| True peak (`≤ tp_max + 0.5` dBTP) | measured `____ dBTP`, ceiling `____` | |
| First cut vs profile limit | measured `____ s`, max `____ s` | |
| Median shot vs profile range | measured `____ s`, range `____–____ s` | |
| Saturation vs profile range | measured `____`, range `____–____` | |
| Unplanned flashes / black ratio | flashes `____`, black ratio `____`, max `____` | |
| Voice-to-bed ratio (≥ 10 dB default) | measured `____ dB` | |
| Captions (chunks/words, exact coverage, overlaps) | `____` chunks, `____` words, coverage `____`, overlaps `____` | |
| Phone copy exists, ≤ 30 MB | size `______ MB` | |
| Final contact sheets reviewed | `qa_contact_sheet_final.jpg`, `qa_shots_final.jpg`, `qa_hook_final.jpg` | |

- [ ] Any FAIL check is explained here and explicitly accepted by the owner (otherwise result is NOT done):
  `______________________________________________________________________`

## 4. Release decision

- [ ] **DONE** — all checks pass, owner approved preview and final, contact sheets reviewed.
- [ ] **DONE WITH ACCEPTED EXCEPTIONS** — owner accepted: `________________________________`
- [ ] **NOT DONE** — blocking items: `______________________________________________`

**Owner sign-off (name / date):** `____________________________`

**Files delivered (paths on D:):** `________________________________________________`

---

## Character asset addendum (only when a character was changed or created)

- [ ] Character spec (`templates/character-spec-template.json` shape) filled; provenance recorded; no copied third-party asset.
- [ ] Sculta source `.sculta` + `.glb` + previews (front/iso) saved on D:.
- [ ] `python scripts/check_glb.py <file>.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR` PASS; 6 nodes, joint pivots, triangle budget respected.
- [ ] Roblox import/scale/orientation/materials/rig tested? → **not yet [E]** unless explicitly checked in Studio and recorded here: `______________________`
- [ ] If protagonist: identity lock approved by owner via `protagonist.py approve … --confirm` before any binding; otherwise role is episode cast / non-canon.
