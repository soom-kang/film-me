"""Owner-scoped listening plans. All source intervals are half-open integer PTS."""
import math
from collections import defaultdict
from fractions import Fraction

from . import coverage, library, listening, production as p
from .core import RATE, digest, direction_first, now, review_first, stable_digest
from .guard import merge, overlap, subtract
from .listening import require, reference


def sample(parts):
    """Split elapsed excluded sound, preserving gaps and each source clock."""
    length = sum((b - a) * base for _, a, b, base, _ in parts)
    if length <= 30:
        return [(key, a, b) for key, a, b, _, _ in parts]
    chosen, sources = [], set()
    for third in range(3):
        start, end = length * third / 3, length * (third + 1) / 3
        offset, candidates = Fraction(), []
        for order, (key, a, b, base, quiet) in enumerate(parts):
            low = max(a, a + math.floor((start - offset) / base))
            high = min(b, a + math.ceil((end - offset) / base))
            if low < high:
                candidates.append((key[0] in sources, not quiet, order, key, low, high, base))
            offset += (b - a) * base
        left = Fraction(10)
        for _, _, _, key, a, b, base in sorted(candidates):
            stop = min(b, a + math.ceil(left / base))
            chosen.append((key, a, stop))
            sources.add(key[0])
            left -= (stop - a) * base
            if left <= 0:
                break
    return chosen


def observations(record, task, book, draft):
    if direction_first(record) and task["profile"] in ("pilot", "micro"):
        groups = defaultdict(list)
        for row in coverage.shared_rows(record, task, book):
            groups[row["source"], row["track"]].append(row)
        for row in (draft or {}).get("ranges", []):
            groups[row["source"], row["track"]].append(row)
        return groups
    return coverage.records(record, draft)[0]


def analysis(record, book, task, allowed, groups, events, pictures):
    """A gap, a failed transcription and a missing audio track are distinct."""
    whole = listening.whole_scope(record, task["profile"])
    sparse = direction_first(record)
    focus = defaultdict(list)
    if sparse:
        for event in events:
            require(isinstance(event, dict) and isinstance(event.get("parts"), list), "invalid_event")
            for part in event["parts"]:
                require(isinstance(part, dict) and isinstance(part.get("source"), str)
                        and type(part.get("start_pts")) is int and type(part.get("end_pts")) is int,
                        "invalid_part")
                focus[part["source"]].append([part["start_pts"], part["end_pts"]])
    inputs = p.source_scope(task["inputs"])
    uncertain, refs = defaultdict(list), []
    for entry in book["sources"]:
        source = library.label(entry)
        if not library.current(book, source) or not whole and source not in inputs:
            continue
        for track, field in coverage.TRACKS.items():
            if not entry.get(field):
                continue
            limit = [part for row in record["limits"]["sources"] if row["source"] == entry["id"]
                     and row.get("track", track) == track for part in coverage.pts(entry, track, row["ranges"])]
            spans = subtract(coverage.pts(entry, track, "all" if whole else inputs[source][track]), limit)
            if sparse:
                if track == "sound":
                    spans = focus[source]
                elif whole:
                    # A working cut need not wait for every file. Adoption checks the inventory.
                    spans = pictures.get(source, [])
                if not spans:
                    continue
            seen = []
            for row in groups[source, track]:
                if row["method"] not in ("samples", "indirect", "mix"):
                    continue
                if track == "sound":
                    if not sparse and not row.get("analyzed"):
                        continue
                    if row.get("uncertain"):
                        uncertain[source].extend(row["spans"])
                if overlap(spans, row["spans"]):
                    refs.append(stable_digest([source, track, row["range_id"], row["evidence"],
                                               row["spans"], row.get("uncertain")]))
                seen.extend(row["spans"])
            if sparse:
                if track == "picture" and source in pictures:
                    require(overlap(pictures[source], seen), "analysis_required", source=source, track=track)
                if whole and track == "picture":
                    continue
                require(all(overlap([span], seen) for span in spans),
                        "analysis_required", source=source, track=track)
            else:
                require(not subtract(spans, seen), "analysis_required", source=source, track=track)
    require(all(k[1] is not None for k in allowed), "audio_stream_scope")
    return uncertain, refs


