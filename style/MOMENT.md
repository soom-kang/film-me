# Recording events, reactions and places in `moments.md`

**English** · [한국어](MOMENT.ko.md) · [Film Me](../README.md) · [Explore the guides](../docs/README.md) · 1.5.7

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

## Keep one record per event

Connect an event ID to source aliases, revisions, track spans, surrounding events, evidence for order or simultaneity, conflicts and possible visits. Distinguish observed replies, silence and gestures from interpretation. Reference the decisions in `coverage.json` and editorial moves and returns in `story.md` by ID. Avoid copying transcripts and samples. For palette 3 the listener records times and observations in a unique `### note_ref` section using the actual note ID as the heading. Keep the text private.

## Reusable Blank Form

Copy this Markdown block into `moments.md` for each observed event. Omit legacy approvals and registration IDs.

```markdown
## Event `<event-name>`

| Field | Entry |
| --- | --- |
| Scope | `pilot_only` or full coverage |
| Event and source | Event ID, alias and revision, picture or sound track, source `[start_ms, end_ms)` |
| Order | Before/after, simultaneous or unknown, adjacent event IDs, evidence, conflicts and return cue |
| Listening references | Listener role, range IDs, actual PTS and time_base, permitted note ID or reason unheard |
| Repeat observation | Interval and reason to reopen it |
| Sampling | `<fps>` fps, `<frame-count>` PNGs opened, `at_ms` range |
| Direct evidence | Visual actions seen in frames, plus direct audio `none` or verified `audio_tool` return |
| Indirect evidence | 100 ms `rms_dbfs` levels and `--transcribe` text with status |
| Gaps | Unobserved spans, inter-frame gaps, unverified sound qualities, skipped files |
| Event boundaries | Trigger, action, response and source time when the reaction changes or settles. Note any missing setup or response. |
| Place and sound | Relevant clues such as a movement that could cue a heading, a view that shows arrival, a verified public place name or the span of continuous location sound |
| Ownership | Current writer and next owner at handoff |
```

## Example Note for S001

Here is a note prepared by the Coordinator before assigning Pilot candidates, using no WAV audio.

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

An event can happen without speech. If two walkers return to the same shop, record when they turned. Leave their reason open if it is unclear. Refer to an existing row for times already recorded. The Director uses these observations to shape [scenery and diary lines](../docs/creative-direction.md#landscape) and links edit times and text IDs in `story.md`. Keep interpretations and proposed diary lines out of the shared pilot notes.

Start general discovery at 1 to 2 fps and move to 5 to 12 fps for short reactions, keeping each request within 30 seconds and 48 frames. Never treat an empty `ok` transcript as silence, and never infer vocal tone without verified direct audio. On large footage, the Scout groups notes by date and place without ranking or dropping scenes, while Close look returns a separate 5 to 12 fps note when a brief reaction could alter meaning. No source needs an orientation verdict or clearance before Pilot or edit.

## When to Stop and Next Step

Pick a shared event before assigning the Directors. List its key moments in order, such as a question, a pause and a reaction. Keep both Pilots on that event.

Use `moments.md` for context. Record the source version, picture and sound intervals, observation IDs and gaps in [coverage](../workshop/COVERAGE.md). Each entry in `common.moments` needs `id`, `source_revision`, `pts` and `time_base`. Convert note times in milliseconds to the source clock.

After approval 1 the selected Director links keep or drop decisions and reasons to each range ID and includes the assigned `moments.md` and `coverage.json` in the result.

<a id="7-people-and-rights"></a>
<a id="8-handoff"></a>

## Keep reading

[Reading observations](../docs/observation.md) · [Cuts and timing](../docs/editing.md) · [What the crew saw and heard](https://github.com/soom-kang/film-flow/blob/main/docs/observation.md)
