# Approvals and delivery

**English** · [한국어](delivery.ko.md) · [Film Me](../README.md) · [Guide](README.md)

The Director can hold the empty pier for another beat. Once the preview exists, that choice means a new revision. If the export fails and the cut stays the same, it means a new attempt.

![A changed edit goes to a new revision and approval. An unchanged failed export goes to another attempt.](figures/delivery.svg)

[Full-size figure](figures/delivery.svg) · [HTML source](figures/delivery.html)

## Three decisions

| Approval | Watch | What you decide |
| --- | --- | --- |
| 1 | Pilot | Director and direction for this film |
| 2 | Full `preview.mp4` | Exact revision, source versions and output conditions |
| 3 | `master.mp4` | Acceptance of this Run, revision, attempt and file path |

Watch and listen from start to finish for approvals 2 and 3. Watch each revised preview in full. The Audience gives a single uninterrupted response to the first safe full preview. You see that response only after watching the same file. Revisions do not automatically get another Audience.

Workshop freezes the edit, source versions, masking, orientation, color, captions and tool versions when it creates the preview. In v1.2.0 that includes graphic sources and results, fonts, text motion, layer order, positions, silhouettes and tracking. Approval 2 binds those choices. The Master reuses them without rerunning the VM. Compression differs. Only a full viewing of the exact Master for the current attempt counts toward approval 3.

## If private material appears

Immediately stop sharing, approval and publication. Revoke the release. Workshop quarantines delivered copies and blocks dependent releases of notes, Pilots, previews and Masters. Record the recipients and times. Report the affected file ID and interval promptly without repeating sensitive content. **Copies already sent may be impossible to retrieve.** Deletion and external requests require the user's instruction.

A revoked release cannot be restored. Issue a new one when authorized. Return to the earliest affected stage. For a full edit, create a new revision and obtain approval 2 again. Leave the earlier reactions with the earlier cut. See [revocation and exposure](../workshop/README.md#revocation-and-exposure).

## The deliverable

The default is one MP4 with recorded dialogue and location sound. There is no added music or sound design. Request separate audio or cue notes in the Brief, subject to Workshop support.

```text
output/film-flow/RUN_ID/r01/a01/master.mp4
```

The Coordinator requests the Master from Workshop without another model Task. Never overwrite an earlier output. If a bound source changes or goes missing, use [source recovery](workspace.md#protect-the-sources). See [approval records](../workshop/README.md#approval-and-output).

## What changed?

| Change | Next step |
| --- | --- |
| Direction | Return to approval 1. |
| Edit or source version | New revision and approval 2. |
| Stricter mask, changed tracking or orientation on a used range, visible place name, macOS or tools | New revision and approval 2. |
| Revoked Director packet, grant or release the edit used | Deliver current authorized copies, then a new revision and approval 2. |
| Graphic changed or withdrawn, underlying material or kit revoked | Request a new drawing or remove an optional effect. Make a new revision and obtain approval 2. |
| Retired material | Keep existing revisions and Masters. Exclude it from new graphics. |
| Output conditions | Agree again before changing them. |
| Failed export under identical conditions | New attempt under the same revision. |

A longer pause at the pier becomes `r02`. A second export of an unchanged, approved `r01` goes in `r01/a02`.

## Attempts and recovery

Record every attempt in `run.json` before starting it, including the first. Record the final state and the cause of failure afterward. Stop on unknown status. One retry is available for the same revision and settings.

1. Confirm the failure and fix its cause.
2. Release the previous writer.
3. Record the new attempt.
4. Render to its new path.
5. Record the outcome and any failure.

Additional retries require explicit permission. When the cause is unclear, confirm transfer and cost approvals before requesting [technical advice](models.md). Send only a sanitized error. The adviser receives no media and does no editing or coding.

## Sharing and reuse

Approval 3 accepts a file. Uploads, publication and external sharing each need specific permission. Confirm participant consent and material rights first. A model needs a new grant and release for that exact Master. A hand-drawn graphic can leave its originating session in a result only after the user watches that result in full. [Keeping a template](materials.md#keep-a-template) requires a separate decision.

End-to-end delivery remains unconfirmed. See [workspace retention](workspace.md) and the [earlier stages](workflow.md).
