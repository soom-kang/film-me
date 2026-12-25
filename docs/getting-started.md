# Preparing your first film

**English** · [한국어](getting-started.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

To start a film in Film Me v1.4.1, a maintainer completes one-time offline setup on an Apple silicon Mac with Film Flow v1.4.1 in Orca. Afterward, the chat user only places footage in `input/` and asks in chat.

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

A clone holds `workshop/`, `workshop/kit/`, `workshop/renderer/`, `workshop/skill-index.json`, 27 guides in `.agents/skills/` and `.claude/skills/`, and `style/MOMENT.md`. Workshop downloads nothing, so the maintainer prepares everything else locally.

| Area | Setup |
| --- | --- |
| Host | Apple silicon macOS, Python 3.12.x, `uv`, `ffmpeg-full`, `ffplay` (`libass`, `zimg`, `libx264`), Swift toolchain |
| Workflow | Film Flow v1.4.1 (workflow `v7`, contract `1.4`, engine `6`, no `mode`), Orca (`orca-cli`, `orchestration`) |
| Models | Coordinator `gpt-6.3-astra xhigh`, at least one Director (`gpt-6.3-astra xhigh` or `claude-opus-5-6 xhigh`) |
| Optional | `mlx_whisper` with `mlx-community/whisper-large-v3-mlx`, offline render VM (new TSX or HTML), `private/gazetteer.tsv`, `style/`, `research/`, `workshop/materials/` |

First tracking compiles `workshop/vision/` into `cache/filmvision/` offline, and a hash mismatch halts it. Missing optional tools stop only that feature.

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

Chat users never run commands, register files, edit JSON, or pass session IDs. Put read-only clips under `input/` (such as `input/jeju`), open Film Me in Orca on `gpt-6.3-astra xhigh`, and state direction and restrictions up front.

> `/film-flow` Edit `input/jeju` into a Korean travel vlog built on natural dialogue and reactions. Exclude `input/jeju/private`, compare two Pilots, and mask the passerby on the pier.

<a id="continue-or-start-again"></a>

## First response and stop conditions

The Coordinator confirms `gpt-6.3-astra xhigh` via Orca, starts contract `1.4`, writes `brief.md`, and states once that editing scenes and sound may reach model providers before observation. Apply exclusions immediately and wait if the user requested prior approval for transfer.

Stop when any launch check fails.

- Orca cannot confirm `gpt-6.3-astra xhigh` or versions miss `v1.4.1`. The Brief stays saved while the needed session or version is named.
- No Director is available. Local preparation stops without model substitution, while one remaining comparison candidate asks before continuing solo.
- A path is unreadable, usable sources equal zero, or user limits block a required scene or effect.

Extra spend, public release, delivery outside production, or changing a named model each require explicit approval. Once Ingest confirms usable sources, work moves to Discover and Pilot review.

<a id="resume-only-contracts-1013"></a>
<a id="isolation-and-playback"></a>
<a id="what-you-do-yourself"></a>

## Reference records before Edit

This gate is **resume only** for Runs under contracts `1.0` through `1.3`. Continue them on their original version without editing `run.json`. New `1.4.1` Runs need no pre-Edit reference records, and optional `style/` or `research/` notes go only to a named or selected Director.

## Keep reading

[Set up Film Flow](https://github.com/soom-kang/film-flow/blob/main/docs/setup.md) · [Opening footage](ingest.md) · [Privacy and transfer limits](privacy.md)
