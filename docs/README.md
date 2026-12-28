# Film Me guides

**English** · [한국어](README.ko.md) · [Film Me](../README.md) · 1.5.5 · [v1.5.5 release notes](updates-v1.5.5.md)

For new projects, follow this checkout’s [direction guide](creative-direction.md) and [delivery checklist](delivery.md#story-checks). Links to tagged releases describe the guidance at release time. The installed Film Flow Skill needs the matching instructions to apply these changes.

<a id="find-an-answer"></a>
<a id="read-by-topic"></a>
<a id="reading-paths"></a>

See the [production stages](workflow.md) for the two Pilots, first full cut and approval bundle. This checkout pairs Film Flow 1.5.5 with workflow v8, Workshop contract 1.5 and engine 7.

| Question | Workshop 1.5 reference |
|---|---|
| Output profiles, approvals and timing | [Balanced Preview](../workshop/BALANCED.md) |
| Source observations, sound and keep or drop decisions | [Coverage](../workshop/COVERAGE.md) |
| Animated titles, subtitles and spoken captions, fixed pins, zooms, transitions and sound effects | [Type motion and effects](../workshop/EFFECTS.md#kinetic-type) |
| YuNet, selective masking and manual corrections | [Face tracking](../workshop/FACES.md) |
| Development and documentation | [Project rules](../AGENTS.md) |

Choose from 22 guides on preparing a Mac, working with footage and recovering a film. Film Flow describes who makes each decision. Workshop documents the commands and file formats behind it.

![Find the first guide for making a film, understanding the workflow, checking model access or recovering a Run.](figures/guide.svg)

[Full size](figures/guide.svg) · [HTML source](figures/guide.html)

The diagram shows where each reading path starts. For a single task, use the direct links in the table.

## Quick lookup

| Goal | Destination |
| --- | --- |
| Choose the direction, approve the bundle or accept the Master | [Approvals and revisions](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/production.md) → [Delivery and acceptance](delivery.md) |
| Check `observe --source`, `--sound`, or `edit.json` | [Workshop CLI and edit.json](../workshop/README.md) |
| Check the nine stages, roles, or models | [From brief to Master](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/workflow.md) → [Roles, models and effort](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/models.md) |
| Continue existing work | [Workspace and records](workspace.md) → [Resume by contract](legacy.md) |

## Before continuing

For a first request, start with [Prepare your first film](getting-started.md). The Coordinator runs Workshop. To continue an existing film, keep the recorded owner, version and workspace. Leave `run.json` unchanged. For contract 1.5, see [Recovering a local job](recovery.md). For 1.4, keep the [v7 Workshop reference](../workshop/README.md#version-14). For earlier contracts, use [Earlier contracts](legacy.md).

## Find your topic

### User Guide

**Make a film**

[Prepare your first film](getting-started.md) → [From brief to Master](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/workflow.md) → [Choosing a Pilot](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/directing.md) → [Approvals and revisions](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/production.md) → [Delivery and acceptance](delivery.md)

- **[Prepare your first film](getting-started.md)** — Prepare a Mac for offline work and send your first chat request.
- **[Opening footage](ingest.md)** — Check which originals were registered, skipped or changed.
- **[Delivery and acceptance](delivery.md)** — Run the [five story checks](delivery.md#story-checks) and revisit weak spots before delivery.
- **[Editing materials](materials.md)** — Choose among seven techniques or leave the scene as it is.
- **[Moment notes](../style/MOMENT.md)** — Record setup, delayed reaction, place, sound, evidence and gaps on the source clock.

### Concepts

**Follow the handoff**

[What Film Flow directs](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/architecture.md) → [Working with Film Me](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/film-me.md) → [Inside Workshop](architecture.md) → [Files across the nine stages](workflow.md)

- **[Files across the nine stages](workflow.md)** — Follow a clip from the source list through the edit and into the Master.
- **[Inside Workshop](architecture.md)** — Locate the code that reads media, records a Run and renders the edit.
- **[Putting direction into a cut](creative-direction.md)** — Shape the [short teaser](creative-direction.md#opening), reversal, pause and [diary over scenery](creative-direction.md#diary).
- **[Reference films](references.md)** — Use a reference card to answer a specific question about your footage.

### Technical Reference

**Trace an observation**

[Roles, models and effort](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/models.md) → [What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/v1.5.5/docs/observation.md) → [Inputs each session can open](models.md) → [Reading observations](observation.md) → [Workshop CLI and edit.json](../workshop/README.md)

- **[Reading observations](observation.md)** — Read the time range, returned samples and missing signals for each observation.
- **[Cuts and timing](editing.md)** — Map source time to edit time and align captions with speech.
- **[Blurring a face](face-blur.md)** — Apply blur to a particular cut and correct a missed face.
- **[Graphics and compositing](graphics.md)** — Place text, graphics and masks in the right order.
- **[Offline renderer](../workshop/renderer/README.md)** — Send a graphics bundle to the offline VM and check the returned files.
- **[The 27 project skills](skills.md)** — Check why each of 27 skills is useful and when to leave it out.
- **[Engines and dependencies](engines.md)** — Match each task to an engine, its dependencies and where it runs.
- **[Workshop CLI and edit.json](../workshop/README.md)** — Look up a command, field, default or error for the recorded contract.
- **[Inputs each session can open](models.md)** — Distinguish a file on disk from an image or sound returned to a session.

### Operations

**Recover a project**

[Resume by contract](legacy.md) → [Workspace and records](workspace.md) → [Recover a local job](recovery.md)

- **[Workspace and records](workspace.md)** — Find originals, working files, caches and the records needed to resume.
- **[Privacy and transfer limits](privacy.md)** — Set limits on what a model provider may receive before work begins.
- **[Recovering a local job](recovery.md)** — Preserve completed work and repeat only the steps affected by a failure.
- **[Earlier contracts](legacy.md)** — Find resume-only rules for contracts 1.0–1.3 and identify the original Skill version.
