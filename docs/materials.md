# When to use an editing technique

**English** · [한국어](materials.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.6

The seven techniques (`M01`–`M07`) are optional. The Director can choose or adapt them after reviewing the footage. Even when none fits, check [required treatments](../workshop/BALANCED.md) and scene context. You can describe the effect you want in chat without choosing each technique.

![Decision tree from a concrete scene problem through rights and clarity checks to picking or skipping M01 through M07.](figures/materials.svg)

[Full size](figures/materials.svg) · [HTML source](figures/materials.html)

<a id="seven-choices"></a>

## Seven Editing Approaches

| ID | Approach | Use when | Skip when |
| --- | --- | --- | --- |
| M01 | Dialogue pair | Linking speech with a reply or reaction | One shot already shows the relationship |
| M02 | Delayed reaction or reply | A smile or answer arrives after the words | Holding reveals nothing new |
| M03 | A place at rest | A feeling needs space to settle | A longer hold adds nothing to the feeling or sense of place |
| M04 | Vertical framing | Integrating portrait footage into the cut | Faces or captions become too small |
| M05 | Light and faces | Both facial expression and ambient mood matter | Treatment distorts skin tones or the scene |
| M06 | J-cut or L-cut with location sound | Location sound can bridge a cut | The active speaker becomes unclear |
| M07 | Hand-drawn accent | A small movement needs clear visual focus | Omit by default |

A J-cut brings the next shot's sound in early. An L-cut carries sound from the outgoing shot across the incoming picture.

<a id="at-the-harbor"></a>

## Applying Choices to a Scene

Consider `S001`, where someone asks "Shall we go now?" and a companion laughs a beat later during `[10000, 14000)`. `M01` pairs speaker and listener across separate angles, or drops out if one shot shows both faces. `M02` holds for the delayed laugh. `M03` pauses on the quiet space when the feeling needs air, while `M06` bridges the next cut with location sound. If the mismatch is easy to miss, punch in as the expression changes or move the caption on the unexpected word. Avoid giving the answer away. `M03` keeps the motion of the actual shot. Leave out `M07` if the other treatments already draw attention to the small gesture.

<a id="before-use"></a>
<a id="in-a-new-film"></a>
<a id="share-with-the-director"></a>
<a id="declare-the-received-version"></a>

## What both candidates can use

The v8 Pilot and combination cut share the [built-in styles, pin and approved sound IDs](../workshop/EFFECTS.md). Keep this local collection, personal notes and private rights records out of both assignments. Both Directors receive the same permitted IDs, purposes, durations and settings.

New `$film-flow` projects use the [local shortlist](../workshop/EFFECTS.md#preparing-vlog-sounds) by default. Audition sounds at `media/sfx/vlog/index.html` if you want specific cues. Choose a cue to mark the reversal or action and time it to that instant. Delay or lower it if it covers the end of a line or laugh. “No music” allows SFX. “Location sound only” excludes them. See [ambience and music](../workshop/EFFECTS.md#sound-direction).

Keep `music` empty. Prepare material cleared for model observation, previews, comparison and Master. At the first Brief, Workshop stores only selected WAVs and rows under `private/sfx/` and records their IDs in `brief.sfx_ids`. Keep audio out of Git. Hold affected work for missing rights, expiry, a hash mismatch or a silent cue. Contract 1.4 retains its location sound policy.

## Rights, Scope, and Reuse

Before using a local material, confirm provenance, rights for the film and intended audience, and version-to-file match, then register source, scope, version, and use or skip notes locally. Keep personal materials away from Pilot candidates and the Audience. Users can request or restrict a look in chat, while the operator or Director inspects catalog entries with `workshop catalog` (`browse`, `find`, `give` with `--detail`), copies editable files into `gfx/GRAPHIC/`, and lists each `ref` in `materials`. New TSX or HTML graphics render only in the offline VM via `workshop gfx export` and `workshop gfx accept`. Original artwork belongs solely to its film by default.

<a id="keep-a-template"></a>
<a id="provenance"></a>
<a id="when-to-stop"></a>
<a id="retirement-and-revocation"></a>
<a id="what-still-needs-your-judgment"></a>

## Keeping, Retiring, and Revoking

Stop and hold any item with unclear origin, rights, or version match, or any accent that hides faces or blurs dialogue. Never drop a required VM graphic silently or render it on the host. To turn an original drawing into a reusable template, ask in chat after approving the preview so the operator runs `catalog draft` and `catalog keep`. Because `catalog retire` and `catalog revoke` affect every film on the machine, run them only in your own terminal. Next, replay adjacent cuts and check dialogue clarity before approving the preview.

<a id="resume-only-catalog-under-contracts-1213"></a>

## Keep reading

[Putting direction into a cut](creative-direction.md) · [Graphics and compositing](graphics.md) · [Workshop CLI and edit.json](../workshop/README.md)
