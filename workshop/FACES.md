# Face masks in Workshop 1.10

Apply [1.10 discovery](COVERAGE.md#review-first) first. Inherit other 1.6 rules. Resume each earlier film on its original contract.

**Local 1.10.0 · new Runs only.** Use the paired source trees, workflow v8, engine 7 and palette 4. From Film Me run `.venv/bin/python -m workshop session --inherit` in the actual Orca Codex main chat before creation. Require supported=true, the same workspace and matching entry rules. Inherit the verified model and effort within host policy. Keep the original owner and versions for existing Runs. Use contract `1.10` in edit.json. Apply [1.10 discovery](COVERAGE.md#review-first) before 1.6 rules.

[한국어](FACES.ko.md) · [Workshop CLI](README.md)

<a id="preview-first"></a>
## When masking starts in 1.10

Keep `husband` in Brief `face_roles`. When setting or changing `husband_blur_from`, put the user's explicit instruction for this film and its provenance in `source`. Omitted settings retain their previous values. A missing role or invalid value stops with `invalid_husband_blur_scope`. A conflicting husband interval in `privacy` stops with `conflicting_husband_privacy`. Preserve interval protections.

| Value | Where the husband's face stays visible |
|---|---|
| `pilot` or initially omitted | Nowhere |
| `micro` | Private A/B, their repairs and copies |
| `balanced` | The above and any mix before Approval 1 |

Use the assignment’s `effective_face_roles` throughout this chapter. Keep all other required masks. For an empty list skip mask discovery, role questions, presence rows and blur effects. Use `snapshot`. For remaining roles use `face-track`. On `use_snapshot` or `face_track_required`, reconcile the command with the assignment. Skipping a role provides no evidence of absence or completed mask review.

Carry only the chosen style across Approval 1. Rebuild repeated shots from sources. Apply standard masking to the husband in the first full preview, film excerpts, revisions, teaser, conform and Master. Check the real files and hold delivery for unresolved exposure or wrong masks.

In earlier v8 contracts, use the Brief's `face_roles` directly. With no such roles, omit both `presence` and `face_blur`. Masks in edit previews and renders do not anonymize source observations. Apply production and transfer restrictions before assigning or observing material. Keep contract 1.4 edits on their original [face blur path](README.md#face-blur).

## Protection and type in palette 3

In 1.5.7 the current snapshot's `visual` also binds displayed pins and accents. Even with reused source tracking, inspect the current displayed frames after framing, type or mask changes. Contact between topmost protection and the estimated pin or accent area reduces readable time. Inspect actual type width, eyes, mouths and hands through zoom and shake in [each output](BALANCED.md#story-output). Keep `mask_check` and `work_segment` internal.

## Director

On each picture cut and permitted source overlay, add one `presence` row per continuous appearance state for every required role. Use the same scene within a cut, splitting on a cut or rotation change. These are fields of a cut, shown with example IDs.

```json
{
  "presence": [{
    "source_revision":"S001/v1", "scene":"sc2", "time_base":"1/1000",
    "start_pts":12000, "end_pts":14800, "role":"husband",
    "presence":"visible", "evidence":["34f32e8688b74fc7993578a2eb30cfb7"]
  }]
}
```

- Use the registered source and its time base. Source PTS ranges include the start and exclude the end. A still uses `[0,1)` at `1/1000`. Omitted `scene` defaults to the cut ID. Evidence must reference this assignment's actual `observe --source` picture observations spanning the interval. Provide more than one ID if necessary.
- Mark `visible` even for a face missed by detection. Mark `absent` only after checking the image. An unexplained face conflicts with absence. Missing, uncertain (`uncertain`) or unsupported appearances need review. Audio alone cannot establish presence.
- Run `.venv/bin/python -m workshop face-track --run example --task dir-a --edit` in the assigned Director session. The optional `--profile` must match the assignment. Start without effects. The owner checks local evidence and confirms roles. Use only the resulting analysis and track aliases for this assignment.
- After verifying that the final framing fully removes a face, keep `visible` and put the current `framing` ID in `outside`. The exception requires a confirmed track entirely outside the canvas, including margins, on every affected frame of a simple cut without tilt or composites. Recheck after any framing or revision change.
- In 1.5.7, [`shake`](EFFECTS.md#cut-accents) combines framing and movement on every edit frame. Recheck `outside`, automatic and manual masks and both joins when zoom or shake changes. Screen graphics never count as masking evidence.

```json
{
  "effects": [{
    "type":"face_blur", "start_ms":0, "end_ms":2800,
    "selection":"include", "analysis":"ft07", "tracks":["t03"],
    "preset":"auto", "strength":"standard"
  }]
}
```

Effect times are milliseconds from the first displayed frame of this cut **after** speed changes, with the end excluded. Choose `include` or `exclude` with a nonempty, unique list of tracks. With `all`, omit `tracks`. All selected faces need confirmed roles and compatible strengths. Losing an excluded face stops that selection. Separate effects for different strengths. Use `standard` for a required role and `light` only for a distracting `bystander` or `bystander-<id>`. Leave other people clear. Split off any explicitly authorized Brief `privacy` interval and use `preset: privacy` with `strength: strong` there alone. Never put resolved presets in an edit.

For a missed profile or a crossing, replace the affected interval with a manual effect. Use the role as `target`. A single `box` stays fixed. For movement, replace it with `keys` containing increasing `at_ms` and `box` pairs that span the first and last displayed frames. Boxes use `[x,y,width,height]` fractions of the upright source before tilt, crop or zoom.

```json
{"type":"face_blur","target":"husband","start_ms":0,"end_ms":2800,"box":[0.31,0.15,0.18,0.24]}
```

Manual defaults are `auto` and `standard`. Use `temporary: {"method":"…","reason":"…"}` only when other repairs fail and the Brief still permits the result. A draft exception cannot pass into conform. Re-run `face-track` after each change.

### Inspect masks before handoff

In the analysis report, `analyses[].roles` lists confirmed matches and `masks` lists manual proposals. Empty lists say nothing about automatic mask coverage. Group open items for the same `basis` and `snapshot`. Send these two IDs once with any changed cues or missing evidence. The owner retrieves the ranges in Workshop. Supply cut, clock, analysis or mask and observation IDs only for details the owner cannot retrieve. Keep the draft stable during review.

Repeat `face-track` and manual inspection requests can reuse source tracks from the last analysis in this assignment. Each cut must match the source and range, picture access, presence evidence, detection and tracking settings, and applicable mask conditions. Workshop recomputes role matches and frame coverage for the current composition.

Read `face_preview.state` on `survey --edit` or `observe --edit` picture samples rendered at the assigned height.

| Value | Meaning and next action |
| --- | --- |
| `snapshot` | The preview restores the latest resolved mask positions for this assignment and edit using the render path. Match `face_preview.snapshot` to the returned ID. Check crossings, turns and frame edges for gaps or overlap with other people. Repair before handoff. |
| `draft` | Composition only. Automatic masks are omitted. For `reason` of `face_track_required` or `edit_changed`, track the current edit. For `mask_review`, resolve the pending items and repeat tracking. |
| `not_requested` | The Brief has no required face roles. |

Samples are for observation only. Inspect every frame of manual proposals and check the actual rendered file separately.

## Owner

One `mask_check` can cover multiple proposals from the same snapshot. Include each complete proposal in a requested range and record each decision separately. Confirmations for the other Pilot can arrive without interrupting this assignment's analysis.

Use [task records](README.md) with the exact assignment, place, profile, evidence and current basis.

1. For `role_required`, match the local sample PTS and box to authorized pictures and known cues. A `confirm` of kind `role` uses the analysis basis and a value containing `source_revision, scene, time_base, start_pts, end_pts, analysis, track, role`. Confirm only the unambiguous interval. An identity is never inferred from a nearby track.
2. For `mask_check_required`, request `extract` with purpose `mask_check` on the current snapshot. Check the entire proposed interval at 25 fps in its actual framing. Confirm `manual` or `temporary` against the extract basis, giving exactly `role, cut, from_frame, to_frame, mask_id`. Frame ranges use the global 25 fps clock, end excluded. Check the strength and any overlap with bystanders. Return unusable proposals for repair.
3. Keep pending results internal. A saved confirmation alone cannot authorize sharing. The Director repeats analysis until no required range is pending. Confirmations apply at the checked resolution only. Recheck 540p masks when switching to 360p. Display at 12.5 fps may reuse the checked 25 fps subset.
4. At conform, verify all 25 fps frames. Changed analyses require an unambiguous match in both directions, at least two common PTS and IoU ≥ 0.5 at every common sample. Resolve `track_rebind_required` or `temporary_mask` in a new conform assignment for the same Director with the prior edit as base. Preserve the edit apart from mask repairs. For `analysis_refresh_required`, replace the previous assignment's alias with the current one after checking the match. Check manual replacements at 720p. Reconfirm detail ranges and inspect the actual 1080p detail and Master outputs using the frozen masks. If those fail, stop delivery and reopen the affected decision.

### Record multiple inspections

The owner reads selected cuts with `workshop task --run ID --analysis BASIS --cuts CUT ...`. Omit `--cuts` for all cuts. Add `--pending` to group only unresolved cuts from the current snapshot, with shared `columns`, track samples, unconfirmed masks and available evidence IDs. For a long list start with `--pending --compact` to see `cuts_by_reason`. Then use `--pending --cuts CUT ...` for the evidence. `pending_ranges` is the total before filtering. With both options name only pending cuts. After individual inspection submit `action=confirm_faces` via `task --file` with `task`, `place`, `profile`, `snapshot`, `kind`, `basis` and 1–256 `items`. Keep the edit fixed and group only by identical kind and basis.

- For `role` use the current analysis basis. Each item has a unique `id`, source observation IDs in `evidence`, `cut`, `track`, `role`, `start_pts` and `end_pts`. The cut supplies the source revision, scene, time base and analysis ID.
- For `manual` use the same `mask_check` extract basis for the current snapshot. Each item has a unique `id`, `evidence` including that basis and the manual `value` above. Use individual `confirm` for temporary exceptions.

Any mismatch rejects all new confirmations. An error's `item_index`, when present, starts at zero. A successful request counts new records in `accepted` and identical previous ones in `reused`. The Director runs `face-track` again.

### Balanced revisions by the same Director

To revise the latest adopted edit with required masks, set `reuse_faces: true` on `assign` with the complete `base` and necessary source grants. Omit `cuts`. Require the same Director session, model, selected direction, profile, height and a valid prior snapshot. For each reused source revision, both assignments must explicitly grant the same nonempty picture ranges in `sources`. Workshop merges adjacent and overlapping ranges. Access through `base` cannot supply a missing grant. With no matching source, `invalid_face_base` stops the reuse request. Omit `reuse_faces` and gather current evidence. Prior confirmations apply only to cuts matching the source revision, effective permissions, presence evidence, frames, geometry, overlapping layers and mask conditions. Preserve the exact `presence` on these cuts. The Director may leave the previous automatic selector on an eligible unchanged cut. Workshop binds it to the local analysis only after the track hash, track table and sample identity match. Use the current analysis for decisions. On `analysis_refresh_required` update the selector and review the affected cut again. Supply current evidence on changed cuts.

`reused_cuts` counts matched cuts and `rebound_selectors` counts reconnected automatic selectors. A custom composition excludes the overlapping intervals from reuse. Unrelated cuts remain eligible. Revisit temporary masks, outside-frame claims, custom compositions and cuts without compatible records. Reconcile every displayed frame, actual output and required user decisions on the new revision. Keep the existing conform recovery route separate.

### Rechecking one assignment

For a repeated balanced `face-track`, Workshop checks current evidence, source access, selectors and role decisions. It can reuse a resolved cut's 25 fps decisions and automatic coordinates from the same task's verified snapshot only when the source picks, visible frames, composition and overlapping layers, permissions, model settings, tracks, masks and confirmations match. A pending, temporary, outside-frame or composited cut runs again. Missing reuse metadata also triggers fresh calculation. `task --metrics` records `reused_face_cuts` in the event separately from `reused_cuts` carried from an adopted base.

An internal `mask_check` analyzes the touched layers and hashes their sources, including overlapping audio and caption speech. An active composition across the requested envelope keeps the full path. The scoped result cannot become a snapshot or authorize delivery. Inspect the full proposed range at 25 fps. Keep the complete face pass and actual output checks.

## Local runtime

`auto` resolves to `fast` in pilot, micro and balanced, and `natural` in conform. Sampling uses source PTS at roughly five or two to three 25 fps frame intervals. Privacy and uncertain movement use denser sampling. FilmVision applies the frozen, feathered ellipse on each layer before rotation and layout. Scene cutoffs, movement, smoothing, strength and blur margins are initial settings. Inspect results especially at crossings, in profile, in reflections and near edges. A successful command cannot establish that a face is unrecognizable.

- Apple silicon CPU, [OpenCV](https://github.com/opencv/opencv) core (Apache-2.0), `opencv-python-headless==4.13.0.92`, OpenCV runtime `4.13.0`. Review the wheel's bundled components separately before redistribution.
- [YuNet upstream](https://github.com/ShiqiYu/YuNet) and [OpenCV Zoo export](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) are separate sources. The selected local export is `cache/models/face_detection_yunet_2023mar.onnx`, SHA-256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`. Retain the MIT notice in `cache/models/yunet-LICENSE` with any authorized copies.
- Local `cache/models/yunet-approved.json` must match the approved `sha256`, `opencv` runtime and `approved: true`. An unavailable runtime or mismatched model leaves manual placement available. Workshop performs no download. Reassess compatibility, provenance and redistribution terms before updating these pins.
- Keep `private/cache/faces/` and `private/face_tracks/` local. No facial embeddings or thumbnail archive are produced. Owner-only notes refer to source positions. Keep frozen coordinates and settings for reproduction. Only rebuildable caches are candidates for later cleanup.

## Contract 1.6

Group pending cues by role and reason within one revision. Retain each individual identity and interval decision.
