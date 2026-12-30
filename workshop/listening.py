"""허용된 원본 관찰과 owner가 확인한 소리 반환, 담당자의 청취 기록을 구별한다."""

from collections import Counter, defaultdict
from fractions import Fraction

from . import coverage, library, production as p
from .core import WorkflowIssue, now, safe_name, stable_digest
from .guard import merge, overlap, subtract


def require(ok, reason="audio_unavailable", **fields):
    if not ok:
        raise WorkflowIssue("blocked", reason, **fields)


def reference(value):
    require(isinstance(value, str) and value == safe_name(value, "참조 ID"), "invalid_reference")
    return value


def recipient(record, task):
    """Only the bound source investigators and the chosen balanced Director."""
    return (task["session"] and not task["expired"]
            and task["model"] == f"{task['reported_model']} {task['reported_effort']}"
            and (task["role"] in ("scout", "close_look") or
                 (task["role"] == "director" and task.get("profile") == "balanced"
                  and task["session"] == record["director"])))


def configure(run, record, task, body, state):
    """A narrower user grant never extends the source assignment or survives revocation."""
    if task["role"] == "audience":
        require("audio_scope" not in body and "capture_scope" not in body)
        return
    if body.get("audio_tool") is not None:
        require(body.get("audio_scope") is not None)
    suspended = task.get("suspended_scopes", {})
    for key in ("audio_scope", "capture_scope"):
        audio = key == "audio_scope"
        revoke = (key in body and body[key] is None
                  or audio and "audio_tool" in body and body["audio_tool"] is None)
        if revoke or state == "unknown":
            require(body.get(key) is None and (not audio or body.get("audio_tool") is None))
            previous = task.pop(key, None)
            tool = task.pop("audio_tool", None) if audio else None
            if revoke and (previous or key in suspended):
                suspended.pop(key, None)
                task.setdefault("revoked", []).append(key)
            elif previous:
                # Disable access until the same recipient explicitly rebinds the same grant.
                suspended[key] = stable_digest([previous, tool])
            continue
        if key not in body:
            continue
        grant = body[key]
        require(isinstance(grant, dict) and key not in task.get("revoked", [])
                and task["session"] == body.get("session") and recipient(record, task))
        p.transport(record["limits"], task["model"], "이 배정의 자료 공유가 제한되었습니다.")
        require(set(grant) == ({"decision_ref", "sources", "purpose"} if audio else
                               {"decision_ref", "sources"}))
        reference(grant["decision_ref"])
        require(isinstance(grant["sources"], list) and grant["sources"])
        if audio:
            p.audio_route(task, body.get("audio_tool"))
            require(grant["purpose"] == "source_listening" and
                    task.get("audio_tool", body["audio_tool"]) == body["audio_tool"])
        require(task.get(key, grant) == grant, "scope_change_requires_assignment")
        if key in suspended:
            require(suspended[key] == stable_digest([grant, body.get("audio_tool") if audio else None]),
                    "scope_change_requires_assignment")
        book = library.load_book(run)
        assigned = p.source_scope(task["inputs"])
        seen = set()
        for row in grant["sources"]:
            if audio:
                require(isinstance(row, dict) and set(row) == {"source", "stream", "sound"})
            source = row["source"] if audio else row
            require(library.current(book, source) and source in assigned and source not in seen)
            seen.add(source)
            if not audio:
                continue
            entry = library.find(book, source.split("/")[0])
            require(entry["audio_stream_count"] == 1 and type(row["stream"]) is int
                    and row["stream"] == entry["audio"]["stream"], "audio_stream_scope", source=source)
            wanted, allowed = p.ranges(row["sound"], source), assigned[source]["sound"]
            require(wanted and (allowed == "all" or wanted != "all" and not subtract(wanted, allowed))
                    and not p.barred(record["limits"], entry, {"picture": [], "sound": wanted}))
        task[key] = grant
        suspended.pop(key, None)
    if suspended:
        task["suspended_scopes"] = suspended
    else:
        task.pop("suspended_scopes", None)


def eligible(record, task):
    return (recipient(record, task) and task.get("audio_tool") and task.get("audio_scope")
            and task["audio_scope"]["purpose"] == "source_listening"
            and record["limits"]["external"]
            and {task["model"], task["reported_model"]}.isdisjoint(record["limits"]["models"]))


def authorize(record, task, entry, start, end):
    """Check the entire requested window, even when a decoder returns fewer samples."""
    source = library.label(entry)
    require(eligible(record, task) and 0 < end - start <= 30_000)
    require(entry["audio_stream_count"] == 1, "audio_stream_scope", source=source)
    given = next((g["sound"] for g in task["audio_scope"]["sources"]
                  if g["source"] == source and g["stream"] == entry["audio"]["stream"]), [])
    require(given == "all" or not subtract([[start, end]], given))


def binding(task, sample, stream):
    return stable_digest([task["id"], task["session"], task["request"], task["model"],
                          task["audio_tool"], task["audio_scope"], stream, sample])


