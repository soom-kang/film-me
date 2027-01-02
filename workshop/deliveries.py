"""Tie user decisions to the files actually shown, not to the last render."""

import os
import secrets

from . import coverage, effects, face_tracks, library, production as p, protected, story_checks
from .core import (
    CLEAN, PREVIEW_FIRST, WorkflowIssue, WorkshopError, digest, ffmpeg, file_digest, folder, inside, lock,
    now, parse_json, private_dir, read_bytes, regular, run_dir, scratch, stable_digest, supports_story,
    write_json,
)
from .workflow import LABELS, combination, effective_face_roles, ident, ids, live, policy, ranges, require, requirements, stamp


def check_file(record, path, expected):
    try:
        actual = file_digest(regular(path, "output"))
    except (OSError, WorkshopError):
        if supports_story(record):
            raise WorkflowIssue("blocked", "basis_changed") from None
        raise
    require(actual == expected, "basis_changed" if supports_story(record) else "file_changed")


def sources(record, places):
    labels = {i["source"] for place in places for i in record["edits"][place]["sources"]}
    if supports_story(record):
        for place in places:
            task = p.pick(record, record["edits"][place]["task"])
            labels.update(task["listening_sources"])
    return labels


def rendered(run, record, place, profile, key, *, active=True, expected=None):
    row = record["renders"].get(place, {}).get(profile, {}).get(ident(key))
    edit = record["edits"].get(place)
    require(row and edit and not edit.get("expired") and edit["task"] == row["task"],
            "basis_changed" if supports_story(record) else "render_expired")
    task = p.pick(record, row["task"])
    require(not task["expired"] and task["adopted"], "task_expired")
    if record["workshop_contract"] == PREVIEW_FIRST:
        require(task["output"] == place and row["profile"] == profile
                and row["purpose"] == (profile if profile in ("pilot", "micro") else "full")
                and (task["profile"] == profile or (task["profile"] == "balanced" and profile == "conform"))
                and task["policy"] == policy(record["brief"], task["profile"]), "basis_changed")
    if supports_story(record):
        from . import listening
        listening.require_ready(run, record, library.load_book(run), task, submitted=True)
    if active:
        p.require_active(record, task)
    home = private_dir(run, f"renders/{place}/{profile}/{key}")
    data = read_bytes(home / "binding.json", "binding")
    require(digest(data) == row["binding_sha256"], "basis_changed" if supports_story(record) else "binding_changed")
    body = parse_json(data, "binding")
    config = body["rendition"]
    if supports_story(record):
        require(config.get("story") == story_checks.binding(task) and
                config["snapshot"] == task.get("snapshot") and config["profile"] == profile
                and config["edit"] == task["edit_digest"] == edit["digest"]
                and stable_digest(config.get("story_windows")) == row["story_windows_sha256"],
                "basis_changed")
        if expected is not None:
            expected.extend(config["story_windows"])
    require(row["path"] == protected.placed_at(home / "preview.mp4")
            and body["task"] == task["id"] and config["render_id"] == key
            and body["edit_sha256"] == edit["digest"] and body["preview_sha256"] == row["preview_sha256"]
            and config["detail_files"] == row["details"] and config["format"] == row["format"]
            and config["policy"] == policy(record["brief"], profile)
            and config["adoption"] == task["adoption"] and body["tools"] == protected.tools()
            and effects.palette(run)["sha256"] == record["brief"]["palette"],
            "basis_changed" if supports_story(record) else "binding_changed")
    check_file(record, home / "preview.mp4", row["preview_sha256"])
    check_file(record, home / "edit.snapshot.json", edit["digest"])
    check_file(record, home / "timeline.json", body["timeline_sha256"])
    check_file(record, home / "frozen/manifest.json", body["frozen_sha256"])
    for part in row["details"]:
        check_file(record, inside(part["path"], protected.placed_at(home / "detail")), part["sha256"])
    if profile == "conform":
        from .profiles import confirmed_details
        require(confirmed_details(record, task) == config["details"] == [p["frames"] for p in row["details"]],
                "details_required", review=True)
    if row["purpose"] == "full":
        direction_row = next((a for a in record["approvals"] if a["approval"] == 1), None)
        require(direction_row and stable_digest(direction_row) == config["direction"], "direction_expired")
        survey, _, _ = coverage.totals(record, library.load_book(run))
        require(survey["status"] == "ready", survey["reason"] or "coverage_required",
                review=survey["status"] == "review")
    return row


