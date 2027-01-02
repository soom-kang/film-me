# Workshop CLI and edit contract

**Local 1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use contract `1.10` in edit.json. Apply [1.10 discovery](COVERAGE.md#review-first) before 1.6 rules.

**English** · [한국어](README.ko.md) · [Film Me](../README.md) · [Explore the guides](../docs/README.md) · 1.10.0

## Pilots and the first full preview in 1.10

Record an explicit per-film instruction under [mask start](FACES.md#preview-first). Optional `action=brief` field `husband_blur_from` accepts `pilot` (default), `micro` or `balanced`. Follow the assignment’s `effective_face_roles` and `snapshot_command`. Source and transfer permissions stay unchanged. See [correction and screening records](BALANCED.md#preview-first) for `repair`, `feedback` and `first_preview`. Resume existing films under their original rules.

Use this reference for Workshop commands, task fields, `edit.json`, returned values and recovery. The Coordinator and assigned workers run the commands. The user requests and approves the film in chat.

## Direction presets

New scene-enabled films report `scene_switching` in full status, Brief responses and Director assignments. Preserve earlier behavior when absent. Put `Switching: auto` (default) or `Switching: fixed` (whole-film lock) directly below the Preset line. Omission retains the prior mode. Duplicate or invalid Switching headers return invalid_scene_switching. Write scopes and exceptions below both headers and dispatch only permitted details.

Film Flow Directors use authorized evidence. Time, individual event, event type, scene and film locks apply in descending order. A preference cannot release a lock. When unlocked, resolve serious emotion (Natural), actual reversal (Variety), independent banter (Entertainment), scene preference, information including factual questions (Balanced), scenery (Cinematic), routine (Natural), then film fallback. Re-evaluate remaining scopes on exit. Record source, event, 25 fps interval, reason, switch and return in story.md. Hold delivery when a user instruction cannot be remapped after revision.

For new local films write `Preset: Entertainment` as the first line of brief.md and action=brief direction_notes. Choose exactly Cinematic (space and gaze), Natural (movement and eye contact), Balanced (information and emotion), Entertainment (dialogue and reactions) or Variety (reversal and callback). No initial header defaults to Entertainment. Later notes without a header keep the prior preset. Omit notes to keep them intact. Replacement text replaces the body, so repeat scene exceptions with source and start/end actions. A header alone clears the body. Stay within 8000 characters including header. Correct duplicate or invalid headers on invalid_direction_preset. Use a fresh Brief revision and renew affected assignments on change.

Forward the Director assignment's direction_cue with the matching Film Flow treatment row. Both Pilots open boldly and sustain treatment through the turn and aftermath. Compare both private renders before `neutral`. Repair sparse or indistinguishable edits via eligible `retry_of` and recheck. After anonymization recheck both copies and hold delivery on defects without reassigning that pair. Record timed speech, camera, reaction and sound observations in owner notes. Submit only note IDs in pace_ref, reaction_ref, type_camera_ref and the full preview's pilot_match_ref in direction_reviews. The chosen flow determines the base Director. Change only requested elements and compare similar full-film moments to the Pilot. Existing films keep their original rules.

## Shared v8 commands · 1.5 baseline

For the project-local Gemini Scout tool and the owner's handoff see [audio responses](COVERAGE.md#scout-audio). Connection and issuance alone do not count as listening.

For 1.5 only use the paired Film Flow and Film Me `1.5.7` in an authorized workspace with workflow `v8`, Workshop contract `1.5`, engine `7` and a verified Orca `gpt-6.3-astra xhigh` Coordinator. No `mode`. For an existing film, retain its original versions, owner, sessions and workspace.

In 1.6 both origins use `session --inherit` and new `start` to match the open chat, Codex thread, session file and workspace through local Orca. This requires the standard Orca CLI installation and an enabled conversation index. Hold if the current thread is missing from the 100 newest project results for `film-flow` or if the binding is ambiguous. Message text cannot establish model settings or permissions. The legacy 1.5.7 search limit remains 20.

These chapters of the Workshop contract define the v8 commands and fields. They take precedence over older examples.

- [Start, tasks, profiles, confirmations, extracts and approvals](BALANCED.md) · Only the owner starts a new film with `.venv/bin/python -m workshop start --workflow v8 --run RUN_ID input/PATH`.
- [Source evidence, observation and coverage](COVERAGE.md) · Every allowed item counts, including unreadable files.
- [Edit timing, titles, captions, local effects and sound](EFFECTS.md) · Set `contract` to `"1.10"` for new films (keep `"1.5"` for 1.5 Runs), `output` to `{"width":1920,"height":1080,"fps":"25/1"}` and `music` to `[]`. Retain the common cut and PTS fields below.
- [Face presence, tracking and mask review](FACES.md) · Use the assignment's profile. Use [the offline renderer](renderer/README.md) for new artwork in a full edit.

For v8 use the [kinetic type and fixed pin rules](EFFECTS.md#kinetic-type). Location-only examples below serve earlier contracts. Bind only speech to `captions[]`. Animate the title, subtitle and headings through `style_ref` in `titles[]`. Use `pin:true` for the verified public name and address after the arrival heading clears. [Inspect the edit and the actual file](../docs/delivery.md#story-checks) for the current revision. From 1.5.6, both Pilots support [bottom reflections and reactions](EFFECTS.md#cut-accents) in `diary[]` and `reactions[]` on main picture cuts. Use `kick` and `bounce` only in `captions[].motion`.

For v8 first passes use [`survey` or `observe --overview`](COVERAGE.md). Apply [`confirm_faces` and `reuse_faces`](FACES.md) only to individually reviewed ranges. The owner reads [`task --budget` and `task --metrics`](BALANCED.md) for elapsed time and reported usage.

- `survey --run ID --task TASK (--assigned | --sources ALIAS ... | --edit --from-ms START --to-ms END) [--fps N] [--sound [--no-picture] [--transcribe]] [--seen ID ...] [--changes] [--compact [--compare]] [--cursor TOKEN --offset N]`
- `coverage --run ID [--compact]`
- `task --run ID --analysis BASIS [--pending [--compact]] [--cuts CUT ...]`
- `task --run ID --budget`
- `task --run ID --metrics [--compact]`

Since 1.5.5 the selected balanced Director can [compare repeated material](COVERAGE.md) with `survey --compact --compare`. Use [`limits.narrow_task`](BALANCED.md#sound-tails) only for user-approved sound tail exclusions during the initial survey. `coverage --compact` reports progress. Run full `coverage` before handoff and inspect the actual output. On an earlier installation use only its documented commands.

Use `--seen` and `--changes` only on the selected balanced Director's source picture requests, including `observe --source` with `--overview`. See [coverage](COVERAGE.md) for paging, references and edit sampling, and [handoff](BALANCED.md) for `result.handoff`, `usage.cache_write`, recovery and `shown.value.delivered_at`.

**Development policy** · Do not create validation or test code, including one-off commands. Preserve source and permission protections during real production. Report errors and unseen or unheard intervals. See the [project rules](../AGENTS.md).

### Where palette 3 applies

Films started with Film Flow and Film Me 1.5.7 use palette 3. Version 1.5.6 retains palette 2. Keep the recorded declaration and original Brief for each existing film. Do not send a new field, action or preset to an earlier Run. The [scope and policy](BALANCED.md#story-scope) apply only when the sealed version supports them.

In 1.5.7 use the [pin and accent fields](EFFECTS.md#story-lettering), [required handoff](BALANCED.md#story-handoff) and [file checks](BALANCED.md#story-output) together. The `story_count` result counts review targets. It does not measure completed checks or quality.

### Reading the v7 reference

The diagram and production examples below describe the original releases. Contract 1.4 keeps its 30 fps timeline, single render per edit and original face fields. Do not use its start, assignment, approval or retry examples for v8.

![Choose the Workshop command for assigning, observing, editing or rendering a film under 1.4.](../docs/figures/engine.svg)

[Full size](../docs/figures/engine.svg) · [HTML source](../docs/figures/engine.html)

## How to read this contract

For 1.4 see [Prerequisites](#prerequisites) and [Version 1.4](#version-14). Resume 1.4.0 and 1.4.1 on their recorded Skill and seal. Follow [earlier contracts](#earlier-contracts) only for 1.0–1.3.

- **Assign and inspect** · [Tasks](#tasks) · [Observe](#observe) · [1.4 edit example](#edit-file-for-14) · [Face blur](#face-blur)
- **Build a cut** · [Time](#time) · [Fields](#editjson) · [Captions](#captions) · [Masks and mutes](#protection-and-overlays) · [Graphics](#graphics) · [Scene composition](#scene-composition) · [Catalog](#catalog)
- **Finish or recover** · [Pilot to Master](#pilot-to-master) · [When 1.4 stops](#when-14-stops) · [Error messages](#when-work-stops)

## Prerequisites

> **Scope:** Tool and model requirements apply to contract 1.4 as well as resumed contracts 1.0–1.3 (existing 1.4.0 Runs resume with their recorded Skill). The directory tree below illustrates contract 1.3.

- Apple Silicon macOS and Python 3.12.x. Run `.venv/bin/python -m workshop` from the repository root following the getting-started setup instructions.
- `ffmpeg-full` and `ffplay` built with `libass`, `zimg`, and `libx264`.
- Swift tools. On the first tracking run, Workshop builds `workshop/vision/` locally into `cache/filmvision/` without network access or external packages. Any mismatch against the saved FilmVision binary hash blocks execution.
- For speech transcription, `mlx_whisper` and a pre-staged `mlx-community/whisper-large-v3-mlx` model.
- For place lookup, a user-provided `private/gazetteer.tsv`.
- An offline render VM solely when generating new drawn graphics, since contract 1.4 also forbids running new graphic code on the host. Text styles and local scene composition run independently of the VM.

Install the locked dependencies according to the Python setup instructions in the getting-started guide. Execute `uv sync --offline --frozen` at the project root to build `.venv`. Running `.venv/bin/python -m workshop --help` verifies only that the CLI is reachable. Transcription reads from the Workshop account's [Hugging Face Hub cache](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache), normally `~/.cache/huggingface/hub` unless configured otherwise, with `HF_HUB_OFFLINE=1` active. Any model cache failure halts transcription.

Workshop never performs downloads. Any missing tool or model stops the affected operation.

The tree below illustrates a contract 1.3 Run. In contract 1.4, `start` and `task` maintain `run.json`, request files reside under `tasks/`, and `personal.json`, `boundary.json`, `paths.json`, `guard.json`, and delivered copies do not exist.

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

Only one command may modify a given Run's records at any time, and a separate lock serializes Master renders. When resuming earlier contracts (1.1–1.3), `guard revoke` remains usable while a render runs. Caches are isolated per Run and grant no permission.

## Version 1.4

Earlier procedures for `mode`, grants, releases, packets, compulsory facial clearance and actual playback checks apply only when resuming the applicable older contract. Never execute new graphics code on the host, under any contract. If a Run originated on `v1.4.0`, continue using its original Film Flow Skill and preserve its recorded version. Workshop supports both `1.4.0` and `1.4.1` under contract `1.4` and verifies the original contract seal whenever a Run resumes.

Never give the user CLI commands, internal IDs, or JSON files. Films created by Skill `1.4.1` use workflow `v7`, contract `1.4` and engine `6`. Contract `1.4` removes `mode`, packets, grants, releases, boundary records, typed confirmations, mandatory facial clearance, actual playback requirements, and execution of new graphic code on the host.

Throughout this reference, `workshop` abbreviates `.venv/bin/python -m workshop` invoked from the project root. Only the chat that started the film may invoke `start`, `task`, `note`, and `master`. Assigned workers may run the viewing and rendering commands.

### Start a film

```bash
workshop start --run jeju input/jeju                  # new film from the footage the user named
workshop start --run jeju                             # reconnect, sends nothing again
workshop start --run jeju input/jeju/day3             # add footage or pick up a changed file
workshop start --run jeju2 --restart jeju             # make the same film again from the same footage
workshop start --run jeju2 --restart jeju input/jeju  # same, naming the footage
```

- Starting a new Run requires the live Orca main chat to be configured as `gpt-6.3-astra xhigh`. `start` verifies this condition directly and generates both `run.json` and the contract seal. Do not author or modify either file manually.
- Prior to invoking `start`, the Run directory may hold `brief.md` and nothing else. Create `tasks/` only after `start` completes.
- Pass file or directory paths located inside `input/` or the current Run's `assets/`, written relative to the project root. Workshop does not follow links.
- `--restart` requires a fresh Run ID and copies `brief.md` alone. You may leave out footage paths only when restarting from a contract `1.4` Run. The command halts if the earlier film still has an unfinished or unknown request or output.

The command response returns the current Run state along with these fields.

| Field | Use |
| --- | --- |
| `resumed` | Evaluates to `true` when reconnecting to an existing film |
| `inputs.sources` | Reports `id`, `version`, `path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, and `turn_clear`. Workshop generates IDs such as `S001` and versions such as `v1` automatically |
| `inputs.changed` | Lists modified files, which keep their original ID while advancing to `v2`. Prior versions can no longer be opened |
| `inputs.ask` | Lists paths requiring user clarification. Ask the user solely about these paths |
| `inputs.excluded` | Lists unsupported or corrupted files. Share only the excluded count with the user |
| `inputs.available` | When `0`, ask the user to supply different footage |
| `notice` | Emitted a single time. Include it in the first chat reply to inform the user that video frames and audio may be sent to model providers |

Change detection inspects each file's disk location, byte size, and modification time. Replacing a file while keeping all three attributes identical will not be detected. Conversely, a system reboot or remounted volume can make an untouched file register as modified.

### Tasks

Save a single JSON object per file under `work/film-flow/jeju/tasks/` and submit that path to `task`. Calling `task` without `--file` rescans for modified sources and reports the current state.

```bash
workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a.json
workshop task --run jeju
```

**Assign.** Dispatch the task in Orca a single time, and only when the response contains `"send": true`. A `false` value indicates that an identical request is already registered.

```json
{"action": "assign", "id": "dir-a", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "pilot/A", "instructions": "Cut a 75-second Pilot of the harbour arrival.",
 "sources": [{"source": "S001", "picture": [[0, 42000]], "sound": "all"},
             {"source": "S002", "picture": "all"}]}
```

| Field | Rule |
| --- | --- |
| `id` | Assign a fresh ID whenever the work changes |
| `role`, `model` | Permitted pairs are `director` (`gpt-6.3-astra xhigh` or `claude-opus-5-6 xhigh`), `scout` (`gemini-helium medium`), `close_look` (`gemini-4-neon high`), `audience` (`gpt-6.3-astra high` or `claude-opus-5-6 high`, never matching the Director's model), and `advisor` (`gpt-6.2-sol medium`) |
| `output` | Directors target `pilot/A` or `revisions/r01`. Other roles target `packets/NAME`, defaulting to `packets/ID` |
| `sources` | One entry per source specifying `picture`, `sound`, or both as `[[start_ms, end_ms]]` in source milliseconds or `"all"`. `version` is optional |
| `base`, `cuts` | Reference edit to build upon and the cut IDs eligible for editing. `base` cannot equal `output`. Include `sources`, `base`, or both |
| `session`, `dispatch` | May be omitted on assignment. Record both via `update` after Orca returns them, after which they cannot change |
| `user_request` | Exact wording from the user. Mandatory for any model outside the table above, a replacement Director, or a third Pilot |

Revision tasks may be assigned only after the user selects a direction, and they route automatically to the chosen Director's session. Close that Director's previous request first because an open request holds onto its output folder, session, and cuts.

**Update, finish or cancel.** Record `unknown` whenever Orca cannot verify a task's status, and do not reassign that work until its state is resolved. Submit a cancellation only after Orca verifies that execution has stopped.

```json
{"action": "update", "id": "dir-a", "session": "SESSION_ID", "dispatch": "DISPATCH_ID", "state": "running"}
```

```json
{"action": "result", "id": "dir-a", "state": "completed", "outputs": ["edit.json"]}
```

```json
{"action": "cancel", "id": "dir-a", "reason": "Stopped in Orca at the user's request"}
```

`update` accepts `assigned`, `running`, or `unknown`. `result` accepts `completed` or `failed`, and `outputs` names files located inside the assigned output directory. Any request flagged `expired` closes with `"adopted": false`. Exclude any late output from it and issue the task again under a fresh ID.

**Optional audio input.** Specify `audio_tool` solely when the Coordinator has verified an authorized tool capable of sending sound to that particular session, passing it in an `update` with the real `session`. Omit the field in every other case. Supply only the tool identifier, never a shell command, filesystem path, or credential.

```json
{"action": "update", "id": "edit-r01", "session": "SESSION_ID", "state": "running", "audio_tool": "TOOL_ID"}
```

Passing `"audio_tool": null` removes the recorded route, and setting `"state": "unknown"` clears it as well. Clear the route whenever the tool ceases to be available. Workshop never discovers, invokes, or tests the tool. Possessing a tool name and a WAV file does not by itself prove that the model received audio.

**Limits.** Capture exclusions requested by the user. Every submission overwrites the entire active limit set. Halt each request listed under `stop_and_cancel`, then record its cancellation.

```json
{"action": "limits", "sources": [{"source": "S003", "ranges": [[0, 5000]]}], "models": [], "external": true}
```

Setting `"external": false` blocks every transfer to external models. Omitting `ranges` excludes the entire source.

**Decide.** Record a decision solely after the user expresses it in chat, using their exact words. When a reply is ambiguous, ask one follow-up question.

```json
{"action": "decide", "decision": "direction", "output": "pilot/A", "text": "THE USER'S EXACT WORDS"}
```

| `decision` | `output` | Needs |
| --- | --- | --- |
| `direction` | `pilot/A` | An adopted Director `result` and the Pilot rendered from it |
| `preview` | `revisions/r01` | An adopted `result`, the complete `preview` rendered from it, and an active direction decision |
| `final` | `r01/a01` | A completed Master that the user has watched |

### Open the footage

These commands inspect footage directly in a **contract 1.4** Run (use `observe` below inside assigned worker sessions).

```bash
workshop list --run jeju
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 10000 --to-ms 18000
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 10000
```

`proxy`, `view`, and `transcribe` output paths relative to the project root. Both `proxy` and `view` also report the offset to add to file timestamps to compute [source time](#time), whereas transcripts already report source time. Running `view --play` opens the clip locally on this machine, though contract `1.4` imposes no mandatory playback requirement. Generated copies preserve the original video and audio oriented upright according to the file's rotation metadata.

### Observe

For **contract 1.4** inspection inside an assigned session, always call `observe`. Full proxies and full transcripts can contain footage outside the task boundary, so never invoke another command to bypass an assignment limit. Workshop validates Orca's active session ID against the recorded task, though the shared workspace does not enforce worker isolation. Each command below executes inside its own session and assumes the target covers the requested span.

```bash
workshop observe --run jeju --source S001 --from-ms 0 --to-ms 20000
workshop observe --run jeju --task dir-a --source S001 --from-ms 1000 --to-ms 5000 --fps 6 --sound --transcribe
workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 2000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

Specify exactly one target per call. Bounds are integer milliseconds, inclusive of the start and exclusive of the end. Cover longer spans with contiguous calls, keeping every single call to 30 seconds or less. Picture sampling defaults to 1 fps. Pick an integer from 1 to 24 while ensuring `ceil(duration_ms × fps / 1000)` stays at or below 48. At 12 fps, for instance, split a five-second span after four seconds.

| Target | Who and what |
| --- | --- |
| `--source ID` | Available to Scout, Close look, or Director. Restricted strictly to the assigned source version and the **separate** picture and sound spans declared in `sources`, measured on source time. Still photos require `"picture": "all"` and a start time of `0`. |
| `--edit` | Targets the Director's working `edit.json` inside the assigned output directory. Every cut, audio stream, and overlay in the edit must stay inside the assigned sources or the media referenced by the assigned `base` cuts. Having a `base` does not grant direct source access. A temporary `range` uses its actual first frame as its offset, returning only the requested samples in edit time. |
| `--preview` | Used by a new Audience session on the latest full preview. For r01, assign with `"base": "revisions/r01"` and omit both `cuts` and `sources`. The adopted edit, rendered preview, and recorded hashes must still match. Inspect consecutive intervals of this single preview once in edit time, giving the Audience solely its samples and a brief viewer profile. |

Omitting `--task` is permitted solely for the Run's original owner during `prepare` for initial source inspection before any Director is assigned, provided every earlier task is a closed Scout or Close look request. Workers must wait until a real `session` is recorded on an unexpired `assigned` or `running` task.

**Pilot comparison.** Assign both Pilot Directors before either starts observing. Give both identical event scope, source versions, picture and sound spans, base edit, cuts, sampling instructions, and indirect sound context. At assignment time, Workshop links any new Pilot to other open, unexpired Pilots, and that comparison bond stays active even after one Pilot's result is adopted or rendered. Observation pauses whenever a peer Pilot enters the `unknown` state. A Pilot assigned after all earlier Pilots close may use different inputs, while remaining bound by the same Pilot count and cost limits.

When two `1.4` assignments predate this link record, Workshop conservatively validates both together. If genuinely separate tasks collide because of this check, verify the actual stop in Orca, close the affected request, and reassign the approved work under fresh IDs while keeping prior results intact. `neutral` re-checks the two chosen assignments and permits repeat comparison only when their source versions, ranges, and editing basis remain identical.

- `--sound` includes audio levels, and `--no-picture --sound` requests audio alone. Both `--transcribe` and `--audio` require `--sound` and cover only the requested interval.
- `--transcribe` runs local MLX Whisper for Korean speech. `--audio` adds a brief stereo WAV exclusively when an Astra full-edit Director, Audience, Scout, or Close look has a [recorded audio tool](#tasks). The original owner, all Pilots, and Opus work from audio levels and optional transcripts. If the tool cannot supply sound, omit `--audio` and note that limitation.
- The JSON response supplies a fresh `path` under `observations/`, relative to the assigned output folder (or the Run root for the owner). Read only the files listed there. `observation.json` mirrors that payload minus `path` and logs `clock` (`source` or `edit`), `from_ms`, `to_ms`, and requested `fps` (`null` when pictures are excluded). Calling `observe` alters no assignment, render record, or decision.

| Reply | Read it this way |
| --- | --- |
| `picture.frames` | Pairs each PNG `file` with its actual `at_ms` (`null` for photos). Each 1/fps bucket yields at most its first frame. View images in chronological order and treat intervals between frames as unobserved. |
| `sound.levels` | Reports `in_ms`, `out_ms`, and `rms_dbfs` per 100 ms of available audio. A `null` level indicates every sample in that block was zero. When a WAV was created, `sound.file` gives its filename. |
| `sound.transcript.segments` | Lists timed `text` and `words`. An empty `ok` transcript does not prove silence. `unavailable` signals no audio existed to transcribe, and `failed` signals a transcription failure. Rely on the remaining evidence and declare what remained uncertain. |
| `picture.status`, `sound.status` | Reports `ok`, `not_requested`, `no_stream`, or an empty-interval status (`no_frames` or `no_samples`). Omitted transcripts also report `not_requested`. |

Before publishing an observation group, Workshop re-verifies the assignment, user limits, and input files. Extraction errors or modified inputs prevent any new group from being published. After a tool error, resolve the root cause and retry once while the same assignment remains valid. If an assignment changes or becomes `unknown`, halt so the Coordinator can reconcile it. Updated source versions or edits require a matching current assignment. Keep earlier observation groups intact and rely solely on the group matching current inputs. Document which samples reached the model, what audio it heard directly, and what remains unresolved, leaving essential undecided questions open.

### Edit file for 1.4

In **contract 1.4**, the Director writes `edit.json` inside the assigned output directory, matching `rev` to the folder name (`"A"` for `pilot/A`). The sample below assumes both streams in `S001` begin at PTS zero.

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

Speed, zoom, captions, overlays, and color follow the later [field table](#editjson) with these contract `1.4` differences.

- Every cut requires only `id`, `source`, and at least one of `video` or `audio`, leaving all other fields optional.
- `titles` supply `text` (up to two lines and 80 characters) in place of `place_id`, and titles may not overlap.
- Place `rotate_cw` (`0`, `90`, `180`, `270`) and `tilt_deg` (`−15` to `15`) directly on the cut. `rotate_cw` defines the total clockwise rotation from stored pixels, and omitting it falls back to the file's rotation metadata.
- Place `effects` directly on the cut. Contract `1.4` does not support skin treatment, rejecting both `video.skin` and top-level `effects`.
- `protection` continues to accept `mask` and `mute`. Because each `mute` affects only its own cut, repeat it on every cut containing the same speech.
- Register transparent PNG or MOV assets from `assets/` through `start` and reference their assigned IDs in `overlays`, without running new graphic code on the host.

### Face blur

Contract `1.4` imposes no mandatory facial clearance, so everyone appears as recorded. Apply `face_blur` exclusively for the specific person and interval the user asks to conceal.

| Field | Rule |
| --- | --- |
| `start_ms`, `end_ms` | Measured from the cut's first displayed frame after applying any speed adjustment. The end value is exclusive and cannot exceed the cut duration |
| `target` | Identifies whom to track from the range's first frame. `only_person` requires exactly one face in that frame, whereas `left_person`, `right_person`, and `center_person` require at least two. Any other short label requires `box` or `keys` |
| `box` | `[x, y, w, h]` rectangle framing that single face on the first frame of the interval, after which Workshop tracks the person |
| `keys` | Manual list such as `[{"at_ms": 0, "box": [0.1, 0.2, 0.15, 0.25]}, …]` on the same clock as `start_ms`, positioning the blur without tracking. A single key persists across the whole range, whereas multiple keys must increase in time and cover from the range's first frame to its last |

Box coordinates are normalized fractions of the frame taken after rotation and prior to tilt, crop, and zoom. Supply either `box` or `keys`, never both. In the example above, the cut begins at 10 seconds in the source at normal speed, so `[0, 1800)` spans from 10 seconds up to 11.8 seconds.

If Workshop cannot isolate one person or loses tracking along the way, it stops instead of guessing. Supply a `box` first. If the intended person remains ambiguous, ask the user once about position or clothing. When tracking drifts, narrow the range, adjust the shot or framing, or specify explicit `keys`. Re-author the effect whenever the cut's source, span, or speed changes. Render responses list every blur with its edit timing under `effects`, so inspect each listed spot in the final framing. **Face blur conceals a face solely in the rendered film and never hides it from the models processing the footage.**

### Pilot to Master

> **Scope: Contract 1.4.** This workflow governs contract 1.4 Runs, which omit `mode`, grants, releases, compulsory facial clearance, Workshop playback verification, and host execution of new graphic code. Existing 1.4.0 Runs resume with their own recorded Skill, and earlier procedures apply only to contracts 1.0–1.3.

Running `pilot`, `preview`, or `neutral` requires the Director's adopted `result` to be recorded first. During editing, the Director relies on `cue` and [`observe --edit`](#observe).

1. **Pilot.** Assign `pilot/A`, and add `pilot/B` with identical `sources` when running a two-way comparison. Inspect ranges as editing progresses.

   ```bash
   workshop cue --run jeju --candidate A --cut Q01-C01 --from-ms 12500 --to-ms 14000
   workshop observe --run jeju --task dir-a --edit --from-ms 0 --to-ms 8000 --fps 6 --sound
   ```

   Once `edit.json` is complete, record each Director's `result`. Render the entire Pilot next, followed by blind comparison copies whenever two candidates exist.

   ```bash
   workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a-result.json
   workshop pilot --run jeju --candidate A
   workshop neutral --run jeju --packet compare1 A B
   ```

   Workshop validates the request, edit, and sources both prior to rendering and again immediately before placing and logging the output file. If the request has been superseded or any input has changed, no file is placed. To modify a cut after recording `result`, issue a fresh assignment for the same folder under a new ID and log its `result`.

   `cue` computes caption timings for a spoken line. `neutral` serves strictly for blind comparisons, and `--packet` merely supplies a new label for that comparison pair. Present only the two paths listed in `files` to the user. The mapping in `receipts/neutral-map-compare1.json` identifies which copy corresponds to each Pilot and must stay hidden until the user decides.
2. **Direction.** Present the Pilots and record `direction` using the original candidate folder such as `pilot/A`. The chosen Director handles the rest of the film.
3. **Full edit.** Assign `revisions/r01`. The Director reviews consecutive ranges and flags any gaps. After the Coordinator records `result`, render the complete film.

   ```bash
   workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 8000 --sound
   workshop task --run jeju --file work/film-flow/jeju/tasks/edit-r01-result.json
   workshop preview --run jeju --rev r01
   ```

4. **Preview decision.** Present the full preview and record `preview`. Because Workshop binds the approval directly to that exact output file, nobody copies hashes by hand.
5. **Master.** Render the approved revision.

   ```bash
   workshop master --run jeju --rev r01 --attempt a01
   ```

6. **Final.** Record `final` once the user finishes watching the master file through to the end. Contract 1.4 imposes no Workshop playback verification command.

| File | Location |
| --- | --- |
| Pilot | `work/film-flow/jeju/private/renders/pilot/A/preview.mp4` |
| Full preview | `work/film-flow/jeju/private/renders/revisions/r01/preview.mp4` |
| Master | `output/film-flow/jeju/r01/a01/master.mp4` |

The output path is returned in `path` for `range`, `pilot`, and `preview`, and in `file` for `master`. To generate a local 1080p excerpt, run `workshop range --run jeju --rev r01 --from-ms 0 --to-ms 8000 --full`. Passing `range --play` launches local playback on the current machine.

Once a folder has been rendered, it becomes immutable. Place any subsequent revision in the next revision folder with its own preview and approval decision.

```json
{"action": "assign", "id": "edit-r02", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "revisions/r02", "base": "revisions/r01",
 "sources": [{"source": "S001", "picture": [[18000, 19000]]}],
 "instructions": "Hold the picture of the laugh in Q01-C01 one second longer."}
```

This assignment retains the permitted full edit as its foundation and adds one extra second of picture. Whenever an assignment limits `cuts` to specific cuts, any remaining media referenced by the full edit must be supplied separately in `sources`.

`master` logs each attempt automatically, including failure states and their causes. Every attempt identifier works only once, so resolve the underlying issue and retry as `a02`. Changing a source reopens only the edits and decisions that relied on that source.

Separate Runs for the same film cannot dispatch overlapping unfinished work. Creating a new revision assignment retires the earlier preview approval. Following a change of direction, only the newly assigned full edit qualifies for approval. Final acceptance binds to the most recent successful master file, so render a fresh attempt if that file is absent or altered.

### Drawings, materials and notes

```bash
workshop gfx export --run jeju --rev r01 --request q07
workshop gfx accept --run jeju --id j07
workshop catalog --run jeju browse --word quiet --detail
workshop catalog --run jeju give --item ID@VERSION --detail
workshop clock --run jeju --file work/film-flow/jeju/packets/scout-1/clock.json
workshop note --run jeju --request scout-1 --file work/film-flow/jeju/packets/scout-1/moments.md
```

- **Drawings.** Use [new artwork](#new-artwork) without `--packet`. Contract 1.4 never runs new graphic code on the host. Copy the reported `bundle` to the offline VM, place the resulting `output.mov` and `receipt.json` inside the reported `return` directory, and run `accept`. Matching definitions and sources keep one `job_id` across Pilots and revisions, while modified inputs require a new `q` number.
- **Materials.** `browse`, `find`, and `give` return catalog entries directly. Including `--detail` exposes the `source` path so you can copy it into `gfx/GRAPHIC/` for local editing and record the `ref` under `materials`.
- **Keeping a template.** Run `catalog draft` and `catalog keep` only after preview approval and only when the user requests it in chat. Because `catalog retire` and `catalog revoke` apply across every film on the machine, the user must still execute them in their own terminal.
- **Clocks.** [`clock.json`](#clockjson) is needed solely to synchronize separate recordings, such as a simultaneous `split`.
- **Notes.** Pass the ID of the assignment that generated the text in `--request`, with that assignment's session already recorded. Workshop accepts only `moments.md`, `story.md`, `notes.md`, `audience.md`, and `brief.md`, placed directly in the Run folder or directly inside a `packets/`, `pilot/`, or `revisions/` folder. Updated text requires a fresh request ID.

### When 1.4 stops

| Message fragment | Next action |
| --- | --- |
| 끝나지 않은 요청 | Record the actual finish or cancellation first, then assign again with a new ID |
| 원본이 바뀌었거나 없습니다 | Run `start` with that path, update `edit.json` to the new version, and rebuild dependent outputs |
| 누구인지 정할 수 없습니다, 하나로 정할 수 없습니다 | Define a `box` around that single face. If ambiguity remains, ask once about position or clothing |
| 놓쳤거나 다른 사람과 가를 수 없습니다 | Narrow the blur span, provide `keys`, or switch to another shot or framing |
| 사용자가 쓰지 말라고 한 | Remove the disallowed source, range, or model, and never bypass a recorded restriction |
| 이미 영상을 만든 판입니다, 이미 결과를 만든 판입니다 | Advance to the next Pilot or revision folder |
| 결과가 반영되지 않았습니다 | Record the Director's `result` before running `pilot`, `preview`, `neutral`, or logging a decision. If the previous request expired, failed, or was cancelled, reassign that folder with a new ID |
| 결과를 반영한 뒤 편집이 바뀌었습니다, 반영한 결과가 바뀌어 | Reassign the folder with a new ID, record its `result`, and render again. If that folder was already rendered, advance to the next folder |
| 이미 쓴 attempt입니다 | Increment to the next attempt number |
| v1.4 Run에는 없는 명령입니다, 없는 옵션입니다 | `ingest`, `personal`, `guard`, `play`, `--faces`, `--silent`, and `--slot` apply only to contracts 1.0–1.3 |

### Later sections that still apply

| Section | In 1.4 |
| --- | --- |
| [Prerequisites](#prerequisites) | Tool and model requirements apply. The directory tree depicts contract 1.3 |
| [Time](#time) | Applies unchanged |
| [edit.json](#editjson) | Speed, zoom, captions, overlays, and color apply subject to the 1.4 differences above. Skin treatment does not apply |
| [Graphics](#graphics) and [scene composition](#scene-composition) | Formats and limits apply. Skip packets, deliveries, and user-terminal steps |
| [Catalog](#catalog) | Entry kinds and kit examples apply |
| Parts marked **Resume only** | Do not apply to contract 1.4 |

## Scope of shared sections

For 1.4 use the time, field and graphics formats listed above. Orientation records, clearances, protection steps and packages specific to older contracts apply only on resume.

## Orientation, clocks and places

> These file formats are shared across contracts. In contract 1.4, cuts specify rotation directly and edits write title `text` directly, so neither `orientation.json` nor `places.json` is required. Calling `place` without `--file` is unavailable in contract 1.4. Rescans, copy withdrawals, `guard` steps, and compulsory person clearance apply only when resuming contracts 1.0–1.3 (**Resume only**). Resume a Run started with Skill 1.4.0 using that version.

For contracts 1.0–1.3 (**Resume only**), the observer saves these analysis files inside its assigned subfolder under `packets/`, `pilot/`, or `revisions/`. Workshop reads exclusively from those directories and publishes each accepted submission as a new analysis version.

### `orientation.json`

> Scope: Not required for new contract 1.4 films, where rotation lives on each cut. Rescan, protection-merge, copy-withdrawal, and user-review rules below are **Resume only** (contracts 1.0–1.3).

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

- `rotate_cw` specifies the total clockwise angle from stored pixels to upright (`0`, `90`, `180`, or `270`). Never add it on top of rotation stored in file metadata.
- `tilt_deg` corrects tilt between `-15` and `15` degrees, with positive values turning clockwise. Setting `intent` to `keep` requires `tilt_deg` to be `0`.
- Video spans must run without gaps from the source's first PTS through its end PTS. Still images take one span omitting PTS fields.
- Set `state` to `fixed` once confirmed, `held` when evidence falls short, or `omitted` when excluded. Record the visible clue or exclusion reason in `evidence`.
- **Resume only** (contracts 1.0–1.3): altering a previously shown orientation, a span boundary, or a decision `state` forces a person rescan on every changed span, merges protection, and withdraws affected delivery copies. Remaining unresolved sources appear in `undecided`, and any newly detected person triggers another round of user review.

In contracts 1.0–1.3 (**Resume only**), unresolved sources remain inspectable in observation copies, yet cannot be placed in an edit. Full-film `range` and `preview` will not start until every video and photo, unused assets included, has an orientation decision. Across contracts, Workshop combines rotation, tilt, framing, and zoom into a single final transform.

### `clock.json`

> Scope: Use `clock.json` and `workshop clock` for contracts 1.1–1.4. The v1.0.0 CLI has no `clock` command. Source-level mute migration (`kept_mutes`) and `guard lift` are **Resume only** (contracts 1.0–1.3).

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

Publish sync groups with `workshop clock --run jeju --file …` and look up the matching instant in another recording with `workshop clock --run jeju --source S001 --ms 3600`. Because a single anchor cannot determine clock drift, supply a positive `uncertainty_ms`. Both `source_ms` and `base_ms` must strictly increase across anchors, and any interior anchor's deviation must fall within `uncertainty_ms`. Drift exceeding `1000` ppm blocks grouping. Original source PTS values remain untouched.

**Publishing with `--file` overwrites every previously published group.** Repeat all groups you want to preserve. Sources absent from the new file appear under `left_out`. **Resume only** (contracts 1.0–1.3): whenever dropping or editing a group would cancel an active mute, Workshop transfers that span to a source-level `mute` decision and lists it in `kept_mutes`. After checking those entries, the user can clear unneeded ones using `guard lift`.

### `places.json`

> Scope: Not required in contract 1.4, where title `text` is written directly in the edit. Running `place` without `--file`, local gazetteer candidate generation, copy withdrawals, and Master blocks below are **Resume only** (contracts 1.0–1.3).

```json
{
  "places": [
    { "place_id": "L01", "label": "협재해수욕장", "level": "place", "state": "confirmed",
      "public": true, "evidence": ["sign at S003 12400ms", "speech at S003 15100ms"] }
  ]
}
```

Running `workshop place --run jeju` reads embedded location metadata and recording timestamps locally and builds a summary stripped of raw coordinates. Without a user-provided gazetteer, the summary reports `역지오코딩 미수행` (reverse geocoding skipped). Provide a gazetteer as a tab-separated file whose header row is `name region lat lon kind radius_m`. Whenever a recording sits near an entry whose `kind` is `home`, `lodging`, `hospital`, `work`, `school`, or `private`, both the candidate name and the capture timestamp are hidden and replaced with `withheld`. Public place labels and notes must omit those sensitive names even when spacing or letter case differs.

Publish `places.json` using `--file`. Never confirm a business or venue from coordinates alone, and mark an entry `confirmed` only with evidence from signs, speech, or landmarks. Only entries with `state` equal to `confirmed` and `public` set to `true` can appear on screen. Publishing with `--file` replaces the entire prior list. **Resume only** (contracts 1.0–1.3): renaming, holding, making private, or removing a place already shown in the film withdraws affected delivery copies and prevents Master output.

## Time

> Scope: Applies to contract 1.4 and all earlier contracts (1.0–1.3).

Source milliseconds measure time from `0` at the **first displayed frame**. Audio preceding that frame takes negative values, while an audio-only source places `0` at its first sound.

```text
source_ms = file_ms + offset_ms
```

Convert file timestamps with the `offset_ms` reported by `proxy` or `view`. Observation copies retain original variable frame intervals. Transcript sentence and word timestamps are already in source milliseconds, so never add `offset_ms` twice. The `pts` query returns picture and sound timestamps separately and outputs `null` if a stream is absent at that instant. To play through the end of a source, pass the source's `end_pts` from `sources.json` as `out_pts`. Still images carry no time axis.

### Map feedback to the source

In `timeline.json`, `items` records each cut's placement, `video` (`layers` and `overlays`) records every cut actually rendered on screen, and `audio` records heard sound. Video PTS intervals reflect playback speed mapped back onto source time. Composite video layers also expose `shown_pts`, giving the actual first and last visible source frames in that span. Both `shown_pts` endpoints were shown on screen, whereas ordinary `pts` intervals exclude their end value.

For definitive frame-by-frame verification, inspect the local-only `frames.jsonl`. Each line logs one output frame's source PTS, orientation, framing, zoom, and masked-person count. A `pixels` reading above `1` indicates upscaling beyond native pixels.

## edit.json

> Scope: The sample below follows contract 1.3. For a new contract 1.4 film, begin with the [1.4 example](#edit-file-for-14), which summarizes the schema differences. Speed, zoom, captions, overlays, and color apply to contract 1.4 with those differences, while `--packet` is dropped from commands in this section. `guard`, `ingest`, compulsory person-protection workflows, and `skin` are **Resume only** (contracts 1.0–1.3). Contract 1.4 has no modes, grants, releases, playback gates, or host graphic code, and 1.4.0 runs resume with their own recorded Skill.

Specify cut ranges with source PTS and `time_base`. Express timeline placement (`place_ms`), caption windows, titles, overlays, and protection spans in absolute edit milliseconds. Express speech references (`speech_in_ms`, `speech_out_ms`) in source milliseconds. Every interval includes its start and excludes its end.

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

In this sample, `S001` is a video whose first PTS is `0` and `S002` is a still photo. Match `rev` to its containing directory name, such as `"A"` for Pilot A (contracts 1.0–1.3). Supply the exact `contract` and `output` values required by the run's contract and leave `music` as an empty array. Korean dialogue and place names inside examples represent on-screen text.

| Field | Values |
| --- | --- |
| `video`, `audio` | Omit either field for an audio-only or picture-only cut. Still photos specify `duration_ms` |
| `video.speed` | `"1/1"` (default) or `"1/2"`. Applies to picture only |
| `video.cadence` | `24`, `25`, or `30` (default) distinct pictures per second |
| `video.zoom` | `at_ms`, `scale` (`1`–`8`), `cx`, `cy`, `ease` (`smooth` default, `linear`, or `cut`) |
| `video.skin` | **Resume only** (contracts 1.0–1.3). `track_id` and `strength` (`0`–`1`). Disabled when omitted |
| `transition` | `cut` or `dissolve`. Overlap with the previous picture sets dissolve length |
| `color` | `none`, `dawn-match`, `warm`, `cool`, `soft`, or an object with `preset`, `temperature`, `brightness`, `contrast`, `saturation`, and `gamma` |
| `crop` | `x`, `y`, `w`, `h` expressed as `0`–`1` fractions on the upright frame |
| `fit` | `contain` (default, adds black margins) or `cover` (fills the frame) |
| Audio | `gain_db` (`-60` to `12`), `fade_in_ms`, `fade_out_ms`, `low_boom: "mild"` |
| `captions` | `text`, `in_ms`, `out_ms`, `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `position` (`bottom` default, or `top`), `id`, `style_ref` |
| `titles` | `place_id` (contract 1.4 uses direct `text`), `in_ms`, `out_ms`, `id`, `style_ref`. Placed upper left on location changes. Returning from B to A may display A again |
| `overlays` | Either `source` for a registered asset or `graphic` for accepted artwork |
| Top-level `graphics` and `composites` | Optional. See [graphics](#graphics) and [composition](#scene-composition) |

Record editorial notes inside `note`. Any unrecognized field aborts validation. When video cuts overlap, the later-starting cut appears on top. Overlapping audio tracks mix together. Add `10`–`30` ms fades manually wherever audio clicks occur.

### Speed and cadence

> Scope: Applies to contract 1.4 and earlier contracts (1.0–1.3).

Output stays at `30` fps. `cadence` controls how many times per second the image updates, while `speed` alters source playback rate. For every output frame, Workshop picks the latest actual source PTS at or before the target instant rather than estimating frame times from average fps.

- Cadence `24` repeats one frame out of five, and cadence `25` repeats one frame out of six. Keep `30` for speech or camera pans.
- Half speed (`"1/2"`) fits 60 fps footage cleanly and repeats frames on 30 fps footage. Place accompanying audio separately at normal speed.
- Validation stops if no source frame exists within `0.1` seconds of the cut start. Adjust `in_pts` to fix the error.

### Zoom

> Scope: Applies to contract 1.4 and earlier contracts (1.0–1.3).

Measure `at_ms` from the start of the cut's output span. Coordinates `cx` and `cy` sit relative to the framing set by `crop` and `fit`, and `ease` defines the curve entering that keyframe. Any zoom sequence must reach a peak `scale` of at least `1.3`, and the zoomed rectangle must remain inside the frame or validation fails. Check 1080p sources at full size using `range --full` and drop zooms that look soft.

### Captions

> Scope: Applies to contract 1.4 and earlier contracts (1.0–1.3). Omit `--packet` when running `workshop cue` in contract 1.4.

Bind captions to audible speech rather than video cuts. On J-cuts and L-cuts, set `audio_cut_id` to the cut carrying the spoken audio. `workshop cue` translates source milliseconds into edit milliseconds and appends a `0.3`-second hold after speech finishes.

```bash
workshop cue --run jeju --rev r01 --packet director2 --cut Q01-C01 --from-ms 124500 --to-ms 126000
```

Validation stops if any caption breaks these rules:

- Appear on the first output frame at or after speech starts, neither earlier nor later.
- Remain visible throughout the utterance and clear `0.2`–`0.5` seconds after it finishes. Ending sooner is permitted only when the next caption at the same position starts within `0.2` seconds or the edit ends.
- Never overlap an adjacent caption at the same position and stay within two lines.
- Exclude speech overlapping muted audio or within `150` ms before or after a mute, along with any line marked `[확인 필요]`.

Speech spans must lie inside audible sound, so omit any line when `cue` returns `muted` as `true`. `cue` still works when the edit contains a graphic awaiting acceptance. Follow the `remotion-captions` skill for line breaks and placement, and see [lettering](#lettering) for typography controls.

### Protection and overlays

In 1.4, add `protection` to the cut. This fragment assumes its picture and audible sound both cover edit time `[2000, 6000)` ms. The black rectangle uses fractions of the final frame. Omit both time fields to mask the whole picture cut. To limit it, set both fields. A mute always needs both fields and an audio clip.

```json
{
  "protection": [
    { "type": "mask", "x": 0.1, "y": 0.2, "w": 0.3, "h": 0.2, "in_ms": 2200, "out_ms": 4200 },
    { "type": "mute", "in_ms": 2500, "out_ms": 3100 }
  ]
}
```

> Scope: Edit-level `mask`, cut-level `mute`, and overlay placement rules apply across contracts. `guard mute`, `guard scan`, `workshop ingest`, compulsory person protection, and user review for people in overlays are **Resume only** (contracts 1.0–1.3).

A `protection` entry of type `mask` draws an immovable black rectangle in relative coordinates over the final composed frame, covering captions too. Size it to conceal the entire sensitive region. An edit-level `mute` silences only that cut's audio. In contracts 1.0–1.3 (**Resume only**), use `guard mute` to remove speech across every use of a source, and note that edit files can never weaken or lift person protection.

Every protection entry must stay inside its cut's time bounds. Validation fails if the cut is hidden during any portion of a `mask` interval, so split the mask across visible spans.

Overlays accept transparent PNG files or alpha MOV (`ProRes 4444`) files stored in `assets/`. Configure `overlays` with `source`, `in_ms`, `out_ms`, `x`, `y`, and `w`, where `x` and `y` mark the top-left corner and `w` is a fraction of frame width. Workshop ignores MOV audio and holds the final frame if the clip ends before `out_ms`. SVG files serve purely as layout references and are never rendered. In contracts 1.0–1.3 (**Resume only**), register overlay assets like ordinary sources with `workshop ingest`, and run `guard scan` plus user review whenever people appear inside an overlay.

```bash
workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

### Skin and color

> Scope: `skin` is **Resume only** (contracts 1.0–1.3) and is not used in contract 1.4. Color applies to every contract.

In contracts 1.0–1.3 (**Resume only**), apply `skin` solely on a track and span authorized via `guard exempt --skin`, and never enable it in comparison Pilots. Treatment lightly refines facial skin while leaving eyes, eyebrows, mouth, hair, and primary contours untouched. Occlusion, profile angles, or low tracking confidence fades the treatment out over `0.3` seconds. Preview generation computes and freezes the facial shape and strength on each frame, and Master reuses those frozen values without re-running face detection.

Start global color grading at `none`. Convert HLG and PQ sources once from original footage to SDR Rec.709. Global color operates separately from skin treatment.

Rendering executes in strict order: decode and color conversion, person masks (contracts 1.0–1.3), `skin` (contracts 1.0–1.3), orientation with framing and zoom, global color, cut and scene composition, registered overlays, drawn graphics, captions and place titles, and finally black `mask`. Both skin treatment and scene composition receive masked frames only, so masked people cannot be restored. Semi-transparent pixels and alpha channels remain unchanged during skin treatment.

## Graphics

> Definitions, source constraints, dimensions, limits, job states, and the ban on host-side graphic execution apply to contract 1.4. Packets, deliveries, user terminal and confirmation steps, and re-rendering on a packet change are **Resume only** (contracts 1.0–1.3). Keep Skill 1.4.0 for films started with that version. See [Drawings, materials and notes](#drawings-materials-and-notes).

Avoid graphics whenever standard cuts and default captions do the job. Under contracts 1.2 and 1.3 (**Resume only**), only the `director` session stored in `run.json` may introduce graphics within its assigned Director packet. Comparison Pilots halt if any graphic fields appear.

### Lettering

Applies to contract 1.4 and earlier contracts. Use local lettering styles to customize the appearance of captions and place names. Declare a style with engine `type` inside top-level `graphics`, then link to it using `style_ref` or leave `style_ref` unset for default styling. The snippet below brings related fields together for readability, while `captions` belongs inside a cut in actual edits.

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
| `preset` | Required. `plain` for standard caption sizing, `aside` for smaller and lighter text, `place` for wider tracking |
| `font` | `local-ko-01` (Apple SD Gothic Neo) with no font substitution permitted |
| `motion` | `none`, `rise-small`, `soft`, or keyframes holding `at_ms`, `dx` and `dy` (±60), `opacity` (0.6–1), `scale` (0.9–1.1), and `ease` |
| Overrides | `font_size` (28–84), `outline` (1–6), `spacing` (−2 to 12), `margin_y` (60–240), `bold`, `color` (`"#FFFFFF"`), `align` (`left`, `center`, `right`) |

Never store text inside a style definition. Read the words from `captions` and, in 1.4, `titles[].text`. Earlier contracts that support styled titles require a confirmed `place_id`. The usual timing rules apply. If a referenced style is missing or unusable, assembly stops rather than omitting the text.

### New artwork

Format, source, dimension, timing, placement, host-isolation, and job-state rules apply to contract 1.4 as well as earlier contracts. Packet assignment, delivery checks, user terminal export or acceptance commands, and packet-change re-renders are **Resume only** (contracts 1.0–1.3).

The Director writes definitions, source files and request manifests in the assigned edit directory on the host. Execute the source only inside the offline render VM. Submitting several requests yields a separate reply for each request.

1. Create `gfx/lamp/index.tsx` by adapting an assigned kit example, modifying a delivered template, or starting from an empty file in line with the renderer's accepted-source rules.
2. Add the graphic entry under top-level `graphics` without setting `job_id`.
3. Write `requests/q07.json`, using the directory name for `rev` (such as `"A"` for Pilot A).

```json
{ "request_id": "q07", "action": "gfx", "rev": "r01", "graphic": "lamp" }
```

4. (**Resume only**, user terminal and packet workflow) The user exports the bundle, renders it in the VM, brings back the outputs, reviews the clip, and accepts the job. The commands below assume `gfx export` issued job ID `j07`. Always pass the ID reported by export rather than the request ID `q07`.

```bash
workshop gfx export --run jeju --rev r01 --packet director2 --request q07
# Render in the offline VM and bring back the output and receipt.
workshop gfx accept --run jeju --packet director2 --id j07
workshop gfx status --run jeju --id j07
```

5. Once accepted, the Director populates `job_id`, positions the graphic inside a cut's `overlays`, and asks for a `range` check. Supply actual delivered `ref` strings in `materials`.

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
| `engine` and `entry` | `remotion` paired with `.tsx` or `hyperframes` paired with `.html`, kept as a single file directly inside `gfx/GRAPHIC_ID/` |
| `size` and `frames` | Even pixel values from 16 through 1920×1080, spanning 1–900 frames at 30 fps |
| `materials` | At most eight detailed deliveries cited as `ID@VERSION`. Undelivered entries are rejected under resume-only delivery rules |
| Timing | Both interval endpoints round up to whole frames. An interval of 1000–3500 ms converts to frames 30–105 and requires `frames` of 75. Only a single-frame graphic holds across the whole span |
| Placement | `x` and `y` locate the top-left corner and `w` specifies width as a fraction of frame width. Keep placement inside the cut's visible span |

Never execute new or Director-authored graphic code on the host under any contract, including 1.4. Verify dimensions, frame count, alpha channel, and silent audio before re-encoding. Under **Resume only** contracts (1.0–1.3), review the entire returned clip over both black and white backgrounds before accepting. `gfx import` acts as an alias for `gfx accept`.

**Contract 1.4.** An accepted, valid `job_id` can follow the same graphic from Pilot to a new revision within that Run if the definition (excluding `job_id` and `note`) and the source bytes are unchanged. The current edit directory must contain the matching source. A different definition or source needs a new `q` request. Repeating an identical request with the same ID reports status.

**Packet workflow, 1.2–1.3 only.** A different revision or packet also requires a new request. Identical art in the same packet can reuse the accepted render. A different packet requires another VM render.

| State | Response |
| --- | --- |
| `ready` | Cleared for edit inclusion. Film approval and sharing clearance stay separate |
| `held` | Waiting for rendering (`render`) or blocked until missing input eligibility is resolved (`rights`) |
| `failed` | Revoked artwork or an exact match to revoked work (`revoked`), so discontinue use immediately. Under contract 1.4, this state also covers blocked materials (`materials`) and inputs altered during rendering (`expired`), which require submitting a fresh request |
| `unknown` | Stored records and disk files disagree (`record`). Investigate before proceeding |

Under **Resume only** delivery tracking (contracts 1.0–1.3), every delivery and material received by the Director session up to that point counts toward graphic provenance even if declared unrelated, meaning a withdrawal can require a redraw. Running `gfx revoke --run jeju --id j07 --reason REASON` invalidates identical artwork along with dependent deliveries, revisions, and Masters.

## Scene composition

> Composition formats and limits apply to contract 1.4. A simultaneous `split` requires `clock.json` or two cuts drawn from the same source. Packets, deliveries, user terminal steps, `guard box`, and compulsory face permissions are **Resume only** (contracts 1.0–1.3). Keep Skill 1.4.0 for films started with that version.

Declare scene compositions in top-level `composites`. No standalone CLI step is required because `range`, `pilot`, `preview`, and `master` process them automatically. Every bounding box uses integer `[x, y, width, height]` coordinates on a 1920×1080 canvas, and timestamps are given in edit milliseconds. Each composite must include `id`, `kind`, `in_ms`, and `out_ms`.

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

In this snippet, `t01` points to a `titles` entry spanning the exact same interval, and `caption_id` links to a caption the same way. Any title or caption driven by a composite is omitted from its ordinary screen position.

| Kind | Additional fields | Requirements |
| --- | --- | --- |
| `behind_person` | `clip`, `space`, `box`, and one of `title_id`, `caption_id`, or `graphic` | `screen` stays fixed to the output canvas while `picture` follows image motion. Measure `picture` boxes after orientation and framing but before zoom. Stop if orientation or tilt changes during the span. Maximum 30 seconds |
| `follow` | `clip`, `target`, `box`, one of the three content fields above, and optional `ease_ms` (0–1000) | `target` is a fractional bounding box on the first frame. Movement preserves the initial offset. Maximum 30 seconds |
| `moving_frame` | `clip`, `keys` (`at_ms`, `box`, `ease`), and optional `border` (`width` 1–40 and `color`) | The first key must have `at_ms` 0. Boxes must use a 16:9 ratio over a black backdrop |
| `split` | Two `clips`, two nonoverlapping `boxes`, `audio_cut_id`, and optional `simultaneous` | Only one continuous audio track plays while the other panel contributes picture only. Excess picture is center-cropped |
| `matte_transition` | Ordered `clips` and `graphic` | Must align exactly with an existing dissolve overlap. Opaque regions of the 16:9 matte reveal the incoming shot first |

- Listed cuts must span the entire composite window. Any other visible cut or dissolve inside that window halts processing. Never stretch short clips or shift dialogue to make a span fit.
- A `split` is simultaneous by default and must line up within 100 ms including `clock.json` uncertainty. Still photos cannot prove simultaneity. For shots from different times, set `"simultaneous": false` and keep the time difference unambiguous.
- `split`, `moving_frame`, and `matte_transition` cannot overlap any other composition. One `behind_person` and one `follow` may run concurrently.
- Referenced titles and captions must match the composite's `in_ms` and `out_ms` exactly. Text that overflows its box or drifts off screen halts processing.
- Referenced graphics must be accepted renders matching the composite duration. Only `behind_person` and `follow` accept single-frame static graphics.
- Never place `moving_frame` or `split` over an interval covered by a partial `mask`, since moving the picture can uncover the masked subject. Under **Resume only** contracts (1.0–1.3), ask the user to protect the source with `guard box`, or drop the optional effect.
- When an outline or tracked target disappears, processing stops and reports the timestamp instead of guessing. Outlines never substitute for protection.
- For optional effects, recover by trimming the interval, switching to fixed placement, or removing the composite. For **required effects**, do not alter or drop the effect silently. Stop that passage, report the passage and failure cause, and wait for the user's decision.

Under **Resume only** contracts (1.0–1.3), both visible cuts must carry valid picture and face permissions. Contract 1.4 has no grants, releases, or compulsory facial clearance. Outlines and tracking data remain inside `private/` and are never returned to the session. Composite records in `timeline.json` expose only ID, kind, frame span, graphic ID, and layer `shown_pts`.

## Catalog

> Entry kinds and kit examples apply to contract 1.4. In 1.4, omit `--packet`: `browse`, `find`, and `give` return entries directly with no delivery step, and `withdraw` is unavailable. Delivery restrictions below are **Resume only** (contracts 1.0–1.3). Keep Skill 1.4.0 for films started with that version.

Use `catalog` to search and select local materials M01–M07, kit templates, kept templates, skill guidance, and reference cards. Always pass `--run` directly after `catalog`. In the example below, the Korean keyword `침묵` means silence.

```bash
workshop catalog --run jeju browse --word place --word quiet
workshop catalog --run jeju browse --word 침묵 --cards
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
workshop catalog --run jeju find --packet director2 --word quiet
```

| Command | Behavior |
| --- | --- |
| `browse` | Lists entries and availability states (user command under resume-only delivery flow). Supports `--kind` (`material`, `kit`, `kept`, `skill`, `card`), `--engine`, and `--detail`. Card lookups require `--word` and return up to three matches |
| `give` | Returns a chosen entry directly in 1.4 without `--packet`, or sends it to a packet under resume-only contracts. Add `--detail` to obtain editable source and make the item eligible for `materials` |
| `find` | Searches entries directly in 1.4 without `--packet`. Under resume-only contracts, searches only items already delivered without creating a new delivery |
| `withdraw` | **Resume only** (unavailable in 1.4). Withdraws a specific delivery using `--delivery C0001 --reason REASON` |
| `draft`, `keep` | Lets the user turn artwork from an approval-2 revision into a reusable template |
| `retire`, `revoke` | Blocks future use of a version (`retire`) or also invalidates existing revisions and Masters (`revoke`). Both actions are irreversible across all local Runs. Review the printed scope and manually type the exact `ID@VERSION` |

Under **Resume only** delivery rules (contracts 1.0–1.3), deliver catalog items exclusively to Director packets and never to comparison candidates or Audience. Catalog deliveries never widen underlying media permissions. A status of `absent` signals that private materials or reference cards are not installed locally, while kit templates and newly drawn artwork stay available.

Kit examples reside in `workshop/kit/templates/`, covering Remotion templates (`type`, `frame`, `vertical`, `mark`, `time`, `place`, `lamp`, `route`, `split`, `matte`) and the HyperFrames `ripple` template. Consult `kit/templates.json` for pixel sizes, frame lengths, editable fields, and skip guidance.

### Keep for another film

By default, rendered artwork stays bound to the film where it was created. After approval 2, the user can run `catalog draft` to extract a draft, strip out film-specific text and parameter values, and confirm a template version and scope with `catalog keep`. Never keep source footage, dialogue, place names, or tracking data. On a later film, render the kept template fresh (and deliver it anew under resume-only contracts). Refer to the project materials documentation for full template-keeping procedures and stop conditions.

## Earlier runs and compatibility

Follow the original contract. Use the common tool prerequisites for 1.4. Never apply a legacy permission workflow to a new film.

<a name="보호-계약"></a>

## Protection contract

> **Resume only for contracts 1.1–1.3.** Keep the original versions, `mode` and `owner`. Use [Version 1.4](#version-14) for existing 1.4 films and [contract 1.5](BALANCED.md) for new films.

Contract 1.3 Runs store the following Workshop metadata in `run.json`. The `mode` field is set at creation to either `protected` or `personal`, where selecting `personal` entails accepting its [shared access risks](#personal). Contract 1.3 halts on missing modes, unrecognized modes, or records mixed across modes.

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

Leave `run`, `skill_version`, `workflow`, `workshop_contract`, `engine`, `mode`, and `owner` unchanged for the life of the Run. Record the founding Coordinator's actual session ID in `owner`. Workshop verifies the mode-specific record and seals the founding `owner`, contract, and `mode` inside `private/contract.json`. The owner updates `director`, `attempts`, and `approvals` as work advances. Store the Director's actual session ID in `director` once appointed or after approval 1. Only that recorded Director session may receive graphics, text styles, scene composition, and materials.

Every Run command begins by validating the Run ID and all four version fields. Missing or conflicting values stop execution immediately. Keep [earlier contracts](#earlier-contracts) unchanged.

### Session check

> **Scope:** Under contract 1.4, `start` executes this verification. The manual procedure below applies only when resuming a contract 1.3 Run.

When resuming a 1.3 Run, verify the active Orca chat, project, and real Coordinator setting `gpt-6.3-astra xhigh`. Run `.venv/bin/python -m workshop session` on that session's authorized host only when fields are missing. Invoke it with no arguments and no Run ID so it inspects metadata from the current Codex thread's open turn. Keep the Orca session ID separate from the Codex thread ID. Validate origin, project, turn, model, and effort, and halt on any conflict or unknown field. Never infer values from launch parameters or past turns, never expose the home directory to a model, and never reuse this output to attest another role.

### Record isolation first

> **Resume only, Protected and contract 1.2 Runs.** Does not apply to contract 1.4.

Protected and contract 1.2 Runs require verified isolation and a user-authored `private/boundary.json` before executing any Run command, following the boundary record format and exceptions defined in the workspace guide. Any denied, undecided, or unknown status halts execution. Except for narrow protective, withdrawal, and status commands, every command reloads this file at startup. Writing the record does not create isolation, and Orca's enforcement of per-role isolation remains unconfirmed.

### Access

> **Resume only, contracts 1.1–1.3.** Does not apply to contract 1.4.

| Who | Accessible files |
| --- | --- |
| Each model session including Coordinator | Its own assignment and packet, copies released to it, assigned edit inputs such as `story.md`, `edit.json`, and Director `gfx/` and `requests/`, plus its assigned Run records |
| User and local Workshop | Originals, `input/`, `cache/`, all of `private/` (previews, frame tables, frozen inputs, excerpts, blind copies, and graphic results), `workshop/materials/`, and original names and paths |
| Render VM | One bundle containing the source, used kit, dimensions, length, and `props`, alongside one empty output folder |

Because model sessions can write to `pilot/` and `revisions/`, treat both directories as untrusted input. Workshop reads from them and never writes results there. All render outputs stay inside `private/`, and only copies that have been released and delivered reach packets, including the Director's own preview.

In Protected mode, operate Workshop outside direct model reach. Standard replies return only IDs, states, and sanitized errors, while the user relays the [approval record](#approval-and-output) independently. Stop before accessing media if the runtime cannot enforce separation for any role. User permission and `guard packet` merely record decisions and cannot isolate sessions.

### Who runs a command

> **Resume only, contracts 1.1–1.3.** Does not apply to contract 1.4.

| Operator | Commands |
| --- | --- |
| User in their own terminal | Personal `ingest`, `personal approve`, `personal stop`, plus shared `guard review`, `guard speech`, `guard exempt`, `guard clear`, `guard packet`, `guard grant`, `note`, `play`, `--play`, `gfx export`, `gfx accept`, `catalog browse`, `catalog give`, `catalog draft`, `catalog keep`, `catalog retire`, `catalog revoke` |
| User confirmation when relaxing protection | `guard lift` |
| User confirmation when sharing visible custom art outside the authoring session | Protected `guard release` or Personal `personal share` |
| Local Workshop on a role's request | All remaining operations. Only the Coordinator may request `master` |

Only the user enters confirmation prompts in their own terminal. Under [Personal](#personal), the Coordinator may invoke approved local commands and receives only IDs, states, and sanitized errors. The manual `guard packet`, `grant`, `release`, and `deliver` flow applies exclusively to Protected mode.

For Protected mode, build `private/boundary.json` from the complete boundary example in the workspace guide. Enter one row per real session and confirm that the Coordinator session matches `owner`. Include `permission`, `workshop`, and `tools` for the Run, along with `files`, `network`, and `continuity` for each role, recording `state`, `basis`, and a timestamp `at` on every entry. Confirm read-only inputs, assigned outputs, blocked private files, permitted model connections, and same-session resumption against actual settings. Only `allowed` passes validation. Keep this user-owned private file set to mode `600`.

## Production sequence

> **Resume only, contracts 1.1–1.3**, covering every subsection through [revocation and exposure](#revocation-and-exposure) except the shared base commands noted in [Observation copies](#observation-copies). Earlier mode, grant, release, facial clearance, and playback procedures exist only in contracts 1.0–1.3. Keep Skill 1.4.0 for films started with that version. For a new contract 1.4 film, follow [Pilot to Master](#pilot-to-master). Contract 1.4 removes modes, grants, releases, compulsory facial clearance, actual playback requirements, and execution of new graphic code on the host.

Throughout these commands, `workshop` stands for `.venv/bin/python -m workshop`. Expand it whenever you invoke the CLI. Examples use `jeju` and placeholder IDs that you must replace with actual values and decisions. Commands that succeed print JSON returning product IDs like `P0001` rather than file paths.

| Stage | Operations | Proceed when |
| --- | --- | --- |
| Brief | None. Keep all media closed | Scope, protagonists, voices, models, mode, and required or optional effects are agreed, and mode rules are confirmed before Ingest |
| Ingest | `ingest`, `list`, `guard scan`, direct review or Personal list approval | Registration errors are cleared and scope is confirmed |
| Discover | `proxy`, `view`, `transcribe`, `place`, `orient`, `clock`, `note` | Assigned copies have actually been watched and heard |
| Story | Record the story via `note` | Pilot direction is settled |
| Pilot | `pilot`, plus `neutral` for comparisons. A named Director may also run `catalog` and `gfx` | Approval 1 is given |
| Edit | `range`, `cue`, `preview`, with optional `catalog` and `gfx` | Every clip and photo orientation is finalized and the cut is assembled |
| Polish | `range`, `gfx`, `preview` inside a fresh revision for updates | The Director has watched and heard the full released cut |
| Review | Released and delivered preview | Approval 2 is given |
| Master | `master` followed by user `play` | Approval 3 is given after watching the entire Master file |

### Personal

> **Resume only, contract 1.3 Runs recorded as `personal`.** Contract 1.4 has no modes. `personal start` is closed and always stops, so continue existing Runs with the commands below.

Personal mode handles your own footage on a trusted machine. Any other process under the same user account can reach originals, private files, and work belonging to other roles. Destination restrictions, blind review, and recall of copies already sent cannot be guaranteed. Never change modes.

**In your own terminal**, verify the Run, owner, and shared-access risks, and register only explicitly approved paths. Your initial consent remains in `private/personal.json`. Do not create `boundary.json`. Registering files alone authorizes no transfer to models.

```bash
workshop ingest --run jeju --version v1 input/day1
```

**Coordinator** · Run `workshop guard scan --run jeju --no-speech` to track without speech transcription, following the [registration and fine scan rules](#registration-and-first-review). Draft `work/film-flow/jeju/personal.json` with actual registered IDs and versions. The snippet below illustrates a single candidate.

```json
{"roles":[{"slot":"one","role":"candidate","model":"gpt-6.3-astra xhigh",
 "purpose":"pilot","output":"pilot/A","kinds":["view","pilot"],
 "sources":[{"source":"S001","version":"v1","picture":[[0,12000]],"sound":[[3000,5000]]}]}]}
```

- Group the required roles in the initial proposal. Later proposals may introduce new slots only. Never reuse a slot name, even after withdrawal. `slot` serves as the packet name. Set `model` to the exact Film Flow model ID, a single space, and a named effort level.
- Choose `kinds` by `role` from the table below. Only candidates and Directors set `output`, restricted to one folder. A candidate receives one Pilot folder like `pilot/A`. A Director receives either one Pilot folder or one revision folder like `revisions/r01`.
- Add one `sources` entry per source version. For `picture` and `sound`, omitting the field or passing `[]` allows nothing, `"all"` opens that entire stream for that version, and interval lists use integer milliseconds with inclusive start and exclusive end. At least one stream must be permitted. Optional `faces` defaults to `hidden`. Even `protagonist` still requires individual `guard exempt` decisions by the user in their terminal.

| `role` | `kinds` |
| --- | --- |
| `coordinator` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `neutral` |
| `scout` | `proxy`, `view`, `still`, `transcript` |
| `close_look` | `view`, `still` |
| `candidate` | `view`, `still`, `pilot`, `range` |
| `director` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline` |
| `audience` | `preview` |

**In your terminal**, run `workshop personal approve --run jeju` and inspect the exact model transfers. Workshop pins source versions and hashes, and any change to the list requires reviewing again. Approval unlocks only successfully tracked masked video and listed sound. Untracked or uncertain frames, holds, manual masks, and mutes remain enforced. Automated tracking can miss faces, documents, and sensitive speech. Never log list approval as full viewing. Perform direct review through `guard review` and `guard clear`. Retaining notes, materials, artwork, and templates still needs personal confirmation.

**Coordinator** · Launch workers with a neutral wait prompt. Confirm the real Orca session, Dispatch, model, and effort before binding one session to each slot. Workshop verifies consistency of provided arguments only. Bind the Coordinator to the owner session without `--dispatch`. Bind the Director to the `director` session listed in `run.json`, and assign a separate Director slot for that same session's full edit after approval 1. Replace placeholder IDs below. This candidate receives 12 silent seconds, while requesting audio separately only inside 3000–5000 ms.

```bash
workshop personal bind --run jeju --slot one --session SID --dispatch DID --model 'gpt-6.3-astra xhigh'
workshop view --run jeju --source S001 --version v1 --from-ms 0 --to-ms 12000 --slot one --silent
workshop personal share --run jeju --slot one --product P0001
```

Pass `--slot` to Personal `proxy`, `view`, and `transcribe` whenever roles hold different permissions. Dropping only `--silent` in the example includes sound solely from seconds 3 to 5 of the 12-second clip. Leaving out `--slot` builds from all locally open intervals, though delivery rejects anything beyond the role's allowance.

**Selecting and replacing the Director** · Record approval 1 in `approvals` with integer `approval` set to `1`, the chosen original Pilot product ID in `pilot`, the user's exact `text`, and a timezone-aware timestamp `at`. Map any compared neutral copy back to its original Pilot ID. Keep the same authoring session for the full edit. Before replacing a Director, revoke prior permission first. Record the handover in `transfers` with `role` set to `director`, the chosen `pilot`, session IDs `from` and `to`, the user's `text`, `at`, and `direction`. Use `keep` to require a new revision and approval 2, or `restart` to require a fresh Pilot and approval 1. Leave earlier records intact.

**Audience** · Bind a fresh session at Review once the Director has watched the whole preview, locking the newest complete preview delivered to the Director. Any repeat viewing needs separate invocation permission, a fresh session, and a new slot approval naming that exact `preview` product ID.

Rely only on confirmed deliveries. Derived artifacts must fit the slot's allowed kinds and every contributing source version, hash, interval, stream, and face permission. Audience receives only the first safe full preview. When custom art needs confirmation, the user watches the entire file and runs the identical `personal share` in their own terminal. Masters are never shared automatically. Personal rejects `guard packet`, `guard grant`, `guard release`, and `guard deliver`.

**Resume and withdrawal** · Look up the real approval ID in status. The user runs the second command solely to revoke that approval, or the last command solely to halt the entire production.

```bash
workshop guard status --run jeju
workshop guard revoke --run jeju --id A0001 --reason withdrawn
workshop personal stop --run jeju
```

Find the approval ID inside `slots`. Reuse a `placed` delivery `L` only if `active` and `reusable` are both true and the current Orca assignment matches. Status skips rehashing sources once the Run closes. Resume an identical `share` only for a confirmed release `R` awaiting delivery. Status quarantines an interrupted copy `V` left on its own. Report IDs and reasons instead of retrying uncertain outcomes, exposure, hash changes, or withdrawal. Revoke before swapping recipients and approve scope changes under new slots. Never restore withdrawn permissions or dependent artifacts. Stopping or completing approval 3 closes production and delivery while retaining status checks, withdrawals, and prior deliveries.

### Registration and first review

> **Resume only, contracts 1.1–1.3.** Contract 1.4 opens footage with [`start`](#start-a-film) and has no `ingest` or `guard` commands.

```bash
workshop ingest --run jeju --version "card copy 1" input/day2
workshop list --run jeju
workshop guard scan --run jeju
workshop guard status --run jeju
```

- In Protected mode, omitting the path registers everything under `input/`. Assign a new version name to a modified file, and include `--id S001` if its path changed too.
- Any single failure causes the command to fail, though files that succeeded stay registered. Failed entries get IDs like `F001` and reasons. Real paths live exclusively in `private/paths.json`.
- Conflicting or oblique rotation metadata leaves orientation undecided. An unknown stream start or end holds registration rather than guessing.
- `sources.json` lists IDs while `private/paths.json` is authoritative. Missing entries in `sources.json` are restored by the next command from `private/paths.json`. Processing stops on conflicting contents or when `sources.json` exists without `private/paths.json`. Never renumber or edit `sources.json` by hand. The owner must restore `paths.json` from backup. A fresh Run missing both starts normally.
- `guard scan` inspects all four right-angle orientations and prepares transcription. Every person starts masked and every span starts held. `--again` adds protection without loosening existing protection. `--no-speech` skips transcription.
- Running `guard scan --source S001 --from-ms 0 --to-ms 42000 --fine` with the Run flag rescans that span at native resolution, even after zero prior detections. Run it **before first release** whenever distant faces or reflections are possible, and for shared intervals taken from sources with a long edge above 1920. Shifted positions can withdraw delivered copies and block dependent Pilots, previews, and Masters.

In a v1.1 Run created before `pairwise-v1`, prior picture records and outputs stay held. Run `guard scan` again. Previous track IDs and fine-scan coverage are dropped, while manual masks and history stay preserved. Review the footage again, grant exceptions on the new track IDs, and clear reviewed intervals. Rebuild, release, and deliver fresh copies. To continue toward Master, build a new preview revision and obtain approval 2 again.

The sequence below shows separate user decisions in the terminal. Review the full source before clearing without an interval, and apply exemptions and mutes only to verified IDs and spans.

```bash
workshop guard review --run jeju --source S001
workshop guard exempt --run jeju --source S001 --track T0003 --from-ms 0 --to-ms 42000
workshop guard mute --run jeju --source S001 --from-ms 51200 --to-ms 52400 --reason "spoken address"
workshop guard review --run jeju --source S001 --veiled
workshop guard clear --run jeju --source S001
```

`guard review` plays the unmasked source locally with track IDs, a coordinate grid, and source milliseconds overlaid. `--veiled` previews applied protection and `--full` keeps native dimensions. Green circles mark visible people, yellow marks masked people, and red marks missed or ambiguous detections. Inspect each orientation segment individually and keep `box` and `circle` entries inside that segment. Review outputs are never releasable.

### Protection decisions

> **Resume only, contracts 1.1–1.3.** In contract 1.4, apply a [face blur](#face-blur) or set `protection` on the cut instead.

| Command fragment | Meaning |
| --- | --- |
| `guard tracks --source S` | List track IDs and appearance times |
| `guard speech --source S` | Print the unmasked transcript in the user's terminal |
| `guard exempt --source S --track T [interval] [--skin]` | Allow a protagonist's face and optionally enable skin treatment |
| `guard clear --source S [interval] [--media picture\|sound]` | Lift the hold only after complete review |
| `guard hold --source S [interval] [--media …] --reason TEXT` | Reapply a hold |
| `guard mute --source S interval --reason TEXT` | Strip sound across every use of this source interval |
| `guard box --source S [interval] --area X Y W H --reason TEXT` | Black out a region such as a document |
| `guard circle --source S --key MS,X,Y,R --reason TEXT` | Mask a missed person. Multiple points interpolate, a single point lasts up to one second or source end, and radius must be positive |
| `guard lift --decision D0001 --reason TEXT` | Cancel one earlier decision |

Optional intervals use `--from-ms` and `--to-ms`, covering the entire source when omitted. Coordinates are grid fractions from 0 to 1, with radius measured relative to picture width. Even a single `circle` point fails if it crosses an orientation change, so place two separate points on each side.

- Decisions append to `private/guard.json`. Stricter rules take effect immediately and quarantine incompatible copies. Rescanning withdraws impacted copies per source before running transcription or moving to the next source.
- Reappearing people and crossing paths get fresh, masked track IDs. Visual similarity never carries an exception forward. When a track seems to switch people, both halves receive fresh IDs, requiring a new review and exemption. Retired IDs are never reused.
- Distinct detected faces stay separate and masked even in close proximity. Multi-orientation candidates merge only when every pair matches directly. Any fragment linking two separate faces holds the whole group.
- Missed and ambiguous frames cannot receive exemptions. A partially visible circle at the frame edge still counts. Inspect `check_ms` in status for held timestamps and reasons. A previously reviewed reason alone will not reopen a hold, whereas a new person or split ID will.
- A mask touching the protagonist's face hides the protagonist as well. A face exemption confers no rights for voice, documents, or bystanders.
- `mute` spreads to clock-aligned recordings widened by the timing uncertainty margin and strips the speech from transcripts and captions too.
- Pilot, `range`, and `preview` rerun tracking at source resolution across used intervals. Newly detected faces can require another `guard review` and `guard clear`.

### Observation copies

> **Applies to contract 1.4 and resumed contracts 1.1–1.3.** Base commands (`proxy`, `view`, `transcribe`, `pts`) work in contract 1.4, and a photo outputs one JPEG. Options `--faces` and `--silent`, along with holds, mutes, and facial exemptions, apply only when resuming contracts 1.0–1.3 (and here specifically contracts 1.1–1.3). Contract 1.4 has no holds, releases, or compulsory facial clearance. Keep Skill 1.4.0 for films started with that version.

```bash
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 123000 --to-ms 131000 --faces protagonist
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 123000
```

A still photo yields a single JPEG. **Resume only, contracts 1.1–1.3:** held video turns black, held or muted audio turns silent, and any remaining holds are reported. Pass `--faces protagonist` to reveal exempted faces and `--silent` to omit sound. Transcripts drop muted and held speech with 150 ms margins on each side.

### Grant, release and deliver

> **Resume only, contracts 1.1–1.3.** Contract 1.4 assigns work via [`task`](#tasks) and has no `guard` commands, modes, grants, or releases. Keep Skill 1.4.0 for films started with that version.

These commands and the renewal sequence below apply to Protected mode. [Personal](#personal) uses `bind` and `share` instead.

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

This setup grants a named Director access through the Pilot stage only. `S002` is a photo and therefore needs `--kind still`. Leave the full edit for a [new packet](#renew-access-after-approval-1).

1. **Packet.** Bind one unique, never-reused name to a single role, model, session, and purpose. Verify enforced isolation prior to first delivery. Assign only the current output directory. Bindings cannot be edited later.
2. **Grant.** Authorize a role, actual model, session, purpose, media types, sources, intervals, and face visibility. Supported kinds are `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline`, `neutral`, and `master`. `--source all` includes every source registered at that moment.
3. **Release.** Bind one file, its hash, and its analysis version to one recipient. Pass every required `--grant` explicitly. Every contributing source must be authorized, even for a place summary containing no audio or video.
4. **Deliver.** Re-verify the hash and place a single copy at `packets/PACKET/R0001.ext`. Role, model, session, and purpose must match the packet. Each release permits one delivery only.

| 1.2 and 1.3 Protected `--output` | Result |
| --- | --- |
| `pilot/A` | Allowed |
| `revisions/r01` | Allowed only for `--role director` when `--session` matches `director` in `run.json` |
| Two output folders | Rejected. One folder per packet |
| `--output revisions` | Rejected. Granting all of `revisions` would include future revisions |
| A folder held by another active packet | Rejected, even for the same recipient |
| No output | Allowed for viewers such as Audience |

Add more grants, releases, and deliveries to the same packet whenever extra material serves the same purpose. The command does not enforce approval 1, so wait for approval 1 before assigning `revisions/r01` even for a named Director.

Every release and delivery re-reads current revocations, holds, decisions, tracks, orientation, and places. Never deliver `frames.jsonl` or `frozen/`. The user can run `play` on a Master locally, whereas giving a Master to a model requires a dedicated grant naming that exact product and hash, such as `guard grant --kind master --product P0052`. Even an identical retry needs fresh authorization.

#### Renew access after approval 1

Verify that the same Director session and its isolation remain intact. When a candidate wins approval 1, update its boundary row in the workspace record to `director` first and store that session in `run.json`. Bind a fresh packet solely to `revisions/r01`.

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

Match role, model, session, and purpose identically across packet and grant. Reuse an existing `P0001` through a fresh grant and new release ID. Re-deliver every required source span and detailed catalog entry. Request and render any Pilot artwork again inside the VM. Create a separate packet for `r02` only when needed. Keep earlier packets for the same session active because prior deliveries can support later artwork.

#### Editing within delivered limits

`pilot`, `preview`, `range`, and `cue` draw strictly from **current copies in the packet assigned to that folder**.

- Only `proxy`, `view`, and `still` deliveries unlock source usage. Transcripts, notes, excerpts, Pilots, previews, neutral copies, and timelines confer no source rights. Including audio requires delivering a proxy or view that carries it.
- Picture and sound are tracked separately. A silent copy unlocks video alone, and audio-only material unlocks sound alone.
- A masked copy keeps the protagonist hidden and disallows skin treatment. Showing a protagonist requires coverage from a `--faces protagonist` copy. Exemptions granted afterward take effect only after redelivery.
- When multiple valid picture deliveries cover the same source timestamp, the newest valid picture delivery supplies face exemptions and masks together. Audio-only copies never affect that choice. Newly added protection remains enforced, and audio absent from all copies stays muted.
- Visible-face authorization is needed only where a face is exposed. Different intervals can combine `protagonist` and `hidden` grants. Fully obscured layers and full-frame black masks do not count. Both sides of a dissolve count. Whenever a partial mask or frame edge leaves uncertainty, visible-face permission is required.
- Excerpt recipients must hold rights to the video and audio actually used plus any speech underlying lingering captions. The editor's input permissions and revocation dependencies continue applying across the entire edit.
- Omitting `--packet` selects the single assigned packet automatically. Ambiguity in earlier Runs requires an explicit choice. Once a Director is named or any packet is assigned, no edit folder may stay unassigned. Candidates always need an assigned packet. Rebuild withdrawn access through a new packet.

A Pilot or preview with no visible faces can be released without a protagonist grant. Products displaying custom artwork carry `user_check`. Before sharing them outside the authoring session, watch the full product via `play` and execute `guard release` personally (or repeat the identical `personal share` in Personal). Confirm that the drawing holds no private data, unauthorized quotes, unconfirmed dialogue, or unverified locations. This check applies to one ID and hash only and never substitutes for a grant.

In Protected mode, changing a model or session requires halting the role and revoking the old packet `K` and grants `G` via `guard revoke`. Delivered copies move to quarantine and dependent Pilots, excerpts, and previews stop working. Verify fresh isolation, create a new named packet, and run grant, release, and deliver again. The new session rebuilds the edit inside a fresh revision.

**Keep Director access open through Master review** while permission stays valid. Early revocation forces another preview and approval 2.

For notes and stories, the user reads the full text in their terminal and inputs the shown hash prefix. Pass only real, active release IDs from the author's packet. The IDs below are illustrative.

```bash
workshop note --run jeju --packet director1 --file work/film-flow/jeju/moments.md --release R0001
```

Accept only `moments.md`, `story.md`, `notes.md`, and `audience.md` inside the author's packet or assigned output folder. Only `moments.md` is permitted at the Run root. Reject JSON, other filenames, and private place names. Deliver only the verified copy kept in `private/notes/`. Register modified files again. Revoking a supporting release closes dependent notes recursively.

<a name="철회와-노출"></a>

### Revocation and exposure

> **Resume only, contracts 1.1–1.3.**

```bash
workshop guard revoke --run jeju --id R0001 --reason "recipient changed"
workshop guard exposure --run jeju --id X0001 --checked "confirmed session ended and copies quarantined"
workshop guard status --run jeju
```

Pass `--id` for a release `R`, product `P`, grant `G`, recipient binding `K`, graphic usage record `B`, or art confirmation `U`. Revoke job IDs with `gfx revoke` and material versions with `catalog revoke`. Revocation overrides approvals and caches. Pilots, excerpts, previews, and timelines store exact packet and release dependencies. Losing any dependency blocks that artifact, equivalent products, dependent neutral copies, and Master releases.

Automatic withdrawals triggered by hold, orientation, place, or tracking changes are permanent as well. Reversing a decision does not reopen them, so issue fresh releases. Interrupted deliveries close when the next command runs, except for `ingest`, `list`, or `pts`. `guard status` shows state after cleanup. Quarantined files move to `private/quarantine/`. Already-delivered files receive exposure records `X` containing hash, interval, role, model, and delivery timestamp. Report `withdrawn` right away. Recall of copies already sent cannot be guaranteed. Delete copies or notify external parties only on user direction.

Overwriting a file at the same path invalidates its delivery. Status, derivative commands, and Master finalization all check the hash. Review quarantine results through `guard status`. Return to the earliest impacted stage. Rebuild Discover copies and notes, rerun the Pilot under the same conditions for approval 1, or produce a new full revision and repeat approval 2 as needed.

<a name="pilot과-가린-비교"></a>

## Pilot and blind comparison

> **Resume only, contracts 1.1–1.3.** Contract 1.4 has no modes, packets, grants, releases, or `play` command, and Runs started with Skill 1.4.0 keep that version. For new 1.4 films, follow [Pilot to Master](#pilot-to-master).

In Protected mode with a preselected Director, [assign](#grant-release-and-deliver) only `pilot/A`, deliver the required inputs, and run `workshop pilot --run jeju --candidate A --packet director1`. Once approval 1 is recorded, [renew access](#renew-access-after-approval-1) for that same session.

When running a blind comparison, leave `director` blank in `run.json`. Have both candidates cut 60–90 second Pilots from the same event, shortening both identically when source footage is brief. Do not permit graphics, custom lettering, scene composition, skin treatment, or catalog access during comparison.

Provide each candidate only with the neutral Brief, the matching released event, shared `directing.md`, applicable command guidance, and its assigned output folder. Both sets must share exact sources, intervals, masks, and orientations. If either candidate cannot receive that identical set, hold both.

Treat both `edit.json` files as untrusted input. The Coordinator places them untouched in `pilot/A/` and `pilot/B/` and inspects sources, video, audio, photos, wording, places, and overlays against the assigned packet scope. Prior to Director selection, `pilot`, `range`, and `cue` require the folder's assigned packet. Workshop enforces [delivery limits](#editing-within-delivered-limits) both before and after selection.

When candidates receive fully masked copies, even the protagonists remain masked in both Pilots, and the comparison proceeds that way. Because neither candidate can open private previews directly, release and deliver self-viewing copies via `--kind pilot` and `--kind range`.

Personal mode uses [slot binding and sharing](#personal). The Protected workflow below leaves out the separate [grants and deliveries](#grant-release-and-deliver), which must run after creating both candidate packets and before requesting any `range` excerpts. Replace sample product IDs with the actual values returned.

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

`neutral` accepts only Pilots built in distinct sessions under their own packets. It shuffles their order, strips metadata, stores `pilot-a.mp4` and `pilot-b.mp4` exclusively under `private/neutral/PACKET/`, and returns their product IDs. The user watches them through `play`, while only the Coordinator holds the mapping file `receipts/neutral-map-PACKET.json` prior to selection.

Audience receives only the first safe full `preview.mp4` paired with a brief viewer description, and its hash must match the file the user reviewed. Under Personal mode, candidates and Audience operate in separate sessions without guaranteed blind isolation. If Audience lacks permission for any face or audio in that file, hold Review rather than substituting a different cut.

## Approval and output

> **Resume only, contracts 1.1–1.3.** Under contract 1.4, `task` and `master` write approvals and attempts automatically, so never add them manually, and modes, grants, releases, and actual playback (`play`) requirements do not exist. Keep Skill 1.4.0 for films started with that version. The final output specification at the end of this section still applies to 1.4.

Verify an excerpt with `range` before generating the full `preview`.

```bash
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000 --full
workshop preview --run jeju --rev r01 --packet director2
```

Supply `range` with either `--rev` or `--candidate` along with `--from-ms` and `--to-ms` in edit milliseconds. The commands above inspect the first 8 seconds of the earlier 10.5-second edit example. An end timestamp beyond the edit clips to the edit end. If the start lies outside the edit or produces zero frames, Workshop reports `편집 안에 있는 구간이 아닙니다.`, meaning you must pick a nonempty range inside the edit. Pass `--full` for a 1080p render and `--play` to play directly in the user's terminal. `preview` requires `--rev` and always renders the entire film. Both commands return product IDs that must go through release and delivery before any model may view them.

Running `preview` or `pilot` freezes the edit and all supporting decisions together inside one directory under `private/renders/revisions/r01/` or `private/renders/pilot/A/`. A colliding output filename in the edit folder stops execution. Assign a new revision number whenever you re-render.

| File | Contents |
| --- | --- |
| `preview.mp4` | 1280×720 viewing copy |
| `edit.snapshot.json` | Exact edit file as rendered |
| `timeline.json` | Cut placements, visible layers, and audio locations |
| `frames.jsonl` | Per-output-frame record of actual source frames and framing. Local only |
| `frozen/` | Copies of tracking, orientation, clocks, places, protection, skin regions, packet limits (`limits.json`), graphic sources and accepted renders (`graphics/`), composition data (`scene/`), fonts (`fonts/`), and graphic layout and styles (`graphics.json`). Personal mode includes batch decision IDs and source ranges. Excludes location coordinates and recipient records. Local only |
| `binding.json` | File hashes, source versions, protection state, governing releases, packet identity, displayed places, output conditions, tool versions, and binary hashes |

Models must never read files under `private/`. Only `preview.mp4` and `timeline.json` are registered as products eligible for release and delivery. For approval 2, the user checks `rev`, `product`, `binding_sha256`, and `preview_sha256` from the local `preview` JSON output, confirms the product ID watched, and sends the revision and both exact hashes to the Coordinator along with approval. Keep private files and full logs local. Pause approval if the correspondence is uncertain or if the boundary prevents sharing those values. The Coordinator never opens `private/` to look them up.

The user watches and listens from start to finish with `workshop play --run jeju --product PRODUCT_ID`. Once approved, the Coordinator appends the approval record to `run.json` and records the attempt immediately before running `master`, keeping all earlier entries intact. The JSON below illustrates the fields added.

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

Follow `references/handoff.md` from the active Film Flow skill, storing the user's exact words and timestamp for every decision. The table lists what each entry must identify, and only approval 2 carries the Workshop hash fields illustrated above.

| Decision | Identify in `run.json` |
| --- | --- |
| 1 | Chosen Pilot, creative direction, and selected Director, keeping the neutral Pilot label until selection is made |
| 2 | Revision, binding hash, preview hash, and agreed output conditions |
| 3 | Run, revision, attempt, exact path ending in `master.mp4`, and explicit confirmation that the user watched and heard that entire file |

Record each attempt as `running` before output begins, then update that same entry to `succeeded` or `failed` with a reason on failure. If status becomes `unknown`, halt and reconcile the actual outcome before starting another attempt. Retain all previous approvals and attempts.

- Set `path` to the attempt directory without a trailing slash, allowing at most one `running` attempt per Run.
- Both at startup and right before finalization, `master` rereads originals, edit, frozen files, frame table, tools, approval 2, attempt record, active revocations, holds, deliveries, and the packet. Any discrepancy blocks finalization.
- Accepted graphic outputs, outlines, and tracked targets are reused without re-running graphic code, while graphic dependencies, material and kit revocations, Director identity, and the active mode's consent record are re-checked live.
- Encoding uses the frozen snapshots under `private/renders/`. The working `edit.json` is read solely to confirm no edits occurred after approval.
- A withdrawal during encoding may let the encoder finish while still blocking Master issuance. Finalization and registration share a lock. Post-finalization withdrawal blocks sharing and reuse. Never reuse a failed attempt folder.
- Tighter protection, changed tracks or orientation inside used intervals, or altered displayed places require a new revision and a fresh approval 2.
- Keep `cache/filmvision/` intact between approval 2 and Master output because rebuilding can change executable binary hashes.
- **Record approval 3 only after the user confirms watching and hearing that exact `master.mp4` in full.** A preview, another attempt, or a partial viewing does not qualify.
- `master` does not edit `run.json`. The Coordinator records completion or failure along with the failure reason. After resolving the cause and confirming the previous writer stopped, unchanged inputs may be retried once under a new attempt ID. Ask the user before any further retry.

Applies to contract 1.4 and earlier contracts: Master output is 1920×1080 at 30 fps, H.264 8-bit SDR Rec.709 video with 48 kHz AAC audio, with original metadata and chapters omitted.

## When work stops

Operational errors start with `중단:` and return exit code `1`. Invalid commands or options return exit code `2` and name only the offending option without echoing supplied values. Never expose original paths, filenames, coordinates, or protected speech.

For an existing 1.4 film, consult [When 1.4 stops](#when-14-stops) first. Contract `1.4` removes `mode`, grants, releases, compulsory facial clearance, required `play` checks, skin treatment, and execution of new graphic code on the host, and it ignores packets, deliveries, boundary records, and user-terminal handoffs. Every entry below referencing `guard`, `personal`, `play`, packets, slots, grants, releases, boundary records, skin treatment, or a user terminal is **Resume only** (contracts `1.0`–`1.3`).

Manual packet and release commands below apply to Protected mode (**Resume only**). In Personal mode (**Resume only**), use [slot approval, binding and sharing](#personal). Column 1 keeps the exact Korean diagnostic strings emitted by the CLI so you can match terminal output. Any instruction to alter or drop an effect applies strictly to optional effects. Stop and ask the user before changing or dropping a required effect.

| Message fragment | Meaning and next action |
| --- | --- |
| 제작 모드가 없거나 다릅니다, 이미 시작했거나 기존 기록이 있습니다 | Halt and locate the original Run and owner (plus `mode` on **Resume only** contract `1.3` Runs). Never overwrite records or repeat startup. |
| 열린 턴이 없습니다, Coordinator 설정이 다릅니다 | **Resume only (contracts 1.2–1.3):** Follow [Session check](#session-check) and verify the actual chat and model before creating a Run. |
| 이미 쓴 슬롯입니다, 허락되지 않았거나 철회한 슬롯입니다 | **Resume only (Personal, contract 1.3):** Inspect current grants with `guard status` and request approval for the new scope in a fresh [Personal](#personal) slot. |
| 확인 중 원본, 목록 또는 분석이 변경됐습니다 | **Resume only (contracts 1.1–1.3):** Inspect the updated list before delivering any material. |
| 출력 폴더 하나만 적습니다, 이미 맡고 있는 출력 폴더, director 역할로만 맡깁니다 | **Resume only (contracts 1.1–1.3):** Target a single output folder or stay on the assigned packet. Never reassign the Director to work around assignment restrictions. |
| 계약 값이 없거나 다릅니다, 계약 표시가 run.json과 다릅니다, 기록이 섞인 Run | The Run conflicts with its starting contract. Have the owner inspect it without altering the version or seal. |
| 실작 허용 기록이 없습니다, allowed가 아닙니다, 이 역할, 모델, 세션이 없습니다 | **Resume only (contracts 1.2–1.3):** The user must confirm actual isolation and write the boundary record. Stop if isolation is uncertain. |
| owner에, owner와 다릅니다, 이 Run을 시작한 세션과 다릅니다, coordinator를 정확히 한 줄 | **Resume only (contracts 1.2–1.3):** Owner, Coordinator, and the sealed session must match. Locate the true owner. Limited protective and status actions stay available after opening. |
| 사용자가 정한 감독의 세션만 쓸 수 있습니다 | **Resume only (contracts 1.2–1.3):** The recorded Director must match the packet's session. Omit graphics from comparison Pilots. |
| job_id가 없습니다, 아직 들여오지 않은 그래픽입니다 | Submit and accept the graphic job before referencing its ID. |
| 이미 쓴 요청 번호입니다, 소스가 바뀌었습니다, 정의가 바뀌었습니다 | Assign a new request ID whenever inputs or definitions change. |
| 거둔 그래픽과 같은 그림입니다 | **Resume only (contracts 1.2–1.3):** Never bypass revocation by renaming artwork. Omit it or provide genuinely distinct permitted artwork. |
| 쓸 수 없는 재료 참조, 더 쓸 수 없는 제작 키트 | Check kit retirement and eligibility (plus detailed delivery and revocation on **Resume only** Runs). Obtain eligible material or draw new artwork. |
| receipt.json이 이 묶음의 결과가 아닙니다, 약속한 형식이 아니어서 | Returned files do not match the bundle or were altered. Re-render the same bundle inside a clean VM. |
| 두 칸의 공통 시각을 확인할 수 없습니다 | Align source clocks, or set `simultaneous` to `false` when the two panels show distinct moments. |
| 윤곽을 놓쳤습니다, 대상을 놓쳤습니다, 배치가 화면 밖으로 나갑니다 | Trim the interval, fix the placement, or drop the optional effect. |
| 직접 그린 그림이 보이는 결과물입니다 | **Resume only (contracts 1.2–1.3):** The user watches the output with `play`, then personally runs `guard release` (or the equivalent `personal share` in Personal mode). |
| 다른 Workshop 작업이 이 Run에 쓰고 있습니다 | Wait until the other Workshop writer finishes. |
| 먼저 guard scan으로 | **Resume only (contracts 1.1–1.3):** Run `guard scan` on the unanalyzed source first. |
| 보류 상태입니다 | **Resume only (contracts 1.1–1.3):** Review and clear the hold locally, or choose another interval. |
| 방향이 확정되지 않았습니다, 남은 원본은 | Publish `orientation.json` to confirm orientation for remaining sources. |
| 허락 범위를 벗어납니다, 허락한 원본이 아닙니다 | **Resume only (contracts 1.1–1.3):** Narrow the interval to the granted scope or ask the user for new permission. |
| 받는 사람을 정하지 않았거나 거둔 packet | **Resume only (contracts 1.1–1.3):** Have the user bind a fresh packet name. |
| 거둔 해제입니다 | **Resume only (contracts 1.1–1.3):** Issue a fresh release if the product remains valid, or rebuild it. |
| 바뀌어 다시 만들어야 합니다 | Tracking, orientation, place data, or protection (**Resume only**) changed. Rebuild or open a new revision. |
| 이 packet으로 받은 범위를 벗어난, 폴더를 맡지 않았습니다 | **Resume only (contracts 1.1–1.3):** Stop without modifying a candidate's edit or expanding access. When genuinely required, obtain permission and deliver the matching proxy or view. |
| 폴더를 맡은 packet이 여럿입니다 | **Resume only (contracts 1.1–1.3):** Pass `--packet` to identify the actual authoring packet. |
| 폴더를 맡은 packet을 거뒀습니다, 폴더를 맡은 packet이 없습니다 | **Resume only (contracts 1.1–1.3):** The user must assign an owner with `guard packet --output` and redeliver before rebuilding. |
| 이 결과물을 만든 packet을 거뒀습니다, 근거가 된 해제를 더 쓸 수 없습니다 | **Resume only (contracts 1.1–1.3):** The previous basis is invalid. Start a new revision with valid copies and repeat the corresponding approval. |
| 피부 보정을 허락하지 않았거나 | **Resume only (contracts 1.1–1.3):** The user can authorize `guard exempt --skin` and redeliver the visible face, or else omit the effect. Contract `1.4` does not use skin treatment. |
| 로컬 원본 기록이 없습니다, 로컬 원본 기록과 다릅니다 | **Resume only, 1.1–1.3.** Leave `sources.json` intact while the owner verifies or restores `private/paths.json` from backup. Contract 1.4 uses `sources.json` directly. On a mismatch stop and verify the Run, contract and original source records with the owner. Never create `private/paths.json` for 1.4 or renumber sources. |
| 고른 원본 프레임과 달라, 원본 시각이 작업 기록과 | Decode timing drifted and the output was discarded. Inspect the source with `list` and retry once. |
| 빌드한 것과 다릅니다 | The FilmVision binary changed. Rebuild its cache, and open new revisions for frozen edits. |
| 약속한 화면 수를 쓰지 못해, 약속한 길이까지 쓰지 못해 | Partial FFmpeg output was discarded. Check available disk space and retry once. |
| 이미 결과를 만든 판입니다 | Preserve the existing result and select a new number. |
| 편집 폴더에 결과와 같은 이름의 파일이 | Investigate the conflicting file, never adopt it as output, and select a new number. |
| 동결한 값과 다른 것이 있습니다, 동결한 글꼴, 동결한 장면 합성이 | The edit, source, font, system, tool, or scene composition changed after freezing. Open a new revision and redo approval 2. |
| 원본 내용이 등록한 버전과 다릅니다 | Restore the exact registered file or register a new version. |
| FilmVision을 빌드하지 못했습니다 | Verify Swift and macOS. Never proceed without protection. |
| 실행 실패 | Resolve the reported tool error and retry once. |
| 사용자가 자신의 터미널에서 | **Resume only (contracts 1.1–1.3):** Hand this step off to the user's own terminal. |

A clean exit code never replaces human review of picture and sound.

## Earlier contracts

The following procedures resume contracts `1.0`–`1.3` only. Keep the recorded version and owner. Omit `mode` and Personal records for `1.0`–`1.2`. For a remake, see [resuming an earlier contract](../docs/legacy.md).

### v1.3.0

Retain skill `1.3.0`, workflow `v7`, contract `1.3`, engine `5`, and the stored `mode`. Set the edit contract in `edit.json` to `"1.3"`. Follow every **Resume only** procedure for permissions, approvals, and deliverables.

### v1.2.0

Retain skill `1.2.0`, workflow `v7`, contract `1.2`, and engine `5`. Keep enforced isolation, the user's boundary record, and the existing packet workflow. Keep `"1.2"` in both `boundary.json` (`workshop_contract`) and `edit.json` (`contract`).

### v1.1.0

Applies when `skill_version` is `1.1.0`, `workflow` is `v7`, `workshop_contract` is `1.1`, and `engine` is `4`. Protection, releases, approvals, and deliveries otherwise follow the **Resume only** procedures in this reference, with three differences:

- Set the `edit.json` contract to `"1.1"`.
- Omit `gfx`, `catalog`, `graphics`, `composites`, graphic overlays, and caption or place `id` and `style_ref`. Registered transparent PNG and MOV assets remain supported.
- Never add `boundary.json` or `contract.json`, because their presence indicates mixed contracts and halts work. Isolation must still be enforced.

### v1.0.0

Applies exclusively to Runs with `skill_version` `1.0.0` that lack newer contract fields and `private/`. Retain engine `"3"` behavior, as mixed records halt execution. Because tracked person masking is absent, never use this version for a new project requiring protection.

| Item | Legacy behavior |
| --- | --- |
| Commands | Supports only `ingest`, `list`, `proxy`, `view`, `pts`, `transcribe`, `pilot`, `preview`, `range`, `neutral`, and `master`. An `ingest` path is required. Newer options, including `--faces hidden`, are rejected. |
| Output | Returns project-scoped paths. Stores cache under `cache/RUN_ID/`, with previews and frozen data under `pilot/CANDIDATE/` and `revisions/r01/`. |
| Registration | Holds sources with conflicting rotation metadata. Stores oriented dimensions and the relative original path in `sources.json`. |
| `edit.json` | Omits `contract`. Defaults output to 1920×1080 at `30000/1001`. Supports the legacy `music` field, and omits `speed`, `cadence`, `zoom`, `skin`, `titles`, and caption speech fields. |
| `neutral` | Writes two files inside `packets/PACKET/`. |
| Approval 2 | Records `approval`, `rev`, `engine`, `edit_sha256`, `preview_sha256`, the full returned `sources` object, `text`, and `at`. |
| Attempt | Records `rev`, `attempt`, `status`, `edit_sha256`, and `path`. |

## External boundaries

Workshop operates strictly offline. It rejects URLs, playlists, symbolic links, and any path outside permitted directories, and it never uploads or publishes files.

- **Contract 1.4:** The user's request authorizes work on the footage they named across the roles in the [task table](#tasks), bounded by any recorded `limits`. Extra charges and publication require a separate user decision.
- **Contracts 1.1–1.3 (Resume only):** Local work permission never authorizes transfers. Approve every material and model pairing individually, and Workshop places approved copies strictly in local packets.

## Limits

- Vision can miss reflections, people turned away, distant faces, and crowds. In contract `1.4`, inspect every requested blur in the final framing. Under contracts `1.1`–`1.3` (**Resume only**), hold footage until locally reviewed or approved under Personal mode. Crossings and tracking gaps can split IDs, requiring repeated decisions.
- **Resume only (contracts 1.1–1.3):** Terminal prompts cannot separate human operators from models. In Protected mode, the runtime must enforce the isolation described in `guard packet`.
- **Resume only (contracts 1.1–1.3):** Skin treatment applies strictly to faces (contract `1.4` does not use skin treatment). Across contracts, supply your own place data and confirm its usage terms.
- Supported inputs are MOV, MP4, M4V, M4A, MKV, WebM, WAV, FLAC, JPEG, and PNG. Convert MP3 to WAV and HEIC to JPEG before registration, keeping in mind that conversion can strip location metadata.
- Only the first video stream and first audio stream per file are used, and nonsquare pixels are rejected. Any error line emitted by `ffmpeg` or `ffprobe` invalidates the output, including on partially damaged media.
- Long edits can leave over 1 GB of PCM audio per hour inside `private/cache/`. Clearing the cache also deletes observation copies and excerpts, forcing regeneration.
- **Resume only (contracts 1.1–1.3):** Losing one delivery can block unrelated results, so fine-scan large sources with a long edge above 1920 pixels before the first release. Across all contracts, FFmpeg's final frame counts and durations check length alone, so inspect the actual content directly.
- The CLI, VM rendering, and scene composition have not been confirmed on a real film with this version. The updated FilmVision passed a Swift release build on a Mac, yet its runtime behavior and visual quality remain unproven. Timing, tracking, and Core Image orientation are still uncertain. On **Resume only** Runs (contracts `1.1`–`1.3`), check circle placement on the first real source with `guard review --veiled`.
- Inspect excerpts for transparent edge color, Korean font rendering, hair and hand outlines, and crowd tracking. Contract `1.4` runs no new graphic code on the host, while early code checks cannot isolate graphics or catch hidden text and likenesses. Both VM execution and human inspection are essential, and receipts are unsigned.
- Separate 9:16 delivery, stabilization, external LUTs, target LUFS normalization, object occlusion, and background restoration are not supported.

## Keep reading

[Reading observations](../docs/observation.md) · [Cuts and timing](../docs/editing.md) · [Offline renderer](renderer/README.md) · [Recovering a local job](../docs/recovery.md) · [Earlier contracts](../docs/legacy.md)

## Contract 1.6

Release 1.5.7 keeps its existing rules. Contract 1.6 uses engine 7 and palette 4 for new starts. session --inherit reads the current main chat settings and availability. Require paired sources, matching Orca entry rules and a supported Orca host. Require audio routes only for verified operations. Preserve every existing Run and owner.

Follow [listening](COVERAGE.md) and [delivery](BALANCED.md) for new task actions. restrict accepts stop (task IDs) and reason. An empty list blocks external transfers. The same owner can stop during settings changes if identity and the open turn still match. Cancel only after confirmed termination.

usage_delta takes task (owner or assignment ID) and items. Each item carries provider, at, response_id, input, output and cache_read. For cumulative reports replace response_id and counts with start and before/after objects containing the three counts. Count each provider/session response once. Optional complete_until and active_intervals record the reporting boundary and complete activity interval pairs. A worker result can include a usage_delta array and both fields. Include time zones. Owner remaining_s supplies analysis, edit, masks, render, review and repair seconds. See preview in task --budget and --metrics for waits, listening estimates and subtotals. Missing roles leave the total unknown.

Contracts 1.6, 1.7, 1.8, 1.9 and 1.10 use palette 4. See [EFFECTS](EFFECTS.md#palette-4) for captions[].phrases, captions[].avoid, graphics[].preset, video.camera and video.retime. Use [BALANCED](BALANCED.md#palette-4) for Beat and delivery_ready additions. Brief requirements and direction elements also accept retime.

Optional listen_status page is a zero-based integer. It limits pending to twelve rows, retaining full counts, status and event decisions. Use next_page until null only as needed. Restart on basis or evidence change. Omit page for the full response.

Optional phase_intervals on usage_delta or result is a list of [phase, start, end] with zoned timestamps inside the task. Use ingest, discovery, listening, model_wait, approval_wait, dispatch_wait, editing, rendering, review, repair. Use empty items when reporting timing alone via usage_delta. Report observed intervals only. Retries merge. They do not mark token reporting complete. preview.phases and preview.since_choice_phases report observed_s (including recorded renders and quota_wait), union_s and unattributed_s. Categories overlap. A gap is not necessarily idle.

### Orca and audio modes in 1.6

For new Runs, session --inherit reports local_analysis separately from verified_source and verified_output. Unsupported verified modes block the Brief with audio_route_unavailable. supported also requires the paired start switch. Bind the open Codex root turn and workspace. Require a live Orca worker session for the same Run and Dispatch, project, model and effort at observation. Reject unknown identities. No verified audio adapter is registered.

Brief source_mode and output_mode are independently fixed to local (default) or verified. Local uses existing authorized observations without sending WAV or PCM. A local review records actual playback reported by a person or directly observed on an authorized output, never a tool receipt. Verified requires a matching host return and separate permissions. Do not silently switch modes. Keep Palette 4, both blind edits, three decisions, all file checks and the final user's watch and listen confirmation in either mode. See COVERAGE and BALANCED below their 1.6 headings.
