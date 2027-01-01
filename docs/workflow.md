# Files across the nine stages

**Local 1.7.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Apply 1.7 discovery first and retain 1.7 delivery safeguards.

**English** · [한국어](workflow.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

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

Film Flow and Film Me `1.7.0` use workflow `v8`, Workshop contract `1.7` and engine `7` in the selected workspace. Users give goals, limits and three decisions in chat. The original Coordinator runs [Workshop](../workshop/BALANCED.md). Originals stay read-only. Each assigned folder has one writer. Work below is relative to `work/film-flow/RUN_ID/` unless noted.

<a id="accounting"></a>

## Comparing elapsed time and tokens

In 1.5.7 add one row per phase and actor to the existing production notes. Record `phase, start, stop, clock, actor, input_inclusive, cache_read, cache_write, output, known_total, missing_fields`. Distinguish actual `delivery`, recorded `receipt` and older `legacy_record` clocks.

| Phase | Start | Stop |
| --- | --- | --- |
| `pilot` | Initial request | Through the response recording first anonymous pair delivery |
| `before_direction` | Next response | Just before the user's direction request |
| `balanced` | Original direction request time | Through the response recording first full delivery |

Report overall wall time from the initial request through delivery. Count parallel time once and include waits. Use the user's selection message time even when approval was recorded later. For Pilot-only work count through actual close and mark later phases inapplicable. Separate post-delivery analysis.

- Use authorized per-actor reports. Count each response once and take deltas of cumulative counts. Include owner, listener, assistants, failures, retries and revisions. Check whether cache and reasoning are already included. Total is cache-inclusive input plus output. Subtract cache reads for the read-excluded measure. Missing actors, phases or fields make affected totals `unknown`. Report known subtotals. Never infer tokens or actual viewing from issued media.
- At handoff or delay read `checkpoint_remaining_s` under `targets_by_finished_minutes` from `task --run ID --budget` and read `task --run ID --metrics --compact` once. Stop optional renders, repeated summaries and extra audience work first on negative remaining time or reaching prior usage. For a hard cap require known remaining allowance and a bounded next request for that resource. Otherwise continue essential investigation and review.
- Use one sequential listener with concurrent permitted preparation unless contention slows work. Use up to 12 windows per `survey --assigned --compact` page with `cursor,next_offset`. Discard the cursor on a replan signal. For eligible full Director revisits prioritize changes via `--compare`, `--seen` or `--changes`. Narrow with `task --analysis BASIS --pending --compact`, batch pending items by revision and inspect individual evidence. Keep required full review.
- Match source duration, permissions, listening obligations, output, models and similar waits against the first fully measured comparable run. Separate added listening cost. At maintained quality first check for no increase in elapsed time, total and read-excluded tokens. Claim a simultaneous 10% improvement only when all three unrounded measures are at most 90% of baseline.

For long films also report tokens and elapsed time per permitted source hour. Omit ratios for a zero duration or incomplete measures. Final runtime and effect counts do not determine efficiency or story quality.

## Stage inputs and outputs

| Stage | Input | Saved files or decision |
| --- | --- | --- |
| 1 Brief | Request, time, authorized footage and limits | `brief.md`, initial `listening_scope`, transfer notice, restrictions and versioned requirements. Distinguish [teaser, title and story](creative-direction.md#opening) from individual effects. |
| 2 Ingest | Source paths | `sources.json` and local content revisions. Keep each unreadable allowed file pending until repaired or explicitly excluded. |
| 3 Discover | Assigned observations | Find triggers, delayed reactions, travel and wordless scenes. Link evidence and gaps in `coverage.json`. For 1.7 local selective sources, share samples for both Pilots and survey remaining files after selection. Preserve ambiguous exchanges intact without interpretation or obtain actual playback. For `full`, hear the entire scope before editing. Other picture research can proceed in parallel. |
| 4 Story | One event and ordered key moments | When `listen_status` is ready for both assignments, give both Directors the same permitted inputs and times for question, reply and reaction. Keep private preferences and the other cut out. |
| 5 Pilot | `edit.json`, `story.md`, `handoff.json` under `pilot/NAME/` | Check each output, then show two anonymous copies with a timetable. Record the selected direction as Approval 1. |
| 6 Edit | Chosen direction and full survey | On expansion, check user [track exclusions](../workshop/COVERAGE.md#first-audio-only) and listening grants separately and apply the same listening policy to the remaining scope. The selected Director records keep and drop decisions in `coverage.json` and `moments.md`, then places cuts in `revisions/r01/edit.json`. Link teaser payoffs, evidence for diary lines over scenery and effect opportunities in `story.md`. |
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

[From brief to Master](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/workflow.md) · [Opening footage](ingest.md) · [Cuts and timing](editing.md) · [Delivery and acceptance](delivery.md)

## Contract 1.6

Analyze all authorized footage. Local selective review covers uncertain exchanges and linked events. Verified listening also covers candidates and exclusion samples. Review every delivered file in full. Track the 240-minute goal and 300-minute risk from direction selection to actual delivery of the first checked full preview. [Integration](../workshop/README.md)

For a small local shoot without adopted Scout coverage, each Pilot Director records the same authorized samples independently in coverage.json before the first listening_plan. Include that file in outputs. Each report stays with its assignment. In verified mode include both Pilot IDs and bases in listening_batch even after one is adopted. The adopted edit stays frozen. Request only the working Director’s remaining windows.

Local analysis and listening are separate. Disclose technically checked but unheard files and collect feedback with existing decisions. Final acceptance requires full viewing and listening to the latest Master.
