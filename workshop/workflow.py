"""Owner, worker and decision boundaries for Balanced Preview (Workshop 1.5)."""

import re
from contextlib import ExitStack
from datetime import datetime
from fractions import Fraction
from types import SimpleNamespace

from . import effects, library, production as p, reactions
from .core import (
    PREVIEW_FIRST, Busy, ExecutionError, WorkflowIssue, WorkshopError, digest, file_digest, inside, now, parse_json,
    read_bytes, run_dir, safe_name, stable_digest, supports_story, worded,
)

PROFILES = ("pilot", "micro", "balanced", "conform")
ELEMENTS = {"caption", "kinetic", "sfx", "zoom", "transition", "location"}
ADJUSTMENTS = {"caption_size", "kinetic_intensity", "sfx_density", "sfx_level",
               "zoom_intensity", "transition_density"}
LABELS = ("pilot-a.mp4", "pilot-b.mp4")


def require(ok, reason, *, review=False, **fields):
    if not ok:
        raise WorkflowIssue("review" if review else "blocked", reason, **fields)


def ident(value):
    require(isinstance(value, str) and value == safe_name(value, "id"), "invalid_id")
    return value


def ids(values):
    require(isinstance(values, list) and len({ident(v) for v in values}) == len(values), "invalid_ids")
    return values


def ranges(rows, frames, *, empty=False, separate=False):
    require(isinstance(rows, list) and (rows or empty) and all(
        isinstance(r, list) and len(r) == 2 and type(r[0]) is type(r[1]) is int
        and 0 <= r[0] < r[1] <= frames for r in rows), "invalid_ranges")
    if separate:
        return sorted(rows)
    merged = []
    for a, b in sorted(rows):
        if merged and a < merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    return merged


DIRECTION = {
    "Cinematic": "Connect space, hands and gaze with moving headings, word-reveal, dramatic-push and slow-pull.",
    "Natural": "Follow action and eye contact with keyword-punch, object accents, reframe and real laughter.",
    "Balanced": "Alternate arrival, exchange and scenery with elastic-pop, punch-in and reaction-hold.",
    "Entertainment": "Cut question to answer to delayed look. Use slam, punch-in, crash-zoom and callbacks.",
    "Variety": "Contrast setup and outcome with oversized words, double-punch, quiet gaps and a grounded callback.",
}
PRESET_PREFIX = "Preset: "


def direction_preset(notes):
    return notes.splitlines()[0].removeprefix(PRESET_PREFIX) if notes else "Entertainment"


def switching(record, notes):
    if record.get("preset_direction") != "scene":
        return {}
    lines = notes.splitlines()
    mode = lines[1].removeprefix("Switching: ") if len(lines) > 1 else "auto"
    return {"scene_switching": mode}


def direction_notes(record, notes):
    prior = (record["brief"] or {}).get("direction_notes", "")
    if record.get("preset_direction") != "scene":
        return preset_notes(prior, notes)
    if not notes and prior:
        return prior
    mode = switching(record, prior)["scene_switching"]
    lines = notes.splitlines()
    headers = [i for i, line in enumerate(lines) if re.match(r"\s*switching\s*[:：]", line, re.I)]
    if headers:
        require(headers == [1] and lines[0].startswith(PRESET_PREFIX)
                and lines[1] in ("Switching: auto", "Switching: fixed"), "invalid_scene_switching")
        mode = lines.pop(1).split()[1]
    normalized = preset_notes(prior, "\n".join(lines) or PRESET_PREFIX + "Entertainment")
    first, sep, rest = normalized.partition("\n")
    return p.words(f"{first}\nSwitching: {mode}{sep}{rest}", "direction_notes")


def preset_notes(prior, notes):
    if not notes:
        return prior or PRESET_PREFIX + "Entertainment"
    headers = [line for line in notes.splitlines() if line.strip().casefold().startswith("preset:")]
    if not headers:
        return p.words(PRESET_PREFIX + direction_preset(prior) + "\n" + notes, "direction_notes")
    require(len(headers) == 1 and notes.startswith(PRESET_PREFIX) and direction_preset(notes) in DIRECTION,
            "invalid_direction_preset")
    return notes


