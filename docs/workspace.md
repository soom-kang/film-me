# Where Film Me keeps your work

**English** · [한국어](workspace.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

<a id="restore-a-changed-source"></a>
<a id="steps-for-an-older-run"></a>
<a id="실작-허용-기록"></a>

Film Me keeps read-only originals in `input/`, rebuildable files in `cache/`, per-film records in `work/film-flow/RUN_ID/`, and final files in `output/film-flow/RUN_ID/`. You work in chat while Workshop and assigned sessions manage these folders. Git excludes footage, photos, transcripts, directing material, and reference cards.

![Maps read-only originals, rebuildable cache, per-run records, and final outputs with what to keep for resumption.](figures/workspace.svg)

[Full size](figures/workspace.svg) · [HTML source](figures/workspace.html)

<a id="in-a-new-film"></a>
<a id="protect-the-sources"></a>

## Folder structure

A new release 1.4.1 film uses skill `1.4.1`, workflow `v7`, contract `1.4`, and engine `6` with no `mode`, no permission records, and no released media copies in `packets/`.

```text
input/                                 Read-only originals
workshop/README.md                     Command and edit reference
workshop/kit/                          Distributed kit and examples
workshop/renderer/                     Offline render VM files
workshop/materials/                    Local materials excluded from Git
style/                                 Directing notes
research/references/                   Optional reference cards
cache/                                 Rebuildable intermediate files
work/film-flow/RUN_ID/                 Per-film records and edits
  brief.md                             Named sources, direction, and limits
  run.json                             Sealed contract and run state
  sources.json                         Source IDs, paths and versions
  observations/                        Initial owner observation bundles
  moments.md                           Observed ranges and gaps
  tasks/                               Coordinator task JSON files
  packets/                             Worker notes only in 1.4
  receipts/                            Anonymous Pilot comparison maps
  pilot/A/                             Assigned Pilot story.md and edit.json
  revisions/r01/                       Assigned revision story.md and edit.json
  private/renders/                     Rendered Pilot and full preview files
output/film-flow/RUN_ID/r01/a01/       Numbered master output folder
  master.mp4                           Delivered film file
```

Worker observations live under `observations/` inside each assigned output directory. See [Reading observations](observation.md) for the returned path and time base.

<a id="resume-a-run"></a>

## Retention, resumption, and when to stop

Keep `input/` unchanged and backed up yourself. Changing a source file invalidates only cuts that used it, along with their frame times, effects, cached files, renders, and downstream approvals, while unrelated scenes remain intact. Keep `work/film-flow/RUN_ID/` to resume an active film with its original owner, workspace, version, and contract. Before `start`, only `brief.md` belongs in that folder, and `tasks/` is created afterward. Files in `cache/` can be rebuilt by Workshop.

Finished edits, previews, and deliverables are never overwritten. In the delayed-laugh scene on `S001`, asking for a longer pause after `r01` leaves `revisions/r01/` and `output/film-flow/RUN_ID/r01/a01/master.mp4` untouched while creating `revisions/r02/` and `r02/a01/master.mp4`. Saying "Make it again from the same footage" waits until open requests finish or cancel, then starts a new Run ID with `--restart`, copying only the named source paths and `brief.md`.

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

This section applies only to Runs started before v1.4.0. Never create modes, boundary records, consent files, or release packets for a new 1.4 film.

### Production permission records

Earlier Runs continue only with their original skill version, owner, and workspace, and Runs older than contract 1.0 stay in their original environment. Contracts 1.0–1.2 have no `mode`, while contract 1.3 keeps its recorded `protected` or `personal` mode without switching. Under contract 1.2 and contract 1.3 `protected`, the user maintains `private/boundary.json` (never read or written by models), while `private/guard.json` and `packets/` track released copies. Under contract 1.3 `personal`, user consent stays in `private/personal.json` and the Coordinator writes only an ID-based proposal in `work/film-flow/RUN_ID/personal.json`. Never copy either file over the other or add `boundary.json`.

## Keep reading

[Privacy and transfer limits](privacy.md) · [Recovering a local job](recovery.md) · [Earlier contracts](legacy.md)
