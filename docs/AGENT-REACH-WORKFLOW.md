# AGENT-REACH WORKFLOW — character research with provenance

Agent-Reach is the read-only research layer used before designing a character or a reference sheet. It lets the agent search and read public platforms (web search via `exa`, YouTube search/transcripts, and others through `agent-reach channels`) without paid APIs.

**Hard rule:** research output is *references and observations*, never copied assets. Never copy another creator's mesh, texture, image, rig, script or full character design. Every source must record author/URL/licence status. The permanent protagonist's identity comes only from the owner (`PROTAGONIST-ONBOARDING.md`).

---

## 1. Setup on this machine

| Item | Value |
|---|---|
| Version | agent-reach 1.6.1 |
| Verified channels | `web search` (backend `exa`), `youtube search` (yt-dlp) |
| Not used | logged-in social channels (no credentials were entered) |

```powershell
agent-reach help
agent-reach channels
agent-reach web search "Roblox R6 blocky character design reference sheet proportions"
agent-reach youtube search "roblox r6 character rig proportions"
```

Output is JSON: `ok`, `channel`, `action`, `backend`, `items[]` (`title`, `url`, `author`, `text`, `raw`), `meta.elapsed_ms`.

`agent-reach --version` is **not** a valid command (returns `BAD_INPUT`); use `agent-reach help`.

---

## 2. Workflow

1. **Search** the topic (proportions, blocky R6 silhouettes, face decals, outfit readability for vertical 9:16 video, town locations).
2. **Read** the returned text — do not trust titles alone.
3. **Record** every usable source in a reference table: title, URL, author, date seen, licence status (`unknown` unless stated), what was learned, what was **not** copied.
4. **Download nothing** unless the owner asks and the licence allows it, and only to `D:`; store owner references under `assets/protagonist/references/` via `scripts/onboard_protagonist.py add-reference` (which copies the file, hashes it and records creator/URL/licence).
5. **Synthesize** observations into the character spec / reference sheet (shape language, proportions in studs, palette contrast rules, readability at 540×960). Keep the wording your own.
6. **Hand off**: the owner approves the identity lock before any canonical model work.

---

## 3. Research log from this session (real search results)

Query: `Roblox R6 blocky character design reference sheet proportions` — backend `exa`, 5 results, 1.75 s, `ok: true`.

| # | Title | URL | Author | Licence status | What was taken | What was NOT taken |
|---|---|---|---|---|---|---|
| R1 | Resources — Roblox Creator Hub (avatar resources: Classic Mannequin, Blocky, Rthro Mannequin, HipToBeSquare) | https://create.roblox.com/docs/avatar/resources (markdown: https://create.roblox.com/docs/en-us/avatar/resources.md) | Roblox (official docs) | Roblox documentation; assets are reference-only | Fact that Roblox publishes **Classic Mannequin** proportions and a **Blocky** model for scale/shape reference, and that these assets are *not* meant for direct upload | No files downloaded |
| R2 | `skills/roblox-style-video/SKILL.md` | https://github.com/yuzhang-zhong/roblox-style-video/blob/main/skills/roblox-style-video/SKILL.md | yuzhang-zhong | unknown / no licence stated | General observation that blocky R6 proportions are commonly described as a 2×2×1 torso with 1×2×1 limbs and a flat 2D face decal | No text, prompts or code copied |
| R3 | `scripts/avatar_spec.mjs` (same repo) | https://github.com/yuzhang-zhong/roblox-style-video/blob/HEAD/scripts/avatar_spec.mjs | yuzhang-zhong | unknown | Confirms the same stud proportions (torso 2×2×1, limbs 1×2×1) appear as a community convention | No code, presets or prompt text copied |
| R4 | `pipeline/roblox_rig.py` | https://github.com/foukae3-spec/roblox-animation-workflow/blob/main/pipeline/roblox_rig.py | foukae3-spec | unknown | Cross-check that a separate community project also uses an R6-like rigid rig with torso/arms/legs derived from stud proportions | No code copied; its look is not ours |
| R5 | Resources (duplicate markdown surface) | https://create.roblox.com/docs/en-us/avatar/resources.md | Roblox | Roblox documentation | Same as R1 | — |

**Conclusion recorded for the project:** our Sculta character proportions (`scripts/sculta_character.py`: Head pivot 1.50 m, Torso 1.09 m, shoulders ±0.50 m, hips ±0.18 m; total height ≈ 2.07 m incl. hair) are our own R6-style scaffold and are **not** copied from any source. The only cross-check taken from research is the general blocky R6 convention (boxy torso, flush limbs, flat face) — which our runtime `cast.luau` and `doctor.sculta` already follow.

**Not done in this pass:** no owner reference images have been registered; the identity lock remains a template. No network images were downloaded.
