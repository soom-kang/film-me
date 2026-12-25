# Editing materials

**English** · [한국어](materials.ko.md) · [Film Me](../README.md) · [Guide](README.md)

These seven approaches solve recurring editorial problems. The Director chooses after watching the scene. Nothing is applied automatically.

![M01 joins the question to a reaction. M06 lets the waves carry the cut. Watch the result in context.](figures/materials.svg)

[Full-size figure](figures/materials.svg) · [HTML source](figures/materials.html)

## Seven choices

| ID | Approach | Use when | Skip when |
| --- | --- | --- | --- |
| M01 | Dialogue pair | Joining question and answer or speech and reaction | Their relationship already reads in one shot |
| M02 | Delayed reaction or reply | The laugh comes after the words | Waiting reveals nothing new |
| M03 | A place at rest | A feeling needs time to settle | Repeated views slow the story |
| M04 | Vertical framing | Bringing portrait footage into the film | People or captions become too small |
| M05 | Light and faces | Both a face and the mood of a place matter | Treatment distorts skin or the scene |
| M06 | J-cut or L-cut with location sound | Sound can bridge a cut | The speaker becomes unclear |
| M07 | Hand-drawn accent | A small movement needs attention | Omit by default |

A J-cut introduces the next sound early. An L-cut carries the first sound into the next picture.

## At the harbor

A friend asks a question and walks out of frame. M01 connects speaker and listener. M02 stays for the puzzled expression. M03 holds on the empty pier. M06 keeps the waves under the next shot.

If the exit is already clear, skip M07. If one shot shows both expressions, even M01 can go.

## Before use

Confirm provenance, the right to use the material for this film and its intended audience, and the match between recorded version and file. Register the source, scope, version and reasons to use or skip a new item in the local library. Hold anything with unclear origin or rights. Replay the adjacent shots and listen for the dialogue.

Local details live in `workshop/materials/README.md`. Keep personal materials away from comparison candidates and the Audience.

## In a new film

The Director of a v1.4.1 film picks a material or kit example while editing, adapts it or leaves it out. You do not deliver items or approve each one. If you want a particular look, say so in chat.

> Use a small hand-drawn lighthouse when the light comes on. Skip it if it hides a face.

New TSX or HTML still runs only in the [render VM](../workshop/renderer/README.md). An original drawing belongs to its film by default.

