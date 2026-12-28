# Blur a face for part of a shot

**English** · [한국어](face-blur.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.3

For **contract 1.5**, record only roles to mask in the Brief. In a couple’s vlog, use standard face-only blur for the established male partner and preserve shared scenes and dialogue. Never infer the role from gender or appearance alone. Omit `presence` and `face_blur` if there are no such roles. Masks change the rendered picture only. Models may see the original. Apply transfer restrictions first.

## From an appearance to a checked mask

1. On every picture cut and source overlay, record when the required person is visible, absent or uncertain. Tie each interval to the assigned source revision, PTS and actual observations. A missed detection does not establish absence.
2. The Director requests [face tracking](../workshop/FACES.md). The owner checks the source, role and proposed interval. Keep unrelated people clear. Use standard strength for the requested person, light for a distracting bystander only with a reason, and strong only for explicitly requested privacy intervals.
3. For example, when the Brief asks to hide a husband and keep his wife visible, check both at each crossing, reflection and Zoom. Keep their conversation. Repair the track, use manual positions or reframe if necessary. Hold delivery if the husband’s face is recognizable or the wife is masked by mistake.
4. Review manual masks at the target resolution and 25 fps with an internal `mask_check`. A 540p check does not cover 360p. Temporary masks stop at the draft. Resolve a failed match in a new revision with the same Director. Confirm at 720p and compare the frozen masks against the actual 1080p details and Master.

For exact fields, runtime requirements, manual alternatives and recovery, see [face masks](../workshop/FACES.md) and [owner confirmations](../workshop/BALANCED.md). The command cannot judge whether the result is sufficient.

## Cuts to revisit on a revision

Within one balanced assignment, group manual proposals from the same snapshot into separate ranges in one `mask_check`. Inspect every frame in each range at 25 fps. After recording the decisions, run `face-track` on the whole edit. Workshop can reuse a resolved cut when its layout, source frames, permissions, tracking and confirmations still match. The detailed metrics distinguish this count (`reused_face_cuts`) from matches against an adopted base (`reused_cuts`).

The owner locates outstanding cuts with `task --run ID --analysis BASIS --pending --compact` and compares the detailed evidence with real frames. Grouping decisions in `confirm_faces` still requires reviewing each interval.

Use `reuse_faces` only when the same Director revises the latest adopted `balanced` edit. Both assignments must explicitly grant access to the relevant source picture. Even when [reuse conditions](../workshop/FACES.md) hold, inspect crossings, entries, exits and the masks on the new output.

## Resuming a contract 1.4 film

The diagram and remaining examples apply to 1.4 only. Use the original Skill and workspace. FilmVision inspects the requested cut range without a whole-source scan.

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
