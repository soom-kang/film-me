"""Output-only owner playback. Never resolve a path supplied by the listener."""
import json
from fractions import Fraction

from . import deliveries as d, library, production as p, session
from .core import digest, execute, ffmpeg_args, inside, now, private_dir, stable_digest
from .guard import merge, subtract
from .workflow import ident, require, stamp


def locate(run, record, target):
    require(isinstance(target, dict) and "kind" in target and "action" not in target, "invalid_output")
    kind = target["kind"]
    if kind == "pair":
        p.shape(target, {"kind", "pair_id"})
        pair = ident(target["pair_id"])
        row = d.pair_record(run, record, pair, shown=False)
        files = [(private_dir(run, "neutral") / pair / label, row["members"][label]["copy_sha256"])
                 for label in d.LABELS]
    elif kind == "master":
        p.shape(target, {"kind", "rev", "attempt"})
        row = d.master_record(run, record, ident(target["rev"]), ident(target["attempt"]))
        files = [(inside(row["result"]["file"], "output/film-flow"), row["result"]["master_sha256"])]
    else:
        if kind == "extract":
            p.shape(target, {"kind", "extract_id"})
            row = record["extracts"].get(ident(target["extract_id"]))
            require(row and row["reader"] == "user", "invalid_extract")
            d.check_extract(run, record, row)
            parts = row["pieces"]
        else:
            p.shape(target, {"kind", "place", "profile", "render_id"})
            require(kind == "render", "invalid_output")
            row = d.rendered(run, record, target["place"], target["profile"], target["render_id"])
            parts = [{"path": row["path"], "sha256": row["preview_sha256"]}, *row["details"]]
        files = [(inside(part["path"], f"{p.BASE}/{run}/private"), part["sha256"]) for part in parts]
    require(files, "missing_output")
    return row, files


def target_for(proof):
    value = proof["value"]
    if "pair_id" in value:
        return {"kind": "pair", "pair_id": value["pair_id"]}
    if "extract_id" in value:
        return {"kind": "extract", "extract_id": value["extract_id"]}
    if proof["profile"] == "master":
        return {"kind": "master", "rev": value["rev"], "attempt": value["attempt"]}
    return {"kind": "render", "place": proof["place"], "profile": proof["profile"],
            "render_id": value["render_id"]}


def manifest(run, record, target, *, refresh=False):
    row, files = locate(run, record, target)
    entries = []
    for index, (path, sha) in enumerate(files):
        key = stable_digest([target, row["basis"], index, sha])
        saved = record.get("output_listening", {}).get(key)
        if saved is None:
            clock = row["output_clocks"][index]
            if refresh and clock.get("retry_ms") is not None:
                d.check_file(record, path, sha)
                clock = measure(path, clock["retry_ms"], retry=False)
                row["output_clocks"][index] = clock
            saved = dict(target=target, index=index, sha256=sha, basis=row["basis"],
                         **clock, issued={}, heard={})
        entries.append((key, path, saved))
    return row, entries


def gaps(entry):
    require(entry["status"] in ("ready", "missing"), "invalid_clock")
    if entry["status"] == "missing":
        require(entry.get("silent_decision"), "output_track_missing")
        return []
    if entry.get("local_review"):
        return []
    spans = [[item["start_pts"], item["end_pts"]] for item in entry["heard"].values()]
    return subtract([[entry["first_pts"], entry["end_pts"]]], spans)


def cleared(record, entry):
    """Local technical clearance never fills a listening gap."""
    return not gaps(entry) or (record["brief"]["output_mode"] == "local"
                               and bool(entry.get("technical_review")))


def complete(run, record, target, *, delivery=False):
    row, entries = manifest(run, record, target)
    require(all(cleared(record, entry) for _, _, entry in entries), "output_listening_required")
    if delivery:
        require(all(entry.get("ready_at") for _, _, entry in entries), "delivery_review_required")
        if target["kind"] == "pair" or target.get("profile") == "balanced":
            require(all(entry.get("direction_review") for _, _, entry in entries), "direction_review_required")
            if target["kind"] == "render":
                direction = next((a for a in record["approvals"] if a["approval"] == 1), {})
                require(direction.get("style_basis") and all(entry.get("style_basis") == direction["style_basis"]
                        for _, _, entry in entries), "direction_changed")
    return entries


