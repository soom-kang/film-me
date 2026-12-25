# Files across the nine stages

**English** · [한국어](workflow.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

<a id="the-harbor-film"></a>
<a id="one-message"></a>
<a id="two-pilots"></a>
<a id="let-the-waves-carry-the-cut"></a>
<a id="a-little-lighthouse"></a>
<a id="the-full-preview"></a>
<a id="the-final-file"></a>
<a id="step-by-step"></a>
<a id="choosing-a-director"></a>
<a id="who-watches-first"></a>
<a id="graphics-inside-the-edit"></a>
<a id="when-to-go-back"></a>
<a id="resume-only-contracts-1013"></a>
<a id="stage-by-stage"></a>
<a id="observation-and-comparison"></a>
<a id="graphics-and-changes"></a>

Film Me `1.4.1` (workflow `v7`, Workshop contract `1.4`, engine `6`) splits files across four folders. Originals stay read-only in `input/` or this Run’s `assets/`, while rebuildable intermediates live in `cache/`. Notes, edits, and private previews sit in `work/film-flow/RUN_ID/`, and exports land in `output/film-flow/RUN_ID/`. Nine stages mark changes without a new session per stage.

![The Director turns moments.md into a story and edit.json. Workshop renders master.mp4.](figures/workflow.svg)

[Full size](figures/workflow.svg) · [HTML source](figures/workflow.html)

## Stage inputs and outputs

Users give paths, limits, and three approvals in chat, without running commands or editing JSON. The Coordinator runs Workshop, adopts results, and keeps one writer per folder inside `work/film-flow/RUN_ID/`.

| Stage | Input | Saved files or state |
| --- | --- | --- |
| 1 Brief | Chat paths, goals, limits | `brief.md` with pre-observation limits |
| 2 Ingest | Source paths | `sources.json` tracks source IDs and versions. The reply reports exclusions |
| 3 Discover | `observe --source` | `observation.json` and samples under `observations/`, intervals and gaps in `moments.md` |
| 4 Story | `brief.md`, `moments.md` | `story.md` (chosen Director) or neutral facts |
| 5 Pilot | Story or neutral facts | `edit.json` in `pilot/A` (and `pilot/B` when comparing), adopted results, `private/renders/pilot/A/preview.mp4`, private `receipts/` map for a comparison, Approval 1 |
| 6 Edit | Pilot direction, footage | Rough `edit.json` in `revisions/r01` (`observe --edit`) |
| 7 Polish | `revisions/r01` rough edit | Final `edit.json`, adopted result, `private/renders/revisions/r01/preview.mp4` |
| 8 Review | Adopted full preview | Approval 2 on preview, or chat revision |
| 9 Master | Approved revision, no model task | `output/film-flow/RUN_ID/r01/a01/master.mp4`, Approval 3 |

Workshop stores the contract, tasks and decisions in `run.json`. For `observe`, resolve the returned `path` from the assigned output directory or, for the initial owner observation, the Run root. Open only the files named in the reply.

## Trace of one scene

In a hypothetical clip, one person asks "Shall we go now?" and another laughs a moment later. With a small folder and no Director selected, the Coordinator samples `S001` `[10000, 14000)` ms at `12 fps`, logging transcript and expression separately in `moments.md` as `pilot_only` without guessing tone. Assigned together with identical slices and indirect audio data, both candidates write `edit.json` in `pilot/A` and `pilot/B`. After adopting both, the Coordinator renders each `preview.mp4`, keeps `receipts/neutral-map-compare1.json` private, and shows only anonymized copies in chat.

After Approval 1, the chosen Director places that 4-second clip at normal speed at `[2000, 6000)` ms in `revisions/r01`, and the Coordinator renders `private/renders/revisions/r01/preview.mp4`. After `r01` approval, requesting a longer reaction leaves `revisions/r01` fixed. The Coordinator opens `revisions/r02` from `revisions/r01` for Approval 2 and exports `output/film-flow/RUN_ID/r02/a01/master.mp4` by default, adding subtitle files, chapters, or short cuts only on request.

## Stopping points and next steps

The Coordinator stops before rendering when start checks fail, required footage is missing, an essential scene or effect lacks evidence, or a result is un-adopted. It preserves `brief.md` and earlier files, ignores late results, and keeps rendered folders fixed. If a source changes, only dependent timings, effects, cache, renders, and approvals expire, and re-checks start at `Pilot` or full preview.

For chat changes, the Coordinator opens a new revision for Approval 2, or returns to Approval 1 if direction changes. If master export fails or changes before acceptance, the Coordinator fixes the cause and runs `a02`, since each attempt works once. The Coordinator shares the exact path and discloses if nobody has watched the file. Acceptance of that Master in chat completes the film. No proof of viewing is required.

## Keep reading

[From brief to Master](https://github.com/soom-kang/film-flow/blob/main/docs/workflow.md) · [Opening footage](ingest.md) · [Cuts and timing](editing.md) · [Delivery and acceptance](delivery.md)
