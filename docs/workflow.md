# Files across the nine stages

**English** · [한국어](workflow.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.4

<a id="the-harbor-film"></a>
<a id="one-message"></a>
<a id="two-pilots"></a>
<a id="let-the-waves-carry-the-cut"></a>
<a id="a-little-lighthouse"></a>
<a id="the-full-preview"></a>
<a id="the-final-file"></a>
<a id="step-by-step"></a>
<a id="choosing-a-director"></a>
<a id="who-watches-first"></a>
<a id="graphics-inside-the-edit"></a>
<a id="when-to-go-back"></a>
<a id="resume-only-contracts-1013"></a>
<a id="stage-by-stage"></a>
<a id="observation-and-comparison"></a>
<a id="graphics-and-changes"></a>

Film Flow and Film Me `1.5.4` use workflow `v8`, Workshop contract `1.5` and engine `7` in the selected workspace. Users give goals, limits and three decisions in chat. The original Coordinator runs [Workshop](../workshop/BALANCED.md). Originals stay read-only. Each assigned folder has one writer. Work below is relative to `work/film-flow/RUN_ID/` unless noted.

## Stage inputs and outputs

| Stage | Input | Saved files or decision |
| --- | --- | --- |
| 1 Brief | Request, time, authorized footage and limits | `brief.md`, transfer notice, restrictions and versioned requirements. Distinguish [teaser, title and story](creative-direction.md#opening) from individual effects. |
| 2 Ingest | Source paths | `sources.json` and local content revisions. Keep each unreadable allowed file pending until repaired or explicitly excluded. |
| 3 Discover | Assigned observations | Find triggers, delayed reactions, travel and wordless scenes. Link evidence and gaps in `coverage.json`. A Scout can continue surveying during the Pilots. Otherwise the selected Director completes discovery after approval 1. |
| 4 Story | One event and ordered key moments | Both Directors receive the same permitted inputs and times for question, reply and reaction. Keep private preferences and the other cut out. |
| 5 Pilot | Independent edits under `pilot/NAME/` | Check each output, then show two anonymous copies with a timetable. Record the selected direction as Approval 1. |
| 6 Edit | Chosen direction and full survey | The selected Director records keep and drop decisions in `coverage.json` and `moments.md`, then places cuts in `revisions/r01/edit.json`. Link teaser payoffs, evidence for diary lines over scenery and effect opportunities in `story.md`. |
| 7 Polish | Checked edit, sound and masks | Adopt the result. Confirm the full `balanced` file for feedback after all allowed footage has been reviewed. |
| 8 Review | Feedback and detail ranges | A changed edit gets a new revision. Approve the delivered 720p `conform` film and all required 1080p details together as Approval 2. |
| 9 Master | Frozen approval bundle | Accept the latest successful `output/film-flow/RUN_ID/rNN/aNN/master.mp4` as Approval 3. |

Apply [five story checks](delivery.md#story-checks) from Pilot through Master. The Director checks the edit before handoff. The Coordinator checks the actual file before showing it. After a repair, revisit the surrounding shots and any related payoff.

## One moment in two edits

If one person asks “Shall we go?” and the other laughs a beat later, use the timetable to find the laugh in each Pilot. You might prefer A's pause with B's animated captions and a quieter sound effect. A short combination can clarify that choice before Approval 1. The Director behind the chosen pacing continues in the same session. Keep the conversation and reaction in context. Revisit the opening after the complete story is known.

## Which file are you looking at?

| Purpose | Output | Next step |
|---|---|---|
| Direction | Two 720p25 Pilots of one event | Combine treatments or choose a base cut. |
| Feedback | Full `balanced` cut at 540p25 by default | Use 360p or 12.5 fps if needed, preserving duration. |
| Edit approval | Full 720p25 `conform` and 1080p25 details | Approve the files together. |
| Final acceptance | 1080p25 `master.mp4` from the frozen edit | Accept the latest file actually delivered. |

Interim excerpts and supplements never count as the first full cut. `task --metrics` reports elapsed time from the initial request to both Pilots and to the first full cut separately. Missing measurements stay `unknown`. Use `--metrics --compact` for totals and the full version to investigate retries. Record the actual delivery time in `shown.value.delivered_at` when known. On resume, read the last inspected interval and unresolved questions in the existing notes. The Director may put placements and details in the snapshot-bound `handoff.json`. Query `task --analysis BASIS --pending` for remaining face checks.

The Coordinator checks [time and usage](../workshop/BALANCED.md#time-and-usage) with `task --budget` at handoffs. Plan for two hours or less for a ten-minute film and four hours with a five-hour ceiling for an hour of film. Count waits and rework from the original request to first Master delivery. Preserve the story and required checks.

## When to pause

Hold the comparison if only one Director is available. A missing requirement, unresolved mask or unverified sound permission holds the affected output. A technical sound check cannot establish whether the laugh is audible. Mark any remaining listening judgment with its timestamp. The optional Audience sees only the first complete balanced copy and does not delay feedback.

Keep the [v7 stage diagram](figures/workflow.svg) with earlier Runs. Resume each film with its original owner, installation and workspace.

## Keep reading

[From brief to Master](https://github.com/soom-kang/film-flow/blob/v1.5.4/docs/workflow.md) · [Opening footage](ingest.md) · [Cuts and timing](editing.md) · [Delivery and acceptance](delivery.md)
