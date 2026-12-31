# CHARACTER PIPELINE — identity lock, Sculta build, GLB export, Roblox direction

Status date: 2026-12-31. Every claim is tagged **[V]** verified on this machine, **[I]** inference, **[A]** assumption/external convention, **[E]** open experiment.

---

## 1. Two different character tracks — never mix them

| Track | What it is | Status | Where it lives |
|---|---|---|---|
| **A. Episode cast (runtime R6)** | Cast spawned by `studio/cast.luau` from R6 presets with drawn face cards and procedural poses (`protagonist_m`, `protagonist_f`, `townsperson_coat`, `father`, `watcher`) plus v2.0.0 compiled creator profiles. This is what every rendered episode so far uses. | **Working** [V] | `studio/cast.luau`, `studio/cast_profiles.luau`, `assets/faces/` |
| **B. Permanent protagonist (identity-locked asset)** | The owner's signature series character. Needs owner references, explicit identity fields and owner approval before any model work. | **Blocked on purpose:** `status: awaiting_owner_references`, `approved: false`, `ready_for_model_work: false` [V] 2026-12-31 | `assets/protagonist/identity_lock.json`, `asset_manifest.json` |
| **C. Free 3D character route (Sculta)** | Research → spec → model in Sculta → GLB with six joint-pivoted parts → Roblox Studio import + rig. It is the *tool route* for track B or for any non-canon/episode 3D asset, not a replacement for identity approval. | Build/export/preview **verified**; Roblox import **not verified** [V]/[E] | `D:\Apps\sculta\bin\sculta.exe`, this package's `characters/` |

> The non-canon **doctor** example in `characters/` is a quality bar and syntax reference. It is **not** the permanent protagonist and must never be presented as such.

---

## 2. Protagonist identity lock — the rule

Source of truth: `assets/protagonist/identity_lock.json` (`schema: ittown.protagonist.identity_lock.v1`).

Current verified state (`python toolkit/protagonist.py status`, exit code 1 while incomplete):

```
status: awaiting_owner_references
approved: false
ready_for_model_work: false
missing_identity_fields:
  identity.display_name
  identity.body_proportions.rig_type
  identity.face.skin_tone
  identity.face.eyes.color
  identity.hair.style
  identity.hair.color
  identity.outfit.top
  identity.outfit.bottom
  identity.outfit.palette_hex
  reference_files
reference count: 0
components: identity=awaiting_owner,
  model / materials_textures / rig / animation = not_started,
  scene_lighting / camera_composition = template_only
```

The identity object also carries `role`, `age_read`, `gender_presentation`, `silhouette`, `body_proportions.{height_studs,build,head_shape}`, `face.{shape, eyes.{shape,lashes,brows}, nose, mouth, distinguishing_marks}`, `hair.{length,texture,notes}`, `outfit.{shoes,outerwear,accessories}`, `voice.{preferred_profile,pitch,rate,notes}`, `personality_read`, `do_not_change`, `allowed_variations`. All are `null` / empty in the template until the owner supplies them.

### Allowed flow

1. Owner supplies reference files and identity answers.
2. Fill `identity_lock.json` from those answers only. Record every reference in `reference_files`.
3. `python toolkit/protagonist.py validate` — lists missing fields and checks reference files/hashes. **[V]** command exists; validation semantics read from `toolkit/protagonist.py`.
4. `python toolkit/protagonist.py approve --owner "<owner>" --notes "<notes>" --confirm` — hashes references + lock, sets `approval.owner_approved: true`. Only the owner can authorise this step. **[V]** CLI.
5. Only then may `asset_manifest.json` components move off `not_started`.

### Forbidden

- Inventing or guessing any identity field (name, face, colours, outfit, voice) for the protagonist.
- Generating a "candidate protagonist" and presenting it as canon.
- Flipping `cast.protagonist_hero.locked` in `series/in_this_town/bible.json` or setting `preset` without owner approval. The bible explicitly warns against this.
- Binding a model, materials, rig or animation while `approval.owner_approved` is false — the manifest's binding rule says components bind only when approved.
- Baking scene lighting or camera framing into the identity asset: identity is immutable; lighting is per scene/style, camera is per shot station.

### Asset manifest split (`asset_manifest.json`)