def candidate(run, record, task, book, edit):
    from . import observe, protected
    from types import SimpleNamespace
    target = SimpleNamespace()
    observe.inputs(run, record, task, book)
    observe.edit(SimpleNamespace(run=run), task, book, target, record=record, planning=True)
    require(digest(target.data) == edit, "edit_changed")
    # Bare plans omit composites, including layers that change which source is visible.
    bind_layers = direction_first(record) and target.has_composites
    plan = protected.open_direct(run, target.directory, target.data, bare=not bind_layers)
    protected.heed(plan, lambda entry, wanted: observe.within(target.scope, entry, wanted))
    used = defaultdict(list)
    for source, track, span in coverage.used_tracks(plan, 0, plan.frames):
        used[source, track].append(span)
    return used, plan


def sampled_ms(groups, allowed):
    seconds = 0
    for (source, _), spec in allowed.items():
        spans = [span for row in groups[source, "sound"] if row["method"] in ("indirect", "mix")
                 for span in row["spans"]]
        seconds += sum((b - a) * Fraction(spec["time_base"])
                       for a, b in overlap(spans, spec["spans"]))
    return round(seconds * 1000)


def original_exchange(plan, parts, *, creative=False):
    """An unconfirmed exchange may be omitted or kept whole in sync, never quoted."""
    from .edit import acting, shown_throughout
    windows = []
    for part in parts:
        source = part["source"]
        lo, hi = part["start_pts"], part["end_pts"]
        base = Fraction(part["time_base"])
        clips = [clip for clip in plan.clips if library.label(clip.entry) == source
                 and clip.pts[0] < hi and lo < clip.pts[1]]
        start, end = lo * base, hi * base
        pictures = [c for c in plan.cuts if library.label(c.entry) == source
                    and c.begin < end and start < c.end]
        if not clips and not pictures:
            continue
        require(len(clips) == len(pictures) == 1, "original_exchange_required")
        clip = clips[0]
        shift = clip.place - clip.begin
        a, b = start + shift, end + shift
        require(clip.begin <= start < end <= clip.end and not clip.mutes
                and any(library.label(c.entry) == source and c.speed == 1
                        and not hasattr(c, "clock_map") and c.begin <= start and end <= c.end
                        and abs(c.place - c.begin - shift) <= Fraction(1, plan.fps)
                        and shown_throughout(plan, c, math.ceil(a * plan.fps), math.ceil(b * plan.fps))
                        for c in pictures), "original_exchange_required")
        treatments = (*plan.captions, *plan.diary, *plan.reactions, *plan.accents,
                      *plan.overlays, *plan.decorations)
        if creative:
            # Keep spoken text and sound cues outside an unheard exchange.
            treatments = (*plan.captions, *plan.diary, *plan.titles, *plan.overlays, *plan.decorations,
                          *(item for item in plan.accents if item.role == "accent"))
            require(not any(other is not clip and other.s0 < b * RATE and a * RATE < other.s1
                            for other in (*plan.clips, *plan.sfx)),
                    "unconfirmed_sound")
        require(not acting(plan, a * plan.fps, b * plan.fps)
                and not any(c.f0 < b * plan.fps and a * plan.fps < c.f1 for c in treatments),
                "unconfirmed_caption")
        windows.append((a, b))
    if windows:
        require(len(windows) == len(parts) and all(abs(b - c) <= Fraction(1, plan.fps)
                for (_, b), (c, _) in zip(windows, windows[1:])), "original_exchange_required")


def check_originals(plan, events, preserved):
    creative = {e["id"] for e in events if "creative_ref" in e}
    if not preserved and not creative:
        return
    for component in linked_events(events):
        if component.intersection(creative):
            require(component.issubset(creative), "linked_context_required")
            if plan is not None:
                original_exchange(plan, [part for e in events if e["id"] in component
                                         for part in e["parts"]], creative=True)
        if component.intersection(preserved):
            require(component.issubset(preserved), "linked_context_required")
            if plan is not None:
                original_exchange(plan, [part for e in events if e["id"] in component for part in e["parts"]])


def linked_events(events):
    """Use the same bidirectional components for scope expansion and edit readiness."""
    graph = {event["id"]: {reference(link) for link in event["links"]} for event in events}
    for name, linked in graph.items():
        require(linked <= graph.keys(), "unknown_link")
        for peer in linked:
            graph[peer].add(name)
    unseen = set(graph)
    while unseen:
        component = {unseen.pop()}
        frontier = list(component)
        while frontier:
            near = graph[frontier.pop()] & unseen
            frontier.extend(near)
            unseen.difference_update(near)
            component.update(near)
        yield component