def approved(run, record, rev):
    consent = next((a for a in record["approvals"] if a["approval"] == 2 and a["rev"] == rev), None)
    direction_row = next((a for a in record["approvals"] if a["approval"] == 1), None)
    require(consent and direction_row and stable_digest(direction_row) == consent["direction"],
            "approval_required")
    row = rendered(run, record, f"revisions/{rev}", "conform", consent["render_id"])
    require(row["full_ready"] and consent["shown"] in row.get("deliveries", []) and all(
        row[k] == consent[k] for k in ("preview_sha256", "binding_sha256", "checked")), "approval_changed")
    return row


def master_record(run, record, rev, attempt):
    row = next((m for m in record["attempts"] if m["rev"] == rev and m["attempt"] == attempt), None)
    require(row and row["status"] == "succeeded", "master_required")
    parent = approved(run, record, rev)
    require(parent["binding_sha256"] == row["binding_sha256"], "approval_changed")
    path = f"output/film-flow/{run}/{rev}/{attempt}/master.mp4"
    require(row["result"]["file"] == path, "master_changed")
    check_file(record, inside(path, "output/film-flow"), row["result"]["master_sha256"])
    return row


def check_extract(run, record, row):
    from .profiles import extract_source, snapshot_data
    task = p.pick(record, row["task"])
    src = extract_source(run, record, task, row["request"])
    path = private_dir(run, f"extracts/{row['place']}/{row['purpose']}/{row['extract_id']}")
    if supports_story(record) and row["reader"] == "user":
        from . import listening
        data = read_bytes(path / "binding.json", "binding")
        require(digest(data) == row["binding_sha256"] and row["basis"] == "ex" + digest(data)[:32],
                "basis_changed")
        locked = parse_json(data, "binding")
        scope = listening.scope(record, library.load_book(run), task["profile"], task["inputs"])
        require(all(row.get(k) == v for k, v in locked.items()) and "story_windows" in locked
                and row["listening_basis"] == listening.plan_basis(record, task, scope), "basis_changed")
        if row["purpose"] == "supplement":
            require(row["visual"] == task["visual"] and row["edit"] == task["edit_digest"] and
                    row["targets"] == story_checks.clipped(task["targets"], row["ranges"]), "basis_changed")
        else:
            _, kept = snapshot_data(run, record, task, src["snapshot"])
            require(row["edit"] == src["edit"] and row["visual"] == kept["faces"].get("visual"),
                    "basis_changed")
    else:
        check_file(record, path / "binding.json", row["binding_sha256"])
    for part in row["pieces"]:
        for item in part.get("segments", [part]):
            check_file(record, inside(item["path"], f"{p.BASE}/{run}/private"), item["sha256"])


def copy_streams(movie, target, duration_ms):
    # Strip identifying metadata without re-encoding either stream.
    ffmpeg("-protocol_whitelist", "file", "-f", "mov", "-i", movie, "-map", "0:v:0",
           "-map", "0:a:0", "-c", "copy", *CLEAN, target, lasting=duration_ms / 1000)
    target.chmod(0o400)
    os.utime(target, (0, 0))


def compare(run, record, pair, names):
    people = [t for t in record["tasks"] if t.get("pair_id") == pair
              and t.get("profile") == "pilot" and not t["expired"] and t["adopted"]]
    require(len(people) == 2 and {t["output"] for t in people} == {f"pilot/{n}" for n in names}
            and len(set(names)) == 2 and len({t["session"] for t in people}) == 2
            and {t["model"] for t in people} == set(p.ROLES["director"]), "invalid_pair")
    require(coverage.common(run, *people), "common_evidence_required", review=True)
    result = []
    for task in people:
        place = task["output"]
        choices = [r for r in record["renders"].get(place, {}).get("pilot", {}).values() if r.get("checked")]
        require(len(choices) == 1, "output_required", review=True)
        row = rendered(run, record, place, "pilot", choices[0]["render_id"])
        result.append({"place": place, **{k: row[k] for k in (
            "task", "render_id", "binding_sha256", "preview_sha256", "checked", "duration_ms")}})
    return result


