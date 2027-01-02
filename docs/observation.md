# Reading an observation

**English** · [한국어](observation.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.10.0

For 1.10 local selective discovery start with `survey --sources ALIAS --representative --compact` on the current group. Use a narrow `observe` for selected exchanges. Initial owner observations, Audience and permitted WAV requests use `observe`. Contract 1.4 retains its original `observe` procedure. See [coverage](../workshop/COVERAGE.md#ranges) for linking source evidence to keep and drop decisions.

[Three targets and time bases](#three-targets-and-time-bases) · [CLI examples and 48-image split](#cli-examples-and-48-image-split) · [JSON fields and statuses](#json-fields-and-statuses) · [Errors, stop conditions, and next step](#errors-stop-conditions-and-next-step)

![Workshop returns a path to observation.json and samples for one authorized interval.](figures/observation.svg)

[Full size](figures/observation.svg) · [HTML source](figures/observation.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

<a id="listening"></a>

## Listening in 1.10.0

For 1.10 local selective sources, share samples for both Pilots and survey remaining files after selection. Use creative_ref for inferred intent on synchronous candidate exchanges and keep creative text separate from confirmed quotations. Mark discretionary repeat observations with --revisit EVENT --reason cut or --reason quote. For `full`, hear the entire scope before editing.

### Existing 1.5.7 films

Palette 3 requires listening across the permitted scope before editing. Start with the shared event for a Pilot-only request or all permitted tracks for a full film. One authorized listener follows adjacent windows in source order and notes tails, replies, laughter, overlap and ambience. Compare the permitted PTS with actual returned audio and the listener’s recorded spans. A transcript, meter or issued WAV cannot complete this step.

The Coordinator checks permitted response metadata. Hold if that route is unavailable. Recover gaps first. Mark unclear speech as such even after full listening and defer connections that depend on it. Keep private notes local. Give both candidates the same permitted facts. Follow the [coverage contract](../workshop/COVERAGE.md). Existing 1.5.6 indirect judgments retain their original meaning.

Follow the 1.5.7 [listening contract](../workshop/COVERAGE.md#listening). The owner batches `listen_returns` after comparing actual responses. The listener links observation IDs, return references and notes locally. Stay in source investigation until the owner checks `listen_status`. Hold dependent work if the required audio return cannot be verified.

## Three targets and time bases

Chat users never run `observe`. Workshop checks Orca's session ID against the task. Only the owner may omit `--task` during initial `prepare` (after any Scout or Close look tasks close). Workers pass `--task` once `session` is recorded.

Intervals use half-open `[from_ms, to_ms)` integer ms (max 30 s). Picture defaults to `1` fps (`1`–`24` fps) with `ceil(duration_ms × fps / 1000) <= 48` (`1`–`2` fps for events, `5`–`12` for reactions, brief `24` fps bursts).

| Target | `clock` | Scope |
| --- | --- | --- |
| `--source ID` | `source` | Owner, Scout, Close look, Director. Assigned version and separate `picture`/`sound` ranges. Photos need `"picture": "all"`, `--from-ms 0` |
| `--edit` | `edit` | Director's `edit.json`. Media fits assigned `sources` or `base` cuts (no direct `base` source access). `range` offsets from first frame |
| `--preview` | `edit` | Fresh Audience on the first eligible full `balanced` preview in 1.5, or latest full preview in 1.4. Use the bound `base` without `cuts` or `sources`. Read once, in order |

## Where an event starts, settles or changes place

When a face or place changes during an exchange, check both sides. Record the reason for a question, the listener’s reaction, a quiet wide shot or movement from a window view to the street in [moment notes](../style/MOMENT.md) on the source clock. Inspect pictures and permitted sound even when the transcript is empty. Transcripts and levels alone cannot establish that footsteps or waves were audible.

Start at 1–2 fps for events, narrow to 5–12 fps for a reaction that changes meaning and use up to 24 fps briefly for a fast cut. Pilots use common pictures, permitted transcripts and levels without WAVs. Check the view before and after a diary line in the edit, then check [time to read and look again](delivery.md#story-checks) in the actual output. Keep gaps between samples explicit.

## CLI examples and 48-image split

In `S001`, someone asks "이제 갈까?" ("Shall we go now?") before a delayed laugh. Before assigning the two Directors, the Coordinator samples `[10000, 14000)` at `12` fps (48 frames). Five seconds at `12` fps (`[10000, 15000)`) must split at 4 s into `[10000, 14000)` and `[14000, 15000)`. Placed at edit time 2 s, `--edit` inspects `[2000, 6000)`.

```bash
workshop observe --run jeju --source S001 --from-ms 10000 --to-ms 14000 --fps 12 --sound --transcribe
workshop observe --run jeju --source S001 --from-ms 14000 --to-ms 15000 --fps 12 --sound
workshop observe --run jeju --task edit-r01 --edit --from-ms 2000 --to-ms 6000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

`--sound` adds levels (`--no-picture --sound` skips images). `--transcribe` (local MLX Whisper) and `--audio` (WAV) need `--sound`. `--audio` requires verified `audio_tool` on Scout, Close look, Astra full edit, or Astra Audience (never initial owner, Pilots, or Opus). Sound-banned spans omit sound flags.

## JSON fields and statuses

The reply returns `path` under `observations/`, and `observation.json` holds `clock`, `from_ms`, `to_ms`, `fps` (`null` without pictures), and sample data. Open only named files.

| Field | Statuses and data |
| --- | --- |
| `picture.status`, `picture.frames` | `ok`, `not_requested`, `no_stream`, `no_frames`. PNG `file`, `at_ms` (`null` for photos), max one per `1/fps` slot |
| `sound.status`, `sound.levels`, `sound.file` | `ok`, `not_requested`, `no_stream`, `no_samples`. 100 ms `in_ms`, `out_ms`, `rms_dbfs` (`null` if zero). `sound.file` with `--audio` |
| `sound.transcript.status`, `sound.transcript.segments` | `ok`, `not_requested`, `unavailable`, `failed`. Timed `text`, `words`. Empty `ok` never proves silence |

For `S001`, record the transcribed words and the delayed expression separately. Leave vocal tone and the sound of laughter uncertain until someone hears them.

## Source evidence in 1.5

Use `observe --overview` for the first owner or Audience window. For repeat work the selected balanced Director can add [`--compare`](../workshop/COVERAGE.md) to `survey --compact`. Check current IDs, changed text and gaps. A transcript marked `same_as` keeps its full text in the current observation. Resolve [unreadable sound tails](../workshop/BALANCED.md#sound-tails) before editing. Only the user can exclude them.

Use `coverage --compact` for an owner progress question. The counts include adopted work only. Full `coverage` and final output checks remain required.

Use [ordered sheets](../workshop/COVERAGE.md#evidence) on the first pass. Use `observe --overview` for one window, `survey --assigned` for explicit grants, `survey --sources` for a subset and `survey --edit` for the Director's own edit. With `--compact`, read `columns` and find each window at `observations/<id>/` in the assignment. Otherwise use `path`. Open each sheet and inspect individual PNGs at cuts, expressions, masks and small lettering. Each window's `observation.json` retains the detail fields above. The selected balanced Director can use `--seen` or `--changes` on source sheets. Inspect `picture.references` for omitted tiles and open the full PNGs if the earlier review is unclear. A skipped tile never decides coverage.

Keep first-page `skipped` from `survey --assigned` even on an issuance error. Check `completed` and resume at the failed `offset` with unchanged permissions and settings. Reopen at `page_offset` for `phase:page_check`. With `replan_required:true` discard the cursor and check the assignment and permissions first. Leave both the receipt and the observation files in place.

For edit pictures, check [`face_preview`](../workshop/FACES.md) for each window, shared across a compact page. For `snapshot`, match the ID to the current mask preview. A `draft` omits automatic masks and is for composition only. Source observations and sound-only results omit this field. Simple edit survey spans compose only selected frames. `--sound` checks the pre-encode mix. Inspect detailed joins with `observe --edit` and verify the delivery file separately.

After rendering the Coordinator checks [cues in the actual file](../workshop/EFFECTS.md#sound-evidence). Distinguish technical display evidence from direct listening. Never assign `--preview` to the owner or request Pilot WAV.

For source observations, keep the issued `evidence_id` and read `picture.frames[].at_pts` on the source clock. The initial owner's notes help select the event. The survey counts observations handed off by Scout, Close look or the selected full Director. Only the Director decides what to retain. Include the [range records](../workshop/COVERAGE.md#ranges) in the task's result.

Both Pilot sessions need the same event and actual [source samples](../workshop/COVERAGE.md#evidence), including extra observations. Workshop rechecks permissions before publishing each copy. Send each worker only their own group. Compare reactions in consecutive intervals and preserve unanswered questions about required audio. At a mix-only decision, leave the time for user listening.

The owner reads [remaining ranges](../workshop/COVERAGE.md#report) with `workshop coverage --run jeju`. Missing scenery, photos and sound-only spans count too. Verify story, required effects, masks and full playback separately.

## Errors, stop conditions, and next step

Frames never equal continuous playback, and created files never prove inspection. Failed extraction or changed inputs publish no group. Fix tool errors and retry once. Stop on changed, expired, or `unknown` tasks (including an `unknown` peer Pilot). Hold dependent submission when required evidence is missing while independent cuts continue, report gaps, and record verified facts in `moments.md`.

## Keep reading

[What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/observation.md) · [Inputs each session can open](models.md) · [Moment notes](../style/MOMENT.md) · [Workshop CLI and edit.json](../workshop/README.md)

## Contract 1.6

Transcripts and levels guide editing. Record actual local playback separately. Count only issued audio with matched returns and listening notes as verified AI hearing. [Integration](../workshop/README.md)