def summary(record):
    brief = record["brief"] or {}
    snapshots = {t["id"]: {k: v for k, v in record["snapshots"][t["snapshot"]].items()
                            if k not in ("sha256", "edit", "cut_revisions", "change_set")} for t in p.waiting(record)
                 if not t["expired"] and t.get("snapshot")}
    pairs = {key: {"basis": row["basis"], "shown": bool(row.get("shown")),
                   **{k: row["members"][LABELS[0]][k] for k in ("task", "place")}}
             for key, row in record["pairs"].items()}
    return {**{k: brief[k] for k in ("source_mode", "output_mode") if k in brief},
            **switching(record, brief.get("direction_notes", "")),
            "brief_revision": brief.get("brief_revision"), "snapshots": snapshots,
            "first_full": record.get("first_full"), "pairs": pairs,
            "adoptions": {k: p.pick(record, v["task"])["adoption"] for k, v in record["edits"].items()
                          if not v.get("expired")},
            "renders": [{"place": place, "profile": profile, "render_id": key, "shown": bool(row.get("shown"))}
                        for place, group in record["renders"].items() for profile, items in group.items()
                        for key, row in items.items() if not record["edits"][place].get("expired")],
            "extracts": list(record["extracts"]), "confirmations": list(record["confirmations"]),
            "requested_at": brief.get("requested_at", "unknown")}


def stamp(value):
    require(isinstance(value, str), "invalid_time")
    parsed = datetime.fromisoformat(value)
    require(parsed.utcoffset() is not None, "timezone_required")
    return parsed


def elements_for(record):
    kinds = ELEMENTS | {"diary", "reaction"} if effects.supports_reactions(record) else ELEMENTS
    if p.selective(record):
        return kinds | {"accent", "retime"}
    return kinds | {"accent"} if supports_story(record) else kinds


def brief(run, record, body, stack, publish):
    if p.selective(record):
        body = dict(body)
        body.setdefault("listening_policy", (record["brief"] or {}).get("listening_policy", "selective"))
        require(body["listening_policy"] in ("selective", "full") and
                (not record["brief"] or record["brief"]["listening_policy"] == body["listening_policy"]),
                "listening_policy_changed")
    required = {"requested_at", "brief_revision", "requirements"}
    if supports_story(record):
        if p.selective(record):
            from . import session
            required.add("listening_policy")
            available = session.capabilities(record["coordinator"])
            for field in ("source_mode", "output_mode"):
                prior = (record["brief"] or {}).get(field, "local")
                body.setdefault(field, prior)
                require(body[field] in ("local", "verified") and (not record["brief"] or body[field] == prior),
                        "audio_mode_changed")
                if body[field] == "verified":
                    require(available["verified_" + field.removesuffix("_mode")], "audio_route_unavailable", field=field)
                required.add(field)
            if record["brief"] and "silent_outputs" in record["brief"]:
                body.setdefault("silent_outputs", record["brief"]["silent_outputs"])
            if "silent_outputs" in body:
                required.add("silent_outputs")
                require(not record["brief"] or body["silent_outputs"] == record["brief"].get("silent_outputs"),
                        "silent_policy_changed")
                require(isinstance(body["silent_outputs"], dict) and
                        body["silent_outputs"].keys() <= {"pilot", "micro", "balanced", "conform", "master", "pair", "extract"},
                        "invalid_silent_policy")
                for ref in body["silent_outputs"].values():
                    ident(ref)
        required.add("listening_scope")
        require(body.get("listening_scope") in ("pilot", "film"), "listening_scope_required")
        if record["brief"]:
            require(body["listening_scope"] == record["brief"]["listening_scope"],
                    "listening_scope_changed")
    previous = record["brief"] or {}
    if record["workshop_contract"] == PREVIEW_FIRST:
        for field in ("face_roles", "privacy", "husband_blur_from"):
            if field in previous:
                body.setdefault(field, previous[field])
    p.shape(body, required,
            {"sfx_ids", "face_roles", "privacy", "direction_notes", "source", "husband_blur_from"})
    rev = ident(body["brief_revision"])
    if body["requested_at"] != "unknown":
        require(stamp(body["requested_at"]) <= stamp(now()), "future_request")
    roles = ids(body.get("face_roles", []))
    if "sfx_ids" in body:
        ids(body["sfx_ids"])
    privacy = body.get("privacy", [])
    require(isinstance(privacy, list), "invalid_privacy")
    for rule in privacy:
        p.shape(rule, {"role", "source_revision", "time_base", "start_pts", "end_pts"})
        require(rule["role"] in roles and type(rule["start_pts"]) is type(rule["end_pts"]) is int
                and rule["start_pts"] < rule["end_pts"] and Fraction(rule["time_base"]) > 0,
                "invalid_privacy")
        require(library.current(library.load_book(run), rule["source_revision"]), "source_changed")
    if "husband_blur_from" in body:
        start = body["husband_blur_from"]
        require(record["workshop_contract"] == PREVIEW_FIRST and "husband" in roles
                and start in ("pilot", "micro", "balanced"), "invalid_husband_blur_scope")
        require(start == "pilot" or not any(rule["role"] == "husband" for rule in privacy),
                "conflicting_husband_privacy")
        if start != previous.get("husband_blur_from"):
            p.words(body.get("source"), "source")
    items = body["requirements"]
    require(isinstance(items, list) and items, "requirements_required")
    ids([i["id"] for i in items])
    allowed = elements_for(record) | {"title"}
    for item in items:
        fields = {"effect"}
        if "reaction" in allowed and item.get("effect") == "reaction":
            fields.add("reaction_kind")
        p.shape(item, {"id", "profiles", "target", "evidence"}, fields)
        if "effect" in item:
            require(isinstance(item["effect"], str) and item["effect"] in allowed, "invalid_effect")
        if "reaction_kind" in item:
            require(isinstance(item["reaction_kind"], str) and item["reaction_kind"] in reactions.KINDS,
                    "invalid_reaction_kind", requirement_id=item["id"])
        require(ids(item["profiles"]) and set(item["profiles"]) <= set(PROFILES)
                and worded(item["target"], item["evidence"]), "invalid_requirement")
    notes = p.words(body["direction_notes"], "direction_notes") if "direction_notes" in body else ""
    if record.get("preset_direction"):
        notes = direction_notes(record, notes)
    assets, palette = effects.brief_palette(run, record, body, stack, publish)
    if record.get("sfx_default") == "vlog" and not assets:
        require(not any(item.get("effect") == "sfx" for item in items), "sfx_required")
    saved = {**body, "face_roles": roles, "privacy": privacy, "sfx_ids": assets,
             "direction_notes": notes, "palette": palette["sha256"]}
    if record["brief"] != saved:
        old = record["brief"]
        require(not old or (old["brief_revision"] != rev and old["requested_at"] == saved["requested_at"]
                and all(r["brief_revision"] != rev for r in record.get("brief_history", []))),
                "brief_revision_conflict")
        if old:
            # Only changes to the policy or to applicable obligations expire a task.
            for task in record["tasks"]:
                profile = task.get("profile")
                if profile and policy(old, profile) != policy(saved, profile):
                    invalidate(record, task, "brief_changed")
            record.setdefault("brief_history", []).append(old)
        record["brief"] = saved
    return {**{k: saved[k] for k in ("source_mode", "output_mode") if k in saved},
            **switching(record, notes),
            "brief_revision": rev, "presets": palette["presets"],
            "sfx": [{k: v for k, v in s.items() if k != "sha256"} for s in palette["sfx"]]}


