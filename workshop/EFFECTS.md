# Effects and local sound in contract 1.5

**English** · [한국어](EFFECTS.ko.md) · [Workshop edit contract](README.md)

These fields apply to 1.5 only. Use the original contract when resuming an earlier Run. Both Pilot directors and the director of a combination cut use the same built-in presets and permitted sound IDs. The director chooses the timing, words and framing.

## Edit clock

Keep `output` at `{"width":1920,"height":1080,"fps":"25/1"}` and `music` at `[]`. Picture and sound intervals include their start and exclude their end. An edit frame spans 40 ms or 1,920 samples per channel at 48 kHz. The optional 12.5 fps preview displays globally even edit frames after compositing. An odd boundary on a standalone file keeps that file at 25 fps. Audio always follows the edit clock.

- Use original PTS and `time_base`. Set `video.cadence` to 25 or omit it. `video.speed` defaults to `"1/1"`. Use `"1/2"` or `"5/12"` only for inserts without simultaneous audio on that cut. The latter requires consecutive source frames exactly 1/60 s apart and frame-aligned endpoints. Sixty frames take 2.4 s. Keep speech at real speed.
- Use ordinary cuts from the same event for cutaways. Place the incoming or outgoing audio independently for J and L cuts. `transition` accepts `cut` or `dissolve` across a real picture overlap. Use `video.fade_in_ms`, `video.fade_out_ms` and [Zoom](README.md#zoom) on the edit clock.

## Text and graphics

Keep the [caption timing](README.md#captions) rules and supply confirmed locations in `titles[].text`. Caption and title times are absolute edit milliseconds. The following fragments assume that the audio cut starts at both source and edit time zero.

```json
{
  "captions": [
    {"text":"지금 열어 볼까?", "emphasis":"지금", "motion":"pop",
     "in_ms":400, "out_ms":2000, "audio_cut_id":"c07",
     "speech_in_ms":400, "speech_out_ms":1700}
  ],
  "titles": [{"text":"협재 해변", "pin":true, "in_ms":0, "out_ms":2000}]
}
```

| Field | Allowed values and checks |
| --- | --- |
| `captions[].emphasis` | One nonempty phrase appearing exactly once on one line. Workshop highlights those characters. |
| `captions[].motion` | `none`, `rise-small`, `soft` or `pop`. The caption can move while a word is highlighted. Choose motion here or on the referenced style. Allow 400 ms of reading time after motion or for static emphasis. |
| `titles[].pin` | Boolean, default `false`. Draws the built-in vector pin beside a stationary upper-left title for at least 800 ms. Keep the default left alignment and top margin. Exclude this title from composites. |
| `graphics[]` for Pilot and combination | Only `id`, `engine:"type"`, `preset` (`plain`, `aside`, `place`), `font:"local-ko-01"` and a named `motion` as above. Link by `style_ref`. Custom overrides, motion arrays, overlays, composites and graphic code are unavailable. |

Check the actual line breaks, contrast, place spelling and motion at playback size. Review both sides of every overlap, including all masks. The six built-in demonstrations work locally. Additional artwork for a full edit follows the [offline VM procedure](renderer/README.md). Workshop sends 25 fps jobs for 1.5 and retains 30 fps jobs for earlier contracts. The VM renderer hash and returned stream must match. Hold the affected effect if the compatible VM is unavailable. Never run the bundle on the host.

## Local sound permissions

The Coordinator records permitted IDs in `brief.sfx_ids`. An empty list permits no sound effects and needs no catalog. An authorized local curator verifies the source and rights, then places the following regular, single-link files inside `work/film-flow/RUN_ID/private/sfx/`. No audio ships with the project.

| File | Required contents |
| --- | --- |
| `catalog.json` | `version` equal to integer `1` and an `assets` array. Exactly one row per allowed ID. |
| `<asset_id>.wav` | 48 kHz stereo 16-bit PCM WAV, 1–5,000 ms. Each file, including the catalog, is limited to 1 MiB. |

Each asset row requires a safe `asset_id`, a short public `purpose`, nonempty local `source` and `license` references, `scope:"film"`, `approved:true`, `expires` (inclusive local date `YYYY-MM-DD` or `"never"`) and the lowercase SHA-256 of the WAV in `sha256`. Use `film` only when permission covers the Run's permitted model observation, comparison, previews and Master delivery. Keep the underlying rights evidence private. Workshop checks declarations, expiry, content hashes and audio format. The curator is responsible for confirming the actual terms.

Both candidates receive the IDs, purpose, available duration and settings through their assignment. Keep private records, paths and the other director's work out of it. The palette digest covers the presets, pin, approved rows and sound hashes. A changed asset, missing permission or silent cue stops the affected output. Correct the catalog and renew the assignment when its basis changes.

## Sound placement and review

The following top-level fragment illustrates placement. `paper_01` is an example ID and requires an actual permitted recording.

```json
{
  "music": [],
  "sfx": [
    {"cut":"c07","asset_id":"paper_01","start_ms":640,"duration_ms":320,"gain_db":-12}
  ]
}
```

`sfx` defaults to `[]`. Every cue starts inside a picture cut, uses the beginning of the WAV and ends within the edit. Use integer `start_ms` ≥ 0 relative to the cut, positive integer `duration_ms` within the available duration and `gain_db` from −60 to 0. Only an ID can select a sound. A tail may cross a cut or a one-minute mix boundary. This example starts 30,720 samples after the cut's first frame and plays 15,360 samples per channel.

Workshop mixes dialogue, location sound and cleared cues together. It does not render separate comparison mixes or judge audio quality automatically.

Listen for each cue’s timing and tail and for the end of the line or laugh in the actual output. Lower or replace a cue that masks dialogue. Hold the interval if a required effect is uncertain. When only mix preference remains, record the listening time in the [handoff](BALANCED.md).
