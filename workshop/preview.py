"""계약 1.10의 편집 교정 이력과 첫 전편 전달 집계. 품질 판단은 진행자가 한다."""

from . import accounting, production as p
from .workflow import require, stamp


def stage_outputs(record, profile):
    for profiles in record["renders"].values():
        yield from profiles.get(profile, {}).values()


def full_feedback_target(record, task, receipt):
    """Resolve the actual current delivery before assign retires the old approval."""
    shown = max((e for e in reversed(record["metrics"]["events"]) if e["kind"] == "shown"
                 and e.get("feedback_basis") and e.get("direction") == task["direction"]),
                key=lambda e: stamp(e["delivered_at"]), default=None)
    require(shown and shown["delivery_id"] == receipt["value"]["delivery_id"]
            and shown["feedback_basis"] == receipt["basis"] and shown["place"] == receipt["place"]
            and shown["delivered_at"] == receipt["value"]["delivered_at"]
            and receipt["task"] == record["active_edit"], "invalid_feedback_source")
    prior = p.pick(record, receipt["task"])
    require(prior["adopted"] and not prior["expired"] and prior["direction"] == task["direction"]
            and not record["edits"][receipt["place"]].get("expired"), "invalid_feedback_source")
    if receipt["profile"] == "master":
        rev = receipt["value"]["rev"]
        last = next((a for a in reversed(record["attempts"])
                     if a["rev"] == rev and a["status"] == "succeeded"), None)
        require(last and last["basis"] == receipt["basis"] and any(
            a["approval"] == 2 and a["rev"] == rev and a["direction"] == task["direction"]
            and a["binding_sha256"] == last["binding_sha256"] for a in record["approvals"]),
            "invalid_feedback_source")
    else:
        row = record["renders"][receipt["place"]][receipt["profile"]].get(receipt["basis"])
        require(row and row["full_ready"] and receipt["id"] in row.get("deliveries", [])
                and row["binding_sha256"] == receipt["binding_sha256"], "invalid_feedback_source")
        if receipt["profile"] == "conform":
            from .profiles import confirmed_details
            require(confirmed_details(record, prior) == [part["frames"] for part in row["details"]],
                    "invalid_feedback_source")
    return receipt["basis"]


def delivered_feedback(record, task, source, target):
    """Only an actual shown receipt for this file (or its anonymous pair) starts a round."""
    require(task["user_request"] and isinstance(source, dict)
            and set(source) == {"delivery_id", "message_at"}, "invalid_feedback_source")
    profile = task["profile"]
    allowed = ("balanced", "conform", "master") if profile == "balanced" else (profile,)
    proof = next((c for c in record["confirmations"].values()
                  if c["kind"] == "shown" and c["profile"] in allowed
                  and c["value"]["delivery_id"] == source["delivery_id"]), None)
    require(proof and "delivered_at" in proof["value"] and "extract_id" not in proof["value"],
            "invalid_feedback_source")
    receipt = proof["value"]
    if profile == "balanced":
        target = full_feedback_target(record, task, proof)
    elif profile == "pilot":
        members = record["pairs"].get(receipt.get("pair_id"), {}).get("members", {})
        require(any(m["render_id"] == target for m in members.values()), "invalid_feedback_source")
    else:
        require(receipt.get("render_id") == target, "invalid_feedback_source")
    try:
        require(stamp(receipt["delivered_at"]) <= stamp(source["message_at"]) <= stamp(task["at"]),
                "invalid_feedback_source")
    except (ValueError, OverflowError):
        require(False, "invalid_feedback_source")
    return target


def revision_context(record, task, body):
    """The assignment transaction is the debit. Never count reconnects or anonymous copies."""
    profile = task["profile"]
    history = [t for t in record["tasks"] if t["role"] == "director" and t.get("profile") == profile
               and (profile != "pilot" or t["model"] == task["model"])
               and (profile != "micro" or t["pair_id"] == task["pair_id"])]
    lineage = {t["id"] for t in history}
    outputs = [r for r in stage_outputs(record, profile) if profile == "conform" or r["task"] in lineage]
    # A conform can be rendered directly from a balanced assignment.
    origin = outputs[0]["task"] if outputs else task["id"]
    prior = history[-1]["revision_context"] if history else {}
    context = {"origin": prior.get("origin", origin), "round": prior.get("round", 0)}
    if outputs:
        context["first_render_id"] = outputs[0]["render_id"]
    latest = outputs[-1] if outputs else None
    edit = record["edits"][latest["place"]] if latest else {}
    expired = edit.get("expired")
    fields = {"repair", "feedback"}.intersection(body)
    changed_direction = latest and profile in ("balanced", "conform") and (
        p.pick(record, latest["task"])["direction"] != task["direction"])
    if not latest or changed_direction or edit.get("source_expired") or expired in ("limits_changed", "brief_changed"):
        require(not fields, "unexpected_revision_reason")
        return context | {"kind": "prerequisite" if history or latest else "initial"}
    target = latest["render_id"]
    if profile == "conform" and p.pick(record, latest["task"])["profile"] == "balanced":
        # A revised balanced handoff can start a new conform round only after
        # another real feedback batch. A new render ID alone changes nothing.
        parent = p.pick(record, latest["task"])["revision_context"]
        context["balanced_round"] = parent["round"]
    elif profile == "conform":
        context["balanced_round"] = prior.get("balanced_round", 0)
    if fields == {"feedback"}:
        feedback = body["feedback"]
        target = delivered_feedback(record, task, feedback, target)
        require(not any(t["revision_context"].get("feedback_target") == target for t in history),
                "feedback_already_assigned")
        if profile == "pilot":
            require(all(t["revision_context"].get("feedback") == feedback
                        for t in record["tasks"] if t.get("profile") == "pilot"
                        and t["pair_id"] == task["pair_id"] and t["model"] != task["model"]),
                    "invalid_feedback_source")
        return context | {"kind": "user", "round": context["round"] + 1,
                          "feedback": feedback, "feedback_target": target}
    require(not any(t["revision_context"]["kind"] == "repair"
                    and t["revision_context"]["round"] == context["round"]
                    and t["revision_context"].get("balanced_round") == context.get("balanced_round")
                    for t in history),
            "repair_limit", render_id=target, review=True)
    repair = body.get("repair")
    require(fields == {"repair"} and not task["user_request"] and isinstance(repair, dict)
            and set(repair) == {"render_id", "reason", "impact", "outcome"}
            and repair["render_id"] == target and repair["reason"] in ("blocking", "major"),
            "repair_required", render_id=target)
    p.words(repair["impact"], "impact")
    p.words(repair["outcome"], "outcome")
    if prior.get("feedback") and (not latest.get("deliveries") or prior.get("kind") == "user"
                                  and history[-1]["id"] != latest["task"]):
        context.update(feedback=prior["feedback"], feedback_target=prior["feedback_target"])
    return context | {"kind": "repair", "repair": repair}