def retain_risks(prior, allowed, covered, used, book):
    """Dropping a whole exchange is safe. Reusing its picture still requires context."""
    by_id = {e["id"]: e["parts"] for e in prior["events"]}
    for linked in linked_events(prior["events"]):
        if linked.isdisjoint(prior["expanded"]):
            continue
        retained = []
        needed = False
        for name in linked:
            for part in by_id[name]:
                source = part["source"]
                key = source, part["stream"]
                original = [[part["start_pts"], part["end_pts"]]]
                spans = overlap(original, allowed.get(key, {}).get("spans", []))
                retained.append((spans, covered[key]))
                needed |= bool(overlap(spans, covered[key]))
                if used.get((source, "picture")):
                    entry = library.find(book, source.split("/")[0])
                    ratio = Fraction(entry["video"]["time_base"]) / Fraction(part["time_base"])
                    picture = [[a * ratio, b * ratio] for a, b in used[source, "picture"]]
                    visible = overlap(original, picture)
                    require(not subtract(visible, spans), "linked_context_required")
                    needed |= bool(visible)
        if needed:
            require(all(not subtract(spans, known) for spans, known in retained), "linked_context_required")


def preserve_exchanges(prior, rows, components):
    """A revised partition must keep each flagged exchange connected on the source clock."""
    old = {event["id"]: event["parts"] for event in prior["events"]}
    protected = defaultdict(list)
    for group, linked in enumerate(linked_events(prior["events"])):
        if linked.isdisjoint(prior["expanded"]):
            continue
        for name in linked:
            for part in old[name]:
                protected[part["source"], part["stream"]].append(
                    (part["start_pts"], part["end_pts"], group))
    mapped = {}
    for name, key, start, end, _ in rows:
        for a, b, group in protected[key]:
            if a < end and start < b:
                require(mapped.setdefault(group, components[name]) == components[name],
                        "linked_context_required")


def local_report(run, record, book, task):
    """Count only the current Director's scoped evidence until adoption."""
    if record["brief"]["source_mode"] == "local":
        return coverage.read_report(run, task, draft=True, record=record, book=book)


def scoped_limits(record, task):
    limits = record["limits"]
    if not direction_first(record):
        return stable_digest(limits)
    sources = {row["source"].split("/")[0] for row in [*task["inputs"], *p.leaned(task)]}
    return stable_digest([limits["external"], limits["models"],
                          [row for row in limits["sources"] if row["source"] in sources]])


