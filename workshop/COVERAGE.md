# Source evidence and coverage for contract 1.10

Apply [1.10 discovery](COVERAGE.md#review-first) first. Inherit other 1.6 rules. Resume each earlier film on its original contract.

**Local 1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use contract `1.10` in edit.json. Apply [1.10 discovery](COVERAGE.md#review-first) before 1.6 rules.

**English** · [한국어](COVERAGE.ko.md) · [Workshop CLI](README.md) · [Observation guide](../docs/observation.md)

Use this reference inside an authorized v8 production workspace. The Coordinator owns registration, exclusions, handoff and the report. Workers submit only the files in their assignment. The chat user makes editorial decisions in chat.

<a id="sources"></a>

## Register the allowed inputs

Start a new project from the Film Me root after checking the Coordinator, matching versions and permission to read each **whole file** locally. Put the comparison event first when known. If a file is only partly authorized for local reading, request a separate permitted file. Keep the missing input unresolved until it is supplied or the user explicitly excludes it.

```bash
.venv/bin/python -m workshop start --workflow v8 --run example input/event input/trip
.venv/bin/python -m workshop list --run example
```

Workshop records pending items before opening individual files. It hashes the entire file locally, checks the file handle and path before and after reading, and verifies the same file still backs the stream description. Only confirmed versions may be assigned. The Run lock is released between files. Reopen the original path with `start --run example PATH` after repair. Reconnecting without paths leaves unresolved items in place.

- `inputs.sources` contains aliases, versions and `tracks`. Each available `picture` or `sound` track gives `time_base`, `first_pts` and exclusive `end_pts`. A still gives `picture.photo_id`. File paths and source hashes stay local.
- `inputs.ask` and `inputs.failures` contain `id` and `reason`. A failure without an existing source gets a stable `F…` alias. The item stays in the denominator even when its duration is unknown. Reopening it successfully replaces the placeholder with the actual tracks.
- Apply user restrictions before observation or assignment. The `limits` action replaces the whole list. Each source item needs a nonempty `reason`. Use an ID such as `S001` for a confirmed source, or the exact unresolved ID for a whole-item exclusion. For a registered source, `"track":"picture"` or `"track":"sound"` restricts one track. Omitting `track` covers both. Omit `ranges` for the full duration, otherwise use nonempty half-open source millisecond pairs. Restrict each task's picture and sound permissions separately.
- A Director's `drop` decision still requires evidence and a current source. Only a user's explicit exclusion removes material from the survey.

<a id="first-audio-only"></a>

### Excluding the second audio track for this film

In 1.5.7, after direction selection and only on the user's explicit exclusion of the second audio track for identified revisions, the owner submits a separate `action=limits` with `first_audio_only={run,sources,text}`. Supply the current Run ID, distinct revision labels and the user's exact words. Keep the existing `sources,models,external` unchanged and omit `narrow_task`. Each current revision must have exactly two audio tracks with registered first stream index 1. Check the returned `first_audio_only` list.

The exclusion is bound to this Run, owner, source revisions and content hashes. It survives ordinary limit changes and does not transfer to replacements. Stop affected work and revisit the decision before changing the list or withdrawing the exclusion. Preserve pictures and originals. Other multi-track files remain blocked. Listening and transfer still require a separate grant and binding.

<a id="listening"></a>

## Listening and interval decisions for palette 3

Use these actions and fields in 1.5.7. Omit them on 1.5.6 and earlier. Intervals are half open. A source label includes its revision. Use local Workshop identifiers for request and response references. Keep paths, recordings, response bodies and transcripts out of these requests.

1. The owner checks the current user's permission for this recipient, purpose, revision, stream and interval and verifies a tool that returns audio and exposes the relevant response metadata. Start with one authorized Scout. Reserve Close look for narrow questions. The selected `balanced` Director can listen within a separate assignment after expansion. Initial owner observation, Pilot, micro and Opus receive no WAV. Audience sees only the screening. Permission stays with its recipient and provider.
2. Via `task --run ID --file FILE`, bind the actual `id, session, reported_model, reported_effort` on `action=update`. Source listening requires `audio_tool` and `audio_scope={decision_ref,purpose,sources}` together. Set `purpose=source_listening`. Each grant contains `{source,stream,sound}`. Use the integer `tracks.sound.stream` from registration and `all` or millisecond intervals within the assignment. Separately, `capture_scope={decision_ref,sources}` lists authorized revision labels as strings for time hints. Both scopes default to private. Set the scope to `null` to revoke it. The `unknown` state suspends access. Returning to `running` alone cannot restore it. Confirm the same session and model, then explicitly rebind the unchanged scope with the same tool for audio. A revoked scope, tool change or expansion requires a new assignment. Apply restrictions affecting adopted material through `limits`.
3. The listener uses `observe --run ID --task TASK --source ALIAS --from-ms START --to-ms END --no-picture --sound --audio`. Listen in adjacent windows up to 30 seconds per source, overlapping only where speech crosses a boundary. Include ambient sound and empty transcripts. Survey cannot issue WAV. Edit audio cannot satisfy source listening. Multiple required streams give `blocked / audio_stream_scope` because only the first is represented. Survey picture alone where there is no audio.
4. The owner directly matches the original permitted session response, tool call, audio block, issued observation and returned source PTS. Host support remains unconfirmed. If comparison is unavailable, or only a worker statement, path or WAV exists, send no registration and report `blocked / audio_return_unavailable`. Only after the comparison send `action=listen_returns` with `id,task,items`. Each item contains `{evidence_id,response_ref,tool_call_ref,block_index,start_pts,end_pts}`. Number blocks from zero. Use one unique response reference per block and only the verified subset of the issued interval. The ledger supplies owner, time, session, tool and decision reference. Identical retries return the original result. Reusing a request, reference or session call/block for different content raises `return_conflict`. This records the owner's comparison. Workshop cannot independently establish external receipt or comprehension.
5. In the assignment's `moments.md` give each note a unique `### NOTE_ID` heading followed by timing, exchanges, laughter, afterbeats and uncertainty. Add `return_refs` and `note_ref` to each `method=heard` row in `coverage.json`. Submit both files. Count the intersection of the claimed interval and matched returns for that row's source, track and `evidence`, less `unverified`. Issuance, `reviewed`, transcripts and levels alone never increase heard time.
6. After binding both Pilots and before edit instructions, after the full survey and after repairs, the owner requests `action=listen_status,task=TASK`. A Pilot-only request covers the common assignment. A film or an expansion covers every current source less user exclusions. Only the active selected Director's listening draft augments eligible adopted records. This query never adopts a draft. Start editing on `ready`. Recover only the reported `pending` PTS for `review / listen_required`. Resolve permission, tool or assignment for `blocked / audio_unavailable`. Keep even single samples pending. For [short tails](BALANCED.md#sound-tails) retry once changing only the start. Require user exclusion and refreshed grants for any narrowing.
7. In explicit `decisions` the Director may add both `start_pts,end_pts` to `range_id,decision,reason`. Keep `keep` or `drop` within assigned observations. Omitting both applies to the valid row. Resolve `decision_conflict` within a revision and `decision_required` in gaps. A newer choice supersedes older ones only over the stated part. Do not copy private listener notes. Complete listening and Director decisions separately before full adoption. Use `coverage --run ID` afterwards to check originals. Reserve `--compact` for progress.

<a id="scout-audio"></a>

### Gemini Scout audio responses

The local `.agents/plugins.json` and `.agents/plugins/filmme` configure `workshop/scout_audio.py` over stdio in the project's virtual environment. It needs no global configuration or network listener. Use it only for a 1.5.7 Gemini Helium Scout.

**Observed host limitation** · With Orca 1.4.327 and Antigravity CLI 1.6.5, the tool appeared after the server started. Only the reference text arrived for a native `audio` block. The host converted an embedded WAV `resource` into a `Resource offloaded` file reference. Neither result established hearing. Do not resend recordings under the same conditions. Require evidence of direct return support before reopening this route, even if the tool is visible and the server has a send record.

1. The Film Flow owner confirms the decision for this Run, recipient and intervals. Include the Run ID in the assignment. Confirm `film_me_listen` in the session's tool list without trial calls. After checking the live Orca session and model, send `audio_tool=film_me_listen` and `audio_scope` together on the existing `update`. Local Orca project search for the Run must uniquely match the bound Scout to a Gemini conversation. Hold on a missing or ambiguous match.
2. After each authorized sound-only `observe`, the Scout supplies only `run`, `task` and `evidence_id`. Use the alias and purpose alone for any host-required `toolSummary`. The MCP caller conversation, live task, source revision, grant and issued WAV must match. Block 0 contains an embedded `resource` with the actual `audio/wav` bytes. Its URI is a local identifier. Block 1 holds a text reference. Never resend an observation. Stop if audio is missing or only references are available.
3. The owner compares original response metadata in `private/scout-audio/<evidence_id>.json` with the corresponding tool call and result in the bound session. The references in `item` identify that response and invocation locally. `sent_at` records only a completed stdio write. Hold on delivery failures, errors, uncertain matches or missing hearing evidence. Submit only matched items via `listen_returns`, then give the listener those references. Require adopted evidence and the listener handoff before editing. After interruption reconcile the same task and transmission state first.

<a id="evidence"></a>

## Issue observation evidence

The worker uses the actual bound session. For a permitted six-second source interval, the command can be written as follows.

```bash
.venv/bin/python -m workshop observe --run example --task scout01 --source S001 --from-ms 0 --to-ms 6000 --fps 2 --sound --transcribe
```

Only request authorized tracks. Each call covers at most 30 seconds and 48 pictures at 1–24 fps. Use `--no-picture --sound` for sound alone. Stills start at zero with `"picture":"all"`. Do not request levels, transcripts or audio for forbidden sound. WAV requires `--sound --audio` and an authorized `audio_tool` on that session. The initial owner, Pilot workers and Opus cannot receive WAV.

Open only the listed files under the returned relative `path`. Record the actual `evidence_id` from a source observation. `picture.frames[].at_pts` identifies the sampled source frame and is null for stills. Images, levels and transcripts do not prove playback or listening. Document which samples were opened and what remains uncertain. For dialogue and reactions, inspect adjacent intervals from the lead-in through the aftermath. For stable scenery, compare beginning, middle and end, surrounding events and sound changes. Inspect each still in context and check the actual stream inventory before treating video as silent.

Both Pilot sessions must be connected to the same pair and common inputs. Issue matching source observations to both, including additions. Each common moment's PTS and track clock must fall within a successful observation. Use PTS 0 at `1/1000` for a still. Repeat a failed transcription on both sides after repair. Workshop compares the resulting material before anonymous comparison. One local writer prepares a sample bundle for matching source content, version, interval, settings and restrictions. Workshop rechecks the assignment and permissions and issues separate copies and IDs. No worker receives the peer's request, location or reuse statistics. An edit or preview observation cannot serve as a source receipt.

### Ordered sheets and resuming

For a 1.5.7 picture-only Pilot window issued with `--overview` on just one side, the source revision, range, fps, frame order, times, PTS and every PNG must match. Workshop compares both issuance keys and renders the ordered sheet in memory from the individual PNGs. The resulting bytes must match the peer's issued `sheet.jpg`. A format mismatch with multiple variants for the window or insufficient evidence holds comparison. This never changes issued files or receipts and does not apply to sound, transcripts or mixed requests.

In v8 add `--overview` to `observe` to get one numbered, timed `picture.sheet` for the window. Keep individual PNGs and `observation.json` at the same `path`. Sound summaries return peak 100 ms RMS per second and requested segment times and text. Open individual frames and word times for both sides of a cut, expressions, line endings, masks and small text. Without local OpenCV or NumPy use regular `observe`.

Bound workers use `workshop survey --run ID --task TASK` with one target.

- `--assigned` visits explicit source grants in assignment order. A base edit alone grants no sources. Read `skipped` for sources without a requested track on the first page, including a failure during issue. If none qualify, `survey_stopped` lists them all. Report any required material still missing.
- `--sources ALIAS ...` covers the entire granted extent of each requested track for the listed sources in order. Give each alias once. For smaller intervals use `observe --source`. Picture and sound have independent windows. Sound edges overlap by 2 ms within the grant.
- `--edit --from-ms START --to-ms END` covers the Director's own edit in adjacent windows. Start a full pass at zero. Window boundaries follow render segments when possible.
- Options include `--fps` (default 1), `--sound`, `--no-picture` and `--transcribe`. The last two require `--sound`. Use regular observation for WAV, initial owner work and Audience. Keep the 30 second and 48 picture limits per window and identical Pilot sampling.
- `--compact` returns shared `columns` and one array per window. Under the assignment, open `observations/<id>/sheet.jpg` when `picture` is a count greater than `referenced`. Use `observation.json` there for exact times, individual images, references, detailed levels and any transcript. A source `id` is evidence. An edit `id` locates a folder only. Read track status and `shortfall_pts` even on compact pages.

Read up to 12 `windows` per page. Stop at null `next_offset`. Continue the identical request with `--cursor` set to the returned `cursor` and `--offset` set to `next_offset`. On interruption during issue, inspect the cause and `interval_ms`. Resolve `unknown` against the existing request. On `survey_changed` reconsider the assignment and request. After repair, if authorization and conditions still match, inspect the page's `completed` paths and resume at the error's zero-based `offset`. If you missed preceding results, reopen the page at `page_offset`. Identical source and edit survey requests within the task recheck permissions, files and the current edit snapshot where applicable and the existing receipt before returning it. Retry failed transcription after repair.

Only a receipt paired with its published folder enters Pilot comparison or usage totals. If interrupted before the folder moves, retry the same window. If the folder moved, Workshop checks the files and completes the record. For an older receipt without a folder, restoration requires the same observation digest and file hashes. Missing confirmed results or mismatches require review. Do not delete or replace receipts.

Only the selected balanced Director may add `--seen ID ...` (1–48 distinct picture observations already inspected in this task) or `--changes` (reviewed `samples` from the latest adopted balanced `base` under the same session, model, direction, policy and height) to a source picture survey or `observe --source` with `--overview`. Use references only for personally inspected material. Matching source revision, actual PTS and PNG bytes remove that tile from the sheet. All PNGs stay in the new window. `picture.references` maps earlier IDs to current one-based image numbers. A fully matched window has no sheet. Reopen individual images for uncertain items and joins. Record current evidence and keep/drop decisions, including for referenced intervals.

For `--changes`, Workshop narrows the earlier evidence by actual picture times before hashing files. Older reports use the bound observation times. The index alone never proves a match.

`survey --edit` takes the first 25 fps frame at or after each sampling point inside the window (1–24 fps). Simple spans compose selected frames with the current geometry, masks and captions. More complex spans keep full segment processing. `segment_frames` counts the represented segment frames before extraction, including cache hits. Request `--sound` to inspect the pre-encode mix (`mix_pcm`). This does not check the encoded audio or prove listening. Use `observe --edit` for closer comparison and check the actual output separately.

The selected Director can compare a newly permitted balanced observation's `picture.content_id` and source `sound.content_id` against their own inspected material separately. Refer only to matching samples and record the current ID and actual scope inspected. Edit picture comparisons require current masks or no mask request. Sample equality does not establish intervening frames, sound or the actual output. Never open expired folders.

`phase:page_check` indicates a failure after issuance and before returning the page. Keep `completed` and first-page `skipped`. After repairing a temporary failure such as `source_unreadable`, reopen at `page_offset` if still authorized under the same conditions.

During issuance or page checks, `source_changed` triggers `replan_required:true` even before the source register updates. Whenever this flag is set, Workshop returns an empty `completed` list and reports the number of completed windows in `completed_count`. Discard the old `cursor` and recheck the assignment, limits and current revision.

### Resolve gaps before editing

Source `sound.shortfall_pts` lists the requested PTS left uncovered by the returned interval. The `tail_ms` hint appears only in the response, preserving receipt and sample identity across Pilot comparisons.

During an overview or survey, `sound.tail_ms` gives an outward-rounded source interval when a successful return stops short of the recorded sound end. Check `shortfall_pts` against adjacent windows and retry once with a different start within the grant, using `--no-picture --sound`. A result with no samples cannot locate the last good tick. Report the exact residual and rounding to the owner before creating `edit.json` or `coverage.json`. A repeated endpoint proves neither silence nor permission to omit it. Follow [the sound-tail procedure](BALANCED.md#sound-tails) after a user decision.

### Revisiting material

At page entry and before returning a page, Workshop checks the full assignment. Each window rechecks the session, grants, limits and bytes of the source register and applicable edit files. Only identical contents within the page can reuse prior parsing. The requested file, base sources and current edit dependencies are checked again, including on cache hits.

The selected balanced Director may add `--compare` to `survey --compact` when revisiting personally inspected material. It adds a nullable `picture_content_id` column and the available source `sound.content_id`. An exact repeat of a fully covered transcript in the same Director's latest matching adopted `base` returns `transcript.same_as` (prior evidence ID) and `segment_count`. Workshop checks the original receipt, source version, interval, sound fingerprint and text.

New, changed, partially covered or unindexed transcripts retain their text. The text also stays visible for sound shortfalls or when the current assignment excludes pictures in the earlier bundle. The current `observation.json` always contains the requested result. Reopen it if uncertain. Cite the current evidence and record the actual inspection. This display option leaves the cursor and issuance unchanged.

<a id="ranges"></a>

## Hand off the survey

Even without transcribed speech, look for a wide view, direction of travel, hand movements, changing light and the onset and end of local sound. Link the lead-in and tail of a late reaction or a location cue in the [moment notes](../style/MOMENT.md). Separate observed evidence from a Director's proposed reflection. Keep the existing per-track coverage and record format.

For one continuous group of inspected windows on a single source revision and track with one decision, `coverage.json` accepts an optional `reviewed` array. Each row contains a fresh `range_id`, `track` and the task's own `evidence` ID list. Full Directors may include both `decision` and `reason`. Keep `ranges` even when empty. Workshop reconciles the source and clock, combining sample windows for picture and actual `source_pts` for sound. Gaps return `disjoint_review`. Use detailed rows below for partial windows, mixed decisions, direct listening or unverified ranges.

Scout and Close look each write `coverage.json` under their own `packets/NAME/`. The selected full Director can also observe gaps after approval 1. Include `coverage.json` in the completed task's `outputs`. Only the Director adds judgments in the assigned revision's `coverage.json` and includes `moments.md` in `outputs` alongside the edit. Record the same IDs and reasons there. Hand off observations after their writer has stopped. The Coordinator can give the assigned Director the relevant range IDs without opening another worker's folder.

This example illustrates the shape for a Director who observed a six-second picture range. Replace the placeholder with an actual local receipt. Use the source's own PTS scale.

```json
{
  "ranges": [
    {
      "range_id": "scene01-picture",
      "source": "S001/v1",
      "track": "picture",
      "time_base": "1/1000",
      "start_pts": 0,
      "end_pts": 6000,
      "method": "samples",
      "evidence": ["<evidence_id>"],
      "unverified": []
    }
  ],
  "decisions": [
    {"range_id": "scene01-picture", "decision": "keep", "reason": "The reaction completes the exchange."}
  ]
}
```

- `ranges` is required. Each new observation has a unique `range_id` across the Run. For judgments alone use `"ranges":[]` and refer to previously adopted range IDs inside the Director's assignment. `decisions` is optional. Each item selects `keep` or `drop` with a nonempty `reason`.
- Submit separate rows for `picture` and `sound`. Times use integer `[start_pts,end_pts)` in the matching track. For a still, replace all three timing fields with `"photo_id":"S001/v1"` using the actual ID. List any unresolved subintervals in `unverified` as pairs on the same PTS clock. Leave unobserved photos pending by omitting their rows.
- `evidence` holds source receipt IDs from that assignment. The covered interval must fit the assigned track and the union of the issued groups after removing unresolved subintervals. A second observation can fill a gap. Keep the original records intact.

| Track | `method` | Meaning |
| --- | --- | --- |
| Picture | `samples` | Actual picture samples inspected |
| Sound | `indirect` | Levels and optional transcript support the judgment |
| Sound | `heard` | The worker actually heard the audio through an authorized tool. A WAV receipt is required |
| Sound | `listen_required` | Meaning depends on listening and a permitted route exists. Supply `reason`. Empty evidence is allowed |
| Sound | `unavailable` | Required audio or a permitted route is missing. Supply `reason`. Empty evidence is allowed |
| Sound | `mix` | Only mix preference remains for the user. The interval appears in `mix_checks` |

A required listening gap needs a valid listening record and Director judgment before it clears. Never enter `heard` based on a file, waveform or transcript alone. `sound.source_pts` gives the actual captured interval, which can be shorter than requested. If required sound is missing entirely, use `unavailable` with the `no_stream` observation, an empty `unverified` list and no time fields. Otherwise silent footage needs only its picture record.

<a id="report"></a>

## Read the owner report

`coverage --run ID --compact` reads adopted records and the source register without opening media, refreshing tasks or verifying content. It reports counts, `pending_by_reason`, `mix_count`, `progress_only:true` and `verified:false`. A complete ledger still returns `2 review` with `coverage_verification_required`. Blocked records return `3 blocked`. Use the full command for missing spans and handoff.

```bash
.venv/bin/python -m workshop coverage --run example
```

`pending` gives the missing source spans, photo IDs or unresolved aliases. The report partitions overlaps at observation boundaries and counts each allowed interval once per source version and track. `total_ranges = completed_ranges + pending_ranges`. `blocked_ranges` is a subset of pending. `hashing` gives bytes read and elapsed milliseconds when a content check was needed.

| Exit | Action |
| --- | --- |
| `0 ready` | Every allowed item has evidence and a judgment. Check story, effects, masks, rights and the actual output separately |
| `2 review` | Complete only the remaining observations, listening or Director judgments |
| `3 blocked` | Resolve missing input, access, changed content or required audio first. A film with no usable inputs cannot pass |

A Pilot can proceed on its own surveyed event. An active Director's draft survey can qualify a scoped internal segment or an explicitly requested interim copy using only the relevant visible layers, overlays, audio and caption speech. Keep the global omissions visible. A draft does not complete the full report or authorize delivery.

Before a complete report Workshop compares all allowed content again, including footage dropped by the Director. At other handoffs it rechecks the sources used by that output. On `source_changed`, reopen the current version, renew the affected permissions, assignments and evidence, and repeat dependent decisions. A read failure alone does not prove replacement. The check covers the instant of the read. Changes restored between checks may escape detection.

## Earlier contracts and release evidence

Keep 1.4's metadata-only revision reader and the earlier protected source records on their recorded contracts. Never change a Run's version fields or copy approvals. For compatibility, compare the reader's fields and refusal conditions with authorized original records, then verify actual resume in the original installation and workspace with its original owner. Record the versions, environment, time and outcome separately. A static comparison alone leaves real resume unverified and cannot clear the compatibility requirement.

## Contract 1.6

Keep brief listening_scope as pilot or film. listening_policy defaults to selective. Preserve explicit full listening. Collect samples and local transcript and level observations (indirect or mix) across the authorized scope. Recover failed transcripts or obtain an exclusion. Empty transcripts expand the event.

Owner listening_plan takes id, task (Director), revision (initially 0) and events. Events contain id, links, parts and optional expand reason. Each part has versioned source, stream, time_base, start_pts, end_pts, kind (candidate, risk, exclude), reason and optional quiet. Partition permitted audio in event order without overlap. Record no_audio_reason for an empty scope. Register the same common events and links for both Pilots. Include three seconds on each side and extend conversations through reactions. Hear the remaining 30 seconds or less per event, otherwise ten seconds per third. Expand discoveries and revisit links. Resubmit with edit set to the current edit.json SHA-256 after candidate changes. Check listen_status for uncovered use and replacement samples.

listening_batch takes id, listener task, plans mapping Director task IDs to basis, and event. Combine both Pilots for the same event. Use ordered windows with from_ms and to_ms. Actual trimming uses integer PTS. Compare up to 12 windows of at most 30 seconds. Resolve registered_pending through existing references. Recover the same listen_returns request without resending audio. Open Scout work cannot satisfy coverage. Report quota with task, state=waiting and optional resume_at. Use state=resumed only on the original signal. Never poll, switch accounts or resend automatically.

The optional quiet flag is boolean. Linked events must be ready together before editing their connected exchange. Unrelated ready events may proceed after selection under selective listening. During a pause, unresolved windows without an active authorized recipient remain blocked. Recover the current batch only with the same ID and payload. Once replaced, its ID cannot start another batch.

### Local source review in 1.6

This section overrides direct listening requirements only for source_mode=local. Keep listening_scope, local analysis of all permitted inputs, source versions, restrictions, decisions and the same linked event plan for both Pilots. Do not issue audio grants or listening batches. Use candidate for supported moments, risk for ambiguous speech, tone, laughter, overlapping voices, uncertain reaction timing or a consequential sound cue. Do not infer these from text or levels. Empty transcripts and expanded events require review. Under selective, review every flagged event and its connected exchange. Under full, review every event in scope before editing. Never lower a full or explicit verified request.

listen_status returns mode, analyzed_ms, verified_heard_ms (zero locally), reviewed_events, events and pending event IDs with local_playback_required. Ready means editorial readiness. Resolve each pending event through the user's actual local listening to all listed parts. The owner submits source_review with task, current plan basis and nonempty items of event, user_ref (actual message ID), note_ref (timecoded observation) and heard_all=true. Keep the common facts neutral. Reuse only identical review scope and restrictions. Resolve before adoption. Only selective balanced drafts may continue on unrelated ready events. Never log local reviews as heard coverage or invent confirmations. If unavailable, hold affected events. Verified keeps the batch and return checks above.

Before the local film plan exists, coverage reports listening_plan_required. Preserve risk ranges on revision. Once one Pilot is adopted, common_plan_frozen prevents the other from replacing their shared plan. For a small local shoot without adopted Scout coverage, each Pilot Director records the same authorized samples independently in coverage.json before the first listening_plan. Include that file in outputs. Each report stays with its assignment. In verified mode include both Pilot IDs and bases in listening_batch even after one is adopted. The adopted edit stays frozen. Request only the working Director’s remaining windows.

For local Pilot and micro reports use ranges with samples, indirect or mix, or reviewed entries without decisions. Keep the issued observation IDs for story references. A private report cannot establish hearing or replace matching Pilot evidence. In balanced work the selected Director can include their own analysis in the revision report and must still submit decisions and notes. Ledger progress shows draft_analysis while relying on unsubmitted observations. Use listen_status for the current assignment. For verified planning or gaps outside the assignment, adopt authorized Scout or Close look reports first. On analysis_required hold the affected plan without expanding grants.

For local selective planning, inspect the picture, word timing and 100 ms levels once more around ambiguous intervals. Compact source timing_cues suggest peak_ms, peak_word_ms, word_overlap_ms, rise_ms, up to two pauses_ms and words_per_s when available. Use --sound --transcribe on permitted audio. Word overlap refers to transcript clocks only. These are timing hints only. For an empty transcript with confirmed incidental sound and no dependency on speech meaning, put context_ref on the event before registering it. Cite a shared neutral timecoded observation with evidence and reason. Never use this for failed transcription, declared risk, expansion or full listening. If meaning, tone or a critical sound remains uncertain, mark risk and request actual playback of the linked exchange together. Keep independent visible reactions expressive.

In 1.6 record first_audio_only before the first affected plan, even before Director selection. Add only versions for which the user explicitly excluded the second track. When repartitioning, including after limits change, retain each risk and its replies in one connected group. Restore omitted links on linked_context_required.

## Direction first

Contract 1.7 overrides the exhaustive rules above only for local selective sources. Keep the original Brief scope, actual output review, limits and version binding. Full or verified source requests retain 1.6 evidence requirements.

1. For micro keep the same pair and session’s linked risk history. For Pilot and micro use the assignment including linked context, even on film requests. Stop at the first suitable comparison. Keep common.samples and common.moments. In identical common objects include range_ids (unique adopted Scout or Close look range IDs) or owner_refs (unique initial owner observation IDs prefixed with owner-). Use only granted tracks and windows. For owner observations refer to the prefixed ID with -picture or -sound appended in story references. Do not copy private reports. Each assigned picture interval needs a sample. Additional Pilot observations must still match.
2. Keep listening_plan and its revision sequence. List relevant sound parts with their true source clock and links. Parts cannot overlap and each needs an overlapping levels or transcript observation. Use events=[] with no_audio_reason for no planned sound. All used original sound must be covered by events and each used picture source needs a sample overlapping the edit. Keep edit digest and readiness checks. No full transcription or event partition of unused tails is required.
3. After one targeted look, omit a doubtful exchange or record original_ref (a local note ID on every event in that linked group). List parts in playback order. Leave the group out or keep every part in one continuous synchronous 1× shot per part, without mutes, retiming, replay, captions, diary, reaction graphics, accents, overlays or composites. Do not imply an interpretation with titles, cuts or sound. Otherwise get real playback for risks. original_events records this policy, never a listening receipt. sampled_ms and analyzed_ms count observed sound windows once. verified_heard_ms remains zero locally.
4. After selection, survey remaining files once. In coverage.json use reviewed entries with track, range_id, evidence, decision and reason, or decisions over adopted Scout ranges. A selected Director may reuse the same owner- ID as evidence within current input grants. Use fresh range IDs. Record keep or drop for each sampled interval, including at least one representative picture per permitted file (sound for sound-only material). Keep moments.md. Leave unresolved required material pending. Missing representative decisions block full adoption. Do not count unsampled duration as reviewed.
5. On analysis_required supply the missing sample. On used_outside_scope add the actual sound event within the grant. On linked_context_required restore the exchange. On original_exchange_required or unconfirmed_caption restore the synchronous edit, omit the entire exchange or obtain real review. Rebind the edited digest. Never expand access or invent listening. Keep masks, actual delivery checks and three decisions.

<a id="review-first"></a>
## Human review in 1.10

For new local selective films apply this section before 1.7 Direction first. Keep full and verified scope.

- Add --representative --compact to survey --sources or --assigned for the current group. Picture only at 1 fps samples up to one second at the permitted midpoint through 30 seconds or at each third's midpoint for longer files. Never cross gaps. For sound-only grants use --no-picture --sound for up to three seconds per window. No transcription or edit input. Use narrow observe for known moments or initial owner observations. Finish representative file decisions after selection.
- Mark every optional second look on observe --source with --revisit EVENT and --reason cut or --reason quote. Keep one stable ID per event across revisions. One attempt per event up to ten seconds, two total before selection and five after. Attempts count before extraction including failures. See revisits in task --metrics. Continue on existing evidence at the limit. Mandatory work stays separate.
- For inferred intent alone use a local note ID in creative_ref on every linked candidate event. Do not mix with original_ref, context_ref or expand. Retain playback for risks. Keep the original_ref sync, order and unmuted sound rules. Allow zoom, reactions and creative text. No spoken captions, ordinary accents, diary, titles, overlays, decorations, composites, other audio clips or SFX over these exchanges. creative_events never prove hearing. To quote after real playback remove creative_ref in a revised plan and bind the risk evidence.
