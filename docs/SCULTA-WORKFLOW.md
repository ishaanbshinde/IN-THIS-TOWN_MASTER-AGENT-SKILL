# SCULTA WORKFLOW — free local character builds from a creator profile

Sculta (`D:\Apps\sculta\bin\sculta.exe`, version 0.4.7) is the project's free, offline 3D character route. It replaces the paid ForgeGUI dependency for character generation: no account, no credits, no upload.

**Scope rule:** Sculta builds **characters** (six R6-style parts). Blockbench is for **props and sets** only (`BLOCKBENCH-WORKFLOW.md`). The permanent protagonist's identity must come from an owner-approved lock (`PROTAGONIST-ONBOARDING.md`); everything here can be exercised with non-canon profiles in the meantime.

---

## 1. What was verified on this machine

| Check | Command | Result |
|---|---|---|
| Version | `sculta --version` | `sculta 0.4.7` |
| Render + export of the shipped example | `sculta eval --scene --out doctor.glb --render doctor_quad.png --size 512 --json characters/doctor.sculta` | OK; GLB exported |
| OBJ / STL export | `sculta` export options | OK (written to `D:\temp\sculta_test\`) |
| GLB inspection | `sculta inspect --json …` | OK (reports parts, watertightness, invariants) |
| Shipped example statistics | `python scripts/check_glb.py characters/doctor.glb --json` | 6 nodes, 13 materials, **4,914 triangles**, **184,220 bytes**, bounds size `[1.29, 2.0675, 0.5905]` m |
| Shipped example lint | `sculta lint characters/doctor.sculta` | runs; reports warnings only (see §5) — not an error |

The shipped non-canon example is `characters/doctor.sculta` (+ `doctor.glb`, `doctor_front.png`, `doctor_iso.png`).

---

## 2. Character profile schema (`ittown.character_profile.v1`)

One JSON file per character, stored at `<project>/characters/profiles/<id>.json`. Template: [`templates/character-profile-template.json`](../templates/character-profile-template.json).

| Field | Rule |
|---|---|
| `schema` | `"ittown.character_profile.v1"` |
| `id` | `^[a-z][a-z0-9_]{2,30}$`, must not collide with built-in presets (`protagonist_m`, `protagonist_f`, `townsperson_coat`, `watcher`, `father`) |
| `display_name` | non-empty string |
| `status`, `notes`, `created_at` | free text for provenance |
| `canon` | `false` for episode/test characters. `true` only when `id == "protagonist"` **and** `assets/protagonist/identity_lock.json` has `approval.owner_approved: true` |
| `rig` | `"r6"` (the Studio bridge builds R6 models) |
| `gender` | `"m"` or `"f"` (selects the face-card variant and body preset) |
| `skin`, `torso`, `arms`, `legs`, `shoes`, `hairColor` | `[r, g, b]` integers 0–255 |
| `accent` (optional) | `[r, g, b]` — collar/cuffs/emblem colour |
| `hairStyle` | `"none"`, `"short"`, `"long"` |
| `scale` | number `0.75 … 1.25` (multiplies all dimensions and pivots consistently) |
| `sculta`, `glb` (optional) | project-relative or absolute paths checked by the validator |

Two ways to create a profile:
- by hand / template;
- from the owner-approved lock: `python toolkit\characters.py from-lock --id protagonist` (**IMPLEMENTED BUT UNTESTED** until a real lock is approved; the command refuses an unapproved lock and never invents missing fields).

---

## 3. Building a character with `scripts/sculta_character.py`

```powershell
# 1. Write <id>.sculta into an output directory (no Sculta call)
python scripts\sculta_character.py generate --profile D:\path\profile.json --out-dir D:\path\build

# 2. Generate + run Sculta eval (GLB) + render quad/front/iso previews + validate with validate_character.py
python scripts\sculta_character.py build --profile D:\path\profile.json --out-dir D:\path\build
# options: --scale 0.9   --no-preview   --sculta D:\Apps\sculta\bin\sculta.exe
```

The generator writes a Sculta-Pipe source file with six named parts and R6-style joint pivots (Sculta axes: **+Z up**, **front = −Y**, metres; exported GLB is Y-up):

| Part | Pivot (x, y, z) at scale 1.0 |
|---|---|
| Head | (0, 0, 1.50) |
| Torso | (0, 0, 1.09) |
| ArmL / ArmR | (∓0.50, 0, 1.44) |
| LegL / LegR | (∓0.18, 0, 0.73) |

Included geometry: beveled block head with ears/nose/brows/eyes/mouth, hair set by `hairStyle` (top/back/sides; `long` adds tail + side locks), torso with neck/zip/pocket/hem, optional accent collar + emblem, two arms (sleeve, hand, cuff), two legs (leg + shoe). All numbers are colour/scale-driven from the profile — no hidden identity.

### Recorded build of a non-canon fixture (`fixture_mira`, female, long hair, accent)

| Step | Measured result |
|---|---|
| `eval --scene --json --out fixture_mira.glb` | rc 0, 0.18 s |
| Previews `quad`, `front`, `iso` (640 px) | 3/3 PNGs written |
| `sculta_character.py` validation | **PASS** — 12/12 checks |
| Statistics | 6 nodes, 13 materials, **3,066 triangles**, **127,152 bytes**, bounds `[1.29, 2.0675, 0.5905]` m |
| `sculta inspect` | watertight, 0 non-manifold edges, 9 components |
| `sculta lint` | 6 warnings (Torso has 4 shells; ArmL/ArmR interpenetrate Torso) — informational, not errors |

(Temporary output lived in `D:\temp\itt_skill_tests\build_mira\`; it is scratch, not shipped.)

---

## 4. To the Roblox runtime (R6 profile bridge)

The GLB is the high-detail reference / future 3D asset. The **runtime** render path (`studio/cast.luau`) spawns blocky R6 characters from profiles:

```powershell
python toolkit\characters.py list        # list profiles + validation state
python toolkit\characters.py validate    # schema/colour/GLB checks
python toolkit\characters.py compile     # writes studio\cast_profiles.luau (registers profiles via Cast.registerProfile)
python toolkit\characters.py verify      # spawns each profile in Studio, checks colour/hair/collar/face-card/R6 rig/scale, destroys test folder
```

`studio/cast_profiles.luau` is auto-loaded by `studio_mcp.load_luau_modules` (all `studio/*.luau` except `*.client.luau`). A plan can then use the profile id like a preset:

```json
"cast": { "mira": { "preset": "mira_test", "startFace": "determined" } }
```

Recorded verification for `mira_test`: `ok torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6`. Built-in presets are 5; the 6th is the compiled profile.

---

## 5. Honest limits

- Sculta builds **static, rigid parts** — no armature, skinning or animation. Animation is procedural in Studio (`studio/cast.luau`/`scene.luau`).
- `sculta lint` warnings (part intersections, multi-shell torso) are expected from the additive box construction; they did not prevent a watertight export. Treat lint as a review prompt, not a gate.
- Sculta `inspect` reports coordinates in Sculta's Z-up frame; `check_glb.py` reports glTF Y-up (`x, z, −y`).
- **Sculta GLB → Roblox Studio import/rig is NOT verified and NOT automated.** Do not upload anything without explicit owner consent.
- `--scale` outside 0.75–1.25 is rejected by design (matches Studio bridge bounds).
