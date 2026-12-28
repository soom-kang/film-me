# Film Me v1.5.2 release notes

December 28, 2026 · [한국어](https://github.com/soom-kang/film-me/blob/v1.5.2/docs/updates-v1.5.2.ko.md) · [Film Flow v1.5.2](https://github.com/soom-kang/film-flow/releases/tag/v1.5.2)

**Review footage in batches and reuse matching picture samples and face tracks on revisions.** Workshop can recover eligible render failures by retrying the affected segment while preserving the edit.

## Work saved during editing

| Task | Changes in v1.5.2 | Checks that remain |
|---|---|---|
| Surveying sources | Request up to 12 windows per `survey` page, each up to 30 seconds and 48 frames. Start with chronological sheets. | Open individual pictures for unclear line endings, reactions, joins and masks. Record a keep or drop decision across every permitted interval. |
| Revisiting a cut | The same Director can omit previously viewed samples from a sheet when the source revision, actual timestamp and PNG content match. Picture and sound have separate caches. | Recheck permissions, retain evidence for this revision and assess sound separately. |
| Sampling an edit | On simple spans, apply framing, masks and captions only to the frames needed for sampling. | Process complex spans with effects that depend on surrounding frames in full. Check the encoded file separately. |
| Checking masks | Carry over eligible cuts from the same Director's latest adopted `balanced` revision. Group unresolved cuts for the owner. | Recheck changed revisions, picture permissions, framing, resolution or mask conditions. Inspect displayed frames and the actual masking in the new output. |
| Handing off the edit | The Director can write the snapshot ID, placements and detail ranges once in `handoff.json`. | The Coordinator matches the file to the current draft. Completion and adoption are both required. |

For a simple ten-second span sampled twice per second, Workshop composites 20 pictures. It produces 250 frames for the same span at 25 fps. This comparison describes **compositing work for that sample**. Measuring total time and token savings requires a full production.

## Recovering an interruption

- **Interrupted survey** · Check completed windows and skipped sources. Continue at the recorded offset with the same settings. Only matching receipts and observations count toward comparison and local totals.
- **Missing source sound** · Adjacent survey windows overlap by 2 ms within the permitted audio range. `shortfall_pts` lists requested intervals that did not return samples. If reads keep stopping at the same point, retain the gap as unverified. Exclusion requires a user decision.
- **Gaps in the sound edit** · `unplaced_sound_ms` identifies intervals without a source sound clip. Check whether a pause is intentional. Review effects and output levels separately.
- **FFmpeg exit 244** · Workshop retries a plain picture span longer than 60 frames once in pieces of at most 60 frames. Scene composites and graphic overlays are excluded. The edit and sound mix stay intact. Check the joins recorded in `recovered_segments` on the actual output.

## Reading time and usage

`task --budget` reports elapsed time from the initial request through first Master delivery and the time left to the next checkpoint. The planning ceiling is two hours for a ten-minute film. A sixty-minute film has a four-hour goal and a five-hour ceiling. Approval waits and retries count. This release has no measured end-to-end result yet.

Read totals with `task --metrics --compact`. Omit `--compact` to investigate assignments and attempts. Count source and edit samples issued, samples viewed and model-reported usage separately. Local counts exclude receipts that cannot be reconciled and flag them in `unverified_receipts`.

Read input, output, cache reads and cache writes according to each provider's definitions. `all` covers assigned workers. The Coordinator's initial source observations appear under `owner_source`. The report excludes Coordinator tokens. Missing values remain `unknown`. These figures alone cannot establish a share of a weekly allowance.

## Compatibility

For new films pair Film Flow and Film Me **1.5.2** with workflow `v8`, contract `1.5` and engine `7`. Existing films keep their original versions, workspace and sessions. Originals stay read-only. Film-specific restrictions govern any material that may reach model providers.

[Setup](https://github.com/soom-kang/film-me/blob/v1.5.2/docs/getting-started.md) · [Workshop reference](https://github.com/soom-kang/film-me/blob/v1.5.2/workshop/README.md) · [Workflow and timing](https://github.com/soom-kang/film-flow/blob/v1.5.2/docs/updates-v1.5.2.md)