To reuse a drawing in another film, ask in chat after you approve the full preview. The Coordinator extracts a draft, removes text and values that belong to this film and keeps it as a template with the scope you name. The [Workshop guide](../workshop/README.md#drawings-materials-and-notes) has the commands. Retiring or revoking a kept version affects every film on this machine, so only you can do it, [in your own terminal](#retirement-and-revocation).

## Resume only: catalog under contracts 1.2–1.3

**The steps below are for Runs started under contract 1.2 or 1.3**, where materials pass through packets and terminal confirmation. In v1.4.1 there are no packets or deliveries, and keeping a template needs no typed confirmation. The template format, the checks for film-specific text and rights, and the effect of retirement and revocation carry over.

### Share with the Director

Choose materials, kit examples and saved templates through `catalog`. Replace `RUN_ID`, `PACKET`, `ID@VERSION` and the example delivery ID with current values. Only a named or selected Director receives your choices.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID browse --word quiet --detail
.venv/bin/python -m workshop catalog --run RUN_ID give --packet PACKET --item ID@VERSION --detail
.venv/bin/python -m workshop catalog --run RUN_ID find --packet PACKET --word quiet
.venv/bin/python -m workshop catalog --run RUN_ID withdraw --delivery C0001 --reason "reason"
```

- Run `browse` and `give` in your own terminal. Without `--detail` the Director receives a summary, insufficient for creating a graphic.
- Kit details include dimensions, frame count and editable names. HTML examples use HyperFrames.
- Only you see the full source and rights records. A change to either while confirming prevents delivery.
- Items sent together are withdrawn together. Send them separately for independent control.
- Templates under `kept/NAME/VERSION/` can coexist across versions.
- Use the last command only to withdraw. It closes releases and deliveries containing dependent artwork too.

## Keep a template

*Steps for contracts 1.2–1.3. For v1.4.1 see [In a new film](#in-a-new-film).* An original drawing belongs to its film by default. You may approve individual templates separately. The three film approvals neither require nor grant permission to keep one.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID draft --rev r02 --graphic lamp --name lamp
.venv/bin/python -m workshop catalog --run RUN_ID keep --rev r02 --graphic lamp --name lamp \
  --version 1 --scope "My travel films"
```

1. Run `draft` on a frozen revision with approval 2. Find the exact `workshop/materials/kept/drafts/lamp-<origin>/` path in `next`. Only the names of film-specific parameters carry over.
2. **Before running `keep`**, edit the draft. Move specific words and values to `props` and complete `template.json`.
3. Read the description, rights, provenance, full source and changes presented by `keep`. Type `kept-lamp@1` exactly to confirm.
4. On another film find it with `browse --kind kept` and share anew with `give --detail`. The Director copies the source into the assigned `gfx/` folder, adapts it and declares `kept-lamp@1` in `materials`. Render and inspect again.

```json
{
  "name": "Lighthouse blinking twice",
  "use": "Mark the arrival of evening quietly",
  "skip": ["No link between the scene and a light"],
  "expect": "A hand-drawn lighthouse on transparency blinks twice",
  "rights": "Original drawing without third-party assets",
  "tags": ["light", "mark"],
  "size": [360, 180],
  "frames": 75,
  "props": {
    "blinks": { "about": "Frames where the light turns on", "default": [18, 40] },
    "light": { "about": "Light color", "default": "#ffd37a" }
  }
}
```

### Provenance

`draft` records Run, revision, graphic, `job_id`, approval 2 and frozen hashes once in `workshop/materials/kept/origins/`. This lives outside the editable folder. `keep` reads the draft only when that record matches the current approval and frozen material.

Each Run, revision and graphic has its own origin ID. Reusing `--name` elsewhere cannot reuse that draft. A deleted draft can be extracted again under the same name only from the same approval. A renewed approval 2 requires a new name. Never change or delete origin records.

### When to stop

| Evidence | Hold if |
| --- | --- |
| Origin | Missing extraction record or mismatched approval, job, frozen data or source |
| Actual use | Approval hash, `binding.json`, preview record, frozen list, job and source fail to connect, or the graphic never appeared |
| Current rights | Packet, material, preview or release was withdrawn, rights are uncertain, or a related kit or material was retired or revoked |
| Independence | Source or defaults contain non-ASCII characters, addresses or paths. Draft, name, version or scope retains location, caption, source filename or film-specific text |
| Parameters | `props` is empty or differs from names read by the source |
| Version | Conflicting version, identical content under another version or source matching a revoked template or kit example |

Decide before retiring the film's packet and releases. Once withdrawn, they cannot establish current rights.

Keep saved versions immutable. Revise a draft and assign a new `--version`. An identical request for the same version returns the existing entry. Local `origin.json` holds provenance, approval text, scope and underlying rights. The Director receives only the description, source, scope and associated kit version.

### Declare the received version

A new graphic whose source exactly matches a kept template must name its available `ID@VERSION` in `materials`. Declare at least one delivered version for identical sources. Missing or unavailable references stop the request.

This applies even in the original film. Continuing an identical definition and source in the same packet needs no new declaration. For changed values, send the template with `give --detail` and declare it before rendering.

### Retirement and revocation

Choose one action. To stop future use only, use the following command.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID retire --item kept-lamp@1 --reason "new version"
```

To block existing results and derived versions as well, revoke the item instead.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID revoke --item kept-lamp@1 --reason "rights issue"
```

| Action | New deliveries and drawings | Existing graphics, previews and Master | Derived items |
| --- | --- | --- | --- |
| `retire` | Block | Allow | Allow |
| `revoke` | Block | Block | Block |

Both actions are **irreversible across all Runs on this machine**. Read the impact in your terminal and type the exact ID, for example `kept-lamp@1`. A noninteractive terminal or a mismatch stops without change. Models cannot confirm for you.

Materials and kits follow the same rules. Retirement affects one version. Revocation also blocks derived templates through every generation and identical template source under other names or versions.

On `revoke`, the specified Run loses deliveries immediately, including releases and deliveries containing derived graphics. Other Runs clean up at their next command. If `withdraw` or `revoke` reports IDs and `unfinished`, the command failed to finish cleanup. Recorded withdrawals stand. Stop the receiving session, remove the obstacle and repeat the command to continue.

### What still needs your judgment

- Unmatched English names or lines, silhouettes and motion hidden in numbers can escape detection. Read the source.
- Even a single edit can prevent automatic attribution. The Director declares materials. Compare them with deliveries before `gfx export` and look for lightly altered revoked sources.
- Read-only files cannot prevent tampering by someone with sufficient access. You decide if the stated scope covers the new film.
- Saving never executes draft code. See the result in the next isolated render. The draft still contains source from the film until you choose to clear it.
- Revoking the original graphic later does not automatically revoke a saved template. Use `catalog revoke` separately if necessary. Previously shared copies cannot be guaranteed recoverable.

See [creative direction](creative-direction.md) and [Workshop](../workshop/README.md).
