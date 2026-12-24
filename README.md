![Film Me. A lighthouse at sunset through the window of a coastal train.](docs/film-me.png)

# Film Me

**English** · [한국어](README.ko.md) · [Guide](docs/README.md)

**Film Me is the macOS filmmaking harness for [Film Flow](https://github.com/soom-kang/film-flow).** Together they turn your travel footage and everyday photos into a Korean-language vlog. Film Flow assigns the work and sets the approval points. A dedicated AI Director chooses the shots and decides where to cut. Film Me provides the local tools to try the edit, protect people in the frame and render the film.

You choose the direction, approve the full edit and watch the exact file you accept. The default delivery is one `master.mp4` at 1920×1080, 30 fps, with the dialogue and ambient sound you recorded.

## Start with a scene

A friend asks a question and walks out of frame. Do you cut to a reaction or stay on the empty pier for another beat? [Follow the harbor film](docs/workflow.md#the-harbor-film) from two different Pilots to the last sound in the Master.

| What do you want to know? | Open |
| --- | --- |
| How does Film Flow direct Film Me? | [Architecture and handoffs](docs/architecture.md#how-film-flow-connects-to-film-me) |
| Which model handles each job? | [Models and effort](docs/models.md#model-assignments) |
| Can I change captions, draw a route or track a person? | [Tools and limits](docs/architecture.md#feature-guide) |
| What do I need on another Mac? | [Setup](docs/getting-started.md#installation-guide) |
| What comes with the repository? | [Clone contents](docs/skills.md#what-a-clone-contains) · [All 27 skills](docs/skills.md#all-27-skills) |

**Film Me v1.3.0 includes 27 project guides and 27 corresponding skill directories.** You can [share a guide with the Director](docs/skills.md#send-a-guide-to-the-director) without running any bundled scripts.

## How a film is made

![Film Flow coordinates separate Orca sessions. Film Me renders local requests and returns only permitted copies.](docs/figures/architecture.svg)

[Full-size figure](docs/figures/architecture.svg) · [HTML source](docs/figures/architecture.html)

The Coordinator runs Film Flow in Orca. A separate Director writes the story and `edit.json`. Workshop reads the edit, handles the original files locally and makes previews. Your permissions determine which copies each session can see.

| Stages | What happens | Your decision |
| --- | --- | --- |
| Brief → Ingest → Discover | Agree on scope, protect the sources and watch the permitted footage. | Who can see and hear what |
| Story → Pilot | A named Director cuts one sample, or two candidates edit the same event independently. | **1** · Director and direction |
| Edit → Polish → Review | The same Director finishes the edit. A fresh Audience watches the first safe full preview once. | **2** · Exact preview and output settings |
| Master | The Coordinator asks Workshop to render the approved revision. | **3** · Accept the exact file you watched and heard |

## Set up a Mac

For new Runs, pair Film Me with [Film Flow v1.3.0](https://github.com/soom-kang/film-flow/releases/tag/v1.3.0), workflow v7, Workshop contract `1.3` and engine `5`. Confirm Orca loaded the project or global Skill at v1.3.0. Keep [existing Runs](workshop/README.md#earlier-contracts) on their original versions.

On Apple silicon, prepare Python 3.12.x, uv, the locked packages in a local cache, ffmpeg-full, ffplay and Swift. [Select the skill and prepare the offline environment](docs/getting-started.md#connect-film-flow). From the repository root, run

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

CLI help confirms availability only. Open Film Me in Orca with an Astra 6.3 xhigh Coordinator. Agree on the Brief and [choose a mode](docs/getting-started.md#make-the-first-request) before opening footage.

- **Protected** is the default. Confirm enforced isolation for every role before creating a Run. Otherwise stay at the Brief. Write the [boundary record](docs/workspace.md#boundary-record) before Ingest.
- **Personal** requires your explicit choice for your own footage on a trusted Mac. Other processes may reach private files. Network isolation and blind review cannot be guaranteed. [Start and register selected inputs in your terminal](workshop/README.md#personal), then approve the recipients, models, picture and sound for this Run. Revoke access or stop the Run to end further sharing.

Keep originals under `input/`. Local transcription requires MLX Whisper large v3. A new TSX or HTML graphic also requires an [offline render VM](workshop/renderer/README.md).

## What the Director can change

- **Timing and sound.** Hold the empty pier and let the waves continue over the next shot. Choose framing, zoom, half speed or a 24, 25 or 30 fps cadence within the 30 fps film.
- **The image.** Choose caption styling, place names, subtle skin treatment, a moving frame, two synchronized angles or a title behind a person. Workshop applies orientation once and maintains the privacy mask.
- **Original graphics.** Adapt a kit example, draw a lighthouse from scratch or leave the shot alone. Only an isolated VM executes the code. You inspect the silent transparent result before it enters the edit. Saving it as a template requires a separate decision.

The original [reference study](docs/references.md) covered 10 works and produced 61 private cards. Confirm coverage before Edit. Card use is optional. Record observations of new footage in [moment notes](style/MOMENT.md).

## Read by topic

| Area | Guides |
| --- | --- |
| Direction | [Creative decisions](docs/creative-direction.md) · [Materials and reuse](docs/materials.md) · [References](docs/references.md) |
| Production | [Nine stages](docs/workflow.md) · [Roles](docs/models.md) · [Approvals and retries](docs/delivery.md) |
| Engineering | [Workspace](docs/workspace.md) · [Catalog](docs/skills.md) · [Workshop CLI](workshop/README.md) · [Renderer](workshop/renderer/README.md) · [Project rules in Korean](AGENTS.md) |

## What remains unconfirmed

There is no documented end-to-end delivery with this version. The Python CLI, compositing and graphics path have not been exercised on a real film. Remotion 4.0.550 and React 19.3.1 are pinned. The development setup lacks the render browser and VM. HyperFrames is separate.

Role isolation in Orca and actual picture and sound access remain unconfirmed. Stop affected work if playback fails. A person must check masks, especially in crowds and reflections. Typography, transparent edges, tracking quality, cost and duration still need real-world observation.

Originals, transcripts and personal direction material stay out of Git. Sending material to a model, incurring a charge and publishing a film each require explicit permission. Judge the film by watching it and listening to it.
