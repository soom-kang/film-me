# Architecture

**English** · [한국어](architecture.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Who stops an edit before approval? Who turns a cut into a frame? The answer depends on which of four jobs you mean. For a scene-by-scene example, follow [the harbor film](workflow.md#the-harbor-film). For an effect, use the [feature guide](#feature-guide).

![Orca hosts the sessions. Film Flow coordinates them, Film Me makes the edit visible, and you approve it.](figures/architecture.svg)

[Full-size figure](figures/architecture.svg) · [HTML source](figures/architecture.html)

| Part | Responsibility | At the harbor |
| --- | --- | --- |
| Orca | Run separate agent sessions | Open a Director session |
| Film Flow | Set the order of work and who may proceed | Hold the full edit until you choose a direction |
| Film Me | Register, protect, transcribe, preview and render footage | Locate the question and play the cut |
| You | Decide on the direction, edit and finished file | Decide how long to stay on the empty pier |

New TSX or HTML artwork needs one additional environment, an offline **render VM** with no footage. You move the job and result yourself.

## How Film Flow connects to Film Me

Open the Film Me project in Orca and invoke `$film-flow`. The Coordinator follows the selected skill from the separate Film Flow repository. A Director chooses the shots and cuts in a separate session, even when both roles use the same model.

**The harness is the workspace Film Me gives the Director.** The Director can use a material you share, adapt it, draw something new or leave the shot alone. Cuts go in `edit.json` and drawings in `gfx/`. Workshop processes the request. The Director watches the permitted result and revises the edit. Even a [guide search](skills.md#send-a-guide-to-the-director) reaches only the material you sent.

| Responsibility | Location | Details |
| --- | --- | --- |
| Roles, stages, approvals | Selected `film-flow` v1.3.0 | [Skill](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/SKILL.md) · [Stages](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/references/stages.md) · [Handoff](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/references/handoff.md) |
| Coordinator, Director and Audience | Separate Orca sessions | [Roles](models.md) |
| Ingest, protection, editing, export | Local `workshop/` | [CLI](../workshop/README.md) · [Entry point](../workshop/__main__.py) |
| Write permissions | Project rules | [AGENTS.md](../AGENTS.md) |

A **Run** is the work and record for one film. New Runs require skill `1.3.0`, workflow `v7`, Workshop contract `1.3`, engine `5` and a fixed mode. The isolation and handoff examples cover Protected. In [Personal](../workshop/README.md#personal), shared access requires risk acceptance, explicit local inputs and batch approval before scoped delivery. Workshop compares `run.json` with [core.py](../workshop/core.py).

### Where the files live

| Location | Contents and access |
| --- | --- |
| `input/` | Originals for you and local Workshop only |
| `work/film-flow/RUN_ID/` | Film records. Each session has a specific assignment |
| `packets/` inside the Run | A packet holds copies you permit one session to use |
| `pilot/` and `revisions/` | Edit inputs. Each author works in their own folder |
| `private/` | Protection decisions, excerpts, previews and frozen inputs for you and Workshop |
| `output/film-flow/RUN_ID/r01/a01/master.mp4` | First output attempt (`a01`) of the first revision (`r01`) |

A **release** singles out a file for one session within an existing grant. Workshop delivers a copy to that session's packet. See the [workspace](workspace.md) and [delivery steps](../workshop/README.md#grant-release-and-deliver).

## Six parts of the project

![Six project layers from foundations and viewing to materials and the production engine.](figures/layers.svg)

[Full-size figure](figures/layers.svg) · [HTML source](figures/layers.html)

The labels P1–P6 describe how the project was built. P1 and P2 in the [skill guides](skills.md) and kit refer to a separate v1.2 feature sequence. A film follows [nine stages](workflow.md).

| Layer | Contents |
| --- | --- |
| P1 | Project foundations |
| P2 | Taste and playback |
| P3 | Local skills |
| P4 | Initial reference study |
| P5 | Editing materials |
| P6 | Production engine |

## Follow one scene

Workshop assigns each harbor source an ID and version in `sources.json` and masks everyone. On your own machine, look at the original and choose whom to show. In the harbor example the Director is still undecided, so the Coordinator records the moment the friend asks a question and leaves, using a permitted protected copy. The winning Director brings that moment into the film.

When making a preview, Workshop **freezes** the tracks, orientation, place names, skin regions and edit inputs together. The Director can use only the intervals, faces and sound released to that session. The preview stays in `private/`. Even the Director needs a released copy. After approval, Workshop renders from the frozen inputs and originals without detecting faces again. Revoked permission, stricter protection or a tool change stops output.

## After the first approval

Model sessions do not run Workshop directly. They write requests or files. The Coordinator relays values and receives IDs and status. Here is how a Pilot becomes the first excerpt.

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

## Follow an original graphic

1. The Director writes `gfx/lamp/index.tsx` and `requests/q07.json`. The Coordinator passes on `q07`.
2. You run `gfx export` to freeze the source and kit. Workshop assigns a [separate job ID](../workshop/gfx.py), here `j01`. Carry the bundle into the VM.
3. The VM returns a silent transparent clip and a receipt. Bring both back.
4. Inspect the result for `j01` and accept it with `gfx accept`. The Coordinator relays its ID and status.
5. The Director places `j01` in `edit.json` and requests a `range` to hear the surrounding conversation.

Only the VM runs the Director's code. Workshop re-encodes the returned image layer. Workshop draws captions and place names from confirmed dialogue and public labels.

Compositing starts on **already masked frames**. Preview generation computes and freezes the person outline and target positions in `private/`. Master reuses these and the accepted frames without running graphic code or finding outlines again.

## Feature guide

Only newly drawn graphics need the render VM. The Python CLI, VM path, compositing and editing still lack a real-film demonstration.

| Goal | Command or field | Tool | VM | Limit |
| --- | --- | --- | --- | --- |
| Hide bystanders | `guard scan`, `guard review` | FilmVision | No | Inspect reflections, backs, crowds and distant faces |
| Locate dialogue | `transcribe` | MLX Whisper large v3 | No | Stage the model first and listen to the recording |
| Correct orientation | `orient` | FilmVision | No | Require visible evidence |
| Align cameras | `clock` | Python | No | Match a sound or action |
| Cut picture and sound | `edit.json` | Python, FFmpeg | No | Recorded dialogue and ambience only |
| Convert HDR | HLG, PQ input | FFmpeg | No | One conversion from source to SDR Rec.709 |
| Zoom or change rhythm | `zoom`, `cadence`, `speed` | Python, FilmVision | No | 24, 25 or 30 fps cadence inside a 30 fps delivery |
| Style dialogue or labels | `captions`, `titles`, `style_ref` | FFmpeg | No | Workshop controls speech timing and public labels |
| Soften skin | `skin` | FilmVision | No | Only the permitted protagonist's face |
| Layer existing artwork | `overlays` with `source` | Python, FFmpeg | No | Register transparent PNG or alpha MOV and protect anyone in it |
| Draw a new graphic | `gfx export`, `gfx accept` | Remotion or HyperFrames, FFmpeg | Yes | Up to 900 frames. Install HyperFrames separately in the VM |
| Place art behind a person or follow a target | `behind_person`, `follow` | FilmVision, FFmpeg | For new art | Up to 30 seconds. Stop on a lost outline or target |
| Animate a frame or show two angles | `moving_frame`, `split` | Python, FFmpeg | No | Align clocks for simultaneous action |
| Cut through a drawn shape | `matte_transition` | FFmpeg | Yes | Needs an accepted graphic and two cuts overlapping in a `dissolve` |
| Preview and deliver | `preview`, `master` | Python, FFmpeg, FilmVision | No | Approval 2 before a 1920×1080, 30 fps Master |

A separate vertical 9:16 delivery, stabilization, third-party LUTs, target LUFS normalization, object occlusion and background reconstruction are outside the contract. See [edit fields](../workshop/README.md#editjson), [protection](../workshop/protected.py), [composition](../workshop/compose.py), [lettering](../workshop/lettering.py) and [graphics](../workshop/gfx.py).

## Local tools

Python handles contracts, timing, grants, revocation and caches. FFmpeg decodes, converts color, composites, mixes and encodes. FilmVision is a small Swift tool built on Vision and Core Image for tracking, masking, skin treatment, orientation, zoom, silhouettes and target positions. It runs offline without identifying people. MLX Whisper transcribes Korean. Only a TSX (Remotion) or HTML (HyperFrames) graphic leaves this machine for the offline VM.

## Access boundaries

- Only you and local Workshop handle originals, tracking coordinates, location data and original filenames.
- In Protected each model, including the Coordinator, needs enforced isolation and sees only its own released copies. Stop before access if isolation fails.
- Record the [boundary](workspace.md#boundary-record) before any Workshop action on a v1.2.0 or v1.3.0 Protected Run. Never execute the Director's code on the host.
- Approve transfers separately by model and material. Charges and publication each require their own approval.

See the [protection contract](../workshop/README.md#protection-contract). Actual Orca picture and sound access remains unconfirmed. If either is unavailable during real work, stop that task and its dependents. Do not stage a trial Run.
