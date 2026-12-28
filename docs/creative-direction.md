# How long should the cut hold?

**English** · [한국어](creative-direction.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.2

In v8, two Directors cut the same observed event independently. Choose the base pacing and any details from the other edit. One Director continues the film in that same session.

![Cut to a quick reaction or wait for a smile, then inspect the join in context.](figures/creative-direction.svg)

[Full size](figures/creative-direction.svg) · [HTML source](figures/creative-direction.html)

<a id="watch-before-deciding"></a>
<a id="follow-time-and-return-to-real-events"></a>
<a id="let-the-story-set-the-length"></a>

## Grounds for Keeping a Scene

User chat and `brief.md` set creative direction and limits, while Coordinator instructions define the assigned packet. One Director makes all story, cut, and pacing choices inside that packet.

Write one line for what shifts from a Sequence's start to end. Keep a shot when cutting it loses a needed fact, relationship beat, place shift, or breath. Follow chronological order, pair angles only when shared sound or action proves overlap, and finish one full rough cut before polishing. Story sets duration without length quotas.

<a id="leave-room-for-the-reaction"></a>
<a id="let-the-landscape-breathe"></a>
<a id="choose-a-cadence"></a>
<a id="keep-the-sound-of-the-place"></a>
<a id="the-directors-discretion"></a>

## Dialogue, Reactions, and Pauses

Preserve spoken order and pair each reaction with its cause. Join scenes through recorded dialogue and location sound with J-cuts and L-cuts, keeping room tone alive through pauses.

Inspect events at 1–2 fps, reactions at 5–12 fps, and fast cuts briefly up to 24 fps. Count only directly returned session audio as heard sound, never infer silence from blank transcripts, and work without WAV in Pilots. On `S001` `[10000, 14000)` at 12 fps, placed at `[2000, 6000)`, one speaker asks "이제 갈까?" and the other smiles late. One Pilot candidate cuts right after the question, while the other holds through the smile with room tone alive. Neither sees the other's cut.

<a id="zoom-for-a-reason"></a>
<a id="blur-only-what-was-asked"></a>
<a id="give-the-words-a-place"></a>
<a id="when-to-draw"></a>
<a id="give-each-layer-a-job"></a>
<a id="keep-color-and-skin-natural"></a>

## When to Omit Effects

Both Pilots normally show caption emphasis, kinetic type, [cleared local cues](materials.md), zoom, a cutaway or transition, and a location pin on the same event. Each Director chooses timing and intensity. Spread accents across the scene and leave dialogue and ambience clear. “Location sound only” disables cues. Use no added music or skin retouching. Existing 1.4 edits retain their original rules.

Skip optional graphics when expressions read clearly, as on `S001`. Keep Korean captions faithful to the speaker's voice without telling viewers how to feel, and exclude dialogue, place names, and realistic likenesses from graphics. Apply face blur only to the subjects and ranges in the Brief, preferring an alternate shot if tracking slips and never calling output blur model anonymization.

## When to Stop and Next Step

Inspect consecutive ranges and both sides of changed joins with `observe --edit` before submitting `edit.json`. Never call sample passes uninterrupted playback or assign scores. Stop and hold the affected cut when required evidence or a mandatory effect in `brief.md` is unavailable, reporting time and reason while continuing independent cuts. Never silently drop or replace a required effect.

Next, submit `edit.json` with sampled intervals, heard audio, gaps, and playback checkpoints, then stop so the Coordinator adopts the work and renders the Pilot or preview for user approval. For resume-only runs under contracts 1.0 to 1.3, keep original packet limits and full-playback verification.

## Editing an arrival

Join the conversation that establishes the destination to the journey. Let the door sound carry across the cut and show a pin and confirmed place name at the top left as the location comes into view. Keep the pause and expression after the question. Offset caption motion and zoom so they do not compete for attention.

In a couple’s vlog, soften only the established male partner’s face while preserving their dialogue and reactions. Inspect both people in the final framing after adjusting [face blur](face-blur.md). The default opening uses about a minute of highlights from across the story and a separate episode title. Shorten the opening for shorter stories.

## Keep reading

[Choosing a Pilot](https://github.com/soom-kang/film-flow/blob/v1.5.2/docs/directing.md) · [Editing materials](materials.md) · [Reference films](references.md)
