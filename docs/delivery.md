# Finding your final film file

**English** · [한국어](delivery.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.2

Film Me 1.5.2 delivers one `output/film-flow/RUN_ID/rNN/aNN/master.mp4` at 1080p25 by default. Captions as separate files, chapters and shorter edits are on request.

1. Compare the anonymous Pilots at matching moments. Select a base and any elements to borrow from the other cut. An optional combination can clarify that choice before Approval 1.
2. Give feedback on the full `balanced` file. It can be 540p or 360p at 25 or 12.5 fps. If an expression drops out at 12.5 fps, ask to see that passage at 25 fps. Approval 2 applies only to the complete 720p25 `conform` screening with every agreed 1080p25 detail.
3. Check the resulting Master and accept that exact file in chat for Approval 3. Report any issue with the file and playback time so the Coordinator can find the matching edit and original frame.

The [v7 diagram](figures/delivery.svg) applies to earlier films. See [Workshop 1.5](../workshop/BALANCED.md) for owner commands and delivery records.

<a id="what-changed"></a>
<a id="what-needs-a-new-revision"></a>
<a id="attempts-and-recovery"></a>

## How revisions and attempts separate files

Every rendered folder stays fixed and is never overwritten. Film Me separates edit changes from render retries across two numbered folder levels.

| Stage | Path pattern | What advances the folder |
| --- | --- | --- |
| Anonymous Pilot | `work/film-flow/RUN_ID/private/neutral/PAIR/pilot-a.mp4` and `pilot-b.mp4` | Compare both copies together |
| Full feedback or screening | `work/film-flow/RUN_ID/private/renders/revisions/r01/PROFILE/RENDER_ID/preview.mp4` | Formats can coexist. A changed edit creates `r02`. |
| Screening details | `detail/NNNN.mp4` beside the conform preview | A changed range list requires a new bundle. |
| Master output | `output/film-flow/RUN_ID/r01/a01/master.mp4` | A render retry of the same approved revision uses `a02` |

You review and decide only in chat. After approval 2, the Coordinator runs `workshop master --run RUN_ID --rev r01 --attempt a01` locally with no extra model Task and no creative changes. The Master matches the approved preview in edit, effects, sound, captions, and graphics. Each attempt number works once, and Workshop records any failed attempt with its reason.

On FFmpeg exit 244, Workshop splits only eligible long spans and retries them once within the same attempt. When `recovered_segments` is present, inspect picture and sound at the recorded `joins` before delivery. If recovery fails, follow the [retry procedure](recovery.md).

<a id="three-decisions-in-chat"></a>

## Example from preview to acceptance

Suppose you approve full preview `r01`, where a speaker asks "Shall we go now?" on `S001` and the listener laughs a moment later. Before accepting `output/film-flow/RUN_ID/r01/a01/master.mp4`, you ask to hold the laugh longer. Assigning `r02` retires the `r01` preview approval, so the Director updates the edit and you approve full preview `r02`. If the Coordinator's render attempt `r02/a01` fails halfway, the revision stays `r02` and the retry writes `output/film-flow/RUN_ID/r02/a02/master.mp4`. Accepting that file in chat makes it your final delivery.

<a id="the-deliverable"></a>
<a id="sharing-and-reuse"></a>

## Checking, accepting, and keeping the file

- **Check the reported path.** The Coordinator gives you the exact path of the finished `master.mp4` and tells you plainly if nobody has watched it yet. You never submit viewing proof, hashes, or terminal commands.
- **Accept in chat.** Your plain acceptance in chat records approval 3 against the latest successful file and completes the film. If the file is missing or changed before acceptance, hold acceptance and check the frozen inputs before another attempt.
- **Keep project folders intact.** Archive your accepted `master.mp4` and manage backups of originals in `input/`. Earlier previews and attempts stay untouched, and keeping `work/film-flow/RUN_ID/` preserves the work record. A completed film stays closed.

<a id="resume-only-contracts-1013"></a>
<a id="if-private-material-appears"></a>

## When to stop and next step

Stop before accepting if you still want any cut, sound, caption, or effect change, and ask for a new revision (a change of overall direction returns to Pilot and approval 1). Stop before rendering if output conditions stated with the preview need to change, because the Coordinator must ask you first. Approval 3 finishes the local file only and never authorizes publishing or outside delivery without a separate explicit request. Next, open the reported `master.mp4`, watch and listen to the end, and reply in chat to accept it or request edits.

## Before delivery

The owner matches each moment in the anonymous copies to the chart. On the full film and details, inspect picture and sound timing, dialogue over sound effects and the requested face masks. Rendering a file cannot establish that anyone watched or heard it. Hold delivery and report the time and reason if a required scene or sound remains uncertain.

## Keep reading

[Approvals and revisions](https://github.com/soom-kang/film-flow/blob/v1.5.2/docs/production.md) · [Workspace and records](workspace.md) · [Recovering a local job](recovery.md)
