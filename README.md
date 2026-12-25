# Film Me

**English** · [한국어](README.ko.md) · [Explore the guides](docs/README.md) · [v1.4.1](https://github.com/soom-kang/film-me/releases/tag/v1.4.1)

**Film Me makes Korean travel and everyday vlogs on your Mac.** It reads the originals without modifying them and renders the Pilot, full preview and final `master.mp4` locally.

Start with [first-time setup](docs/getting-started.md) for an Apple silicon Mac, Python 3.12 and the offline media tools. Once the Mac is ready, send a request in Orca.

<a id="how-a-film-is-made"></a>
<a id="set-up-a-mac"></a>

## Alone and with Film Flow

Film Me provides Workshop (contract `1.4`, engine `6`), the local Python tools that open footage, composite scenes from `edit.json` and render video. Combined with `$film-flow` (workflow `v7`), you start production in chat and approve pilot direction, full preview, and final master. Once Orca verifies the `gpt-6.3-astra` `xhigh` session, the Coordinator runs Workshop internally, notes once that needed scenes and audio may reach model providers, and applies your limits first.

<a id="ask-for-a-film"></a>

## First request and example files

Send a chat prompt for `input/example/` and leave terminal commands to the Coordinator.

```text
$film-flow Edit input/example/ into a 2-minute Korean vlog and exclude shaky clips.
```

![Workshop opens read-only originals, prepares samples and renders the edit supplied by the Director.](docs/figures/overview.svg)

[Full size](docs/figures/overview.svg) · [HTML source](docs/figures/overview.html)

Here are three example paths for a Run named `example` with one named Director. If you compare two Pilots, you see anonymous copies until you choose.

- Pilot preview at `work/film-flow/example/private/renders/pilot/A/preview.mp4`
- Full preview at `work/film-flow/example/private/renders/revisions/r01/preview.mp4`
- Final master at `output/film-flow/example/r01/a01/master.mp4`

<a id="read-by-topic"></a>
<a id="what-remains-unconfirmed"></a>

## When production stops

The Coordinator stops before observation and keeps `brief.md` if Orca cannot verify its session, no usable clips exist, or your limits block work. Accept `master.mp4` in chat to finish. Publishing requires a separate request.

<a id="faces"></a>
<a id="what-the-director-can-change"></a>
<a id="resume-an-older-film"></a>

## Find your guide

### User Guide

[Prepare your first film](docs/getting-started.md) · [Opening footage](docs/ingest.md) · [Delivery and acceptance](docs/delivery.md) · [Editing materials](docs/materials.md) · [Moment notes](style/MOMENT.md)

### Concepts

[Files across the nine stages](docs/workflow.md) · [Inside Workshop](docs/architecture.md) · [Putting direction into a cut](docs/creative-direction.md) · [Reference films](docs/references.md)

### Technical Reference

[Reading observations](docs/observation.md) · [Cuts and timing](docs/editing.md) · [Blurring a face](docs/face-blur.md) · [Graphics and compositing](docs/graphics.md) · [Offline renderer](workshop/renderer/README.md) · [The 27 project skills](docs/skills.md) · [Engines and dependencies](docs/engines.md) · [Workshop CLI and edit.json](workshop/README.md) · [Inputs each session can open](docs/models.md)

### Operations

[Workspace and records](docs/workspace.md) · [Privacy and transfer limits](docs/privacy.md) · [Recovering a local job](docs/recovery.md) · [Earlier contracts](docs/legacy.md)

## Film Flow

[What Film Flow directs](https://github.com/soom-kang/film-flow/blob/main/docs/architecture.md) · [Working with Film Me](https://github.com/soom-kang/film-flow/blob/main/docs/film-me.md) · [From brief to Master](https://github.com/soom-kang/film-flow/blob/main/docs/workflow.md) · [Roles, models and effort](https://github.com/soom-kang/film-flow/blob/main/docs/models.md) · [What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/main/docs/observation.md) · [Operating skills](https://github.com/soom-kang/film-flow/blob/main/docs/skills.md)
