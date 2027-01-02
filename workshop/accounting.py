"""Local receipts for quota waits, milestone timing and attributable usage."""
from collections import defaultdict
from fractions import Fraction

from . import production as p, session
from .core import PREVIEW_FIRST, now, stable_digest
from .guard import merge, subtract
from .workflow import require, stamp, ident


PHASES = ("ingest", "discovery", "listening", "model_wait", "approval_wait",
          "dispatch_wait", "editing", "rendering", "review", "repair")


def phase_times(record, start, end):
    """Union reported intervals across sessions. Unattributed time includes unreported work."""
    groups = defaultdict(list)
    for spans in record["metrics"].get("phases", {}).values():
        for name, a, b in spans:
            groups[name].append([max(start, stamp(a)), min(end, stamp(b))])
    for event in record["metrics"]["events"]:
        if event["kind"] in ("pilot", "balanced", "conform", "micro") and event.get("start") and event.get("end"):
            groups["rendering"].append([max(start, stamp(event["start"])), min(end, stamp(event["end"]))])
    for wait in record["metrics"].get("waits", []):
        closed = wait["end"] or p.pick(record, wait["task"])["ended_at"]
        groups["quota_wait"].append([max(start, stamp(wait["start"])), min(end, stamp(closed)) if closed else end])

    def duration(spans):
        return sum((b - a).total_seconds() for a, b in merge(spans))

    covered = duration([span for spans in groups.values() for span in spans])
    return {"observed_s": {name: duration(groups[name]) or "unknown"
                           for name in (*PHASES, "quota_wait")},
            "union_s": covered, "unattributed_s": max(0, (end - start).total_seconds() - covered)}


def register(run, record, body):
    p.shape(body, {"task", "items"}, {"complete_until", "active_intervals", "remaining_s", "phase_intervals"})
    task = None if body["task"] == "owner" else p.pick(record, ident(body["task"]))
    worker = task["session"] if task else record["owner"]
    require(worker and isinstance(body["items"], list), "missing_usage_source")
    metrics = record["metrics"]
    store = metrics.setdefault("receipts", {})
    fields = ("input", "output", "cache_read")
    for item in body["items"]:
        require(isinstance(item, dict), "invalid_counter")
        keys = {"response_id", *fields} if "response_id" in item else {"start", "before", "after"}
        require(set(item) == {"provider", "at", *keys}, "invalid_counter")
        provider, at = ident(item["provider"]), stamp(item["at"])
        earliest = (record["brief"] or {}).get("requested_at", "unknown")
        lower = stamp(record["started_at"] if earliest == "unknown" else earliest)
        require(lower <= at <= stamp(now()), "invalid_usage_time")
        if "response_id" in item:
            key = stable_digest([provider, worker, ident(item["response_id"])])
            values = {k: item[k] for k in fields}
            start = at
        else:
            start = stamp(item["start"])
            require(lower <= start < at and all(isinstance(item[x], dict) and set(item[x]) == set(fields)
                    and all(type(item[x][k]) is int and item[x][k] >= 0 for k in fields)
                    and item[x]["cache_read"] <= item[x]["input"]
                    for x in ("before", "after")), "invalid_counter")
            key = stable_digest([provider, worker, item["start"], item["at"]])
            values = {k: item["after"][k] - item["before"][k] for k in fields}
        require(all(type(v) is int and v >= 0 for v in values.values())
                and values["input"] >= values["cache_read"], "invalid_counter")
        row = dict(task=body["task"], provider=provider, session=worker, start=start.isoformat(),
                   end=at.isoformat(), response=start == at, **values)
        if key in store:
            require(store[key] == row, "usage_conflict")
            continue
        for other in store.values():
            if (provider, worker) != (other["provider"], other["session"]):
                continue
            a, b = stamp(other["start"]), stamp(other["end"])
            if start == at or a == b:
                require(start == at and a == b or at < a or b < start, "usage_overlap")
            else:
                require(at <= a or b <= start, "usage_overlap")
        store[key] = row
    if "phase_intervals" in body:
        spans = body["phase_intervals"]
        lower = task["at"] if task else (record["brief"] or {}).get("requested_at")
        begin = stamp(lower if lower and lower != "unknown" else record["started_at"])
        end = stamp((task and task["ended_at"]) or now())
        require(isinstance(spans, list) and all(isinstance(row, list) and len(row) == 3
                and row[0] in PHASES and begin <= stamp(row[1]) < stamp(row[2]) <= end
                for row in spans), "invalid_phase_intervals")
        saved = metrics.setdefault("phases", {}).setdefault(body["task"], [])
        known = {tuple(row) for row in saved}
        for row in spans:
            if tuple(row) not in known:
                saved.append(row)
                known.add(tuple(row))
    if "active_intervals" in body:
        spans = body["active_intervals"]
        require(isinstance(spans, list) and all(isinstance(s, list) and len(s) == 2
                and stamp(s[0]) < stamp(s[1]) <= stamp(now()) for s in spans), "invalid_activity")
        metrics.setdefault("activity", {})[body["task"]] = spans
    if "remaining_s" in body:
        estimates = body["remaining_s"]
        require(task is None and isinstance(estimates, dict)
                and set(estimates) == {"analysis", "edit", "masks", "render", "review", "repair"}
                and all(type(v) is int and v >= 0 for v in estimates.values()), "invalid_remaining")
        metrics["remaining_s"] = estimates
        metrics["estimated_at"] = now()
    if "complete_until" in body:
        require(stamp(record["started_at"]) <= stamp(body["complete_until"]) <= stamp(now()), "invalid_time")
        metrics.setdefault("complete_until", {})[body["task"]] = body["complete_until"]
    return {"receipts": len(store)}