def record_returns(run, record, body):
    """Store only the owner's comparison of actual response metadata, never its audio."""
    p.shape(body, {"id", "task", "items"})
    key, task = reference(body["id"]), p.pick(record, reference(body["task"]))
    mark = stable_digest(body)
    previous = record.get("listening_requests", {}).get(key)
    if previous:
        require(previous["digest"] == mark, "return_conflict")
        return previous["result"]
    require(task["state"] in ("assigned", "running") and eligible(record, task))
    require(isinstance(body["items"], list) and body["items"], "audio_return_unavailable")
    book = library.load_book(run)
    used, blocks, additions, samples = {}, {}, {}, {}
    for other in record["tasks"]:
        for ref, row in other.get("listening_returns", {}).items():
            used[ref] = row
            blocks[row["session"], row["tool_call_ref"], row["block_index"]] = ref
    for item in body["items"]:
        require(isinstance(item, dict) and set(item) == {
            "evidence_id", "response_ref", "tool_call_ref", "block_index", "start_pts", "end_pts"},
            "invalid_return")
        ref, call = reference(item["response_ref"]), reference(item["tool_call_ref"])
        block, evidence_id = item["block_index"], reference(item["evidence_id"])
        require(type(block) is int and block >= 0, "invalid_return")
        if evidence_id not in samples:
            samples[evidence_id] = coverage.evidence(run, task, evidence_id, book=book, record=record)
        sample = samples[evidence_id]
        source, sound = sample["source"], sample["sound"]
        entry = library.find(book, source.split("/")[0])
        track = entry["audio"]
        a, b = item["start_pts"], item["end_pts"]
        require(sound["status"] == "ok" and sound.get("file") == "audio.wav" and
                type(a) is type(b) is int and sound["source_pts"][0] <= a < b <= sound["source_pts"][1],
                "audio_return_unavailable")
        row = {"task": task["id"], "session": task["session"], "request": task["request"],
               "tool": task["audio_tool"], "tool_call_ref": call, "block_index": block,
               "evidence_id": evidence_id, "source": source, "stream": track["stream"],
               "time_base": track["time_base"], "start_pts": a, "end_pts": b,
               "issued_binding": binding(task, sample, track["stream"]),
               "decision_ref": task["audio_scope"]["decision_ref"], "checked_by": record["owner"]}
        require(blocks.setdefault((task["session"], call, block), ref) == ref, "return_conflict")
        if ref in used:
            require(used[ref] == row | {"at": used[ref]["at"]}, "return_conflict")
        else:
            additions[ref] = used[ref] = row | {"at": now()}
    sources = {sample["source"] for sample in samples.values()}
    library.assert_current(run, [e for e in book["sources"] if library.label(e) in sources])
    result = {"request_id": key, "task": task["id"], "registered": len(additions)}
    task.setdefault("listening_returns", {}).update(additions)
    record.setdefault("listening_requests", {})[key] = {"digest": mark, "result": result}
    return result


def confirmed_spans(task, row, observations, *, owner, stream):
    """A row may cover only part of a returned block. Retain event IDs for replay accounting."""
    refs = row.get("return_refs")
    require(isinstance(refs, list) and refs and len({reference(ref) for ref in refs}) == len(refs),
            "audio_return_unavailable")
    claimed = subtract([[row["start_pts"], row["end_pts"]]], row["unverified"])
    events = {}
    for ref in refs:
        returned = task.get("listening_returns", {}).get(ref)
        require(returned and returned["evidence_id"] in observations
                and returned["source"] == row["source"] and returned["stream"] == stream
                and returned["time_base"] == row["time_base"] and returned["checked_by"] == owner
                and returned["issued_binding"] == binding(
                    task, observations[returned["evidence_id"]], stream), "audio_return_unavailable")
        events[ref] = overlap(claimed, [[returned["start_pts"], returned["end_pts"]]])
        require(events[ref], "invalid_return_range")
    return merge(span for spans in events.values() for span in spans), events


def scope(record, book, profile, inputs):
    """Use the whole current library for a film, even during a single-cut revision."""
    whole = profile in ("balanced", "conform") or record["brief"]["listening_scope"] == "film"
    assigned, required = p.source_scope(inputs), {}
    limits = defaultdict(list)
    for item in record["limits"]["sources"]:
        if item.get("track", "sound") == "sound":
            limits[item["source"]].append(item["ranges"])
    remaining = set(assigned)
    for entry in book["sources"]:
        source, alias = library.label(entry), entry["id"]
        if not library.current(book, source) or not whole and source not in assigned:
            continue
        remaining.discard(source)
        wanted = "all" if whole else assigned[source]["sound"]
        track = entry["audio"]
        if not wanted or not track or "all" in limits[alias]:
            continue
        blocked = [s for spans in limits[alias] for s in coverage.pts(entry, "sound", spans)]
        spans = subtract(coverage.pts(entry, "sound", wanted), blocked)
        if entry["audio_stream_count"] > 1:
            required[source, None] = {"reason": "audio_stream_scope"}
        elif spans:
            required[source, track["stream"]] = {"time_base": track["time_base"], "spans": spans}
    if whole:
        for failed in book["failures"]:
            if "all" not in limits[failed["id"]]:
                required[failed["id"], None] = {"reason": failed["reason"]}
    else:
        for source in remaining:
            if assigned[source]["sound"]:
                required[source, None] = {"reason": "source_changed"}
    return required


