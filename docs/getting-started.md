# Getting started on a Mac

**English** · [한국어](getting-started.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Prepare Film Me v1.4.0 once, then make every film from chat. Go straight to [your first request](#make-the-first-request) if the tools are ready. A **Run** holds the work and records for one film.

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
| Selected `film-flow` v1.4.0 | Roles, stages and decisions |
| Orca with the Film Me project, `orca-cli` and `orchestration` skills | Model sessions |
| Astra 6.3 xhigh for the Coordinator and at least one Director model | [Assignments](models.md#model-assignments) |

### As needed

| Goal | Prepare |
| --- | --- |
| Transcribe speech locally | MLX Whisper large v3 |
| Draw TSX or HTML | [Offline render VM](#for-original-graphics) |
| Use personal direction or reference cards | `style/DIRECTION.md`, `style/REFERENCE_PLAYBOOK.md`, `research/` |
| Use collected materials | `workshop/materials/` |
| Read external skill originals | Check the terms and version in each skill directory. The [project guides](skills.md#what-a-clone-contains) work without them |

The bilingual moment template is the only public guide under `style/`. The [v1.2.0 tag](https://github.com/soom-kang/film-me/tree/v1.2.0/style) contains the original `MOMENT.md`. You can use the kit and draw new graphics without private style files. Neither cloning nor syncing restores personal files, models or the global skill.

## Prepare in order

Prepare the tools, select Film Flow and prepare Python. Add optional tools only when a film needs them. Making a film after this needs no terminal.

## Connect Film Flow

1. Install [Film Flow](https://github.com/soom-kang/film-flow) v1.4.0 globally or in the project. Film Me and Film Flow must both be v1.4.0, with workflow v7, contract `1.4` and engine `6`. Preserve earlier versions separately for existing Runs.
2. Open the Film Me project in Orca with a `gpt-6.3-astra xhigh` Coordinator. The Coordinator checks the session information Orca provides. If the model or effort cannot be read, it keeps your brief and tells you which session is needed. You never look up or enter a session ID.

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

Open a Codex Astra 6.3 xhigh Coordinator session in the Film Me project in Orca. Only this Coordinator may start a new Run. Name the folder and the film you want.

```text
$film-flow Make the first episode from input/harbor/.
Keep the bit where my friend asks a question and walks out of frame.
Blur only my face and keep the location sound.
```

That is enough to begin. If no Director is named and both candidates are available, the first reply looks like this.

> Two Directors will cut the same scene from the folder you named. I'll apply the face blur and keep the location sound. Scenes and sound needed for the edit may be sent to the production model providers. I'll show you both Pilots when they are ready.

Work starts without waiting for a reply to that notice. Say more only if it matters to you.

| To control | Add something like |
| --- | --- |
| The Director | “Opus directs this one.” You get one Pilot instead of two |
| What models may see | “Leave out `harbor-02.mov`.” “Don't send anything to an outside model” |
| A blur | “Blur the man in the red jacket when he walks past” |
| Required and optional effects | “The route map is a must. Other graphics are optional” |
| Length | “Around five minutes.” Without this, the story sets the length |

Limits apply before work is assigned. If one makes a task impossible, only that limitation is explained. You will also be asked when a path is ambiguous or unreadable, when a required scene is missing or when nothing in the folder can be used. Unsupported or damaged files are left out and counted for you.

Extra cost, publishing, sharing outside the production and a change of named model always need your decision. Follow [the harbor film](workflow.md#the-harbor-film) to delivery.

## Continue or start again

```text
$film-flow Carry on with the harbor film.
```

The Coordinator reconnects unfinished work under the film's original version and contract. It does not send a running request twice.

```text
$film-flow Make it again from the same footage.
```

This starts a new film once the earlier request has finished or been cancelled. Only the source paths and direction notes carry over. Earlier decisions, frozen edits and permissions stay with the old Run. See [resume conditions](workspace.md#resume-a-run).

## Resume only: contracts 1.0–1.3

Everything below concerns a Run started before v1.4.0. Keep its original owner, workspace, Film Flow version and recorded mode. A new film needs none of these steps.

![Prepare the tools, confirm isolation before creating a Run, record it before Ingest and watch the protected copy at Discover.](figures/setup.svg)

[Full-size figure](figures/setup.svg) · [HTML source](figures/setup.html)

### Isolation and playback

The first two checks cover Protected. Playback applies to both 1.3 modes.

| When | What to confirm | If uncertain |
| --- | --- | --- |
| Before any session continues | You and the operator inspect actual permissions, mounts and network policy. Block originals, private folders and other roles' files for every session including the Coordinator. Allow only approved model connections. Confirm the same Director session can resume | Hold work. Consent and different folders alone cannot establish isolation |
| Before a Run operation | Keep policy IDs and times current in `work/film-flow/RUN_ID/private/boundary.json`. See the [example](workspace.md#boundary-record). Models cannot read or write this file | Hold the operation. A record cannot enforce isolation |
| First released copy a session opens | The assigned session actually watches and listens. Identify silent sources separately | Record `시청하지 못함` and stop all dependent work if required picture or sound is unavailable |

Recheck [Protected boundaries](workspace.md#changing-roles) or [Personal permissions](workspace.md#personal-workspace) when roles change and before follow-ups. In Personal check `guard status`, bindings and source versions first. [Withdraw a slot or stop](../workshop/README.md#personal) if needed. Never resume a closed authorization.

### Reference records before Edit

These contracts hold Edit until an authorized person confirms edition and coverage of [the ten-work study](references.md) from the existing `research/references/README.md` or equivalent records. These records and the 61 cards stay private.

Reuse complete research for the same edition. If coverage is missing or cannot be confirmed, address the missing evidence first. The Director chooses whether to use a card. Never forward an entire personal archive to a model.

### What you do yourself

1. **Protected** · Confirm isolation for each role and maintain the [boundary record](workspace.md#boundary-record) in your own terminal.
2. Play the originals locally. Select protagonists, mark missed people and sensitive speech. Personal batch consent can allow tracked masked picture and specified sound without certifying a full viewing. Explicit holds remain.
3. **Protected** · Bind packets to actual sessions and grant only the material needed. **Personal** · Review the proposed roles, models and intervals in the terminal. Approve new slots separately when scope changes.
4. Read and register any note or story crossing to another session.
5. For graphics, choose materials, transfer the bundle to the VM and inspect the result before accepting it. Location name suggestions need `gazetteer.tsv` in the Run's `private/`.
6. Decide on the Pilot, full `preview.mp4` and exact `master.mp4`. Watch and hear the last two in full.

See [registration and review](../workshop/README.md#registration-and-first-review) and [Workshop recovery](../workshop/README.md#when-work-stops) for commands, and the [retry rules](delivery.md#attempts-and-recovery) for failed output.
