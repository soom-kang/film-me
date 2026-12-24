# From Brief to Master

**English** · [한국어](workflow.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Follow a short travel film through nine stages, then use the [stage table](#stage-by-stage) to find the conditions for moving on.

![Brief, Ingest and Discover prepare the footage. Pilot, Review and Master each end with a decision from you.](figures/workflow.svg)

[Full-size figure](figures/workflow.svg) · [HTML source](figures/workflow.html)

## The harbor film

The people, dialogue and choices in this example are fictional. There is no recorded end-to-end delivery yet.

### The first request

After a day at the harbor with friends, you confirm access restrictions and put two videos and a photo in `input/harbor/`. In Orca you open an Astra 6.3 xhigh Coordinator session and send [a first request](getting-started.md#make-the-first-request) with `$film-flow`.

> Keep the bit where my friend asks a question and walks out of frame.

You want to compare two short cuts of the same event before choosing a Director. Without opening any footage, the Coordinator asks who can appear, whose voice can be heard, which models may participate and how much you can spend. You agree that graphics are optional. These decisions make up the **Brief**.

The isolation and registration steps in this example and stage table describe Protected, the default. In [Personal](../workshop/README.md#personal), accept shared access risks and approve the list before sharing scoped copies with verified sessions. Neither comparison nor Audience viewing has enforced isolation.

You and the operator confirm [file and network isolation](getting-started.md#isolation-and-playback) for each role. Once isolation, versions and permissions are in place, the Coordinator opens a **Run** for this film and records the details in `run.json` and `brief.md`.

### Protect the people at the pier

You write the [boundary record](workspace.md#boundary-record) yourself. Ingest can now begin. Workshop registers the originals and places a round mask over everyone. On your own machine, play the originals and choose the friends who may appear. Leave the passing tourists masked. This treatment of both picture and sound produces a **protected copy**. Each model sees only copies released to its session.

### Two Pilots and approval 1

Discover is the first time a model studies the footage. On a small shoot with no Director yet, the Coordinator watches and listens to just one event. The horizon establishes orientation. The Coordinator writes who asked what and when they left in `moments.md` and marks the observation `pilot_only`.

Astra and Opus each receive a **packet**, a set of materials authorized for a single session. Both get the same protected footage, location sound and neutral Brief. Neither sees the other's work. Each writes a short `story.md` and instructions in `edit.json`. The Coordinator checks the scope. Workshop makes the Pilots for a shuffled, anonymous comparison.

In `pilot-a.mp4` we cut to another friend's reaction as the question ends. In `pilot-b.mp4` we stay on the empty pier. The pause makes you laugh. You choose B. **Approval 1** selects the Director and direction. Only then does the Coordinator reveal that Opus made B.

### Let the waves carry the cut

The Coordinator confirms that the same Opus session continues and hands authorship of `moments.md` to the Director. Access covered only one event, so you issue a [fresh packet and grant](architecture.md#after-the-first-approval) for the film.

The Director studies the remaining footage and photo, settles orientation, completes `moments.md` and writes the full `story.md` in `revisions/r01/`. Before Edit, confirm that [all ten reference works](getting-started.md#reference-records-before-edit) have been studied.

In the rough cut the pier disappears too quickly. The Director keeps the picture a beat longer and lets the waves run into the next shot. There is room to laugh. In `edit.json` the picture and sound now end at different times. A `range` request lets the Director hear the cut with the dialogue on either side.

### A little lighthouse

“Oh, the light's on.” The words arrive before the next image. The Director wants a tiny lighthouse to blink twice. You share the [lamp example](../workshop/kit/templates/lamp.tsx). The Director retimes it to the line, writes `gfx/lamp/index.tsx` and submits `requests/q07.json`.

The Coordinator relays `q07`. When you run `gfx export`, Workshop assigns a separate job ID, here `j01`. You carry the bundle to a [render VM](../workshop/renderer/README.md) with no network or footage, inspect the transparent result and accept it with `gfx accept`.

The Director places `j01` in `edit.json`. In the excerpt the lighthouse covers a smile. Moving it up into the sky saves both the smile and the light. The drawing was optional, so it could also have come out.

### A first viewer and approval 2

At Polish the Director adjusts timing, sound and captions and requests a full `preview.mp4`. Workshop **freezes** the edit, source versions, masks and graphics used for this preview. The Director watches and listens to a permitted copy from start to finish.

Because the film includes a drawing, you first watch it all the way through for private content. Release the copy to another session from your own terminal. This safety decision is separate from approval 2.

Review starts with the first safe full preview. With Opus directing, a fresh Astra session is the Audience. It watches and listens once without rewinding. Its words go verbatim into `audience.md`.

Only after watching and hearing the same `r01` in full do you read the response. The viewer wondered if the friend would come back. You keep the pause. **Approval 2** fixes this preview, its frozen edit and output settings. A longer pause would require `r02` and another full viewing by you.

### Master and approval 3

The Coordinator requests output. Workshop uses the frozen `r01` and the originals to make `output/film-flow/RUN_ID/r01/a01/master.mp4`. No new model decision is needed.

Watch and listen to that exact file in full. The question ends, the pier empties and the next shot opens over the waves. Accepting this file records **approval 3** and completes delivery. Sharing or uploading needs separate permission.

[Models](models.md#model-assignments) · [Tools](architecture.md#feature-guide) · [New Mac](getting-started.md#installation-guide)

## Stage by stage

| Stage | Owner | Work and record | Proceed when |
| --- | --- | --- | --- |
| Brief | You, Coordinator | Agree on scope, versions, isolation, models, media, visible faces, voices, required and optional effects, delivery and cost in `brief.md` without opening media | Terms agreed |
| Ingest | You, Coordinator, Workshop | After your boundary record, register originals and mask everyone. Decide locally who may appear and which cases to hold | Registration and your review complete |
| Discover | Depends on scale | Observe released copies. Record evidence for moments, orientation, clocks and names | Assigned coverage complete |
| Story | Director | Full `story.md` for a named Director, a short treatment per competitor | Treatment ready |
| Pilot | Director | Cut the event | Approval 1 |
| Edit | Selected Director | Assemble the full story in `edit.json` | Complete rough cut |
| Polish | Same Director | Refine pacing, sound and captions | Director watches and hears the full preview |
| Review | Audience, you | First impressions and revisions on the full preview | Approval 2 |
| Master | Coordinator, Workshop, you | Render `master.mp4` and watch it in full with sound | Approval 3 |

Models make no picture judgments during Ingest. Bind each packet to one session before its first delivery. Read and register notes or stories yourself before they cross sessions. See [Workshop steps](../workshop/README.md#production-sequence).

Before Pilot, establish orientation for that event. Before Edit, collectively watch all permitted footage with sound, examine every photo and justify orientation even for unused sources. Complete the [initial study](references.md). Record `시청하지 못함` (could not watch) and stop dependent work if required picture or sound is unavailable. Document genuinely silent originals separately. Watch the complete preview after polishing.

Stop if Orca reports a different model or effort. Keep the selected Director in one session through finishing.

## Graphics inside the edit

A named or selected Director can use this loop from Pilot through Polish within the same nine stages.

1. **Choose.** Stop here if cuts and ordinary captions suffice. Otherwise you can send selected materials, kit entries or cards.
2. **Draw.** The Director writes source and a request in the assigned edit folder. The Coordinator relays an ID without judging the design.
3. **Accept.** You transfer the bundle, then inspect and accept the VM result. Keep code execution off the host.
4. **Watch an excerpt.** Request a `range` with neighboring dialogue. Move or remove anything that hides an expression.
5. **Watch the film.** Inspect the result in the new revision's full preview.

If a **required** effect fails, stop and tell the user where and why. If an **optional** one fails, report it to the Director for another approach. See [graphics](../workshop/README.md#graphics) and [scene composition](../workshop/README.md#scene-composition). After approval 2, saving a [template](materials.md#keep-a-template) is a separate, optional decision.

## Choosing a Director

![Two candidates cut the same protected event independently. You pick a shuffled Pilot before finding out who made it.](figures/pilot.svg)

[Full-size figure](figures/pilot.svg) · [HTML source](figures/pilot.html)

A named Director writes the full story and makes one Pilot. Otherwise Astra and Opus work separately from identical protected picture, sound and a neutral Brief. Neither gets personal taste, reference cards, project skills, materials or a shared folder. Comparison excludes graphics, styled lettering, scene composition and skin treatment. A named Director may use these from Pilot onward. Compare at 720p for 60–90 seconds. Shorten both equally for short footage.

The Coordinator removes identity clues and presents the shuffled pair. Reveal authors only after approval 1. If neither works, revisit the Brief. Another Pilot requires permission.

## Who watches first

![A small shoot goes to the named Director or starts with one event. A large shoot uses an approved Scout.](figures/discovery.svg)

[Full-size figure](figures/discovery.svg) · [HTML source](figures/discovery.html)

**Small shoot.** A named Director covers everything. Without one, the Coordinator records just your chosen event or the first complete event in shooting order as `pilot_only`. After approval 1 the selected Director covers the rest and writes the full Story.

**Large shoot.** If one Director session may struggle or the material needs dividing by date or event, obtain approval for a Scout to watch and hear all required intervals. The Director revisits relevant moments.

Reserve Close look for unresolved ambiguity that could change the meaning. Obtain separate approval and stay within 10% of total Discover source duration, counting overlaps once.

## When to go back

Reopen approval 1 if the direction changes. A source or edit change, even moving one graphic, requires a new revision and approval 2. Exposure or revocation sends you back to the earliest affected step. See [roles](models.md) and [delivery](delivery.md).