def register(run, record, body):
    from . import workflow
    p.shape(body, {"id", "task", "revision", "events"}, {"edit", "no_audio_reason"})
    key, mark = reference(body["id"]), stable_digest(body)
    requests = record.setdefault("plan_requests", {})
    if key in requests:
        require(requests[key]["digest"] == mark, "plan_conflict")
        return requests[key]["result"]
    task = p.pick(record, reference(body["task"]))
    workflow.live(record, task)
    affected = {task["id"]}
    if task.get("profile") == "pilot":
        affected.update(peer["id"] for peer in record["tasks"] if peer.get("profile") == "pilot"
                        and peer.get("pair_id") == task["pair_id"] and not peer["expired"])
    for listener in p.waiting(record):
        pending = listener.get("listening_batch", {})
        if affected.intersection(pending.get("plans", {})):
            require(not set(pending["issued"]).difference(
                r["evidence_id"] for r in listener.get("listening_returns", {}).values()),
                "resolve_batch_before_revision")
    history = task.setdefault("listening_plans", [])
    require(type(body["revision"]) is int and body["revision"] == len(history), "plan_conflict")
    book = library.load_book(run)
    allowed = listening.scope(record, book, task["profile"], task["inputs"])
    draft = local_report(run, record, book, task)
    groups = observations(record, task, book, draft)
    sparse = direction_first(record)
    events = body["events"]
    require(isinstance(events, list) and (events or (sparse or not allowed) and body.get("no_audio_reason")),
            "events_required")
    if not events:
        p.words(body["no_audio_reason"], "no_audio_reason")
    pilot = task["profile"] in ("pilot", "micro")
    common = listening.scope({**record, "brief": {**record["brief"], "listening_scope": "pilot"}},
                             book, "pilot", task["inputs"]) if pilot else allowed
    used, cut = candidate(run, record, task, book, body["edit"]) if "edit" in body else ({}, None)
    local = record["brief"]["source_mode"] == "local"
    pictures = {source: merge(spans) for (source, track), spans in used.items() if sparse and track == "picture"}
    uncertain, refs = analysis(record, book, task, allowed, groups, events, pictures)
    prior_plans = list(history)
    if sparse and task["profile"] != "pilot":
        # Expiration revokes evidence, never the obligation to preserve a known exchange.
        # Carry only timing constraints from the chosen session, including interrupted edits.
        micro = task["profile"] == "micro"
        session = task["session"] if micro else record["director"]
        for previous in record["tasks"]:
            if previous is task:
                break
            if micro and previous.get("pair_id") != task["pair_id"]:
                continue
            if (previous.get("role") == "director" and session and previous.get("session") == session
                    and previous.get("listening_plans")):
                prior_plans.extend(previous["listening_plans"])
        prior_plans = list({plan["shared"]: plan for plan in prior_plans if plan["expanded"]}.values())
    previous_risk, previous_creative = defaultdict(list), defaultdict(list)
    for prior in prior_plans:
        for event in prior["events"]:
            for part in event["parts"]:
                if "creative_ref" in event:
                    previous_creative[part["source"]].append([part["start_pts"], part["end_pts"]])
                elif event["id"] in prior["expanded"] or part["kind"] == "risk":
                    previous_risk[part["source"]].append([part["start_pts"], part["end_pts"]])
    covered, ids, active, expanded = defaultdict(list), set(), set(), set()
    rows = []
    contextual = defaultdict(list)
    preserved = set()
    for event in events:
        require(isinstance(event, dict), "invalid_event")
        options = {"expand", "context_ref"} if local else {"expand"}
        if sparse:
            options.add("original_ref")
        if review_first(record):
            options.add("creative_ref")
        p.shape(event, {"id", "parts", "links"}, options)
        eid = reference(event["id"])
        require(eid not in ids and isinstance(event["parts"], list) and event["parts"]
                and isinstance(event["links"], list), "invalid_event")
        ids.add(eid)
        if "creative_ref" in event:
            reference(event["creative_ref"])
            require(not {"context_ref", "original_ref", "expand"}.intersection(event), "context_not_applicable")
            expanded.add(eid)
        if "original_ref" in event:
            reference(event["original_ref"])
            require("context_ref" not in event, "context_not_applicable")
            preserved.add(eid)
            expanded.add(eid)
        # A second look can resolve incidental non-speech, never a declared risk or full listening.
        incidental = "context_ref" in event
        if incidental:
            reference(event["context_ref"])
            require(record["brief"]["listening_policy"] == "selective" and "expand" not in event,
                    "context_not_applicable")
        if event.get("expand"):
            p.words(event["expand"], "expand")
            expanded.add(eid)
        for part in event["parts"]:
            require(isinstance(part, dict) and type(part.get("quiet", False)) is bool, "invalid_part")
            p.shape(part, {"source", "stream", "time_base", "start_pts", "end_pts", "reason", "kind"},
                    {"quiet"})
            k = part["source"], part["stream"]
            a, b = part["start_pts"], part["end_pts"]
            require(isinstance(k[0], str) and type(k[1]) is int and k in allowed
                    and allowed[k]["time_base"] == part["time_base"]
                    and type(a) is type(b) is int and a < b and part["kind"] in ("candidate", "risk", "exclude")
                    and not subtract([[a, b]], allowed[k]["spans"])
                    and not overlap(covered[k], [[a, b]]), "invalid_part")
            p.words(part["reason"], "reason")
            covered[k].append([a, b])
            risk = part["kind"] == "risk" or overlap([[a, b]], previous_risk[k[0]])
            if "creative_ref" in event:
                require(part["kind"] == "candidate" and not risk, "creative_risk_requires_review")
            elif overlap([[a, b]], previous_creative[k[0]]):
                # Switching from inferred intent to an ordinary exchange requires playback.
                risk = True
            require(not incidental or not risk, "context_not_applicable")
            unclear = overlap([[a, b]], uncertain[k[0]])
            if incidental:
                contextual[k[0]].extend(unclear)
            elif risk or unclear:
                expanded.add(eid)
            if k in common and overlap([[a, b]], common[k]["spans"]):
                active.add(eid)
            rows.append((eid, k, a, b, part))
    if not sparse:
        require(all(not subtract(spec["spans"], covered[k]) for k, spec in allowed.items()), "event_gap")
    check_originals(cut, events, preserved)
    components = {}
    for group, component in enumerate(linked_events(events)):
        components.update(dict.fromkeys(component, group))
        if not component.isdisjoint(active):
            active.update(component)
    # A limit on unrelated material must not detach a reply. Only surviving PTS overlap.
    if sparse:
        for prior in prior_plans:
            retain_risks(prior, allowed, covered, used, book)
            preserve_exchanges(prior, rows, components)
    elif history:
        preserve_exchanges(history[-1], rows, components)
    full = record["brief"]["listening_policy"] == "full"
    if full:
        active = ids
    for (source, track), spans in used.items():
        if track == "sound":
            require(not subtract(spans, [s for k in covered if k[0] == source for s in covered[k]]),
                    "used_outside_scope")
    needs = (verified_windows(rows, active, allowed, used, full, expanded)
             if record["brief"]["source_mode"] == "verified" else [])
    limits = scoped_limits(record, task)
    shared = stable_digest([events, sorted(expanded), limits if sparse else record["limits"],
                            listening.scope_id(allowed)])
    if task["profile"] == "pilot":
        for peer in record["tasks"]:
            if (peer is not task and peer.get("profile") == task["profile"] and peer.get("pair_id") == task["pair_id"]
                    and peer.get("listening_plans") and not peer["expired"]):
                previous = peer["listening_plans"][-1]
                if previous["shared"] != shared:
                    require(not peer["adopted"], "common_plan_frozen")
                    peer["common_pending"] = shared
                else:
                    peer.pop("common_pending", None)
        task.pop("common_pending", None)
    touched = set()
    for eid, k, a, b, part in rows:
        source = k[0]
        entry = library.find(book, source.split("/")[0])
        sound_base = Fraction(part["time_base"])
        if (overlap([[a, b]], used.get((source, "sound"), [])) or any(
                c * Fraction(entry["video"]["time_base"]) < b * sound_base
                and d * Fraction(entry["video"]["time_base"]) > a * sound_base
                for c, d in used.get((source, "picture"), []))):
            touched.add(eid)
    require(touched <= active or not pilot, "event_outside_pilot")
    plan = dict(touched=sorted(touched), revision=len(history) + 1, policy=record["brief"]["listening_policy"],
                scope=listening.scope_id(allowed), events=events, expanded=sorted(expanded), active=sorted(active),
                shared=shared, limits=limits, needs=needs, analysis=refs,
                edit=body.get("edit"), no_audio_reason=body.get("no_audio_reason"))
    if sparse:
        plan["pictures"] = pictures
        plan["original_events"] = sorted(preserved)
        if review_first(record):
            plan["creative_events"] = sorted(e["id"] for e in events if "creative_ref" in e)
        plan["sampled_ms"] = sampled_ms(groups, allowed)
    if contextual:
        plan["context_spans"] = {source: merge(parts) for source, parts in contextual.items()}
    if draft and draft["ranges"]:
        plan["draft_analysis"] = True
    plan["basis"] = stable_digest(plan)
    history.append(plan)
    result = dict(revision=plan["revision"], basis=plan["basis"], expanded=plan["expanded"])
    requests[key] = {"digest": mark, "result": result}
    return result


