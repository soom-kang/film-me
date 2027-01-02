# Preparing your first film

**v1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use the 1.10 source rules and retain the 1.10 delivery safeguards.

**English** · [한국어](getting-started.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.10.0

Set up Film Me 1.10.0 on an authorized Apple silicon Mac in its own workspace. Match the Film Flow Skill, Orca entry instructions and Film Me project rules before a new start. Keep existing Runs on their original installation.

Film Me’s `.agents/skills/film-flow` links to the adjacent `../film-flow/skills/film-flow` source. Keep both repositories in the same parent directory. Require project Skill 1.10.0. Do not substitute the global 1.5.7 copy.

Require actual audio receipts for verified requests. For local selective sources, use shared samples and keep uncertain exchanges intact without interpretation or request playback. Preserve full listening requests.

[Maintainer prerequisites](#maintainer-prerequisites) · [Prepare Python](#prepare-python) · [Chat user folder and first request](#chat-user-folder-and-first-request) · [First response and stop conditions](#first-response-and-stop-conditions) · [Reference records before Edit](#reference-records-before-edit)

![The maintainer prepares the Mac. The user adds clips and requests a film in Orca.](figures/getting-started.svg)

[Full size](figures/getting-started.svg) · [HTML source](figures/getting-started.html)

<a id="installation-guide"></a>
<a id="included-in-a-clone"></a>
<a id="required-separately"></a>
<a id="as-needed"></a>
<a id="prepare-in-order"></a>
<a id="connect-film-flow"></a>
<a id="for-original-graphics"></a>

## Maintainer prerequisites

Production commands and the graphics kit live in `workshop/`. Of the 27 [indexed Skills](skills.md), use only those available in this workspace. Workshop never downloads packages or models during production.

| Area | Setup |
| --- | --- |
| Host | Apple silicon macOS, Python 3.12.x, `uv`, `ffmpeg-full`, `ffplay` (`libass`, `zimg`, `libx264`), Swift toolchain |
| Workflow | Film Flow 1.10.0 (workflow `v8`, contract `1.10`, engine `7`, no `mode`), Orca (`orca-cli`, `orchestration`) |
| Models | Coordinator `gpt-6.3-astra xhigh`, two independent Directors (`gpt-6.3-astra xhigh` and `claude-opus-5-6 xhigh`) |
| Local transcription required for scoped audio, other tools optional | `mlx_whisper` with `mlx-community/whisper-large-v3-mlx`, offline render VM (new TSX or HTML), `private/gazetteer.tsv`, `style/`, `research/`, `workshop/materials/` |

Automatic tracking uses `opencv-python-headless==4.13.0.92` and the [approved YuNet model](../workshop/FACES.md). Keep the separately staged ONNX file, license and approval record under `cache/models/`. If tracking is unavailable, place masks manually and inspect the affected intervals. FilmVision composites the masks. The [local sound library](../workshop/EFFECTS.md#preparing-vlog-sounds) stays out of Git. Transfer the complete cleared `media/sfx/vlog/` folder to a new Mac. Workshop prepares the per-film copies.

## Prepare Python

Install Python 3.12.x first. [Project settings](../pyproject.toml) enable `offline = true` and `python-downloads = "never"`. [uv.lock](../uv.lock) identifies the packages. The archives must be available in the uv cache. Prefer the same Apple silicon platform, Python and uv versions on both Macs.

For an empty cache, copy only `pyproject.toml` and `uv.lock` to a clean directory on an approved networked setup machine. The following command allows downloads there by skipping project configuration. Never run it in the production checkout. This example has not been verified on a fresh Mac.

```bash
uv sync --frozen --no-config --no-python-downloads --no-install-project --cache-dir "$HOME/film-me-uv-cache"
```

Move only the dedicated cache with links intact. Leave the virtual environment and credentials behind. On the production Mac, set `export UV_CACHE_DIR="$HOME/film-me-uv-cache"` if you used the same name. From the repository root run the following two commands. Stop on a cache miss and return to the setup machine.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

`--help` checks CLI availability only. For local Korean transcription, stage `mlx-community/whisper-large-v3-mlx` in `~/.cache/huggingface/hub` (or the configured Hub cache). Transcription sets `HF_HUB_OFFLINE=1` and stops on cache failure.

<a id="add-your-sources"></a>
<a id="make-the-first-request"></a>

## Chat user folder and first request

Keep the read-only footage under `input/` and open Film Me in Orca in a Codex main chat allowed by host policy. Once the footage is designated, enter `$film-flow` alone. Add a folder or restrictions when needed. The [teaser, diary voice and pacing](creative-direction.md) and local sound effects have defaults. The crew handles [checks before delivery](delivery.md#story-checks).

> `$film-flow input/jeju` Exclude `input/jeju/private`. Use only location sound this time.

<a id="continue-or-start-again"></a>

## First response and stop conditions

The Coordinator confirms the active main chat model and effort via Orca, starts contract `1.10`, writes `brief.md`, and states once that permitted frames and transcripts may reach model providers before observation. Apply exclusions immediately and wait if the user requested prior approval for transfer.

Stop when any launch check fails.

- Orca cannot confirm the authorized main chat or versions do not match `1.10.0`. The Brief stays saved while the needed session or version is named.
- Either Director is unavailable. Continue local preparation and hold the comparison. Never substitute a model silently.
- The user’s limits block a required scene or effect, or no usable input exists. Keep any unreadable allowed file pending for full review until repaired or explicitly excluded.

Extra spend, public release, delivery outside production, or changing a named model each require explicit approval. Once Ingest confirms usable sources, work moves to Discover and Pilot review.

<a id="resume-only-contracts-1013"></a>
<a id="isolation-and-playback"></a>
<a id="what-you-do-yourself"></a>

## Reference records before Edit

This gate is **resume only** for Runs under contracts `1.0` through `1.3`. Continue them on their original version without editing `run.json`. New `1.10.0` Runs need no pre-Edit reference records, and optional `style/` or `research/` notes go only to a named or selected Director.

## Keep reading

[Set up Film Flow](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/setup.md) · [Opening footage](ingest.md) · [Privacy and transfer limits](privacy.md)

## Contract 1.10

Orca identity checks are separate from audio. Local review requires no verified audio route. Verified audio is unavailable. Use matching 1.10.0 source trees for new films. [Integration](../workshop/README.md)