| Component | Mutable? | Approval state today | Notes |
|---|---|---|---|
| `identity` | **No** | `awaiting_owner` | Points at `identity_lock.json`. |
| `model` | Yes | `not_started` | Tool, candidate files, approved file, format, Roblox import route, triangle budget. No model until lock approved. |
| `materials_textures` | Yes | `not_started` | Palette source is `identity.outfit.palette_hex`. |
| `rig` | Yes | `not_started` | Rig type, joint map, rest pose, scale; talk-driven poses only; R6 pose names reused/remapped. |
| `animation` | Yes | `not_started` | Pose/expression bindings; R6 lip-sync cadence is `talk_a/b/c`. |
| `scene_lighting` | Per scene/style | `template_only` | `bluehour`, `warm`, `daylight`, `sigma_night`, `danger`; one shadow key. |
| `camera_composition` | Per shot | `template_only` | Head-share targets: cu 0.32–0.55, mcu 0.22–0.38, medium 0.12–0.24, wide 0.03–0.12. |

For an **episode or test character** (not the protagonist), copy `templates/character-spec-template.json` and mark `role` / `approval` honestly. Never point that spec at the protagonist identity lock.

---

## 3. Character creation workflow (research → Sculta → GLB → Roblox direction)

### Step 1 — Research the look (free, no copying)

- Collect free public references (Roblox catalogue/wardrobe silhouettes, Creator Store previews, generic archetype notes). Record source URLs and what was learned in the spec's `provenance`.
- Do **not** copy another creator's mesh, clothing texture, face texture, image, script or full character design. Record original design decisions (shape language, palette, silhouette, role props).
- If a reference is a Roblox catalogue item, note its asset id for inspiration only; never re-upload or clone it.

### Step 2 — Write the build spec

Copy `templates/character-spec-template.json` to `projects/<name>/character_spec.json` (or a character work folder on D:). Fill role, name for non-canon/episode work, provenance, material palette, body proportions, pivots, triangle budget. Leave `owner_approved: false` and `roblox_import.status: "not_tested"` until actually approved/imported.

### Step 3 — Model in Sculta

Tool: `D:\Apps\sculta\bin\sculta.exe` (version **0.4.7**, pure-Rust headless 3D polyhedral modelling engine). MCP server `sculta-mcp.exe` is exposed to OpenCode as `sculta` (`eval`, `export`, `inspect`, `tx`). **[V] 2026-12-31**

Sculta facts verified by probe and by the doctor build:

| Item | Verified behaviour |
|---|---|
| Axes / units | Sculta scene: **+Z up, front = −Y**, units **metres**. Exported GLB is glTF **Y-up** `(x, z, −y)` with front **+Z**. |
| `box(w,d,h,at=(x,y,z))`, `cyl(r,h,segs=)`, `torus(r,tube,segs=,rings=)` | Primitives used in the doctor; sizes in metres. |
| `mat("key", (r,g,b), roughness=…, metallic=…)` | Works **only as a pipe step**; each `add()`-unioned part keeps its own material as a separate primitive. |
| `bevel(all, width, segs=n)` | Argument is `all`; do not pass an `edges` keyword. |
| `rot(x,y,z)` then `move(x,y,z)` | `rot` rotates **about the world origin**, so rotate first, then translate. |
| `add(other)` | Union keeping materials. `cut(other, at=…)` subtracts. |
| `_name = …` | Leading underscore hides helper expressions from `--scene` export. |
| `| pivot((x,y,z))` | Final pipe step on each exposed part; sets the GLB node translation to the joint pivot. |
| `out = [Head, Torso, ArmL, ArmR, LegL, LegR]` | Lists root parts for `--scene`. |
| `group()` alongside part names | Duplicated GLB node names in our trial → do **not** use it with named parts. |

Start from `characters/doctor.sculta` as the worked example. Build each part separately, union sub-parts, finish with the joint pivot.

### Step 4 — Preview and iterate

```powershell
& 'D:\Apps\sculta\bin\sculta.exe' render --scene -o doctor_front.png --view front --size 720 doctor.sculta
& 'D:\Apps\sculta\bin\sculta.exe' render --scene -o doctor_iso.png   --view iso   --size 720 doctor.sculta
```

Views: `quad|front|back|right|left|top|iso`; size in pixels. Look at the PNGs (all four sides for a new character) and verify silhouette, face readability at CU size, palette and that no helper geometry survived `--scene`. **[V]** doctor_front.png / doctor_iso.png reviewed.

### Step 5 — Export GLB and inspect it

```powershell
& 'D:\Apps\sculta\bin\sculta.exe' eval --scene --out doctor.glb doctor.sculta
python scripts/check_glb.py doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR
```

