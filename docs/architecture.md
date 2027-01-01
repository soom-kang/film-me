# Inside Workshop

**English** · [한국어](architecture.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.7.0

Film Flow assigns the work and directs the film. Workshop reads sources and composites the edit on the Mac. Film Me 1.7.0 pairs workflow `v8` with Workshop contract `1.7` and engine `7`.

<a id="how-film-flow-connects-to-film-me"></a>
<a id="local-tools"></a>
<a id="six-parts-of-the-project"></a>
<a id="feature-guide"></a>
<a id="face-blur"></a>

## Modules and local tools

| Area | Modules | Responsibility |
|---|---|---|
| Assignments and access | `core.py`, `production.py`, `workflow.py` | Preserve the original contract and owner. Bind access limits, required treatments and sessions. |
| Discovery | `library.py`, `samples.py`, `observe.py`, `survey.py`, `coverage.py` | Split permitted ranges, cache picture and sound separately and link observations to Director decisions. |
| Editing | `edit.py`, `cadence.py`, `lettering.py`, `effects.py` | Map original timestamps to the 25 fps edit and place captions, pins, zooms, transitions and cleared effects. |
| Edit samples | `survey.py`, `edit_samples.py` | Composite selected times on simple spans. Process the full segment when a transition or another effect needs surrounding frames. |
| Face blur | `face_tracks.py`, `blur.py`, `bridge.py`, FilmVision | Analyze selected ranges only. Reuse source-based YuNet detections and composite each mask before reframing the layer. |
| Rendering and decisions | `profiles.py`, `render.py`, `compose.py`, `protected.py`, `deliveries.py` | Separate anonymous Pilots, full feedback cuts, approval bundles and Masters. Bind decisions to delivered files. |

## What repeats when one cut changes?

1. The same Director checks source permissions and revisions on the new edit. [Source surveys](../workshop/COVERAGE.md) compare pictures and sound separately. When a response shortens a matching transcript, the current observation still holds the full text.
2. [Face tracking](../workshop/FACES.md) distinguishes cuts carried over from an adopted base from resolved cuts reused within the same assignment. Review new appearances and changed framing.
3. The Director checks joins and sound, then hands off the snapshot ID, placements, details, visits and beats. The Coordinator adopts that revision before rendering. Keep prior evidence distinct from what was inspected on the new output.

See the [v1.5.3 release notes](updates-v1.5.3.md) for recovery instructions and the scope of timing and usage reports.

<a id="inside-a-new-run"></a>
<a id="one-edit-from-pilot-to-final-file"></a>
<a id="after-the-first-approval"></a>
<a id="resume-only-contracts-1013"></a>
<a id="where-the-files-live"></a>

## Storage layout and Run records

Sources stay read-only. Under `work/film-flow/RUN_ID/`, `run.json` records assignments and decisions. Each assignment folder has one writer.

| Location | Contents |
|---|---|
| `cache/models/` | Local YuNet model, approval record and license |
| `pilot/NAME/`, `revisions/rNN/` | Edits and supporting material per candidate or revision inside the Run |
| `private/neutral/PAIR/` | Two anonymous copies and `moments.json` inside the Run. The private mapping stays in `receipts/`. |
| `private/renders/`, `private/extracts/` | Outputs by profile and extracts by purpose inside the Run |
| `output/film-flow/RUN_ID/rNN/aNN/master.mp4` | One final output attempt from the approved revision |

<a id="original-graphics"></a>
<a id="boundaries"></a>
<a id="access-boundaries"></a>
<a id="follow-an-original-graphic"></a>

## Offline render VM boundary

Built-in captions, pins, face blur and approved effects run locally. Send only custom TSX or HTML graphics to the [offline VM](../workshop/renderer/README.md). Keep footage on the host.

For a caption change, rebuild affected cuts and joins. Reuse face detections when source revisions and detection settings match. A changed source expires affected results and approvals. Follow [recovery](recovery.md).

See the [Workshop contract](../workshop/README.md) for commands and record formats.

## Keep reading

[Working with Film Me](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/film-me.md) · [Engines and dependencies](engines.md) · [Workshop CLI and edit.json](../workshop/README.md)

## Contract 1.6

Bind the owner, thread and model in both the founding seal and ledger. Keep source plan revisions separate from file playback records. [Integration](../workshop/README.md)
