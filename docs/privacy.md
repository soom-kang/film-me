# What can leave this Mac?

**English** · [한국어](privacy.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.6.0

Local Workshop tools and scripts make no network connections, downloads, uploads, or installs, and MLX Whisper runs only with models already on your machine. Production material can leave your machine only through an assigned model session, which receives bounded samples scoped to its task.

![Originals stay local. Only the permitted samples may go to a model provider.](figures/privacy.svg)

[Full size](figures/privacy.svg) · [HTML source](figures/privacy.html)

## Provider notice and user limits

The Coordinator explains once that scenes and sound needed for editing may reach model providers. Wait if the user requests a decision before transfer.

Any restriction you give in chat on folders, scenes, sound, models, or external transfer is recorded and applied before the first observation or task assignment. Extra cost, public posting, delivery outside production, and changing a designated model each require your explicit chat request.

## What each model session receives

The Coordinator writes each assignment with only the sources, ranges, and audio access that role needs, keeping whole folders off the wire.

| Session or output | Permitted scope | Held back |
| --- | --- | --- |
| Assigned worker task | Named sources, millisecond ranges up to 30 seconds and 48 images per request, and allowed audio evidence | Whole folders, unassigned ranges, and audio metadata on sound-restricted clips |
| Pilot candidates | Same event, source version, ranges, and indirect sound data after both assignments finish | Other candidate's outputs, WAV files, taste notes, and reference cards |
| Audience session | First `full_ready:true` `balanced` cut as `base` and a short viewer note | Originals, `edit.json`, model names, internal paths, and production notes |
| External logs and public files | Aliases such as `clip-03` and `Person A` | Real names, accounts, personal paths, secrets, footage, and transcripts |

Direct WAV audio via `--sound --audio` is withheld from initial owner observation, both Pilots, the micro cut, and Opus sessions. Other sessions receive WAV only after the Coordinator verifies a permitted audio tool for that exact session and records it in `audio_tool`.

## Example with a restricted scene

Suppose your folder holds `S001`, and you tell the Coordinator in chat to exclude one private subfolder and keep audio on `[10000, 14000)` local. Before any observation begins, the Coordinator skips the excluded subfolder and requests neither `--sound` levels nor `--transcribe` text for that range on `S001`. Voice tone and laughter stay unassumed, and the Coordinator flags that audio for you to check in preview.

## Isolation limits and when to stop

Contract 1.5 has no `mode`. Sessions can share a workspace. Hold films that require enforced filesystem isolation. Material sent to a provider may be impossible to recall.

[Face blur](face-blur.md) applies to rendered footage. Detection and tracking stay local to permitted intervals. Observation samples can still show faces, so apply transfer limits first. Anonymous Pilot labels conceal Director identity. People on screen need separate masking.

Stop before observation or assignment if a recorded restriction blocks a required scene, model, or external transfer, or if custom graphics need an unavailable render VM. Never bypass a rejected permission, read secrets files, or run VM graphics on the host. Next, state all folder, scene, sound, model, and transfer limits in your first chat message so they take effect before observation starts.

## Keep reading

[What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/v1.6.0/docs/observation.md) · [Blurring a face](face-blur.md) · [Workspace and records](workspace.md) · [Earlier contracts](legacy.md)

## Contract 1.6

Stop new transfers on settings drift. The original owner retains the ability to stop work and narrow grants. [Integration](../workshop/README.md)
