# Getting started on a Mac

**English** · [한국어](getting-started.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Prepare Film Me v1.3.0 and send [your first request](#make-the-first-request). A **Run** holds the work and records for one film. You can discuss the Brief before opening a Run.

The figure shows Protected.

![Prepare the tools, confirm isolation before creating a Run, record it before Ingest and watch the protected copy at Discover.](figures/setup.svg)

[Full-size figure](figures/setup.svg) · [HTML source](figures/setup.html)

## Installation guide

### Included in a clone

| Item | Path |
| --- | --- |
| Workshop commands and FilmVision Swift sources | `workshop/` |
| Graphics kit and VM renderer sources | `workshop/kit/`, `workshop/renderer/` |
| 27 project guides | `workshop/skill-index.json` |
| 27 project `SKILL.md` files and their links | `.agents/skills/`, `.claude/skills/` |
| Moment template | [style/MOMENT.md](../style/MOMENT.md) |

### Required separately

| Requirement | Purpose |
| --- | --- |
| macOS on Apple silicon | Host |
| Python 3.12.x, uv, [cached locked packages](#prepare-python) | Workshop |
| ffmpeg-full and ffplay | Preview, output, playback |
| Swift toolchain | Local FilmVision build |
| Selected `film-flow` v1.3.0 | Roles, stages and approvals |
| Orca with the Film Me project, `orca-cli` and `orchestration` skills | Model sessions |
| Models for the roles you select | [Assignments](models.md#model-assignments) |
| Enforced isolation that blocks model access to originals and `private/` | Protected Runs |

**Required before Edit.** An authorized person must confirm study coverage for the [same editions of all ten works](#reference-records-before-edit). Plan access to this private record now. Using individual cards is optional.

### As needed

| Goal | Prepare |
| --- | --- |
| Transcribe speech locally | MLX Whisper large v3 |
| Suggest names from locations | Supply `gazetteer.tsv` in the Run's `private/` |
| Draw TSX or HTML | [Offline render VM](#for-original-graphics) |
| Use personal direction or reference cards | `style/DIRECTION.md`, `style/REFERENCE_PLAYBOOK.md`, `research/` |
| Use collected materials | `workshop/materials/` |
| Read external skill originals | Check the terms and version in each skill directory. The [project guides](skills.md#what-a-clone-contains) work without them |

The bilingual moment template is the only public guide under `style/`. The [v1.2.0 tag](https://github.com/soom-kang/film-me/tree/v1.2.0/style) contains the original `MOMENT.md`. You can use the kit and draw new graphics without private style files. Neither cloning nor syncing restores personal files, models or the global skill.

## Prepare in order

Prepare the tools, select Film Flow and prepare Python. Choose any optional tools. Agree on the Brief, permissions and mode before opening media. [Protected](#isolation-and-playback) requires isolation before Run creation. Use [Personal](../workshop/README.md#personal) only by explicit choice on a trusted machine with your own footage.

## Connect Film Flow

1. Install [Film Flow v1.3.0](https://github.com/soom-kang/film-flow/releases/tag/v1.3.0) globally or in the project. Preserve the original versions separately for existing Runs. Ask Orca for the actual loaded path, `metadata.version` `1.3.0` and heading `Film Flow v7`. Confirm [contract](../workshop/README.md#protection-contract) `1.3` and engine `5`.
2. Verify the active Orca chat, Film Me project and actual Coordinator settings `gpt-6.3-astra xhigh`. Only for missing values, cross-check the [current turn](../workshop/README.md#session-check) on an authorized host with `.venv/bin/python -m workshop session` once Python is ready. Stop on conflicts or unknown values.

## Prepare Python

The [project](../pyproject.toml) uses `offline = true` and `python-downloads = "never"`. Install Python 3.12.x first. [uv.lock](../uv.lock) lists versions without the actual packages.

**An empty uv cache needs preparation elsewhere.** The project has no automatic cache bootstrap. On a setup machine without footage or private material, stage packages matching this checkout's lockfile in a dedicated uv cache. Prefer the same Apple silicon platform, Python 3.12.x and uv version. Move the cache to the new Mac and point [UV_CACHE_DIR](https://docs.astral.sh/uv/reference/environment/#uv_cache_dir) at it. The repository's `cache/` serves a different purpose.

One way to stage the cache is to copy only `pyproject.toml` and `uv.lock` from this checkout to an empty directory on an approved, networked setup machine with Python 3.12.x. From that directory, use a new dedicated cache. The following example is based on [uv configuration](https://docs.astral.sh/uv/concepts/configuration-files/) and [sync options](https://docs.astral.sh/uv/reference/cli/#uv-sync). It has not been exercised on a fresh Mac.

```bash
uv sync --frozen --no-config --no-python-downloads --no-install-project --cache-dir "$HOME/film-me-uv-cache"
```

`--no-config` skips persistent configuration, including offline mode. Use it only in the separate setup directory where package downloads are permitted. After uv exits, transfer the complete cache with links intact, without the virtual environment. On the target Mac, if you put it under the same name, run `export UV_CACHE_DIR="$HOME/film-me-uv-cache"` in the shell you will use. For missing packages, return to the setup environment.

From the Film Me project root on the offline Mac run

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

The first command stops if packages are missing. The second opens [CLI help](../workshop/README.md). For local transcription separately stage `mlx-community/whisper-large-v3-mlx` in the Workshop account’s [Hugging Face Hub cache](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache). Use `HF_HUB_CACHE` or its default `$HF_HOME/hub`, normally `~/.cache/huggingface/hub`. Keep only the required model data and its internal links when moving a cache. Leave credentials behind. Workshop transcribes offline.

### For original graphics

Caption styling and composition of existing images can stay local. New TSX or HTML needs a [disposable offline VM](../workshop/renderer/README.md) with no network device, host folders, host sockets or footage. Prepare Node.js 20+, a render browser, FFmpeg with `prores_ks`, Korean fonts and the files and dependencies from `workshop/renderer`. Remotion 4.0.550 and React 19.3.1 are pinned.

Never render Director code on the host, even with dependencies installed. The development setup still lacks the browser and VM. HyperFrames for HTML needs separate version and rights review and installation inside the VM.

## Add your sources

Use a separate directory per film so your request can name a clear scope. Production reads originals in place. Make your own backup.

```text
input/
└── harbor/
    ├── harbor-01.mov
    ├── harbor-02.mov
    └── harbor-photo.jpg
```

## Make the first request

Open a Codex Astra 6.3 xhigh Coordinator session in the Film Me project in Orca. Only this Coordinator may start a new Run.

```text
$film-flow
Use Film Flow v1.3.0 for this new Run.

Use the videos and photos in input/harbor/ for a film about a day with friends.
Keep the bit where my friend asks a question and walks out of frame.
I want to compare two Pilots of the same event before choosing a Director.
I'll select the leads locally. Mask everyone else.
Graphics are optional. Use them only after selection if a scene needs them.
Ask before sending material to an external model or incurring a charge.
```

Before opening footage, agree on scope, models, media, faces, voices, delivery and cost. It is fine to leave duration open. Distinguish required effects from optional ones. Ask if a required effect is unavailable. The Director may replace or omit an optional one. Follow [the harbor film](workflow.md#the-harbor-film) to delivery.

**Protected is the default.** If you need enforced isolation, use only Protected. Otherwise you can explicitly request Personal for a new Run. Other processes on the account may access originals and other sessions’ files. Controls on network destinations and fully blind comparisons cannot be guaranteed. Masking can miss faces and sensitive sounds. Copies already seen cannot reliably be recalled.

For Personal add “Use Personal for this new Run. Give each candidate only the same masked event and the approved sound.” The request alone authorizes no transfer. In your own terminal [start, register and approve](../workshop/README.md#personal). The Coordinator verifies actual recipients before binding and sharing. Both modes retain the three film decisions.

## Isolation and playback

The first two checks below cover Protected. Playback applies to both modes.

| When | What to confirm | If uncertain |
| --- | --- | --- |
| Before creating a Run | You and the operator inspect actual permissions, mounts and network policy. Block originals, private folders and other roles' files for every session including the Coordinator. Allow only approved model connections. Confirm the same Director session can resume | Hold creation. Consent and different folders alone cannot establish isolation |
| After creation, before any Run operation | Personally record policy IDs and times in `work/film-flow/RUN_ID/private/boundary.json`. Replace `jeju` in the [example](workspace.md#boundary-record) with your Run ID. Models cannot read or write this file | Hold Ingest. A record cannot enforce isolation |
| First released copy at Discover | The assigned session actually watches and listens. Identify silent sources separately | Record `시청하지 못함` and stop all dependent work if required picture or sound is unavailable |

Orca isolation and playback remain unconfirmed. Do not create a test Task or trial Run. Recheck [Protected boundaries](workspace.md#changing-roles) or [Personal permissions](workspace.md#personal-workspace) when roles change and before follow-ups.

## Reference records before Edit

The development environment completed [the ten-work study](references.md). An authorized person should confirm edition and coverage from the existing `research/references/README.md` or equivalent records. These records and the 61 cards stay private.

Reuse complete research for the same edition. If coverage is missing or cannot be confirmed, hold Edit and address the missing evidence first. The Director chooses whether to use a card. Never forward an entire personal archive to a model.

## What you do yourself

1. **Protected** · Confirm isolation for each role and write the [boundary record](workspace.md#boundary-record) in your own terminal.
2. Play the originals locally. Select protagonists, mark missed people and sensitive speech. Personal batch consent can allow tracked masked picture and specified sound without certifying a full viewing. Explicit holds remain. Plan enough time for long sources.
3. **Protected** · Bind packets to actual sessions and grant only the material needed. **Personal** · Review the proposed roles, models and intervals in the terminal. Approve new slots separately when scope changes.
4. Read and register any note or story crossing to another session.
5. For graphics, choose materials, transfer the bundle to the VM and inspect the result before accepting it.
6. Decide on the Pilot, full `preview.mp4` and exact `master.mp4`. Watch and hear the last two in full.

See [registration and review](../workshop/README.md#registration-and-first-review) for commands.

## Resume interrupted work

Use the original owner, workspace and Film Flow version. Replace `RUN_ID` with your identifier and check the [resume conditions](workspace.md#resume-a-run).

```text
$film-flow

Resume the existing RUN_ID.
Read the last state and reason for stopping in run.json first.
```

Consult [Workshop recovery](../workshop/README.md#when-work-stops). Keep the mode fixed. In Personal check `guard status`, bindings and source versions first. [Withdraw a slot or stop](../workshop/README.md#personal) if needed. Never resume a closed authorization. For failed output see the [retry rules](delivery.md).
