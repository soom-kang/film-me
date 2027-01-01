# Source time and edit time

**English** · [한국어](editing.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

Speech and picture meet when `edit.json` maps source PTS ranges onto absolute edit milliseconds at 25 fps. Source timing slices each recording, and edit timing aligns picture, sound, and captions.

![Source PTS intervals map onto edit milliseconds so picture, location sound, and captions align at a cut.](figures/editing.svg)

[Full size](figures/editing.svg) · [HTML source](figures/editing.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

## From events to edits

The [palette 3 handoff](../workshop/BALANCED.md#story-handoff) links each real event to individual edit moments. Reconstruct sequence from capture clues, conversation and movement. Leave uncertain order open. Explain any editorial move and identify where the story returns. Review the complete permitted picture and audio scope, then recover missed exchanges or late reactions. Preserve breaths and trailing words whenever they carry the story.

Connect arrival at each major destination and first display in a single visit. Changes inside the same shop share a pin. A return after another event starts a new visit. Introduce the destination again on arrival in the main story after a teaser. Verify the same branch's name and address separately using permitted evidence. If uncertain about the address, show only the name. Use a broader area or omit a private location. Follow the actual reaction or object with annotation and graphics. Keep audio evidence for speech tails and laughter through quiet holds.

## Source time and edit time

Set `contract` to `"1.6"` for new films (keep `"1.5"` for 1.5 Runs), `output` to `{"width":1920,"height":1080,"fps":"25/1"}` and `music` to `[]`. Keep 30 fps only for existing 1.4 edits. Each cut needs `id`, `source`, and `video` or `audio`. Use half-open intervals (`[start,end)`) and the [1.5 face fields](../workshop/FACES.md) when applicable.

- Source time selects video and audio using `in_pts`, `out_pts`, and `time_base`, never average fps. Speech anchors (`speech_in_ms`, `speech_out_ms`) use source milliseconds.
- Edit time sets `place_ms` for video, audio, and stills (`duration_ms`), plus `in_ms` and `out_ms` for captions, titles, subtitles, headings, diary lines, place names, overlays, and protection.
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

- Keep speech at `"1/1"`. Use `video.speed` of `"1/2"` or `"5/12"` on picture-only inserts. The latter requires exact 60 fps and aligned endpoints. Sixty frames play for 2.4 s.
- Set `video.cadence` to 25 or omit it. One frame spans 40 ms and 1,920 samples per channel at 48 kHz. The optional 12.5 fps proxy shows globally even frames. Never halve the timestamps or audio. Check [effects and sound](../workshop/EFFECTS.md) on the edit clock.
- Overlapping audio mixes. Audio supports `gain_db` (−60 to 12), `fade_in_ms`, `fade_out_ms`, and `low_boom` (`"mild"`). Add 10–30 ms fades against clicks, leave `music` empty, and repeat cut-level `protection` `mute` wherever muted speech recurs.

The Director's `snapshot` or `face-track` reply lists edit intervals with no source sound clip under `unplaced_sound_ms`. Check both sides for a deliberate pause or missing ambience. Effects can still play. Keep these intervals separate from `shortfall_pts` for missing source samples and check the [surveyed mix and actual output](observation.md) separately.

## Captions tied to audible speech

Point `audio_cut_id` to the active sound cut. Run `workshop cue` to convert source milliseconds to edit milliseconds with a 0.3 s tail.

```bash
workshop cue --run RUN_ID --rev r01 --cut Q01-C02 --from-ms 10200 --to-ms 11400
```

Show the caption on the first edit frame at or after speech begins. Keep it visible through speech and for another 0.2–0.5 s. The 0.2 s window starts at the end of speech. A shorter tail is allowed if the next caption at the same `position` (`bottom` or `top`) starts by that deadline or the edit ends first. Do not overlap captions at one position. Use at most two lines.

## Where to cut after a line

Watch until the listener looks away or the laughter settles. Trim repetition and restore the preceding exchange if the reason for the laugh disappears. At a change of place, carry the last words over a wide view and a small action, or bring the new location sound in early. Give a change of feeling its original pause before deciding on a transition.

Use `cue` only for speech. Animate the [title, subtitle and arrival heading](../workshop/EFFECTS.md#kinetic-type) as separate entries. Fix the pin in place after the heading clears. Put [bottom diary lines and reactions](../workshop/EFFECTS.md#cut-accents) on main picture cuts at absolute edit times. Leave time on the view after a diary line. If 12.5 fps misses a move or reaction, render and inspect the entire edit at 25 fps before delivery. Keep sync speech at normal speed and reactions in order when [shaping a reversal](../workshop/EFFECTS.md#timing).

## When to stop and next step

Stop and fix `edit.json` if no source frame sits within 0.1 s of `in_pts`, an unknown field fails, or `cue` reports `muted` as `true`. Exclude muted speech, its 150 ms margin, and `[확인 필요]` lines. `video.skin` and `guard` are resume only.

The Director reviews the edit in order with `survey --edit --compact` and uses `observe --edit` for changed joins and brief reactions. Fix issues from the [story checks](delivery.md#story-checks) before handoff. The Coordinator checks the actual file after adoption and render.

## Keep reading

[Reading observations](observation.md) · [Blurring a face](face-blur.md) · [Graphics and compositing](graphics.md) · [Workshop CLI and edit.json](../workshop/README.md)
