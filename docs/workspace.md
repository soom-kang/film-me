# Where Film Me keeps your work

**English** · [한국어](workspace.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.7

<a id="restore-a-changed-source"></a>
<a id="steps-for-an-older-run"></a>
<a id="실작-허용-기록"></a>

Keep originals in `input/`, film records in `work/film-flow/RUN_ID/` and deliveries in `output/film-flow/RUN_ID/`. The `cache/` folder contains both rebuildable intermediates and separately staged models.

**Keep the YuNet model, license and approval record under `cache/models/`.** Workshop does not download replacements during production. Follow the [model terms](../workshop/FACES.md) when moving to another Mac.

<a id="in-a-new-film"></a>
<a id="protect-the-sources"></a>

## Folder structure

Film Me 1.5.7 uses workflow `v8`, contract `1.5` and engine `7` without `mode`. For 1.4.0 and 1.4.1, keep the [v7 layout](../workshop/README.md#version-14).

Each Director's assignment folder (`pilot/NAME/` or `revisions/rNN/`) holds `observations/ID/`, `story.md` and the revision handoff file `handoff.json`. Find a sheet in `sheet.jpg` when generated and exact times in `observation.json`. Workshop manages the private source and edit receipts. Leave receipts and observation folders in place when resuming a survey.

```text
input/                                 Read-only originals
workshop/README.md                     Command and edit reference
workshop/kit/                          Distributed kit and examples
workshop/renderer/                     Offline render VM files
workshop/materials/                    Local materials excluded from Git
media/sfx/vlog/                        Default local WAVs for new films, sources, shortlist and listening page
style/                                 Directing notes
research/references/                   Optional reference cards
cache/                                 Intermediates and separately staged local models
work/film-flow/RUN_ID/                 Per-film records and edits
  brief.md                             Named sources, direction, and limits
  run.json                             Sealed contract and run state
  sources.json                         Source IDs, paths and versions
  observations/                        Initial owner observation bundles
  moments.md                           Observed ranges and gaps
  tasks/                               Coordinator task JSON files
  packets/                             Assigned notes and survey records
  receipts/                            Anonymous Pilot comparison maps
  pilot/NAME/                          A separate edit and scene notes for each Director
  revisions/r01/                       Full edit.json, moments.md and coverage.json
  private/observations/                Receipts for source observations
  private/edit-survey/                 Receipts for edit surveys
  private/renders/PLACE/PROFILE/ID/    Preview and optional detail/ files
  private/extracts/PLACE/PURPOSE/ID/   Internal or user-scoped extracts
  private/neutral/PAIR/                Anonymous copies and public timetable
  private/snapshots/                   Director draft bindings
  private/sfx/                         Run-specific copies of permitted WAVs and catalog entries
output/film-flow/RUN_ID/r01/a01/       Numbered master output folder
  master.mp4                           Delivered film file
```

Worker observations live under `observations/` inside each assigned output directory. See [Reading observations](observation.md) for the returned path and time base.

<a id="resume-a-run"></a>

## Retention, resumption, and when to stop

Keep `input/` unchanged and backed up yourself. Changing a source file invalidates only cuts that used it, along with their frame times, effects, cached files, renders, and downstream approvals, while unrelated scenes remain intact. Keep `work/film-flow/RUN_ID/` to resume an active film with its original owner, workspace, version, and contract. Before `start`, only `brief.md` belongs in that folder, and `tasks/` is created afterward. Keep approved model files and notices in `cache/models/`. Workshop cannot download replacements.

Finished edits, previews, and deliverables are never overwritten. In the delayed-laugh scene on `S001`, asking for a longer pause after `r01` leaves `revisions/r01/` and `output/film-flow/RUN_ID/r01/a01/master.mp4` untouched while creating `revisions/r02/` and `r02/a01/master.mp4`. Saying "Make it again from the same footage" waits until open requests finish or cancel, then starts a new Run ID with `--restart`, carrying forward only permitted paths and recorded `direction_notes`.

Stop before editing `run.json`, moving originals, overwriting rendered folders, or guessing a damaged contract. Changing a version inside `run.json` never upgrades a Run. Next, keep `input/` read-only, retain `work/film-flow/RUN_ID/` until final acceptance, and ask in chat to resume or restart.

<a id="resume-only-contracts-1013"></a>
<a id="folder-layout"></a>
<a id="personal-workspace"></a>
<a id="boundary-record"></a>
<a id="create-the-record"></a>
<a id="changing-roles"></a>
<a id="stop-conditions"></a>
<a id="relay-requests"></a>
<a id="render-vm-boundary"></a>
<a id="permissions-and-retention"></a>

## Resume only for contracts 1.0–1.3

This section applies only to Runs started before v1.4.0. Never create modes, boundary records, consent files, or release packets for a 1.4 or 1.5 film.

### Production permission records

Earlier Runs continue only with their original skill version, owner, and workspace, and Runs older than contract 1.0 stay in their original environment. Contracts 1.0–1.2 have no `mode`, while contract 1.3 keeps its recorded `protected` or `personal` mode without switching. Under contract 1.2 and contract 1.3 `protected`, the user maintains `private/boundary.json` (never read or written by models), while `private/guard.json` and `packets/` track released copies. Under contract 1.3 `personal`, user consent stays in `private/personal.json` and the Coordinator writes only an ID-based proposal in `work/film-flow/RUN_ID/personal.json`. Never copy either file over the other or add `boundary.json`.

## Keep reading

[Privacy and transfer limits](privacy.md) · [Recovering a local job](recovery.md) · [Earlier contracts](legacy.md)