def verified_windows(rows, active, allowed, used, full, expanded):
    """Compute transfer windows only for an explicit verified source route."""
    essential, required, samples = defaultdict(list), defaultdict(list), defaultdict(list)
    for eid, k, a, b, part in rows:
        if eid not in active:
            continue
        base = Fraction(part["time_base"])
        margin = math.ceil(3 / base)
        spans = [[a, b]] if full or eid in expanded or part["kind"] != "exclude" else []
        spans += overlap([[a, b]], used.get((k[0], "sound"), []))
        for low, high in spans:
            for start, end in allowed[k]["spans"]:
                if start <= low < high <= end:
                    context = [max(start, low - margin), min(end, high + margin)]
                    essential[k].append(context)
                    required[eid, k].append(context)
    pending_parts = defaultdict(list)
    for eid, k, a, b, part in rows:
        if eid not in active:
            continue
        required[eid, k].extend(overlap([[a, b]], essential[k]))
        for low, high in subtract([[a, b]], essential[k]):
            pending_parts[eid].append((k, low, high, Fraction(part["time_base"]), part.get("quiet") is True))
    for eid, parts in pending_parts.items():
        for k, a, b in sample(parts):
            required[eid, k].append([a, b])
            samples[eid, k].append([a, b])
    return [{"event": eid, "source": k[0], "stream": k[1], "time_base": allowed[k]["time_base"],
              "spans": merge(spans), "samples": samples[eid, k]}
             for (eid, k), spans in required.items()]


def required(plan, events=None):
    result = {}
    for row in plan["needs"]:
        if events is not None and row["event"] not in events:
            continue
        k = row["source"], row["stream"]
        spec = result.setdefault(k, {"time_base": row["time_base"], "spans": []})
        spec["spans"].extend(row["spans"])
    for spec in result.values():
        spec["spans"] = merge(spec["spans"])
    return result