def direction_reviews(record, target, row, entries, reviews):
    """Bind the owner's creative assessment to the precise files and first Audience slot."""
    require(isinstance(reviews, list) and len(reviews) == len(entries), "direction_review_required")
    pair = target["kind"] == "pair"
    fields = {"pace_ref", "reaction_ref", "type_camera_ref"}
    style = None
    if not pair:
        fields.add("pilot_match_ref")
        style = next((a.get("style_basis") for a in record["approvals"] if a["approval"] == 1), None)
        require(style, "direction_required")
    for review, (_, _, entry) in zip(reviews, entries, strict=True):
        require(isinstance(review, dict), "direction_review_required")
        extra = set(review) - fields - {"decision"}
        require(fields <= review.keys() and (not extra if pair else
                extra in ({"audience_task"}, {"owner_reason"})), "direction_review_required")
        require(review.get("decision") == "retain", "direction_repair_required", review=True)
        for name in fields:
            ident(review[name])
        if pair or entry.get("direction_review") == review:
            # A delayed worker cannot invalidate an already completed owner review.
            continue
        first = record.get("first_full")
        require(first, "output_required")
        current = (first.get("render_id") == target["render_id"]
                   and first.get("place") == target["place"] and first.get("sha256") == row["preview_sha256"])
        audience = next((t for t in record["tasks"] if t["role"] == "audience"
                         and t.get("audience") == first), None)
        if not current:
            reasons = ("later_revision",)
        elif not audience:
            reasons = ("unavailable", "restricted")
        elif audience["expired"] or audience["state"] in ("cancelled", "failed"):
            reasons = ("failed", "restricted")
        elif audience["state"] in p.OPEN:
            reasons = ("pending", "restricted")
        else:
            require(audience["state"] == "completed" and audience["adopted"]
                    and review.get("audience_task") == audience["id"], "audience_basis_changed")
            continue
        require(review.get("owner_reason") in reasons, "owner_review_required")
    return reviews, style