- `--scene` is required, otherwise only the last-modified part is exported.
- `check_glb.py` is a stdlib GLB inspector in this package: validates the 12-byte header + JSON chunk, lists node names, materials, per-node/primitive triangle counts, total triangles, file size and approximate world bounds (applying root translations). Exits non-zero if expectations fail.
- **Verified doctor export (2026-12-31):** 6 root mesh nodes `Head, Torso, ArmL, ArmR, LegL, LegR`; 13 materials; **4,914 triangles**; GLB **184,220 bytes**; evaluated in ~0.1–0.8 s; total height ≈ 2.07 m. Re-checked by `scripts/check_glb.py` at packaging time — see delivery report.
- Save the approved source `.sculta`, `.glb`, preview PNGs and a filled spec together. Record hashes in the spec/notes.

### Step 6 — Import into Roblox Studio — **[E] not verified**

No end-to-end import test succeeded on this machine: the 2026-12-31 launch attempt spawned `RobloxStudioBeta.exe`, but Studio MCP `list_roblox_studios` returned `[]` and the process exited before capture. Do not describe import or rigging as done.

Candidate routes, in order of simplicity:

1. **Manual File → Import 3D** in Studio (owner present, place backed up). Import the GLB; inspect Workspace for six parts, names, scale, orientation and materials.
2. **Studio MCP helpers** (`auto_setup_avatar`, `generate_mesh`) exist in the tool catalogue but were not executed. Treat as experimental.
3. **Open Cloud asset import** (FBX/glTF) would require Roblox credentials and an explicit owner decision; nothing is uploaded without consent.

Verification checklist after import **[E]**:

- [ ] Six parts exist with names `Head, Torso, ArmL, ArmR, LegL, LegR` (or documented rename).
- [ ] Scale is sensible in Roblox studs; **do not assume** a metres→studs factor until measured in the place. Record the factor used.
- [ ] Orientation: in Roblox the character faces the intended front axis (Sculta front −Y → GLB front +Z); fix with a single clean weld/rotation, not by re-modelling.
- [ ] Materials/colours survived; multi-primitive parts did not lose sub-meshes.
- [ ] Pivots are at neck / shoulders / hips — rotating each part moves it around the joint.
- [ ] No scripts or unexpected children came with the import; anchor/ownership rules respected.
- [ ] Render one test still before touching the series.

### Step 7 — Rig and animate (direction only — **[E]**)

- For an R6/R15 pipeline, map the six parts to Roblox rig joints (or keep as a custom anchored rig). Talk-driven poses only; no parkour.
- Reuse `cast.luau` pose names only after remapping to the imported rig; R6 procedural poses on `Motor6D.C0` do not automatically apply to an imported GLB rig.
- Lip-sync stays face-card/procedural (`talk_a/b/c` cadence) unless the custom rig defines its own.
- Verify one pose via Studio still capture before wiring into plans.

### Step 8 — Owner review and manifest update

- Show turnaround stills (front, 3/4, side, back) plus a close-up; compare against the identity lock / character spec line by line.
- Only after explicit owner approval: mark manifest components approved, record file paths + SHA256, and (for the protagonist only) update the lock approval state. Remaining unverified items (e.g. Roblox import) stay `not_tested` until tested.

---

## 4. Doctor example — what is in `characters/`

| File | Purpose |
|---|---|
| `doctor.sculta` | Source model: blocky Roblox-style doctor with head mirror band, coat, stethoscope, six joint-pivoted parts. Non-canon example. |
| `doctor.glb` | Exported example from Sculta 0.4.7 (6 nodes, 13 materials, 4,914 tris). |
| `doctor_front.png`, `doctor_iso.png` | 720 px Sculta preview renders. |

Re-export from the package root:

```powershell
& 'D:\Apps\sculta\bin\sculta.exe' eval --scene --out doctor.glb characters\doctor.sculta
python scripts\check_glb.py doctor.glb --expect-nodes Head,Torso,ArmL,ArmR,LegL,LegR
```

Runtime cost: eval under a second on this laptop; rendering previews is similarly quick. No GPU or paid credits are required.

---

