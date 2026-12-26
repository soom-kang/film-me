"""Versioned snapshots, preview bundles and scoped, non-approvable extracts."""

import json
import os
from fractions import Fraction

from . import blur, coverage, effects, face_tracks, library, observe, production as p, protected, render
from .core import (
    WorkflowIssue, balanced, contract_fields, digest, file_digest, inside, now, parse_json,
    private_dir, read_bytes, run_dir, scratch, stable_digest, write_json,
)
from .workflow import draft, ident, live, policy, ranges, require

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
    require(all(faces[field] == row[field] for field in ("task", "profile", "height", "edit"))
            and len(faces["pending"]) == row["pending_ranges"], "snapshot_changed")
    return row, kept


def no_faces(run, record, task, plan):
    require(not record["brief"]["face_roles"], "face_track_required")
    return face_tracks.analyze(run, record, task, plan, task["profile"], height=task["height"])


def restore(plan, kept):
    blur.restore(plan, kept)
    require(not plan.face_binding["pending"], "mask_review", review=True)


def recovery(run, record, task):
    if not task.get("mask_recovery"):
        return None
    base = record["edits"][task["mask_recovery"]]
    prior = p.pick(record, base["task"])
    require(not base.get("expired") and prior["session"] == task["session"], "recovery_expired")
    return snapshot_data(run, record, prior, prior.get("snapshot"))[1]


def snapshot(args):
    run, started = args.run, now()
    args.preview = args.audio = False
    with p.ledger(run, owned=False, wait=True) as record:
        task = observe.assignment(args, record)
        profile = task.get("profile")
        require(profile in ("pilot", "micro", "balanced", "conform")
                and args.profile in (None, profile), "profile_mismatch")
        faces = bool(record["brief"]["face_roles"])
        require(faces == (args.command == "face-track"), "face_track_required" if faces else "use_snapshot")
    kind, name = task["output"].split("/")
    directory = protected.edit_folder(run, kind, name)
    with protected.working(run, kind, directory):
        plan = draft(run, record, task)
        if faces:
            result = face_tracks.analyze(run, record, task, plan, profile, height=task["height"],
                                         recover=recovery(run, record, task))
        else:
            result = no_faces(run, record, task, plan)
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
            current["snapshots"][key] = summary
            current_task["snapshot"] = key
            p.event(current, args.command, started, task=task["id"], frame_llm_tokens=0)
        if len(json.dumps(result, ensure_ascii=False).encode()) > 768:
            # The worker can open its own scoped details on demand. Never return raw tracks.
            report = directory / f"{key}.json"
            if not os.path.lexists(report):
                write_json(report, result, new=True, mode=0o400)
            require(parse_json(read_bytes(report, "face report"), "face report") == result,
                    "face_report_changed")
            result = {k: v for k, v in result.items() if k not in ("masks", "analyses", "pending")}
            result["report"] = report.name
        return {**result, "status": "review" if result["pending_ranges"] else "ready",
                "snapshot": key, "basis": result["basis"] or key, "profile": profile}


def apply_masks(run, record, task, plan, profile, height):
    if not record["brief"]["face_roles"]:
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
    if not record["brief"]["face_roles"]:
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
    details = confirmed_details(record, task) if profile == "conform" else []
    return task, {"task": task["id"], "adoption": task["adoption"], "profile": profile,
                  "policy": policy(record["brief"], profile), "direction": task.get("direction"),
                  "snapshot": task.get("snapshot"), "details": details, "edit": given["edit"]["digest"]}


def complete(run, record, place, plan):
    if place.startswith("pilot/"):
        p.recheck(run, record, [i["source"] for i in record["edits"][place]["sources"]])
        return
    result = coverage.report(run, record)
    if result["status"] != "ready":
        raise WorkflowIssue(result["status"], result["reason"] or "coverage_required",
                            pending_ranges=result["pending_ranges"])