def current(record, task, allowed):
    history = task.get("listening_plans")
    require(history and not task.get("common_pending"), "listening_plan_required")
    plan = history[-1]
    require(plan["scope"] == listening.scope_id(allowed) and plan["limits"] == scoped_limits(record, task)
            and plan["policy"] == record["brief"]["listening_policy"], "basis_changed")
    return plan


def check_analysis(record, book, task, allowed, plan, groups):
    """Recheck source analysis and paired scope before both disclosure and edit decisions."""
    uncertain, refs = analysis(record, book, task, allowed, groups, plan["events"],
                               plan.get("pictures", {}))
    require(set(plan["analysis"]) <= set(refs), "analysis_changed")
    for event in plan["events"]:
        if event["id"] not in plan["expanded"]:
            for part in event["parts"]:
                source = part["source"]
                unclear = overlap([[part["start_pts"], part["end_pts"]]], uncertain[source])
                resolved = plan.get("context_spans", {}).get(source, []) if "context_ref" in event else []
                require(not subtract(unclear, resolved), "analysis_changed")
    if task["profile"] == "pilot" and not task["adopted"]:
        peers = [peer for peer in record["tasks"] if peer is not task and not peer["expired"]
                 and peer.get("profile") == "pilot" and peer.get("pair_id") == task["pair_id"]
                 and (peer["adopted"] or peer["state"] in p.OPEN)]
        require(len(peers) == 1 and not peers[0].get("common_pending") and peers[0].get("listening_plans")
                and peers[0]["listening_plans"][-1]["shared"] == plan["shared"], "common_plan_required")


def local_events(plan):
    """Review uncertain exchanges as a whole. Ordinary analysis never becomes a hearing receipt."""
    active = set(plan["active"])
    if plan["policy"] == "full":
        return active
    flagged = set(plan["expanded"])
    for component in linked_events(plan["events"]):
        if not component.isdisjoint(flagged):
            flagged.update(component)
    return (active & flagged).difference(plan.get("original_events", []), plan.get("creative_events", []))


def review_key(record, plan, event):
    if direction_first(record):
        linked = next(group for group in linked_events(plan["events"]) if event in group)
        parts = sorted((e["id"], sorted((p["source"], p["stream"], p["time_base"], p["start_pts"],
                                         p["end_pts"]) for p in e["parts"]))
                       for e in plan["events"] if e["id"] in linked)
        aliases = {source.split("/")[0] for _, spans in parts for source, *_ in spans}
        revisions = record.get("source_limit_revisions", {})
        epochs = sorted((alias, revisions.get(alias, 0)) for alias in aliases)
        return stable_digest([parts, epochs, record["owner"], record["limits"]["external"], event])
    # Share an identical source review across the two blind edits, never across a new scope.
    return stable_digest([plan["shared"], plan["policy"], record.get("limit_revision", 0), event])


def pending_local(record, plan):
    reviews = record.get("source_reviews", {})
    return sorted(e for e in local_events(plan) if review_key(record, plan, e) not in reviews)


def review(run, record, body):
    """Record explicit local playback reports separately from tool-confirmed AI hearing."""
    p.shape(body, {"task", "basis", "items"})
    require(record["brief"]["source_mode"] == "local", "wrong_audio_mode")
    task = p.pick(record, reference(body["task"]))
    result = listening.status(run, record, task)
    require(result["basis"] == body["basis"], "basis_changed")
    plan = task["listening_plans"][-1]
    events = local_events(plan)
    require(isinstance(body["items"], list) and body["items"], "review_required")
    saved = record.setdefault("source_reviews", {})
    checked = set()
    for item in body["items"]:
        p.shape(item, {"event", "user_ref", "note_ref", "heard_all"})
        event = reference(item["event"])
        require(event in events and event not in checked and item["heard_all"] is True, "invalid_review")
        checked.add(event)
        key = review_key(record, plan, event)
        proof = dict(user_ref=reference(item["user_ref"]), note_ref=reference(item["note_ref"]),
                     owner=record["owner"], event=event)
        require(saved.setdefault(key, proof) == proof, "review_conflict")
    p.recheck(run, record, [part["source"] for event in plan["events"] if event["id"] in checked
                            for part in event["parts"]])
    return {"reviewed": sorted(checked), "remaining": pending_local(record, plan)}


