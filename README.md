# Film Me

**English** · [한국어](README.ko.md) · [Explore the guides](docs/README.md) · 1.5.7 · [v1.5.7 release notes](docs/updates-v1.5.7.md)

**Film Me makes Korean travel and everyday vlogs on your Mac.** It reads the originals without modifying them and renders the Pilot, full preview and final `master.mp4` locally.

Film Me 1.5.7 pairs with Film Flow `1.5.7`, workflow `v8`, Workshop contract `1.5` and engine `7`. Keep existing films on their original versions, owner, sessions and workspace.

Install [Film Flow v1.5.7](https://github.com/soom-kang/film-flow/releases/tag/v1.5.7) for **palette 3**. Reconstruct the story from dialogue and travel clues when files arrive out of order. Pin verified public names and addresses at major stops and combine [expressive words, zooms and graphics](workshop/EFFECTS.md#story-lettering) with reactions.

**[Listen before editing](workshop/BALANCED.md#story-scope).** For Pilots alone, cover the entire shared event. For a full film, cover all permitted source sound. On expansion, hear the remaining intervals first. Hold editing without permission or if the Coordinator cannot verify actual audio returns. Installation grants no permission to send audio.

<a id="how-a-film-is-made"></a>
<a id="set-up-a-mac"></a>

## Alone and with Film Flow

Workshop reads footage and composites `edit.json` locally. With `$film-flow` in Orca, the verified `gpt-6.3-astra xhigh` Coordinator explains that needed scenes and audio may reach production model providers and applies your restrictions before observation. You make three decisions in chat. Choose direction from two anonymous edits of the same event, approve the full 720p screening together with its 1080p details, then accept the actual Master.

Plan up to two hours for a finished ten-minute film. Aim for four hours with a five-hour ceiling for a one-hour film. The [time budget](workshop/BALANCED.md) includes waits and retries from the initial request to Master delivery. Actual time depends on footage, hardware and model availability.

Start with [ordered sheets](workshop/COVERAGE.md) for assigned sources. On revisits, the same Director can shorten matching transcripts in the response and reuse eligible face decisions on unchanged cuts. [Recovery guidance](docs/recovery.md) explains when to resume a page and when to check the assignment again. Use `task --metrics --compact` to read reported model usage separately from local sample counts.

<a id="ask-for-a-film"></a>

## First request and example files

Once the footage is designated, start with the single line below. Otherwise add the folder, as in `$film-flow input/example/`. Include any changes or restrictions for this film.

```text
$film-flow
```

Both Directors edit one event using caption emphasis, kinetic type, [local sound effects](workshop/EFFECTS.md#preparing-vlog-sounds), zoom and connected cuts. An animated arrival heading clears before the location pin and name hold still. Preserve dialogue and ambience with no added music. “Location sound only” also disables SFX.

The full film opens with a [teaser of about 20–30 seconds](docs/creative-direction.md#opening), then a separate shot where the [main title rises and a subtitle follows when it adds context](docs/creative-direction.md#kinetic-type). Save the reason for the laugh for the main story. Keep the expression and pause after a line. Use [first-person diary lines](docs/creative-direction.md#diary) over travel and scenery to carry the story forward. Let the story set its length. [Check the actual file](docs/delivery.md#story-checks) for missed reactions and time to take in the view.

For example, keep A's timing and ask for B's captions at a smaller size. The same Director carries that choice through the film. The first full `balanced` preview is for feedback. The `conform` bundle is for approval. The edit clock stays at 25 fps throughout.

- Compare `pilot-a.mp4` and `pilot-b.mp4` at matching moments.
- Review each full copy under `work/film-flow/example/private/renders/revisions/r01/PROFILE/RENDER_ID/preview.mp4`.
- Accept `output/film-flow/example/r01/a01/master.mp4` in chat.

The [first full cut](workshop/BALANCED.md) defaults to 540p25. A 360p or 12.5 fps proxy keeps the same edit timeline and dialogue duration. [Face tracking](workshop/FACES.md) runs locally on selected intervals. [Sound effects](workshop/EFFECTS.md) require rights-cleared WAV files.

<a id="read-by-topic"></a>
<a id="what-remains-unconfirmed"></a>

## When production stops

An unreadable allowed file blocks full review until repaired or explicitly excluded. Missing rights, uncertain required masks or an unavailable Director hold the affected work. Publishing requires a separate request.

<a id="faces"></a>
<a id="what-the-director-can-change"></a>
<a id="resume-an-older-film"></a>

## Working policy

Never create or restore validation or test code. The [same rules](AGENTS.md) apply to one-off commands, automated scoring, CI and delegated work. Judge pacing and sound only from what was actually seen and heard. Preserve source and permission safeguards and report production errors with their time ranges.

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

[What Film Flow directs](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/architecture.md) · [Working with Film Me](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/film-me.md) · [From brief to Master](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/workflow.md) · [Roles, models and effort](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/models.md) · [What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/observation.md) · [Operating skills](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/skills.md)
