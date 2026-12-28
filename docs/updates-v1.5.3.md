# Film Me v1.5.3 release notes

December 28, 2026 · [한국어](https://github.com/soom-kang/film-me/blob/v1.5.3/docs/updates-v1.5.3.ko.md) · [Film Flow v1.5.3](https://github.com/soom-kang/film-flow/releases/tag/v1.5.3)

**Workshop tells you where to resume an interrupted survey.** If a source changes, check the assignment before continuing. Revisiting material can now require less transcript text and fewer repeated face calculations.

## Resume an interrupted survey

| Situation | Response and next step |
|---|---|
| Temporary read error during issuance | If permissions and inputs still match, check `completed` and first-page `skipped`. Resume with the same `cursor` at the failed `offset`. |
| Page check failed after issuance | For `phase:page_check`, reopen at `page_offset` after repair under unchanged conditions. Keep valid receipts and files. |
| Source replaced during issuance or a page check | Even before the register updates, `source_changed` sets `replan_required:true`. Workshop withholds paths and returns `completed_count`. Discard the old `cursor` and check the revision, assignment and limits. |

## When the last part of a sound track is unreadable

Compare `shortfall_pts` with adjacent windows and retry once with sound only and a different start within the grant. The `tail_ms` hint rounds the missing end interval outwards. It appears only in the response, preserving existing receipts and Pilot sample comparisons.

When the user explicitly excludes the affected sound tails, an eligible first full-film survey can [narrow the same Director's assignment](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/BALANCED.md#sound-tails). Valid opening requests remain usable when the audio starts late. Reissue mixed observations that overlap excluded sound and pictures that refer to them directly or indirectly, using current permissions.

## Revisit material with less repetition

- The selected Director can compare pictures and sound separately with `survey --compact --compare`. An exact transcript match with full coverage in the adopted base can appear as `same_as`. The current `observation.json` keeps the text.
- Within the same assignment, `face-track` can reuse resolved cuts when the layout, source frames, masking conditions and confirmations still match. Inspect every proposed manual mask frame at 25 fps and check the actual output.
- `coverage --compact` reports pending counts from adopted records without opening media. It returns `review` even when all records are present, or `blocked` if a blocking condition applies. Run full `coverage` before handing off the full film.

## Installation and measurement

Pair Film Me and Film Flow 1.5.3 for new work with workflow v8, contract 1.5 and engine 7. Resume existing films with their original versions and sessions.

Face events in `task --metrics` distinguish reuse within an assignment (`reused_face_cuts`) from cuts carried over from an adopted base (`reused_cuts`). Use provider reports for token counts. The planning budgets include waits and retries. Allow up to two hours for a ten-minute film and aim for four hours with a five-hour ceiling for a one-hour film. Actual savings and end-to-end times for this release remain unmeasured.

[Setup](https://github.com/soom-kang/film-me/blob/v1.5.3/docs/getting-started.md) · [Survey contract](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/COVERAGE.md) · [Face review](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/FACES.md)
