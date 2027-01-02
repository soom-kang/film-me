"""Versioned snapshots, preview bundles and scoped, non-approvable extracts."""

import json
import os
from fractions import Fraction

from . import blur, coverage, edit, effects, face_tracks, library, observe, production as p, protected, render
from . import story_checks
from .core import (
    PREVIEW_FIRST, RATE, WorkflowIssue, balanced, contract_fields, digest, file_digest, inside, nearest, now, parse_json,
    private_dir, read_bytes, run_dir, scratch, stable_digest, supports_story, write_json,
)
from .workflow import draft, effect_windows, effective_face_roles, ident, live, policy, ranges, require, requirements

OUTPUTS = {"pilot": 720, "micro": 720, "balanced": 540, "conform": 720, "detail": 1080,
           "master": 1080}


def spec(profile, height=None, fps=None):
    require(profile in OUTPUTS and (profile == "balanced" or height is fps is None),
            "unsupported_profile", supported=OUTPUTS)
    height = OUTPUTS[profile] if height is None else height
    fps = "25" if fps is None else fps
    require(type(height) is int and (height in (360, 540) if profile == "balanced"
            else height == OUTPUTS[profile]) and fps in ("25", "25/2"), "unsupported_format",
            supported={"height": [360, 540], "fps": ["25", "25/2"]})
    return {"width": height * 16 // 9, "height": height, "fps": fps}


def labels(plan):
    return [library.label(e) for e in plan.sources]


def snapshot_data(run, record, task, key):
    require(key and task.get("snapshot") == key and key in record["snapshots"],
            "snapshot_required", review=True)
    row = record["snapshots"][key]
    require(row["snapshot"] == key and row["task"] == task["id"]
            and row["profile"] == task["profile"] and row["height"] == task["height"]
            and not task["expired"], "snapshot_expired")
    path = private_dir(run, "snapshots") / (ident(key) + ".json")
    data = read_bytes(path, "snapshot")
    require(digest(data) == row["sha256"], "snapshot_changed")
    kept = parse_json(data, "snapshot")
    faces = kept["faces"]
    if record["workshop_contract"] == PREVIEW_FIRST:
        brief = record["brief"]
        roles = effective_face_roles(brief, task["profile"])
        require(task["policy"] == policy(brief, task["profile"])
                and faces["policy"] == stable_digest([roles, brief["privacy"]]), "snapshot_expired")
    require(all(faces[field] == row[field] for field in ("task", "profile", "height", "edit"))
            and len(faces["pending"]) == row["pending_ranges"], "snapshot_changed")
    # A snapshot made before the explicit-grant check cannot bypass it at handoff.
    if task.get("face_base") and (shared := faces.get("face_base", {}).get("cuts")):
        base = record["edits"][task["face_base"]]
        prior = p.pick(record, base["task"])
        allowed = p.matching_picture_grants(prior["inputs"], task["inputs"])
        sources = {scene["cut"]: scene["source_revision"] for scene in faces["scenes"]}
        require(all(sources.get(cut) in allowed for cut in shared), "invalid_face_base")
    return row, kept


def no_faces(run, record, task, plan):
    require(not effective_face_roles(record["brief"], task["profile"]), "face_track_required")
    return face_tracks.analyze(run, record, task, plan, task["profile"], height=task["height"])


def pending_review(run, record, task, basis, cuts, *, compact=False):
    """owner의 현재 미결 목록. 추적 좌표와 근거를 묶어 감독이 별도 표를 만들지 않게 한다."""
    snap, kept = snapshot_data(run, record, task, task["snapshot"])
    require(snap["basis"] == basis and
            file_digest(run_dir(run) / task["output"] / "edit.json") == snap["edit"], "snapshot_changed")
    faces = kept["faces"]
    groups = {}
    for r in faces["pending"]:
        if cuts is None or r["cut"] in cuts:
            groups.setdefault(r["cut"], []).append(
                [r["from_frame"], r["to_frame"], r["role"], r["reason"]])
    require(cuts is None or set(groups) == set(cuts), "unknown_pending_cut")
    header = {"basis": basis, "snapshot": task["snapshot"], "pending_ranges": len(faces["pending"])}
    if p.selective(record):
        hints = {}
        for cut, rows in groups.items():
            for a, b, role, reason in rows:
                hints.setdefault((role, reason), []).append([cut, a, b])
        header["review_groups"] = [{"role": role, "reason": reason, "ranges": items}
                                   for (role, reason), items in hints.items()]
    if compact:
        by_reason = {}
        for cut, rows in groups.items():
            for reason in dict.fromkeys(r[3] for r in rows):
                by_reason.setdefault(reason, []).append(cut)
        return {**header, "cuts_by_reason": by_reason}
    result = []
    for row in face_tracks.describe(run, task, basis, list(groups)):
        cut = row["cut"]
        tracks = [[t[k] for k in ("track", "start_pts", "end_pts", "sample_pts", "box", "ambiguous")]
                  for t in row.pop("tracks")]
        masks = [[m[k] for k in ("mask_id", "from_frame", "to_frame", "role", "temporary")]
                 for m in faces["masks"] if m["cut"] == cut and not m["confirmation"]]
        result.append({**row, "pending": groups[cut], "tracks": tracks, "masks": masks,
                       "evidence": faces.get("review_sources", {}).get(cut, [])})
    return {**header,
            "columns": {"pending": ["from_frame", "to_frame", "role", "reason"],
                        "tracks": ["track", "start_pts", "end_pts", "sample_pts", "box", "ambiguous"],
                        "masks": ["mask_id", "from_frame", "to_frame", "role", "temporary"]},
            "cuts": result}


def restore(plan, kept):
    blur.restore(plan, kept)
    require(not plan.face_binding["pending"], "mask_review", review=True)


def recovery(run, record, task):
    place = task.get("face_base") or task.get("mask_recovery")
    if not place:
        return None
    base = record["edits"][place]
    prior = p.pick(record, base["task"])
    if record["workshop_contract"] == PREVIEW_FIRST and task.get("face_base"):
        require(prior["grant_basis"] == task["grant_basis"], "invalid_face_base")
    require(not base.get("expired") and prior["session"] == task["session"]
            and base["digest"] == prior["edit_digest"] == file_digest(run_dir(run) / place / "edit.json"),
            "recovery_expired")
    row, kept = snapshot_data(run, record, prior, prior.get("snapshot"))
    require(row["edit"] == base["digest"] and not row["pending_ranges"], "recovery_expired")
    return kept


def sound_gaps(plan):
    """현장음 클립이 배치되지 않은 구간. 효과음, 음소거와 실제 소리 크기는 별개다."""
    from .guard import subtract

    end = nearest(plan.frames / plan.fps * RATE)
    return [[a, b] for a, b in subtract([[0, end]], [[c.s0, c.s1] for c in plan.clips])]


def creative_windows(plan):
    """Prioritize imagined thoughts, then commentary, with context on the edit clock."""
    windows = []
    for item in sorted(plan.accents, key=lambda t: (t.role != "thought", t.f0)):
        if item.role == "accent":
            continue
        start = max(0, item.f0 * 40 - 3000)
        end = min(plan.frames * 40, item.f1 * 40 + 3000)
        if any(a < end and start < b for a, b, _ in windows):
            continue
        windows.append([start, end, item.id])
        if len(windows) == 30:
            break
    return sorted(windows)


def comparable_parent(run, record, task, parent, base):
    if not (parent["session"] == task["session"] and parent["adopted"] and not parent["expired"]):
        return False
    if record["workshop_contract"] != PREVIEW_FIRST:
        return True
    if (task["profile"] != "balanced" or task["base"] != "revisions/" + (record["latest_rev"] or "")
            or parent["output"] != task["base"] or not parent.get("snapshot")
            or any(parent.get(k) != task.get(k) for k in
                   ("model", "profile", "policy", "height", "direction", "grant_basis"))
            or parent["inputs"] != task["inputs"]
            or p.source_scope([*parent["inputs"], *p.leaned(parent)])
            != p.source_scope([*task["inputs"], *p.leaned(task)])):
        return False
    snap, _ = snapshot_data(run, record, parent, parent["snapshot"])
    return (not snap["pending_ranges"] and snap["edit"] == base["digest"] == parent["edit_digest"]
            == file_digest(run_dir(run) / task["base"] / "edit.json"))


def dependent_revisions(plan, rows, kept, grant_basis):
    """Review hints only. Bind actual timeline neighbours, including split audio and SFX tails."""
    clock = story_checks.SAMPLES
    masks = {}
    for mask in kept["blurs"]:
        masks.setdefault(mask["cut"], []).append(stable_digest(mask))
    deps = {name: {grant_basis} for name in rows}
    sources = {name: stable_digest(binding) for name, binding in plan.bindings.items()}
    spans = []
    for cut in (*plan.cuts, *plan.overlays):
        owner = getattr(cut, "cut", cut.id)
        deps[owner].add(stable_digest([sources[cut.entry["id"]], masks.get(cut.id)]))
        spans.append((cut.f0 * clock, cut.f1 * clock, owner))
    for clip in plan.clips:
        deps[clip.id].add(sources[clip.entry["id"]])
        spans.append((clip.s0, clip.s1, clip.id))
    for sound in plan.sfx:
        spans.append((sound.s0, sound.s1, sound.cut))
    for item in (*plan.captions, *plan.titles, *plan.decorations):
        spans.append((item.f0 * clock, item.f1 * clock, item.cut))
    for item in plan.decorations:
        deps[item.cut].add(plan.jobs[item.graphic]["sha256"])
    for scene in plan.composed:
        job = plan.jobs.get(scene.get("graphic"), {})
        key = stable_digest([scene, job.get("sha256")])
        for start, end, owner in spans:
            if start < scene["f1"] * clock and scene["f0"] * clock < end:
                deps[owner].add(key)
    direct = {name: stable_digest([row, sorted(deps[name])]) for name, row in rows.items()}
    active = []
    for start, end, owner in sorted(spans):
        active = [(stop, other) for stop, other in active if stop >= start]
        for _, other in active:
            if owner != other:
                deps[owner].add(direct[other])
                deps[other].add(direct[owner])
        active.append((end, owner))
    return {name: stable_digest([row, sorted(deps[name])]) for name, row in rows.items()}


def snapshot(args):
    run, started = args.run, now()
    args.preview = args.audio = False
    with p.ledger(run, owned=False, wait=True) as record:
        task = observe.assignment(args, record)
        profile = task.get("profile")
        require(profile in ("pilot", "micro", "balanced", "conform")
                and args.profile in (None, profile), "profile_mismatch")
        faces = bool(effective_face_roles(record["brief"], profile))
        require(faces == (args.command == "face-track"), "face_track_required" if faces else "use_snapshot")
    kind, name = task["output"].split("/")
    directory = protected.edit_folder(run, kind, name)
    with protected.working(run, kind, directory):
        plan = draft(run, record, task)
        if faces:
            checked = None
            if profile == "balanced" and task.get("snapshot"):
                _, checked = snapshot_data(run, record, task, task["snapshot"])
            result = face_tracks.analyze(run, record, task, plan, profile, height=task["height"],
                                         recover=recovery(run, record, task), checked=checked)
        else:
            result = no_faces(run, record, task, plan)
        gaps = sound_gaps(plan)
        kept = blur.record(plan)
        key = "draft" + stable_digest([run, task["id"], plan.digest, kept])[:32]
        path = private_dir(run, "snapshots") / (key + ".json")
        if not os.path.lexists(path):
            write_json(path, kept, new=True, mode=0o400)
        data = read_bytes(path, "snapshot")
        require(stable_digest(parse_json(data, "snapshot")) == stable_digest(kept), "snapshot_changed")
        summary = {"task": task["id"], "profile": profile, "snapshot": key, "height": task["height"],
                   "edit": plan.digest, "sha256": digest(data), "frames": plan.frames,
                   "basis": result["basis"], "pending_ranges": result["pending_ranges"]}
        with p.ledger(run, owned=False, wait=True) as current:
            current_task = observe.assignment(args, current)
            require(current_task == task and current["limits"] == record["limits"]
                    and face_tracks.confirmations(record, task, profile)
                    == face_tracks.confirmations(current, current_task, profile), "assignment_changed")
            protected.unchanged(directory, plan)
            if p.selective(current):
                from . import edit_samples
                previous = current["snapshots"].get(current_task.get("snapshot"), {})
                base = current["edits"].get(task.get("base"), {})
                prior = previous.get("cut_revisions", {})
                if not prior and base and not base.get("expired") and base.get("task"):
                    parent = p.pick(current, base["task"])
                    if comparable_parent(run, current, task, parent, base):
                        prior = current["snapshots"].get(parent.get("snapshot"), {}).get("cut_revisions", {})
                data = p.edit_bytes(run, task["output"])
                require(digest(data) == plan.digest, "edit_changed")
                rows, _, document = p.cuts_of(run, task["output"], data=data)
                # A shared style can affect multiple otherwise byte-identical captions.
                styles = {g["id"]: g for g in document.get("graphics", [])}
                # A neighbouring mask or title can move an unchanged caption.
                bands = {}
                for caption in plan.captions:
                    if hasattr(caption, "avoid"):
                        bands.setdefault(caption.cut, []).append(caption.top)
                for sequence in document["sequences"]:
                    for cut in sequence["cuts"]:
                        refs = {t["style_ref"] for field in ("titles", "captions")
                                for t in cut.get(field, []) if "style_ref" in t}
                        rows[cut["id"]] = stable_digest([rows[cut["id"]], sequence.get("change"),
                                                        [styles.get(ref) for ref in sorted(refs)],
                                                        bands.get(cut["id"])])
                if current["workshop_contract"] == PREVIEW_FIRST:
                    rows = dependent_revisions(plan, rows, kept, task["grant_basis"])
                summary["cut_revisions"] = rows
                # A rollback may revisit the same snapshot with a different predecessor.
                summary["change_set"] = edit_samples.change_set(prior, rows)
                result["change_set"] = summary["change_set"]
                result["joins"] = story_checks.audio_joins(plan)
            current["snapshots"][key] = summary
            current_task["snapshot"] = key
            p.event(current, args.command, started, task=task["id"], frame_llm_tokens=0,
                    pending_ranges=result["pending_ranges"], reused_cuts=result.get("reused_cuts", 0),
                    reused_face_cuts=plan.reused_face_cuts,
                    rebound_selectors=result.get("rebound_selectors", 0),
                    unplaced_sound_count=len(gaps))
        if plan.review_first and profile == "balanced":
            result["creative_windows"] = creative_windows(plan)
        if len(json.dumps(result, ensure_ascii=False).encode()) > 768:
            # The worker can open its own scoped details on demand. Never return raw tracks.
            suffix = "-" + stable_digest(result)[:16] if p.selective(record) else ""
            report = directory / f"{key}{suffix}.json"
            if not os.path.lexists(report):
                write_json(report, result, new=True, mode=0o400)
            require(parse_json(read_bytes(report, "face report"), "face report") == result,
                    "face_report_changed")
            result = {k: v for k, v in result.items() if k not in ("masks", "analyses", "pending", "creative_windows")}
            if p.selective(record):
                result["join_count"] = len(result.pop("joins"))
                result["change_counts"] = {k: len(v) for k, v in result.pop("change_set").items()}
            result["report"] = report.name
        result["unplaced_sound_count"] = len(gaps)
        if gaps:
            result["unplaced_sound_ms"] = [[a / 48, b / 48] for a, b in gaps]
        return {**result, "status": "review" if result["pending_ranges"] else "ready",
                "snapshot": key, "basis": result["basis"] or key, "profile": profile}


def apply_masks(run, record, task, plan, profile, height):
    require(profile == task["profile"] or (profile == "conform" and task["profile"] == "balanced"),
            "profile_mismatch")
    if plan.has_reactions and task.get("adopted"):
        require(task.get("visual") == plan.visual_key, "snapshot_changed")
    if not effective_face_roles(record["brief"], profile):
        face_tracks.analyze(run, record, task, plan, task["profile"], height=task["height"])
        plan.face_binding.update(profile=profile, height=height)
        return
    row, kept = snapshot_data(run, record, task, task.get("snapshot"))
    require(not row["pending_ranges"] and row["edit"] == plan.digest, "face_review", review=True)
    if (profile, height) == (row["profile"], row["height"]):
        restore(plan, kept)
    else:
        report = face_tracks.analyze(run, record, task, plan, profile, height=height, frozen=kept)
        if report["pending_ranges"]:
            reason = report["reason"] if task["profile"] == profile else "track_rebind_required"
            raise WorkflowIssue("review", reason, pending=report["pending"])


def observe_masks(run, record, task, plan):
    """Reuse only the current edit's masks. A draft can still be inspected for composition."""
    profile, height = task["profile"], task["height"]
    require(p.pick(record, task["id"]) == task and task["policy"] == policy(record["brief"], profile),
            "assignment_changed")
    reason = "face_track_required"
    if not effective_face_roles(record["brief"], profile):
        reason = None
    elif key := task.get("snapshot"):
        row = record["snapshots"].get(key)
        require(row and row["snapshot"] == key and row["task"] == task["id"]
                and row["profile"] == profile and row["height"] == height, "snapshot_changed")
        if row["edit"] != plan.digest:
            reason = "edit_changed"
        elif row["pending_ranges"]:
            reason = "mask_review"
        else:
            apply_masks(run, record, task, plan, profile, height)
            plan.face_binding["observation"] = True
            return {"state": "snapshot", "snapshot": key}
    face_tracks.analyze(run, record, task, plan, profile, height=height, observe=True)
    return {"state": "draft", "reason": reason} if reason else {"state": "not_requested"}


def confirmed_details(record, task):
    row = task.get("detail_confirmation")
    proof = record["confirmations"].get(row)
    require(proof and proof["basis"] == task["adoption"], "details_required", review=True)
    return proof["ranges"]


def inputs(run, record, place, profile):
    given = protected.commissioned(run, record, place)
    task = p.pick(record, given["task"])
    require(not task["expired"] and task["policy"] == policy(record["brief"], task["profile"])
            and effects.palette(run)["sha256"] == record["brief"]["palette"], "policy_changed")
    require(task["profile"] == profile or (profile == "conform" and task["profile"] == "balanced"
            and any(row["full_ready"] for row in record["renders"].get(place, {}).get("balanced", {}).values())),
            "profile_mismatch")
    if place.startswith("revisions/"):
        approval = next((r for r in record["approvals"] if r["approval"] == 1), None)
        require(approval and stable_digest(approval) == task["direction"], "direction_expired")
    if supports_story(record):
        from . import listening
        listening.require_ready(run, record, library.load_book(run), task, submitted=True)
    details = confirmed_details(record, task) if profile == "conform" else []
    config = {"task": task["id"], "adoption": task["adoption"], "profile": profile,
              "policy": policy(record["brief"], profile), "direction": task.get("direction"),
              "snapshot": task.get("snapshot"), "details": details, "edit": given["edit"]["digest"]}
    if supports_story(record):
        config["story"] = story_checks.binding(task)
    return task, config


def complete(run, record, place, plan):
    if place.startswith("pilot/"):
        labels_to_check = [i["source"] for i in record["edits"][place]["sources"]]
        if plan.has_story:
            from . import listening
            task = p.pick(record, record["edits"][place]["task"])
            book = library.load_book(run)
            listening.require_ready(run, record, book, task, submitted=True)
            labels_to_check.extend(listening.labels(record, book, task))
        p.recheck(run, record, labels_to_check)
        return
    result = coverage.report(run, record)
    if result["status"] != "ready":
        raise WorkflowIssue(result["status"], result["reason"] or "coverage_required",
                            pending_ranges=result["pending_ranges"])


def movie(plan, target, fmt, a, b):
    plan.display_fps = Fraction(fmt["fps"])
    previous = len(plan.recovered_segments)
    render.assemble(plan, a, b, "preview", target, protected.segment, (fmt["width"], fmt["height"]))
    target.chmod(0o400)
    result = {"frames": [a, b], **fmt, "fps": str(plan.display_fps), "sha256": file_digest(target)}
    if plan.has_story and previous < len(plan.recovered_segments):
        result["recovered_segments"] = plan.recovered_segments[previous:]
    return result


def public(row):
    result = {k: row[k] for k in ("basis", "render_id", "profile", "purpose", "format", "duration_ms",
                                   "path", "details", "full_ready", "fallback")}
    if row.get("recovered_segments"):
        result["recovered_segments"] = row["recovered_segments"]
    if "story_count" in row:
        result["story_count"] = row["story_count"]
        if "joint_review" in row:
            result["joint_review"] = row["joint_review"]
    return result


def preview(args):
    from . import deliveries
    run, profile, started = args.run, args.profile, now()
    pilot = args.command == "pilot"
    require(profile in (("pilot", "micro") if pilot else ("balanced", "conform"))
            and not args.packet, "profile_required")
    fmt = spec(profile, getattr(args, "height", None), getattr(args, "fps", None))
    kind, name = ("pilot", args.candidate) if pilot else ("revisions", args.rev)
    directory = protected.edit_folder(run, kind, name)
    place = f"{kind}/{directory.name}"
    with protected.working(run, kind, directory), scratch(run) as room:
        with p.ledger(run, wait=True) as record:
            task, config = inputs(run, record, place, profile)
            if not pilot:
                progress, _, _ = coverage.totals(record, library.load_book(run))
                if progress["status"] != "ready":
                    raise WorkflowIssue(progress["status"], progress["reason"] or "coverage_required",
                                        pending_ranges=progress["pending_ranges"])
        used = protected.tools()
        data = read_bytes(directory / "edit.json", "edit.json")
        plan = protected.open_direct(run, directory, data)
        require(config["edit"] == plan.digest, "edit_changed")
        fallback = None
        if fmt["fps"] == "25/2":
            if plan.frames % 2:
                fallback = "odd_frame_count"
            elif plan.has_story and story_checks.proxy_missing(task["targets"]):
                fallback = "story_frame_missing"
        if fallback:
            fmt["fps"] = "25"
        apply_masks(run, record, task, plan, profile, fmt["height"])
        plan.display_fps = Fraction(fmt["fps"])
        protected.settle_look(plan, room / "scene", 0, plan.frames)
        made = room / "render"
        made.mkdir(mode=0o700)
        hashes = {"frames_sha256": protected.write_frames(plan, made / "frames.jsonl"),
                  "frozen_sha256": protected.freeze(plan, made)}
        key = "rd" + stable_digest([config, fmt, hashes, plan.bindings, used])[:32]
        home = private_dir(run, f"renders/{place}/{profile}") / key
        if key in record["renders"].get(place, {}).get(profile, {}):
            with p.ledger(run, wait=True) as current:
                require(inputs(run, current, place, profile)[1] == config, "basis_changed")
                prior = deliveries.rendered(run, current, place, profile, key)
                complete(run, current, place, plan)
                return public(prior) | ({"fallback": fallback} if fallback else {})
        require(not os.path.lexists(home), "unregistered_output")
        with p.render_attempt(run, record, task, profile, key, config["details"]):
            full = movie(plan, made / "preview.mp4", fmt, 0, plan.frames)
            details = []
            if config["details"]:
                (made / "detail").mkdir(mode=0o700)
                for n, (a, b) in enumerate(config["details"]):
                    part = f"detail/{n:04}.mp4"
                    details.append(movie(plan, made / part, spec("detail"), a, b) |
                                   {"path": protected.placed_at(home / part)})
        (made / "edit.snapshot.json").write_bytes(data)
        write_json(made / "timeline.json", {"rev": plan.rev, "edit_sha256": plan.digest,
                   "engine": contract_fields(run)["engine"]} | protected.timeline(plan))
        rendition = {**config, "format": fmt, "render_id": key, "detail_files": details}
        if plan.has_story:
            expected = story_checks.output_windows(plan, task["targets"], full)
            for index, part in enumerate(details):
                expected.extend(story_checks.output_windows(plan, task["targets"], part, detail_index=index))
            rendition["story_windows"] = expected
        hashes |= {"task": task["id"], "preview_sha256": full["sha256"], "rendition": rendition,
                   "timeline_sha256": file_digest(made / "timeline.json")}
        write_json(made / "binding.json", protected.bound(plan, kind, hashes))
        for item in (*protected.FINISHED, "binding.json"):
            (made / item).chmod(0o400)
        protected.same_tools(used)
        row = {"place": place, "task": task["id"], "profile": profile, "render_id": key,
               "purpose": profile if pilot else "full", "duration_ms": plan.frames * 40,
               "format": fmt, "path": protected.placed_at(home / "preview.mp4"), "details": details,
               "preview_sha256": full["sha256"], "binding_sha256": file_digest(made / "binding.json"),
               "fallback": fallback,
               "full_ready": False, "at": now(), "basis": key}
        if plan.has_story:
            row.update(story_count=len(expected), story_windows_sha256=stable_digest(expected))
        if plan.recovered_segments:
            row["recovered_segments"] = plan.recovered_segments
        with p.ledger(run, wait=True, publish=[(made, home)]) as current:
            require(inputs(run, current, place, profile)[1] == config, "basis_changed")
            protected.unchanged(directory, plan)
            complete(run, current, place, plan)
            rows = current["renders"].setdefault(place, {}).setdefault(profile, {})
            require(key not in rows and not os.path.lexists(home), "render_conflict")
            if p.selective(current):
                from . import playback
                row["joint_review"] = story_checks.joint_review(expected)
                playback.bind(row, [made / "preview.mp4", *(made / f"detail/{i:04}.mp4" for i in range(len(details)))],
                              [row["duration_ms"], *((b-a)*40 for a, b in config["details"])])
            rows[key] = row
            p.event(current, profile, started, render_id=key, recovered_segments=plan.recovered_segments)
            if not pilot and current["stage"] not in ("done", "master"):
                current["stage"] = "review"
        return public(row)


def revive_master(run, directory, room):
    if not balanced(run):
        return protected.revive_direct(run, "revisions", directory, room)
    from .deliveries import approved
    with p.ledger(run, wait=True) as record:
        row = approved(run, record, directory.name)
        if room.name == "start":
            p.recheck(run, record, [i["source"] for i in record["edits"][row["place"]]["sources"]])
    home = inside(row["path"], f"{p.BASE}/{run}/private/renders").parent
    return protected.revive_direct(run, "revisions", directory, room, rendition=home)


def extract_source(run, record, task, body):
    from . import deliveries
    purpose, profile = body["purpose"], body["profile"]
    require(task["role"] == "director" and task["output"] == body["place"]
            and task["profile"] == profile and not task["expired"], "wrong_extract_task")
    if record["workshop_contract"] == PREVIEW_FIRST:
        require(task["policy"] == policy(record["brief"], profile), "policy_changed")
    if purpose == "supplement":
        parent = deliveries.rendered(run, record, body["place"], "balanced", body["parent_render_id"])
        require(profile == "balanced" and parent["basis"] == body["basis"] and parent.get("shown")
                and parent["format"]["fps"] == "25/2", "shown_proxy_required")
        return parent
    live(record, task)
    if supports_story(record):
        from . import listening
        listening.require_ready(run, record, library.load_book(run), task,
                                partial=purpose in ("mask_check", "work_segment", "interim"))
    row, _ = snapshot_data(run, record, task, body["basis"])
    require(file_digest(run_dir(run) / task["output"] / "edit.json") == row["edit"], "snapshot_changed")
    if purpose != "mask_check":
        require(profile == "balanced" and any(a["approval"] == 1 for a in record["approvals"]),
                "direction_required")
        if purpose == "interim":
            require(record["requests"].get(body["request_id"], {}).get("task") == task["id"],
                    "interim_request_required")
    return row


def ready_scope(run, record, task, plan, spans, purpose):
    if purpose in ("interim", "work_segment"):
        result = coverage.scoped(run, record, task, plan, spans)
        require(result["status"] == "ready", result["reason"] or "coverage_required",
                review=result["status"] == "review")
        return result
    if purpose == "mask_check" and not edit.acting(plan, spans[0][0], spans[-1][1]):
        # Include both sides of dissolves, overlay inputs, J/L cuts and caption speech.
        sources = {library.label(c.entry) for c in face_tracks.review_layers(plan, spans)}
        for a, b in spans:
            sources.update(source for source, _, _ in coverage.used_tracks(plan, a, b))
            first, last = nearest(a / plan.fps * RATE), nearest(b / plan.fps * RATE)
            sources.update(library.label(c.entry) for c in plan.clips if c.s0 < last and first < c.s1)
        return {"pending": [], "sources": sorted(sources)}
    return {"pending": [], "sources": labels(plan)}


def extract_effects(record, task, plan, active):
    """Freeze only the effects in these pieces. An interim edit has no adopted placements yet."""
    result = {}
    for key, item in requirements(record["brief"], active["profile"]).items():
        if "effect" not in item:
            continue
        if active["purpose"] == "supplement":
            windows = task["effects"].get(key, [])
        else:
            windows = effect_windows(plan, item["effect"], active["spans"], item.get("reaction_kind"))
        result[key] = [[cut, max(a, start), min(b, end)] for cut, a, b in windows
                       for start, end in active["ranges"] if a < end and start < b]
    return result


def extract(run, body):
    from . import deliveries
    purpose, key = body["purpose"], ident(body["id"])
    require(purpose in ("work_segment", "interim", "supplement", "mask_check"), "invalid_purpose")
    fields = {"id", "purpose", "task", "place", "profile", "basis"}
    fields |= {"supplement": {"parent_render_id"}, "interim": {"request_id"}}.get(purpose, set())
    p.shape(body, fields | {"ranges"}, {"height", "fps"})
    require(("height" in body) == ("fps" in body), "height_fps_required")
    with p.ledger(run, wait=True) as record:
        task = p.pick(record, body["task"])
        src = extract_source(run, record, task, body)
        old = record["extracts"].get(key)
        if old:
            require(old["request"] == body, "extract_conflict")
            deliveries.check_extract(run, record, old)
            return extract_result(old)
    profile, place = task["profile"], task["output"]
    h = src["format"]["height"] if purpose == "supplement" else src["height"]
    fmt = spec(profile, body.get("height", h if profile == "balanced" else None), body.get("fps"))
    if effects.supports_reactions(record):
        require(fmt["fps"] == "25", "fixed_check_format")
    if purpose in ("mask_check", "supplement"):
        require(fmt["fps"] == "25" and fmt["height"] == h, "fixed_check_format")
    directory = protected.edit_folder(run, *place.split("/"))
    with protected.working(run, place.split("/")[0], directory), scratch(run) as room:
        used = protected.tools()
        if purpose == "supplement":
            home = inside(src["path"], f"{p.BASE}/{run}/private/renders").parent
            past = protected.revive_direct(run, "revisions", directory, room / "frozen", rendition=home)
            require(past.sealed == src["binding_sha256"], "parent_changed")
            plan = past.plan
            require(not plan.face_binding["pending"], "mask_review", review=True)
        else:
            plan = draft(run, record, task)
            require(src["edit"] == plan.digest, "snapshot_changed")
            if plan.has_reactions:
                _, kept = snapshot_data(run, record, task, src["snapshot"])
                require(kept["faces"].get("visual") == plan.visual_key, "snapshot_changed")
        spans = ranges(body["ranges"], plan.frames, separate=plan.has_story and purpose in ("interim", "supplement"))
        masks = []
        if purpose != "supplement":
            report = face_tracks.analyze(run, record, task, plan, profile, height=fmt["height"],
                                         recover=recovery(run, record, task),
                                         review_spans=spans if purpose == "mask_check" else None)
            masks = report["masks"]
        if purpose == "mask_check":
            masks = [m for m in masks if any(a <= m["from_frame"] < m["to_frame"] <= b for a, b in spans)]
            require(masks, "mask_proposal_required")
        elif purpose != "supplement":
            pending = [r for r in report["pending"] if any(
                r["from_frame"] < b and a < r["to_frame"] for a, b in spans)]
            require(not pending, "mask_review", review=True, pending=pending)
        scope = ready_scope(run, record, task, plan, spans, purpose)
        if purpose != "supplement":
            protected.settle_look(plan, room / "scene", spans[0][0], max(b for _, b in spans))
        made = room / "extract"
        made.mkdir(mode=0o700)
        home = private_dir(run, f"extracts/{place}/{purpose}") / key
        pieces = []
        for i, (a, b) in enumerate(spans):
            plan.display_fps = Fraction(fmt["fps"])
            if purpose == "work_segment":
                parts = render.prime(plan, a, b, "preview", protected.segment, (fmt["width"], fmt["height"]))
                pieces.append({"frames": [a, b], **fmt, "phase": a % 2,
                               "segments": [{"path": protected.placed_at(f), "sha256": file_digest(f)}
                                            for f in parts]})
            else:
                name = f"{i:04}.mp4"
                part = movie(plan, made / name, fmt, a, b)
                pieces.append(part | {"path": protected.placed_at(home / name), "phase": a % 2})
        protected.same_tools(used)
        active = {"task": task["id"], "place": place, "profile": profile, "purpose": purpose,
                  "height": fmt["height"], "request": body, "pieces": pieces, "ranges": spans,
                  "sources": scope["sources"], "pending": scope["pending"], "masks": masks,
                  "spans": {c.id: [c.f0, c.f1] for c in plan.cuts},
                  "edit": plan.digest, "full_ready": False, "extract_id": key,
                  "reader": "user" if purpose in ("interim", "supplement") else "internal"}
        if plan.has_reactions and active["reader"] == "user":
            active["effects"] = extract_effects(record, task, plan, active)
        if plan.has_story and active["reader"] == "user":
            from . import listening
            active["targets"] = (story_checks.clipped(task["targets"], spans) if purpose == "supplement"
                                 else story_checks.interim(plan, spans))
            active["story_windows"] = [row for i, piece in enumerate(pieces)
                                       for row in story_checks.output_windows(
                                           plan, active["targets"], piece, piece_index=i)]
            active["listening_basis"] = listening.plan_basis(record, task, listening.scope(
                record, library.load_book(run), profile, task["inputs"]))
            active["visual"] = plan.visual_key
        if plan.recovered_segments:
            active["recovered_segments"] = plan.recovered_segments
        write_json(made / "binding.json", active, mode=0o400)
        sealed = file_digest(made / "binding.json")
        row = active | {"at": now(), "binding_sha256": sealed, "basis": "ex" + sealed[:32]}
        with p.ledger(run, wait=True, publish=[(made, home)]) as current:
            latest = p.pick(current, task["id"])
            require(extract_source(run, current, latest, body) == src and key not in current["extracts"]
                    and not os.path.lexists(home), "extract_changed")
            if purpose != "supplement":
                require(latest == task and current["limits"] == record["limits"]
                        and face_tracks.confirmations(current, latest, profile)
                        == face_tracks.confirmations(record, task, profile), "assignment_changed")
            require(ready_scope(run, current, latest, plan, spans, purpose) == scope, "scope_changed")
            protected.unchanged(directory, plan)
            p.recheck(run, current, scope["sources"])
            if p.selective(current) and row["reader"] == "user":
                from . import playback
                playback.bind(row, [made / f"{i:04}.mp4" for i in range(len(pieces))],
                              [(b-a)*40 for a, b in spans])
            current["extracts"][key] = row
        return extract_result(row)


def extract_result(row):
    check = row["purpose"] == "mask_check"
    return {"status": "review" if check else "ready", "reason": "mask_check_required" if check else None,
            "basis": row["basis"], "extract_id": row["extract_id"], "full_ready": False,
            "reader": row["reader"], "output_confirmed": bool(row.get("checked")),
            **({"story_count": len(row["story_windows"])} if "story_windows" in row else {}),
            "files": [] if row["purpose"] == "work_segment" else row["pieces"],
            **({"recovered_segments": row["recovered_segments"]} if row.get("recovered_segments") else {}),
            "masks": row["masks"] if check else [],
            "unreviewed": row["pending"] if row["purpose"] == "interim" else []}