def movie(plan, target, fmt, a, b):
    plan.display_fps = Fraction(fmt["fps"])
    render.assemble(plan, a, b, "preview", target, protected.segment, (fmt["width"], fmt["height"]))
    target.chmod(0o400)
    return {"frames": [a, b], **fmt, "fps": str(plan.display_fps), "sha256": file_digest(target)}


def public(row):
    return {k: row[k] for k in ("basis", "render_id", "profile", "purpose", "format", "duration_ms",
                                "path", "details", "full_ready", "fallback")}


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
        fallback = fmt["fps"] == "25/2" and plan.frames % 2 == 1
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
                return public(prior) | ({"fallback": "odd_frame_count"} if fallback else {})
        require(not os.path.lexists(home), "unregistered_output")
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
               "fallback": "odd_frame_count" if fallback else None,
               "full_ready": False, "at": now(), "basis": key}
        with p.ledger(run, wait=True, publish=[(made, home)]) as current:
            require(inputs(run, current, place, profile)[1] == config, "basis_changed")
            protected.unchanged(directory, plan)
            complete(run, current, place, plan)
            rows = current["renders"].setdefault(place, {}).setdefault(profile, {})
            require(key not in rows and not os.path.lexists(home), "render_conflict")
            rows[key] = row
            p.event(current, profile, started, render_id=key)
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
    if purpose == "supplement":
        parent = deliveries.rendered(run, record, body["place"], "balanced", body["parent_render_id"])
        require(profile == "balanced" and parent["basis"] == body["basis"] and parent.get("shown")
                and parent["format"]["fps"] == "25/2", "shown_proxy_required")
        return parent
    live(record, task)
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
    return {"pending": [], "sources": labels(plan)}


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
            masks = []
            require(not plan.face_binding["pending"], "mask_review", review=True)
        else:
            plan = draft(run, record, task)
            require(src["edit"] == plan.digest, "snapshot_changed")
            report = face_tracks.analyze(run, record, task, plan, profile, height=fmt["height"],
                                         recover=recovery(run, record, task))
            masks = report["masks"]
        spans = ranges(body["ranges"], plan.frames)
        if purpose == "mask_check":
            masks = [m for m in masks if any(a <= m["from_frame"] < m["to_frame"] <= b for a, b in spans)]
            require(masks, "mask_proposal_required")
        elif purpose != "supplement":
            pending = [r for r in report["pending"] if any(
                r["from_frame"] < b and a < r["to_frame"] for a, b in spans)]
            require(not pending, "mask_review", review=True, pending=pending)
        scope = ready_scope(run, record, task, plan, spans, purpose)
        if purpose != "supplement":
            protected.settle_look(plan, room / "scene", spans[0][0], spans[-1][1])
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
        write_json(made / "binding.json", active, mode=0o400)
        sealed = file_digest(made / "binding.json")
        row = active | {"at": now(), "binding_sha256": sealed, "basis": "ex" + sealed[:32]}
        with p.ledger(run, wait=True, publish=[(made, home)]) as current:
            latest = p.pick(current, task["id"])
            require(extract_source(run, current, latest, body) == src and key not in current["extracts"]
                    and not os.path.lexists(home), "extract_changed")
            require(ready_scope(run, current, latest, plan, spans, purpose) == scope, "scope_changed")
            protected.unchanged(directory, plan)
            p.recheck(run, current, scope["sources"])
            current["extracts"][key] = row
        return extract_result(row)


def extract_result(row):
    check = row["purpose"] == "mask_check"
    return {"status": "review" if check else "ready", "reason": "mask_check_required" if check else None,
            "basis": row["basis"], "extract_id": row["extract_id"], "full_ready": False,
            "reader": row["reader"], "output_confirmed": bool(row.get("checked")),
            "files": [] if row["purpose"] == "work_segment" else row["pieces"],
            "masks": row["masks"] if check else [],
            "unreviewed": row["pending"] if row["purpose"] == "interim" else []}