def local_status(record, plan, allowed):
    missing = pending_local(record, plan)
    states = {event: "ready" for event in plan["active"]}
    for component in linked_events(plan["events"]):
        if not component.isdisjoint(missing):
            states.update(dict.fromkeys(component, "review"))
    pending = [{"event": e, "reason": "local_playback_required"} for e in missing]
    duration = sum((b-a) * Fraction(spec["time_base"]) for spec in allowed.values() for a, b in spec["spans"])
    extra = {}
    if direction_first(record):
        extra = dict(original_events=plan["original_events"], sampled_ms=plan["sampled_ms"])
        if review_first(record):
            extra["creative_events"] = plan["creative_events"]
    return dict(status="review" if missing else "ready", reason="local_playback_required" if missing else None,
                mode="local", basis=plan["basis"], revision=plan["revision"], events=states,
                analyzed_ms=plan.get("sampled_ms", round(duration * 1000)), **extra, verified_heard_ms=0, pending=pending,
                pending_count=len(pending), reviewed_events=len(local_events(plan)) - len(missing))


def status(record, book, task, allowed, draft, *, final=False):
    plan = current(record, task, allowed)
    if task["adopted"] and task["profile"] in ("pilot", "micro"):
        draft = task.get("coverage")
    if plan.get("draft_analysis") and not task["adopted"]:
        require(draft and draft["ranges"], "analysis_required")
    groups = observations(record, task, book, draft)
    check_analysis(record, book, task, allowed, plan, groups)
    if final:
        require(plan["edit"], "edit_plan_required")
    if record["brief"]["source_mode"] == "local":
        return local_status(record, plan, allowed)
    # One immutable ledger view per evaluation. Never reuse eligibility after a grant changes.
    available = listening.routes(record, book)
    result = listening.summary(record, book, required(plan), groups=groups, available=available)
    total = listening.summary(record, book, allowed, groups=groups, available=available)
    by_event = defaultdict(list)
    for row in plan["needs"]:
        by_event[row["event"]].append(row)
    states = {}
    for event in plan["active"]:
        needs = required({"needs": by_event[event]})
        states[event] = listening.summary(record, book, needs, groups=groups, available=available)["status"]
    # A question and its linked reply must both be ready before a partial edit can use either.
    for component in linked_events(plan["events"]):
        if component.isdisjoint(states):
            continue
        statuses = {states[name] for name in component}
        value = "blocked" if "blocked" in statuses else "review" if "review" in statuses else "ready"
        states.update(dict.fromkeys(component, value))
    result.update(basis=plan["basis"], revision=plan["revision"], events=states,
                  required_ms=result["allowed_ms"], missing_required_ms=result["missing_ms"],
                  allowed_ms=total["allowed_ms"], analyzed_ms=total["allowed_ms"],
                  heard_ms=total["heard_ms"], replay_ms=total["replay_ms"], unheard_ms=total["missing_ms"])
    result["mode"] = "verified"
    return result


def batch_plans(record, book, bases, event):
    """One live request may depend on the other Pilot's sealed, read-only evidence."""
    from . import workflow
    groups = coverage.records(record)[0]
    plans = []
    for name, basis in bases.items():
        director = p.pick(record, reference(name))
        require(director["role"] == "director" and not director["expired"]
                and not director.get("paused"), "task_expired")
        if director["profile"] == "pilot":
            pair = {t["id"] for t in record["tasks"] if t.get("profile") == "pilot"
                    and t.get("pair_id") == director["pair_id"] and not t["expired"]
                    and (t["adopted"] or t["state"] in p.OPEN)}
            require(len(pair) == 2 and pair == bases.keys(), "common_plan_required")
        allowed = listening.scope(record, book, director["profile"], director["inputs"])
        plan = current(record, director, allowed)
        require(plan["basis"] == basis and event in plan["active"], "batch_expired")
        if director["adopted"]:
            edit = record["edits"].get(director["output"], {})
            require(director["profile"] == "pilot" and director["state"] == "completed"
                    and edit.get("task") == name and not edit.get("expired")
                    and director["listening_basis"] == basis
                    and director["edit_digest"] == edit["digest"] == plan["edit"], "batch_expired")
        else:
            workflow.live(record, director)
            plans.append(plan)
        check_analysis(record, book, director, allowed, plan, groups)
    require(plans, "batch_expired")
    return plans


