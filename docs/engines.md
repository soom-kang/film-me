# Engines, media tools and runtimes

**English** · [한국어](engines.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.6

Film Me runs core media tools locally on Apple Silicon macOS and isolates new graphics inside an optional offline render VM. Film Me 1.5.6 downloads nothing at runtime, so a missing binary or staged model stops only its dependent operation.

[Tools on the Mac](#tools-on-the-mac) · [Two renderers in the offline VM](#two-renderers-in-the-offline-vm) · [When a missing tool stops the edit](#when-a-missing-tool-stops-the-edit)

For automatic masking, OpenCV and YuNet locate the face, then FilmVision applies the blur to the source layer. Both steps run on the Mac.

## Tools on the Mac

The operator prepares locked packages with `uv sync --offline --frozen` (`offline = true`, `python-downloads = "never"`), while user chat requests determine whether optional blur, place lookup, or custom graphics run. Pinned versions, availability, and Run execution remain separate facts. Running `.venv/bin/python -m workshop --help` confirms CLI availability only.

| Tool | Purpose and runtime | Stage | Input to output | Need and fallback | Dependencies and evidence |
|---|---|---|---|---|---|
| macOS, Python, `uv` | Local offline `.venv` setup | All | Lockfile to `.venv` | Required. Setup stops on mismatch | Apple Silicon macOS, Python `>=3.12,<3.13`, `uv` (`pyproject.toml`, `uv.lock`) |
| Workshop CLI | Local Run, observation, composition, export | Brief to Master | Requests, `edit.json` to samples, previews, `master.mp4` | Required. Blocks all Run steps | `.venv/bin/python -m workshop` (`workshop/__main__.py`, `workshop/core.py`, `workshop/production.py`) |
| `ffprobe` | Local track and PTS probe | Ingest, Discover, Edit, Polish, Master | Originals to metadata, PTS | Required. Halts stream reads | `ffmpeg-full` (`workshop/library.py`, `workshop/samples.py`) |
| FFmpeg | Local extract, convert, composite, render | Ingest, Discover, Pilot to Master | Originals, `edit.json` to frames, WAV, previews, `master.mp4` | Required. Halts media work | `ffmpeg-full` (`libass`, `zimg`, `libx264`) (`workshop/samples.py`, `workshop/compose.py`, `workshop/render.py`) |
| `ffplay` | Local host playback | Review | Local playback and [cue waveform or frequency comparison](../workshop/EFFECTS.md#sound-evidence) | Part of the documented setup. Local playback cannot establish model listening | `ffmpeg-full` (`workshop/library.py`) |
| OpenCV and YuNet | Detect faces and landmarks, then track with IoU and EMA | Pilot, Edit, Polish | Selected intervals to scene-local tracks and positions | Automated tracking. Confirm manual positions if the model is unavailable | `opencv-python-headless==4.13.0.92`, `face_detection_yunet_2023mar.onnx`, `workshop/face_tracks.py` |
| FilmVision | Composite feathered elliptical masks on source layers | Pilot, Edit, Polish, Master | Masks and footage to blurred frames | When masking is requested. Master reuses frozen masks | Swift, Core Image, `cache/filmvision/`, `workshop/bridge.py`, `workshop/blur.py` |
| `mlx-whisper` | Local Korean speech timestamps | Discover, Pilot, Edit | Audio to transcript intervals | Optional. Missing cache stops transcription only, never implies silence | `mlx-whisper==0.4.3`, `mlx-community/whisper-large-v3-mlx` in Hub cache (`~/.cache/huggingface/hub` or `HF_HUB_CACHE`), `HF_HUB_OFFLINE=1` (`workshop/observe.py`, `workshop/samples.py`) |
| Gazetteer | Local place lookup | Edit, Polish | Place query to allowed names | Optional. Skips lookup | User-supplied `private/gazetteer.tsv` |
| Remotion | Offline VM TSX graphics | Pilot, Edit, Polish | Approved TSX bundle to `output.mov`, `receipt.json` | Optional. Text styles and local composition work without VM | Node.js `>=20`, browser, FFmpeg `prores_ks`, `@remotion/bundler`, `@remotion/cli`, `@remotion/renderer`, `remotion` `4.0.550`, `react`, `react-dom` `19.3.1` (`workshop/gfx.py`, `workshop/kit/`, `workshop/renderer/package.json`, `workshop/renderer/worker.mjs`) |
| HyperFrames | Offline VM HTML, CSS, SVG graphics | Edit, Polish | Approved HTML bundle to `output.mov`, `receipt.json` | Optional. Omit the graphic only if the brief permits it | Node.js `>=20`, browser, FFmpeg `prores_ks` (`workshop/gfx.py`, `workshop/renderer/worker.mjs`) |

## Two renderers in the offline VM

New graphics execute only in the offline VM on approved bundles, returning silent transparent `output.mov` and `receipt.json`. Remotion compiles React TSX with pinned `4.0.550` packages, React `19.3.1`, and `workshop/kit/`. HyperFrames renders standalone HTML, CSS, and SVG without React bundling. Never mix both engines in one graphic or run VM tasks on the host.

## When a missing tool stops the edit

Automatic tracking needs the [approved model and license](../workshop/FACES.md). Workshop never downloads models during production. Flag unresolved masks and hold the affected delivery. Required custom graphics need an isolated VM supporting 25 fps. Built-in captions, pins, zooms and [permitted sound effects](../workshop/EFFECTS.md) run on the Mac.

## Keep reading

[Inside Workshop](architecture.md) · [Offline renderer](../workshop/renderer/README.md) · [The 27 project skills](skills.md)