def effective_face_roles(brief, profile):
    """Only an explicit style comparison can omit the husband's mask."""
    start = brief.get("husband_blur_from", "pilot")
    skip = ((profile == "pilot" and start in ("micro", "balanced"))
            or (profile == "micro" and start == "balanced"))
    return [role for role in brief["face_roles"] if not (skip and role == "husband")]


def policy(brief, profile):
    applicable = requirements(brief, profile)
    if profile == "balanced":
        applicable.update(requirements(brief, "conform"))
    parts = [brief["palette"], brief["face_roles"], brief["privacy"],
             brief["direction_notes"], applicable]
    if "listening_policy" in brief:
        parts.extend([brief["listening_policy"], brief["source_mode"], brief["output_mode"],
                      brief.get("silent_outputs", {})])
    if "listening_scope" in brief:
        parts.append(brief["listening_scope"] if profile in ("pilot", "micro") else "film")
    if "husband_blur_from" in brief:
        parts.append(effective_face_roles(brief, profile))
    return stable_digest(parts)


def requirements(brief, profile):
    return {item["id"]: item for item in brief["requirements"] if profile in item["profiles"]}


def invalidate(record, task, why):
    task["expired"] = why
    edit = record["edits"].get(task["output"])
    if edit and edit["task"] == task["id"]:
        edit["expired"] = why
        p.retract(record, task["output"], why)


def update_limits(run, record):
    limits = record["limits"]
    for task in record["tasks"]:
        if not task["expired"] and (not limits["external"] or
                not {task["model"], task["model"].split()[0]}.isdisjoint(limits["models"])
                or any(p.barred(limits, {"id": row["source"].split("/")[0]}, row)
                       for row in [*task["inputs"], *p.leaned(task)])):
            invalidate(record, task, "limits_changed")


def combination(body, record):
    base = body.get("base_label")
    elements, adjustments = body.get("elements", {}), body.get("adjustments", {})
    require(base in LABELS and isinstance(elements, dict) and elements.keys() <= elements_for(record)
            and all(v in LABELS for v in elements.values()) and isinstance(adjustments, dict)
            and adjustments.keys() <= ADJUSTMENTS and all(
                v in ("lower", "same", "higher") for v in adjustments.values()), "invalid_direction")
    return {"base_label": base, "elements": elements, "adjustments": adjustments}


