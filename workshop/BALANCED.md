# Workshop 1.10 · Balanced Preview

Apply [1.10 discovery](COVERAGE.md#review-first) first. Inherit other 1.6 rules. Resume each earlier film on its original contract.

**Local 1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use contract `1.10` in edit.json. Apply [1.10 discovery](COVERAGE.md#review-first) before 1.6 rules.

**English** · [한국어](BALANCED.ko.md) · [Workshop contract](README.md) · 1.10.0

Only the original Coordinator session (owner) issues production commands and records decisions. The Director writes the assigned edit and requests analysis. The user works in chat. In this chapter `workshop` means `.venv/bin/python -m workshop` from the Film Me root. Replace example IDs and paths with actual records. Wait for each handoff.

<a id="preview-first"></a>
## Corrections and first screening in 1.10

Apply these limits alongside existing Pilot recovery and file checks. Resolve essential requirements only before the first successful render. The optional Brief [mask start](FACES.md#preview-first) controls whose masks apply. Skip extra samples for exempt roles.

- Review the flow and required direction at normal speed. Do not return fleeting caption contact or subjective mix preferences for polish. Hold affected files for privacy exposure, unauthorized sound or missing mandatory checks. Batch serious problems such as broken dialogue or recurring black frames.
- After a successful output in the same stage, supply one reason on Director `assign`. Autonomous `repair` contains the latest `render_id`, `reason` (blocking or major), `impact` and `outcome`. Give times in `instructions`. Keep existing Pilot `retry_of` and session restrictions.
- For a user batch include the exact `user_request` and `feedback` with the reviewed file’s `delivery_id` and first actual `message_at` with timezone, after delivery and before assignment. Use the same receipt for both replacement Pilots. Specify the selected film session. Carry the same `value.feedback` to the revised full preview’s first `shown`, even after an intervening repair.
- One accepted autonomous correction per candidate or film lineage, stage and feedback round. Reconnection and missing evidence do not debit it. Check the target on `repair_required`. On `repair_limit`, stop and report remaining problems. On `render_already_completed`, retrieve the existing file. Resolve repeated failures before retrying.
- Start with `change_set` and `joins`. Follow caption motion, reframing and masks, split audio, tails, overlaps and shifted timing. Revisit the whole audio mix after global normalization changes. Expand to the entire affected dependency when uncertain. Never transfer approval or output review to new files.
- Read `first_preview` in `task --metrics --compact` and `task --budget`. Separate request, drafts, comparison, delivery, selection, full readiness and actual delivery. `pilot_metrics.drafts_at` is when both initial renders finished. `elapsed_s` includes waits. `since_selection_s` starts at choice. Neither measures an undelivered film. Missing usage remains unknown. `lifetime_outputs` and `lifetime_repairs` include later work. Technical recoveries overlap successful counts. Failed counts cover movie generation.

<a id="story-scope"></a>

## Listening scope before editing

In 1.5.7 every `action=brief` must repeat the initial scope, `listening_scope=pilot` for a Pilot-only request or `film` for a full request from the start. Missing or invalid scope blocks with `listening_scope_required`. Changes block with `listening_scope_changed`. Pilot and micro use that original scope. Balanced and conform always require the whole permitted film. Expanding from a Pilot leaves the first Brief intact.

A grounded sound word can use `effect=accent` and direction `elements`. Keep it distinct from speech motion `kinetic` and graphics `reaction`. Both candidates share the event, source revisions, samples, grants and palette.

Version 1.5.7 adds `update.audio_scope`, `update.capture_scope`, `listen_returns` and `listen_status` under the [source listening contract](COVERAGE.md#listening). Recheck scope on edit open, adoption and render. The `listening` addition to `task --run ID --metrics --compact` reports adopted `allowed_ms,heard_ms,missing_ms,replay_ms,pending_count,missing_samples_by_time_base,status,reasons`. Sum the union length per heard response block and subtract the union across blocks for replay. Sum integer track differences as rational durations before rounding to ms. This progress summary omits fresh file verification. Follow [phase accounting](../docs/workflow.md#accounting).

<a id="story-handoff"></a>

## Visit and beat handoff for palette 3

In 1.5.7 every Director includes `story.md` and `handoff.json` in `outputs` for `pilot, micro, balanced, conform`. Submit `snapshot, placements, details` and two lists, `visits, beats`, in the handoff file. Set `result.handoff` to the latest snapshot ID. Three-field handoffs and inline alternatives apply only to earlier versions. Use integer global frames at 25 fps and exclusive ends for each pair of `frames`.

| Record | Fields |
| --- | --- |
| `Visit` | `visit_id, event_id, cut_id, arrival_frame, disclosure, name_ref, address_ref, pin_id, reason` |
| `Beat` | `sequence_id, event_id, beat_id, cut_id, source_refs, frames, focus, choice, items, return_frame, next_cut_id, reason, audio_cues, audio_reason` |
| `Item` | `kind, cut_id, frames` |
| `AudioCue` | `clip_id, source_ref, start_pts, end_pts, time_base, purpose` |

1. Use one `Visit` per major destination in `visits`. A displayed visit has one [pin](EFFECTS.md#story-lettering). Cover arrival and first display in beats with the same `event_id`. Explain a delayed appearance in another cut. Supply both references for `public_address`, the name reference alone for `name_only` or `region_only`, and a reason without a pin or references for `omit`. Use `null` for unused references and IDs. Only a public address in the arrival cut may have `reason=null`. With no visits, use an empty list and explain on the line immediately following a standalone `### visits` in `story.md`.
2. Reference permitted evidence in the same event's `source_refs`, or a unique public fact recorded as `### fact ID` in `story.md`. Put exactly the cleared display value on the following line. The Director confirms the specific branch and permission to disclose it. Keep private address candidates and raw documents out.
3. Include at least one `Beat` per sequence. Use distinct beat and visit IDs. Keep `frames` inside the visible anchor picture cut. In `source_refs` use current source observation IDs from this assignment covering material used there. Full edits can also cite valid adopted range IDs and ranges in this submission. Include picture evidence for the anchor. Only `focus=title` tied solely to the first unpinned title on the full film’s mapped `effect=title` shot may use an empty list. Include picture evidence for every Pilot and micro beat, subtitle, scene heading and beat combining the episode title with other items. Use `focus=opening` for teaser beats and link them to a later main-story beat for the same event.
4. For a pause use `choice=hold`, an empty `items` list and a reason. For `emphasize` give actual items, a reason and either a `return_frame` within the cut or the immediately following `next_cut_id`. The last cut may use the end boundary. Use `null` for unused return keys. An item must appear or sound during its beat and may belong to just one beat.
5. For `Item.kind` of `caption, kinetic, title, diary, reaction, accent, location` add `item_id`. Reference phrase emphasis and line motion separately using the same caption ID. A pin belongs to its visit. For `sfx` add `asset_id, start_ms` with cut-relative milliseconds. For `zoom, transition` use only the common fields. Use the full text interval, the in-cut span from actual scale or center change through hold and return, one entering frame or the real overlap or fade for a transition, and outward-rounded frames through the sound tail. Reference selected transitions. Identify each occurrence of named emphasis, zoom, reaction or sound separately.
6. Use `audio_cues` for meaningful speech, replies, laughter and tails even on a hold. Choose `purpose` from `dialogue, reply, laugh, tail, ambience`. Supply original audio PTS and time base, evidence covering that interval and the actual audio clip ID. Map to the 48 kHz mix independently of picture speed, excluding muted samples. If the list is empty, explain ambience, silence or deliberate removal in `audio_reason`. Otherwise it may be `null`. Caption speech and audio crossing, changing or overlapping at a boundary are tracked separately. Resolve omissions, duplicates or invisible references at `review / story_reference_required`.

When two layers show different times in one source, cite the PTS of a frame actually displayed in the anchor cut. A return to base framing followed by another zoom in that cut gives two `zoom` items. Set the return after each claimed item has begun moving, appearing or sounding. Use the cut that actually takes over after the beat starts for `next_cut_id`. Exclude the preceding cut underneath a dissolve.

In [single-side Pilot recovery](#pilot-repair) for this version, a different Director session gives `blocked / retry_session_changed`. Anything other than one valid connected peer gives `blocked / retry_peer_required`. Hold comparison until the existing assignments and sessions are confirmed.

<a id="story-output"></a>

### Checking each palette 3 output

The Coordinator reads `rendition.story_windows` for a render or `story_windows` for an extract in the adjacent `binding.json`. The result's `story_count` counts targets. Each row supplies `target_id, owner_id, kind, cut_id, ref, phase, windows, method, fps` and any applicable file index. Keep `before, motion, read, return, sound` separate. Include `source_audio, audio_join`. Start with 12 frames on each side of a join, extend through relevant speech and laughter, and include recovered joins for that file.

- In `kind=output` give the corresponding `basis`, `value.render_id` or `value.extract_id`, and `value.story_checks` alongside `value.checks`. Each entry needs `target_id, cut_id, from_frame, to_frame, method, result`. Use no index for the full file. Add only zero-based `detail_index` for a detail or `piece_index` for a piece. Existing piece `checks` also need `piece_index` where overlapping ranges are ambiguous. File time zero is that file's first global frame.
- Each entry stays inside one continuous interval. Open overlapping intervals once and record outcomes for each target. Cover every displayed interval for each file. Only a piece with no target intersection may use an empty new list. If a required visual interval has no even global frame at 12.5 fps, render the same edit at 25 fps.
- The specified `visual, technical, listening` method must yield `verified`. Only `sfx` with confirmed presence and timing and a pending taste judgment may use `technical / listen_pending`. Without an authorized way to hear required audio, the Coordinator withholds output confirmation and reports `blocked / audio_unavailable`. Workshop returns `review / story_check_required` for a submitted check marked `missing` or omitted, and `blocked / basis_changed` for revision or file mismatches. Complete both sets of checks before writing `checked` and opening `full_ready` for an eligible full film. Keep the separate [file review](../docs/delivery.md#story-checks) for anonymous copies and the Master.

## Start and resume

Use matching Film Flow and Film Me `1.5.7`, workflow `v8`, contract `1.5`, engine `7`, no `mode`. Check the installed package, project and Orca instructions and the live `gpt-6.3-astra xhigh` Coordinator before starting. Hold new starts on any mismatch. Keep older Runs on their original installation, sessions and workspace. Do not edit seals or move approvals.

| Owner command | Purpose |
| --- | --- |
| `workshop start --workflow v8 --run example input/event input/trip` | Start only on an explicit production request with authorized files. The Run folder may already contain `brief.md`. Give the returned transfer notice once. |
| `workshop task --run example` | Inspect tasks, current adoptions, snapshots, renders, pairs, the first full preview, confirmations and attempts before resuming. |
| `workshop task --run example --budget` | The owner reads open assignments, elapsed time and time to the next delivery. |
| `workshop task --run example --metrics --compact` | Read totals for source and edit samples and reported model usage first. |
| `workshop task --run example --metrics` | The owner reads saved timing for the first pair, source hashing, Pilot and overall usage by reported model, events and attempts. This query skips source refresh and leaves the production record unchanged. |
| `workshop start --run example input/event` | Reopen a repaired source or register more authorized footage. Recheck affected work. |
| `workshop start --workflow v8 --run remake --restart example input/event` | Only after the earlier work has ended and the user asks for a remake. Carry over permitted paths and direction notes alone. Rebuild the Brief and all permissions. |
| `workshop task --run example --file work/film-flow/example/tasks/brief.json` | Submit one owner-authored JSON object with an `action`. Use a separate file under this Run's `tasks/` for each action. |

### Before observation

1. Record the initial request time and source, restrictions, required moments and effects in `brief.md`. Apply transfer, source, track and model limits before observing or assigning. Use `action=limits` with the complete `sources`, `models` and `external` replacement. Use `source` and `reason` per exclusion, with optional `track` (`picture` or `sound`, both when omitted) and `ranges`. Exclude a failed item only as a whole. See [source registration and exclusions](COVERAGE.md#sources). Keep an unreadable allowed item pending until repaired or explicitly excluded. Stop affected dispatches in `stop_and_cancel`.
2. Submit `action=brief` with `requested_at` (ISO timestamp with offset or `"unknown"`), new `brief_revision`, the original `listening_scope` and nonempty `requirements`. Each requirement has a unique `id`, applicable `profiles` from `pilot`, `micro`, `balanced`, `conform`, and nonempty `target` and `evidence` text. Include full-film obligations on both full profiles where applicable. Use separate IDs for required demonstrations. For a specific effect include `requirements[].effect` as `caption` (emphasis), `kinetic` (spoken caption motion), `sfx`, `zoom`, `transition` (including cutaways), `location` (pin), `title` (without a pin), `diary` (bottom reflection), `reaction` (native reaction) or `accent` (expressive word). Omit it for a story judgment. Give candidates a neutral description.
3. Optional fields are `source`, `direction_notes`, `sfx_ids`, `husband_blur_from` (1.10), `face_roles` and `privacy`. Omit `sfx_ids` for the [local vlog shortlist](EFFECTS.md#preparing-vlog-sounds) on a new film’s first Brief. Provide specific allowed IDs to replace it, or `[]` and no SFX obligation to disable cues. Pass only the returned `presets` and `sfx` choices to candidates. `face_roles` and `privacy` default to empty. In a couple’s vlog, add the established male partner’s role to `face_roles` for standard face-only masking. Each explicit stronger mask exception needs `role, source_revision, time_base, start_pts, end_pts`. Use a new Brief revision for changes.
4. For default `$film-flow` direction give `caption`, `kinetic`, `sfx`, `zoom`, `transition` and `location` separate requirements on `pilot`, `balanced` and `conform`. On `balanced` and `conform` separate the [teaser](../docs/creative-direction.md#opening) of about 20–30 seconds from the title shot (`effect:"title"`). Scope `micro` to the combination under discussion. Apply explicit requests and limits first. Never record defaults as user quotes or approvals.
5. Describe [what cues the type](EFFECTS.md#kinetic-type) and the moment to inspect in existing `target` and `evidence` text. Give both Directors the same event and direction on spoken emphasis and motion, the delayed response and the handoff from arrival heading to fixed pin. In the film, follow the main title with a subtitle when it adds context. For `balanced` and `conform`, describe how subtitles, headings, views and reflections connect scenes under the continuity requirement. Omit `effect` for that requirement.
6. On 1.5.7 after the initial survey and before both assignments, require `diary` for both if the speaker's perspective is grounded and there is a speech gap. Require `reaction` for both when a changing expression, gesture or object is visible. Put the shared moment ID and cue in `target` and what to examine in `evidence`. Keep applicable obligations on both full profiles. Preserve the initial request time on a new Brief revision. Record why a default lacks a basis. If another permitted moment cannot meet an explicit requirement, hold that handoff.
7. Optional `reaction_kind` applies only to `effect` set to `reaction`. Choose one of `shake`, `impact`, `arrow` or `ring`. Give each required kind its own ID. Omit the field to let each Director choose from the [four kinds](EFFECTS.md#cut-accents). Put mandatory full-film composites under a separate story requirement.

On expansion, record [first-track restrictions](COVERAGE.md#first-audio-only) separately for revisions where the user excluded the second track, then refresh the listening scope.

<a id="sound-tails"></a>

### Sound tails during the first survey

Pause issuance and obtain the user's exact exclusion first. The owner can include `narrow_task` (the active task ID) in `action=limits`. Preserve all previous `sources` in order, `models` and `external:true`. Append one `track:"sound"` row per affected alias with its reason and a single `ranges` interval from inside the current grant through the registered sound end in ms. Leave a nonempty grant. A missing tail stays pending until the user decides.

This applies only to the selected, bound, live balanced Director with unchanged direction and policy, no base, no draft, no coverage file and no affected adopted dependency. Success returns `narrowed.task` and `narrowed.sound` keyed by source revision. The ledger stores the former grants, exclusions and time. Reconnecting shows `narrowed_at`. Keep the same session, Dispatch and request. Deliver only the revised bounds to that Director, discard the old cursor and resume with the affected sources and remaining work. Keep valid receipts. Replace any request that crossed the restriction, including its picture if it was a mixed request. Old files do not confer access.

An audio stream that starts late retains its valid opening requests. A request crossing the excluded sound or a picture referencing that request through earlier sheets cannot serve as evidence. Workshop drops these references from `--seen` and issues the required pictures. On `excluded_sound_receipt` cite a new ID within the current grant.

If ineligible, Workshop still applies valid limits and reports affected assignments in `stop_and_cancel`. A null `narrowed` does not authorize resumption. Recover a lost response by repeating the last identical `limits` request while the same conditions hold. Never revive an expired request. Use the usual cancellation and new assignment route if needed.

### Time and usage

The owner's `workshop task --run ID --budget` returns the current stage, open assignments, edit length and `elapsed_s` from the original request through first Master delivery or now if pending. Include waits and retries. An unknown start yields `unknown`. `shown_elapsed_s` gives first deliveries per stage excluding extracts. In `targets_by_finished_minutes` a finished ten-minute film has 120 minutes. A one-hour film has a 240-minute goal and 300-minute ceiling. `goal_s`, `limit_s` and `remaining_s` are seconds. Remaining time becomes negative after the ceiling. Never cut the story or skip checks to meet a budget.

`goal_remaining_s` measures time left to the goal. `checkpoint_remaining_s` measures time left to the next first delivery (`next_checkpoint`). Plan first Pilot, balanced and Master deliveries at cumulative minutes 15, 80 and 100 for ten minutes of film or 20, 155 and 210 for an hour. These targets reserve 20 and 30 minutes respectively for waits and repairs. If negative, check the bottleneck and work left immediately. The next checkpoint and its time left are null after first Master delivery.

`--metrics` includes the same `budget` and per-assignment `tasks`. The `all` totals still cover worker assignments. `owner_source` separately counts the Coordinator's initial source observations. The command does not measure Coordinator tokens. Each task's `source` reports local observations, pictures issued, sheets, per-track cache hits and extraction time separately from model delivery. Missing historical counts yield `unknown` for `source_frames_issued` and increment `unmetered_observations`. Record only reported `usage`. Never double count cache reads or infer the percentage of a weekly allowance.

Input, output, cache reads and cache writes each have a separate total per model. If any assignment lacks a value, that field stays `unknown` for that model. Other fields keep their values. Consult `tasks` in the full report for individual submissions.

`--metrics --compact` returns totals without individual `tasks`, `events` and `attempts`. `referenced_frames` counts matching source pictures left off the sheets. `edit_survey` counts receipted edit survey `windows`, `pictures`, `sheets`, `segment_frames` and `mix_windows`. Reopening an identical receipt does not add another window. These counts do not describe all observations, model reads or billed tokens.

Both views report `unverified_receipts` separately for source observations and `edit_survey`. Workshop checks the receipt, the observation result and their counts. It checks file identities and compares content hashes if the identities changed or were never recorded. A missing, unsafe or inconsistent result adds one to `unverified_receipts` and stays out of local totals. If Workshop cannot list the private receipts, that count is `unknown`. Other assignments and reported model usage remain available.

Workshop skips a preparation when it can confirm that its folder was never published. If the output path is unsafe, even a pending receipt is unverified because the folder cannot be checked. A legacy receipt with no publication marker and no folder cannot distinguish interruption from loss. It stays out of both counts until the same content is recovered. Pilot comparison and reuse always check file contents.

## Assign and adopt

`action=assign` requires a fresh `id`, `role`, `model` including effort, and scoped `instructions`. Use Film Flow's role table. Provide `sources` or a current `base` and the relevant `cuts` IDs. Group each source once, for example `{"source":"S001","version":"v1","picture":[[0,6000]],"sound":[[0,6000]]}`. Track ranges are half-open source milliseconds or `"all"`. Omitted tracks grant nothing. Set `output` to a new Director folder or use the default `packets/ID` for a supporting role. Supply `session` and `dispatch` only when known. `user_request` records an explicit exception and cannot waive the v8 pair or session checks.

| Director profile | Additional assignment fields and scope |
| --- | --- |
| `pilot` | Two separate Directors with different models and sessions. Use `output=pilot/NAME`, the same `pair_id`, sources and `common` object. No `base`. Give both the same actual samples and allowed indirect sound evidence. Connect both sessions before observation. |
| `micro` | Before Approval 1, use a new `pilot/NAME` for an optional 8–12 s combination. Keep the shown pair's `pair_id`, base Director session, model and sources. Supply the choice fields below. |
| `balanced` | After Approval 1, use the selected Director's session, a new `revisions/rNN` and `height` of 540 (default) or 360. Use a new revision for each edit. |
| `conform` | A new Director task is only for mask recovery using the latest revision as `base`, affected `cuts`, same Director and unchanged story. Ordinarily the owner renders the unchanged balanced revision directly. |

`common` contains a nonempty `event`, matching `samples` specification and ordered `moments` with unique `id`, `source_revision` such as `S001/v1`, integer `pts` and `time_base`. Workshop binds the palette. Keep directions independent of model identity. Follow [single-side Pilot recovery](#pilot-repair) for replacement.

- Send only when `send:true`. On `action=update` give `id`, actual `session`, `dispatch`, `reported_model`, `reported_effort` and `state` (`assigned`, `running` or `unknown`). Record unavailable metadata as `unknown`. Hold mismatches. Bind `audio_tool` only as allowed by [observation rules](COVERAGE.md#evidence). Never resend an unknown task. Use `action=cancel` with `id,reason` after confirmed cancellation.
- Inspect the assigned `edit.json` in order with `survey --edit --compact` and use `observe --edit` for detail. Use the [common cut fields](README.md#editjson) with `contract:"1.5"`, `rev`, `sources`, `sequences`, `music:[]`, fixed 1080p25 `output`, optional `graphics,composites,sfx` and the [1.5 effect rules](EFFECTS.md). Resolve [face appearances and masks](FACES.md) before completion.
- After actual worker completion, submit `action=result` with `id`, `state:"completed"`, `worker_done:true`, and `outputs` relative to the assignment. Include the Director's `edit.json` and [survey files](COVERAGE.md#ranges) where applicable. For failures use `state:"failed"`. Optional `usage` accepts nonnegative integers or `"unknown"` for tokens (`input,output,cache_read,cache_write`), `images_delivered`, `inference_ms` and `model_wait_ms`. Keep cache creation separate. Follow the provider's input accounting and leave unreported fields unknown.
- Director results include `placements` mapping every applicable requirement and Pilot moment ID to a nonempty list of actual cut IDs. Include conform effect placements on the balanced edit too. Propose `details` as frame pairs for fine lettering, pins, face boundaries, quick reactions and transitions. Render only after checking `adopted:true`. Retain the returned adoption `basis`.
- The Director writes the [five fields](#story-handoff) in the assignment’s `handoff.json`. List `edit.json`, `story.md`, `handoff.json` and the other required files in `outputs`. In `action=result` use `handoff` equal to the latest ready snapshot ID and omit both inline fields. Workshop checks the snapshot, current edit and handoff bytes as well as the normal adoption rules. Use the current story note to resume at the last inspected interval and remaining decisions. The file carries no completion, usage or approval.

The Director completes the [edit review](../docs/delivery.md#story-checks) before handoff. Link teaser and payoff times, diary evidence and purpose, and missed treatments and repairs in `story.md`. Briefly record each key line’s role, item ID, edit interval and action that cues it. Use **cut IDs** in `placements`. Map the title requirement only to the episode title shot. Subtitles and headings also register as unpinned title candidates. Map `diary` and `reaction` to the main picture cut carrying each entry. Map shared moment IDs too. Note the diary speaker and each reaction's target and return in `story.md`. Keep these notes out of `handoff.json`.

For a 1080p check of a handoff, propose **one** `details` range from main title entry through subtitle clearance and **one** from arrival heading entry through the pin and name’s reading hold. Adjacent ranges that merely touch stay separate. Include the actual cuts where subtitles, headings or reflections connect scenes in `placements` for the relevant continuity requirement.

<a id="pilot-repair"></a>

### Single-side Pilot recovery

Stop comparison for an editorial defect such as a caption covering a reaction. Fix an open draft within its assignment. For a valid edit with a render-only failure use [output recovery](#errors-and-recovery). Replace one closed `pilot` side as follows **before Approval 1 and before `neutral` creates the anonymous pair**.

1. The owner inspects the original request alongside `tasks[].task`, `state`, `adopted`, `expired`, `edits` and `pairs` with `workshop task --run ID`. One correction per pair and model is available after a failed first assignment or a defect found in the actual file after `completed` and `adopted:true`. Preserve the recorded outcome. Reconnect `assigned` or `running` work. Recover `unknown` status before any further dispatch.
2. Confirm continuity of both sessions and a valid peer assignment. Under the same Brief use `action=assign`, a fresh `id`, `role=director`, `profile=pilot`, a new `output=pilot/NEW` and `retry_of` set to the **original Workshop assignment ID**. Preserve `pair_id`, `model` including effort, `sources` versions and picture and sound grants, `common` event, ordered moments and samples, and the palette. Give the affected time and repair scope in `instructions`. Omit `base`, `cuts` and `reuse_faces`. On successful reassignment Workshop expires the original assignment and its edit as `pilot_retry`. Retain all files.
3. Only on `send:true`, continue the original Director session and bind the real session and Dispatch to the new ID via `action=update`. Stop before access on a fresh session or uncertain pair binding. Reissue **all matching source samples, permitted transcripts and levels including additions** to the new assignment alone, covering each moment's PTS. Never send WAV, copy expired evidence or show the peer edit.
4. Recheck the new composition, masks, latest snapshot and handoff. After actual `worker_done` and `action=result` with `adopted:true`, run `workshop pilot --run ID --candidate NEW --profile pilot` and inspect its moments, effects and masks before recording `kind=output`. Keep the peer's valid confirmation. With one checked render per side run `workshop neutral --run ID --packet PAIR_ID NEW PEER` using candidate folder names. Recheck both anonymous copies and `moments.json`, show them together, then record `shown`.

For `2 review` with `common_evidence_required` or `output_required` compare the issued evidence and render confirmations. Never backfill a closed assignment. A pair already in `pairs` is fixed even before showing. Hold comparison and explain `3 blocked` on `common_required`, `common_changed` or `retry_limit`, or missing authority or continuity.

Consider a fresh pair only after previous work closes and the user requests replacement or the comparison basis genuinely expires, for example on a source change. The `pilot_retry` history alone never resets the limit. Supply the user's words in `user_request` to replace a valid adopted pair. Match both sides under a fresh `pair_id`. Never select a sole candidate or substitute `micro` or a full revision. After Approval 1 follow the [recovery rules](../docs/recovery.md).

## Output profiles

Director `snapshot` and `face-track` responses include `unplaced_sound_count` and, when nonzero, `unplaced_sound_ms` for intervals without source sound clips. Consider effects and actual levels separately. The Director checks intended pauses and decides any changes before closing the task.

Both sessions can research after binding. Begin parallel editing once the Coordinator confirms `listen_status` is ready for both tasks. Process each successful `worker_done` as it arrives. Render and inspect each Pilot once it has `adopted:true`. Create the anonymous pair only after both output checks.

All edit frame pairs use the global 25 fps clock, start included and end excluded. The proxy displays globally even frames. Picture sampling does not alter the audio, captions, masks or cut times.

| Owner command after adoption | Result |
| --- | --- |
| `workshop pilot --run example --candidate cut-a --profile pilot` | 720p25, usually 45–75 s, at most 90 s. Render and confirm each candidate separately. |
| `workshop neutral --run example --packet pair01 cut-a cut-b` | Two checked 25 fps copies in shuffled order, `moments.json` in ms and a pair `basis`. Keep `receipts/neutral-map-PAIR.json` private. Check both copies against the same moments before showing them. |
| `workshop pilot --run example --candidate mix01 --profile micro` | Optional 720p25 combination with its own render ID. |
| `workshop coverage --run example` | Full survey must be ready, including drops. A Pilot may proceed on its shared event. |
| `workshop preview --run example --rev r01 --profile balanced` | Full feedback copy at 960×540, 25 fps by default. Only here may the owner set `--height 540\|360` and `--fps 25\|25/2`. Disclose the actual format. Odd edit frame counts retain 25 fps with `fallback=odd_frame_count`. |
| `workshop preview --run example --rev r01 --profile conform` | After details confirmation, render 1280×720 at 25 fps and the 1920×1080 detail files at 25 fps. Review the bundle together. |
| `workshop master --run example --rev r01 --attempt a01` | After Approval 2, restore the frozen bundle and render `output/film-flow/example/r01/a01/master.mp4` at 1080p25. Inspect the file and retain its returned `basis`. |

The profile flag is mandatory on `pilot` and `preview`. Never pass `detail` or `master` as a render profile. Workshop stores `private/renders/PLACE/PROFILE/RENDER_ID/preview.mp4` and any `detail/NNNN.mp4` separately by binding and actual format. Use the returned `path`, `render_id`, `basis`, `details`, `format` and `purpose`. A file alone does not clear delivery.

Workshop copies the video and sound streams without re-encoding and removes identifying metadata. Before delivery, inspect picture, sound and key moment times in both anonymous copies.

<a id="output-checks"></a>

## Owner confirmations

Review the [actual files](../docs/delivery.md#story-checks) after rendering and before sharing. Check teasers, payoffs, reactions and their tails. Match `story.md` to the visible main title for `title`, the moving spoken caption for `kinetic` and the settled pin and name for `location`. Inspect how subtitles, scene headings and diary lines enter, hold and clear individually, even within the same shot. Point `checks` only at intervals inspected on that output. Distinguish [cue evidence](EFFECTS.md#sound-evidence).

Use `visual` checks for `diary` and `reaction`. Overlap the actual diary or requested kind on the assigned cut. Include shake movement between the two unchanged endpoints. For `kinetic`, include a frame from the spoken caption’s changing pose. On a 12.5 fps full preview the intersection must contain a globally even frame. If motion goes missing before delivery, render the same whole edit at 25 fps and inspect it. Verify parentheses and reading time at bottom center, the clear center of the rays, arrow and ring targets, the return from shake and mask coverage on both sides.

After actual delivery of both Pilots, recording `kind=shown` with `value.pair_id` returns `pilot_metrics` to the owner for that pair. Both durations start at `requested_at` and include waiting time. `pilot_elapsed_s` ends when both anonymous copies are ready. `pilot_shown_elapsed_s` ends at the first delivery time or recorded fallback, even after a repeat delivery. Do not add these durations.

`models` totals reported usage by model for the pair including retries. `retries` counts retries. Missing values remain `unknown`. Never wait for a usage screen. For more detail, read `--metrics` after delivery. Its `pilot` usage includes attempts across all pairs. The historical report cannot authorize production.

Submit one `action=confirm` per check with unique `id`, `kind`, Director `task`, its output folder as `place`, actual `profile`, current `basis`, `evidence` and `value`. Use `evidence:[basis]` with the actual ID, except for `role`, which uses assigned source observation IDs. A matching repeat ID reuses a record. A conflicting ID is blocked. A confirmation never records a user's decision.

| `kind` | Basis and `value` |
| --- | --- |
| `role` | Active Director's analysis basis. Inspect `workshop task --run example --analysis BASIS` locally. Use the [source PTS and track fields](FACES.md). |
| `manual`, `temporary` | Internal mask extract basis and exact `role,cut,from_frame,to_frame,mask_id`. Confirm only after inspecting every frame at the stated resolution. Re-run analysis before adoption. |
| `details` | Adopted revision basis, `profile:"conform"`. Combine the Director's and user's ranges, merging overlaps. Give `{"ranges":[[250,325]],"reason":"Face at frame edge"}`. Use `[]` with a reason only if no ranges are required. Omission yields `details_required`. A changed list needs a new bundle. |
| `output` | Basis of an actual `pilot`, `micro`, `balanced` or `conform` render or a user extract. Supply `render_id` or `extract_id` respectively, plus nonempty `checks`. In 1.5.7 include [per-file `story_checks`](#story-output). Confirm before showing. |
| `shown` | After actual delivery, use the pair, render, extract or Master basis and a new `delivery_id` plus the corresponding fields below. |

Each output check needs `requirement_id,cut_id,from_frame,to_frame,method,result`. Use a range within that cut and the actual output. Cover every profile requirement and each Pilot moment on the main file, with extra checks for every detail using zero-based `detail_index`. At 12.5 fps include a displayed globally even frame in each main check. Render at 25 fps if the required moment is missing. Check every piece of an extract. Check inside the actual effect window. Use `visual` for picture effects and `technical` or `listening` for `sfx`. Report `verified`, `listen_pending` or `missing`. A structural match cannot establish story continuity or legibility. A missing requirement stops delivery. Follow [per-cue file checks](EFFECTS.md#sound-evidence) before deferring mix preference. Inspect masks, including all frames omitted from a proxy, and check the actual 1080p details and Master against frozen masks.

For a detail showing only a subtitle, heading or reflection without its own effect requirement, use the **continuity requirement ID** mapped to that cut as `requirement_id`. Record `detail_index`, `visual` and the global frames inspected inside both the file and the cut. Keep the text item ID and motion in existing notes. Never credit `title` or `location` where the main title or fixed pin is absent. If no requirement applies, hold confirmation and include the connecting scene when reconfirming details within the permitted scope. Recheck a new bundle if the list changes.

Only a checked `purpose=full` output with `full_ready:true` qualifies for full review. Optional Audience gets the first such `balanced` file once by assigning its `base` only, without sources or cuts, to a fresh permitted session. Use `observe --preview`. Do not wait for Audience to collect user feedback.

For example, if one pinned title is the only requirement and the bundle contains one detail, inspect it in the full file and again in detail 0. Use actual evidence and replace all placeholders.

```json
{
  "action": "confirm", "id": "cf12", "kind": "output",
  "task": "dir-full", "place": "revisions/r01", "profile": "conform",
  "basis": "<render basis>", "evidence": ["<render basis>"],
  "value": {
    "render_id": "<render ID>",
    "checks": [
      {"requirement_id":"place1","cut_id":"c07","from_frame":250,"to_frame":280,"method":"visual","result":"verified"},
      {"requirement_id":"place1","cut_id":"c07","from_frame":250,"to_frame":280,"method":"visual","result":"verified","detail_index":0}
    ]
  }
}
```

### Delivery and chat decisions

For `shown`, put `delivery_id` and the file identifiers inside `value`. Keep `profile`, `task` and `place` at the top level. For `action=decide` copy the user's actual words into `text`. Never infer acceptance from feedback or a file.

When the actual time is available, include `value.delivered_at` in ISO 8601 with a time zone, from file readiness through receipt of the request. `pilot_clock` and the budget's `shown_clock` distinguish `delivery`, `receipt` (no time supplied) and `legacy_record` (earlier event end). `received_at` precedes the file recheck. The event `end` includes the recheck.

<a id="master-delivery"></a>

Anonymous pairs and Master have no separate `kind=output`. Record review of the actual copies and timetable or the [required latest Master checks](../docs/delivery.md#master-check) in existing notes. Withhold even the path until they pass. Only after actual Master delivery use `action=confirm`, a fresh `id`, `kind=shown`, `profile=master`, the final edit's `task` and `place`, and the returned Master `basis` with `evidence:[basis]`. Put `rev`, `attempt` and a unique `delivery_id` inside `value`. Record Approval 3 below only on the user's explicit acceptance of that attempt.

| What was delivered | `shown` fields | Decision |
| --- | --- | --- |
| Anonymous pair | `pair_id`, profile `pilot`. Look up the task and place of public `pilot-a.mp4` in the owner summary. Never infer them from input order. | Approval 1 uses `decision:"direction"`, `pair_id`, `base_label` and optional choice fields. Omit `output`. |
| Combination | `render_id`, profile `micro` | If shown, add the latest `micro_render_id` to Approval 1. Include the user's `difference_text` if the final mix differs. |
| Feedback or user extract | `render_id` for balanced or `extract_id` for an extract | Feedback only. No approval. |
| Complete approval bundle | `render_id`, profile `conform` | Approval 2 uses `decision:"preview"`, `output:"revisions/r01"` and that `render_id`. |
| Final file | `rev,attempt`, profile `master` and the final Director task and place | Approval 3 uses `decision:"final"` and `output:"r01/a01"` for the latest successful, delivered attempt. |

For direction and micro assignments, `base_label` selects `pilot-a.mp4` or `pilot-b.mp4`. Optional `elements` maps `caption,kinetic,sfx,zoom,transition,location,diary,reaction` to one of those labels. Omitted elements follow the base. Optional `adjustments` maps `caption_size,kinetic_intensity,sfx_density,sfx_level,zoom_intensity,transition_density` to `lower`, `same` (default) or `higher`. Both maps default to `{}`. If the base is unclear, ask only for that choice. Give the chosen Director only the selected direction. Pass requested reaction strength changes to the chosen Director in the user's words. Keep `adjustments` keys unchanged.

## Extracts

The active Director requests `workshop snapshot --run example --task dir-a --edit` for a draft without face roles, or `workshop face-track --run example --task dir-a --edit --profile pilot` for one with roles. Refresh after changes. A long reply gives a `report` filename for pending ranges, analyses and masks. Open only the named file in the Director’s assigned folder. For an extract from a draft use the returned **snapshot ID** as `basis`, distinct from a role analysis basis.

The owner submits `action=extract` with unique `id`, `purpose`, `task`, `place`, `profile`, `basis` and nonempty `ranges` of edit frame pairs. In 1.5.7 every extract runs at 25 fps. For `balanced` extracts specify `height` and `fps:"25"` together or omit both. Reserve `25/2` for full feedback renders. Earlier Runs retain their original extract rules. Use the actual returned file format. The legacy `range` command is blocked for v8. Four purposes stay under `private/extracts/PLACE/PURPOSE/ID/` with `full_ready:false`. They never qualify for Audience, timing goals, approval or Master.

- `mask_check` returns internal-only proposed masks and `2 review` at the assignment height and 25 fps. A 540p manual mask can produce `2 review / mask_check_required` at 360p. Use a fresh balanced assignment at the new height and inspect the whole interval.
- `work_segment` prepares internal pieces from cleared balanced ranges after Approval 1.
- `interim` requires an explicit user request during an active balanced edit. First submit `{"action":"request","id":"rq01","purpose":"interim","text":"<user words>"}`, then add the returned `request_id` to the extract. Confirm rights, survey and masks for the selected ranges. Disclose all `unreviewed` gaps.
- `supplement` uses the already shown 25/2 balanced parent's render basis and `parent_render_id`. Rebuild only those ranges at the same height and 25 fps. If a reaction disappears **before** delivery, render the full revision again with `--fps 25`. For both user extract types, check `output` and record `shown` using the extract's own returned basis.

When a 1.5.7 user extract check cites an effect requirement ID, overlap the actual effect on the named cut in that piece. `interim` binds these intervals to the draft snapshot. `supplement` uses the adopted placements and effect windows. For ranges without that effect, cite an applicable story requirement. Extract checks never count as full-film confirmation or approval.

## Errors and recovery

On FFmpeg exit 244 for a plain picture segment longer than 60 frames, Workshop retries that segment once in pieces of at most 60 frames. It skips this split where a custom composition or decoration overlaps. Keep the edit and sound mix unchanged. Review `joins` in any `recovered_segments` returned by observation, extract, preview or Master against the actual output. For `segment_failed`, review the failed frame range and error while preserving successful edits and files. The full metrics include recovered joins in Master `attempts`.

For v8 status commands read the JSON result and exit status together. `0 ready` is local to the command. New syntax errors exit 1. Never treat a usage message without JSON as `review`. `2 review` needs a missing judgment. `3 blocked` needs a corrected scope, input, format or decision. This includes a rejected direction choice. `4 failed` includes permanent errors. Retry a confirmed transient local fault only once after repair on a valid task. `5 unknown` forbids duplicate work. An encoding retry needs a fresh attempt and still-valid Approval 2. Never use a new attempt to bypass a changed approval. Consult [recovery](../docs/recovery.md) before changing a revision.

<a id="palette-4"></a>

## Contract 1.6

For 1.6 targets_by_finished_minutes is empty. Use preview for the current selection through its first full balanced delivery. reviewed_at belongs to that file. The first pair has a separate 90-minute goal.

Record the zoned direction message time as message_at. It cannot precede the known delivery of the latest micro or, without a micro, the pair. After selection edit only prepared events. Resolve every required interval of the final edit before adoption. Use snapshot change_set and joins to repair adjacent speech. Keep individual checks and story_checks when sharing a viewing window.

Verified output_audio requires target, zero-based file index, id, decision_ref (separate transfer permission), exact file sha256 and recipient (Coordinator model and effort separated by one space). Identify target.kind as render (place, profile, render_id), extract (extract_id), pair (pair_id) or master (rev, attempt). Order detail files after the preview and anonymous files A then B. After hearing the block, submit output_listening with target, index, id, heard=true and item (tool_call_ref, response_ref, block_index). Continue gaps with new IDs. Reissue only after confirmed non-delivery. An absent track requires silent_decision matching an explicit prior brief.silent_outputs approval for the profile, pair, extract or master. Finish existing output checks when gaps are empty. Immediately before sharing submit delivery_ready with target and screen_refs per file. Include anonymous copies and Master. Record shown after actual delivery. Its value.delivered_at is mandatory in 1.6.

### Palette 4

Contract 1.6 keeps the five handoff fields. Each Beat adds trigger and intent (1–120 printable characters each) and intensity (L1 cinematic, L2 vlog, L3 entertainment, L4 comedy). Keep evidence even for holds. Give phrases a caption ID. Reference phrases as kinetic and, with emphasis, caption. Use zoom for camera. For retime use kind, cut_id and global half-open frames from onset through the first restored tick inclusive. Check before, motion and return. Large snapshot replies give change_counts, join_count and report. Open the returned report path for change_set and joins. Even on rollback, compare with the preceding snapshot or eligible same-session base. Hints include resolved caption bands, shared styles and neighbours. Never substitute them for checks.

Approval 1 records style_basis for the selected Pilot or matching micro. Compare similar moments and respect mixed elements. Before pair or balanced delivery, add direction_reviews to delivery_ready in screen_refs order. Each object requires pace_ref, reaction_ref, type_camera_ref (owner note IDs with actual file times) and decision=retain. Repair defects first. Keep A and B blind. For balanced also give pilot_match_ref and exactly one of audience_task (completed, adopted, same render and hash) or owner_reason (later_revision for a different render, unavailable if unassigned, pending while open, failed if expired, cancelled or failed, restricted if access prevents participation before adoption). The owner reviews directly in either case. Invite Audience on the first full_ready only. Do not wait for a late reviewer. These records document judgment, never score quality or grant approval.

### Output modes in 1.6

In local mode call output_status for each target. For every audio file inspect the actual encoded track, speech boundaries, sync, silence, peaks, joins and timed SFX against the reference. Hold any defect or missing technical evidence. Submit output_review with target, index, sha256, timecoded note_ref and heard_all=false for technical review only. Workshop checks continuity and decodes the track. Only after real complete listening use heard_all=true and playback_ref. Never transfer a review to another file. An approved absent track still requires output_listening with silent_decision. Never claim listening for that file. On output_track_missing restore the required audio and review the new file before delivery.

With technical=true, reviewed=false and listening_pending=true, ready permits continued checks. In story_checks keep every listening window and file index but submit method=technical and result=listen_pending for those windows. Preserve visual and other technical checks. In checks only confirmed SFX timing with unresolved mix taste can use technical / listen_pending. Do not claim listening. Finish output where required, then delivery_ready with screen_refs and required direction_reviews. Disclose pending indices at delivery, collect listening feedback with the blind choice, balanced feedback and conform approval. Keep private Pilots private. Record shown after actual delivery. Require the user's complete watch and listen confirmation on the latest Master for final acceptance. Verified output retains full receipt requirements.

On output_status, Workshop retries a failed clock measurement once on the same file hash. A persistent invalid_clock blocks delivery and still lists the files. For decide with decision=final include user_ref for the actual message, watched_all=true and heard_all=true after the user confirms the entire latest delivered Master. Only for a previously approved absent track use heard_all="not_applicable".

## Full preview review in 1.10

For local selective balanced snapshot or face-track read creative_windows in the response or its report for long results. Rows give edit start ms, exclusive end ms and accent ID. Prioritize thoughts with up to 30 suggestions totaling at most five minutes. Use only times matched to the shown file. Skip optional Audience by default. Batch feedback, update affected ranges and joins, and deliver a complete checked revision each time. Keep conform approval and full viewing and listening acceptance of the latest Master.

On the first shown receipt of a revised full balanced render, supply value.feedback with the previous full delivery_id and first actual feedback message_at in the batch including timezone. Use another place under the same direction. Omit when unknown. For invalid_feedback_source inspect delivery ID, revision and time. In task --metrics, preview.revisions reports feedback_wait_s from previous delivery to feedback, elapsed_s from feedback to new delivery, phases and usage per round. The waiting interval does not measure viewing time.
