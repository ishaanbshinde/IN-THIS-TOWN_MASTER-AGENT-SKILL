# CHARACTER VALIDATION — `scripts/validate_character.py`

A standard-library gate for Sculta character builds (GLB + optional profile/source). It checks **structure**, not art quality. It does not import into Roblox, rig, animate or upload.

```powershell
python scripts\validate_character.py --glb characters\doctor.glb --source characters\doctor.sculta
python scripts\validate_character.py --glb build\mira\mira.glb --profile characters\profiles\mira.json --source build\mira\mira.sculta --json --out report.json
# options: --max-triangles 8000  --max-bytes 512000  --pivot-tol 0.03
# exit codes: 0 pass, 2 validation failure, 1 unreadable/missing input
```

## 1. Checks performed

| Check | Rule |
|---|---|
| `profile_valid` | only when `--profile` is given: schema id, rig `r6`, gender `m|f`, hairStyle `none|short|long`, every colour `[r,g,b]` integers 0–255, scale 0.75–1.25 |
| `source_exists` | only when `--source` is given |
| `glb_readable` | valid GLB container (magic, version, chunk lengths) — via `check_glb.parse_glb` |
| `gltf_version_2` | `asset.version == "2.0"` |
| `no_unreachable_nodes` | every node is reachable from a scene root |
| `required_parts_present` | node names `Head, Torso, ArmL, ArmR, LegL, LegR` all exist |
| `parts_have_mesh` | each of those six nodes carries a mesh |
| `triangle_budget` | total triangles ≤ `--max-triangles` (default 8,000) |
| `byte_budget` | file size ≤ `--max-bytes` (default 512,000) |
| `bounds_available` | POSITION accessors carry min/max |
| `height_in_range` | largest Y dimension (glTF up) within `1.55 … 2.35 m × scale` |
| `pivots_at_r6_joints` | each part's node translation within `0.03 m × scale` of: Head `(0,1.50,0)`, Torso `(0,1.09,0)`, ArmL `(−0.50,1.44,0)`, ArmR `(0.50,1.44,0)`, LegL `(−0.18,0.73,0)`, LegR `(0.18,0.73,0)` (glTF Y-up = Sculta `x, z, −y`) |

Warnings (not failures): degenerate bounds, triangle count above budget is a failure but message suggests reducing bevel/cylinder segments; `canon: true` profiles print a reminder to confirm owner approval. `profile_valid` failures include: hairStyle `mohawk`, skin `[300, −5, 10]`, scale 1.5.

## 2. Recorded results

| Target | Outcome | Numbers |
|---|---|---|
| `characters/doctor.glb` + `doctor.sculta` | **PASS** (11/11 applicable checks) | 4,914 tris, 184,220 bytes, 6 nodes, 13 materials, bounds size `[1.29, 2.0675, 0.5905]` m; pivots exactly at the six joint positions |
| `characters/doctor.glb` + `templates/character-profile-template.json` | **PASS**, `profile_valid: true` | template colours/fields accepted |
| Sculta fixture `fixture_mira.glb` + `fixture_mira.json` + `.sculta` | **PASS** (12/12) | 3,066 tris, 127,152 bytes, 6 nodes, 13 materials, bounds size `[1.29, 2.0675, 0.5905]` m |
| Negative: fixture GLB + bad profile (`scale 1.5`, `hairStyle mohawk`, `skin [300,−5,10]`) | **FAIL** rc 2 | `profile_valid` (3 reasons), `height_in_range` (2.0675 outside 2.325–3.525 for scale 1.5), `pivots_at_r6_joints` (scale mismatch) |
| Negative: non-GLB text file | **FAIL** rc 2 | `glb_readable: file too small to be a GLB` |

`characters/doctor.sculta` lint by Sculta itself (separate tool): warnings only.

## 3. Related gates in the runtime

| Gate | What it verifies | Result on this machine |
|---|---|---|
| `toolkit/characters.py validate` | all profiles in `characters/profiles/*.json` (schema, colours, built-in collisions, GLB checks if referenced, canon rule) | 1/1 valid (`mira_test`) |
| `toolkit/characters.py verify` | live Studio: spawn compiled profiles with `_G.ITTown.cast`, check torso colour, hair, accent collar, face card, R6 rig parts, scale | `mira_test=ok torso=true hair=true collar=true face=true rig=true scale=1.00 presets=6` |
| `scripts/blockbench_prop.py validate` | props/sets only (different budgets/rules) — see `BLOCKBENCH-WORKFLOW.md` | PASS on generic probe |
| `scripts/check_glb.py` | low-level GLB inspection used by both validators | PASS |

## 4. What validation does NOT cover

- Art quality, silhouette, palette taste, likeness to an owner reference — human review.
- Textures/UVs (procedural builds use solid colour materials only).
- Roblox import, scaling into studs, rigging, Motor6D joints, animation, performance in Studio.
- The permanent protagonist's identity: only the owner-approved lock and `onboard_protagonist.py` establish that (`PROTAGONIST-ONBOARDING.md`).
