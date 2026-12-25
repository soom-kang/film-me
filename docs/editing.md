# Source time and edit time

**English** · [한국어](editing.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Speech and picture meet when `edit.json` maps source PTS ranges onto absolute edit milliseconds at 30 fps. Source timing slices each recording, and edit timing aligns picture, sound, and captions.

![Source PTS intervals map onto edit milliseconds so picture, location sound, and captions align at a cut.](figures/editing.svg)

[Full size](figures/editing.svg) · [HTML source](figures/editing.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

## Source time and edit time

Contract `1.4` outputs `1920x1080` at `"30/1"` fps with half-open intervals (`[start, end)`). Cuts need only `id`, `source`, and `video` or `audio`. Unknown fields stop processing, and comments belong in `note`.

- Source time selects video and audio using `in_pts`, `out_pts`, and `time_base`, never average fps. Speech anchors (`speech_in_ms`, `speech_out_ms`) use source milliseconds.
- Edit time sets `place_ms` for video, audio, and stills (`duration_ms`), plus `in_ms` and `out_ms` for captions, titles, overlays, and protection.
- Omit `video` or `audio` for J-cuts and L-cuts. Later pictures sit above earlier ones, and picture overlap sets `dissolve` length.

## Mapping S001 across a cut boundary

In the scene where someone asks `"이제 갈까?"` and the other smiles during `S001` `[10000, 14000)` (PTS from `0`), setting `place_ms` to `2000` places those 4 s at edit `[2000, 6000)` after the prior shot.

| Element | Fields | `S001` 10–14 s at edit 2–6 s |
| --- | --- | --- |
| Video | `in_pts`, `out_pts`, `time_base`, `place_ms` | `6000`, `8400`, `"1/600"`, `2000` |
| Audio | `in_pts`, `out_pts`, `time_base`, `place_ms` | `480000`, `672000`, `"1/48000"`, `2000` |
| Caption (`"이제 갈까?"`) | `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `in_ms`, `out_ms` | `"Q01-C02"`, `10200`, `11400`, `2200`, `3700` |

To follow it with the first two seconds of `S002`, place that shot at edit time 6 s. The two intervals touch without overlapping.

## Speed, cadence, and location sound

For each output frame, Workshop picks the last actual source PTS at or before the target instant.

- `video.speed` defaults to `"1/1"` or takes `"1/2"` for picture only (fitting 60 fps clips and repeating frames at 30 fps), with audio placed at normal speed.
- `video.cadence` takes `24`, `25`, or `30` (default). Use `30` for speech or pans. At `24` one frame in five repeats, and at `25` one in six repeats.
- Overlapping audio mixes. Audio supports `gain_db` (−60 to 12), `fade_in_ms`, `fade_out_ms`, and `low_boom` (`"mild"`). Add 10–30 ms fades against clicks, leave `music` empty, and repeat cut-level `protection` `mute` wherever muted speech recurs.

## Captions tied to audible speech

Point `audio_cut_id` to the active sound cut. Run `workshop cue` to convert source milliseconds to edit milliseconds with a 0.3 s tail.

```bash
workshop cue --run RUN_ID --rev r01 --cut Q01-C02 --from-ms 10200 --to-ms 11400
```

Show the caption on the first output frame at or after speech begins. Keep it visible through speech and for another 0.2–0.5 s. The 0.2 s window starts at the end of speech. A shorter tail is allowed if the next caption at the same `position` (`bottom` or `top`) starts by that deadline or the edit ends first. Do not overlap captions at one position. Use at most two lines.

## When to stop and next step

Stop and fix `edit.json` if no source frame sits within 0.1 s of `in_pts`, an unknown field fails, or `cue` reports `muted` as `true`. Exclude muted speech, its 150 ms margin, and `[확인 필요]` lines. `video.skin` and `guard` are resume only.

Next, the Director checks consecutive ranges and changed joins with `observe --edit`, then the Coordinator adopts `edit.json` and renders the preview for user chat review.

## Keep reading

[Reading observations](observation.md) · [Blurring a face](face-blur.md) · [Graphics and compositing](graphics.md) · [Workshop CLI and edit.json](../workshop/README.md)