def pair_record(run, record, pair, *, shown=True):
    pair = ident(pair)
    entry = record["pairs"].get(pair)
    require(entry and (not shown or entry.get("shown")), "pair_not_shown")
    chart = run_dir(run) / "receipts" / f"neutral-map-{pair}.json"
    check_file(record, chart, entry["map_sha256"])
    mapping = parse_json(read_bytes(chart, "neutral-map"), "neutral-map")
    require(mapping["members"] == entry["members"] and mapping["pair_id"] == pair, "map_changed")
    home = private_dir(run, "neutral") / pair
    for label, member in entry["members"].items():
        row = rendered(run, record, member["place"], "pilot", member["render_id"])
        require(all(member[k] == row[k] for k in ("binding_sha256", "preview_sha256", "checked", "task")),
                "pair_changed")
        check_file(record, home / label, member["copy_sha256"])
    check_file(record, home / "moments.json", mapping["timetable_sha256"])
    return entry


def pair_result(run, pair, entry):
    home = private_dir(run, "neutral") / pair
    return {"pair_id": pair, "basis": entry["basis"], "files": [
        protected.placed_at(home / label) for label in LABELS],
        "timetable": protected.placed_at(home / "moments.json")}


def neutral(run, pair, names):
    pair = ident(pair)
    with lock(private_dir(run, "locks/neutral")), scratch(run) as room:
        with p.ledger(run, wait=True) as record:
            if pair in record["pairs"]:
                entry = pair_record(run, record, pair, shown=False)
                places = [x["place"] for x in entry["members"].values()]
                require(set(places) == {f"pilot/{n}" for n in names}, "pair_changed")
                p.recheck(run, record, sources(record, places))
                return pair_result(run, pair, entry)
            candidates = compare(run, record, pair, names)
        members = {}
        copies = list(candidates)
        secrets.SystemRandom().shuffle(copies)
        made = room / "public"
        made.mkdir(mode=0o700)
        moments = p.pick(record, copies[0]["task"])["common"]["moments"]
        table = {m["id"]: {} for m in moments}
        for label, member in zip(LABELS, copies, strict=True):
            movie = private_dir(run, f"renders/{member['place']}/pilot/{member['render_id']}") / "preview.mp4"
            copy_streams(movie, made / label, member["duration_ms"])
            members[label] = member | {"copy_sha256": file_digest(made / label)}
            checks = record["confirmations"][member["checked"]]["value"]["checks"]
            for moment, times in table.items():
                times[label] = 40 * min(c["from_frame"] for c in checks if c["requirement_id"] == moment)
        write_json(made / "moments.json", {"ms": table}, mode=0o400)
        mapping = {"pair_id": pair, "members": members, "timetable_sha256": file_digest(made / "moments.json")}
        home = private_dir(run, "neutral") / pair
        chart = folder(f"{p.BASE}/{run}/receipts") / f"neutral-map-{pair}.json"
        staged = room / "mapping.json"
        write_json(staged, mapping, new=True, mode=0o600)
        with p.ledger(run, wait=True, publish=[(staged, chart), (made, home)]) as record:
            require(not os.path.lexists(home) and not os.path.lexists(chart)
                    and candidates == compare(run, record, pair, names), "pair_changed")
            p.recheck(run, record, sources(record, [x["place"] for x in candidates]))
            entry = mapping | {"basis": "pair" + stable_digest(mapping)[:32],
                               "map_sha256": file_digest(staged), "at": now()}
            if p.selective(record):
                from . import playback
                playback.bind(entry, [made / label for label in LABELS], [members[label]["duration_ms"] for label in LABELS])
            record["pairs"][pair] = entry
            record["metrics"]["events"].append({"kind": "comparison", "end": now(), "pair_id": pair})
        return pair_result(run, pair, entry)


