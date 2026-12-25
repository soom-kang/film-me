# From request to final file

**English** · [한국어](workflow.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Follow a short travel film from one chat message to delivery, then use the [step table](#step-by-step) to see who does what. You make three decisions along the way.

## The harbor film

The people, dialogue and choices in this example are fictional. There is no recorded end-to-end delivery yet.

### One message

After a day at the harbor with friends, you put two videos and a photo in `input/harbor/`. In Orca you open the Film Me project with an Astra 6.3 xhigh Coordinator.

> $film-flow Make the first episode from input/harbor/. Keep the bit where my friend asks a question and walks out of frame. Blur only my face and keep the location sound.

You have not named a Director, and both candidates are available. The Coordinator replies once and starts.

> Two Directors will cut the same scene from the folder you named. I'll apply the face blur and keep the location sound. Scenes and sound needed for the edit may be sent to the production model providers. I'll show you both Pilots when they are ready.

It opens a **Run** for this film and reads only the folder you named. File locations, lengths, tracks and frame times are gathered as the edit needs them. The originals stay untouched.

### Two Pilots

The Coordinator locates the event first. Astra and Opus use the same timed frames, transcript and level changes around the question. Neither sees the other's work. Each writes a short `story.md` and instructions in `edit.json`. Workshop renders both cuts with the recorded sound. You see them without names.

In `pilot-a.mp4` we cut to another friend's reaction as the question ends. In `pilot-b.mp4` we stay on the empty pier. The pause makes you laugh.

> B. Keep that pause.

**Your first decision** sets the Director and direction. Only then does the Coordinator reveal that Opus made B. The same Opus session continues with the whole film.

### Let the waves carry the cut

In the rough cut the pier disappears too quickly. The Director keeps the picture a beat longer and lets the waves run into the next shot. There is room to laugh. In `edit.json` the picture and sound now end at different times. Opus compares the frames and speech timing on both sides with `observe --edit`. It marks the join for you to hear in the preview.

Your face turns toward the camera in one shot, so the edit stores a blur for that person and those seconds. In another shot the tracking slips when you pass behind a post. The Director uses a wider angle instead.

### A little lighthouse

“Oh, the light's on.” The words arrive before the next image. The Director wants a tiny lighthouse to blink twice, starts from the [lamp example](../workshop/kit/templates/lamp.tsx) and retimes it to the line. The code runs only in a [render VM](../workshop/renderer/README.md) with no network or footage, which returns a transparent image.

In the excerpt the lighthouse covers a smile. Moving it up into the sky saves both the smile and the light. The drawing was optional, so it could also have come out.

### The full preview

After inspecting adjacent ranges in order, the Director hands in the edit. The Coordinator adopts it and renders the full preview for you. An optional Audience session gets samples of that version alone, in order, once. It marks the times it reached and any gaps.

> Keep the laugh around 2:10. Shorten the harbor view after it.

The same Director changes those cuts. Unrelated scenes stay as they were. You watch the revised preview and approve it. **Your second decision** settles the edit. If an Audience session was available, its first impressions are there as an optional note.

### The final file

Workshop renders the approved edit to a new `master.mp4` under `output/film-flow/RUN_ID/`. The question ends, the pier empties and the next shot opens over the waves. **Your third decision** accepts this file and completes delivery. Publishing or sharing it is a separate request.

[Models](models.md#model-assignments) · [Tools](architecture.md#feature-guide) · [New Mac](getting-started.md#installation-guide)

## Step by step

| Step | Who | What happens | You are asked when |
| --- | --- | --- | --- |
| Request | You, Coordinator | Name the folder, the film you want and any limits | The path or footage is unclear |
| Prepare | Coordinator, Workshop | Open the Run, read the named files, leave out unusable ones and count them | A required scene is missing or nothing can be used |
| Pilot | Director or two candidates | Cut one event, or one sample from a named Director | **Decision 1** |
| Edit and finish | Same Director | Build the whole film, refine timing, sound, captions, blur and graphics | A required shot, effect or sound judgment remains unresolved |
| Full preview | Coordinator, Director | Show the whole film and revise it with your notes | **Decision 2** |
| Final file | Workshop | Render the approved edit to a new file | **Decision 3** |

Extra cost, publishing, sharing outside the production and a change of named model are always separate questions. There is no separate step for start consent, file registration, transfer approval, viewing proof or technical checklists.

Only the orientation of the cuts in use matters. Reference research is optional. [Frames and speech timing](models.md#what-actually-reaches-a-session) can support an ordinary cut. If a requirement cannot be settled, the Director looks for an allowed alternative. If none works, you get the time and reason. Independent cuts can continue, but the affected edit stays open.

## Choosing a Director

![Two candidates cut the same event independently. You pick a shuffled Pilot before finding out who made it.](figures/pilot.svg)

[Full-size figure](figures/pilot.svg) · [HTML source](figures/pilot.html)

A named Director makes one Pilot. Otherwise Astra and Opus work separately on the same event, and you compare the two cuts without names. If only one candidate is available, local preparation finishes and you are asked whether to go ahead with that Director. If neither is available, no other model is substituted.

If neither Pilot works, say what should change and the direction is discussed again.

## Who watches first

On a small shoot a named Director starts from the sources. For a comparison, the Coordinator first finds one event and the chosen Director explores the rest after your decision. For a large collection an optional Scout looks for events at 1–2 frames per second. Close look can revisit a brief reaction at 5–12. Without a Scout the same small-shoot approach works event by event. The folder is never uploaded in bulk.

## Graphics inside the edit

1. **Choose.** Stop here if cuts and ordinary captions suffice.
2. **Draw.** The Director adapts an example or writes new source. The code runs only in the VM.
3. **Inspect an excerpt.** Compare the images and nearby dialogue times. Move or remove anything that hides an expression.
4. **Watch the film.** You see the result in the full preview.

If a **required** effect fails, you are told where and why. If an **optional** one fails, the Director finds another approach. See [materials](materials.md).

## When to go back

A new direction returns to the Pilot decision. A changed cut, caption or graphic leads to a revised preview. If a source file changed, only the cuts that used it are recalculated, and you see the affected Pilot or preview again. A failed render keeps finished files and resumes from the failed work. See [decisions and delivery](delivery.md).

“Carry on” resumes the film. “Make it again from the same footage” starts a new one. See [resuming a Run](workspace.md#resume-a-run).

## Resume only: contracts 1.0–1.3

The rest of this page continues a Run started before v1.4.0. Keep its original skill, owner, workspace and mode. The isolation and registration steps describe Protected. In [Personal](../workshop/README.md#personal), share only within the list approved for this film with verified sessions. Neither comparison nor Audience viewing has enforced isolation there.

![Brief, Ingest and Discover prepare the footage. Pilot, Review and Master each end with a decision from you.](figures/workflow.svg)

[Full-size figure](figures/workflow.svg) · [HTML source](figures/workflow.html)

### Stage by stage

| Stage | Owner | Work and record | Proceed when |
| --- | --- | --- | --- |
| Brief | You, Coordinator | Agree on scope, versions, isolation, models, media, visible faces, voices, required and optional effects, delivery and cost in `brief.md` without opening media | Terms agreed |
| Ingest | You, Coordinator, Workshop | After your [boundary record](workspace.md#boundary-record), register originals and mask everyone. Decide locally who may appear and which cases to hold | Registration and your review complete |
| Discover | Depends on scale | Observe released copies. Record evidence for moments, orientation, clocks and names | Assigned coverage complete |
| Story | Director | Full `story.md` for a named Director, a short treatment per competitor | Treatment ready |
| Pilot | Director | Cut the event | Approval 1 |
| Edit | Selected Director | Assemble the full story in `edit.json` | Complete rough cut |
| Polish | Same Director | Refine pacing, sound and captions | Director watches and hears the full preview |
| Review | Audience, you | First impressions and revisions on the full preview | Approval 2 |
| Master | Coordinator, Workshop, you | Render `master.mp4` and watch it in full with sound | Approval 3 |

Models make no picture judgments during Ingest. Bind each packet to one session before its first delivery. Read and register notes or stories yourself before they cross sessions. See [Workshop steps](../workshop/README.md#production-sequence).

Before Pilot, establish orientation for that event. Before Edit, collectively watch all permitted footage with sound, examine every photo and justify orientation even for unused sources. Complete the [initial study](getting-started.md#reference-records-before-edit). Record `시청하지 못함` (could not watch) and stop dependent work if required picture or sound is unavailable. Document genuinely silent originals separately. Watch the complete preview after polishing.

### Observation and comparison

![A small shoot goes to the named Director or starts with one event. A large shoot uses an approved Scout.](figures/discovery.svg)

[Full-size figure](figures/discovery.svg) · [HTML source](figures/discovery.html)

- **Small shoot.** A named Director covers everything. Without one, the Coordinator records just your chosen event or the first complete event in shooting order as `pilot_only`. After approval 1 the selected Director covers the rest and writes the full Story.
- **Large shoot.** Obtain approval for a Scout to watch and hear all required intervals. Reserve Close look for unresolved ambiguity that could change the meaning. Obtain separate approval and stay within 10% of total Discover source duration, counting overlaps once.
- **Comparison.** Candidates work from identical protected picture, sound and a neutral Brief. Neither gets personal taste, reference cards, project skills, materials or a shared folder. Exclude graphics, styled lettering, scene composition and skin treatment. Compare at 720p for 60–90 seconds, or shorten both equally. Another Pilot requires permission.
- **After approval 1.** Confirm the same session and issue a [fresh packet and grant](architecture.md#after-the-first-approval). Stop if Orca reports a different model or effort.

### Graphics and changes

You run `gfx export`, carry the bundle to the VM and accept the result with `gfx accept`. If the film includes a drawing, first watch it all the way through for private content, then release the copy to another session from your own terminal. See [graphics](../workshop/README.md#graphics) and [scene composition](../workshop/README.md#scene-composition).

A source or edit change, even moving one graphic, requires a new revision and approval 2. Exposure or revocation sends you back to the earliest affected step. See [delivery rules](delivery.md#resume-only-contracts-1013).
