# Inside Workshop

**English** · [한국어](architecture.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Film Flow assigns the work. Film Me runs Workshop on an Apple silicon Mac to read media, track source versions, composite scenes and render the finished film. New graphics code runs in a separate offline VM.

![Workshop reads media from input, records the Run in work and writes the Master to output.](figures/architecture.svg)

[Full size](figures/architecture.svg) · [HTML source](figures/architecture.html)

<a id="how-film-flow-connects-to-film-me"></a>
<a id="inside-a-new-run"></a>
<a id="one-edit-from-pilot-to-final-file"></a>
<a id="original-graphics"></a>
<a id="local-tools"></a>
<a id="boundaries"></a>

## Modules and local tools

Chat users stay in Orca chat. The Coordinator runs Run-level commands via `.venv/bin/python -m workshop` from the root, while assigned workers run scoped viewing and rendering commands in their own sessions. `workshop/README.md` defines all valid commands, options, and `edit.json` fields.

| Layer | Modules and tools | Role |
| --- | --- | --- |
| CLI core | Python 3.12.x, `uv`, `pyproject.toml`, `uv.lock`, `__main__.py`, `core.py`, `production.py` | Enforces contract `1.4`, checks sessions, coordinates runs and outputs |
| Media | `ffprobe`, `FFmpeg`, `ffplay` (`library.py`, `samples.py`, `compose.py`, `render.py`) | Probes timing, extracts samples, composites previews and masters |
| Vision | FilmVision (`vision/`, `bridge.py`, `blur.py`, `protected.py`) | Local Swift and Apple Vision tracking, masks, requested cut face masking |
| Speech | `mlx-whisper==0.4.3`, `mlx-community/whisper-large-v3-mlx` (`observe.py`, `samples.py`) | Local offline Korean speech transcription |
| Graphics | Remotion (TSX), HyperFrames (HTML), `gfx.py`, `kit/`, `renderer/` | Packages bundles for the offline VM and receives rendered assets |

Local `ffplay` playback never proves model listening. FilmVision compiles into `cache/filmvision/` offline, and user-requested cut face masking stays separate from prior-contract full-protection resume paths. The 27 guides in `.agents/skills/` and `.claude/skills/` add no agents, permissions, or approval gates.

<a id="six-parts-of-the-project"></a>
<a id="after-the-first-approval"></a>

## Storage layout and Run records

```text
input/                    Read-only originals
cache/filmvision/         Locally built FilmVision binary
work/film-flow/RUN_ID/    run.json, sources.json, brief.md, moments.md, tasks/, pilot/, revisions/, assets/, private/
output/film-flow/RUN_ID/  Deliverables (default one master.mp4)
```

One command modifies a Run's records at a time, and a separate lock serializes Masters. Each assigned folder under `pilot/` or `revisions/` accepts writes from its assigned author alone. Contract `1.4` stores requests in `tasks/` and omits legacy `personal.json`, `boundary.json`, `paths.json`, `guard.json`, and delivered copies. Optional `style/`, `research/references/`, and `workshop/materials/` stay outside Run state.

<a id="feature-guide"></a>
<a id="resume-only-contracts-1013"></a>
<a id="access-boundaries"></a>

## Offline render VM boundary

Text styles and local composition run on the Mac host. New TSX or HTML graphics code in `workshop/renderer/` executes only inside an offline render VM (Node.js 20+, browser, `renderer/worker.mjs`, FFmpeg `prores_ks`). `gfx.py` sends an authorized bundle and imports back `output.mov` and `receipt.json`.

<a id="where-the-files-live"></a>
<a id="face-blur"></a>
<a id="follow-an-original-graphic"></a>

## Example flow and stop conditions

For a request on `input/jeju`, `start` creates `work/film-flow/jeju/`, Workshop probes the file with `ffprobe` and registers `S001`, a Director inspects scoped samples via `observe` and writes `edit.json`, a new TSX card renders in the offline VM returning `output.mov` and `receipt.json`, and local FFmpeg writes `output/film-flow/jeju/r01/a01/master.mp4`.

Stop when a boundary or tool check fails. Never run VM code on the host, drop a required Brief effect when a tool is missing, or overwrite completed outputs. Source changes expire only dependent cuts, caches, outputs, and decisions. Render failures preserve completed files and resume from the failed job. Next, inspect how Ingest registers `input/` files.

## Keep reading

[Working with Film Me](https://github.com/soom-kang/film-flow/blob/main/docs/film-me.md) · [Engines and dependencies](engines.md) · [Workshop CLI and edit.json](../workshop/README.md)
