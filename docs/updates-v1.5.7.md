# Film Me v1.5.7 release notes

December 30, 2026 · [한국어](https://github.com/soom-kang/film-me/blob/v1.5.7/docs/updates-v1.5.7.ko.md) · [Film Flow v1.5.7](https://github.com/soom-kang/film-flow/releases/tag/v1.5.7)

**Record which source intervals the listener heard before editing and check how each major visit and reaction appears in the output.**

## Listen before editing

- For Pilots alone, cover the shared event end to end. For a full film, listen to all permitted source audio first. On expansion, hear only the remaining intervals where earlier evidence is still valid.
- Workshop matches confirmed audio returns to the listener’s recorded spans and reports gaps. Transcripts and levels help locate words and pauses. The Director separately decides what to keep.
- Sending audio requires separate permission. If the Coordinator cannot verify actual audio returns on the host, report `audio_return_unavailable` and hold editing. [Listening and source decisions](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/COVERAGE.md#listening)

## Places and reactions

- Pin the place name at the upper left when the story moves to a major destination. Add the verified public address of that branch in a smaller line below it. Verify each value separately and omit private or uncertain addresses.
- Combine a quick zoom, an expressive word and impact lines with a surprised look. Keep `accents[]` separate from spoken captions and clear of faces and hands. [Pins and accents](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/EFFECTS.md#story-lettering)
- The Director records visits and beats in `handoff.json`. The Coordinator checks readability, framing returns, speech tails and laughter in each Pilot, full film and detail file. [Output checks](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/BALANCED.md#story-output)

## Setup and comparisons

Pair Film Me and Film Flow 1.5.7 for new films with palette 3. Workflow v8, contract 1.5 and engine 7 stay the same. Keep palette 2 and the original installation for films started with 1.5.6.

`task --metrics --compact` distinguishes listening time, gaps and replay. Compare [elapsed time and tokens](https://github.com/soom-kang/film-me/blob/v1.5.7/docs/workflow.md#accounting) only across equivalent scopes and accounting rules. This release includes no measured production savings or host-specific listening results.