def action(run, record, body):
    action, target = body["action"], body["target"]
    row, entries = manifest(run, record, target, refresh=action == "output_status")
    if action == "output_status":
        p.shape(body, {"target"})
        files = []
        for _, _, entry in entries:
            silent = entry["status"] == "missing"
            done = bool(entry.get("silent_decision")) if silent else entry["status"] == "ready" and not gaps(entry)
            files.append({"index": entry["index"], "sha256": entry["sha256"], "track": entry["status"],
                          "reviewed": done, "local": bool(entry.get("local_review")),
                          "technical": bool(entry.get("technical_review")),
                          "listening_pending": not done and not silent})
        if any(f["track"] == "unavailable" for f in files):
            return {"status": "blocked", "reason": "invalid_clock", "files": files,
                    "mode": record["brief"]["output_mode"]}
        return {"mode": record["brief"]["output_mode"], "files": files,
                "status": "ready" if all(f["reviewed"] or f["technical"] for f in files) else "review"}
    if action == "output_review":
        heard = body["heard_all"]
        require(type(heard) is bool, "output_review_required")
        p.shape(body, {"target", "index", "sha256", "note_ref", "heard_all"}
                | ({"playback_ref"} if heard else set()))
        index = body["index"]
        require(record["brief"]["output_mode"] == "local" and type(index) is int
                and 0 <= index < len(entries), "invalid_local_review")
        token, path, entry = entries[index]
        require(entry["status"] == "ready" and entry["sha256"] == body["sha256"], "output_review_required")
        proof = dict(note_ref=ident(body["note_ref"]), owner=record["owner"], sha256=entry["sha256"])
        if heard:
            proof["playback_ref"] = ident(body["playback_ref"])
        if not entry.get("technical_review") and not entry.get("local_review"):
            continuous(path, entry)
            execute(ffmpeg_args("-protocol_whitelist", "file", "-f", "mov", "-i", path,
                                "-map", f"0:{entry['stream']}", "-f", "null", "-"))
        d.check_file(record, path, entry["sha256"])
        field = "local_review" if heard else "technical_review"
        require(entry.setdefault(field, proof) == proof, "review_conflict")
        record.setdefault("output_listening", {})[token] = entry
        return {"index": index, "mode": "local", "verified_audio": False,
                "listening_pending": not bool(entry.get("local_review"))}
    if action == "delivery_ready":
        editorial = target["kind"] == "pair" or (
            target["kind"] == "render" and target["profile"] == "balanced")
        p.shape(body, {"target", "screen_refs"} | ({"direction_reviews"} if editorial else set()))
        if editorial:
            reviews, style = direction_reviews(record, target, row, entries, body["direction_reviews"])
        if target["kind"] == "extract":
            sources = row["sources"]
        elif target["kind"] == "pair":
            sources = d.sources(record, [m["place"] for m in row["members"].values()])
        else:
            place = target.get("place") or "revisions/" + target["rev"]
            sources = d.sources(record, [place])
        p.recheck(run, record, sources)
        require(target["kind"] in ("master", "pair") or row.get("checked") and
                (target["kind"] == "extract" or target["profile"] == "micro" or row.get("full_ready")),
                "output_required")
        require(isinstance(body["screen_refs"], list) and len(body["screen_refs"]) == len(entries),
                "screen_required")
        for index, ((_, _, entry), ref) in enumerate(zip(entries, body["screen_refs"], strict=True)):
            if editorial:
                require(entry.get("direction_review", reviews[index]) == reviews[index]
                        and entry.get("screen_ref", ref) == ref, "delivery_review_conflict")
                entry["direction_review"] = reviews[index]
                if target["kind"] == "render":
                    entry["style_basis"] = style
            require(cleared(record, entry), "output_listening_required")
            entry.setdefault("ready_at", now())
            entry["screen_ref"] = ident(ref)
        return {"status": "ready", "basis": row["basis"],
                "listening_pending": [entry["index"] for _, _, entry in entries if gaps(entry)]}
    fields = {"decision_ref", "sha256", "recipient"} if action == "output_audio" else set()
    p.shape(body, {"target", "index", "id"} | fields, set() if fields else {"item", "heard", "silent_decision"})
    index, key = body["index"], ident(body["id"])
    require(type(index) is int and 0 <= index < len(entries), "invalid_file")
    token, path, entry = entries[index]
    record.setdefault("output_listening", {})[token] = entry
    if "silent_decision" in body:
        require(action == "output_listening" and entry["status"] == "missing"
                and record["brief"].get("silent_outputs", {}).get(target.get("profile", target["kind"]))
                == ident(body["silent_decision"]), "silent_approval_required")
        entry["silent_decision"] = body["silent_decision"]
        return {"index": index, "not_applicable": True}
    require(record["brief"]["output_mode"] == "verified", "wrong_audio_mode")
    lead = record["coordinator"]
    actor = {"session": record["owner"], "model": f"{lead['model']} {lead['effort']}"}
    tool = "output_audio"
    if action == "output_audio":
        require(body["recipient"] == actor["model"] and body["sha256"] == entry["sha256"],
                "output_permission_required")
        grant = dict(decision_ref=ident(body["decision_ref"]), recipient=actor["model"],
                     session=actor["session"], sha256=entry["sha256"], purpose="output_listening",
                     revision=record.get("limit_revision", 0))
        require(entry.setdefault("permissions", {}).setdefault(key, grant) == grant, "permission_changed")
    p.transport(record["limits"], actor["model"], "출력 청취를 보류합니다.")
    issued = entry["issued"].get(key)
    if action == "output_audio" and issued and key not in entry["heard"]:
        state = session.host(lead).delivery_state(actor, issued["evidence_id"])
        if state == "not_delivered":
            entry.setdefault("void", {})[key] = entry["issued"].pop(key)
            return {"status": "review", "reason": "new_request_required", "pending": gaps(entry)}
        return {"index": index, "issued": issued, "pending": gaps(entry), "delivery": state}
    if action == "output_audio" and not issued:
        require(key not in entry.get("void", {}), "retired_request")
        missing = gaps(entry)
        require(missing and not (entry["issued"].keys() - entry["heard"].keys()), "pending_or_complete")
        a, b = missing[0]
        base = Fraction(entry["time_base"])
        b = min(b, a + int(30 / base))
        require(a < b, "invalid_clock")
        route = session.audio_route(record, actor, tool)
        if not entry["heard"]:
            continuous(path, entry)
        data = execute(ffmpeg_args("-copyts", "-protocol_whitelist", "file", "-f", "mov", "-i", path,
                       "-map", f"0:{entry['stream']}", "-af", f"atrim=start_pts={a}:end_pts={b},asetpts=PTS-STARTPTS",
                       "-ar", "48000", "-ac", "2", "-f", "s16le", "pipe:1"), capture=True)
        require(data and len(data) == (b-a) * 4, "short_playback")
        d.check_file(record, path, entry["sha256"])
        session.owner(record)
        issued = {"evidence_id": stable_digest([token, key]), "stream": entry["stream"],
                  "time_base": entry["time_base"], "start_pts": a, "end_pts": b, "sha256": digest(data)}
        # The Run lock is held. A crash after this write must never trigger blind resending.
        entry["issued"][key] = issued
        p.write_json(p.run_dir(run) / "run.json", record)
        route.send_pcm(actor, issued, data)
    require(issued, "output_not_issued")
    if action == "output_listening":
        item = body["item"]
        p.shape(item, {"tool_call_ref", "response_ref", "block_index"})
        ident(item["tool_call_ref"])
        ident(item["response_ref"])
        require(body.get("heard") is True and type(item["block_index"]) is int and item["block_index"] >= 0,
                "output_listening_required")
        session.received(record, actor, tool, item, issued)
        proof = {**issued, **item, "owner": record["owner"]}
        require(entry["heard"].setdefault(key, proof) == proof, "return_conflict")
    return {"index": index, "issued": issued, "pending": gaps(entry)}