def routes(record, book):
    """Only live, authorized listeners can recover missing windows."""
    available = defaultdict(list)
    for task in record["tasks"]:
        if task["state"] not in ("assigned", "running") or not eligible(record, task):
            continue
        inputs = p.source_scope(task["inputs"])
        for grant in task["audio_scope"]["sources"]:
            source = grant["source"]
            if source in inputs and library.current(book, source):
                entry = library.find(book, source.split("/")[0])
                available[source, grant["stream"]].extend(overlap(
                    coverage.pts(entry, "sound", grant["sound"]),
                    coverage.pts(entry, "sound", inputs[source]["sound"])))
    return available


def summary(record, book, required, *, draft=None, groups=None):
    """Count integer PTS first. Rows citing the same response share one playback event."""
    if groups is None:
        groups = coverage.records(record, draft)[0]
    available = routes(record, book)
    pending, missing = [], Counter()
    allowed = heard = played = Fraction(0)
    known = True
    for key, spec in required.items():
        source, stream = key
        if stream is None:
            pending.append({"source": source, **spec})
            known = False
            continue
        base, spans = Fraction(spec["time_base"]), spec["spans"]
        events = defaultdict(list)
        for row in groups.get((source, "sound"), []):
            if row["method"] == "heard" and row["stream"] == stream and row["time_base"] == spec["time_base"]:
                for ref, heard_spans in row["events"].items():
                    events[ref].extend(heard_spans)
        received = [span for parts in events.values() for span in overlap(parts, spans)]
        done = merge(received)
        allowed += sum(b - a for a, b in spans) * base
        played += sum(b - a for a, b in received) * base
        heard += sum(b - a for a, b in done) * base
        gaps = subtract(spans, done)
        for reason, pieces in (("listen_required", overlap(gaps, available[key])),
                               ("audio_unavailable", subtract(gaps, available[key]))):
            for a, b in pieces:
                pending.append({"source": source, "stream": stream, "time_base": spec["time_base"],
                                "start_pts": a, "end_pts": b, "reason": reason})
                missing[spec["time_base"]] += b - a
    blocked = next((p["reason"] for p in pending if p["reason"] != "listen_required"), None)
    return {"status": "blocked" if blocked else "review" if pending else "ready",
            "reason": blocked or ("listen_required" if pending else None),
            "allowed_ms": round(allowed * 1000) if known else "unknown",
            "heard_ms": round(heard * 1000), "missing_ms": round((allowed - heard) * 1000) if known else "unknown",
            "replay_ms": round((played - heard) * 1000), "pending_count": len(pending),
            "missing_samples_by_time_base": dict(missing), "pending": pending,
            "reasons": dict(Counter(p["reason"] for p in pending))}


def metrics(record, book):
    brief = record.get("brief")
    candidate = next((t for t in reversed(record["tasks"]) if not t["expired"]
                      and t.get("profile") == "pilot"), None)
    if not brief or not candidate and not record.get("director") and brief["listening_scope"] == "pilot":
        return {"status": "unknown", "reason": "scope_pending"}
    profile = "balanced" if record.get("director") else "pilot"
    required = scope(record, book, profile, candidate["inputs"] if candidate else [])
    result = summary(record, book, required)
    result.pop("pending")
    return result


def labels(record, book, task):
    required = scope(record, book, task["profile"], task["inputs"])
    return {source for source, stream in required if stream is not None}


def scope_id(required):
    return stable_digest(sorted((source, str(stream), data) for (source, stream), data in required.items()))


def evaluate(run, record, book, task, *, draft=None, submitted=False):
    required = scope(record, book, task["profile"], task["inputs"])
    if task["adopted"]:
        require(task.get("listening_basis") == scope_id(required), "basis_changed")
    # A whole-film listening obligation can extend beyond every input of a Pilot
    # or a repair. Check live originals here, never in the historical metrics path.
    live = {source for source, stream in required if stream is not None}
    library.assert_current(run, [e for e in book["sources"] if library.label(e) in live])
    if not submitted and draft is None and task["state"] in ("assigned", "running") and (
            task["profile"] == "balanced" and task["session"] == record["director"]
            and eligible(record, task)):
        draft = coverage.read_report(run, task, draft=True, hearing=True, record=record, book=book)
    return summary(record, book, required, draft=draft), draft


def status(run, record, task):
    from . import observe, workflow
    workflow.live(record, task)
    book = library.load_book(run)
    observe.inputs(run, record, task, book)
    return evaluate(run, record, book, task)[0]


def require_ready(run, record, book, task, *, draft=None, submitted=False):
    result, report = evaluate(run, record, book, task, draft=draft, submitted=submitted)
    if result["status"] != "ready":
        raise WorkflowIssue(result["status"], result["reason"], pending_count=result["pending_count"])
    return report
