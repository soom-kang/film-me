# Opening and registering footage

**English** · [한국어](ingest.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

During Ingest, Workshop opens only the named paths under `input/` or this Run’s `assets/`. It gives readable files an ID and a version and skips damaged or unsupported files. Originals stay read-only. No model views the footage at this stage.

![Routes each candidate file to a registered ID and version, a targeted path question, or an excluded count.](figures/ingest.svg)

[Full size](figures/ingest.svg) · [HTML source](figures/ingest.html)

## Path limits and start commands

Chat users name footage in chat and never run commands, register files, or edit JSON. Only the Coordinator chat runs `.venv/bin/python -m workshop start` from the root once Orca confirms `gpt-6.3-astra xhigh`.

```bash
.venv/bin/python -m workshop start --run jeju input/jeju
.venv/bin/python -m workshop start --run jeju
.venv/bin/python -m workshop start --run jeju input/jeju/day3
.venv/bin/python -m workshop start --run jeju2 --restart jeju
```

- Use relative paths inside `input/` or this Run's `assets/`. Symbolic links are not followed.
- Before `start`, `work/film-flow/RUN_ID/` may hold only `brief.md`. Create `tasks/` afterward and never edit `run.json` or the contract seal manually.
- Omitting paths reconnects (`"resumed": true`) without re-sending work. Adding a path ingests new clips or picks up changed files.
- `--restart` uses a new Run ID and copies only `brief.md` (omitting paths requires a contract `1.4` predecessor). It carries over no edits, approvals, or permissions, and stops while prior tasks or outputs remain open or `unknown`.

Runs started on `1.4.0` retain their recorded version under contract `1.4`, and Workshop checks the original seal on resume.

## Automatic IDs, versions, and changes

Usable files receive automatic IDs (`S001`), versions (`v1`), and metadata (`path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, `turn_clear`). Workshop tracks changes via disk location, file size, and modification time. A changed file keeps its ID, becomes `v2` in `inputs.changed`, and blocks `v1`. Swapping a file with identical location, size, and timestamp goes unnoticed, while a reboot or remount can trigger a change. Changes expire only dependent cuts, caches, outputs, and later decisions.

## Start reply branches and failures

| Field | Meaning | Coordinator action |
| --- | --- | --- |
| `inputs.sources` | Registered usable files | Keep for Discover and tasks |
| `inputs.changed` | Updated ID (`v2`) | Re-check dependent work |
| `inputs.ask` | Ambiguous or unreadable paths | Ask about those paths only |
| `inputs.excluded` | Unsupported or damaged files | Skip and report the count |
| `inputs.available` | Usable file count | At `0`, ask for other footage |
| `notice` | One-time provider notice | Share once without waiting for consent |

## Example and stop conditions

Suppose a user asks to edit `input/jeju` (three valid clips, one damaged file) plus an unclear folder `day2-extra`. `start` registers `S001` through `S003` (`v1`) in `inputs.sources`, counts `1` in `inputs.excluded`, and puts `day2-extra` in `inputs.ask`. The Coordinator relays `notice` once, reports `1` skipped file, and asks only about `day2-extra`.

Stop whenever `inputs.ask` needs an answer, `inputs.available` is `0`, a required scene is missing, or `start` blocks on an unconfirmed Coordinator session or active `--restart` predecessor. Once usable sources register and restrictions sit in `brief.md`, move to Discover.

## Keep reading

[Reading observations](observation.md) · [Workspace and records](workspace.md) · [Recovering a local job](recovery.md)
