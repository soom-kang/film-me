# Finding your final film file

**English** · [한국어](delivery.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

**1.10 delivery**　Leave cosmetic preferences for the user's first screening. Resolve required checks and serious viewing problems first. A/B hides Director names. When the [Pilot exception](../workshop/FACES.md#preview-first) applies, tell the user once that their husband's face remains visible. This exception ends before the first full film or film extract. Verify masks, required sound and direction in actual outputs. Deliver at `full_ready:true` without waiting for optional Audience feedback. Disclose unheard ranges, group comments by scene and never treat silence as approval.

Film Me 1.7.0 delivers one `output/film-flow/RUN_ID/rNN/aNN/master.mp4` at 1080p25 by default. Captions as separate files, chapters and shorter edits are on request.

1. Compare the anonymous Pilots at matching moments. Select a base and any elements to borrow from the other cut. An optional combination can clarify that choice before Approval 1.
2. Give feedback on the full `balanced` file. It can be 540p or 360p at 25 or 12.5 fps. If 12.5 fps skips a text movement or reaction, the Coordinator checks a 25 fps output of the same edit before sharing. Approval 2 applies only to the complete 720p25 `conform` screening with every agreed 1080p25 detail.
3. Check the resulting Master and accept that exact file in chat for Approval 3. Report any issue with the file and playback time so the Coordinator can find the matching edit and original frame.

The [v7 diagram](figures/delivery.svg) applies to earlier films. See [Workshop 1.6](../workshop/BALANCED.md) for owner commands and delivery records.

<a id="what-changed"></a>
<a id="what-needs-a-new-revision"></a>
<a id="attempts-and-recovery"></a>

## How revisions and attempts separate files

Every rendered folder stays fixed and is never overwritten. Film Me separates edit changes from render retries across two numbered folder levels.

| Stage | Path pattern | What advances the folder |
| --- | --- | --- |
| Anonymous Pilot | `work/film-flow/RUN_ID/private/neutral/PAIR/pilot-a.mp4` and `pilot-b.mp4` | Compare both copies together |
| Full feedback or screening | `work/film-flow/RUN_ID/private/renders/revisions/r01/PROFILE/RENDER_ID/preview.mp4` | Formats can coexist. A changed edit creates `r02`. |
| Screening details | `detail/NNNN.mp4` beside the conform preview | A changed range list requires a new bundle. |
| Master output | `output/film-flow/RUN_ID/r01/a01/master.mp4` | A render retry of the same approved revision uses `a02` |

You review and decide only in chat. After approval 2, the Coordinator runs `workshop master --run RUN_ID --rev r01 --attempt a01` locally with no extra model Task and no creative changes. The Master matches the approved preview in edit, effects, sound, captions, and graphics. Each attempt number works once, and Workshop records any failed attempt with its reason.

On FFmpeg exit 244, Workshop splits only eligible long spans and retries them once within the same attempt. When `recovered_segments` is present, inspect picture and sound at the recorded `joins` before delivery. If recovery fails, follow the [retry procedure](recovery.md).

<a id="three-decisions-in-chat"></a>

## Example from preview to acceptance

Suppose you approve full preview `r01`, where a speaker asks "Shall we go now?" on `S001` and the listener laughs a moment later. Before accepting `output/film-flow/RUN_ID/r01/a01/master.mp4`, you ask to hold the laugh longer. Assigning `r02` retires the `r01` preview approval, so the Director updates the edit and you approve full preview `r02`. If the Coordinator's render attempt `r02/a01` fails halfway, the revision stays `r02` and the retry writes `output/film-flow/RUN_ID/r02/a02/master.mp4`. Accepting that file in chat makes it your final delivery.

<a id="the-deliverable"></a>
<a id="sharing-and-reuse"></a>

## Checking, accepting, and keeping the file

- **Open the file at the reported path.** The Coordinator shares the exact path of the latest successful Master and the scope of review after the [required checks](#master-check). You never submit viewing proof, hashes or terminal commands.
- **Accept in chat.** Your plain acceptance in chat records approval 3 against the latest successful file and completes the film. If the file is missing or changed before acceptance, hold acceptance and check the frozen inputs before another attempt.
- **Keep project folders intact.** Archive your accepted `master.mp4` and manage backups of originals in `input/`. Earlier previews and attempts stay untouched, and keeping `work/film-flow/RUN_ID/` preserves the work record. A completed film stays closed.

<a id="resume-only-contracts-1013"></a>
<a id="if-private-material-appears"></a>

## When to stop and next step

Stop before accepting if you still want any cut, sound, caption, or effect change, and ask for a new revision (a change of overall direction returns to Pilot and approval 1). Stop before rendering if output conditions stated with the preview need to change, because the Coordinator must ask you first. Approval 3 finishes the local file only and never authorizes publishing or outside delivery without a separate explicit request. Next, open the reported `master.mp4`, watch and listen to the end, and reply in chat to accept it or request edits.

## Reviewing each output file

In 1.5.7 the Coordinator also uses the [output list](../workshop/BALANCED.md#story-output). Open overlapping windows within one file together and record outcomes by beat, item and phase. Inspect the same moment separately in each other file. Read the cleared branch and address at arrival. Follow eyes, impact lines, zoom and accent through the reaction, then check hands and masks when framing returns. A settled word alone cannot establish its entrance motion.

Listen across quiet holds as well as decorated exchanges. Include replies, laughs, speech tails, overlapping sound and joins after recovery. Source listening, levels, transcripts and Audience reports cannot establish output listening. Hold affected delivery when required listening lacks permission or a suitable tool. When only sound-effect taste is pending after verifying actual presence and timing, state the time and what remains unheard. Keep the existing separate notes for anonymous copies and the latest successful Master. Record `shown` after delivery.

<a id="story-checks"></a>

## Before delivery

**Before requesting a render**, the Director follows adjacent ranges of the composition in order. Apply the questions to each episode and fix weak passages. **After rendering and before sharing**, the Coordinator follows the actual files for this revision and applies the same questions. Notes, render success and effect counts cannot establish quality. Match the shared moments in each anonymous Pilot to the chart. Check how the requested elements work together throughout a micro cut. Cover the full film from opening to end, every detail in the approval bundle and the actual 1080p Master against the freeze.

### 1. Highlights

- [ ] Does the teaser run about 20–30 seconds excluding the separate main title and subtitle shot? If it differs, is there a reason in this film or request?
- [ ] Does each glimpse leave a question without giving the key joke or answer away in speech, text or the background?
- [ ] Can you recognize the chronological start after the title and locate the eventual payoff? Does the actual main title rise, hold long enough to read and clear? If a subtitle follows, does it ease in at a smaller size and add context for the first scene?

### 2. Story and diary

- [ ] Can a newcomer follow the setup, choices and outcome of each episode and orient themselves across time and place changes?
- [ ] Do lines and late reactions, setups and callbacks, and changes of feeling still connect?
- [ ] Are the evidence and voice of each [diary line](creative-direction.md#diary) clear? Does it appear at bottom center on the usual caption baseline in a single pair of parentheses as `( 자막내용 )`, separate in time from speech, titles and pins? Check both inner spaces even over two lines and leave time to read after the motion settles.

### 3. Effects and humor

- [ ] In each Pilot and every full-film episode, did the [bold treatment](creative-direction.md#beats) follow the first reversal through to later reactions and repeated gestures? Revisit any flat moments of surprise, mistakes, reveals, details and actions at their edit times.
- [ ] Do [native reactions](../workshop/EFFECTS.md#cut-accents) land on the shared moment and intended target? Check framing and masking across `shake` and keep text and pins steady. Do the open center of `impact`, the `arrow` tip and the `ring` direct the eye without covering expressions or gestures?
- [ ] Can you see both the **colored phrase** and **whole-caption motion** on the actual spoken line? Does the surprise land on time, with the text clearing for the listener’s expression and laughter?
- [ ] Does the scene heading enter on a visible action? After [each movement](../workshop/EFFECTS.md#kinetic-type) settles, is there at least 400 ms of hold and enough time to finish reading?
- [ ] Do punch-ins on key lines, quick zooms on expressions, dramatic pushes and returns to both people or a wide view land on their cues? Check masks and the viewer’s focus through each move.
- [ ] Do cues, slow inserts, replays and transitions follow the action and preserve its meaning and the ends of words? Distinguish effects seen or heard from requests beyond the [supported controls](../workshop/EFFECTS.md#timing).

### 4. Pace and reading time

- [ ] Can viewers understand the situation before the cut? Did a duration target cost a question, answer, laugh, quiet pause or aftermath?
- [ ] At display size, is there time to read once and look back at the face or view? Is the line clear of faces, hands, masks and other text?
- [ ] Is there room to rest after a busy stretch? Does a slower stretch give us a change in expression, light or sound to stay for?

### 5. Sense of place

- [ ] Do wide views, transit and small daily details convey time and atmosphere?
- [ ] Does the arrival heading move and clear before the verified public name and pin hold still at upper left for at least 800 ms with a name alone or 3 seconds with a verified public address? Check for repeated names or overlap with headings or diary lines.
- [ ] Can viewers linger through a wordless scene and see the place after the diary line clears?
- [ ] Do views, diary, waves, wind and street sounds flow together? Distinguish music permissions and support from what was actually used. Where music is supported, can we still hear speech and the place?

### Evidence and repairs

In existing notes, record **revision and file · edit time · observation · problem and fix · recheck** at relevant points. Explain inapplicable items. Never waive an agreed requirement. Keep the separate [output confirmation](../workshop/BALANCED.md#output-checks). Verify `diary` and `reaction` where the item is actually displayed on the assigned cut. Check subtitles, headings or reflections without their own effect requirement against the continuity requirement mapped to that cut. Credit the main title and the fixed pin only where each appears.

- **Picture.** Follow the roles, IDs, times and cues in `story.md` to the actual text. A single image cannot establish motion. Inspect multiple frames in sequence before entry, through movement and settling, during the reading hold and after clearance into the next reaction. Report the range and cadence of samples. Read at normal speed when possible. If reading room remains uncertain, shorten the line or extend the picture. Check any movement or reaction lost at 12.5 fps in a 25 fps output of the same edit before sharing. Retain [mask checks](../workshop/FACES.md) on every required frame and all detail comparisons.
- **Sound.** Follow the [required cue procedure](../workshop/EFFECTS.md#sound-evidence). Without direct listening, compare timed waveforms or spectra of the actual decoded output and the matching authorized source for onset, distinctive pattern and release. Transcript or level changes alone are insufficient. Once the cue and timing are identified this way, use `technical / verified` if no listening judgment remains, or `technical / listen_pending` if only mix taste remains. Give listening times and reasons in the latter case. Hold delivery if a required cue, its timing, dialogue meaning or a required listening judgment remains uncertain.
- **Repair.** Send the time and reason to the same Director. Fix an open draft in place. For a closed Pilot follow [single-side recovery](../workshop/BALANCED.md#pilot-repair). Give an adopted full edit a new revision. For an output-only failure preserve the edit and recover at the failed output step. Revisit both joins, linked teasers and payoffs, then the whole flow on the new result. Follow existing reapproval rules for changes after freeze.

<a id="master-check"></a>

### Before disclosing the Master path

1. The Coordinator compares the **actual 1080p25 `master.mp4` from the latest successful attempt** against the bundle frozen by Approval 2. Review the film in sequence, covering all five checks above, text, transitions, dialogue sync, required effects and [encoded sound](../workshop/EFFECTS.md#sound-evidence), plus every frame and boundary requiring masking. The screening review alone cannot clear this file.
2. If the file has not been viewed or any required evidence is missing, **withhold the file, path and link**. Report the affected range and reason, recover and recheck. Record neither `shown` nor Approval 3.
3. Once the checks are complete, note the attempt and findings in existing notes. With the path, distinguish visual coverage, sampling cadence and continuous playback from direct listening and technical evidence. If only mix preference remains, give listening times and reasons. Master has no separate `kind=output`. Follow the [`shown` and Approval 3 procedure](../workshop/BALANCED.md#master-delivery) only after actual delivery.

## Keep reading

[Approvals and revisions](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/production.md) · [Workspace and records](workspace.md) · [Recovering a local job](recovery.md)

## Contract 1.6

Disclose any unheard files after local technical review. Verified mode requires complete listening. Recheck sources and screen evidence before sharing and separate delivery from receipt time. [Integration](../workshop/README.md)
