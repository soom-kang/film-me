# Reading an observation

**English** · [한국어](observation.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Under contract `1.4`, assigned sessions inspect media with `.venv/bin/python -m workshop observe`, reading bounded PNG frames, 100 ms loudness blocks, and optional transcripts or WAVs from `observation.json`.

[Three targets and time bases](#three-targets-and-time-bases) · [CLI examples and 48-image split](#cli-examples-and-48-image-split) · [JSON fields and statuses](#json-fields-and-statuses) · [Errors, stop conditions, and next step](#errors-stop-conditions-and-next-step)

![Workshop returns a path to observation.json and samples for one authorized interval.](figures/observation.svg)

[Full size](figures/observation.svg) · [HTML source](figures/observation.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

## Three targets and time bases

Chat users never run `observe`. Workshop checks Orca's session ID against the task. Only the owner may omit `--task` during initial `prepare` (after any Scout or Close look tasks close). Workers pass `--task` once `session` is recorded.

Intervals use half-open `[from_ms, to_ms)` integer ms (max 30 s). Picture defaults to `1` fps (`1`–`24` fps) with `ceil(duration_ms × fps / 1000) <= 48` (`1`–`2` fps for events, `5`–`12` for reactions, brief `24` fps bursts).

| Target | `clock` | Scope |
| --- | --- | --- |
| `--source ID` | `source` | Owner, Scout, Close look, Director. Assigned version and separate `picture`/`sound` ranges. Photos need `"picture": "all"`, `--from-ms 0` |
| `--edit` | `edit` | Director's `edit.json`. Media fits assigned `sources` or `base` cuts (no direct `base` source access). `range` offsets from first frame |
| `--preview` | `edit` | Fresh Audience on latest preview (`"base": "revisions/r01"`, no `cuts`/`sources`). Edit, preview, hashes must match. Read once |

## CLI examples and 48-image split

In `S001`, someone asks "이제 갈까?" ("Shall we go now?") before a delayed laugh. Without a Director, the Coordinator samples `[10000, 14000)` at `12` fps (48 frames). Five seconds at `12` fps (`[10000, 15000)`) must split at 4 s into `[10000, 14000)` and `[14000, 15000)`. Placed at edit time 2 s, `--edit` inspects `[2000, 6000)`.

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

In `S001`, the Coordinator separates "이제 갈까?" in `sound.transcript.segments` from the delayed expression in `picture.frames` inside `pilot_only` notes, without guessing vocal tone or laugh sound.

## Errors, stop conditions, and next step

Frames never equal continuous playback, and created files never prove inspection. Failed extraction or changed inputs publish no group. Fix tool errors and retry once. Stop on changed, expired, or `unknown` tasks (including an `unknown` peer Pilot). Hold dependent submission when required evidence is missing while independent cuts continue, report gaps, and record verified facts in `moments.md`.

## Keep reading

[What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/main/docs/observation.md) · [Inputs each session can open](models.md) · [Moment notes](../style/MOMENT.md) · [Workshop CLI and edit.json](../workshop/README.md#observe)
