# Opening and registering footage

**English** · [한국어](ingest.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

Workshop opens only named paths under `input/` or this Run’s `assets/`. Originals stay read-only and local during registration. In **1.5**, unreadable, unsupported and damaged inputs stay on the [survey list](../workshop/COVERAGE.md#sources) until resolved or explicitly excluded by the user.

After registration, [survey the assigned ranges](observation.md). The Director still needs to review the material and record keep or drop decisions after samples are issued.

[Earlier 1.4 registration diagram](figures/ingest.svg) · [HTML source](figures/ingest.html)

## Reconstructing capture time

File order, copies, modification times and track PTS cannot establish a date on their own. Films started with 1.6.0 retain local stream time hints with provenance, precision, offset and conflicts. A timestamp may describe export. Compare absolute times only with explicit offsets. Align devices in notes only for stretches anchored by a shared action or sound. Preserve the source clocks.

Keep departures before arrivals across date changes. Clothing and light alone cannot prove simultaneity. An independent scene with uncertain order can stand without a date. Do not share precise times without permission, locations, device identifiers or raw tags.

In 1.6.0 registration exposes `audio_stream_count` and the first sound's `tracks.sound.stream`. Parsed `creation_time` hints include local time, UTC offset, precision and conflict. Keep them local by default. Only [explicit sharing grants](../workshop/COVERAGE.md#listening) enable a source's `capture_hint` in observation replies. Compact pages report `capture_hints` once per revision. Resolve conflicting clocks through events.

## Path limits and start commands

Chat users name footage in chat and never run commands, register files, or edit JSON. Only the Coordinator chat runs `.venv/bin/python -m workshop start` from the root once Orca confirms `gpt-6.3-astra xhigh`.

```bash
.venv/bin/python -m workshop start --workflow v8 --run jeju input/jeju
.venv/bin/python -m workshop start --run jeju
.venv/bin/python -m workshop start --run jeju input/jeju/day3
.venv/bin/python -m workshop start --workflow v8 --run jeju2 --restart jeju
```

- Use relative paths inside `input/` or this Run's `assets/`. Symbolic links are not followed.
- Before `start`, `work/film-flow/RUN_ID/` may hold only `brief.md`. Create `tasks/` afterward and never edit `run.json` or the contract seal manually.
- Omitting paths reconnects (`"resumed": true`) without re-sending work. Adding a path ingests new clips or picks up changed files.
- For a new user request, `--restart` uses a fresh ID. It can reuse the specified inputs of a 1.4 or 1.5 predecessor and any recorded `direction_notes`. Reconfirm the allowed paths first. It carries over no edits, approvals, or permissions, and stops while prior tasks or outputs remain open or `unknown`.

Use `--workflow v8` for new Runs in a matching 1.5 environment. Resume 1.4.0 and 1.4.1 projects on their original versions, workspaces, owners and seals.

## Automatic IDs, versions, and changes

1.5 assigns an ID such as `S001` and version such as `v1` after checking the entire file with SHA-256. If permission covers only a portion, request a separate permitted file. The response lists track clocks, duration and orientation. Paths and source hashes remain local. A different payload under the same name advances the version, even if size and modification time match. A temporary read failure holds the affected input without declaring a replacement. Reopen that path after repair.

1.4 retains its metadata-only checks and the previous path and excluded-count response. An identical size, location and timestamp can hide replacement in that contract.

## Start reply branches and failures

| Field | Meaning | Coordinator action |
| --- | --- | --- |
| `inputs.sources` | Registered usable files | Keep for Discover and tasks |
| `inputs.changed` | Updated ID (`v2`) | Re-check dependent work |
| `inputs.ask` | Aliases for ambiguous or unreadable inputs | Clarify only the affected inputs |
| `inputs.failures` | Unresolved items, including unsupported files | Restore or replace the input, or record the user's explicit exclusion and reason |
| `inputs.available` | Usable file count | At `0`, ask for other footage |
| `notice` | One-time provider notice | Share once without waiting for consent |

## Example and stop conditions

With three usable clips, one damaged file and an unreadable folder, the Coordinator can assign the confirmed clips first. Both unresolved items stay visible as aliases. The owner checks [coverage](../workshop/COVERAGE.md#report) after repair. A recovered file contributes its actual tracks once.

Stop dependent work when the only available source or a required scene is missing. Preserve independent observations. A blocked Coordinator or unfinished predecessor must be resolved before starting. Apply user restrictions and record the Brief before assignment.

## Keep reading

[Reading observations](observation.md) · [Workspace and records](workspace.md) · [Recovering a local job](recovery.md)