## 5. Character pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Error: `mat` not recognised as a function | Used `mat(...)` standalone instead of a pipe step | `box(...) | bevel(...) | mat("skin", rgb, roughness=…)` |
| Rotation throws part across the scene | `rot` is about the world origin | Rotate before `move`, or compute intended centre after rotation |
| `bevel(... edges ...)` error | Wrong argument | `bevel(all, width, segs=n)` |
| Only one part in GLB | Forgot `--scene` | `eval --scene --out …` |
| Duplicate node names in GLB | `group()` combined with named parts | Remove `group()`; use `pivot(...)` and `out = [...]` |
| Pivots appear at origin / model centre | Missing final `| pivot((x,y,z))` | Add pivot as last pipe step; expect joint coordinates |
| Helper geometry exported | Named without leading underscore | Rename helper `_name` or don't include in `out` |
| GLB imports lying down / mirrored | Axis convention not handled in Studio | Check Sculta −Y front → GLB +Z front; rotate as one unit after import |
| Scale wrong in Roblox | Unverified metres→studs conversion | Measure in Studio and record conversion; do not bake blindly |
| Imported mesh unriggable | Parts separate, no joints/welds | Weld/rig in Studio after import (unverified route) |
| Character looks like an existing creator's asset | Reference copied too literally | Redesign silhouette/palette; record provenance; never copy assets |

---

## 6. What is verified vs still open

- **[V]** Sculta CLI 0.4.7 and MCP reachable; eval/render/inspect commands; axis probe; doctor build (6 nodes, 13 materials, 4,914 tris, 184,220 bytes, ~2.07 m, under 1 s eval); preview renders; `scripts/check_glb.py` on the doctor GLB.
- **[V]** Protagonist lock exists and is closed (`awaiting_owner_references`, `approved: false`, 10 missing identity fields listed).
- **[E]** GLB → Roblox Studio import, scale, material fidelity, rigging, animation.
- **[E]** Any automated Studio-MCP character import (`auto_setup_avatar` / `generate_mesh`); any Open Cloud upload.
- **[A]** A finished episode cast using Sculta characters; all existing renders use runtime R6 presets.

---

## 7. v2.0.0 update — working tooling around this pipeline

The v1 pain points (hard-coded `cast.luau` presets, manual identity entry, no GLB gate, no research workflow, no Blockbench boundary) now have concrete tooling. Read this section together with `STATUS.md`.

| Need | Tool / doc | Verified state |
|---|---|---|
| See what the owner still has to supply; record owner-provided fields/references without inventing anything; check readiness; **never approve** | `scripts/onboard_protagonist.py` (`status`, `set`, `add-reference`, `request-approval`) + `PROTAGONIST-ONBOARDING.md` | Tested on a temp copy of the lock; real lock untouched (`awaiting_owner_references`) |
| Runtime character profiles independent of built-in presets | `characters/profiles/<id>.json` (`ittown.character_profile.v1`), `templates/character-profile-template.json`, `toolkit/characters.py list/new/from-lock/validate/compile/verify` | `mira_test` fixture validated, compiled to `studio/cast_profiles.luau`, live-verified in Studio (`presets=6`) |
| Derive the canon profile once the owner approves | `toolkit/characters.py from-lock --id protagonist` | Implemented; **untested** until approval |
| Build a 6-part R6 GLB from a profile locally with Sculta | `scripts/sculta_character.py generate/build` → `.sculta` + `.glb` + `quad/front/iso` previews | Fixture build 3,066 tris / 127,152 bytes, previews 3/3; shipped doctor 4,914 tris / 184,220 bytes |
| Gate a character GLB/profile before calling it done | `scripts/validate_character.py` (profile schema, GLB readable/glTF2, six R6 parts with meshes, budgets, height, pivots); rules in `CHARACTER-VALIDATION.md` | doctor 11/11 PASS; fixture 12/12 PASS; bad profile and non-GLB rejected (rc 2) |
| Research look/proportions from public sources with provenance | Agent-Reach (`web search` via exa, `youtube search`); log in `AGENT-REACH-WORKFLOW.md` | Two channels verified; 5 real sources logged; nothing downloaded/copied; no owner references registered yet |
| Author props and set pieces | **Blockbench 5.2.4 only — never characters.** `scripts/blockbench_prop.py new/validate/register/list/instructions` + `BLOCKBENCH-WORKFLOW.md` | Tool installed + SHA-256 verified; script tested on a generic GLB probe; a real Blockbench export and Studio import are **not done** |
| Prove the runtime sees a profile correctly | `python toolkit/characters.py verify` (live Studio: torso colour, hair, accent collar, face card, R6 rig, scale; spawns then destroys temp folder) | `mira_test`: `torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6` |

**Still unverified (do not claim):** Sculta GLB → Roblox Studio import/scale/materials/rigging/animation; a canonical protagonist built from an approved lock; any real Blockbench-authored prop inside Studio. The shipped `characters/doctor.*` remains a **non-canon example**, not the permanent protagonist.