def direction(run, record, body, said):
    p.shape(body, {"decision", "text", "pair_id", "base_label"},
            {"elements", "adjustments", "micro_render_id", "difference_text"})
    pair = pair_record(run, record, body["pair_id"])
    mix = combination(body, record)
    place = pair["members"][mix["base_label"]]["place"]
    depends = [m["place"] for m in pair["members"].values()]
    task = p.pick(record, pair["members"][mix["base_label"]]["task"])
    proof = {"pair_id": pair["pair_id"], "shown": pair["shown"], "pair_sha256": pair["map_sha256"],
             "common": task["common"], "policy": task["policy"], "brief_revision": task["brief_revision"]}
    micros = pair.get("micros", [])
    if micros:
        last = micros[-1]
        require(body.get("micro_render_id") == last["render_id"], "latest_micro_required")
        row = rendered(run, record, last["place"], "micro", last["render_id"])
        require(row.get("shown") == last["shown"] and row["preview_sha256"] == last["sha256"],
                "micro_changed")
        depends.append(row["place"])
        if p.pick(record, row["task"])["mix"] == mix:
            proof["micro"] = last
        else:
            proof["difference_text"] = p.words(body.get("difference_text"), "difference_text")
            proof["superseded_micro"] = last
    else:
        require("micro_render_id" not in body, "micro_not_shown")
    if p.selective(record):
        receipt = record["confirmations"][micros[-1]["shown"] if micros else pair["shown"]]
        require(stamp(receipt["value"]["delivered_at"]) <= stamp(said["message_at"]),
                "selection_before_delivery")
    p.recheck(run, record, sources(record, depends))
    for previous in record["tasks"]:
        if previous["output"].startswith("revisions/") and not previous["expired"]:
            invalidate_edit = record["edits"].get(previous["output"])
            if invalidate_edit:
                invalidate_edit["expired"] = "direction_changed"
    if p.selective(record):
        # Owner-only pointers. No dialogue or competing edit is copied into a worker packet.
        source = p.pick(record, record["edits"][proof["micro"]["place"]]["task"]) if "micro" in proof else task
        proof["style_basis"] = {"task": source["id"], "story": source["story_sha256"],
                                "selection": stable_digest([mix, said["message_at"]]),
                                "beats": [b["beat_id"] for b in source["beats"]]}
    return p.direction(run, record, place, said) | proof | mix | {"depends": depends}


def screening(run, record, body, said):
    place = p.spot(body["output"], "revisions")
    row = rendered(run, record, place, "conform", body["render_id"])
    direction_row = next((a for a in record["approvals"] if a["approval"] == 1), None)
    require(direction_row and row["full_ready"] and row.get("shown") and row["purpose"] == "full"
            and row["format"] == {"width": 1280, "height": 720, "fps": "25"}, "shown_conform_required")
    p.recheck(run, record, sources(record, [place]))
    p.retire(record, [a for a in record["approvals"] if a["approval"] != 1], "preview_changed")
    record["stage"] = "master"
    return {"approval": 2, "rev": place.split("/")[1], **said, "direction": stable_digest(direction_row),
            **{k: row[k] for k in ("render_id", "binding_sha256", "preview_sha256", "checked", "shown")}}


def check_output(record, task, row, checks, *, pending=(), silent=()):
    profile = row["profile"]
    extracts = "extract_id" in row
    spans = row["spans"] if extracts else task["spans"]
    full = row["purpose"] == "full"
    wanted = requirements(record["brief"], profile)
    windows = row.get("effects", {}) if extracts else task["effects"]
    required = set(wanted) if not extracts else set()
    if profile == "pilot":
        required.update(m["id"] for m in task["common"]["moments"])
    details = row.get("details", [])
    seen, fine = set(), set()
    require(isinstance(checks, list) and checks, "checks_required", review=True)
    for check in checks:
        p.shape(check, {"requirement_id", "cut_id", "from_frame", "to_frame", "method", "result"},
                {"detail_index", "piece_index"} if extracts and supports_story(record) else {"detail_index"})
        cut, key = check["cut_id"], ident(check["requirement_id"])
        a, b = check["from_frame"], check["to_frame"]
        require(cut in spans and type(a) is type(b) is int and spans[cut][0] <= a < b <= spans[cut][1]
                and check["method"] in ("visual", "technical", "listening")
                and check["result"] in ("verified", "listen_pending", "missing"), "invalid_check")
        require(check["result"] != "missing", "missing_effect", review=True)
        if not extracts and key in task["placements"]:
            require(cut in task["placements"][key], "incorrect_placement")
        if extracts and effects.supports_reactions(record) and wanted.get(key, {}).get("effect"):
            require(key in windows, "effect_outside_check", review=True)
        if key in windows:
            overlap = [(max(a, low), min(b, high)) for anchor, low, high in windows[key]
                       if cut == anchor and low < b and a < high]
            require(overlap, "effect_outside_check", review=True)
            if (not extracts and row["format"]["fps"] == "25/2" and effects.supports_reactions(record)
                    and wanted.get(key, {}).get("effect") in ("diary", "reaction", "kinetic")):
                require(any(start + start % 2 < end for start, end in overlap),
                        "proxy_frame_missing", review=True)
        if key in wanted and wanted[key].get("effect"):
            sound = wanted[key]["effect"] == "sfx"
            require((check["method"] in ("technical", "listening")) if sound
                    else check["method"] == "visual", "wrong_check_method")
        audio_index = 0
        if "detail_index" in check:
            index = check["detail_index"]
            require(type(index) is int and 0 <= index < len(details)
                    and details[index]["frames"][0] <= a < b <= details[index]["frames"][1],
                    "invalid_detail")
            fine.add(index)
            audio_index = index + 1
        elif extracts and supports_story(record):
            hits = [i for i, s in enumerate(row["pieces"]) if s["frames"][0] <= a < b <= s["frames"][1]]
            index = check.get("piece_index", hits[0] if len(hits) == 1 else None)
            require(type(index) is int and index in hits, "invalid_piece")
            seen.add(index)
            audio_index = index
        elif extracts:
            part = next((s for s in row["pieces"] if s["frames"][0] <= a < b <= s["frames"][1]), None)
            require(part, "outside_extract")
            seen.add(tuple(part["frames"]))
        else:
            seen.add(key)
            if row["format"]["fps"] == "25/2":
                require(a + a % 2 < b, "proxy_frame_missing", review=True)
        require(audio_index not in silent or (check["method"] != "listening"
                and wanted.get(key, {}).get("effect") != "sfx"), "output_track_missing", review=True)
        require(check["method"] != "listening" or audio_index not in pending,
                "local_playback_required", review=True)
        if check["result"] == "listen_pending":
            require(not p.selective(record) or record["brief"]["output_mode"] == "local",
                    "listening_required", review=True)
            require(check["method"] == "technical" and wanted.get(key, {}).get("effect") == "sfx",
                    "listening_required", review=True)
    require(not (required - seen) and len(fine) == len(details), "checks_required", review=True)
    if extracts and supports_story(record):
        require(seen == set(range(len(row["pieces"]))), "extract_checks_required", review=True)
    elif extracts:
        require(all(tuple(s) in seen for s in row["ranges"]), "extract_checks_required", review=True)
    return full


