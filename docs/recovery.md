# Recovering after a failure

**English** · [한국어](recovery.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.6.0

When rendering or a tool call stops, Film Me preserves read-only originals in `input/`, every finished edit, Pilot, preview, and master file, and all unrelated scenes. You fix the cause and resume from the narrowest affected checkpoint without overwriting completed work.

![A changed file, an unknown request and a failed output call for different recovery steps.](figures/recovery.svg)

[Full size](figures/recovery.svg) · [HTML source](figures/recovery.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

## Resuming a 1.5.7 film

First check source revisions, permissions and valid listening scope. Hold affected intervals and dependent edits. Preserve prior decisions, successful files and delivery records.

- Before handoff, update evidence and the latest snapshot in the same assignment. Reconnect unknown work before retrying. Follow the [single Pilot repair](../workshop/BALANCED.md#pilot-repair) conditions and limits. After anonymous pairing require a replacement request or expired sources before replacing the pair. Use a fresh `micro` with the same lead Director and inputs only if a combination still needs review.
- After approval 1 route story, pin, type, framing or sound changes to a new `balanced` revision. Reserve `conform` recovery for eligible mask-only changes. An edit change after approval 2 requires showing the revised full film and details and renewing approval 2. Revisit approval 1 if Pilot sources changed.
- Preserve valid edits after a render failure and resume at the affected output. Inspect and hear newly assembled joins there. For an unreadable 12.5 fps proxy, render the same edit at 25 fps. After a Master encoding failure use a new attempt when approval and freeze remain valid.

## Version recovery

Read [the v8 command reference](../workshop/BALANCED.md) and run `workshop task --run RUN_ID` first. Match the delivered file and timestamp to its render ID, edit frame, source PTS, overlapping layers and sound. Keep a new edit in a fresh folder. Recheck both sides of transitions and any sound tail crossing a mix boundary. A direction change reopens all three decisions. An edit change reopens Approvals 2 and 3.

- Repair or explicitly exclude an unreadable permitted file. A Director's drop decision cannot clear a missing observation. Recheck replaced content even when size and timestamps match.
- On a failed mask match or temporary mask, keep the balanced file and assign a new conform revision to the same Director for mask repair. Reconfirm the detail list. Check all outputs at delivery size.
- A missing or changed comparison, combination or detail file blocks the linked decision. Check the actual binding before resuming. For a confirmed transient encoding fault, fix the cause and retry once on a new attempt.
- On a version mismatch, pause new v8 starts. Restore the matched 1.5 environment for existing v8 work. Resume v7 on its original installation, owner and workspace. Never rewrite a version or copy approvals.

## Failure causes and safe resume points

| v1.5.7 interruption | Keep | Resume |
|---|---|---|
| Interrupted `survey` with unchanged permissions and inputs | `completed`, the `cursor` and first-page `skipped` | Repair the read failure. Resume issuance at the failed `offset`. Reopen a lost page or a failed `phase:page_check` at `page_offset`. |
| `replan_required:true`, including a source replacement during issuance or page checks | `completed_count` and the cause | Workshop withholds the paths. Discard the cursor and recheck the revision, assignment and limits before planning the remaining work. |
| Source sound always ends at the same tick | Returned spans, `shortfall_pts` and any `tail_ms` hint | Check adjacent windows and retry once with a different start and sound only. Keep the gap unverified until recovered or [explicitly excluded](../workshop/BALANCED.md#sound-tails). |
| FFmpeg exit 244 | Edit, sound mix and completed outputs | For spans over 60 frames without scene composites or graphic overlays, Workshop retries once in pieces of up to 60 frames. Inspect actual joins. For `segment_failed`, identify the affected range and cause. |

Follow the [survey recovery](../workshop/COVERAGE.md) and [render recovery](../workshop/BALANCED.md) procedures.

| Cause of stop | Preserved work | Safe resume point |
| --- | --- | --- |
| Master render failed | Approved revision, `edit.json`, preview, and earlier attempts | Fix the cause and render the next attempt such as `a02` on the same revision |
| Source used in Pilot changed | Unrelated scenes and untouched originals | Run `start` on that path, rebuild Pilot, and confirm approval 1 again |
| Source used only in full edit changed | Pilot direction, approval 1, and unrelated scenes | Run `start` on that path, rebuild in a new revision, and confirm approval 2 again |
| Unused source changed | Unrelated edits and sound | Renew affected survey evidence and decisions before full review |
| One Pilot assignment failed or output review revealed an editorial issue after adoption | Actual outcome and valid peer confirmation | [Replace the affected side once on the same evidence](../workshop/BALANCED.md#pilot-repair) before pairing. Hold comparison if already paired or the retry is spent. |
| Other expired, failed or cancelled tasks | Last adopted state and finished renders | Ignore late output and use a new task ID and folder if needed |
| Scout, Close look, or Audience unavailable | Active run and local files | Skip the optional role and continue |
| Either required Director unavailable | Local preparation and `brief.md` | Explain the constraint and stop without swapping models |

## Example of isolated recovery

Suppose revision `r01`, featuring the delayed laugh on `S001`, holds approval 2 and `workshop master --run RUN_ID --rev r01 --attempt a01` stops from a local render error. Revision `r01`, its preview, and approval 2 stay intact, so after resolving the error the Coordinator renders `a02` without re-editing. If `S001` was used only in the full film and later changes on disk, running `workshop start --run RUN_ID input/PATH` updates its version, invalidates only cuts referencing `S001` along with their caches and outputs, and keeps Pilot direction and untouched scenes while the Director creates `r02` for approval 2.

## Handoff states and tool errors

Dispatch work in Orca once only when `workshop task` returns `send` as `true` (`false` means the request already exists). If Orca cannot confirm a task state, record `unknown` with `update` and hold without resending. When a linked comparison candidate is `unknown`, pause the other candidate's pilot observation. Cancel only after Orca confirms the stop.

Render a Pilot or preview only after actual `worker_done`, review of the result and confirmation of an unexpired `adopted:true`. A task expiring before handoff closes with `adopted:false`. Expiry after adoption also prevents reuse of the earlier success. For an edit change after `result` follow the table above, obtain a fresh assignment and adopt the replacement. Share the latest successful Master path only after [actual file review](delivery.md#master-check).

Report tool, codec, extraction, or transcription errors with the exact step after removing secrets and personal paths, using aliases such as `clip-03`. Technical recovery (`gpt-6.2-sol`, `medium`) gives technical advice only. If tracking fails, [repair the mask](face-blur.md) across the required interval or choose a more reliable framing.

## When to stop and next step

Stop when a task remains `unknown`, when a required Director or offline render VM is unavailable, when only one Pilot candidate remains, or when a required scene lacks observation evidence (holding only the dependent edit while independent cuts continue). Never overwrite rendered folders, reuse an attempt number, drop required brief effects, or run VM graphics on the host. Next, run `workshop task --run RUN_ID` without `--file` to refresh changed sources and inspect live state before taking the narrowest valid resume step.

## Keep reading

[Resume or restart](https://github.com/soom-kang/film-flow/blob/v1.6.0/docs/recovery.md) · [Workspace and records](workspace.md) · [Workshop CLI and edit.json](../workshop/README.md) · [Earlier contracts](legacy.md)

## Contract 1.6

On quota record open intervals and last adoption. After the original session signals, recheck grants and revisions and resume pending work only. [Integration](../workshop/README.md)