def check_session(record, task, value):
    require(value != record["owner"], "owner_as_worker")
    if supports_story(record) and task.get("profile") == "pilot" and task.get("retry_of"):
        require(value == p.pick(record, task["retry_of"])["session"], "retry_session_changed")
    for other in record["tasks"]:
        if other["session"] != value or other["id"] == task["id"]:
            continue
        require("audience" not in (other["role"], task["role"]), "audience_not_fresh")
        if task.get("profile") == "pilot":
            require(other.get("profile") == "pilot" and other["model"] == task["model"]
                    and other["expired"], "pilot_session_reused")


def live(record, task):
    if task["state"] == "unknown":
        raise WorkflowIssue("unknown", "check_existing_dispatch")
    require(not task.get("paused"), "task_paused")
    require(not task["expired"] and task["state"] in ("assigned", "running")
            and task["role"] == "director" and task["session"], "inactive_director")
    p.require_active(record, task)
    if task["profile"] in ("pilot", "micro"):
        from .observe import pilot
        pilot(record, task)


def assignment(run, record, body, place, inputs, worker):
    from . import deliveries
    brief = record["brief"]
    require(brief and record["stage"] != "done", "brief_required")
    role, profile = body["role"], body.get("profile")
    attrs = {"brief_revision": brief["brief_revision"]}
    if "reuse_faces" in body:
        require(body["reuse_faces"] is True and role == "director" and profile == "balanced"
                and effective_face_roles(brief, profile) and not body.get("cuts"), "invalid_face_base")
    if role == "audience":
        first = record.get("first_full")
        require(first and body.get("base") == first["place"] and not inputs and not body.get("cuts")
                and not any(t["role"] == role for t in record["tasks"]), "first_full_only")
        row = deliveries.rendered(run, record, first["place"], "balanced", first["render_id"])
        require(row["full_ready"] and row["preview_sha256"] == first["sha256"], "first_full_only")
        p.recheck(run, record, [i["source"] for i in record["edits"][first["place"]]["sources"]])
        attrs["audience"] = first
    if role == "director":
        require(profile in PROFILES and (profile in ("pilot", "micro")) == place.startswith("pilot/")
                and not any(t["output"].casefold() == place.casefold() for t in record["tasks"]),
                "new_edit_required")
        if record.get("preset_direction"):
            preset = direction_preset(brief["direction_notes"])
            cue = ("Show bold treatments throughout the Pilot, including the turn and aftermath."
                   if profile == "pilot" else "Preserve the chosen rhythm and apply scoped feedback.")
            attrs["direction_cue"] = (
                f"{PRESET_PREFIX}{preset}\n{DIRECTION[preset]} {cue} "
                "Respect source protections, scene overrides and user decisions first.")
            if setting := switching(record, brief["direction_notes"]):
                attrs.update(setting)
                rule = ("Lock the film preset except for explicit scoped overrides or releases."
                        if setting["scene_switching"] == "fixed" else
                        "Use the preset as fallback. Resolve locks, then events (serious Natural, "
                        "reversal Variety, non-informational banter Entertainment), scene preferences and purpose "
                        "(information including factual Q&A Balanced, scenery Cinematic, routine Natural).")
                attrs["direction_cue"] += (
                    f" {rule} Re-evaluate active scopes at exits. Record switches and returns in story.md.")
        height = body.get("height", 540 if profile == "balanced" else 720)
        require(height in ((540, 360) if profile == "balanced" else (720,)), "unsupported_height")
        palette = effects.palette(run)
        require(palette["sha256"] == brief["palette"], "palette_changed")
        requested = requirements(brief, profile)
        if profile == "balanced":
            requested.update(requirements(brief, "conform"))
        attrs |= {"profile": profile, "height": height, "policy": policy(brief, profile),
                  "requirement_ids": list(requested)}
        if record["workshop_contract"] == PREVIEW_FIRST:
            roles = effective_face_roles(brief, profile)
            attrs.update(effective_face_roles=roles, snapshot_command="face-track" if roles else "snapshot")
        if profile in ("pilot", "micro"):
            pair = ident(body.get("pair_id"))
            require(inputs and not body.get("base") and not record["director"], "invalid_pilot")
            attrs["pair_id"] = pair
            if profile == "pilot":
                for previous in record["tasks"]:
                    if (previous.get("profile") != "pilot" or previous.get("pair_id") == pair
                            or previous["expired"] or record["edits"].get(
                                previous["output"], {}).get("expired")):
                        continue
                    require(previous["state"] not in p.OPEN, "finish_previous_pair")
                    if previous["adopted"]:
                        require(body.get("user_request") or any(
                            other.get("pair_id") == previous["pair_id"] and
                            record["edits"].get(other["output"], {}).get("expired")
                            for other in record["tasks"]), "pair_change_requires_request")
                        invalidate(record, previous, "pair_replaced")
                common = body.get("common")
                require(isinstance(common, dict) and worded(common.get("event")) and
                        isinstance(common.get("moments"), list) and common["moments"]
                        and common.get("samples") and pair not in record["pairs"]
                        and body["model"] in p.ROLES["director"], "common_required")
                ids([m["id"] for m in common["moments"]])
                for moment in common["moments"]:
                    require(moment["source_revision"] in p.source_scope(inputs)
                            and type(moment["pts"]) is int and Fraction(moment["time_base"]) > 0,
                            "invalid_moment")
                attrs["common"] = common | {"palette": palette["sha256"]}
                past = [t for t in record["tasks"] if t.get("pair_id") == pair
                        and t.get("profile") == "pilot"]
                for t in past:
                    require(t["common"] == attrs["common"] and t["brief_revision"] == attrs["brief_revision"]
                            and p.source_scope(t["inputs"]) == p.source_scope(inputs),
                            "common_changed")
                same = [t for t in past if t["model"] == body["model"]]
                if same or "retry_of" in body:
                    require(len(same) == 1 and same[0]["id"] == body.get("retry_of")
                            and same[0]["state"] not in p.OPEN, "retry_limit")
                    if supports_story(record):
                        prior = same[0]
                        require(prior["session"] and not prior["expired"]
                                and (prior["state"] == "failed" or
                                     prior["state"] == "completed" and prior["adopted"]),
                                "retry_limit")
                        peers = [t for t in past if t["model"] != prior["model"] and not t["expired"]
                                 and t["session"] and (t["state"] in ("assigned", "running") or
                                 t["adopted"] and not record["edits"][t["output"]].get("expired"))]
                        require(len(peers) == 1, "retry_peer_required")
                    invalidate(record, same[0], "pilot_retry")
                    attrs["retry_of"] = same[0]["id"]
            else:
                mix = combination(body, record)
                pair_data = deliveries.pair_record(run, record, pair)
                source = p.pick(record, pair_data["members"][mix["base_label"]]["task"])
                require(worker in (None, source["session"]) and body["model"] == source["model"]
                        and p.source_scope(inputs) == p.source_scope(source["inputs"]), "wrong_micro")
                worker = source["session"]
                attrs |= {"mix": mix, "common": source["common"]}
        else:
            require(worker == record["director"] and body["model"] == p.leading(record)
                    and not any(k in body for k in ("pair_id", "common", "retry_of", "base_label",
                                                     "elements", "adjustments")), "wrong_director")
            if record["workshop_contract"] == PREVIEW_FIRST and body.get("base"):
                require(body["base"].startswith("revisions/"), "invalid_full_base")
            if profile == "conform":
                base = body.get("base")
                require(base and base == "revisions/" + (record["latest_rev"] or "")
                        and not record["edits"][base].get("expired") and record.get("first_full")
                        and body.get("cuts") and effective_face_roles(brief, profile), "mask_recovery_only")
                attrs["mask_recovery"] = base
            attrs["direction"] = stable_digest(next(a for a in record["approvals"] if a["approval"] == 1))
            if body.get("reuse_faces"):
                base = body.get("base")
                require(base and base == "revisions/" + (record["latest_rev"] or "")
                        and base in record["edits"] and not record["edits"][base].get("expired"),
                        "invalid_face_base")
                prior = p.pick(record, record["edits"][base]["task"])
                if record["workshop_contract"] == PREVIEW_FIRST:
                    require(prior["grant_basis"] == stable_digest([
                        record["coordinator"], record["limits"], record.get("limit_revision", 0)]),
                        "invalid_face_base")
                require(prior["adopted"] and not prior["expired"] and prior["session"] == worker
                        and prior["model"] == body["model"] and prior.get("snapshot")
                        and p.matching_picture_grants(prior["inputs"], inputs)
                        and all(prior[k] == attrs[k] for k in ("profile", "policy", "height", "direction")),
                        "invalid_face_base")
                attrs["face_base"] = base
    else:
        require(not profile, "director_only")
    if worker:
        check_session(record, body | attrs, worker)
    return worker, attrs