def bind(row, paths, durations_ms):
    """Preserve generation even if the actual file cannot be listened to."""
    row["output_clocks"] = [measure(path, duration) for path, duration in zip(paths, durations_ms, strict=True)]


def measure(path, duration, *, retry=True):
    try:
        streams = json.loads(library.ffprobe(path, "mov", "-select_streams", "a",
                             "-show_streams", "-of", "json"))["streams"]
        if not streams:
            return {"status": "missing"}
        require(len(streams) == 1, "unexpected_output_tracks")
        stream = streams[0]
        clock = library.clock(path, "mov", stream)
        require(Fraction(clock["time_base"]) == Fraction(1, 48000)
                and int(stream["sample_rate"]) == 48000, "invalid_clock")
        require(clock["first_pts"] == 0 and clock["end_pts"] == duration * 48, "output_duration_changed")
        return dict(status="ready", stream=stream["index"], **clock)
    except (p.WorkshopError, OSError, ValueError, KeyError, TypeError, ZeroDivisionError):
        return {"status": "unavailable", **({"retry_ms": duration} if retry else {})}


def continuous(path, entry):
    frames = json.loads(library.ffprobe(path, "mov", "-select_streams", str(entry["stream"]),
                        "-show_entries", "frame=pts,nb_samples", "-of", "json"))["frames"]
    cursor = entry["first_pts"]
    for frame in frames:
        low = int(frame["pts"])
        high = low + int(frame["nb_samples"])
        if high <= entry["first_pts"] or low >= entry["end_pts"]:
            continue
        require(max(low, entry["first_pts"]) == cursor, "discontinuous_output")
        cursor = min(high, entry["end_pts"])
    require(cursor == entry["end_pts"], "short_playback")
