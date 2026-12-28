# How a scene is composited

**English** · [한국어](graphics.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.4

For v8, show the required direction in **both Pilots**. A common set of local tools supports emphasized captions, animated type, cleared sound effects, Zoom, cutaways or transitions, and a top-left location pin. Check the final words, movement, framing and sound at each matching moment. Carry the user's choices into the full edit.

Use [the 1.5 effect fields](../workshop/EFFECTS.md). Pilot and micro edits may use built-in type presets and named motions only for graphic styling. Reserve overlays, composites and custom graphics for the full film. Confirm place names from signs, filming records or the user. Show only a permitted broader area for sensitive locations. Set `titles[].pin` for a stationary label on first arrival, a move or a return. Keep dialogue, diary lines and place names out of artwork.

Give lower speech captions and an [upper diary line](../workshop/EFFECTS.md#diary) distinct looks. Use unpinned `aside` for the diary and a separate shot and style for the episode title. Keep titles, place pins and diary lines apart in time. Move the diary if it covers eyes, hands or a sign at output size, or competes with dialogue for reading time.

![A final mask can cover both the picture and the captions below it.](figures/graphics.svg)

[Full size](figures/graphics.svg) · [HTML source](figures/graphics.html)

In commands below, `workshop` stands for `.venv/bin/python -m workshop` at the Film Me root.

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
