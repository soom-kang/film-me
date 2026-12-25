# Decisions and delivery

**English** · [한국어](delivery.ko.md) · [Film Me](../README.md) · [Guide](README.md)

The Director can hold the empty pier for another beat. Once you have seen the full preview, that choice means a new version of the edit. If the export fails and the cut stays the same, only the output is made again.

![A changed edit goes to a new revision and approval. An unchanged failed export goes to another attempt.](figures/delivery.svg)

[Full-size figure](figures/delivery.svg) · [HTML source](figures/delivery.html)

## Three decisions in chat

| Decision | What you look at | What you decide |
| --- | --- | --- |
| 1 | Pilot, one or two | Director and direction for this film |
| 2 | Full preview | This version of the edit |
| 3 | Final file | Acceptance of that file |

Answer in your own words. “B. Keep the pause” settles the Pilot. “Shorten the harbor view after 2:10” asks for a revision. If an answer is unclear, you are asked again. Nothing else in normal production waits for you. There is no registration to confirm, no transfer to approve and no viewing to certify.

When you approve the full preview, Workshop renders the final file from the same frozen edit. It keeps the source versions, chosen ranges and frame times, effects, audio, captions and graphics from that preview. Compression differs, so the two files are not identical. Watch the final file before you accept it.

## The deliverable

The default is one MP4 with recorded dialogue and location sound. There is no added music or sound design. Ask in chat for separate audio or cue notes, subject to Workshop support. The final file goes to a new path under `output/film-flow/RUN_ID/`. Earlier files are never overwritten.

## What changed?

| Change | Next step |
| --- | --- |
| Direction | Back to the Pilot decision |
| A cut, caption, blur or graphic | The affected cuts and layers are remade, then a revised preview |
| A source file used in the Pilot | Affected cuts are recalculated, then that Pilot again |
| A source file used only in the full edit | Affected cuts are recalculated, then the preview again |
| Output conditions | Agree again before rendering |
| Failed render, same edit | The failed work resumes. Finished files and the edit stay intact |

Scenes unrelated to a change stay as they are. Any retry that would cost extra needs your decision. When the cause of a codec or render failure is unclear, a [technical adviser](models.md) may read a sanitized error. The adviser receives no media and does no editing or coding.

## Sharing and reuse

Accepting the final file ends production. Uploads, publication and external sharing do not follow automatically. Each needs your explicit request. Confirm participant consent and material rights first.

End-to-end delivery remains unconfirmed on a real film. See [workspace](workspace.md) for retention and [workflow](workflow.md) for the earlier steps.

## Resume only: contracts 1.0–1.3

These rules continue a Run started before v1.4.0 under its original contract.

- Approval 2 binds the exact revision, source versions and output conditions. The frozen record includes masking, orientation, color, captions and tool versions. From v1.2.0 it also covers graphic sources and results, fonts, text motion, layer order, positions, silhouettes and tracking.
- Watch and listen from start to finish for approvals 2 and 3. Only a full viewing of the exact Master for the current attempt counts toward approval 3.
- The Audience gives a single uninterrupted response to the first safe full preview. You see it only after watching the same file. Revisions do not automatically get another Audience.
- A model needs a new grant and release for an exact Master. A hand-drawn graphic can leave its originating session in a result only after the user watches that result in full. [Keeping a template](materials.md#keep-a-template) requires a separate decision.

### If private material appears

Immediately stop sharing, approval and publication. Revoke the release. Workshop quarantines delivered copies and blocks dependent releases of notes, Pilots, previews and Masters. Record the recipients and times. Report the affected file ID and interval promptly without repeating sensitive content. **Copies already sent may be impossible to retrieve.** Deletion and external requests require the user's instruction.

A revoked release cannot be restored. Issue a new one when authorized. Return to the earliest affected stage. For a full edit, create a new revision and obtain approval 2 again. Leave the earlier reactions with the earlier cut. See [revocation and exposure](../workshop/README.md#revocation-and-exposure).

### What needs a new revision

| Change | Next step |
| --- | --- |
| Edit or source version | New revision and approval 2 |
| Stricter mask, changed tracking or orientation on a used range, visible place name, macOS or tools | New revision and approval 2 |
| Revoked Director packet, grant or release the edit used | Deliver current authorized copies, then a new revision and approval 2 |
| Graphic changed or withdrawn, underlying material or kit revoked | Request a new drawing or remove an optional effect. Make a new revision and obtain approval 2 |
| Retired material | Keep existing revisions and Masters. Exclude it from new graphics |
| Failed export under identical conditions | New attempt under the same revision |

A longer pause at the pier becomes `r02`. A second export of an unchanged, approved `r01` goes in `r01/a02`.

### Attempts and recovery

The Coordinator requests the Master from Workshop without another model Task. Record every attempt in `run.json` before starting it, including the first. Record the final state and the cause of failure afterward. Stop on unknown status. One retry is available for the same revision and settings.

1. Confirm the failure and fix its cause.
2. Release the previous writer.
3. Record the new attempt.
4. Render to its new path, such as `output/film-flow/RUN_ID/r01/a02/master.mp4`.
5. Record the outcome and any failure.

Additional retries require explicit permission. If a bound source changes or goes missing, use [source recovery](workspace.md#restore-a-changed-source). See [approval records](../workshop/README.md#approval-and-output).
