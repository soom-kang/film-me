# Architecture

**English** · [한국어](architecture.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Who stops an edit before you choose a direction? Who turns a cut into a frame? The answer depends on which of four jobs you mean. For a scene-by-scene example, follow [the harbor film](workflow.md#the-harbor-film). For an effect, use the [feature guide](#feature-guide).

| Part | Responsibility | At the harbor |
| --- | --- | --- |
| Orca | Run separate agent sessions | Open a Director session |
| Film Flow | Set the order of work and assign it | Hold the full edit until you choose a direction |
| Film Me | Read, transcribe, preview and render footage locally | Locate the question and play the cut |
| You | Ask in chat. Decide on the Pilot, full preview and final file | Decide how long to stay on the empty pier |

New TSX or HTML artwork needs one additional environment, an offline **render VM** with no footage.

## How Film Flow connects to Film Me

Open the Film Me project in Orca and invoke `$film-flow`. The Coordinator follows the selected skill from the separate Film Flow repository. A Director chooses the shots and cuts in a separate session, even when both roles use the same model.

**The harness is the workspace Film Me gives the Director.** The Director can use a material, adapt it, draw something new or leave the shot alone. Cuts go in `edit.json` and drawings in `gfx/`. Workshop processes the request. The Director inspects the edited samples and revises the edit.

| Responsibility | Location | Details |
| --- | --- | --- |
| Roles, stages, decisions | Selected `film-flow` v1.4.1 | [Skill](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/SKILL.md) · [Stages](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/references/stages.md) · [Handoff](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/references/handoff.md) |
| Coordinator, Director and optional roles | Separate Orca sessions | [Roles](models.md) |
| Input, editing, effects, export | Local `workshop/` | [CLI](../workshop/README.md) · [Entry point](../workshop/__main__.py) |
| Write permissions | Project rules | [AGENTS.md](../AGENTS.md) |

A **Run** is the work and record for one film. A new Run uses skill `1.4.1`, workflow `v7`, Workshop contract `1.4` and engine `6`, and has no mode. Existing Runs keep the contract they started with.

### Inside a new Run

You stay in chat. The Coordinator opens the film and assigns work with two Workshop commands.

```bash
.venv/bin/python -m workshop start --run ID [--restart OLD] PATH...
.venv/bin/python -m workshop task --run ID --file FILE
```

1. `start` opens the film and reads only the paths you named. It records the contract, owner, workspace and film once. File locations, lengths, tracks and frame times are gathered as the edit needs them. `--restart OLD` makes the same film again under a new ID after the old work has finished or been cancelled.
2. `task` records the role, session, instructions and permitted picture and sound intervals. Workers use [`observe`](../workshop/README.md#observe) for assigned sources, the Director's current edit or the Audience's one preview. The whole folder is never sent in bulk.
3. Each request remembers the source and edit versions it used. If either changes, its late result is not applied to the edit. A waiting or running request is reconnected, never sent twice.

See the [Workshop guide](../workshop/README.md) for the commands and formats.

### Where the files live

| Location | Contents |
| --- | --- |
| `input/` | Read-only originals |
| `work/film-flow/RUN_ID/` | Film records, edits and requests |
| `cache/` | Files that can be made again |
| `output/film-flow/RUN_ID/` | Delivered files. Earlier files stay intact |

## Six parts of the project

![Six project layers from foundations and viewing to materials and the production engine.](figures/layers.svg)

[Full-size figure](figures/layers.svg) · [HTML source](figures/layers.html)

The labels P1–P6 describe how the project was built. P1 and P2 in the [skill guides](skills.md) and kit refer to a separate v1.2 feature sequence. A film follows its own [workflow](workflow.md).

| Layer | Contents |
| --- | --- |
| P1 | Project foundations |
| P2 | Taste and playback |
| P3 | Local skills |
| P4 | Initial reference study |
| P5 | Editing materials |
| P6 | Production engine |

## One edit, from Pilot to final file

Pilot, excerpts, full preview and final file use the same edit data. For a preview Workshop **freezes** the source versions, chosen ranges and frame times, effects, audio, captions and graphics together. After you approve the preview, the final file is rendered from that frozen edit.

Frame times come from the source timeline. Variable frame rate footage keeps its own times instead of an average. A still photo lasts as long as the edit says.

If a source file is found to have changed, only the cuts that used it lose their frame times, effects, cached files and later decisions. You see the affected Pilot or preview again. This relies on file metadata, so a replacement with identical metadata may go unnoticed.

## Face blur

The default is no effect. A blur you ask for is one item in that cut's `effects` list in `edit.json`.

```json
{"type":"face_blur","target":"left_person","start_ms":0,"end_ms":1800}
```

- Time zero is the first displayed frame of the cut after any speed change. The start is included and the end is not. For a normal-speed cut that begins at source second 10, this covers source seconds 10 up to 11.8.
- Positions refer to the picture after rotation and before cropping, so crop and zoom move the blur with the person.
- Tracking runs only for the requested interval. If it is unreliable, the Director uses another shot or framing. You are asked only when a required shot cannot be saved.

The blur belongs to the finished film. It does not anonymize the material a model sees while working.

## Original graphics

The Director writes source under `gfx/` and requests a render. Only the VM runs that code. It returns a silent transparent image layer, and Workshop places it over the cut. Captions and place names are drawn by Workshop from confirmed dialogue and public labels. If no VM is available, an optional drawing is left out and a missing required effect is reported to you.

## Feature guide

Only newly drawn graphics need the render VM. The Python CLI, VM path, compositing and editing still lack a real-film demonstration.

| Goal | Field or operation | Tool | VM | Limit |
| --- | --- | --- | --- | --- |
| Blur a requested face | `effects` with `face_blur` | FilmVision | No | Can miss reflections, backs, crowds and distant faces |
| Inspect a short range | `observe` | FFmpeg | No | Up to 30 seconds and 48 frames per request. Samples can miss short actions |
| Locate dialogue in a permitted interval | `observe --sound --transcribe` | MLX Whisper large v3 | No | Needs the local model. A transcript cannot establish voice quality |
| Correct orientation | Rotation metadata or a stated rotation | Workshop | No | Applies to the cuts in use |
| Align cameras | `clock` | Python | No | Match a sound or action |
| Cut picture and sound | `edit.json` | Python, FFmpeg | No | Recorded dialogue and ambience only |
| Convert HDR | HLG, PQ input | FFmpeg | No | One conversion from source to SDR Rec.709 |
| Zoom or change rhythm | `zoom`, `cadence`, `speed` | Python, FilmVision | No | 24, 25 or 30 fps cadence inside a 30 fps delivery |
| Style dialogue or labels | `captions`, `titles`, `style_ref` | FFmpeg | No | Caption times follow the recorded speech. Titles take up to two lines and 80 characters |
| Layer existing artwork | `overlays` with `source` | Python, FFmpeg | No | Transparent PNG or alpha MOV |
| Draw a new graphic | `gfx/` source | Remotion or HyperFrames, FFmpeg | Yes | Up to 900 frames. Install HyperFrames separately in the VM |
| Place art behind a person or follow a target | `behind_person`, `follow` | FilmVision, FFmpeg | For new art | Up to 30 seconds. Stops on a lost outline or target |
| Animate a frame or show two angles | `moving_frame`, `split` | Python, FFmpeg | No | Align clocks for simultaneous action |
| Cut through a drawn shape | `matte_transition` | FFmpeg | Yes | Needs a finished graphic and two cuts overlapping in a `dissolve` |
| Preview and deliver | `preview`, `master` | Python, FFmpeg, FilmVision | No | The final file follows preview approval, 1920×1080 at 30 fps |

Skin treatment (`skin`) belongs to earlier contracts and is rejected in 1.4. A separate vertical 9:16 delivery, stabilization, third-party LUTs, target LUFS normalization, object occlusion and background reconstruction are not supported. See [edit fields](../workshop/README.md#editjson), [composition](../workshop/compose.py), [lettering](../workshop/lettering.py) and [graphics](../workshop/gfx.py).

## Local tools

Python handles contracts, timing, requests and caches. FFmpeg decodes, converts color, composites, mixes and encodes. FilmVision is a small Swift tool built on Vision and Core Image for tracking, blurring, zoom, silhouettes and target positions. It runs offline without identifying people. MLX Whisper transcribes Korean. Only a TSX (Remotion) or HTML (HyperFrames) graphic leaves this machine for the offline VM.

## Boundaries

- Originals are read-only. Input stays within the paths you named, without following links that lead outside them.
- Scenes and sound an assignment needs may reach that model's provider. The first reply says so once. Limits you state on folders, scenes, models or external transfer are applied before assignment.
- Extra cost, publication, sharing outside the production and a change of named model each need your explicit decision.
- The Director's code never runs on the host.

Picture and sound access in Orca remains unconfirmed. If a worker cannot see or hear a required range, that gap is reported.

## Resume only: contracts 1.0–1.3

The rest of this page applies only to a Run started before v1.4.0. Keep its original skill, owner, workspace, contract and recorded mode. The earlier skill is preserved at its [v1.3.0 tag](https://github.com/soom-kang/film-flow/tree/v1.3.0/skills/film-flow).

![Orca hosts the sessions. Film Flow coordinates them, Film Me makes the edit visible, and you approve it.](figures/architecture.svg)

[Full-size figure](figures/architecture.svg) · [HTML source](figures/architecture.html)

A 1.3 Run uses engine `5` and a fixed Protected or Personal mode. Workshop compares `run.json` with [core.py](../workshop/core.py). `packets/` holds copies you permit one session to use. `private/` holds protection decisions, excerpts, previews and frozen inputs for you and Workshop. A **release** singles out a file for one session within an existing grant. See the [workspace](workspace.md#resume-only-contracts-1013) and [delivery steps](../workshop/README.md#grant-release-and-deliver).

### After the first approval

Model sessions do not run Workshop directly. They write requests or files. The Coordinator relays values and receives IDs and status.

| Step | Who | Input | Result |
| --- | --- | --- | --- |
| 1 | Coordinator | Your words of approval | Approval 1 in `run.json` and a short follow-up without film content |
| 2 | Coordinator | The Director's question and Orca's session record | Confirm the Pilot author and record `director` in `run.json` |
| 3 | You | Confirmed session and enforced isolation | Updated boundary record, fresh packet and grant for `r01` alone |
| 4 | Workshop | Released asset IDs | Protected copies in `packets/` |
| 5 | Director | Copies and your decision | `story.md`, `edit.json` in `revisions/r01/` and a requested interval |
| 6 | Workshop | The exact `range` relayed by the Coordinator | Excerpt in `private/` and its ID |
| 7 | Workshop | Authorized release | A copy of the excerpt in the Director's packet |

Pilot permissions expire at the handoff. Stop at step 2 if the session changed or its identity is uncertain. See [renew access](../workshop/README.md#renew-access-after-approval-1).

### Follow an original graphic

1. The Director writes `gfx/lamp/index.tsx` and `requests/q07.json`. The Coordinator passes on `q07`.
2. You run `gfx export` to freeze the source and kit. Workshop assigns a [separate job ID](../workshop/gfx.py), here `j01`. Carry the bundle into the VM.
3. The VM returns a silent transparent clip and a receipt. Bring both back.
4. Inspect the result for `j01` and accept it with `gfx accept`. The Coordinator relays its ID and status.
5. The Director places `j01` in `edit.json` and requests a `range` to hear the surrounding conversation.

Compositing starts on already masked frames. Preview generation computes and freezes the person outline and target positions in `private/`. Master reuses these without running graphic code or finding outlines again. Revoked permission, stricter protection or a tool change stops output.

### Access boundaries

- Only you and local Workshop handle originals, tracking coordinates, location data and original filenames.
- In Protected each model, including the Coordinator, needs enforced isolation and sees only its own released copies. Stop before access if isolation fails.
- Keep the [boundary record](workspace.md#boundary-record) valid before any Workshop action on a v1.2.0 or v1.3.0 Protected Run.
- Approve transfers separately by model and material.

`guard scan`, `guard review` and `orient` belong to these contracts. See the [protection contract](../workshop/README.md#protection-contract).
