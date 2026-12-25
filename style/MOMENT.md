# Recording a reaction in `moments.md`

**English** · [한국어](MOMENT.ko.md) · [Film Me](../README.md) · [Explore the guides](../docs/README.md) · v1.4.1

Use the source clock to record each event. Write the start and end in integer milliseconds, including the start and excluding the end. Separate what you saw or heard from transcripts and levels. Name the gaps and the next owner.

![The sampled four seconds of S001 show an expression. The transcript locates the question. The sound remains unconfirmed.](../docs/figures/moment.svg)

[Full size](../docs/figures/moment.svg) · [HTML source](../docs/figures/moment.html)

<a id="time-coordinates"></a>
<a id="1-source"></a>
<a id="orientation"></a>
<a id="2-coverage"></a>
<a id="gaps"></a>
<a id="3-moments"></a>
<a id="clocks-and-places"></a>
<a id="4-transcript-comparison"></a>
<a id="5-interpretation"></a>
<a id="6-research-and-references"></a>

## Reusable Blank Form

Copy this Markdown block into `moments.md` for each observed event. Omit legacy approvals and registration IDs.

```markdown
## Event `<event-name>`

| Field | Entry |
| --- | --- |
| Scope | `pilot_only` or full coverage |
| Source and clock | `<source-id>`, `source` clock, `[start_ms, end_ms)` |
| Sampling | `<fps>` fps, `<frame-count>` PNGs opened, `at_ms` range |
| Direct evidence | Visual actions seen in frames, plus direct audio `none` or verified `audio_tool` return |
| Indirect evidence | 100 ms `rms_dbfs` levels and `--transcribe` text with status |
| Gaps | Unobserved spans, inter-frame gaps, unverified sound qualities, skipped files |
| Ownership | Current writer and next owner at handoff |
```

## Example Note for S001

Here is an open-Director small-footage note prepared by the Coordinator before assigning Pilot candidates, using no WAV audio.

```markdown
## Event Late Smile

| Field | Entry |
| --- | --- |
| Scope | `pilot_only` (remaining footage deferred until after approval 1) |
| Source and clock | `S001`, `source` clock, `[10000, 14000)` |
| Sampling | 12 fps, 48 PNGs opened (a 5-second span at 12 fps splits into 4 s and 1 s) |
| Direct evidence | Speaker glances over near 10200 ms, companion pauses, then smiles near 12400 ms across sequential frames, direct audio `none` |
| Indirect evidence | `--sound` levels dip then rise around 12500 ms, `--transcribe` (`ok`) shows "Shall we go now?" ending near 11500 ms |
| Gaps | Spans before 10000 ms and from 14000 ms onward unobserved, intervals between frames unobserved, vocal tone and audible laugh unconfirmed |
| Ownership | Written by Coordinator, transfers to chosen Director after approval 1 |
```

## Observation Rules and Handoff

Start general discovery at 1 to 2 fps and move to 5 to 12 fps for short reactions, keeping each request within 30 seconds and 48 frames. Never treat an empty `ok` transcript as silence, and never infer vocal tone without verified direct audio. On large footage, the Scout groups notes by date and place without ranking or dropping scenes, while Close look returns a separate 5 to 12 fps note when a brief reaction could alter meaning. No source needs an orientation verdict or clearance before Pilot or edit.

## When to Stop and Next Step

During open-Director preparation on small footage, stop after the first complete event (beginning with any event the user named in chat) and never send Pilot candidates to search for their own event. If evidence is insufficient, try tighter sampling or another permitted range, or move to the next complete event if optional. Ask the user in chat only when no usable event remains or a required element stays unresolved. After approval 1, the Coordinator stops editing `moments.md`, logs the transfer, and passes the file to the chosen Director to complete discovery and draft `story.md`.

<a id="7-people-and-rights"></a>
<a id="8-handoff"></a>

## Keep reading

[Reading observations](../docs/observation.md) · [Cuts and timing](../docs/editing.md) · [What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/main/docs/observation.md)
