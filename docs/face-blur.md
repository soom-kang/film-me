# Blur a face for part of a shot

**English** · [한국어](face-blur.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Workshop leaves people as filmed and applies `face_blur` only to the cut range and person the user asked to hide in chat. Under contract `1.4`, FilmVision inspects only that cut segment without whole-source pre-clearance or stored person records.

![Choose automatic tracking or manual keys, then check the final framing in the preview.](figures/face-blur.svg)

[Full size](figures/face-blur.svg) · [HTML source](figures/face-blur.html)

## Cut-level `face_blur` fields

Place `effects` directly inside the target cut in `edit.json`. Top-level `effects` and `video.skin` are rejected in contract `1.4`.

```json
{
  "effects": [
    { "type": "face_blur", "target": "left_person", "start_ms": 0, "end_ms": 1800 }
  ]
}
```

When this cut starts at 10 s in `S001` at normal speed, `[0, 1800)` covers 10.0 to 11.8 s.

| Field | Rule |
| --- | --- |
| `start_ms`, `end_ms` | Counted from the cut's first displayed frame after speed changes. End is excluded and stays within the cut |
| `target` | Choose the face on the first frame of the effect range, at `start_ms`. `only_person` needs one face, `left_person`, `right_person`, and `center_person` need two or more, and other names need `box` or `keys` |
| `box` | `[x, y, w, h]` around one face on the first frame of the requested effect range to start tracking |
| `keys` | `[{"at_ms": 0, "box": [0.1, 0.2, 0.15, 0.25]}]` entries on the `start_ms` clock for manual placement without tracking |

For a blur that starts 800 ms into the cut, identify the person in the first frame covered by the blur, even if two people have swapped sides since the cut began.

Boxes use frame fractions after rotation and before tilt, crop, and zoom. Supply `box` or `keys`, never both. One key holds throughout, while multiple keys must increase and cover the first and last frames.

## Detection, tracking, and compositing

FilmVision checks a downscaled frame first and inspects native resolution only when uncertain. If the face vanishes briefly, it widens and holds the last spot for up to 10 source frames.

FilmVision blurs the circular region on stored pixels before rotation, tilt, crop, zoom, and composition so reframing still covers the same face. Preview rendering solves and freezes coordinates once, and Master reuses them without running detection again.

## Ambiguity, slips, and limits

Workshop stops without guessing when it cannot settle on one face (`누구인지 정할 수 없습니다`, `하나로 정할 수 없습니다`) or loses the person (`놓쳤거나 다른 사람과 가를 수 없습니다`).

1. For an ambiguous first frame, add `box` around that face. If the target stays unclear, ask the user once in chat about position or clothing.
2. If tracking slips mid-range, shorten `[start_ms, end_ms)`, switch to `keys`, or change the shot or framing.
3. Rewrite `face_blur` whenever the cut's source, range, or speed changes.

`face_blur` hides a face in the rendered film alone. Models inspecting source footage still see the original frames.

## Earlier contracts and next step

Whole-source `guard` scans, person tracks, and `video.skin` are resume only for earlier contracts and fail in contract `1.4`. Use cut-level `protection` `mask` for a fixed black rectangle over the final frame including captions.

Next, check the edit timestamps listed under `effects` in the render reply with `observe --edit`. If a requested blur cannot be finished, hold that passage and ask the user in chat.

## Keep reading

[Cuts and timing](editing.md) · [Privacy and transfer limits](privacy.md) · [Workshop CLI and edit.json](../workshop/README.md)
