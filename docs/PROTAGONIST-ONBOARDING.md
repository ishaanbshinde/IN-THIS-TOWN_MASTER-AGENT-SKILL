# PROTAGONIST ONBOARDING — owner-driven identity lock

The permanent series protagonist is **owned by the creator**. The agent never invents, guesses, fills or finalises identity fields. On this machine the lock is currently a template:

- `assets/protagonist/identity_lock.json` → `status: "awaiting_owner_references"`, `approval.owner_approved: false`, all identity fields `null`, `reference_files: []`
- `python toolkit/protagonist.py status` → `approved: false`, `ready_for_model_work: false`

This state is intentional and is **not a defect**. Until the owner approves, work is limited to episode cast, non-canon examples (`characters/doctor.sculta`, fixture profiles) and infrastructure.

---

## 1. State machine

```
awaiting_owner_references  --(owner supplies fields + references)-->  awaiting_owner_references (fields filled)
        |                                                                       |
        |  request-approval reports ready                                        | owner explicitly approves
        v                                                                       v
   needs_reapproval (if edited after approval) <----------------------  approved (owner_approved: true)
```

- Editing identity fields with `onboard_protagonist.py set` backs up the lock to `assets/protagonist/backups/` first. If the lock was already approved, editing resets it to `needs_reapproval` (`owner_approved: false`, cleared approval hash) — the owner must re-approve.
- `request-approval` only **reports** readiness; it never approves.
- Approval is a separate, explicit owner command (`toolkit/protagonist.py approve --owner "<name>" --confirm`). Run it only on the owner's direct instruction.

---

## 2. Tooling

Skill script: `scripts/onboard_protagonist.py` (standard library only; call the runtime `toolkit/protagonist.py` for validation/approval).

```powershell
# 1. See exactly what is missing
python scripts\onboard_protagonist.py status

# 2. Record values the owner explicitly supplied (never invent any)
python scripts\onboard_protagonist.py set --field display_name="..." --field face.skin_tone="#DAB696" ...
python scripts\onboard_protagonist.py set --field face.eyes.color="#3A2A1E" --field hair.style=long --field hair.color="#2A1C18"
python scripts\onboard_protagonist.py set --field outfit.top="navy zip hoodie" --field outfit.bottom="dark jeans" --field 'outfit.palette_hex=["#3A4E7A","#22262E","#141418"]'
python scripts\onboard_protagonist.py set --field body_proportions.rig_type=R6
# or bulk: --from-json answers.json   (object shaped like identity_lock.identity; blank values are ignored)

# 3. Register owner references (copied into assets/protagonist/references/, hashed, provenance required)
python scripts\onboard_protagonist.py add-reference --path "D:\path\to\sketch.png" --kind sketch --creator "<owner or artist>" --license-note "owner's own work"
# kinds: sketch | photo | screenshot | design_sheet | description | other ; --source-url, --notes optional
# duplicate files are detected by SHA-256; files on C: are refused unless --allow-c-drive

# 4. Ask whether the lock is ready (does not approve)
python scripts\onboard_protagonist.py request-approval

# 5. ONLY when the owner explicitly approves the design:
python "D:\AI-Shorts\In THis town\toolkit\protagonist.py" approve --owner "<owner name>" --confirm
```

Common options: `--project`, `--lock`, `--manifest` (for tests or alternative locations).

### Fields that must be supplied before approval

`identity.display_name`, `identity.body_proportions.rig_type`, `identity.face.skin_tone`, `identity.face.eyes.color`, `identity.hair.style`, `identity.hair.color`, `identity.outfit.top`, `identity.outfit.bottom`, `identity.outfit.palette_hex`, plus at least one `reference_files` entry. Other allowed top-level identity keys: `role`, `age_read`, `gender_presentation`, `silhouette`, `body_proportions`, `face`, `hair`, `outfit`, `voice`, `personality_read`, `do_not_change`, `allowed_variations`.

### Reference entry shape (written by `add-reference`)

```json
{
  "path": "assets/protagonist/references/sketch.png",
  "kind": "sketch",
  "creator": "Owner",
  "source_url": null,
  "license_note": "owner's own work",
  "notes": "",
  "added_at": "2026-12-31T12:00:00",
  "sha256": "<64 hex>"
}
```

---

## 3. What was tested (honest)

Tested on a **temporary copy** of the lock at `D:\temp\itt_skill_tests\onbproj\` so the real template stayed untouched:

| Action | Result |
|---|---|
| `status` on template | rc 0, listed 10 missing items (`identity.display_name` … `reference_files`) |
| `add-reference` with creator | rc 0, copied to `assets/protagonist/references/`, sha256 recorded |
| `add-reference` again with same file | rc 0, `already_registered: true`, no duplicate |
| `set` with 9 fields | rc 0, backed up lock (`backups/identity_lock.<ts>.json`), fields written |
| `set` unknown top-level field (`bogus.key`) | rc 1, rejected with list of allowed keys |
| `request-approval` after fields + 1 reference | rc 0, `ready_for_owner_approval: true`, printed the approval command |
| real lock after the test | unchanged: `awaiting_owner_references`, `display_name: null`, `reference_files: []` |

**Not tested (and cannot be until the owner acts):** a real approval on the real lock; `toolkit/characters.py from-lock` on an approved lock; the compiled canonical profile in Studio. `from-lock` is classified **IMPLEMENTED BUT UNTESTED** in `STATUS.md`.

---

## 4. After the owner approves

1. `python toolkit\protagonist.py validate` → `approved: true`, no missing fields.
2. Derive the runtime profile: `python toolkit\characters.py from-lock --id protagonist [--sculta path] [--glb path]` (reads only owner-approved fields; refuses otherwise).
3. `python toolkit\characters.py compile` → writes `studio/cast_profiles.luau`.
4. `python toolkit\characters.py verify` → spawns each compiled profile in Studio, checks torso colour, hair, collar, face card, R6 rig, scale, then destroys the temporary folder.
5. Build the Sculta model from the same profile data with `scripts/sculta_character.py` (see `SCULTA-WORKFLOW.md`) and validate with `scripts/validate_character.py` (see `CHARACTER-VALIDATION.md`).
6. Only with explicit owner consent: consider Roblox import (documented only, unverified — `ROBLOX-COMPATIBILITY.md`).