def batch(run, record, body):
    """Reserve at most twelve windows within one event. Never infer hearing from a reservation."""
    p.shape(body, {"task", "plans", "event", "id"})
    listener = p.pick(record, reference(body["task"]))
    require(record["brief"]["source_mode"] == "verified", "wrong_audio_mode")
    require(listener["state"] in ("assigned", "running") and listening.eligible(record, listener)
            and not listener.get("paused"), "inactive_listener")
    book = library.load_book(run)
    key, eid = reference(body["id"]), reference(body["event"])
    prior = listener.get("listening_batch")
    if prior and prior["id"] == key:
        live_batch(record, listener)
        require(prior["request"] == stable_digest(body), "batch_conflict")
        return prior
    require(key not in listener.get("retired_batches", []), "batch_conflict")
    require(isinstance(body["plans"], dict) and body["plans"], "listening_plan_required")
    needs = {}
    for plan in batch_plans(record, book, body["plans"], eid):
        for k, spec in required(plan, {eid}).items():
            saved = needs.setdefault(k, {**spec, "spans": []})
            saved["spans"] = merge(saved["spans"] + spec["spans"])
    summary = listening.summary(record, book, needs)
    rows, registered = [], []
    for gap in summary["pending"]:
        if gap["reason"] != "listen_required":
            continue
        source = gap["source"]
        base = Fraction(gap["time_base"])
        require(int(30 / base) > 0, "invalid_clock")
        returns = [[r["start_pts"], r["end_pts"]] for r in listener.get("listening_returns", {}).values()
                   if r["source"] == source and r["stream"] == gap["stream"]]
        for a, b in overlap([[gap["start_pts"], gap["end_pts"]]], returns):
            registered.append(dict(source=source, stream=gap["stream"], start_pts=a, end_pts=b))
        for a, b in subtract([[gap["start_pts"], gap["end_pts"]]], returns):
            while a < b and len(rows) < 12:
                zero = library.origin(library.find(book, source.split("/")[0]))
                start_ms = math.floor((a * base - zero) * 1000)
                end = min(b, math.floor((zero + Fraction(start_ms + 30000, 1000)) / base))
                require(a < end, "invalid_clock")
                end_ms = math.ceil((end * base - zero) * 1000)
                rows.append(dict(source=source, stream=gap["stream"], time_base=gap["time_base"],
                                 start_pts=a, end_pts=end, from_ms=start_ms, to_ms=end_ms,
                                 window_id=stable_digest([key, listener["request"], source, a, end])[:32]))
                a = end
    if prior:
        require(not set(prior["issued"]).difference(
            r["evidence_id"] for r in listener.get("listening_returns", {}).values()), "batch_pending")
        listener.setdefault("retired_batches", []).append(prior["id"])
    entry = dict(id=key, event=eid, task=listener["id"], plans=body["plans"], request=stable_digest(body),
                 cursor=len(listener.get("listening_returns", {})), windows=rows, issued=[], registered_pending=registered, at=now(),
                 pending_ms=summary["missing_ms"])
    listener["listening_batch"] = entry
    return entry


def window(record, task, entry, begin, end):
    from . import session
    session.worker(record, task)
    session.audio_route(record, task, task["audio_tool"])
    batch = task.get("listening_batch")
    require(batch, "batch_required")
    live_batch(record, task)
    selected = [row for row in batch["windows"] if row["source"] == library.label(entry)
                and row["stream"] == entry["audio"]["stream"] and (begin, end) == (row["from_ms"], row["to_ms"])]
    require(len(selected) == 1, "outside_batch")
    not_issued = next((w for w in batch["windows"] if w["window_id"] not in batch["issued"]), None)
    require(selected[0]["window_id"] in batch["issued"] or selected[0] == not_issued, "out_of_order")
    return selected[0]


def live_batch(record, task):
    batch = task.get("listening_batch")
    require(batch and not task.get("paused") and task["state"] in ("assigned", "running")
            and listening.eligible(record, task), "batch_required")
    batch_plans(record, library.load_book(record["run"]), batch["plans"], batch["event"])


def remaining(record):
    needs = {}
    local = record["brief"]["source_mode"] == "local"
    book = library.load_book(record["run"])
    found = False
    for task in record["tasks"]:
        if task["expired"] or task["role"] != "director" or not (task["adopted"] or task["state"] in p.OPEN):
            continue
        if record.get("director") and task["id"] != record.get("active_edit"):
            continue
        if not task.get("listening_plans") or task.get("common_pending"):
            return None
        plan = task["listening_plans"][-1]
        if plan["limits"] != scoped_limits(record, task):
            return None
        found = True
        if local:
            if pending_local(record, plan):
                return None
            continue
        for k, spec in required(plan).items():
            saved = needs.setdefault(k, {**spec, "spans": []})
            saved["spans"] = merge(saved["spans"] + spec["spans"])
    if not found:
        return None
    if local:
        return {"seconds": 0, "windows": 0}
    summary = listening.summary(record, book, needs)
    return dict(seconds=summary["missing_ms"] / 1000,
                windows=sum(math.ceil((gap["end_pts"] - gap["start_pts"]) * Fraction(gap["time_base"]) / 30)
                            for gap in summary["pending"]))
