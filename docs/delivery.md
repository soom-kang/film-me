# Finding your final film file

**English** · [한국어](delivery.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Your final film is `output/film-flow/RUN_ID/rNN/aNN/master.mp4` from the latest successful render attempt of the revision you approved in full preview, once you watch it and accept it in chat. By default Film Me delivers one `master.mp4` file, adding captions, chapters, or shorter cuts only when you ask.

![Shows how approval 2, revision folders, and numbered output attempts lead to the accepted master.mp4 file.](figures/delivery.svg)

[Full size](figures/delivery.svg) · [HTML source](figures/delivery.html)

<a id="what-changed"></a>
<a id="what-needs-a-new-revision"></a>
<a id="attempts-and-recovery"></a>

## How revisions and attempts separate files

Every rendered folder stays fixed and is never overwritten. Film Me separates edit changes from render retries across two numbered folder levels.

| Stage | Path pattern | What advances the folder |
| --- | --- | --- |
| Pilot preview | `work/film-flow/RUN_ID/private/renders/pilot/A/preview.mp4` | A new candidate or direction change |
| Full preview | `work/film-flow/RUN_ID/private/renders/revisions/r01/preview.mp4` | Any cut, sound, caption, or effect edit creates `r02` |
| Master output | `output/film-flow/RUN_ID/r01/a01/master.mp4` | A render retry of the same approved revision uses `a02` |

You review and decide only in chat. After approval 2, the Coordinator runs `workshop master --run RUN_ID --rev r01 --attempt a01` locally with no extra model Task and no creative changes. The Master matches the approved preview in edit, effects, sound, captions, and graphics. Each attempt number works once, and Workshop records any failed attempt with its reason.

<a id="three-decisions-in-chat"></a>

## Example from preview to acceptance

Suppose you approve full preview `r01`, where a speaker asks "Shall we go now?" on `S001` and the listener laughs a moment later. Before accepting `output/film-flow/RUN_ID/r01/a01/master.mp4`, you ask to hold the laugh longer. Assigning `r02` retires the `r01` preview approval, so the Director updates the edit and you approve full preview `r02`. If the Coordinator's render attempt `r02/a01` fails halfway, the revision stays `r02` and the retry writes `output/film-flow/RUN_ID/r02/a02/master.mp4`. Accepting that file in chat makes it your final delivery.

<a id="the-deliverable"></a>
<a id="sharing-and-reuse"></a>

## Checking, accepting, and keeping the file

- **Check the reported path.** The Coordinator gives you the exact path of the finished `master.mp4` and tells you plainly if nobody has watched it yet. You never submit viewing proof, hashes, or terminal commands.
- **Accept in chat.** Your plain acceptance in chat records approval 3 against the latest successful file and completes the film. If that file is later missing or changed on disk, the Coordinator renders a fresh attempt.
- **Keep project folders intact.** Archive your accepted `master.mp4` and manage backups of originals in `input/`. Earlier previews and attempts stay untouched, and keeping `work/film-flow/RUN_ID/` lets you request another revision later.

<a id="resume-only-contracts-1013"></a>
<a id="if-private-material-appears"></a>

## When to stop and next step

Stop before accepting if you still want any cut, sound, caption, or effect change, and ask for a new revision (a change of overall direction returns to Pilot and approval 1). Stop before rendering if output conditions stated with the preview need to change, because the Coordinator must ask you first. Approval 3 finishes the local file only and never authorizes publishing or outside delivery without a separate explicit request. Next, open the reported `master.mp4`, watch and listen to the end, and reply in chat to accept it or request edits.

## Keep reading

[Approvals and revisions](https://github.com/soom-kang/film-flow/blob/main/docs/production.md) · [Workspace and records](workspace.md) · [Recovering a local job](recovery.md)
