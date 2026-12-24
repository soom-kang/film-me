# Project skills

**English** · [한국어](skills.ko.md) · [Film Me](../README.md) · [Guide](README.md)

The [catalog](../workshop/skill-index.json) contains 27 guides written for Film Me. You decide which to share. The Director adapts them to the scene or leaves the cut alone. Film Flow v1.2.0 workflow v7 controls the process. [Project rules](../AGENTS.md) and [Workshop protection decisions](../workshop/README.md#protection-decisions) control access to picture and sound.

![You browse the local catalog and send selected entries. The Director can search only that packet.](figures/skills.svg)

[Full-size figure](figures/skills.svg) · [HTML source](figures/skills.html)

## What a clone contains

**A new Mac can browse all 27 guides without any external skill installation.** The v1.2.0 tag also contains 13 full project `SKILL.md` files. See [all entries](#all-27-skills).

| Group | Count | In the clone |
| --- | --- | --- |
| Project editions | 7 | The same `SKILL.md` as on the development machine |
| Replaced locally by external installations | 6 | The earlier project `SKILL.md` differs from the development machine |
| External installations only | 14 | Project guide only |

The 13 links under `.claude/skills/` point to those same 13 files in `.agents/skills/`. The six replacements and 14 additions account for **20 external installations**. At release, the user's separately managed installations, extra links and `skills-lock.json` stayed local. Redistribution terms also needed review. Cloning cannot reproduce those installations.

Installing another skill leaves the Director's permissions unchanged. [Catalog code](../workshop/catalog.py) reads project guides. It neither collects nor runs installed instructions or scripts. The Director can search only delivered entries.

## From a guide to an edit

Workshop handles editing, captions, compositing and delivery. Only a [render VM](../workshop/renderer/README.md) executes Director-authored TSX or HTML. The code connects requests through acceptance, placement and Master. **That path has yet to run end to end.** Development dependencies include Remotion 4.0.550 and React 19.3.1. The browser and VM remain unprepared. HyperFrames is separate.

| Label | Meaning |
| --- | --- |
| Guide | Use editorial judgment and write the result in `edit.json` or `story.md` |
| Optional | Consult only as needed in a permitted environment |
| Study, Reference | Research or implementation background |
| On request | Separate work outside default delivery |
| P1 | Remotion graphics and Workshop caption styling |
| P2 | HyperFrames graphics, Remotion routes and Workshop composition |

P1 and P2 describe the order features arrived in v1.2.0. Check `engine` for the actual tool. Both `remotion-captions` (P1) and `object-separation` (P2) use Workshop. Styling captions or placing existing lettering behind someone works locally. Only new TSX or HTML requires a [VM](getting-started.md#for-original-graphics).

Ignore instructions for remote fetching, telemetry, installation, upload or automated evaluation. Ask before spending or transferring material. Skills add no roles, permissions or approval stages.

## Choose by scene

| Decision | Start with |
| --- | --- |
| What do favorite scenes share? | `taste-distillation` |
| Would that principle help here? | `taste-application` |
| Who reacts to the question? | `watch` |
| How long should the empty pier stay? | `video-editing`, `yt-edit` |
| Where should the subtitle break? | `remotion-captions` |
| How should sound and color meet across the cut? | `ffmpeg` |
| How can lettering avoid a face or pass behind someone? | `object-separation` |
| Should we draw a new TSX graphic? | `remotion-best-practices`, `remotion-markup` |
| How should it enter and settle? | `remotion-motion-graphics` |
| Can one line show the journey? | `remotion-maps` |

At the harbor, start with `watch` to see the reaction. Consult `video-editing` for the length of the pause. If the moment reads without a caption, skip the caption guide.

## Send a guide to the Director

For a route to the harbor, the clone has no `remotion-maps/SKILL.md`. Its project guide still offers a useful principle.

> Draw a simple line that makes the order and direction clear. Exact scale can wait.

During a v1.2.0 Run, use your own terminal. Replace `RUN_ID` with `run` in `run.json`. Replace `director2` with the `--name` assigned to this session and revision by [the full-film packet](../workshop/README.md#renew-access-after-approval-1). A candidate packet cannot carry over.

Browse locally.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID browse --kind skill --word map --detail
```

Copy the entire `ref` for `remotion-maps` into the next command in place of `skill-remotion-maps@VERSION`. Use the entry's version, independent of the release number.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID give --packet director2 \
  --item skill-remotion-maps@VERSION --detail
```

Read the recipient and content. Enter the packet name to confirm. A `ready` result includes a `delivery` ID. Omitting `--detail` sends only purpose and limits, leaving out the advice above.

When the Director asks to search, local Workshop processes the request.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID find --packet director2 --word map
```

The reply lists IDs and delivery records for matching items already received. `empty` says only that this packet has no current match. You can choose and send another entry. See [catalog options](../workshop/README.md#catalog).

Only a named or selected Director can receive entries. **Keep the catalog and project skills away from comparison candidates and the Audience.** The delivery includes guidance, restrictions and categories. Skill originals and scripts remain local.

To animate that line, separately share the [route kit](../workshop/kit/route.tsx) or let the Director write TSX from scratch. Remotion renders in the VM. There is no GPS or external tile lookup.

## All 27 skills

[skill-index.json](../workshop/skill-index.json) holds the guide text. The clone column describes the v1.2.0 tag. Links open files in your current checkout. `lock` marks an external installation on the development machine. The six marked “changed” may therefore open a different version locally.

| Skill | Clone `SKILL.md` | Origin | Use | Scope and limits |
| --- | --- | --- | --- | --- |
| [video-editing](../.agents/skills/video-editing/SKILL.md) | Project edition | lock, changed | Guide | Choose events, cuts and timing for `edit.json` without a target duration or automatic edit rules |
| [taste-distillation](../.agents/skills/taste-distillation/SKILL.md) | Yes | Project | Guide | Separate observation, interpretation, reuse and reasons to omit |
| `taste-application` | No | lock | Guide | Apply color or rhythm from a card to this cut. Skip the fal production path |
| `taste` | No | lock | Optional | Borrow language for light and texture without imposing a genre |
| `content-engine` | No | lock | On request | Draft titles, descriptions and short-form ideas without publishing |
| [hyperframes](../.agents/skills/hyperframes/SKILL.md) | Project edition | lock, changed | Graphics P2 | Local HTML/CSS and SVG graphics. Workshop handles final editing and output |
| `hyperframes-cli` | No | lock | Graphics P2 | Isolated rendering and conversion only. No beacon, upload, public preview or remote rendering |
| `hyperframes-registry` | No | lock | Graphics P2 | Preapproved local blocks only. No new add or feedback submission |
| [media-use](../.agents/skills/media-use/SKILL.md) | Project edition | lock, changed | Optional | Place licensed images and icons. Exclude music, voice and effects generation |
| `reverse-any-video` | No | lock | Study | Record rhythm and layout principles from authorized intervals. No copying or downloading |
| `style-sampling` | No | lock | Optional | Adapt a style for a specific information shot only |
| `ffmpeg-skill` | No | lock | Reference | Look up filter and argument meanings. No scripts or automated scoring |
| [ffmpeg](../.agents/skills/ffmpeg/SKILL.md) | Yes | Project | Guide | Translate dialogue, ambience, color and joins into Workshop settings |
| [remotion-best-practices](../.agents/skills/remotion-best-practices/SKILL.md) | Project edition | lock, changed | Graphics P1 | Choose relevant subguides. Prefer the top-level entry over nested namesakes |
| [remotion-markup](../.agents/skills/remotion-markup/SKILL.md) | Project edition | lock, changed | Graphics P1 | TSX artwork, line layout and frame-based movement |
| [remotion-captions](../.agents/skills/remotion-captions/SKILL.md) | Project edition | lock, changed | P1 · Workshop | Style lettering for readability. `cue` sets speech time. Drawn text cannot replace captions |
| `remotion-render` | No | lock | Graphics P1 | Transparent PNG or ProRes 4444 pieces only. Cannot produce Master |
| `remotion-studio` | No | lock | Optional | The user previews graphics inside the VM. No revision changes by autosave |
| `remotion-elements` | No | lock | Graphics P1 | Licensed local elements only. External retrieval requires separate approval |
| `remotion-maps` | No | lock | Graphics P2 | Authorized local maps or hand-drawn routes with public names. No GPS or external tiles |
| `remotion-motion-graphics` | No | lock | Graphics P1 | Easing and staggered entrances for either Director. No mandatory layers, constant motion or automatic checks |
| `video-use` | No | lock | Guide | Dialogue edits and graphics ideas without separate transcription or automatic delegation |
| [object-separation](../.agents/skills/object-separation/SKILL.md) | Yes | Project | P2 · Workshop | Plan space and depth around people in `composites`. Workshop alone performs separation |
| [openchatcut](../.agents/skills/openchatcut/SKILL.md) | Yes | Project | Optional | Organize feedback on cuts and captions into a table for a new revision |
| [watch](../.agents/skills/watch/SKILL.md) | Yes | Project | Guide | Record actual coverage and gaps. Withhold from blind roles |
| [yt-chapters](../.agents/skills/yt-chapters/SKILL.md) | Yes | Project | On request | Draft chapters from the approved cut without publication or upload |
| [yt-edit](../.agents/skills/yt-edit/SKILL.md) | Yes | Project | Guide | Locate candidates in a permitted transcript, then replay picture and sound |

## Origins and rights

### Twenty external installations

The development machine uses a local `skills-lock.json`. These commits record the sources at v1.2.0. Check terms before obtaining matching originals separately. Use a different directory for comparison to avoid replacing a project file.

| Repository | Locked commit | Skills |
| --- | --- | --- |
| `affaan-m/ECC` | `88e768f59660` | `video-editing`, `taste-application`, `taste`, `content-engine` |
| `heygen-com/hyperframes` | `70b8ac7b4526` | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling` |
| `remotion-dev/skills` | `2d814248b820` | `remotion-best-practices`, `remotion-markup`, `remotion-captions`, `remotion-render`, `remotion-studio`, `remotion-elements`, `remotion-maps` |
| `haidrrrry/claude-remotion-skill` | `f76b998b8835` | `remotion-motion-graphics` |
| `kajisho5/ffmpeg-skill` | `6e452fe4f3f1` | `ffmpeg-skill` |
| `browser-use/video-use` | `43cfc5668335` | `video-use` |

License and redistribution terms need checking per skill. Check engine, font and asset rights separately before moving or distributing source, code, examples or materials.

### Seven project editions

These commits credit ideas. The project wrote its own guidance without downloading or copying the original files. Original license and reuse terms still require review.

| Name | Repository | Commit |
| --- | --- | --- |
| `ffmpeg` | `OpenMontageInc/OpenMontage` | `2e003e65fa99a0f329478a2c1cdcf26bc481933a` |
| `object-separation` | `Barty-Bart/motion-graphics` | `3d83d987d658601d8a1269eb691622bdcd427335` |
| `openchatcut` | `0xsline/OpenChatCut` | `43f4e08c3155e14fc0b01545cf6aa1890edab5a5` |
| `taste-distillation` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |
| `watch` | `bradautomates/claude-video` | `03ceb42f7fa2c4439aca01752118044baabffb8f` |
| `yt-chapters` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |
| `yt-edit` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |

### Earlier sources for the six replacements

The v1.1.0 guide also listed these as project editions. These are historical sources for the ideas. The installation versions are in the first table.

| Name | Repository | Historical commit |
| --- | --- | --- |
| `hyperframes`, `media-use` | `heygen-com/hyperframes` | `018e93a9156955fb7d081748b811a2be6ee30016` |
| `remotion-best-practices`, `remotion-captions`, `remotion-markup` | `remotion-dev/skills` | `2d814248b8204fd4ee081ec67a8d334f020a3b88` |
| `video-editing` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |

## Maintenance

- Edit project editions in `.agents/skills/<name>/SKILL.md`. The Claude paths are relative links.
- Leave local installations, extra links and `skills-lock.json` alone unless the user requests a change. Preserve the six local replacements.
- Update this list and `workshop/skill-index.json` together when coverage changes. Reserve claims about engine behavior for observed results.
- Link to [Workshop](../workshop/README.md) for commands.
