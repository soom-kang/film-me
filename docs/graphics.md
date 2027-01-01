# How a scene is composited

**English** · [한국어](graphics.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

For v8, show the required direction in **both Pilots**. A common set of local tools supports emphasized captions, animated type, cleared sound effects, Zoom, cutaways or transitions, and a top-left location pin. Check the final words, movement, framing and sound at each matching moment. Carry the user's choices into the full edit.

Use [the 1.5 effect fields](../workshop/EFFECTS.md). Pilot and micro edits may use only built-in type presets, named motions and [native reactions](../workshop/EFFECTS.md#cut-accents) for graphic styling. Reserve overlays, composites and custom graphics for the full film. Confirm place names from signs, filming records or the user. Show only a permitted broader area for sensitive locations. Animate a short heading on first arrival, a move or a return. Once it clears, fix the name and pin at upper left with `pin:true`. Keep dialogue, diary lines and place names out of artwork.

Bring in the [main title and smaller subtitle](../workshop/EFFECTS.md#kinetic-type) as separate, successive entries on the title shot. Place [diary lines](creative-direction.md#diary) at bottom center on the usual caption baseline as `( 자막내용 )`. Write the body without parentheses in `diary[]`. Separate all `titles[]` in time, including pins. Check at playback size during motion and after settling. Adjust length or placement in time if text covers eyes, hands or a sign, or competes with speech.

Use `shake` and `impact` for surprise and a delayed look, `arrow` or `ring` for objects. Screen-space shapes follow the camera transform and precede text and pins. Check mask edges and what each mark points at in both Pilots. Shorten or reposition marks if their target moves away. After approval 1, use permitted assets or the VM for existing `follow` composites, bloom, spotlights or icons in separate intervals as needed.

![A final mask can cover both the picture and the captions below it.](figures/graphics.svg)

[Full size](figures/graphics.svg) · [HTML source](figures/graphics.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

## Directing reactions

With [Palette 3](../workshop/EFFECTS.md#story-lettering), time a brief reaction word, fast zoom and impact lines to widening eyes, then widen to both people as the laugh spreads. When the face already fills the frame, cut to the other person's response. Consider monochrome or replay for a mistake, an arrow or ring for a detail, or a slower speech-free insert for movement. Keep the surprise intact. Avoid repeated flashes and pull back sound effects when breathing or location sound matters.

At peak scale, rebound and return, move or retime any lettering that hides speech, hands or expressions. Remove decoration if the conflict persists. Add complex art only after approval 1 with suitable rights and an authorized render VM. Freeze frames, continuous speed ramps, motion blur and new audio acquisition remain outside this feature.

## Compositing layer order

Workshop composites each cut in a fixed stack while leaving partial alpha untouched.

1. Decode and convert HLG or PQ once to SDR Rec.709.
2. Apply cut-level `face_blur` on stored pixels (person masks and `skin` are resume only).
3. Apply `rotate_cw`, `tilt_deg`, `crop`, `fit`, and `zoom`.
4. Apply global `color`.
5. Assemble cuts and top-level `composites`.
6. Layer registered `overlays` and accepted drawn `graphics`.
7. Render `captions` and nonoverlapping `titles` (up to two lines, 80 characters).
8. Place fixed black `protection` `mask` over everything, including captions.

## Lettering, overlays, and scene composites

| Mechanism | Placement | Full edit rules |
| --- | --- | --- |
| Local lettering | Top-level `graphics` (`engine` `"type"`) | Needs `preset` (`plain`, `aside`, `place`), `font` `"local-ko-01"`, and `motion`. Set `none` for a static style. Words stay in `captions` or `titles` via `style_ref`. Missing styles stop assembly |
| Registered overlays | Cut `overlays` (`source`) | Open PNG or ProRes 4444 MOV from `assets/` via `start`. Set `in_ms`, `out_ms`, `x`, `y`, `w`. MOV audio is ignored and short clips hold the last frame |
| Scene composites | Top-level `composites` | Integer `[x, y, width, height]` on `1920x1080` in edit milliseconds for `behind_person`, `follow` (30 s max), `moving_frame`, `split`, and `matte_transition` |

Composited `title_id` or `caption_id` text leaves its default spot and matches cut timing. `split` defaults to simultaneous alignment within 100 ms via `clock.json` or one source, needing `simultaneous` set to `false` for separate times. `split`, `moving_frame`, and `matte_transition` exclude other composites, while one `behind_person` and one `follow` may overlap. Never use `moving_frame` or `split` over partial `mask` protection.

## Exporting and accepting new artwork

A new full-edit graphic for 1.5 requires a compatible offline 25 fps renderer. Earlier jobs retain their original rate. Host Workshop cannot run Director artwork code. To reuse catalog items, query `catalog browse` or `catalog give --detail`, copy `source` into `gfx/GRAPHIC/`, edit it there, and list `ref` in `materials`.

```bash
workshop gfx export --run RUN_ID --rev r01 --request q07
workshop gfx accept --run RUN_ID --id j07
```

Move `bundle` to the offline VM, put `output.mov` and `receipt.json` in `return`, and run `accept`. Same inputs keep one `job_id`, while changes need a new `q` number. Run `catalog draft` and `catalog keep` only on a chat request after preview approval. `catalog retire` and `catalog revoke` need the user's terminal. `--packet` and delivery confirmations are resume only.

## When to stop and next step

Stop if cuts miss part of a composite range, tracking slips, a style is missing, or no VM exists. Never extend clips or shift speech to fit an artwork file. Allow reading time for a diary line when [cutting the scene](editing.md). Shorten, fix, or omit optional effects. For a required effect, hold that range, explain the cause in chat, and continue other scenes.

Next, sample the scene and surrounding speech with `observe --edit`, refine or drop optional art, and recheck joins before Coordinator adoption.

## Keep reading

[Offline renderer](../workshop/renderer/README.md) · [Engines and dependencies](engines.md) · [Workshop CLI and edit.json](../workshop/README.md)
