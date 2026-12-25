![Film Me. A lighthouse at sunset through the window of a coastal train.](docs/film-me.png)

# Film Me

**English** · [한국어](README.ko.md) · [Guide](docs/README.md)

**Film Me is the macOS filmmaking harness for [Film Flow](https://github.com/soom-kang/film-flow).** Together they turn your travel footage and everyday photos into a Korean-language vlog. You name a folder and describe the film in chat. A dedicated AI Director chooses the shots and decides where to cut. Film Me's local Workshop makes the edit visible and renders the film.

You decide three things, all in chat: the Pilot, the full preview and the final file. The default delivery is one `master.mp4` at 1920×1080, 30 fps, with the dialogue and ambient sound you recorded.

## Ask for a film

Open the Film Me project in Orca with an Astra 6.3 xhigh Coordinator and describe what you want.

```text
$film-flow Make the first episode from input/harbor/.
Blur only my face and keep the location sound.
```

If you have not named a Director and both candidates are available, the first reply looks like this.

> Two Directors will cut the same scene from the folder you named. I'll apply the face blur and keep the location sound. Scenes and sound needed for the edit may be sent to the production model providers. I'll show you both Pilots when they are ready.

No terminal commands, file registration, session IDs or transfer approvals are needed from you. Any limit you state on folders, scenes, models or external transfer applies before work is assigned.

| You say | What happens |
| --- | --- |
| “Make a film from this folder” | A new v1.4.1 Run |
| “Carry on” | The existing Run resumes under its original version and contract |
| “Make it again from the same footage” | A new Run, once the earlier work is finished or cancelled. Only the source paths and direction notes carry over |

## How a film is made

| Step | What happens | Your decision |
| --- | --- | --- |
| Pilot | A named Director makes one sample. Otherwise Astra and Opus each cut the same event and you compare them without names. | **1** · Director and direction |
| Full preview | The chosen Director edits the whole film and revises it with your notes. | **2** · This edit |
| Final file | Workshop renders the approved edit to a new file. | **3** · Accept the file |

Extra cost, publishing, sharing outside the production and changing a named model each need a separate decision from you. [Follow the harbor film](docs/workflow.md#the-harbor-film) from the first request to delivery.

| What do you want to know? | Open |
| --- | --- |
| How does Film Flow direct Film Me? | [Architecture](docs/architecture.md#how-film-flow-connects-to-film-me) |
| Which model handles each job? | [Models and effort](docs/models.md#model-assignments) |
| Can I change captions, draw a route or blur a face? | [Tools and limits](docs/architecture.md#feature-guide) |
| What do I need on another Mac? | [Setup](docs/getting-started.md#installation-guide) |
| What comes with the repository? | [Clone contents](docs/skills.md#what-a-clone-contains) · [All 27 skills](docs/skills.md#all-27-skills) |

## Set up a Mac

New films pair Film Me v1.4.1 with [Film Flow](https://github.com/soom-kang/film-flow) v1.4.1, workflow v7, Workshop contract `1.4` and engine `6`. There is no mode to choose. If the two versions do not match, the Coordinator names the version you need instead of opening an older kind of Run.

On Apple silicon, prepare Python 3.12.x, uv, the locked packages in a local cache, ffmpeg-full, ffplay and Swift. [Prepare the offline environment](docs/getting-started.md#prepare-python), then run this once from the repository root.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

Keep originals under `input/`. They are read and never changed. Local transcription requires MLX Whisper large v3. A new TSX or HTML graphic also requires an [offline render VM](workshop/renderer/README.md).

## Faces

The film keeps the picture and sound you recorded. A visible face does not stop production. Ask for a blur and it applies to that person in the shots you mean. If the person is ambiguous, you are asked once about their position or clothing. When tracking is unreliable, the Director uses another shot or framing.

**The blur is an effect in the finished film.** It does not anonymize the material a model sees while working. Exclude footage you do not want sent to a model when you make the request.

## What the Director can change

- **Timing and sound.** Hold the empty pier and let the waves continue over the next shot. Choose framing, zoom, half speed or a 24, 25 or 30 fps cadence within the 30 fps film.
- **The image.** Choose caption styling, place names, a moving frame, two synchronized angles or a title behind a person.
- **Original graphics.** Adapt a kit example, draw a lighthouse from scratch or leave the shot alone. Only an isolated VM executes the code.

The original [reference study](docs/references.md) covered 10 works and produced 61 private cards. Cards are optional, and the study is not a condition for starting or editing a new film. Film Me includes 27 project guides and 27 corresponding skill directories.

## Read by topic

| Area | Guides |
| --- | --- |
| Direction | [Creative decisions](docs/creative-direction.md) · [Materials and reuse](docs/materials.md) · [References](docs/references.md) |
| Production | [Workflow](docs/workflow.md) · [Roles](docs/models.md) · [Decisions and delivery](docs/delivery.md) |
| Engineering | [Workspace](docs/workspace.md) · [Skills](docs/skills.md) · [Workshop CLI](workshop/README.md) · [Renderer](workshop/renderer/README.md) · [Project rules in Korean](AGENTS.md) |

## Resume an older film

Runs started under contracts 1.0–1.3 continue with their original version, owner and workspace. A 1.3 Run keeps its recorded Protected or Personal mode. These modes, their boundary records and terminal approvals apply to **resumption only**. See [resuming a Run](docs/workspace.md#resume-a-run) and [earlier contracts](workshop/README.md#earlier-contracts).

## What remains unconfirmed

There is no documented end-to-end delivery with this version. The Python CLI, compositing and graphics path have not been exercised on a real film. Remotion 4.0.550 and React 19.3.1 are pinned. The development setup lacks the render browser and VM. HyperFrames is separate.

Picture and sound playback inside Orca sessions remains unconfirmed. Tracking can miss reflections, backs, distant faces and crowds. Typography, transparent edges, cost and duration still need real-world observation.

Originals, transcripts and personal direction material stay out of Git. Judge the film by watching it and listening to it.