def file_index(check):
    if "detail_index" in check:
        return check["detail_index"] + 1
    return check.get("piece_index", 0)


def output(run, record, task, proof):
    key, value = proof["basis"], proof["value"]
    story, expected = supports_story(record), []
    fields = {"checks", "story_checks"} if story else {"checks"}
    if story:
        require("story_checks" in value, "story_check_required", review=True)
    if "extract_id" in value:
        p.shape(value, {"extract_id"} | fields)
        row = record["extracts"].get(value["extract_id"])
        require(row and row["reader"] == "user" and row["basis"] == key and row["task"] == task["id"]
                and row["profile"] == proof["profile"], "basis_changed" if story else "invalid_extract")
        check_extract(run, record, row)
        if story:
            expected.extend(row["story_windows"])
        p.recheck(run, record, row["sources"])
    else:
        p.shape(value, {"render_id"} | fields)
        if story:
            require(value["render_id"] == key, "basis_changed")
        row = rendered(run, record, proof["place"], proof["profile"], value["render_id"], expected=expected)
        require(row["basis"] == key and row["task"] == task["id"], "basis_changed" if story else "invalid_render")
        if row["purpose"] == "full":
            complete = coverage.report(run, record)
            require(complete["status"] == "ready", complete["reason"] or "coverage_required",
                    review=complete["status"] == "review")
        else:
            p.recheck(run, record, sources(record, [proof["place"]]))
    require(not row.get("shown") and not row.get("checked"), "already_checked")
    pending, silent = set(), set()
    if p.selective(record):
        from . import playback
        entries = playback.complete(run, record, playback.target_for(proof))
        silent = {e["index"] for _, _, e in entries if e["status"] == "missing"}
        # Silence approval cannot satisfy a required sound cue or listening window.
        require(not any(file_index(item) in silent and (item["method"] == "listening"
                        or item["kind"] in ("source_audio", "sfx"))
                        for item in expected), "output_track_missing", review=True)
        if record["brief"]["output_mode"] == "local":
            pending = {e["index"] for _, _, e in entries if playback.gaps(e)}
            # Keep every window, including joins and detail files. Never attest to unheard speech.
            expected = [item | {"method": "technical", "pending_audio": True}
                        if item["method"] == "listening" and file_index(item) in pending else item
                        for item in expected]
    full_ready = check_output(record, task, row, value["checks"], pending=pending, silent=silent)
    if story:
        story_checks.require_seen(expected, value["story_checks"])
    row["full_ready"] = full_ready
    row["checked"] = proof["id"]
    row["ready_at"] = now()
    roles = effective_face_roles(record["brief"], row["profile"])
    if record["workshop_contract"] == PREVIEW_FIRST:
        row["masks_checked_at"] = row["ready_at"] if roles else None
    proof["binding_sha256"] = row["binding_sha256"]
    if row["full_ready"]:
        record["metrics"]["events"].append({"kind": row["profile"] + "_ready", "end": row["ready_at"],
            "render_id": key, "coverage": row["ready_at"], "story_effects": row["ready_at"],
            "masks": row["ready_at"] if roles else None, "playable": row["at"]})
        if row["profile"] == "balanced":
            record.setdefault("first_full", {"place": row["place"], "render_id": key,
                                             "sha256": row["preview_sha256"], "at": row["ready_at"]})
    return {"full_ready": row["full_ready"]}


