# Moment notes

**English** · [한국어](MOMENT.ko.md) · [Film Me](../README.md) · [Guide](../docs/README.md)

Copy this template once per source. Record only what you personally saw and heard in a protected copy released to your session. Keep real footage details and personal data out of this tracked template. Mark unknowns `확인 필요` (needs confirmation).

![Connect the observed time to a source presentation timestamp before handing a cut to the Director.](../docs/figures/moment.svg)

[Full-size figure](../docs/figures/moment.svg) · [HTML source](../docs/figures/moment.html)

Models never open originals. Revisiting the source means replaying the released copy at the corresponding time. Ask the user when the copy is insufficient. Have the user read and [register the note](../workshop/README.md#grant-release-and-deliver) with the release IDs behind it.

## Time coordinates

- Note time is in milliseconds from the first displayed video frame. Earlier audio is negative. For audio alone the first sound is zero.
- Cut times use integer source presentation timestamps (PTS) and `time_base`. Include the start and exclude the end. Record picture and sound separately.
- For variable frame rate, Workshop reads actual PTS. Avoid converting from average frame rate.
- Hold a cut if its proxy time cannot be traced to the source. Rebuild affected proxies and notes after changes to proxy settings, masks or orientation.
- A source ID and version identify one file. Changed files require a new version.

Use the same origin for picture and sound.

```text
origin = video.first_pts × video.time_base    (with video)
origin = audio.first_pts × audio.time_base    (audio only)
ms = (pts × time_base − origin) × 1000
source_ms = proxy_ms + offset_ms
```

## 1. Source

| Field | Record |
| --- | --- |
| Source ID and version | |
| Video `time_base` / `first_pts` | |
| Audio `time_base` / `first_pts` | |
| Viewed release ID (`R0001`) / `offset_ms` | |
| Observer or role | |
| Date observed | |

Omit original names and paths. Workshop transcript `in_ms` and `out_ms` are already source-relative. Never add the offset twice. A time found with `pts` may fall between actual frame boundaries. Revisit the released moment to decide where the line and picture end. Mark photo PTS as not applicable.

### Orientation

Cover unused material too. Split rows when orientation changes during recording. Record visible evidence beyond metadata and filenames.

| Interval (PTS) | Clockwise rotation | Tilt (degrees) | Upright or intentional | Evidence | Confirm, hold or exclude |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Look at the horizon, lettering, standing people, hanging objects or flowing water. Transfer decisions to the assigned `orientation.json` in [Workshop format](../workshop/README.md#orientation-clocks-and-places).

## 2. Coverage

Count actual playback only. Reading transcripts and browsing thumbnails do not count.

| Interval (ms) | Picture seen | Sound heard | Speed | Method |
| --- | --- | --- | --- | --- |
| | | | | |

### Gaps

| Interval (ms) | Missing | Reason | Next action |
| --- | --- | --- | --- |
| | | | |

Any gap prevents a claim of complete viewing. For blacked-out or muted sections record only `보류된 구간` (held interval). Avoid guessing the reason.

## 3. Moments

Append a number to the source ID. Keep IDs distinct from material IDs such as `M01`. Save interpretation for section 5.

| Moment ID | Picture (ms) | Sound (ms) | Seen | Heard | Confidence |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Record actions, expressions, gaze, light and frame changes. Listen for words, tone, breaths, laughter, ambience and silence. Use `확실함` (clear), `불분명` (unclear) or `확인 필요` (needs confirmation).

### Clocks and places

Match cameras by shared sound or movement. Cite observed signs, conversation or landmarks. Record homes, accommodation, hospitals and workplaces only as `사적인 장소` (private location). Omit coordinates.

| Moment ID | Other source and matching ms | Error (ms) | Place evidence | Words recalling an earlier event |
| --- | --- | --- | --- | --- |
| | | | | |

## 4. Transcript comparison

Use transcripts for navigation. Caption the words you hear. Leave the speaker unknown if neither picture nor voice identifies them.

| Moment ID | Transcript | Heard | Speaker | Differences or omissions |
| --- | --- | --- | --- | --- |
| | | | | |

## 5. Interpretation

Treat each entry as a proposal supported by a moment ID.

| Moment ID | What changes | Necessary context | Reason to omit |
| --- | --- | --- | --- |
| | | | |

## 6. Research and references

Keep outside information here, separate from observed moments. Never attribute a scene from a reference to this shoot.

| Information | Source | Confirmation status | Related moment ID |
| --- | --- | --- | --- |
| | | | |

## 7. People and rights

| Moment ID | Concern | Consent or rights | Action |
| --- | --- | --- | --- |
| | | | |

Look for faces, children, license plates, addresses, messages on screens and music in the surroundings. Record categories and positions only. If a protected person or information is exposed, stop viewing and immediately report only the source ID and interval.

## 8. Handoff

Include cut candidates only. Use integer PTS from Workshop `pts`. `place_ms` starts at the beginning of this edit. The Director sets final placement in `edit.json`.

| Moment ID | Picture `in_pts` / `out_pts` | Picture `time_base` | Sound `in_pts` / `out_pts` | Sound `time_base` |
| --- | --- | --- | --- | --- |
| | | | | |

| Field | Record |
| --- | --- |
| Words, breaths or reactions to preserve | |
| Adjacent moments to keep together | |
| Held cuts and reasons | |
| Material IDs and versions used | |
| Remaining gaps and `확인 필요` | |
| Receiving role | |

Film Flow assigns the next worker and governs approval. A handoff on its own grants no approval.