def drafts_at(record, pair_id):
    first = {}
    for row in stage_outputs(record, "pilot"):
        task = p.pick(record, row["task"])
        if task["pair_id"] == pair_id:
            first.setdefault(task["model"], row["at"])
    return max(first.values(), key=stamp) if len(first) == 2 else "unknown"


def output_counts(record):
    failed = [e for e in record["metrics"]["events"] if e["kind"] == "render_failed"]
    retries = {(e["task"], e["profile"]) for e in failed}
    counts = {}
    for profile in ("pilot", "micro", "balanced", "conform"):
        group = dict(initial=0, repair=0, user=0, prerequisite=0, technical=0,
                     failed=sum(e["profile"] == profile for e in failed))
        for row in stage_outputs(record, profile):
            task = p.pick(record, row["task"])
            kind = task["revision_context"]["kind"]
            if task["profile"] != profile:
                kind = "user" if kind == "user" else "initial"
            group[kind] += 1
            if (task["id"], profile) in retries or row.get("recovered_segments"):
                group["technical"] += 1
        counts[profile] = group
    return counts


def usage(record, start, end, *, reassignments=False):
    if not start or start == "unknown" or not end:
        return "unknown"
    a, b = stamp(start), stamp(end)
    if reassignments:
        # accounting.usage always includes owner. Keep the director bucket only.
        tasks = [t for t in record["tasks"] if t["role"] == "director"
                 and t["revision_context"]["kind"] != "initial"
                 and stamp(t["at"]) <= b and (not t["ended_at"] or stamp(t["ended_at"]) >= a)]
        if not tasks:
            return {"tokens": 0, "without_cache_read": 0}
        record = record | {"tasks": tasks}
    result = accounting.usage(record, a, b)
    roles = dict(result["roles"])
    for name in result["missing"]:
        roles["owner" if name == "owner" else p.pick(record, name)["role"]] = "unknown"
    if reassignments:
        return roles.get("director", "unknown")
    return {"roles": roles, "tokens": result["total"], "missing": result["missing"],
            "without_cache_read": "unknown" if result["missing"] else result["without_cache_read"]}


def report(record):
    """Use the first full delivery, even if its approval subsequently expired."""
    events = record["metrics"]["events"]
    start = (record["brief"] or {}).get("requested_at", "unknown")
    pilot = next((c["value"] for c in record["confirmations"].values()
                  if c["kind"] == "shown" and "pair_id" in c["value"]), {})
    pair_id = pilot.get("pair_id") or next(iter(record["pairs"]), None)
    pair = record["pairs"].get(pair_id, {})
    shown = next((e for e in events if e["kind"] == "shown" and e.get("full")
                  and e["profile"] == "balanced"), {})
    choices = [a for a in (*record["expired"], *record["approvals"]) if a["approval"] == 1]
    choice = next((a for a in record["approvals"] if a["approval"] == 1), {})
    if shown:
        choice = next((a for a in choices if p.stable_digest(
            {k: v for k, v in a.items() if k not in ("reason", "expired_at")}) == shown["direction"]), {})
    selected = choice.get("message_at")
    selection_start = record["confirmations"].get(choice.get("shown"), {}).get("value", {}).get("delivered_at")
    actual = shown.get("delivered_at") if shown.get("clock") == "delivery" else None
    return {"requested_at": start, "drafts_at": drafts_at(record, pair_id),
            "comparison_at": pair.get("at"), "pilot_delivered_at": pilot.get("delivered_at"),
            "selection_wait_s": p.elapsed(selection_start, selected),
            "selected_at": selected, "first_ready_at": record.get("first_full", {}).get("at"),
            "delivered_at": actual, "received_at": shown.get("received_at"),
            "clock": shown.get("clock", "unknown"), "elapsed_s": p.elapsed(start, actual),
            "since_selection_s": p.elapsed(selected, actual),
            "usage": usage(record, start, actual), "since_selection_usage": usage(record, selected, actual),
            "reassignment_usage": usage(record, start, actual, reassignments=True),
            "lifetime_outputs": output_counts(record),
            "lifetime_repairs": [
                {"task": t["id"], "profile": t["profile"], "round": c["round"],
                 "reason": c["repair"]["reason"], "render_id": c["repair"]["render_id"]}
                for t in record["tasks"] if (c := t.get("revision_context", {})).get("kind") == "repair"]}