def shown(run, record, task, proof, received_at):
    value, profile = proof["value"], proof["profile"]
    preview_first = record["workshop_contract"] == PREVIEW_FIRST
    track_feedback = p.review_first(record) or preview_first
    ident(value.get("delivery_id"))
    require(not any(c["kind"] == "shown" and c["value"]["delivery_id"] == value["delivery_id"]
                    for c in record["confirmations"].values()), "delivery_conflict")
    feedback = {}
    places = [proof["place"]]
    if "pair_id" in value:
        p.shape(value, {"pair_id", "delivery_id"}, {"delivered_at"})
        row = pair_record(run, record, value["pair_id"], shown=False)
        require(profile == "pilot" and row["members"][LABELS[0]]["task"] == task["id"], "wrong_pair_task")
        places = [m["place"] for m in row["members"].values()]
        proof["map_sha256"] = row["map_sha256"]
    elif profile == "master":
        p.shape(value, {"rev", "attempt", "delivery_id"}, {"delivered_at"})
        row = master_record(run, record, value["rev"], value["attempt"])
        require(proof["place"] == "revisions/" + value["rev"] and
                record["edits"][proof["place"]]["task"] == task["id"], "wrong_master")
        proof["master_sha256"] = row["result"]["master_sha256"]
    elif "extract_id" in value:
        p.shape(value, {"extract_id", "delivery_id"}, {"delivered_at"})
        row = record["extracts"].get(value["extract_id"])
        require(row and row["reader"] == "user" and row["profile"] == profile
                and row["task"] == task["id"] and row.get("checked"), "unchecked_extract")
        check_extract(run, record, row)
        proof["binding_sha256"] = row["binding_sha256"]
        places = []
    else:
        optional = {"delivered_at"}
        if track_feedback and profile == "balanced":
            optional.add("feedback")
        p.shape(value, {"render_id", "delivery_id"}, optional)
        row = rendered(run, record, proof["place"], profile, value["render_id"])
        require(profile != "pilot" and row["task"] == task["id"] and row.get("checked")
                and (row["full_ready"] or profile == "micro"), "unchecked_render")
        proof["binding_sha256"] = row["binding_sha256"]
        p.link_feedback(record, task, value, row)
        if "feedback" in value:
            source = value["feedback"]
            require(isinstance(source, dict) and set(source) == {"delivery_id", "message_at"},
                    "invalid_feedback_source")
            delivery_id = ident(source["delivery_id"])
            previous = next((e for e in record["metrics"]["events"]
                             if e["kind"] == "shown" and (preview_first or e.get("full"))
                             and e.get("direction") == task["direction"]
                             and e["delivery_id"] == delivery_id), None)
            require(previous and previous.get("place") and previous["place"] != proof["place"]
                    and stamp(previous["delivered_at"]) <= stamp(source["message_at"]) <= stamp(row["ready_at"])
                    and not row.get("deliveries"), "invalid_feedback_source")
            if preview_first:
                require(previous.get("feedback_basis")
                        and previous["feedback_basis"] == task["revision_context"].get("feedback_target"),
                        "invalid_feedback_source")
            feedback = {"feedback": source, "prior_delivered_at": previous["delivered_at"]}
        if profile == "micro":
            pair = pair_record(run, record, task["pair_id"])
            pair.setdefault("micros", []).append({"place": row["place"], "render_id": row["render_id"],
                "shown": proof["id"], "sha256": row["preview_sha256"]})
    require(proof["basis"] == row["basis"], "basis_changed" if supports_story(record) else "wrong_delivery_basis")
    # Keep the receipt time separate from the cost of rechecking the delivered file.
    ready_at = row.get("ended_at") or row.get("ready_at") or row["at"]
    delivered = value.get("delivered_at", received_at)
    if p.selective(record):
        from . import playback
        require("delivered_at" in value, "delivery_time_required")
        entries = playback.complete(run, record, playback.target_for(proof), delivery=True)
        require(all(stamp(entry["ready_at"]) <= stamp(delivered) for _, _, entry in entries),
                "invalid_delivery_time")
    require(stamp(ready_at) <= stamp(delivered)
            and stamp(delivered).replace(microsecond=0) <= stamp(received_at), "invalid_delivery_time")
    p.recheck(run, record, sources(record, places) if places else row["sources"])
    row.setdefault("deliveries", []).append(proof["id"])
    row["shown"] = proof["id"]
    record["metrics"]["events"].append({
        **({"full": True, "direction": task["direction"], "reviewed_at": row["ready_at"]}
           if p.selective(record) and profile == "balanced" and row.get("full_ready") and places else {}),
        **({"place": proof["place"], "render_id": value["render_id"], **feedback}
           if track_feedback and profile == "balanced" and places else {}),
        **({"place": proof["place"], "feedback_basis": proof["basis"], "direction": task["direction"]}
           if preview_first and profile in ("balanced", "conform", "master") and places else {}),
        **({"render_id": value["render_id"]} if preview_first and profile == "conform" and places else {}),
        "kind": "shown", "profile": profile, "end": now(), "received_at": received_at,
        "delivered_at": delivered, "clock": "delivery" if "delivered_at" in value else "receipt",
        "delivery_id": value["delivery_id"]})


