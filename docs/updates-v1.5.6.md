# Film Me v1.5.6 release notes

December 28, 2026 · [한국어](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/updates-v1.5.6.ko.md) · [Film Flow v1.5.6](https://github.com/soom-kang/film-flow/releases/tag/v1.5.6)

**Both Pilots can now put diary lines at the bottom center and time reactions to a change in expression or gesture.**

## Diary lines and dialogue

- Use `diary[]` on main picture cuts for a line in the usual bottom caption position. A single pair of parentheses surrounds the text, as in `( 자막내용 )`, even across two lines. Reserve separate times for spoken captions, titles and location pins.
- Use the new `kick` and `bounce` motions on spoken captions. Highlight the key phrase and move the whole caption.

## Reactions and zoom

- Use `shake` and `impact` in `reactions[]` for a brief camera shake and a burst of rays. Point to an object or action with `arrow` or `ring`.
- Shake stays within the zoom window and returns to the original framing. Face masking and output share the same framing. Captions and pins stay anchored.

## Output review and compatibility

Choose diary lines and reactions separately. Inspect each effect where it appears on the assigned cut. Include the moving frames when reviewing kinetic captions. Pilots and extracts run at 25 fps. Only a full `balanced` feedback preview offers 12.5 fps.

Start new films with Film Me and Film Flow 1.5.6, workflow v8, contract 1.5 and engine 7. Keep existing films on their original versions, palettes and workspaces.

[Edit fields](https://github.com/soom-kang/film-me/blob/v1.5.6/workshop/EFFECTS.md#cut-accents) · [Direction](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/creative-direction.md#diary) · [Output review](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/delivery.md#story-checks)