def draft(run, record, task, *, report=None, submitted=False, book=None, bare=False):
    from . import observe, protected
    live(record, task)
    require(task["policy"] == policy(record["brief"], task["profile"]), "brief_changed")
    book = book or library.load_book(run)
    observe.inputs(run, record, task, book)
    target = SimpleNamespace()
    observe.edit(SimpleNamespace(run=run), task, book, target, record=record,
                 report=report, submitted=submitted)
    if task.get("mask_recovery"):
        require(not record["edits"][task["base"]].get("expired") and
                story(p.cuts_of(run, task["output"])[2]) == story(p.cuts_of(run, task["base"])[2]),
                "balanced_required")
    plan = protected.open_direct(run, target.directory, target.data, bare=bare)
    protected.heed(plan, lambda entry, wanted: observe.within(target.scope, entry, wanted))
    return plan


def story(document):
    clean = {k: v for k, v in document.items() if k != "rev"}
    for sequence in clean["sequences"]:
        for cut in sequence["cuts"]:
            for layer in [cut, *cut.get("overlays", [])]:
                for key in ("effects", "presence"):
                    layer.pop(key, None)
    return stable_digest(clean)


def effect_windows(plan, spec, cuts, reaction_kind=None):
    """Only structural claims. Cutaway context and timing still require a viewer."""
    if plan.has_story:
        from . import story_checks
        return story_checks.effect_windows(plan, spec, cuts, reaction_kind)
    rows = []
    for cut in plan.cuts:
        if cut.id not in cuts:
            continue
        if spec == "diary":
            windows = [span for d in plan.diary if d.cut == cut.id for span in d.shown]
        elif spec == "reaction":
            windows = [span for r in plan.reactions if r.cut == cut.id
                       and (reaction_kind is None or r.kind == reaction_kind) for span in r.shown]
        elif spec == "kinetic" and plan.has_reactions:
            windows = [span for caption in plan.captions for span in caption.moving]
        elif spec in ("caption", "kinetic"):
            windows = [(item.f0, item.f1) for item in plan.captions
                       if item.emphasis and spec == "caption" or item.motion and spec == "kinetic"]
        elif spec in ("location", "title"):
            windows = [(item.f0, item.f1) for item in plan.titles if item.pin == (spec == "location")]
        elif spec == "sfx":
            windows = [(s.s0 // 1920, (s.s1 + 1919) // 1920) for s in plan.sfx if s.cut == cut.id]
        elif spec == "zoom":
            windows = [(cut.f0, cut.f1)] if cut.zoom else []
        else:
            windows = [(cut.f0, cut.f1)] if len(plan.cuts) > 1 or cut.fade_in or cut.fade_out else []
        for a, b in windows:
            if a < cut.f1 and cut.f0 < b:
                rows.append([cut.id, max(a, cut.f0), min(b, cut.f1)])
    return rows


def director_handoff(run, record, task, body, plan):
    """Read the versioned directing record. Completion and approval remain separate."""
    if "handoff" not in body:
        require(not plan.has_story, "handoff_required")
        return body
    from .profiles import snapshot_data

    key = ident(body["handoff"])
    snap, kept = snapshot_data(run, record, task, key)
    require(snap["edit"] == plan.digest and not snap["pending_ranges"], "snapshot_changed")
    if plan.has_reactions:
        require(kept["faces"].get("visual") == plan.visual_key, "snapshot_changed")
    home = f"{p.BASE}/{run}/{task['output']}"
    path = f"{home}/handoff.json"
    require(path in task["outputs"], "handoff_required")
    content = read_bytes(inside(path, home), "handoff.json")
    fields = parse_json(content, "handoff.json")
    expected = {"snapshot", "placements", "details"}
    if plan.has_story:
        expected.update(("visits", "beats"))
    require(isinstance(fields, dict) and set(fields) == expected
            and fields["snapshot"] == key, "invalid_handoff")
    task["handoff_sha256"] = digest(content)
    return fields


def before_adoption(run, record, task, body, *, report=None, book=None):
    from . import coverage, profiles
    if task["state"] == "unknown":
        raise WorkflowIssue("unknown", "check_existing_dispatch")
    require(body.get("worker_done") is True, "worker_done_required")
    if task["role"] != "director":
        if task["role"] != "audience":
            p.recheck(run, record, [i["source"] for i in task["inputs"]])
        return
    plan = draft(run, record, task, report=report, submitted=True, book=book)
    if p.direction_first(record):
        from .selection import check_originals
        current = task["listening_plans"][-1]
        check_originals(plan, current["events"], current["original_events"])
    place = task["output"]
    require(f"{p.BASE}/{run}/{place}/edit.json" in task["outputs"], "edit_required")
    profile = task["profile"]
    if supports_story(record) and profile in ("balanced", "conform"):
        result = coverage.totals(record, book, draft=report)[0]
        if result["status"] != "ready":
            raise WorkflowIssue(result["status"], result["reason"], pending_ranges=result["pending_ranges"],
                                pending=result["pending"][:12])
    if profile == "micro":
        require(200 <= plan.frames <= 300, "micro_duration")
    if profile == "pilot":
        require(plan.frames <= 2250, "pilot_duration")
    task["frames"] = plan.frames
    task["spans"] = {c.id: [c.f0, c.f1] for c in [*plan.cuts, *plan.overlays]}
    for clip in plan.clips:
        task["spans"].setdefault(clip.id, [clip.s0 // 1920, (clip.s1 + 1919) // 1920])
    submission = director_handoff(run, record, task, body, plan)
    task["details"] = ranges(submission.get("details", []), plan.frames, empty=True, separate=plan.has_story)
    placements = submission.get("placements", {})
    require(isinstance(placements, dict) and set(task["requirement_ids"]) <= placements.keys()
            and all(isinstance(cuts, list) and ids(cuts) and set(cuts) <= task["spans"].keys()
                    for cuts in placements.values()), "placements_required", review=True)
    if profile == "pilot":
        require(all(m["id"] in placements for m in task["common"]["moments"]),
                "moment_required", review=True)
    task["placements"] = placements
    task["effects"] = {}
    profiles_used = {profile, "conform"} if profile == "balanced" else {profile}
    for item in record["brief"]["requirements"]:
        if not profiles_used.isdisjoint(item["profiles"]) and "effect" in item:
            if plan.has_story:
                # Resolve against claimed occurrences once the current masks have been restored.
                task["effects"][item["id"]] = []
                continue
            windows = effect_windows(plan, item["effect"], placements.get(item["id"], []),
                                     item.get("reaction_kind"))
            require(windows, "missing_effect", review=True, requirement_id=item["id"])
            task["effects"][item["id"]] = windows
    if effective_face_roles(record["brief"], profile):
        snap, kept = profiles.snapshot_data(run, record, task, task.get("snapshot"))
        require(not snap["pending_ranges"] and plan.digest == snap["edit"], "face_review", review=True)
        profiles.restore(plan, kept)
    else:
        profiles.no_faces(run, record, task, plan)
    labels = ([i["source"] for i in task["inputs"]] if profile in ("pilot", "micro")
              else [library.label(e) for e in plan.sources])
    if plan.has_story:
        from . import listening, story_checks
        data = p.edit_bytes(run, place)
        require(digest(data) == plan.digest, "edit_changed")
        task["targets"] = story_checks.index(plan, parse_json(data, "edit.json"), submission, task,
                                             report=report, record=record, book=book)
        task["targets_sha256"] = stable_digest(task["targets"])
        required = listening.scope(record, book, profile, task["inputs"])
        task["listening_basis"] = (task["listening_plans"][-1]["basis"] if p.selective(record)
                                   else listening.scope_id(required))
        task["listening_sources"] = sorted({source for source, _ in required})
        labels.extend(task["listening_sources"])
    p.recheck(run, record, labels)
    require(file_digest(run_dir(run) / place / "edit.json") == plan.digest, "edit_changed")
    if "handoff" in body:
        require(file_digest(run_dir(run) / place / "handoff.json") == task["handoff_sha256"],
                "handoff_changed")
    task["edit_digest"] = plan.digest
    if plan.has_reactions:
        task["visual"] = plan.visual_key
    identity = [run, task["id"], plan.digest, task.get("snapshot"), placements, task["details"], task["policy"]]
    if plan.has_story:
        require(file_digest(run_dir(run) / place / "story.md") == task["story_sha256"], "story_changed")
        identity.extend([task["visual"], task["handoff_sha256"], task["story_sha256"],
                         task["targets_sha256"], task["listening_basis"]])
    task["adoption"] = "ad" + stable_digest(identity)[:30]


def decide(run, record, body):
    from . import deliveries
    require(record["stage"] != "done", "already_done")
    which = body["decision"]
    said = {"text": p.words(body["text"], "text"), "at": now()}
    if which == "direction":
        if p.selective(record):
            body = dict(body)
            said["message_at"] = body.pop("message_at")
            require(stamp(record["started_at"]) <= stamp(said["message_at"]) <= stamp(said["at"]),
                    "invalid_selection_time")
        row = deliveries.direction(run, record, body, said)
    elif which == "preview":
        p.shape(body, {"decision", "output", "text", "render_id"})
        row = deliveries.screening(run, record, body, said)
    elif which == "final":
        fields = {"user_ref", "watched_all", "heard_all"} if p.selective(record) else set()
        p.shape(body, {"decision", "output", "text"} | fields)
        attempt = deliveries.master_record(run, record, *body["output"].split("/"))
        require(attempt.get("shown"), "delivery_required")
        if p.selective(record):
            silent = attempt["output_clocks"][0]["status"] == "missing"
            require(body["watched_all"] is True and (body["heard_all"] == "not_applicable" if silent
                    else body["heard_all"] is True), "final_playback_required")
            said.update(user_ref=ident(body["user_ref"]), watched_all=True, heard_all=body["heard_all"])
        row = p.acceptance(run, record, body["output"], said) | {"shown": attempt["shown"]}
    else:
        raise WorkflowIssue("blocked", "invalid_decision")
    record["approvals"].append(row)
    return {"decision": which, "stage": record["stage"], "director": record["director"]}


def action(run, body):
    from . import deliveries, profiles
    received_at = now()
    try:
        if body["action"] == "extract":
            return profiles.extract(run, body)
        publish = []
        with ExitStack() as stack, p.ledger(run, wait=True, publish=publish) as record:
            require(record["stage"] != "done", "already_done")
            if body["action"] == "brief":
                result = brief(run, record, body, stack, publish)
            elif body["action"] in p.PLAN_ACTIONS:
                from . import selection, playback, accounting
                require(p.selective(record) and record["brief"], "unsupported_contract")
                handler = {"listening_plan": selection.register, "source_review": selection.review,
                           "usage_delta": accounting.register,
                           "listening_batch": selection.batch, "quota": accounting.quota}.get(
                               body["action"], playback.action)
                result = handler(run, record, body)
            elif body["action"] in ("listen_returns", "listen_status"):
                from . import listening
                require(supports_story(record) and record["brief"], "unsupported_listening")
                if body["action"] == "listen_returns":
                    result = listening.record_returns(run, record, body)
                else:
                    p.shape(body, {"task"}, {"page"} if p.selective(record) else set())
                    result = listening.status(run, record, p.pick(record, ident(body["task"])))
                    if "page" in body:
                        page = body["page"]
                        require(type(page) is int and 0 <= page < max(1, (len(result["pending"]) + 11) // 12),
                                "invalid_listening_page")
                        result["pending"] = result["pending"][page * 12:(page + 1) * 12]
                        result["next_page"] = page + 1 if (page + 1) * 12 < result["pending_count"] else None
            elif body["action"] == "confirm_faces":
                result = deliveries.confirm_faces(run, record, body)
            elif body["action"] == "request":
                p.shape(body, {"id", "purpose", "text"})
                key = ident(body["id"])
                require(body["purpose"] == "interim" and record.get("active_edit"), "invalid_request")
                row = {"task": record["active_edit"], "text": p.words(body["text"], "text")}
                prior = record["requests"].setdefault(key, row | {"at": now()})
                require(prior | row == prior, "request_conflict")
                result = {"request_id": key}
            else:
                result = deliveries.confirm(run, record, body, received_at=received_at)
        # Commit delivery before reporting usage. Missing accounting must never hold a pair.
        if body["action"] == "confirm" and body["kind"] == "shown" and "pair_id" in body["value"]:
            try:
                result["pilot_metrics"] = p.pilot_metrics(record, body["value"]["pair_id"])
            except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
                result["pilot_metrics"] = "unknown"
        if (record["workshop_contract"] == PREVIEW_FIRST and body["action"] == "confirm"
                and body["kind"] == "shown" and body["profile"] == "balanced"
                and "render_id" in body["value"]):
            try:
                result["first_preview"] = p.first_preview(record)
            except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
                result["first_preview"] = "unknown"
        return {"status": "ready", **result}
    except WorkflowIssue:
        raise
    except Busy:
        raise WorkflowIssue("unknown", "request_in_progress") from None
    except ExecutionError as exc:
        raise WorkflowIssue("failed", "local_execution", message=str(exc), retryable=False) from None
    except OSError as exc:
        raise WorkflowIssue("failed", "local_io", errno=exc.errno,
                            retryable=exc.errno in (4, 11, 35, 60)) from None
    except (TypeError, AttributeError, ValueError, KeyError, ZeroDivisionError) as exc:
        raise WorkflowIssue("blocked", "invalid_request", error_type=type(exc).__name__) from None
    except WorkshopError as exc:
        raise WorkflowIssue("blocked", "invalid_request", message=str(exc)) from None
