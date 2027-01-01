# Film Me v1.6.0 release notes

January 1, 2027 · [한국어](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/updates-v1.6.0.ko.md) · [Film Flow v1.6.0](https://github.com/soom-kang/film-flow/releases/tag/v1.6.0)

## Starting a film

Follow [setup](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/getting-started.md) with sibling `film-flow` and `film-me` 1.6.0 checkouts. New Runs use workflow v8, contract 1.6, engine 7 and palette 4. Resume existing films with their original versions, workspace and sessions.

Preserve the hidden `.agents` directory and its project link. The included Scout plugin configuration alone cannot confirm audio receipt.

## [Direction and production](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/creative-direction.md)

- Track listening spans by source revision and stream. Apply an explicit second-track exclusion only to the named versions before their first plan.
- Palette 4 adds phrase motion, caption avoidance, graphic presets, camera moves and retiming.
- Separate technical checks from listening for each output, including extracts and detail files. Silence approval cannot clear a required sound cue.

## Workshop changes

Use `captions[].phrases`, `captions[].avoid`, `graphics[].preset`, `video.camera` and `video.retime` in the [edit specification](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/EFFECTS.md#palette-4). Small local Pilots can use each Director’s own [survey evidence](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/COVERAGE.md) without a separate Scout. [Output review](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/BALANCED.md#palette-4) requires `piece_index` when a range matches more than one extract.

Use `task --metrics --compact` for reported usage. Analysis, waits, editing, rendering and review can overlap. Incomplete usage totals remain unknown.

## Listening and approvals

Source and output modes each default to `local`. Analyze the entire requested scope and listen to ambiguous exchanges and linked reactions. Keep full listening for `full`. The current Orca adapter cannot confirm `verified` receipts, so those requests pause. No audio transfer permission is granted by installation.

Disclose technically reviewed files that remain unheard. Keep three decisions. Choose a Pilot, approve the screening bundle with its details, then accept the latest Master after watching and hearing it in full. Production time and token savings remain unmeasured.
