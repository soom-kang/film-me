# Effects and local sound in contract 1.10

Apply [1.10 discovery](COVERAGE.md#review-first) first. Inherit other 1.6 rules. Resume each earlier film on its original contract.

**Local 1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use contract `1.10` in edit.json. Apply [1.10 discovery](COVERAGE.md#review-first) before 1.6 rules.

**English** · [한국어](EFFECTS.ko.md) · [Workshop edit contract](README.md)

Keep the rules below for existing 1.5 films. The 1.6 contract inherits these rules with the [palette 4 changes](#palette-4). Use the original contract when resuming an earlier Run. Both Pilot directors and the director of a combination cut use the same built-in presets and permitted sound IDs. The director chooses the timing, words and framing. **Runs started on 1.5.6 or 1.5.7** support `diary[]`, `reactions[]` and speech-only `kick` and `bounce` from both Pilots onward. Keep the palettes of 1.5.0–1.5.5 and the original placement of existing `aside` styles.

<a id="story-lettering"></a>

## Location pins and accents in palette 3

Use these two forms in 1.5.7. Omit them in 1.5.6 and earlier. Use global 25 fps edit time with exclusive ends.

- After the arrival heading clears, add one `titles[]` entry to the main picture cut containing its first frame. Supply `pin:true, id, visit_id, text, in_ms, out_ms`. Optionally include `style_ref` and a permitted public `address`. Use one line each for the name and address without line breaks or controls. Keep this single title clear of other titles. The first line stays fixed and the optional smaller address sits underneath. Record evidence for each value and explain omissions in the [visit handoff](BALANCED.md#story-handoff).
- On the 1920×1080 canvas the icon sits at (72,62) and the left-aligned name at (122,60). The default name size is 48. Round the address to 80% of that size and leave a gap of 8 below the name height. Each line has a maximum width of 1690. Keep at least 20 continuous uncovered frames for a name or 75 with an address. Shorten only redundant, verified regional information. Retain the street and number. Hold the visit if it cannot be shown accurately.
- On a main picture cut, each `accents[]` entry has `id, text, in_ms, out_ms, center, motion`. Use one line of 1–8 characters after NFC and whitespace normalization for a sound word, mimetic word or reaction mark. Keep invented speech, speakers, speech timing, locations and reflections out. Give `center` as two ratios in 0–1 from the upper left. Use `snap` settling at 160 ms or `rebound` settling at 240 ms. Fit 16–30 frames inside the cut on 40 ms boundaries with at least ten consecutive readable frames after motion.
- Separate accents from one another, diary lines, scene composites and overlapping main pictures. Type stays in screen space. Inspect eyes, mouths, hands and pins through camera motion. Keep the existing exception for simultaneous `shake` and `impact`. Use only permitted sounds and timing. Animated speech belongs in `captions[]` and reflection in `diary[]`.

## Edit clock

Keep `output` at `{"width":1920,"height":1080,"fps":"25/1"}` and `music` at `[]`. Picture and sound intervals include their start and exclude their end. An edit frame spans 40 ms or 1,920 samples per channel at 48 kHz. In 1.5.7 only the full `balanced` feedback copy offers 12.5 fps. It displays globally even edit frames after compositing. Use 25 fps for odd frame counts or if a required visual window would disappear. Audio always follows the edit clock.

- Use original PTS and `time_base`. Set `video.cadence` to 25 or omit it. `video.speed` defaults to `"1/1"`. Use `"1/2"` or `"5/12"` only for inserts without simultaneous audio on that cut. The latter requires consecutive source frames exactly 1/60 s apart and frame-aligned endpoints. Sixty frames take 2.4 s. Keep speech at real speed.
- Use ordinary cuts from the same event for cutaways. Place the incoming or outgoing audio independently for J and L cuts. `transition` accepts `cut` or `dissolve` across a real picture overlap. Use `video.fade_in_ms`, `video.fade_out_ms` and [Zoom](README.md#zoom) on the edit clock.

## Text and graphics

Keep the [caption timing](README.md#captions) rules and distinguish speech, diary lines, titles and places below. Caption and title times are absolute edit milliseconds. This excerpt shows just the speech and fixed pin entries. Audio starts at both source and edit time zero. The preceding arrival heading clears at edit second four, when the pin appears.

```json
{
  "captions": [
    {"id":"reply", "text":"지금 열어 볼까?", "emphasis":"지금", "motion":"pop",
     "in_ms":400, "out_ms":2000, "audio_cut_id":"c07",
     "speech_in_ms":400, "speech_out_ms":1700}
  ],
  "titles": [{"id":"beach", "text":"협재 해변", "pin":true, "in_ms":4000, "out_ms":6000}]
}
```

| Field | Allowed values and checks |
| --- | --- |
| `captions[].emphasis` | One nonempty phrase appearing exactly once on one line. Workshop highlights those characters. |
| `captions[].motion` | Choose `none`, `rise-small`, `soft`, `pop`, `kick` or `bounce`. Set `kick` and `bounce` directly on speech only. Specify other motion on either the caption or its style once. A phrase may change color while the whole caption moves. Leave 400 ms after motion or for static emphasis and check real reading time. |
| `titles[].pin` | Boolean, default `false`. Keep the [upper-left pin](#story-lettering) visible for at least 800 ms with a name alone or 3 seconds with an address. Keep the default left alignment and top margin. Exclude this title from composites. |
| `graphics[]` for Pilot and combination | Only `id`, `engine:"type"`, `preset` (`plain`, `aside`, `place`), `font:"local-ko-01"` and `motion` (`none`, `soft`, `rise-small`, `pop`). Link by `style_ref`. Custom overrides, motion arrays, overlays, composites and graphic code are unavailable. |

Check the actual line breaks, contrast, place spelling and motion at playback size. Review both sides of every overlap, including all masks. Built-in treatments work locally. Additional artwork for a full edit follows the [offline VM procedure](renderer/README.md). Workshop sends 25 fps jobs for 1.5 and retains 30 fps jobs for earlier contracts. The VM renderer hash and returned stream must match. Hold the affected effect if the compatible VM is unavailable. Never run the bundle on the host.

<a id="speech-and-diary-lines"></a>
<a id="diary"></a>
<a id="kinetic-type"></a>

## Moving type from the main title to a reaction

**The whole item moves together**, even across two lines. Give each key line a unique `id` for handoff. Use separate entries and edit intervals for sequential text. Put `text`, `in_ms`, `out_ms` and `pin:false` in each unpinned `titles[]` entry. Point `style_ref` to an `id` in top-level `graphics[]`. Set `motion` on that `engine:"type"` style. A direct `motion` field on `titles[]` is invalid. The pairings below use `font:"local-ko-01"`.

| Reading order | Edit and movement | Check in the actual output |
| --- | --- | --- |
| Main title → subtitle | After the teaser, raise the title with `plain` and `rise-small` on a separate title shot. Clear it, then introduce a smaller subtitle with `place` and `soft` only when it adds context. | Both entries are unpinned. `place` sets the look only. Verify `effect:"title"` against the main title ID, words and time. Subtitles and headings also qualify as title candidates. Diary entries are excluded. |
| Scene or arrival heading → place | Cue a short `plain` heading with `rise-small` or `pop` on a transition action. Clear the arrival heading, then put `pin:true`, `visit_id`, the verified public name and any confirmed public `address` on a separate entry. | Check `location` against the fixed upper-left pin and name. Let the viewer read the name once. Keep motion styles off the pin. |
| Speech → listener’s expression | Bind lower `captions[]` to `audio_cut_id` and source `speech_in_ms` and `speech_out_ms`. Time with `cue`. Use `emphasis` to color the phrase and a motion such as `pop` to animate the whole caption. | Check `caption` for the phrase accent and `kinetic` for spoken caption movement separately. Motion in `titles[]` counts toward neither. Check the end of the line and the reaction. |
| View → diary line → view | Place the speaker's reflection in [`diary[]`](#cut-accents) on a main picture cut. Workshop draws `( 자막내용 )` at bottom center. | Record speaker, basis, item ID and edit times in `story.md`. Leave room to return to the view and credit only `diary`. |

Keep **all `titles[]` intervals separate across the entire edit**. Each entry allows two lines and 80 characters. Clear it at `out_ms`. The next entry can start at that boundary. Preserve [speech timing](README.md#captions) and move headings or diary lines if they compete with dialogue.

At 25 fps, allowing 400 ms after the last motion requires at least 15 frames from entry for `soft`, 16 for `rise-small` or `kick`, 17 for `pop` and 18 for `bounce`. Keep the fixed pin continuously readable for at least 20 frames (800 ms) with a name alone or 75 frames (3 seconds) with an address. Shorten the wording or extend the view if reading still feels rushed. See [wording for each scene](../docs/creative-direction.md#kinetic-type) and [evidence for a diary line](../docs/creative-direction.md#diary).

Use `kick` for a decisive line. It peaks at 80 ms, recoils and settles at 240 ms. For repeated calls, `bounce` makes a large jump and a smaller one and settles at 320 ms. Both lines move together. Choose a shorter motion or another spoken phrase if time is tight. In 1.5.7 a `kinetic` check must overlap a changing pose on the speech caption. A still reading hold alone earns no motion credit.

<a id="cut-accents"></a>

## Diary lines and reactions on a main picture cut

In 1.5.7, put optional `diary` and `reactions` lists directly on `sequences[].cuts[]`. Every entry requires a unique `id` across the edit, including sequence IDs, and integer `in_ms` and `out_ms` on the **absolute edit clock**. Align to 40 ms. Keep the full half-open interval inside the visible cut. Omit both lists on audio-only cuts and overlays. Use only the fields below and keep notes in `story.md`.

**`diary[]`** requires `text`. Optional `motion` accepts `soft` (default, at least 15 frames) or `none` (at least 10). Enter one or two nonempty lines without enclosing parentheses. Workshop trims each line, encloses the whole thought in one pair with a single inner space on each side, and checks 80 characters including the line break and a safe line width. Both lines share the default speech font and bottom-center baseline. Internal parentheses stay intact. Separate it from all `captions[]` including speech carried from adjacent cuts, all `titles[]` including pins, and every other diary entry. Omit speech references, `style_ref`, position and pin. Keep audible self-talk and narration in `captions[]`.

**`reactions[]`** requires `kind` and the geometry below. Optional `strength` accepts `bold` (default) or `light`. Bold increases stroke width, ray reach or camera movement. Points are final-screen width and height fractions `[x,y]` from the top left, each in 0–1. `radius` is a fraction of screen height greater than zero and at most 0.5. Both fill and outline of `impact` and `ring` extend outside this clear circle. Increasing strength preserves the inner space.

| `kind` | Length at 25 fps | Geometry and movement |
| --- | --- | --- |
| `shake` | 6–10 frames | No geometry. Two decaying swings within the current view. The first and last frames retain their original framing. |
| `impact` | 6–14 frames | Rays spread out from a clear area defined by `center` and `radius`. |
| `arrow` | 10–40 frames | Draw quickly from `tail` to a distinct `tip` pointing at the object. |
| `ring` | 10–40 frames | Draw a hollow circle around `center` at `radius` and hold briefly. |

- Use one visible main layer. Keep clear of overlapping dissolve frames and `composites[]`. Only one `shake` and one `impact` may coincide. Shake also excludes fixed protection masks, overlays and framing with empty margins.
- `shake` adds at most 4% magnification within the current zoom window. Meet the `video.zoom` peak separately. Mask in source space before moving the view, then draw shapes, text and pins, followed by topmost protection. Recheck [masking](FACES.md) and off-screen decisions after zoom or shake changes. Text and pins stay steady.
- Shapes stay fixed to the screen. Adjust clipped shapes or marks that obscure their targets. Shorten or reposition a mark if its target moves away. Keep faces, masking, type and gestures clear. No custom text, sound, paths, filters or code in reactions. Correct the indicated cut, item and interval and inspect the new revision.
- Exclude frames that topmost protection masks cover completely, individually or in combination, from diary and reaction evidence. Move the item if no visible frames remain or a diary lacks 400 uninterrupted milliseconds after settling. Keep protection in place. Inspect partial obstructions of expressions and text in the actual output.
- Reserve following marks and light effects for permitted [full-film composites](../docs/graphics.md) after approval 1. Keep them separate from required native events. Hold affected handoffs if a required treatment is unavailable. Freeze frames from video, free speed ramps and motion blur remain unsupported.

<a id="timing"></a>

## Timing a treatment

| Cue | Supported choice | Limits and checks |
| --- | --- | --- |
| Unexpected word | Use `emphasis` on its spoken phrase with `kick`, `pop` or `rise-small`. Clear with `out_ms` after reading. | Preserve speech sync. If the keyword comes late, divide at real spoken phrases. Emphasis is visible from the caption's first frame. |
| A feeling unfolds | Enter with `soft` or leave still. In the full edit, `type` keys can ease position and opacity. | Minimum opacity is 0.6. Allow at least 400 ms after the last motion. There is no dedicated exit preset or complete text fade-out. |
| Changing expression | Start `video.zoom` in the original framing. Use `ease:"cut"` on the target key for a punch-in, then `smooth` back to both people. | `at_ms` is cut-relative. Peak scale must reach 1.3 or more. Center both axes at 0.5 for a return to 1×. Recheck sharpness, the listener and mask edges. |
| Fleeting action | Revisit the source span briefly under a distinct cut ID or use [supported slow motion](#edit-clock). | Make the replay evident. Avoid accidental double speech or cues. Check masks at the new placement. Keep conversation at real speed. |
| A moment needs a hold or a different pace | An authorized still can hold for `video.duration_ms`. Adjust rhythm through cut lengths and transitions. | Arbitrary video freezes and variable speed ramps are unavailable. Keep an unachievable mandatory treatment on hold. |

<a id="sound-direction"></a>

## Ambience and music

Choose the sound that opens a view and the entry of the next line. Leave space to hear wind and waves. If a score would help, note where it would enter, where to lower it and when to clear it before speech. Using music requires an authorized recording, rights, a supported music track and mix review.

The current contract accepts only `music:[]`. Use ambience for an optional music passage and report the omission. Hold a mandatory music request. Never route music through cues or another input. “No music” retains permitted SFX. Requests for location sound only, no SFX or silence exclude added cues.

## Local sound permissions

Workshop resolves `sfx_ids` at the first Brief of a new v8 film. Use only local sounds whose origin and terms the curator has confirmed. Both automatic and manually prepared selections use the following regular, single-link files in `work/film-flow/RUN_ID/private/sfx/`.

| File | Required contents |
| --- | --- |
| `catalog.json` | `version` equal to integer `1` and an `assets` array. Exactly one row per allowed ID. |
| `<asset_id>.wav` | 48 kHz stereo 16-bit PCM WAV, 1–5,000 ms. Each file, including the catalog, is limited to 1 MiB. |

Each asset row requires a safe `asset_id`, a short public `purpose`, nonempty local `source` and `license` references, `scope:"film"`, `approved:true`, `expires` (inclusive local date `YYYY-MM-DD` or `"never"`) and the lowercase SHA-256 of the WAV in `sha256`. Use `film` only when permission covers the Run's permitted model observation, comparison, previews and Master delivery. Keep the underlying rights evidence private. Workshop checks declarations, expiry, content hashes and audio format. The curator is responsible for confirming the actual terms.

Both candidates receive the IDs, purpose, available duration and settings through their assignment. Keep private records, paths and the other director's work out of it. The palette digest covers the presets, pin, approved rows and sound hashes. A changed asset, missing permission or silent cue stops the affected output. Correct the catalog and renew the assignment when its basis changes.

### Preparing vlog sounds

With the footage designated, invoke `$film-flow` alone. Both Directors start from the same local shortlist and choose cues for their own cuts. “No music” keeps SFX available. “Location sound only” or “no sound effects” disables them.

1. New Runs record `sfx_default:"vlog"`. Omit `sfx_ids` on the first `action=brief` to use `media/sfx/vlog/pilot.json` locally. An explicit list replaces the shortlist. An explicit `sfx_ids: []` bypasses the library. If `private/sfx/` already exists, supply explicit IDs from that directory.
2. Workshop checks the selected rows in `pack/catalog.json` and their `pack/<asset_id>.wav` files for rights, expiry, matching hashes and format. It publishes only those rows and WAVs in a new owner-only `private/sfx/` with the first Brief. Keep detailed provenance in `sources.json`. Audition MP3s and HTML never enter the edit.
3. For the standard direction the Coordinator supplies an `effect:"sfx"` requirement for `pilot`, `balanced` and `conform`. Drop this obligation when cues are excluded. Required SFX with no permitted IDs block with `sfx_required`. Directors time actual entries in `edit.json` under `sfx`. The owner checks cue timing and dialogue on both Pilots and the full cuts.
4. On later Brief revisions for these films, omission preserves the last selection, including an empty one. Resume and render from the Run copies only. Confirm rights and use a new Brief revision for changes. Report missing or unclear materials and hold affected work. Never overwrite prior files or download replacements during production. Older Runs keep their original rules.

The local collection stays out of Git and release archives. On a different Mac, transfer the entire `media/sfx/vlog/` folder with its source records. Open `index.html` to audition sounds and copy their IDs.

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

<a id="sound-evidence"></a>

### Confirm required cues in actual files

The Coordinator checks only locally permitted files and intervals. `survey --edit` and `observe --edit` levels precede encoding. `observe --preview` belongs to the first full-film Audience. Workshop produces no report identifying cues in the final AAC.

**1. Locate the expected sound and time.** Keep `basis`, `render_id` and `path` from `pilot` or `preview` together. Match `task` and `rendition.render_id` in `binding.json` beside this `preview.mp4`. Read `cut`, `asset_id`, `sha256`, `gain_db`, global `ms=[a,b)` and `samples` (48 kHz) from `timeline.json` under `sfx[]`. Match IDs, hashes and rights against `sfx` and `palette.sfx` in this render's `frozen/graphics.json` and the Run's `private/sfx/catalog.json`. Take the first `b−a` ms of `<asset_id>.wav` beside the catalog as reference. The hash identifies the approved asset. Establish its presence in the output separately.

| Actual file | Time and reference |
| --- | --- |
| Main file and `details[].path` | Keep global time on the main file. Convert `details[].frames` as below for each detail. |
| Both anonymous copies | Only the owner looks up each public filename's `place` and `render_id` under `members` in `receipts/neutral-map-PAIR_ID.json`. Check each copy itself against its Pilot timeline. Keep the map private. |
| User extracts at `files[].path` | Convert each `frames` separately. For `supplement` use the bound full render's timeline. For `interim` use `sfx[]` in the edit matching `edit` in the adjacent `binding.json`, with `a = 40 × spans[cut][0] + start_ms` and `b = a + duration_ms`. Use `spans` from that binding. Hold on an uncertain match. |
| Master | Use the Approval 2 `conform` timeline and check the returned `file` of the latest successful attempt afresh. A screening judgment cannot clear Master audio. |

For a detail or excerpt with global frames `[A,B)` intersect `[a,b)` with `[40A,40B)`. From the intersection endpoints subtract `40A` for file-local ms and `a` for reference ms. The global clock remains 25 fps even on proxies. Follow tails across a cut within the permitted scope.

**2. Compare the actual output interval.** Use `listening` only after hearing this file through a permitted route and checking the cue against its intended timing. For technical evidence compare **time-referenced local waveform or frequency displays** of the decoded output and corresponding reference. With the [installed ffplay](../docs/engines.md) open each file locally (`-protocol_whitelist file`), mute player output (`-volume 0`) and view `-showmode waves` or `-showmode rdft` alongside the `-stats` playback clock. Divide ms by 1,000 to compare the clock in seconds. Use `-ss` only to seek nearby. Inspect from before onset through release. Identify a distinctive attack, pulse spacing or frequency movement and decay matching the reference at the expected time and distinct from surrounding sound. A level change, player launch or approximate seek alone is insufficient.

If timing is too coarse or other sounds obscure the signature, withhold technical confirmation. Rely only on displays actually inspected with authorized tools and access. Stop if the display is inaccessible or sound access prohibited. This procedure grants no `--audio` access, WAV or screen transmission to models or new media scope.

**3. Act on the evidence.** Note the file identifier, cue, global and local times, observed or heard features and limits in existing notes. For [`kind=output` targets](BALANCED.md#output-checks) only, use `value.checks` with the `sfx` requirement and **global** frames inside its anchor cut overlapping the effect. Add `detail_index` for details. If a piece contains only a tail beyond its anchor cut, note the tail and confirm the piece on another item actually checked in it. Hold if none qualifies. Review copies and Master to the same standard and use notes only for that review.

- Use `listening / verified` after direct hearing resolves the required judgment. Use `technical / verified` for a distinctive presence and timing match with no listening judgment due. If only mix preference remains after that match, use `technical / listen_pending` and give the user file times and reasons. Technical evidence cannot establish perceived clarity or balance.
- A confirmed omission is `missing`. Confirmation stops at `2 review / missing_effect`. For masked dialogue or wrong timing return the interval for level or placement repair and check the new file.
- If identity, required listening or dialogue meaning remains uncertain, record no success. Treat as `review` when another permitted check can settle it or `blocked` without such a route. Explain the reason and withhold file, path, `shown` and approval until resolved.

<a id="palette-4"></a>

## Contract 1.6

A pending effect preference cannot satisfy playback. Judge each target individually even at the same timestamp.

### Palette 4

Contracts 1.6, 1.7, 1.8, 1.9 and 1.10. Retain all previous protections, approved local SFX and music restrictions. Use these built-ins equally on both Pilots. Edit at 25 fps. New times are integer multiples of 40 ms.

- Type styles also accept dialogue, journal, cinematic, arrival, response, comedy, headline, whisper in graphics[].preset. Use style_ref on captions or titles only. Keep diary[] separate. Existing Pilot font and customization limits stand.
- captions[].phrases contains 1–12 objects, each exactly text, at_ms and preset. Concatenate printable nonblank spans to the exact single-line NFC utterance, including spaces. Start at zero relative to this caption, increase strictly and start every phrase during speech. Use word-reveal (120 ms), keyword-punch (240), elastic-pop (320), slam (160), shake (240) or oversized (280). Each appears on cue and stays until the caption ends. Keep 400 ms after all movement. Peak width including outline may not exceed 1680 design pixels. When using emphasis, isolate that unique phrase in one span, ignoring edge spaces. No whole-line motion or composite placement on this caption. A unique caption id is required for phrase handoff. Check kinetic motion and any emphasis separately.
- Instead of position, captions[].avoid accepts 1–16 normalized output boxes (x,y,w,h) covering important faces or hands throughout the caption. Workshop chooses a stable bottom or top band, considering vertical overlap with the boxes and protection masks, concurrent speech and titles above. Workshop considers both assignments for overlapping automatic captions. Keep all speech separate from diary lines. If both bands are blocked, recompose. Keep this option outside composite placement. It does not detect people. Inspect actual motion and cropping.
- Instead of video.zoom, use video.camera with preset, at_ms (cut-relative onset ≥40), hold_ms (≥120), scale (1.3–2), cx, cy. Keep the crop inside the picture. Presets give entry/return milliseconds: punch-in 0/240, double-punch 0/240 (second hit after 200, hold ≥320), crash-zoom 120/200, dramatic-push 800/480, reaction-hold 160/320, snap-out 200/0, slow-pull 0/960, reframe 360/360, follow-subject 240/320. Only the last two require to_cx and to_cy for movement during the hold. Supply measured centers, no inferred tracking. Return must land inside the cut. Keep explicit zoom for multi-point tracking and native reaction shake for impact.
- On a 1× video insert without sync audio, video.retime takes exactly preset, at_ms (cut-relative ≥40), duration_ms (240–3000). Leave a return frame inside the cut. freeze holds the first half then catches up at 2×. ramp-in accelerates from 0.5× to 1.5× and ramp-out reverses that curve. All preserve cut duration and chronological order. The clock curve applies before source PTS selection, including variable-rate footage. Use separate permitted cuts for replay. Never retime speech or falsify an event. Inspect sampled frames, masks and both joins.

## Variety captions in 1.10

For new local selective films use optional role on main video accents[]. Default accent keeps existing sound words. creative wraps text in parentheses and thought prefixes “(상상 속마음) ”. Supply one unmarked line, up to 28 characters including generated marks, 25–100 frames on 40 ms boundaries with existing center and snap or rebound. Place above or beside the subject clear of faces and dialogue. Reserve bottom-center captions[] for confirmed speech. Adapt recent Korean memes after checking meaning. No profanity, disguised swearing or derogatory language.