def usage(record, start, end):
    metrics = record["metrics"]
    rows = metrics.get("receipts", {}).values()
    tasks = {"owner": "owner", **{t["id"]: t["role"] for t in record["tasks"]
             if stamp(t["at"]) <= end and (not t["ended_at"] or stamp(t["ended_at"]) >= start)}}
    missing, roles, seen = set(), defaultdict(lambda: defaultdict(int)), set()
    for row in rows:
        name = row["task"]
        a, b = stamp(row["start"]), stamp(row["end"])
        if name not in tasks or b < start or a > end or (a != b and (b == start or a == end)):
            continue
        if a < start or b > end:
            missing.add(name)
            continue
        seen.add(name)
        bucket = roles[tasks[name]]
        bucket["tokens"] += row["input"] + row["output"]
        bucket["without_cache_read"] += row["input"] + row["output"] - row["cache_read"]
        bucket["responses"] += int(row["response"])
        if not row["response"]:
            bucket["cumulative"] += 1
    for name in tasks:
        last = None if name == "owner" else p.pick(record, name)["ended_at"]
        limit = min(end, stamp(last)) if last else end
        until = metrics.get("complete_until", {}).get(name)
        if name not in seen or not until or stamp(until) < limit:
            missing.add(name)
    for bucket in roles.values():
        if bucket.get("cumulative"):
            bucket["responses"] = "unknown"
        else:
            bucket["mean_tokens"] = round(bucket["tokens"] / bucket["responses"])
    subtotal = sum(x["tokens"] for x in roles.values())
    return {"roles": dict(roles), "missing": sorted(missing), "subtotal": subtotal,
            "total": "unknown" if missing else subtotal,
            "without_cache_read": sum(x["without_cache_read"] for x in roles.values())}


def quota(run, record, body):
    p.shape(body, {"task", "state"}, {"resume_at"})
    task = p.pick(record, ident(body["task"]))
    require(task["state"] in ("running", "assigned") and not task["expired"] and task["session"],
            "inactive_listener")
    history = record["metrics"].setdefault("waits", [])
    if body["state"] == "waiting":
        require(not task.get("paused"), "already_paused")
        if body.get("resume_at"):
            require(stamp(body["resume_at"]) > stamp(now()), "invalid_time")
        batch = task.get("listening_batch", {})
        history.append(dict(task=task["id"], session=task["session"], start=now(), end=None,
                            resume_at=body.get("resume_at"), cursor=batch.get("cursor"),
                            issued=batch.get("issued", []), registered=list(task.get("listening_returns", {})),
                            pending=batch.get("windows", []), adopted=[t["id"] for t in record["tasks"]
                            if t.get("adopted") and t.get("listening_returns")]))
        task["paused"] = "quota"
    else:
        require(body["state"] == "resumed" and task.get("paused") == "quota", "not_waiting")
        task.pop("paused")
        session.worker(record, task)
        p.recheck(run, record, [item["source"] for item in task["inputs"]])
        next(w for w in reversed(history) if w["task"] == task["id"] and not w["end"])["end"] = now()
    return {"paused": task.get("paused"), "notify": True, "preview": report(record)}


