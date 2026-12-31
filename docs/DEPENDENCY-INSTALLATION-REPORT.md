# DEPENDENCY INSTALLATION REPORT

Date: 2026-12-31. Machine: Windows, Intel Core i3-4005U (2C/4T @ 1.70 GHz), 4 GB RAM (4,028 MB reported), project drive **D:** (HDD).
Everything below was checked by running a command in this repair session; nothing is quoted from memory of an older session. Versions that were already present are marked *present*; items installed during the repair are marked *installed this session*.

---

## 1. Core toolchain

| Dependency | Version | Location | How verified | Status |
|---|---|---|---|---|
| Python | 3.12.10 | `C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe` | `sys.version` + `doctor.py` `python` PASS | present |
| Pillow | 13.0.0 | site-packages | `PIL.__version__`; doctor `python_pkg_PIL` PASS | present |
| numpy | 2.5.5 | site-packages | `numpy.__version__`; doctor PASS | present |
| scipy | 1.18.1 | site-packages | `scipy.__version__`; doctor PASS | present |
| soundfile | 0.14.0 | site-packages | `soundfile.__version__`; doctor PASS | present |
| edge-tts | importable (version not printed) | site-packages | `import edge_tts` OK; doctor `python_pkg_edge_tts` PASS; real synthesis used in all 5 style tests | present |
| FFmpeg / FFprobe | 9.1-full_build (gyan.dev) | `D:\Apps\Tools\ffmpeg\ffmpeg-9.1-full_build\bin\` | `ffmpeg -version`; doctor `ffmpeg`/`ffprobe` PASS; used by benchmark | present |
| Node.js | v26.13.1 | PATH | `node --version` (not required by any skill script) | present |
| Git | 2.56.1 | `D:\Apps\PortableGit\cmd\git.exe` | used for package git baseline/commit | present |
| Roblox Studio + StudioMCP | build `version-0f7d2691d8c34f57` | `C:\Users\Admin\AppData\Local\Roblox\Versions\version-0f7d2691d8c34f57\` | `StudioMCP.exe` exists; doctor `studio_version_wiring` PASS; live Studio session `InThisTown.rbxlx` | present (Studio installed by owner; `toolkit/config.json` rewired to this build this session) |
| Caption font | Impact | `C:\Windows\Fonts\impact.ttf` | doctor `caption_font`; Pillow caption benchmark loaded it | present (system font) |

> Note: Python, FFmpeg, Node and Roblox Studio live under `C:\` because that is where they were already installed. No *project* data, outputs, backups or caches were created there; all project work is on `D:\`.

---

## 2. Installed / updated this session

### 2.1 Sculta (free local 3D character builder)

| Field | Value |
|---|---|
| Version | `sculta 0.4.7` (`sculta --version`) |
| Path | `D:\Apps\sculta\bin\sculta.exe` |
| Verified commands | `eval --scene --json --out <glb>` (doctor.sculta → 4,914 tris, 184,220 bytes); `render --scene --out <png> --size 640 --view quad|front|iso` (3 previews OK); `inspect --json`; OBJ/STL export; `lint` |
| Cost | free / local, no account, no paid API |

### 2.2 Blockbench (props and sets only — NOT characters)

| Field | Value |
|---|---|
| Release | Blockbench v5.2.4 portable (JannisX11/blockbench, GitHub release asset `Blockbench_5.2.4_portable.exe`) |
| Path | `D:\Apps\Tools\blockbench\Blockbench_5.2.4_portable.exe` |
| Size | **105,336,904 bytes** (matches release asset size) |
| SHA-256 | `9cc9d6a0a1fdf0b6489cce543f370d26c67f1f4e6ae218e07d8624bdde7db4cd` — **match** against the digest published in the GitHub API release metadata |
| Mode of installation | downloaded with `curl.exe -L -C -` to the D: path; no installer was run |
| Tested | file size + SHA-256 only; the GUI was **not** launched in this pass; no `.bbmodel`/GLB export was authored with it yet |
| Status | installed and integrity-verified; prop workflow script tested only on a generic GLB probe — see `BLOCKBENCH-WORKFLOW.md` |

### 2.3 Agent-Reach (character research)

| Field | Value |
|---|---|
| Version | agent-reach 1.6.1 (`agent-reach help`; note: `--version` is not a valid command — it returns `BAD_INPUT`) |
| Channels verified working | `web search` (backend `exa`, 1.75 s, `ok: true`, 5 results) and `youtube search` (yt-dlp) as recorded in the repair session |
| Channels not used | logins/cookies for social platforms (not needed for this work; no credentials stored) |
| Cost | free for the channels used; no paid search API was called (`websearch` tool returned HTTP 402 and was not used) |

Example verified call:

```powershell
agent-reach web search "Roblox R6 blocky character design reference sheet proportions"
# -> {"schema_version": 1, "ok": true, "channel": "web", "action": "search", "backend": "exa", ...}
```

### 2.4 Project-side dependencies

| Item | Status |
|---|---|
| `toolkit/config.json` | rewired to Studio build `version-0f7d2691d8c34f57`; FFmpeg/FFprobe paths intact; `facepack_link: ittown_faces` |
| Face textures | 38 PNGs copied to `C:\Users\Admin\AppData\Local\Roblox\Versions\version-0f7d2691d8c34f57\content\textures\ittown_faces` (Roblox's own installed resources folder — required for Studio to load them) and kept in `assets\faces\` on D: |
| `characters/profiles/mira_test.json` | non-canon test fixture (not the protagonist) used to prove the profile bridge |
| `studio/cast_profiles.luau` | generated by `toolkit/characters.py compile` |
| `benchmarks/` | created by `toolkit/benchmark.py` and `integration_test.py` on D: |

---

## 3. Environment limitations hit (and how they were handled)

| Limitation | Handling |
|---|---|
| OpenCode `websearch` tool → HTTP 402 (payment required) | Used `agent-reach web search` (exa) instead. |
| `npm` blocked by PowerShell execution policy | Not needed; if required use `npm.cmd`. |
| Roblox_Studio MCP namespace `list_roblox_studios` returned `[]` | Used the project's own `toolkit/studio_mcp.py` / `pipeline.py` / `render.py`, which connect to Studio. |
| `agent-reach --version` is invalid | Use `agent-reach help` / `agent-reach channels`. |
| Very slow network (~57 KB/s) | Only one large download was made (Blockbench, resumable); no other large downloads. |
| 4 GB RAM | No heavy tasks were run concurrently with Studio renders; benchmark was run while Studio was idle. |

No paid ForgeGUI call was made. No Roblox upload, publishing or GitHub push was performed.