def confirm_faces(run, record, body):
    """같은 스냅샷에서 각각 검토한 항목을 한 번에 기록한다. 하나라도 틀리면 전부 보류한다."""
    shared = {"task", "place", "profile", "basis", "kind"}
    p.shape(body, shared | {"snapshot", "items"})
    kind, items = body["kind"], body["items"]
    require(kind in ("role", "manual") and isinstance(items, list) and 1 <= len(items) <= 256,
            "invalid_face_batch")
    task = p.pick(record, body["task"])
    live(record, task)
    require(task.get("snapshot") == ident(body["snapshot"]) and task["output"] == body["place"]
            and task["profile"] == body["profile"], "snapshot_changed")
    snap = record["snapshots"][body["snapshot"]]
    path = run_dir(run) / task["output"] / "edit.json"
    require(file_digest(path) == snap["edit"], "snapshot_changed")
    ids([item["id"] for item in items])
    cache = {"observed": {}, "book": library.load_book(run)}
    if kind == "role":
        require(body["basis"] == snap["basis"], "wrong_role")
        cache["scenes"] = face_tracks.load_basis(run, task, snap["basis"])
        scenes = {s["cut"]: s for s in cache["scenes"]}
        require(len(scenes) == len(cache["scenes"]), "duplicate_cut")
    else:
        cache["extract"] = mask_extract(run, record, task, body["basis"])
    accepted = reused = 0
    for index, item in enumerate(items):
        try:
            if kind == "role":
                fields = {"track", "role", "start_pts", "end_pts"}
                require(set(item) == fields | {"id", "cut", "evidence"} and item["cut"] in scenes,
                        "invalid_role")
                scene = scenes[item["cut"]]
                value = {k: scene[k] for k in ("analysis", "scene", "source_revision", "time_base")}
                value.update({k: item[k] for k in fields})
            else:
                require(set(item) == {"id", "value", "evidence"}, "incorrect_mask")
                value = item["value"]
            entry = {k: body[k] for k in shared}
            entry.update(action="confirm", id=item["id"], evidence=item["evidence"], value=value)
            result = confirm(run, record, entry, cache=cache)
            if result.get("reused"):
                reused += 1
            else:
                accepted += 1
        except WorkflowIssue as error:
            error.fields["item_index"] = index
            raise
    require(file_digest(path) == snap["edit"], "snapshot_changed")
    return {"snapshot": body["snapshot"], "accepted": accepted, "reused": reused}


def mask_extract(run, record, task, basis):
    row = next((x for x in record["extracts"].values() if x["basis"] == basis), None)
    require(row and row["task"] == task["id"] and row["purpose"] == "mask_check"
            and row["request"]["basis"] == task["snapshot"], "mask_check_required", review=True)
    check_extract(run, record, row)
    return row