def report(record):
    metrics = record["metrics"]
    choice = next((a for a in record["approvals"] if a["approval"] == 1), {})
    start = choice.get("message_at")
    direction = stable_digest(choice)
    first = next((e for e in metrics["events"] if e["kind"] == "shown" and e["profile"] == "balanced"
                  and e.get("full") and e.get("direction") == direction), {})
    actual = first.get("delivered_at") if first.get("clock") == "delivery" else None
    end = stamp(actual or first.get("received_at") or now())
    requested = (record["brief"] or {}).get("requested_at", "unknown")
    result = {"requested_at": requested, "selected_at": start, "reviewed_at": first.get("reviewed_at"),
              "received_at": first.get("received_at"), "delivered_at": actual,
              "elapsed_s": p.elapsed(start, actual), "goal_s": 14400, "limit_s": 18000,
              "budget_minutes": [30, 60, 90, 40, 40, 30]}
    if p.review_first(record) or record.get("workshop_contract") == PREVIEW_FIRST:
        result["revisions"] = []
        for event in metrics["events"]:
            if event["kind"] != "shown" or not event.get("feedback"):
                continue
            feedback = event["feedback"]
            received, delivered = feedback["message_at"], event["delivered_at"]
            a, b = stamp(received), stamp(delivered)
            result["revisions"].append({
                "from_delivery": feedback["delivery_id"], "delivery_id": event["delivery_id"],
                "render_id": event["render_id"], "feedback_at": received, "delivered_at": delivered,
                "feedback_wait_s": p.elapsed(event["prior_delivered_at"], received),
                "elapsed_s": p.elapsed(received, delivered),
                "phases": phase_times(record, a, b), "usage": usage(record, a, b)})
    if requested != "unknown":
        result["overall"] = usage(record, stamp(requested), end)
    result["phases"] = phase_times(record, stamp(record["started_at"] if requested == "unknown" else requested), end)
    if not start:
        return result
    result["since_choice"] = usage(record, stamp(start), end)
    result["since_choice_phases"] = phase_times(record, stamp(start), end)
    waits, future, unknown = [], [], False
    for wait in metrics.get("waits", []):
        a = max(stamp(start), stamp(wait["start"]))
        closed = wait["end"] or p.pick(record, wait["task"])["ended_at"]
        b = min(end, stamp(closed)) if closed else end
        if a < b:
            waits.append([a, b])
        if not closed and not first:
            if not wait["resume_at"] or stamp(wait["resume_at"]) <= end:
                unknown = True
            else:
                future.append([end, stamp(wait["resume_at"])])
    def seconds(spans):
        return sum((b-a).total_seconds() for a, b in merge(spans))
    result["quota_s"] = seconds(waits)
    activity = metrics.get("activity", {})
    covered = ["owner", *(t["id"] for t in record["tasks"] if stamp(t["at"]) <= end
                          and (not t["ended_at"] or stamp(t["ended_at"]) >= stamp(start)))]
    known = all(name in activity and metrics.get("complete_until", {}).get(name)
                and stamp(metrics["complete_until"][name]) >= min(end, stamp(p.pick(record, name)["ended_at"])
                    if name != "owner" and p.pick(record, name)["ended_at"] else end) for name in covered)
    result["quota_idle_s"] = (seconds(subtract(waits, [[stamp(a), stamp(b)]
                              for name in covered for a, b in activity[name]])) if known else
                              "unknown" if waits else 0)
    if first:
        return result | {"projected_elapsed_s": "unknown", "warning": None}
    rates = [r for r in metrics.get("batches", []) if stamp(r["at"]) >= stamp(start) and r["seconds"] > 0]
    from . import selection
    try:
        remaining = selection.remaining(record)
    except (OSError, p.WorkshopError):
        remaining = None
    result["remaining"] = remaining
    projection = []
    if remaining and remaining["windows"] == 0:
        projection.append(0)
    if remaining and not unknown:
        for r in rates[:1] + rates[-3:]:
            projection.append(max(remaining["seconds"] / r["seconds"], remaining["windows"] / r["windows"])
                              * r["elapsed_s"])
    result["listening_remaining_s"] = [min(projection), max(projection)] if projection else "unknown"
    spent = (end - stamp(start)).total_seconds()
    risk = spent + seconds(future)
    if projection:
        risk += max(projection)
    else:
        unknown = True
    estimates = metrics.get("remaining_s")
    if estimates is None or stamp(metrics["estimated_at"]) < stamp(start):
        unknown = True
    else:
        risk += sum(estimates.values())
        result["estimated_at"] = metrics["estimated_at"]
    result["projected_elapsed_s"] = "unknown" if unknown else risk
    result["warning"] = ("limit_risk" if risk > 18000 else "schedule_uncertain" if unknown else
                         "update_schedule" if risk > 14400 else None)
    return result
