# Workshop

**English** · [한국어](README.ko.md) · [Film Me](../README.md) · [Guide](../docs/README.md)

Workshop is the local production engine of the Film Me harness. It opens originals, transcribes speech, applies requested effects, composites scenes and renders the Director's `edit.json` into a preview or Master. This reference covers v1.4.1. Every new film follows [Version 1.4](#version-14). Parts marked **Resume only** are kept for Runs started under [earlier contracts](#earlier-contracts).

![Workshop protects registered originals, freezes the preview inputs and renders the approved Master from source.](../docs/figures/engine.svg)

[Full-size figure](../docs/figures/engine.svg) · [HTML source](../docs/figures/engine.html)

Use this page for commands, edit formats, records and recovery. See also [workflow](../docs/workflow.md), [workspace](../docs/workspace.md), [graphics](#graphics), [catalog](#catalog), [approval and output](#approval-and-output) and [troubleshooting](#when-work-stops).

![A four-second source interval beginning at ten seconds appears two seconds into the edit.](../docs/figures/timeline.svg)

[Full-size figure](../docs/figures/timeline.svg) · [HTML source](../docs/figures/timeline.html)

Originals remain read-only. Outputs never overwrite earlier files. Both preview and Master start from the originals. Transcription helps locate speech.

## Version 1.4

For a Run started with v1.4.0, use the original Film Flow Skill and keep the recorded version. This Workshop accepts both 1.4.0 and 1.4.1 under contract 1.4 and checks the original seal on resume.

**For the Coordinator and the workers it assigns.** The user asks, watches and decides in chat. Never hand them a command, an ID or a JSON file. A new film uses skill `1.4.1`, workflow `v7`, contract `1.4` and engine `6`, with no `mode`. It has no packets, grants, releases, boundary record or typed confirmations.

`workshop` stands for `.venv/bin/python -m workshop`, run from the project root. Run `start`, `task`, `note` and `master` only in the chat that started the film. An assigned worker may run the viewing and rendering commands.

### Start a film

```bash
workshop start --run jeju input/jeju                  # new film from the footage the user named
workshop start --run jeju                             # reconnect, sends nothing again
workshop start --run jeju input/jeju/day3             # add footage or pick up a changed file
workshop start --run jeju2 --restart jeju             # make the same film again from the same footage
workshop start --run jeju2 --restart jeju input/jeju  # same, naming the footage
```

- A new Run needs the actual Orca main chat to be `gpt-6.3-astra xhigh`. `start` checks this itself and writes `run.json` and the contract seal. Never create or edit either by hand.
- Before `start`, the Run folder may hold only `brief.md`. Create `tasks/` afterwards.
- Name files or folders inside `input/` or this Run's `assets/`, relative to the project root. Links are not followed.
- `--restart` needs a new Run ID and copies only `brief.md`. Omit the paths only when the old Run is 1.4. It stops while the old film has an unfinished or unknown request or output.

The reply holds the current state and these fields.

| Field | Use |
| --- | --- |
| `resumed` | `true` when the film already existed |
| `inputs.sources` | `id`, `version`, `path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, `turn_clear`. IDs such as `S001` and versions such as `v1` are automatic |
| `inputs.changed` | A changed file keeps its ID and becomes `v2`. The old version no longer opens |
| `inputs.ask` | Ask the user about these paths only |
| `inputs.excluded` | Unsupported or damaged files. Report the count |
| `inputs.available` | At `0`, ask for other footage |
| `notice` | Shown once. Pass it on in the first reply. It says scenes and sound may reach the model providers |

Changes are detected from the file's location on disk, size and modification time. A file swapped with all of these unchanged goes unnoticed. A reboot or remounted disk can make an unchanged file look changed.

### Tasks

Write one JSON object per file in `work/film-flow/jeju/tasks/`, then pass it to `task`. Without `--file`, `task` refreshes changed sources and returns the current state.

```bash
workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a.json
workshop task --run jeju
```

**Assign.** Send the work through Orca once, and only when the reply has `"send": true`. `false` means the same request already exists.

```json
{"action": "assign", "id": "dir-a", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "pilot/A", "instructions": "Cut a 75-second Pilot of the harbour arrival.",
 "sources": [{"source": "S001", "picture": [[0, 42000]], "sound": "all"},
             {"source": "S002", "picture": "all"}]}
```

| Field | Rule |
| --- | --- |
| `id` | Changed work needs a new ID |
| `role`, `model` | `director` (`gpt-6.3-astra xhigh` or `claude-opus-5-6 xhigh`), `scout` (`gemini-helium medium`), `close_look` (`gemini-4-neon high`), `audience` (`gpt-6.3-astra high` or `claude-opus-5-6 high`, never the Director's model), `advisor` (`gpt-6.2-sol medium`) |
| `output` | Director `pilot/A` or `revisions/r01`. Others use `packets/NAME`, by default `packets/ID` |
| `sources` | One item per source with `picture`, `sound` or both. Each is `[[start_ms, end_ms]]` in source ms or `"all"`. `version` is optional |
| `base`, `cuts` | The edit to work from and the cut IDs to change. `base` must differ from `output`. Give `sources`, `base` or both |
| `session`, `dispatch` | Optional here. Record them with `update` once Orca reports them. They never change afterwards |
| `user_request` | The user's own words. Required for a model outside this table, a replacement Director or a third Pilot |

A revision can be assigned only after the user chooses a direction. It goes to the chosen Director's session automatically. Close that Director's previous request first, because an open request holds its folder, session and cuts.

**Update, finish or cancel.** Use `unknown` when Orca cannot confirm the state, and do not assign the work again until it is settled. Cancel only after Orca confirms the stop.

```json
{"action": "update", "id": "dir-a", "session": "SESSION_ID", "dispatch": "DISPATCH_ID", "state": "running"}
```

```json
{"action": "result", "id": "dir-a", "state": "completed", "outputs": ["edit.json"]}
```

```json
{"action": "cancel", "id": "dir-a", "reason": "Stopped in Orca at the user's request"}
```

`update` accepts `assigned`, `running` or `unknown`. `result` accepts `completed` or `failed`, and `outputs` are files inside the assigned folder. A request marked `expired` closes with `"adopted": false`. Leave its late result out and assign the work again under a new ID.

**Optional audio input.** Only when the Coordinator has confirmed an allowed tool that can deliver sound to this particular session, name it in an `update` with the actual `session`. Omit the field otherwise. Use the tool identifier only, never a command, path or credential.

```json
{"action": "update", "id": "edit-r01", "session": "SESSION_ID", "state": "running", "audio_tool": "TOOL_ID"}
```

`"audio_tool": null` clears the route. So does `"state": "unknown"`. Clear it if the tool becomes unavailable. Workshop does not discover, invoke or test the tool. The name and a WAV file alone cannot establish that a model received sound.

**Limits.** Record what the user rules out. Each call replaces the whole set. Stop the requests listed in `stop_and_cancel`, then cancel them.

```json
{"action": "limits", "sources": [{"source": "S003", "ranges": [[0, 5000]]}], "models": [], "external": true}
```

`"external": false` forbids every model transfer. Leave out `ranges` to exclude a whole source.

**Decide.** Record a decision only when the user has made it in chat, with their exact words. If an answer is unclear, ask once more.

```json
{"action": "decide", "decision": "direction", "output": "pilot/A", "text": "THE USER'S EXACT WORDS"}
```

| `decision` | `output` | Needs |
| --- | --- | --- |
| `direction` | `pilot/A` | The Director's adopted `result` and the Pilot rendered from it |
| `preview` | `revisions/r01` | An adopted `result`, the full `preview` rendered from it and a valid direction |
| `final` | `r01/a01` | A finished Master that the user watched |

### Open the footage

```bash
workshop list --run jeju
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 10000 --to-ms 18000
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 10000
```

`proxy`, `view` and `transcribe` print a file path relative to the project. `proxy` and `view` also print the offset to add to file time to get [source time](#time). Transcripts already use source time. `view --play` opens the clip on this machine. Copies show the picture and sound as recorded, upright by the file's own rotation.

### Observe

Use `observe` for **contract 1.4** work in an assigned session. A full proxy or transcript can include material outside an assignment. Never use another command to get around a limit. Workshop compares Orca's current session ID with the assignment. The shared workspace does not isolate workers. Each example below runs in its own session and assumes the target covers the requested interval.

```bash
workshop observe --run jeju --source S001 --from-ms 0 --to-ms 20000
workshop observe --run jeju --task dir-a --source S001 --from-ms 1000 --to-ms 5000 --fps 6 --sound --transcribe
workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 2000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

Select one target. Times are integer milliseconds, including the start and excluding the end. Use adjacent requests for longer intervals. Each request covers at most 30 seconds. Picture defaults to 1 fps. Choose an integer from 1 to 24, keeping `ceil(duration_ms × fps / 1000)` at or below 48. For example, at 12 fps split a five-second interval after four seconds.

| Target | Who and what |
| --- | --- |
| `--source ID` | Scout, Close look or Director. Use only the assigned source version and the **separate** picture and sound ranges in `sources`. Times follow the original. A photo needs `"picture": "all"` and a start of 0. |
| `--edit` | The Director's working `edit.json` in the assigned output folder. All cuts, sound and overlays must fit the assigned sources or the media used by the assigned `base` cuts. The base grants no direct source access. A temporary `range` uses the actual first frame as its offset. Only the requested samples in edit time are returned. |
| `--preview` | A fresh Audience session. Assign the latest full preview with `"base": "revisions/r01"` for r01, omitting `cuts` and `sources`. The adopted edit, preview and recorded hashes must still match. Read consecutive intervals of this one preview once in edit time. Give the Audience only its samples and a short viewer description. |

Only the original owner may omit `--task`, for initial source observation during `prepare`, before assigning a Director. Any earlier tasks must all be closed Scout or Close look requests. For workers, wait for the real `session` on an unexpired `assigned` or `running` task.

**Pilot comparison.** Assign both Directors before either observes. Give them the same event, source versions, picture and sound ranges, base edit, cuts, sampling instructions and indirect sound material. Workshop links a new Pilot with other open, unexpired Pilots at assignment. The comparison still applies after one result is adopted or rendered. An unknown peer state pauses observation. A later assignment made after the others close may use different material, subject to the same Pilot count and cost limits.

If both assignments predate this link in 1.4, Workshop conservatively checks both. If they were separate requests and this blocks work, confirm the actual stop in Orca, close the affected request and reassign authorized work under fresh IDs. Preserve earlier results. `neutral` checks the two selected assignments again, allowing a repeat comparison only on the same source versions, ranges and editing basis.

- `--sound` adds levels. Use `--no-picture --sound` for sound alone. `--transcribe` and `--audio` each require `--sound` and apply only to this interval.
- `--transcribe` uses local MLX Whisper for Korean. `--audio` adds a short stereo WAV only with the [recorded audio tool](#tasks) for an Astra full edit or Audience, a Scout or a Close look. The owner, all Pilots and Opus use levels and optional transcripts. If the tool cannot return sound, omit `--audio` and record that limitation.
- The JSON reply gives a unique `path` under `observations/`, relative to the assigned output folder or the Run root for the owner. Open only the named files there. `observation.json` holds the same data except `path`. It records `clock` (`source` or `edit`), `from_ms`, `to_ms` and requested `fps` (null without pictures). The request makes no assignment, render record or decision.

| Reply | Read it this way |
| --- | --- |
| `picture.frames` | PNG `file` and actual `at_ms`, null for a photo. Each 1/fps interval contributes at most its first frame. Open the images in order. Gaps remain unobserved. |
| `sound.levels` | `in_ms`, `out_ms` and `rms_dbfs` per 100 ms of available audio. A null level means every sample in the block was zero. Optional `sound.file` points to the WAV. |
| `sound.transcript.segments` | Timed `text` and `words`. An empty `ok` transcript does not establish silence. `unavailable` means no audio to transcribe. `failed` means transcription failed. Use the other material and state what could not be determined. |
| `picture.status`, `sound.status` | `ok`, `not_requested`, `no_stream` or an empty interval (`no_frames`, `no_samples`). A transcript also uses `not_requested` when omitted. |

Workshop checks the assignment, user limits and inputs again before publishing the group. A failed extraction or changed input leaves no new group. For a tool failure, address the cause and retry once while the same assignment is valid. For a changed or unknown assignment, stop and let the Coordinator reconcile it. A new source version or edit needs a current assignment. Preserve earlier groups and use only the one for the current inputs. Report which samples reached the model, what it heard directly and what remains uncertain. Leave essential unresolved decisions open.

### Edit file for 1.4

The Director writes `edit.json` in the assigned folder. `rev` matches the folder name, `"A"` for `pilot/A`. This example assumes both `S001` streams start at PTS zero.

```json
{
  "contract": "1.4",
  "rev": "A",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "v1", "S002": "v1" },
  "sequences": [
    { "id": "Q01", "change": "A sleepy arrival turns into shared laughter", "cuts": [
      { "id": "Q01-C01", "source": "S001",
        "video": { "in_pts": 6000, "out_pts": 10800, "time_base": "1/600", "place_ms": 0 },
        "audio": { "in_pts": 480000, "out_pts": 864000, "time_base": "1/48000", "place_ms": 0 },
        "titles": [{ "text": "협재 해변", "in_ms": 600, "out_ms": 3600 }],
        "captions": [{ "text": "우리 여기 왜 왔지", "in_ms": 2500, "out_ms": 4300,
                       "audio_cut_id": "Q01-C01", "speech_in_ms": 12500, "speech_out_ms": 14000 }],
        "effects": [{ "type": "face_blur", "target": "left_person", "start_ms": 0, "end_ms": 1800 }] },
      { "id": "Q01-C02", "source": "S002", "transition": "dissolve", "fit": "cover",
        "video": { "duration_ms": 3000, "place_ms": 7500 } } ] }
  ],
  "music": []
}
```

The [field table](#editjson) below applies with these differences.

- A cut needs only `id`, `source` and `video` or `audio`. Everything else is optional.
- `titles` take `text`, up to two lines and 80 characters, instead of `place_id`. They may not overlap one another.
- `rotate_cw` (0, 90, 180, 270) and `tilt_deg` (−15 to 15) go on the cut. `rotate_cw` is the full clockwise turn from stored pixels. Without it the file's rotation applies.
- `effects` goes on the cut. `video.skin` and a top-level `effects` are rejected.
- `protection` still takes `mask` and `mute`. A `mute` covers that cut only, so repeat it wherever the same speech is used.
- Open a transparent PNG or MOV from `assets/` with `start`, then use its ID in `overlays`.

### Face blur

People appear as filmed. Add a blur only for the person and range the user asked to hide.

| Field | Rule |
| --- | --- |
| `start_ms`, `end_ms` | Counted from the cut's first displayed frame, after any speed change. The end is excluded and must stay within the cut |
| `target` | Who to follow from the first frame of the range. `only_person` needs exactly one face there. `left_person`, `right_person` and `center_person` need at least two. Any other short name needs `box` or `keys` |
| `box` | `[x, y, w, h]` around that one face on the first frame of the range. Workshop then follows the person |
| `keys` | `[{"at_ms": 0, "box": [0.1, 0.2, 0.15, 0.25]}, …]` on the same clock as `start_ms`. Places the blur by hand without tracking. One key holds throughout. Several must increase and reach the first and last frame of the range |

Boxes are fractions of the frame after rotation and before tilt, crop and zoom. Use `box` or `keys`, never both. In the example the cut starts at 10 seconds in the source at normal speed, so `[0, 1800)` covers 10 up to 11.8 seconds.

Workshop stops instead of guessing when it cannot settle on one person or loses them. Add a `box` first. If it is still unclear who to hide, ask the user once about position or clothing. If tracking slips, shorten the range, change the shot or framing, or write `keys`. Rewrite the effect when the cut's source, range or speed changes. Render replies list each blur under `effects` with its edit time, so check those places in the final framing. **The blur hides a face in the finished film, not from the models that work on the footage.**

### Pilot to Master

`pilot`, `preview` and `neutral` need the Director's adopted `result` first. While editing, the Director uses `cue` and [`observe --edit`](#observe).

1. **Pilot.** Assign `pilot/A`, and `pilot/B` with the same `sources` for a comparison. Check ranges while editing.

   ```bash
   workshop cue --run jeju --candidate A --cut Q01-C01 --from-ms 12500 --to-ms 14000
   workshop observe --run jeju --task dir-a --edit --from-ms 0 --to-ms 8000 --fps 6 --sound
   ```

   When `edit.json` is finished, record each Director's `result`. Then render the whole Pilot, and the comparison copies if there are two.

   ```bash
   workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a-result.json
   workshop pilot --run jeju --candidate A
   workshop neutral --run jeju --packet compare1 A B
   ```

   Workshop checks the request, edit and sources before rendering and again before it places and records the file. If the request was replaced or any of them changed, nothing is placed. To change a cut after `result`, assign the same folder under a new ID and record that `result`.

   `cue` returns the caption times for a line of speech. `neutral` is for comparisons only. Here `--packet` is just a new label for the pair. Show the user only the two reported `files`. `receipts/neutral-map-compare1.json` says which copy is which Pilot. Keep it to yourself until they choose.
2. **Direction.** Show the Pilots and record `direction` with the original folder, such as `pilot/A`. That Director stays with the film.
3. **Full edit.** Assign `revisions/r01`. The Director samples consecutive ranges and reports gaps. The Coordinator records the `result`, then renders the whole film.

   ```bash
   workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 8000 --sound
   workshop task --run jeju --file work/film-flow/jeju/tasks/edit-r01-result.json
   workshop preview --run jeju --rev r01
   ```

4. **Preview decision.** Show the full preview and record `preview`. Workshop ties the approval to that exact file, so nobody copies hashes.
5. **Master.** Render the approved revision.

   ```bash
   workshop master --run jeju --rev r01 --attempt a01
   ```

6. **Final.** After the user has watched this file to the end, record `final`.

| File | Place |
| --- | --- |
| Pilot | `work/film-flow/jeju/private/renders/pilot/A/preview.mp4` |
| Full preview | `work/film-flow/jeju/private/renders/revisions/r01/preview.mp4` |
| Master | `output/film-flow/jeju/r01/a01/master.mp4` |

`range`, `pilot` and `preview` report the file in `path`, and `master` in `file`. For a local 1080p excerpt, use `workshop range --run jeju --rev r01 --from-ms 0 --to-ms 8000 --full`. `range --play` opens the result on this machine.

A rendered folder is fixed. Put any later change in the next revision with its own preview and decision.

```json
{"action": "assign", "id": "edit-r02", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "revisions/r02", "base": "revisions/r01",
 "sources": [{"source": "S001", "picture": [[18000, 19000]]}],
 "instructions": "Hold the picture of the laugh in Q01-C01 one second longer."}
```

This keeps the permitted full edit as the basis and adds one second of picture. If only specific `cuts` are assigned, the remaining media references in a full edit must be covered separately by `sources`.

`master` records the attempt itself, including a failure and its reason. Each attempt number works once. Fix the cause and use `a02`. A changed source reopens only the edits and decisions that used it.

Runs of the same film cannot dispatch overlapping work. Assigning a new revision retires the earlier preview approval. After a change of direction, only the newly assigned edit is eligible. Final acceptance refers to the latest successful file. If it is missing or changed, render a new attempt.

### Drawings, materials and notes

```bash
workshop gfx export --run jeju --rev r01 --request q07
workshop gfx accept --run jeju --id j07
workshop catalog --run jeju browse --word quiet --detail
workshop catalog --run jeju give --item ID@VERSION --detail
workshop clock --run jeju --file work/film-flow/jeju/packets/scout-1/clock.json
workshop note --run jeju --request scout-1 --file work/film-flow/jeju/packets/scout-1/moments.md
```

- **Drawings.** Follow [new artwork](#new-artwork) without `--packet`. Move the reported `bundle` to the offline VM, put `output.mov` and `receipt.json` in the reported `return` folder and run `accept`. The same definition and source keep one `job_id` across Pilots and revisions. Changed input needs a new `q` number.
- **Materials.** `browse`, `find` and `give` return entries directly. With `--detail` they include the `source` path to copy into `gfx/GRAPHIC/` and edit there. List the `ref` in `materials`.
- **Keeping a template.** Run `catalog draft` and `catalog keep` only when the user asks in chat, after the preview is approved. `catalog retire` and `catalog revoke` affect every film on this machine and still need the user's own terminal.
- **Clocks.** [`clock.json`](#clockjson) is needed only to line up separate recordings, for example in a simultaneous `split`.
- **Notes.** `--request` names the assignment that produced the text. Its session must already be recorded. Accepted names are `moments.md`, `story.md`, `notes.md`, `audience.md` and `brief.md`, directly in the Run folder or in a `packets/`, `pilot/` or `revisions/` folder. Changed text needs a new request.

### When 1.4 stops

| Message fragment | Next action |
| --- | --- |
| 끝나지 않은 요청 | Record the real finish or cancellation, then assign under a new ID |
| 원본이 바뀌었거나 없습니다 | Run `start` with that path. Use the new version in `edit.json` and remake what depended on it |
| 누구인지 정할 수 없습니다, 하나로 정할 수 없습니다 | Write a `box` around that one face. If still unclear, ask once about position or clothing |
| 놓쳤거나 다른 사람과 가를 수 없습니다 | Shorten the blur range, write `keys`, or use another shot or framing |
| 사용자가 쓰지 말라고 한 | Remove that source, range or model. Never work around a recorded limit |
| 이미 영상을 만든 판입니다, 이미 결과를 만든 판입니다 | Use the next Pilot or revision folder |
| 결과가 반영되지 않았습니다 | Record the Director's `result` before `pilot`, `preview`, `neutral` or the decision. If the last request expired, failed or was cancelled, assign the folder again under a new ID |
| 결과를 반영한 뒤 편집이 바뀌었습니다, 반영한 결과가 바뀌어 | Assign the folder again under a new ID, record its `result` and render. If it was already rendered, use the next folder |
| 이미 쓴 attempt입니다 | Use the next attempt number |
| v1.4 Run에는 없는 명령입니다, 없는 옵션입니다 | `ingest`, `personal`, `guard`, `play`, `--faces`, `--silent` and `--slot` belong to earlier contracts |

### Later sections that still apply

| Section | In 1.4 |
| --- | --- |
| [Prerequisites](#prerequisites) | Tools and models apply. The folder tree shows contract 1.3 |
| [Time](#time) | Applies |
| [edit.json](#editjson) | Speed, zoom, captions, overlays and color apply with the differences above. Skin treatment does not |
| [Graphics](#graphics) and [scene composition](#scene-composition) | Formats and limits apply. Ignore packets, deliveries and user terminal steps |
| [Catalog](#catalog) | Entry kinds and kit examples apply |
| Parts marked **Resume only** | Do not apply |

<a name="보호-계약"></a>

## Protection contract

> **Resume only, contracts 1.1–1.3.** New Runs under these contracts can no longer be created. Keep the recorded versions, mode and owner. New films use [Version 1.4](#version-14).

A 1.3 Run records these Workshop fields in `run.json`. Its `mode` is `protected` or `personal`, chosen at the start with [shared access risks](#personal) accepted for the latter. Contract 1.3 rejects missing or unknown modes and mixed records.

```json
{
  "run": "jeju",
  "skill_version": "1.3.0",
  "workflow": "v7",
  "workshop_contract": "1.3",
  "mode": "protected",
  "engine": "5",
  "owner": "COORDINATOR_SESSION_ID",
  "director": "",
  "attempts": [],
  "approvals": []
}
```

Keep `run`, `skill_version`, `workflow`, `workshop_contract`, `engine`, `mode` and `owner` fixed. Use the actual founding Coordinator session ID for `owner`. Workshop checks the mode-specific record and seals the founding owner, contract and mode in `private/contract.json`. The owner maintains `director`, `attempts` and `approvals`. Record the Director's actual session ID when named or after approval 1. Only this session gets graphics, text styles, scene composition and materials.

Every Run command starts with the Run ID and four versions. Missing or inconsistent values stop work. Keep [earlier contracts](#earlier-contracts) intact.

### Session check

In 1.4 `start` performs this check. When resuming a 1.3 Run, verify the current Orca chat, project and actual Coordinator settings `gpt-6.3-astra xhigh`. Only for missing values run `.venv/bin/python -m workshop session` on the authorized host for that session. It takes no arguments or Run and reads metadata for the current Codex thread’s open turn. Distinguish the Orca session ID from the thread ID. Check origin, project, turn, model and effort. Stop on conflicting or unknown values. Never infer from launch arguments or previous turns, grant model access to home or use this result for another role.

### Record isolation first

Protected and 1.2 Runs need confirmed isolation and a `private/boundary.json` written by the user before any Run operation. See [record format and exceptions](../docs/workspace.md#boundary-record). Denied, undecided or unknown means stop. Except for limited protective, withdrawal and status actions, commands reread this record at startup. The record cannot enforce isolation. Orca's actual role isolation remains unconfirmed.

### Access

| Who | Accessible files |
| --- | --- |
| Each model session including Coordinator | Own assignment and packet, released copies, assigned edit inputs such as `story.md`, `edit.json`, Director `gfx/` and `requests/`, assigned Run records |
| User and local Workshop | Originals, `input/`, `cache/`, all `private/` including previews, frame tables, frozen inputs, excerpts, blind copies and graphic results, `workshop/materials/`, original names and paths |
| Render VM | One bundle with source, used kit, dimensions, length and `props` plus one empty output folder |

Treat model-writable `pilot/` and `revisions/` as untrusted inputs. Workshop reads them and never writes results there. Render records stay in `private/`. Only released and delivered copies reach packets, even for the Director's own preview.

Under Protected, run Workshop beyond direct model access. Routine replies contain only IDs, states and sanitized errors. The user provides the [approval record](#approval-and-output) separately. Stop before media access if the runtime cannot enforce separation for any role. User permission and the `guard packet` record document decisions but cannot isolate sessions.

### Who runs a command

| Operator | Commands |
| --- | --- |
| User in their own terminal | Personal `ingest`, `personal approve`, `personal stop` and shared `guard review`, `guard speech`, `guard exempt`, `guard clear`, `guard packet`, `guard grant`, `note`, `play`, `--play`, `gfx export`, `gfx accept`, `catalog browse`, `catalog give`, `catalog draft`, `catalog keep`, `catalog retire`, `catalog revoke` |
| User confirmation when relaxing protection | `guard lift` |
| User confirmation when sharing visible custom art outside the authoring session | Protected `guard release` or Personal `personal share` |
| Local Workshop on a role's request | Remaining operations. Only the Coordinator can request `master` |

Only the user confirms prompts at their own terminal. In [Personal](#personal) the Coordinator may call authorized local commands and receives IDs, states and sanitized errors. The manual `guard packet`, `grant`, `release` and `deliver` sequence is for Protected.

For Protected the [complete boundary example](../docs/workspace.md#create-the-record) is the starting point. Keep one row per real session. The Coordinator session must match the owner. Record `permission`, `workshop` and `tools` for the Run, plus `files`, `network` and `continuity` per role, each with `state`, `basis` and a timestamp `at`. Confirm read-only inputs, assigned outputs, blocked private files, approved model connections and same-session resumption in actual settings. Only `allowed` passes. Use the user-owned private file with mode 600.

## Prerequisites

- Apple silicon macOS, Python 3.12.x. Run `.venv/bin/python -m workshop` from the repository root. See [setup](../docs/getting-started.md).
- ffmpeg-full and ffplay with libass, zimg and libx264.
- Swift tools. First tracking builds `workshop/vision/` locally into `cache/filmvision/` without network or external packages. A change to the saved FilmVision binary hash stops use.
- For speech, `mlx_whisper` and a staged `mlx-community/whisper-large-v3-mlx` model.
- For place lookup, a user-supplied `private/gazetteer.tsv`.
- A [render VM](renderer/README.md) only for new drawn graphics. Text styles and local composition work independently.

Prepare the locked packages as described in [Python setup](../docs/getting-started.md#prepare-python). At the project root, `uv sync --offline --frozen` prepares `.venv`. `.venv/bin/python -m workshop --help` shows CLI availability only. For transcription, use the Workshop account's [Hub cache](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache), normally `~/.cache/huggingface/hub` unless configured otherwise. The transcription path sets `HF_HUB_OFFLINE=1`. A model cache failure stops transcription.

Workshop downloads nothing. Missing tools or models stop the affected operation.

This tree shows a contract 1.3 Run. In 1.4 `start` and `task` write `run.json`, request files live in `tasks/`, and `personal.json`, `boundary.json`, `paths.json`, `guard.json` and delivered copies do not exist.

```text
input/                                  Read-only originals
cache/filmvision/                       Locally built binary
work/film-flow/RUN_ID/
  run.json  sources.json  brief.md  moments.md
  personal.json                         Personal proposal
  assets/                               Registered transparent PNG and MOV
  packets/PACKET/                       One recipient's copies (R0001.mp4) and materials (C0001/)
  receipts/                             Records for the Coordinator
  pilot/CANDIDATE/  revisions/r01/      Assigned sessions' edit inputs only
    story.md  edit.json  gfx/lamp/index.tsx  requests/q07.json
  private/                              You and local Workshop only
    boundary.json                       Protected boundary record
    personal.json                       Personal start record
    contract.json                       Sealed contract
    graphics/j07/                       record.json  bundle/  return/  result/
    catalog/ledger.json                 Material delivery history
    paths.json                          Authoritative source IDs, paths, hashes and timing
    guard.json                          Decisions, packets, grants, releases, deliveries, revocations and exposure
    analysis/A0001/                     Tracking, orientation, clock and place analysis
    renders/pilot/CANDIDATE/            Pilot results and frozen inputs
    renders/revisions/r01/              Revision results and frozen inputs
      preview.mp4  edit.snapshot.json  timeline.json  frames.jsonl  frozen/  binding.json
    cache/                              Observation copies, excerpts, picture and sound pieces
    neutral/PACKET/                     Anonymized Pilot copies
    notes/  quarantine/  tmp/
output/film-flow/RUN_ID/r01/a01/master.mp4
workshop/kit/                           Distributed kit and examples in templates/
workshop/materials/kept/                Pinned versions and retained templates across Runs
```

Only one command at a time changes the same Run's records. A separate lock serializes Masters. `guard revoke` remains available during rendering. Caches are per Run and convey no permission.

## Production sequence

> **Resume only, contracts 1.1–1.3**, including every subsection through [revocation and exposure](#revocation-and-exposure). For a new film see [Pilot to Master](#pilot-to-master).

Below, `workshop` abbreviates `.venv/bin/python -m workshop`. Replace the shorthand when invoking it. Examples use `jeju` and illustrative IDs. Substitute actual values and decisions. Successful commands report JSON with product IDs such as `P0001` in place of media paths.

| Stage | Operations | Proceed when |
| --- | --- | --- |
| Brief | None. Keep media closed | Agree on scope, protagonists, voices, models, mode and required or optional effects. Confirm mode requirements before Ingest |
| Ingest | `ingest`, `list`, `guard scan`, manual review or Personal list approval | Resolve registration failures and confirm scope |
| Discover | `proxy`, `view`, `transcribe`, `place`, `orient`, `clock`, `note` | Assigned copies actually watched and heard |
| Story | Register story with `note` | Pilot direction chosen |
| Pilot | `pilot` and `neutral` for comparisons. Named Director may use `catalog` and `gfx` | Approval 1 |
| Edit | `range`, `cue`, `preview` and optional `catalog`, `gfx` | All footage and photo orientations settled and film assembled |
| Polish | `range`, `gfx`, `preview` in a new revision for changes | Director saw and heard the entire released cut |
| Review | Released and delivered preview | Approval 2 |
| Master | `master` and user `play` | Approval 3 after full viewing of this file |

### Personal

> **Resume only, contract 1.3 Runs recorded as `personal`.** `personal start` is closed and always stops. Use the remaining commands to continue such a Run.

This mode covers your own footage on a trusted machine. Other processes on the same account may reach originals, private files and other roles’ work. Destination restrictions, blind review and recall of sent copies cannot be guaranteed. Never switch modes.

**In your own terminal** check the Run, owner and shared access risks. Register only explicitly approved paths. The consent recorded at the start stays in `private/personal.json`. Leave out `boundary.json`. Registration alone authorizes no model transfer.

```bash
workshop ingest --run jeju --version v1 input/day1
```

**Coordinator** · Use `workshop guard scan --run jeju --no-speech` for tracking without transcription. Apply [registration and fine scan rules](#registration-and-first-review). Draft `work/film-flow/jeju/personal.json` using registered IDs and versions. The example covers just one candidate.

```json
{"roles":[{"slot":"one","role":"candidate","model":"gpt-6.3-astra xhigh",
 "purpose":"pilot","output":"pilot/A","kinds":["view","pilot"],
 "sources":[{"source":"S001","version":"v1","picture":[[0,12000]],"sound":[[3000,5000]]}]}]}
```

- Propose the needed roles together. Later proposals contain new slots only. Never reuse a name, even after withdrawal. The `slot` names the packet. Use the literal Film Flow model ID, a space and a named effort for `model`.
- Select `kinds` by `role` below. Only candidates and Directors specify `output`, exactly one folder. A candidate needs one Pilot such as `pilot/A`. A Director needs one Pilot or one revision such as `revisions/r01`.
- Use one `sources` item per source version. For each of `picture` and `sound`, omission or `[]` allows none, `"all"` allows the entire stream of that version, and intervals use integer ms with inclusive start and exclusive end. Allow at least one stream. Optional `faces` defaults to `hidden`. Even `protagonist` requires separate user `guard exempt` decisions in the terminal.

| `role` | `kinds` |
| --- | --- |
| `coordinator` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `neutral` |
| `scout` | `proxy`, `view`, `still`, `transcript` |
| `close_look` | `view`, `still` |
| `candidate` | `view`, `still`, `pilot`, `range` |
| `director` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline` |
| `audience` | `preview` |

**In your terminal** run `workshop personal approve --run jeju` and inspect the exact model transfers. Workshop pins source versions and hashes. Review again if the list changes. This permits tracked masked picture and specified sound. Missing or uncertain tracking, holds, manual masks and mutes remain in effect. Automation can miss faces, documents and sensitive speech. Never record list approval as full viewing. For direct review use `guard review` and `guard clear`. Notes, materials, artwork and template retention still require personal checks.

**Coordinator** · Start workers with a neutral wait. Verify actual Orca session, Dispatch, model and effort before binding one session per slot. Workshop checks supplied values for consistency. Bind the Coordinator to the owner session without `--dispatch`. Bind the Director to the `director` session in `run.json`. After approval 1 use a separate Director slot for the same session’s full edit. Substitute actual IDs below. This candidate receives twelve silent seconds. Request sound separately only within 3000–5000 ms.

```bash
workshop personal bind --run jeju --slot one --session SID --dispatch DID --model 'gpt-6.3-astra xhigh'
workshop view --run jeju --source S001 --version v1 --from-ms 0 --to-ms 12000 --slot one --silent
workshop personal share --run jeju --slot one --product P0001
```

Use `--slot` on Personal `proxy`, `view` and `transcribe` when roles have different permissions. Remove only `--silent` above to include sound from seconds 3 to 5 of the 12-second copy. Omitting `--slot` uses all locally open intervals. Delivery still rejects any excess.

**Selecting and replacing the Director** · In `approvals` use integer `approval` 1, the original Pilot product ID as `pilot`, the user’s exact `text` and a timestamp `at` with timezone. Map neutral copies back to the chosen original ID. Keep the same maker session for the full edit. Revoke before granting replacement permission. Add a `transfers` entry with `role` set to `director`, the selected `pilot`, session IDs `from` and `to`, the user’s `text`, `at` and `direction`. Use `keep` for a new revision and approval 2, or `restart` for a new Pilot and approval 1. Preserve earlier decisions.

**Audience** · Bind a fresh session at Review after the Director watches the whole preview. This fixes the latest complete preview delivered to the Director. Repeat viewing requires separate call permission, a fresh session and new slot approval naming that exact `preview` product ID.

Use only confirmed deliveries. Derived products must fit the slot’s permitted kinds and every contributing source version, hash, interval, stream and face permission. Audience gets only the first safe full preview. If custom artwork needs confirmation, the user watches the entire file and runs the identical `personal share` in their terminal. No automatic Master sharing. Personal rejects `guard packet`, `guard grant`, `guard release` and `guard deliver`.

**Resume and withdrawal** · Find the actual approval ID in status. The user runs the second command only to revoke that approval, or the last to end the entire production.

```bash
workshop guard status --run jeju
workshop guard revoke --run jeju --id A0001 --reason withdrawn
workshop personal stop --run jeju
```

Find the approval ID in `slots`. Reuse `placed` delivery `L` only when both `active` and `reusable` are true and the live Orca assignment matches. Status skips source hashing after closure. Resume an identical `share` only for a confirmed release `R` awaiting delivery. Status quarantines an interrupted copy `V` alone. Report IDs and reasons without retrying uncertain outcomes, exposure, hash changes or withdrawal. Revoke before replacing a recipient and approve changes under new slots. Never restore withdrawn permissions or dependent results. Stop or approval 3 closes production and delivery. Retain status, withdrawal and existing deliveries.

### Registration and first review

> **Resume only, contracts 1.1–1.3.** In 1.4 [`start`](#start-a-film) opens footage.

```bash
workshop ingest --run jeju --version "card copy 1" input/day2
workshop list --run jeju
workshop guard scan --run jeju
workshop guard status --run jeju
```

- In Protected, omitting the path registers all of `input/`. For a changed file use a new version name. If its path also changed supply `--id S001`.
- A single failure fails the command. Successful files remain registered. Failures receive IDs such as `F001` and reasons. Paths live only in `private/paths.json`.
- Conflicting or oblique rotation metadata leaves orientation undecided. An unknown stream start or end holds registration.
- `sources.json` lists IDs. The next command restores missing entries from the authoritative `private/paths.json`. Stop on contradictory contents or a missing authority with an existing list. The owner restores from backup. Never renumber or hand-edit the list. A new Run with neither can start normally.
- `guard scan` searches four right-angle orientations and prepares transcription. Initially mask everyone and hold everything. `--again` adds protection without relaxing any. `--no-speech` skips transcription.
- `guard scan --source S001 --from-ms 0 --to-ms 42000 --fine` with the Run argument rescans at native resolution, even after no detections. Use **before first release** for possible distant faces or reflections and for shared intervals from sources with a long edge over 1920. Changed positions can withdraw delivered copies and block dependent Pilots, previews and Masters.

For a v1.1 Run predating `pairwise-v1`, old picture records and results remain held. Rescan with `guard scan`. Old track IDs and fine coverage are discarded while manual masks and history survive. Review again, grant any exceptions on new IDs and clear reviewed intervals. Regenerate, release and deliver new copies. To proceed to Master make a new preview revision and repeat approval 2.

The next example illustrates separate user decisions. Inspect the entire source before clearing it. Apply exceptions and mutes only to confirmed IDs and intervals.

```bash
workshop guard review --run jeju --source S001
workshop guard exempt --run jeju --source S001 --track T0003 --from-ms 0 --to-ms 42000
workshop guard mute --run jeju --source S001 --from-ms 51200 --to-ms 52400 --reason "spoken address"
workshop guard review --run jeju --source S001 --veiled
workshop guard clear --run jeju --source S001
```

`guard review` plays the unmasked source locally with track IDs, grid and source milliseconds. `--veiled` shows protection and `--full` keeps native size. Green means visible, yellow masked and red missed or ambiguous. Review each orientation segment separately. Keep `box` and `circle` inside that segment. Review files cannot be released.

### Protection decisions

> **Resume only, contracts 1.1–1.3.** In 1.4 use a [face blur](#face-blur) or the cut's `protection`.

| Command fragment | Meaning |
| --- | --- |
| `guard tracks --source S` | Track IDs and appearances |
| `guard speech --source S` | Unmasked transcript in the user's terminal |
| `guard exempt --source S --track T [interval] [--skin]` | Permit a protagonist's face and optionally skin treatment |
| `guard clear --source S [interval] [--media picture\|sound]` | Clear the hold only after complete review |
| `guard hold --source S [interval] [--media …] --reason TEXT` | Reinstate a hold |
| `guard mute --source S interval --reason TEXT` | Remove sound across every use of this source interval |
| `guard box --source S [interval] --area X Y W H --reason TEXT` | Black out an area such as a document |
| `guard circle --source S --key MS,X,Y,R --reason TEXT` | Cover a missed person. Interpolate multiple points. One point lasts up to one second or source end. Require positive radius |
| `guard lift --decision D0001 --reason TEXT` | Withdraw one prior decision |

An optional interval uses `--from-ms` and `--to-ms`. Omitting it covers the whole source. Use grid fractions from 0 to 1. Radius is relative to picture width. Even a single point fails across orientation changes. Use two points on each side separately.

- Append decisions to `private/guard.json`. Stricter rules apply immediately and quarantine incompatible copies. A rescan withdraws affected copies per source before transcription or the next source.
- Reappearance or crossing paths leads to new, masked IDs. Similarity never carries an exception. If a track seems to switch people, both halves receive new IDs. Review and exempt again. Retired IDs stay retired.
- Separately detected faces stay separate and masked even when close. Across orientations every pair must match directly. A fragment linking two distinct faces holds the group.
- Missed and ambiguous frames receive no exception. A partly visible circle at the edge still counts. See `check_ms` in status for held times and reasons. A reviewed reason alone will not reopen a hold, but a new person or split ID will.
- A mask touching the lead's face masks the lead too. A face exception grants no voice, document or bystander permissions.
- `mute` propagates to clock-aligned recordings with the uncertainty margin. Remove the speech from transcripts and captions as well.
- Pilot, `range` and `preview` repeat tracking at source resolution for used intervals. A new face may require another `guard review` and `guard clear`.

### Observation copies

```bash
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 123000 --to-ms 131000 --faces protagonist
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 123000
```

Held picture goes black. Held or muted audio becomes silence. Remaining holds are reported. Use `--faces protagonist` to show exempt faces and `--silent` to omit sound. A photo produces one JPEG. Transcripts exclude muted and held speech with 150 ms margins.

### Grant, release and deliver

> **Resume only, contracts 1.1–1.3.** In 1.4 assign work with [`task`](#tasks).

These commands and the renewal example below cover Protected. [Personal](#personal) uses `bind` and `share`.

```bash
workshop guard packet --run jeju --name director1 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "Discover through Pilot" --output pilot/A \
  --boundary "ACTUAL_ENFORCED_FOLDER_RESTRICTIONS"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "Discover through Pilot" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind pilot --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0001
workshop guard deliver --run jeju --release R0001 --packet director1
```

This example covers a named Director through Pilot only. `S002` is a photo requiring `--kind still`. Reserve the full edit for a [new packet](#renew-access-after-approval-1).

1. **Packet.** Bind a unique, never-reused name to one role, model, session and purpose. Confirm enforced isolation before first delivery. Choose only the current output directory. A binding is immutable.
2. **Grant.** Authorize role, actual model, session, purpose, media, sources, intervals and faces. Kinds include `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline`, `neutral` and `master`. `--source all` covers what is registered at that moment.
3. **Release.** Bind one file, hash and analysis version to one recipient. Name every required `--grant` explicitly. Cover every contributing source, even for a place summary without audiovisual media.
4. **Deliver.** Recheck the hash and place one copy at `packets/PACKET/R0001.ext`. Role, model, session and purpose must match. Each release permits one delivery.

| 1.2 and 1.3 Protected `--output` | Result |
| --- | --- |
| `pilot/A` | Allowed |
| `revisions/r01` | Only `--role director` with `--session` matching `run.json`'s `director` |
| Two output folders or all of `revisions` | Rejected. One folder per packet |
| A folder held by another active packet | Rejected even for the same recipient |
| No output | Allowed for a viewer such as Audience |

Add grants, releases and deliveries to the same packet for more material under the same purpose. The command does not check approval 1. Wait for it before assigning `revisions/r01` even for a named Director.

Release and delivery reread current revocations, holds, decisions, tracks, orientation and places. Never deliver `frames.jsonl` or `frozen/`. The user can `play` a Master locally. A model needs a separate grant such as `guard grant --kind master --product P0052` for that precise product and hash. Even an identical second attempt needs fresh permission.

#### Renew access after approval 1

Confirm the same Director session and its isolation. If a candidate won, first update [its boundary row](../docs/workspace.md#changing-roles) to `director` and record that session in `run.json`. Bind a new packet only to `revisions/r01`.

```bash
workshop guard packet --run jeju --name director2 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "full edit r01" --output revisions/r01 \
  --boundary "ACTUAL_CONTROLS_RECONFIRMED_AFTER_APPROVAL_1"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "full edit r01" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind preview --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0002
workshop guard deliver --run jeju --release R0002 --packet director2
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
```

Use identical role, model, session and purpose on packet and grant. Reuse an existing `P0001` with a fresh grant and new release ID. Redeliver every needed source interval and detailed material. Re-request and render any Pilot artwork in the VM. Assign `r02` its own packet only when needed. Retain prior packets of the same session because earlier deliveries can underpin later art.

#### Editing within delivered limits

`pilot`, `preview`, `range` and `cue` depend on **current copies in the packet assigned to that folder**.

- Only `proxy`, `view` and `still` deliveries enable source use. A transcript, note, excerpt, Pilot, preview, neutral copy or timeline adds no source rights. To include sound deliver a proxy or view containing it.
- Picture and sound are separate. A silent copy covers picture only. Audio-only material covers sound only.
- A masked copy keeps the lead hidden and disallows skin treatment. Showing a lead requires coverage from a `--faces protagonist` copy. Later exemptions need redelivery.
- At a shared source time use the most recent valid picture delivery's face exceptions and masks together. Audio-only copies cannot change that choice. Retain newer protection too and mute any sound absent from all copies.
- Require visible-face permission only where exposed. Combine `protagonist` and `hidden` grants for different intervals. Ignore completely covered layers and full black masks. Count both sides of a dissolve. If a partial mask or edge leaves any doubt, require permission.
- Excerpt recipients need the picture and sound actually used and any speech behind lingering captions. The editor's input authorization and revocation dependencies still apply across the edit.
- Omitting `--packet` selects the unique assigned packet. Ambiguity in older Runs requires a choice. Once a Director is named or any packet assigned, no edit folder may be unassigned. Competitors always require assignment. Rebuild withdrawn access with a fresh packet.

A Pilot or preview without visible faces can be released without a protagonist grant. Results showing custom art carry `user_check`. Before sharing outside the authoring session, watch the whole product with `play` and personally run `guard release` (in Personal, repeat the same `personal share`). Confirm the drawing contains no private data, unauthorized quotations, unconfirmed dialogue or unverified locations. This check binds to one ID and hash. It cannot confer permission.

In Protected, when a model or session changes, stop the role. Revoke the old packet `K` and grants `G` with `guard revoke`. Delivered copies enter quarantine and dependent Pilots, excerpts and previews become unusable. Confirm new isolation, create a fresh named packet, grant, release and deliver again. The replacement session rebuilds the edit in a new revision.

**Keep Director access through Master review** while authorization remains valid. Early withdrawal means another preview and approval 2.

For notes and stories the user reads the entire text in their terminal and enters the displayed hash prefix. Use only actual, current release IDs from the author's packet. The IDs below are independent examples.

```bash
workshop note --run jeju --packet director1 --file work/film-flow/jeju/moments.md --release R0001
```

Accept only `moments.md`, `story.md`, `notes.md` and `audience.md` in the author's packet or assigned output directory. Only `moments.md` is allowed at Run root. Reject JSON, other names and private place names. Deliver only the reviewed copy stored in `private/notes/`. Register edits again. Revoking supporting releases closes dependent notes recursively.

<a name="철회와-노출"></a>

### Revocation and exposure

> **Resume only, contracts 1.1–1.3.**

```bash
workshop guard revoke --run jeju --id R0001 --reason "recipient changed"
workshop guard exposure --run jeju --id X0001 --checked "confirmed session ended and copies quarantined"
workshop guard status --run jeju
```

Use `--id` for a release `R`, product `P`, grant `G`, recipient binding `K`, graphic use record `B` or art confirmation `U`. Use `gfx revoke` for a job ID and `catalog revoke` for a material version. Revocation overrides approval and caches. Pilots, excerpts, previews and timelines record actual packet and release dependencies. Losing one blocks the result, equivalent products, dependent neutral copies and Master releases.

Automatic withdrawals after holds, orientation, place or tracking changes are permanent too. Issue new releases even after restoring a decision. Interrupted deliveries close at the next command except `ingest`, `list` or `pts`. `guard status` shows the result after cleanup. Copies move to `private/quarantine/`. Delivered files get exposure records `X` with hash, interval, role, model and delivery time. Report `withdrawn` immediately. Recovery of copies already sent cannot be guaranteed. Delete or contact external parties only on user instructions.

Replacing a file at the same path invalidates its delivery. Status, derivative use and Master finalization check the hash. Inspect quarantine with `guard status`. Return to the earliest affected stage. Rebuild Discover copies and notes, repeat the Pilot under the same conditions and obtain approval 1, or create a full revision and repeat approval 2 as applicable.

## Orientation, clocks and places

> The file formats are shared. In 1.4 set rotation on the cut and write title `text` directly, so `orientation.json` and `places.json` are not required. `place` without `--file` is unavailable. Rescans, withdrawals and `guard` steps below are **resume only**.

The observer writes these files in an assigned directory under `packets/`, `pilot/` or `revisions/`. Workshop reads only those locations and publishes an accepted analysis as a new version.

### `orientation.json`

```json
{
  "sources": [
    { "source": "S001", "version": "card copy 1", "spans": [
      { "in_pts": 0, "out_pts": 73800, "rotate_cw": 90, "tilt_deg": 0, "intent": "upright",
        "evidence": "upright sign and standing person", "state": "fixed" },
      { "in_pts": 73800, "out_pts": 98400, "rotate_cw": 0, "tilt_deg": -1.5, "intent": "upright",
        "evidence": "horizon slopes down to the right", "state": "fixed" }] },
    { "source": "S002", "version": "card copy 1", "spans": [
      { "rotate_cw": 0, "tilt_deg": 0, "intent": "keep",
        "evidence": "intentional portrait framing", "state": "fixed" }] }
  ]
}
```

```bash
workshop orient --run jeju --file work/film-flow/jeju/packets/director1/orientation.json
```

- `rotate_cw` is the full clockwise rotation from stored pixels to upright, one of 0, 90, 180 or 270. Do not add it to file metadata.
- `tilt_deg` ranges from −15 to 15, positive clockwise. An `intent` of `keep` requires zero.
- Cover video continuously from first to end PTS. Use one interval without PTS for a still.
- Mark `state` as `fixed`, `held` for insufficient evidence or `omitted` when excluded. Give visible evidence or the reason for exclusion in `evidence`.
- Changes to orientation, boundaries or decision state trigger a rescan, combined protection and withdrawal of affected copies. `undecided` lists remaining sources. New people require more user review.

Undecided sources can be observed but cannot enter the edit. Full-film `range` and `preview` require orientation decisions even for unused videos and photos. Apply rotation, tilt, framing and zoom as one transform.

### `clock.json`

```json
{
  "groups": [
    { "base": { "source": "S001", "version": "card copy 1" },
      "members": [
        { "source": "S007", "version": "osmo 1", "uncertainty_ms": 40,
          "evidence": "door closing and applause in both recordings",
          "anchors": [{ "source_ms": 1200, "base_ms": 3600 },
                      { "source_ms": 3601200, "base_ms": 3603960 }] }] }
  ]
}
```

Publish with `workshop clock --run jeju --file …`. Use `workshop clock --run jeju --source S001 --ms 3600` to find the same instant in another recording. One anchor cannot measure drift, so supply positive uncertainty. Both `source_ms` and `base_ms` must increase. Interior deviations must fit `uncertainty_ms`. Drift exceeding 1000 ppm prevents grouping. Source PTS stay unchanged.

**`--file` replaces all groups.** Include every group you wish to retain. See `left_out` for omitted sources. If changing groups would remove a mute, Workshop transfers it to a source-level `mute` and reports `kept_mutes`. After review the user can withdraw an unnecessary decision with `guard lift`.

### `places.json`

```json
{
  "places": [
    { "place_id": "L01", "label": "협재해수욕장", "level": "place", "state": "confirmed",
      "public": true, "evidence": ["sign at S003 12400ms", "speech at S003 15100ms"] }
  ]
}
```

`workshop place --run jeju` reads location and recording time locally and produces a summary without coordinates. `역지오코딩 미수행` means reverse geocoding was skipped without a supplied gazetteer. Use a tab-separated header of `name region lat lon kind radius_m`. Near `home`, `lodging`, `hospital`, `work`, `school` or `private` entries both name and time become `withheld`. Public labels and notes must exclude those names even with different spacing or case.

Publish with `--file`. Confirm a business from signs, speech or landmarks. Coordinates alone are insufficient. Only `confirmed` names with `public` set to `true` may appear. This also replaces the entire list. Renaming, holding, hiding or deleting a displayed place withdraws affected copies and blocks Master.

## Time

Count source milliseconds from the **first displayed frame**. Earlier audio is negative. With audio alone the first sound is zero.

```text
source_ms = file_ms + offset_ms
```

Use `offset_ms` from `proxy` or `view`. Observation copies preserve variable frame spacing. Sentence and word times already use source milliseconds. Never add the offset again. `pts` returns separate picture and sound timestamps, with `null` when a stream is absent at that instant. To include the rest of a source use its `end_pts` from `sources.json` as `out_pts`. Stills have no time axis.

### Map feedback to the source

`timeline.json` lists placements under `items`, visible picture under `video` layers and overlays, and sound under `audio`. Video PTS ranges map back to source time with speed accounted for. In composite layers `shown_pts` records the actual first and last visible source frames. Both endpoints are visible, whereas `pts` excludes its end.

The local-only `frames.jsonl` is authoritative for actual frames. Each output frame records source PTS, orientation, framing, zoom and number of masked people. A `pixels` value above 1 means enlargement.

## edit.json

> The example is a contract 1.3 file. For a new film start from the [1.4 example](#edit-file-for-14), which lists the differences. Drop `--packet` from the commands in this section. `guard` steps and `skin` are **resume only**.

Use source PTS and `time_base` for cuts. Placement, caption display, labels, overlays and protection use absolute edit milliseconds. Speech references use source milliseconds. Include the start and exclude the end of every interval.

```json
{
  "contract": "1.3",
  "rev": "r01",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "card copy 1", "S002": "card copy 1" },
  "sequences": [
    {
      "id": "Q01",
      "change": "A sleepy arrival turns into shared laughter",
      "cuts": [
        {
          "id": "Q01-C01",
          "source": "S001",
          "video": {
            "in_pts": 73800, "out_pts": 78600, "time_base": "1/600", "place_ms": 0,
            "fade_in_ms": 500, "speed": "1/1", "cadence": 30,
            "zoom": [
              { "at_ms": 3000, "scale": 1, "cx": 0.5, "cy": 0.5 },
              { "at_ms": 3800, "scale": 1.35, "cx": 0.55, "cy": 0.45, "ease": "smooth" }
            ]
          },
          "audio": { "in_pts": 5904000, "out_pts": 6336000, "time_base": "1/48000", "place_ms": 0, "gain_db": -2, "fade_out_ms": 300 },
          "transition": "cut",
          "captions": [
            { "text": "우리 여기 왜 왔지", "in_ms": 1500, "out_ms": 3300,
              "audio_cut_id": "Q01-C01", "speech_in_ms": 124500, "speech_out_ms": 126000 }
          ],
          "titles": [{ "place_id": "L01", "in_ms": 600, "out_ms": 3600 }],
          "color": "none",
          "protection": []
        },
        {
          "id": "Q01-C02",
          "source": "S002",
          "video": { "duration_ms": 3000, "place_ms": 7500 },
          "transition": "dissolve",
          "captions": [],
          "color": "none",
          "protection": [],
          "fit": "cover"
        }
      ]
    }
  ],
  "music": []
}
```

Here `S001` is video with first PTS zero and `S002` a photo. Match `rev` to the folder name, including `"A"` for Pilot A. Use the exact `contract` and `output` shown. Leave `music` empty. Korean dialogue and place names in examples are screen content.

| Field | Values |
| --- | --- |
| `video`, `audio` | Omit one for a sound-only or picture-only cut. A still uses `duration_ms` |
| `video.speed` | `"1/1"` by default or `"1/2"`. Picture only |
| `video.cadence` | 24, 25 or 30 (default) pictures per second |
| `video.zoom` | `at_ms`, `scale` (1–8), `cx`, `cy`, `ease` (`smooth` by default, `linear` or `cut`) |
| `video.skin` | `track_id` and `strength` (0–1). Off if omitted |
| `transition` | `cut` or `dissolve`. The overlap with the preceding picture sets dissolve duration |
| `color` | `none`, `dawn-match`, `warm`, `cool`, `soft` or an object containing `preset`, `temperature`, `brightness`, `contrast`, `saturation` and `gamma` |
| `crop` | `x`, `y`, `w`, `h` as fractions from 0 to 1 on the upright frame |
| `fit` | `contain` by default with black margins or `cover` to fill |
| Audio | `gain_db` (−60 to 12), `fade_in_ms`, `fade_out_ms`, `low_boom: "mild"` |
| `captions` | `text`, `in_ms`, `out_ms`, `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `position` (`bottom` by default or `top`), `id`, `style_ref` |
| `titles` | `place_id`, `in_ms`, `out_ms`, `id`, `style_ref`. Upper left on changes of location. A return from B to A may show A again |
| `overlays` | One of `source` for a registered item or `graphic` for accepted art |
| Top-level `graphics` and `composites` | Optional. See [graphics](#graphics) and [composition](#scene-composition) |

Write comments in `note`. Unknown fields stop processing. Later pictures sit above earlier ones. Overlapping sounds mix. Add 10–30 ms fades manually to clicks.

### Speed and cadence

The file stays at 30 fps. `cadence` selects the rate of picture changes. `speed` changes source playback rate. For each output frame, choose the last actual source PTS at or before the target instant. Never infer timing from average fps.

- At 24 one frame in five repeats. At 25 one in six repeats. Use 30 for speech or pans.
- Half speed suits 60 fps sources. At 30 fps it repeats frames. Place audio separately at normal speed.
- If there is no source frame within 0.1 seconds of the cut start, correct `in_pts`.

### Zoom

Measure `at_ms` from the cut's output start. `cx` and `cy` are relative to the framing established by `crop` and `fit`. `ease` describes entry to that key. Peak scale must reach at least 1.3 and the window must stay in frame. Inspect 1080p sources at full size with `range --full`. Remove soft zooms.

### Captions

Tie captions to audible speech. For J-cuts and L-cuts use the sound cut's ID in `audio_cut_id`. `cue` converts source milliseconds to edit milliseconds and leaves 0.3 seconds after the words.

```bash
workshop cue --run jeju --rev r01 --packet director2 --cut Q01-C01 --from-ms 124500 --to-ms 126000
```

- Start on the first output frame at or after speech begins.
- Remain through the speech and leave 0.2–0.5 seconds later. End earlier only if the next caption at that position arrives within 0.2 seconds or the edit ends.
- Avoid overlap at the same position and keep to two lines.
- Exclude speech touching muted audio or the surrounding 150 ms and any line marked `[확인 필요]`.

Keep the utterance within audible sound. If `cue` reports `muted` as `true`, omit it. `cue` works while a graphic awaits acceptance. See [caption layout](../.agents/skills/remotion-captions/SKILL.md) and [lettering](#lettering).

### Protection and overlays

A `protection` entry of type `mask` covers the final frame, including captions, with a fixed black rectangle in relative coordinates. Cover the whole sensitive area. An edit-level `mute` removes only that cut's audio. Use `guard mute` for all uses. Editing cannot weaken person protection.

Protection must stay inside the cut. Split a mask across visible intervals if the cut disappears at any point.

Register transparent PNG or alpha MOV (ProRes 4444) from `assets/` like any source. Supply `source`, `in_ms`, `out_ms`, `x`, `y` and `w` in `overlays`. Position uses the top-left corner and width is relative to frame width. Ignore MOV audio and hold its last frame when short. People inside an overlay require `guard scan` and user review. SVG is a layout reference only.

```bash
workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

### Skin and color

> `skin` is **resume only**. Color applies to every contract.

Use `skin` only on an authorized track and interval after `guard exempt --skin`. Comparison Pilots exclude it. Treat facial skin lightly, preserving eyes, brows, mouth, hair and major contours. Overlap, profile views and uncertain tracking fade the effect out over 0.3 seconds. The preview freezes shape and strength per frame. Master reuses those values.

Start color at `none`. Convert HLG and PQ once from source to SDR Rec.709. Global color is separate from skin treatment.

Processing order runs from decode and color conversion through person masks, skin, orientation, framing, zoom, global color, cut and scene composition, registered overlays, drawn graphics, captions and places, then black `mask`. Skin and composition receive masked frames only. Leave partly transparent pixels and alpha unchanged during treatment.

## Graphics

> Definitions, source rules, sizes and job states apply to 1.4. Packets, deliveries, user confirmation and the fresh render for a new packet are **resume only**. See [Drawings, materials and notes](#drawings-materials-and-notes).

Skip graphics when ordinary cuts and captions suffice. Under contracts 1.2 and 1.3 only the `director` session recorded in `run.json` may use them on its own assigned Director packet. Comparison Pilots stop on these fields.

### Lettering

Style captions and place names locally. Put a `type` engine style in top-level `graphics`. Point to it with `style_ref` or omit the reference for default lettering. The following fragment groups related fields for illustration. Keep `captions` inside a cut.

```json
{
  "graphics": [
    { "id": "quiet", "engine": "type", "preset": "aside", "font": "local-ko-01", "motion": "rise-small" }
  ],
  "captions": [
    { "id": "cap01", "text": "어, 불 켜졌다", "audio_cut_id": "Q01-C01", "speech_in_ms": 1200,
      "speech_out_ms": 2100, "in_ms": 1200, "out_ms": 2400, "style_ref": "quiet" }
  ]
}
```

| Field | Values |
| --- | --- |
| `preset` | Required. `plain` for normal caption size, `aside` for smaller lighter text, `place` for wide tracking |
| `font` | `local-ko-01` (Apple SD Gothic Neo). No substitution |
| `motion` | `none`, `rise-small`, `soft` or keys with `at_ms`, `dx` and `dy` (±60), `opacity` (0.6–1), `scale` (0.9–1.1), `ease` |
| Overrides | `font_size` (28–84), `outline` (1–6), `spacing` (−2 to 12), `margin_y` (60–240), `bold`, `color` (`"#FFFFFF"`), `align` (`left`, `center`, `right`) |

Keep text out of the style. Words come from `captions` or a confirmed `place_id` with unchanged timing rules. Missing styles stop assembly without dropping the words.

### New artwork

The Director writes definitions, sources and requests in the assigned edit folder. Multiple requests receive individual replies.

1. Write `gfx/lamp/index.tsx` from an assigned kit example, a delivered template or a blank file. See [accepted source](renderer/README.md#accepted-source).
2. Define the entry in `graphics` without `job_id`.
3. Write `requests/q07.json`. Use the folder name for `rev`, including `"A"` for Pilot A.

```json
{ "request_id": "q07", "action": "gfx", "rev": "r01", "graphic": "lamp" }
```

4. The user exports, transfers, renders and inspects the result. This example assumes export assigned `j07`. Always use the reported ID, which is independent of `q07`.

```bash
workshop gfx export --run jeju --rev r01 --packet director2 --request q07
# Take only private/graphics/j07/bundle to the VM and render.
# Return output.mov and receipt.json to private/graphics/j07/return
workshop gfx accept --run jeju --packet director2 --id j07
workshop gfx status --run jeju --id j07
```

5. After acceptance the Director inserts the returned `job_id`, places the graphic inside a cut's `overlays` and requests a `range`. Use actual delivered `ref` values in `materials`.

```json
{
  "graphics": [
    { "id": "lamp", "engine": "remotion", "entry": "gfx/lamp/index.tsx", "size": [360, 180],
      "frames": 75, "seed": 7, "props": { "blinks": [18, 40] },
      "materials": ["kit-templates-lamp@0123456789ab"], "job_id": "j07" }
  ],
  "overlays": [{ "graphic": "lamp", "in_ms": 1000, "out_ms": 3500, "x": 0.06, "y": 0.12, "w": 0.1875 }]
}
```

| Item | Rules |
| --- | --- |
| `engine` and `entry` | `remotion` with `.tsx` or `hyperframes` with `.html`. One file directly under `gfx/GRAPHIC_ID/` |
| `size` and `frames` | Even dimensions from 16 up to 1920×1080. 1–900 frames at 30 fps |
| `materials` | Up to eight detailed deliveries named by `ID@VERSION`. Reject undelivered items |
| Timing | Round both ends up to frames. 1000–3500 ms maps to 30–105, requiring 75 frames. Only a single-frame drawing holds for the full interval |
| Placement | `x` and `y` locate the top left. `w` is relative to frame width. Stay inside the visible interval |

Never run Director code on the host. Check dimensions, frame count, alpha and silence before re-encoding. Watch against black and white in full. `gfx import` is an alias for `gfx accept`.

Changes to definition (except `job_id` and `note`), source, revision or packet require a new request ID. Repeating identical input on the same request returns status. A new revision needs a fresh request. Identical art in the same packet can reuse an accepted result. A changed packet needs another VM render.

| State | Response |
| --- | --- |
| `ready` | May enter the edit. Film approval and sharing permission remain separate |
| `held` | Await render (`render`) or resolve unavailable inputs (`rights`) |
| `failed` | Revoked or identical to revoked work (`revoked`). Stop using it. In 1.4 also a blocked material (`materials`) or input changed while rendering (`expired`), which needs a new request |
| `unknown` | Record and files disagree (`record`). Inspect before any further action |

All deliveries and materials received by the Director session so far count, even if declared unrelated. A withdrawal can therefore force a redraw. `gfx revoke --run jeju --id j07 --reason REASON` blocks identical drawings and dependent deliveries, revisions and Masters.

## Scene composition

> Applies to 1.4. A simultaneous `split` needs `clock.json` or two cuts from the same source. `guard box` and face permissions are **resume only**.

Use top-level `composites`. The `range`, `pilot`, `preview` and `master` commands process them automatically. Boxes are integer `[x, y, width, height]` on a 1920×1080 canvas. Use edit milliseconds. Each entry needs `id`, `kind`, `in_ms` and `out_ms`.

```json
{
  "composites": [
    { "id": "c1", "kind": "behind_person", "clip": "Q01-C01", "title_id": "t01",
      "in_ms": 1000, "out_ms": 3500, "space": "screen", "box": [100, 120, 560, 120] },
    { "id": "c2", "kind": "split", "clips": ["Q02-C01", "Q02-C02"], "in_ms": 5000, "out_ms": 7000,
      "boxes": [[0, 0, 960, 1080], [960, 0, 960, 1080]], "audio_cut_id": "Q02-C01" }
  ]
}
```

`t01` identifies a `titles` entry for the same interval. `caption_id` similarly identifies a caption. Composited text disappears from its default position.

| Kind | Additional fields | Requirements |
| --- | --- | --- |
| `behind_person` | `clip`, `space`, `box` and one of `title_id`, `caption_id` or `graphic` | `screen` stays fixed. `picture` follows the image. Measure the latter after orientation and framing but before zoom. Stop on changes to orientation or tilt. Up to 30 seconds |
| `follow` | `clip`, `target`, `box`, one of the three above, optional `ease_ms` (0–1000) | Fractional target box in the first frame. Preserve initial offset. Up to 30 seconds |
| `moving_frame` | `clip`, `keys` (`at_ms`, `box`, `ease`), optional `border` (`width` 1–40 and `color`) | First key at zero. 16:9 boxes on black |
| `split` | Two `clips`, two nonoverlapping `boxes`, `audio_cut_id` and optional `simultaneous` | One continuous audio track. The other panel supplies picture only. Center-crop excess |
| `matte_transition` | Ordered `clips` and `graphic` | Exactly match an existing dissolve overlap. Opaque areas of the 16:9 matte reveal the next shot first |

- Cover the entire interval with the specified cuts. Other visible cuts or dissolves stop processing. Never extend short clips or shift dialogue to fit.
- A split defaults to simultaneous. Align within 100 ms including `clock.json` uncertainty. Photos cannot establish simultaneity. Mark different times with `"simultaneous": false` and make the distinction clear.
- `split`, `moving_frame` and `matte_transition` exclude other simultaneous compositions. One `behind_person` and one `follow` may overlap.
- Match caption or title timing exactly. Text must fit the box and stay on screen.
- Match accepted graphic duration to the interval. Only `behind_person` and `follow` allow static graphics here.
- Never use `moving_frame` or `split` over partial `mask` protection because moving the image could expose the subject. Have the user protect the source through `guard box` or omit the optional effect.
- A lost outline or target stops work at the reported time. An outline cannot replace protection.
- For optional effects shorten the interval, use fixed placement or omit. For **required effects**, stop that passage, identify it and the cause and await the user's decision.

Both visible cuts need appropriate picture and face permissions. Keep outlines and tracking in `private/`. Composite details in `timeline.json` expose only ID, type, frames, graphic ID and layer `shown_pts`.

## Catalog

> In 1.4 leave out `--packet`. `browse`, `find` and `give` return entries directly, nothing is delivered and `withdraw` is unavailable. Delivery rules below are **resume only**.

Use `catalog` to choose local materials M01–M07, kit entries, saved templates, skill guidance and reference cards. Put `--run` immediately after `catalog`. The Korean search word in this example means silence.

```bash
workshop catalog --run jeju browse --word place --word quiet
workshop catalog --run jeju browse --word 침묵 --cards
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
workshop catalog --run jeju find --packet director2 --word quiet
```

| Command | Behavior |
| --- | --- |
| `browse` | User lists entries and states. Filter with `--kind` (`material`, `kit`, `kept`, `skill`, `card`), `--engine` and `--detail`. Cards require `--word` and return up to three |
| `give` | User sends a selection. Include `--detail` for editable source and eligibility in `materials` |
| `find` | Search delivered items only. Adds no delivery |
| `withdraw` | Withdraw a delivery with `--delivery C0001 --reason REASON` |
| `draft`, `keep` | User turns artwork from a revision with approval 2 into a template |
| `retire`, `revoke` | Block new use of a version or also block existing revisions and Masters. Irreversible across all local Runs. Read the scope and personally type the exact `ID@VERSION` |

Deliver only to Director packets. Exclude competitors and Audience. `absent` indicates missing private materials or cards. Kit use and original drawings remain available. Catalog deliveries never expand media permission.

See `workshop/kit/templates/` for Remotion `type`, `frame`, `vertical`, `mark`, `time`, `place`, `lamp`, `route`, `split` and `matte` examples and HyperFrames `ripple`. [templates.json](kit/templates.json) describes sizes, lengths, editable values and reasons to skip.

### Keep for another film

By default a drawing stays with its film. After approval 2 the user extracts a `catalog draft`, removes film-specific text and values and approves a version and scope with `catalog keep`. Exclude sources, dialogue, places and tracking. Deliver and render again on the next film. See [materials](../docs/materials.md#keep-a-template).

<a name="pilot과-가린-비교"></a>

## Pilot and blind comparison

> **Resume only, contracts 1.1–1.3.** For a new film see [Pilot to Master](#pilot-to-master).

In Protected with a named Director, [assign](#grant-release-and-deliver) only `pilot/A`, deliver the inputs and run `workshop pilot --run jeju --candidate A --packet director1`. After approval 1 [renew access](#renew-access-after-approval-1) for the same session.

For a comparison, leave `director` blank. Use the same event for two 60–90 second Pilots, equally shortened for brief material. Exclude graphics, custom lettering, composition, skin treatment and catalog access.

Give each candidate only the neutral Brief, matching released event, common `directing.md`, relevant command guidance and assigned folder. Match sources, intervals, masks and orientation. Hold both if either cannot receive the same material.

Treat both `edit.json` files as untrusted. The Coordinator keeps them unmodified in `pilot/A/` and `pilot/B/` and checks sources, picture, sound, photos, words, places and overlays against the assigned scope. Before selection `pilot`, `range` and `cue` require the assigned packet. Workshop enforces [delivery limits](#editing-within-delivered-limits) before and after selection.

Fully masked inputs keep even the protagonists masked in both Pilots. Compare them that way. For self-viewing release and deliver products under `--kind pilot` and `--kind range`. Neither candidate can open the private preview directly.

Personal uses [slot binding and sharing](#personal). The Protected outline below omits the separate [grants and deliveries](#grant-release-and-deliver). Complete them after creating the candidate packets and before requesting excerpts. Use actual product IDs.

```bash
workshop guard packet --run jeju --name cand1 --role candidate --model "Astra 6.3 xhigh" \
  --session SESSION_A --purpose "Pilot comparison" --output pilot/A --boundary "ACTUAL_CANDIDATE_ISOLATION"
workshop guard packet --run jeju --name cand2 --role candidate --model "Opus 5.6 xhigh" \
  --session SESSION_B --purpose "Pilot comparison" --output pilot/B --boundary "ACTUAL_CANDIDATE_ISOLATION"
workshop range --run jeju --candidate A --packet cand1 --from-ms 0 --to-ms 12000
workshop pilot --run jeju --candidate A --packet cand1
workshop pilot --run jeju --candidate B --packet cand2
workshop neutral --run jeju --packet blind1 A B
workshop play --run jeju --product P0031
```

`neutral` takes only Pilots made in different sessions using their own packets. It returns product IDs for shuffled, metadata-stripped `pilot-a.mp4` and `pilot-b.mp4` under `private/neutral/PACKET/`. The user watches with `play`. Only the Coordinator holds `receipts/neutral-map-PACKET.json` before selection.

Audience receives the first safe full `preview.mp4` and a short viewer description. Its hash must match the user's file. In Personal, candidates and Audience use separate sessions without guaranteed blind review. Hold Review if the Audience lacks permission for any face or sound in that file.

## Approval and output

> **Resume only, contracts 1.1–1.3.** In 1.4 `task` and `master` write approvals and attempts, so never add them by hand. The output format at the end of this section is the same.

Inspect an excerpt with `range` before making the full `preview`.

```bash
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000 --full
workshop preview --run jeju --rev r01 --packet director2
```

Use either `--rev` or `--candidate` for a range and both `--from-ms` and `--to-ms` in edit time. This excerpt fits the 10.5-second example above. An end past the edit is clipped. If the start is outside the edit or the interval contains no frames, `편집 안에 있는 구간이 아닙니다.` means you need a nonempty range inside the edit. `--full` renders at 1080p. `--play` plays directly in the user's terminal. `preview` requires `--rev` and always renders the whole film. Both return product IDs. Release and deliver before model viewing.

Each `preview` or `pilot` freezes edit and decisions together in a single directory under `private/renders/revisions/r01/` or `private/renders/pilot/A/`. A colliding output filename in the edit folder stops work. Use a new number to render another revision.

| File | Contents |
| --- | --- |
| `preview.mp4` | 1280×720 viewing copy |
| `edit.snapshot.json` | Exact edit rendered |
| `timeline.json` | Placements, visible layers and audio locations |
| `frames.jsonl` | Actual source frames and framing per output frame. Local only |
| `frozen/` | Tracking, orientation, clocks, places, protection, skin regions, packet scope (`limits.json`), source and accepted art (`graphics/`), composition (`scene/`), fonts (`fonts/`), layout and styles (`graphics.json`). Personal includes batch decision IDs and source ranges. Excludes location coordinates and recipient records. Local only |
| `binding.json` | Hashes, source versions, protection state, releases, packet, displayed places, output conditions, tool versions and binary hashes |

Models must never open these private files. Only `preview.mp4` and `timeline.json` are registered for possible release and delivery. For approval 2, the user reads `rev`, `product`, `binding_sha256` and `preview_sha256` in the local `preview` JSON. Identify the product you watched, then supply the revision and those two exact hashes to the Coordinator with your approval. Keep the private files and full log local. If the association is unclear or the values cannot be shared under the boundary, pause approval. The Coordinator never opens `private/` to recover them.

The user watches and listens in full with `workshop play --run jeju --product PRODUCT_ID`. After approval the Coordinator adds the approval entry to `run.json` and adds the attempt immediately before output. Preserve earlier entries. These are illustrative fragments.

```json
{
  "approvals": [
    { "approval": 2, "rev": "r01", "binding_sha256": "REPORTED_VALUE", "preview_sha256": "REPORTED_VALUE",
      "text": "VERBATIM_USER_APPROVAL", "at": "2026-01-10T14:20:00+09:00" }
  ],
  "attempts": [
    { "rev": "r01", "attempt": "a01", "status": "running", "path": "output/film-flow/jeju/r01/a01" }
  ]
}
```

```bash
workshop master --run jeju --rev r01 --attempt a01
workshop play --run jeju --product P0052
```

### What to record at each decision

Follow the selected Film Flow skill’s `references/handoff.md`. Keep the user's exact words and time for every decision. The table describes the information required. Only approval 2 has the Workshop hash fields shown above.

| Decision | Identify in `run.json` |
| --- | --- |
| 1 | Chosen Pilot, direction and selected Director. Use the neutral Pilot label until the choice is made |
| 2 | Revision, binding hash, preview hash and agreed output conditions |
| 3 | Run, revision, attempt, exact path ending in `master.mp4` and explicit confirmation that the user watched and heard that entire file |

For each attempt record `running` before output. Update the same entry to `succeeded` or `failed` with a reason on failure. If the outcome is `unknown`, stop and reconcile it before another attempt. Preserve all earlier approvals and attempts.

- Use the attempt folder without a trailing slash as `path`. Allow only one `running` attempt in the Run.
- At start and immediately before finalization, `master` rereads originals, edit, frozen files, frame table, tools, approval 2, attempt, current revocations, holds, deliveries and packet. A discrepancy prevents finalization.
- Reuse graphic output, outlines and targets. Revisit graphic dependencies, material and kit revocations, Director identity and the current mode’s consent record. Never execute graphic code again.
- Render from frozen records under `private/renders/`. Read the current `edit.json` only to detect changes since approval.
- Withdrawal during encoding may let encoding finish but blocks issuance. Finalization and registration share a lock. Later withdrawal blocks sharing and reuse. Never reuse a failed attempt directory.
- Stricter protection, changed tracks or orientation in used intervals, or changed displayed places require a fresh revision and approval 2.
- Preserve `cache/filmvision/` between approval 2 and Master. Rebuilding may change the executable hash.
- **Record approval 3 only when the user confirms watching and hearing this exact `master.mp4` in full.** A preview, another attempt or an excerpt is insufficient.
- The Coordinator records completion or failure and its reason. `master` leaves `run.json` untouched. After addressing the cause and confirming the previous writer stopped, retry unchanged inputs once with a new attempt ID. Ask before further retries.

Delivery is 1920×1080, 30 fps, H.264 8-bit SDR Rec.709 with AAC at 48 kHz. Omit original metadata and chapters.

## When work stops

Operational errors begin with `중단:` and exit with code 1. Invalid commands or options return 2. Errors name incorrect options without echoing values. Keep paths, original filenames, coordinates and protected speech private.

For a new film check [When 1.4 stops](#when-14-stops) first. Below, advice that names `guard`, `personal`, packets, releases, boundary records or a user terminal is **resume only**.

Manual packet and release commands below cover Protected. In Personal use [slot approval, binding and sharing](#personal). The first column retains actual Korean diagnostic fragments so you can match the terminal. Any advice to replace or omit an effect applies only to optional effects. Stop and ask the user about required effects.

| Message fragment | Meaning and next action |
| --- | --- |
| 제작 모드가 없거나 다릅니다, 이미 시작했거나 기존 기록이 있습니다 | Stop and locate the original Run, mode and owner. Never replace records or repeat startup |
| 열린 턴이 없습니다, Coordinator 설정이 다릅니다 | Follow [Session check](#session-check). Verify the actual chat and model before Run creation |
| 이미 쓴 슬롯입니다, 허락되지 않았거나 철회한 슬롯입니다 | Check `guard status`. Obtain approval for a new scope with a new [Personal](#personal) slot |
| 확인 중 원본, 목록 또는 분석이 변경됐습니다 | Review the changed list before any delivery |
| 출력 폴더 하나만 적습니다, 이미 맡고 있는 출력 폴더, director 역할로만 맡깁니다 | Use one output folder or continue on the current packet. Never change the Director to bypass assignment restrictions |
| 계약 값이 없거나 다릅니다, 계약 표시가 run.json과 다릅니다, 기록이 섞인 Run | The starting contract differs. Have the owner inspect it without editing the version or seal |
| 실작 허용 기록이 없습니다, allowed가 아닙니다, 이 역할, 모델, 세션이 없습니다 | The user must confirm actual isolation and write the [boundary record](../docs/workspace.md#boundary-record). Stop if uncertain |
| owner에, owner와 다릅니다, 이 Run을 시작한 세션과 다릅니다, coordinator를 정확히 한 줄 | Owner, Coordinator and sealed session must agree. Locate the actual owner. Limited protective and status operations remain available after opening |
| 사용자가 정한 감독의 세션만 쓸 수 있습니다 | The recorded Director must match the packet's session. Remove graphics from comparison Pilots |
| job_id가 없습니다, 아직 들여오지 않은 그래픽입니다 | Request and accept the job before inserting its ID |
| 이미 쓴 요청 번호입니다, 소스가 바뀌었습니다, 정의가 바뀌었습니다 | Use a fresh request ID for changed input |
| 거둔 그래픽과 같은 그림입니다 | Do not rename revoked work. Omit it or create genuinely different permitted artwork |
| 쓸 수 없는 재료 참조, 더 쓸 수 없는 제작 키트 | Check detailed delivery, revocation and retirement. Obtain eligible material or draw anew |
| receipt.json이 이 묶음의 결과가 아닙니다, 약속한 형식이 아니어서 | Wrong or changed return files. Render the same bundle again in a clean VM |
| 두 칸의 공통 시각을 확인할 수 없습니다 | Align clocks or mark truly separate moments with `simultaneous` set to `false` |
| 윤곽을 놓쳤습니다, 대상을 놓쳤습니다, 배치가 화면 밖으로 나갑니다 | Shorten the interval, fix the placement or omit the effect |
| 직접 그린 그림이 보이는 결과물입니다 | The user must watch with `play` then personally run `guard release` or the identical `personal share` in Personal |
| 다른 Workshop 작업이 이 Run에 쓰고 있습니다 | Wait for the other writer |
| 먼저 guard scan으로 | Run `guard scan` on the missing source |
| 보류 상태입니다 | Review and clear locally or choose another interval |
| 방향이 확정되지 않았습니다, 남은 원본은 | Publish `orientation.json` |
| 허락 범위를 벗어납니다, 허락한 원본이 아닙니다 | Narrow the interval or obtain fresh user permission |
| 받는 사람을 정하지 않았거나 거둔 packet | Have the user bind a fresh packet name |
| 거둔 해제입니다 | Issue a new release for a valid product. Otherwise remake it |
| 바뀌어 다시 만들어야 합니다 | Tracking, protection, orientation or place changed. Regenerate or start a new revision |
| 이 packet으로 받은 범위를 벗어난, 폴더를 맡지 않았습니다 | Stop without rewriting a candidate's edit or widening access. For a genuine need obtain permission and deliver the relevant proxy or view |
| 폴더를 맡은 packet이 여럿입니다 | Select the actual authoring packet with `--packet` |
| 폴더를 맡은 packet을 거뒀습니다, 폴더를 맡은 packet이 없습니다 | The user must assign with `guard packet --output` and redeliver before rebuilding |
| 이 결과물을 만든 packet을 거뒀습니다, 근거가 된 해제를 더 쓸 수 없습니다 | The prior basis is gone. Use valid copies for a new revision and repeat the appropriate approval |
| 피부 보정을 허락하지 않았거나 | The user may authorize `guard exempt --skin` and redeliver the visible face. Otherwise omit the effect |
| 로컬 원본 기록이 없습니다, 로컬 원본 기록과 다릅니다 | The owner restores `private/paths.json`. Leave `sources.json` intact |
| 고른 원본 프레임과 달라, 원본 시각이 작업 기록과 | Decode timing differed. The result was discarded. Inspect the source via `list` and retry once |
| 빌드한 것과 다릅니다 | FilmVision binary changed. Rebuild its cache. Frozen edits need new revisions |
| 약속한 화면 수를 쓰지 못해, 약속한 길이까지 쓰지 못해 | Incomplete FFmpeg output was discarded. Check space and retry once |
| 이미 결과를 만든 판입니다 | Preserve the previous result and use a new number |
| 편집 폴더에 결과와 같은 이름의 파일이 | Investigate the conflicting file. Never adopt it as output. Use a new number |
| 동결한 값과 다른 것이 있습니다, 동결한 글꼴, 동결한 장면 합성이 | Edit, original, font, system, tool or composition changed. Return to a new revision and approval 2 |
| 원본 내용이 등록한 버전과 다릅니다 | Restore the exact file or register a new version |
| FilmVision을 빌드하지 못했습니다 | Check Swift and macOS. Never continue without protection |
| 실행 실패 | Resolve the reported tool failure and retry once |
| 사용자가 자신의 터미널에서 | Pass this action to the user's own terminal |

Even when a command reports success, a human judges picture and sound.

## Earlier contracts

Resume only with the original Film Flow version and owner. Never edit version fields to enable new features. For those, [start a new v1.4.1 Run](#start-a-film), with `--restart` to remake the same film. No new Run can be created under these contracts. Contracts 1.0–1.2 omit `mode` and all Personal records.

### v1.3.0

Keep skill `1.3.0`, workflow `v7`, contract `1.3`, engine `5` and the recorded `mode`. Use `"1.3"` for the edit contract. Follow the parts marked **Resume only** for permissions, approvals and output.

### v1.2.0

Keep skill `1.2.0`, workflow `v7`, contract `1.2` and engine `5`. Retain enforced isolation, the user’s boundary record and the existing packet procedure. Keep `"1.2"` in both `boundary.json`’s `workshop_contract` and `edit.json`’s `contract`.

### v1.1.0

Use `skill_version` `1.1.0`, `workflow` `v7`, `workshop_contract` `1.1` and `engine` `4`. Protection, release, approval and delivery otherwise follow this reference.

- Use `"1.1"` for the edit contract.
- Omit `gfx`, `catalog`, `graphics`, `composites`, graphic overlays and caption or place `id` and `style_ref`. Registered transparent PNG and MOV remain available.
- Never add `boundary.json` or `contract.json`. Their presence signals mixed contracts and stops work. Enforce isolation nonetheless.

### v1.0.0

Only for `skill_version` `1.0.0` without new contract fields or `private/`. Retain engine `"3"` behavior. Mixed records stop work. This version lacks tracked person masking. Never use it for a new project needing protection.

| Item | Legacy behavior |
| --- | --- |
| Commands | `ingest`, `list`, `proxy`, `view`, `pts`, `transcribe`, `pilot`, `preview`, `range`, `neutral`, `master`. An ingest path is required. No new options, including `--faces hidden` |
| Output | Project paths. Cache under `cache/RUN_ID/`. Preview and frozen data inside `pilot/CANDIDATE/` and `revisions/r01/` |
| Registration | Hold conflicting rotation. Record oriented dimensions and relative original path in `sources.json` |
| `edit.json` | No `contract`. Default output 1920×1080 at `30000/1001`. Legacy `music` field available. No `speed`, `cadence`, `zoom`, `skin`, `titles` or caption speech fields |
| `neutral` | Two files in `packets/PACKET/` |
| Approval 2 | `approval`, `rev`, `engine`, `edit_sha256`, `preview_sha256`, complete returned `sources` object, `text`, `at` |
| Attempt | `rev`, `attempt`, `status`, `edit_sha256`, `path` |

## External boundaries

Workshop runs offline. Reject URLs, playlists, symbolic links and paths outside permitted folders. It never uploads or publishes. In 1.4 the user's request covers the footage they named and the roles in the [task table](#tasks), within any recorded `limits`. Extra charges and publication need a separate decision. Under contracts 1.1–1.3, local work permission covers no transfers. Approve each material and model combination separately, and Workshop places approved copies in local packets only.

## Limits

- Vision can miss reflections, backs, distant faces and crowds. In 1.4 watch every requested blur in the final framing. Under contracts 1.1–1.3 keep footage held until reviewed or approved under Personal. Crossings and tracking gaps can split IDs and require repeated decisions.
- Terminal prompts cannot distinguish humans from models. In Protected the runtime must enforce the isolation described in `guard packet`.
- Skin treatment covers faces only. Supply your own place data and confirm its usage terms.
- Accepted inputs are MOV, MP4, M4V, M4A, MKV, WebM, WAV, FLAC, JPEG and PNG. Convert MP3 to WAV and HEIC to JPEG before registration. Conversion can lose location metadata.
- Use the first video and audio streams only. Reject nonsquare pixels. Any error line from ffmpeg or ffprobe invalidates output, including on partly damaged sources.
- Long edits can leave more than 1 GB of PCM per hour in `private/cache/`. Clearing it also removes observation copies and excerpts, requiring regeneration.
- Losing one delivery may block unrelated results. Fine-scan large sources above 1920 on the long edge before first release. FFmpeg's final frame counts and durations cover length only. Inspect content personally.
- The CLI, VM rendering and scene composition remain unconfirmed on a real film with this version. The updated FilmVision completed a Swift release build on a Mac but has no demonstrated runtime or quality. Timing, tracking and Core Image orientation remain uncertain. Inspect circle placement on the first real source with `guard review --veiled`.
- Watch excerpts for transparent edge color, Korean fonts, hair and hand outlines and tracking in crowds. Early code checks cannot isolate graphics or identify embedded words and likenesses. The VM and human review are essential. Receipts are unsigned.
- No separate 9:16 delivery, stabilization, external LUTs, target LUFS normalization, object occlusion or background restoration.