def mask_confirmation(run, record, task, proof, cache):
    live(record, task)
    require(task["profile"] == proof["profile"], "wrong_profile")
    value, basis = proof["value"], proof["basis"]
    snap = record["snapshots"].get(task.get("snapshot"))
    require(snap and (cache is not None or
                      file_digest(run_dir(run) / task["output"] / "edit.json") == snap["edit"]),
            "snapshot_changed")
    if proof["kind"] == "role":
        # Exclude requires positive identification of the role to leave sharp too.
        require(basis == snap["basis"] and face_tracks.name(value["role"]), "wrong_role")
        cache = cache if cache is not None else {"observed": {}, "book": library.load_book(run)}
        face_tracks.confirm(run, task, basis, value, scenes=cache.get("scenes"))
        for key in proof["evidence"]:
            if key not in cache["observed"]:
                cache["observed"][key] = coverage.evidence(run, task, key, book=cache["book"],
                                                           record=record)
        observations = [cache["observed"][key] for key in proof["evidence"]]
        require(any(r["source"] == value["source_revision"] and r["picture"]["status"] == "ok"
                    and any(value["start_pts"] <= (f["at_pts"] or 0) < value["end_pts"]
                            for f in r["picture"]["frames"]) for r in observations),
                "role_evidence_required", review=True)
    else:
        row = cache["extract"] if cache is not None else mask_extract(run, record, task, basis)
        p.shape(value, {"role", "cut", "from_frame", "to_frame", "mask_id"})
        temporary = proof["kind"] == "temporary"
        require(not (temporary and task["profile"] == "conform") and any(
                m["temporary"] == temporary and all(m[k] == v for k, v in value.items())
                for m in row["masks"]), "incorrect_mask")
        proof["height"] = row["height"]
        proof["binding_sha256"] = row["binding_sha256"]


def confirm(run, record, body, *, cache=None, received_at=None):
    p.shape(body, {"id", "kind", "task", "place", "profile", "basis", "evidence", "value"})
    key, kind, basis = ident(body["id"]), body["kind"], ident(body["basis"])
    task = p.pick(record, body["task"])
    require(not task["expired"] and task["role"] == "director" and task["output"] == body["place"]
            and isinstance(body["value"], dict) and not record["edits"].get(task["output"], {}).get("expired"),
            "wrong_task")
    require(ids(body["evidence"]) and (kind == "role" or basis in body["evidence"]),
            "evidence_required", review=True)
    prior = record["confirmations"].get(key)
    if prior:
        require(all(prior[k] == v for k, v in body.items()), "confirmation_conflict")
        if kind in ("manual", "temporary", "role"):
            live(record, task)
        else:
            p.require_active(record, task)
        if kind == "details":
            require(task.get("detail_confirmation") == key, "details_required", review=True)
        if p.selective(record) and kind in ("output", "shown"):
            from . import playback
            playback.complete(run, record, playback.target_for(prior), delivery=kind == "shown")
        if kind == "output" and supports_story(record):
            value = prior["value"]
            if "extract_id" in value:
                sealed = record["extracts"].get(value["extract_id"])
                require(sealed and sealed["basis"] == basis, "basis_changed")
                check_extract(run, record, sealed)
            else:
                sealed = rendered(run, record, prior["place"], prior["profile"], value["render_id"])
            require(sealed.get("checked") == key and sealed["binding_sha256"] == prior["binding_sha256"],
                    "basis_changed")
        return {"id": key, "reused": True}
    proof = {**body, "at": now(), "owner": record["owner"]}
    result = {}
    if kind in ("role", "manual", "temporary"):
        mask_confirmation(run, record, task, proof, cache)
    elif kind == "details":
        value = body["value"]
        p.shape(value, {"ranges", "reason"})
        p.words(value["reason"], "reason")
        require(body["profile"] == "conform" and task["output"].startswith("revisions/")
                and task.get("adoption") == basis and task["adopted"], "wrong_adoption")
        p.require_active(record, task)
        merged = ranges(value["ranges"], task["frames"], empty=True, separate=supports_story(record))
        require(all(any(a <= x and y <= b for a, b in merged) for x, y in task["details"]),
                "details_required", review=True)
        proof["ranges"] = merged
        old = record["confirmations"].get(task.get("detail_confirmation"))
        if old and old["ranges"] != merged:
            p.retract(record, task["output"], "details_changed")
        task["detail_confirmation"] = key
    elif kind == "output":
        result = output(run, record, task, proof)
    elif kind == "shown":
        shown(run, record, task, proof, received_at or proof["at"])
    else:
        raise WorkflowIssue("blocked", "unsupported_confirmation")
    record["confirmations"][key] = proof
    return {"id": key, **result}
