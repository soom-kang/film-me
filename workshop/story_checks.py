"""팔레트 3과 4의 실제 편집 시계에서 인계와 출력별 확인 지점을 만든다."""

import itertools
import math
import re
from collections import defaultdict
from fractions import Fraction

from . import coverage, edit, library, production
from .core import RATE, WorkflowIssue, WorkshopError, direction_first, digest, inside, nearest, read_bytes, stable_digest
from .guard import merge, overlap, subtract

SAMPLES = RATE // 25
VISIT = {"visit_id", "event_id", "cut_id", "arrival_frame", "disclosure",
         "name_ref", "address_ref", "pin_id", "reason"}
BEAT = {"sequence_id", "event_id", "beat_id", "cut_id", "source_refs", "frames", "focus",
        "choice", "items", "return_frame", "next_cut_id", "reason", "audio_cues", "audio_reason"}
CUE = {"clip_id", "source_ref", "start_pts", "end_pts", "time_base", "purpose"}
TEXT = {"caption", "kinetic", "title", "diary", "accent", "location", "reaction"}


def need(ok, subject=None):
    if not ok:
        raise WorkflowIssue("review", "story_reference_required", **(
            {"item_id": subject} if isinstance(subject, str) and subject.isprintable() else {}))


def named(value):
    return isinstance(value, str) and value.isprintable() and bool(value.strip())


def frames(value, end):
    return (isinstance(value, list) and len(value) == 2 and type(value[0]) is type(value[1]) is int
            and 0 <= value[0] < value[1] <= end)


def frame_span(a, b):
    return [a // SAMPLES, (b + SAMPLES - 1) // SAMPLES]


def target(owner, kind, cut, ref, phase, windows, method="visual"):
    windows = merge(windows)
    need(windows, cut)
    row = {"owner_id": owner, "kind": kind, "cut_id": cut, "ref": ref, "phase": phase,
           "windows": windows, "method": method}
    row["target_id"] = "sc" + stable_digest(list(row.values()))[:30]
    return row


def visible_cut(plan, frame):
    layers = edit.visible(plan, min(max(0, frame), plan.frames - 1))
    return layers[-1].id if layers else None


def camera(plan, cut, hidden):
    """A return to the base pose closes one camera cue, even within a single cut."""
    invisible = [*hidden]
    edges = {cut.f0, cut.f1, *edit.scene_edges(plan)}
    edges.update(f for c in plan.cuts for f in (c.f0, c.f1) if cut.f0 < f < cut.f1)
    for a, b in itertools.pairwise(sorted(f for f in edges if cut.f0 <= f <= cut.f1)):
        if not any(layer is cut for layer in edit.visible(plan, a)):
            invisible.append([a, b])
    base = (1, 0.5, 0.5)
    last = base
    before, moving, held, returning = [], [], [], []
    for n in range(cut.f0, cut.f1):
        current = edit.zoom_at(cut.zoom, (n - cut.f0) * 40)
        if current == last == base:
            continue
        if current != last:
            if n and last == base:
                before.append([n - 1, n])
            (returning if current[0] < last[0] else moving).append([n, n + 1])
        else:
            held.append([n, n + 1])
        last = current
        if current != base and n + 1 < cut.f1:
            continue
        for a, b in merge(moving + returning):
            if b - a == 1 and a:
                before.append([a - 1, a])
        if current != base and cut.f1 < plan.frames:
            returning.append([cut.f1, cut.f1 + 1])
        phases = {phase: subtract(parts, invisible) for phase, parts in
                  (("before", before), ("motion", moving), ("read", held), ("return", returning))}
        changes = overlap(phases["motion"] + phases["return"], [[cut.f0, cut.f1]])
        if changes:
            yield [changes[0][0], max(b for _, b in changes + phases["read"])], phases
        before, moving, held, returning = [], [], [], []


def catalog(plan):
    """Resolve a cue once. Requirements, handoff and interim extracts use the same windows."""
    if hasattr(plan, "story_items"):
        return plan.story_items
    result = []
    hidden = edit.covered_ranges(plan)

    def add(kind, cut, span, ref, phases, method="visual", **attrs):
        phases = {name: wins for name, wins in phases.items() if wins}
        result.append({"kind": kind, "cut_id": cut, "frames": span, "ref": ref,
                       "phases": phases, "method": method, **attrs})

    for item in plan.captions:
        ref = {"item_id": item.id}
        if hasattr(item, "phrases"):
            read = overlap(item.shown, [[item.settled, item.f1]])
            if item.emphasis:
                add("caption", item.cut, [item.f0, item.f1], ref, {"read": read})
            add("kinetic", item.cut, [item.f0, item.f1], ref, {"motion": item.moving, "read": read})
            continue
        if item.emphasis:
            add("caption", item.cut, [item.f0, item.f1], ref, {"read": item.shown})
        if item.motion:
            add("kinetic", item.cut, [item.f0, item.f1], ref,
                {"motion": item.moving, "read": subtract(item.shown, item.moving)})
    for item in (*plan.titles, *plan.diary):
        kind = "location" if item.pin else "diary" if item in plan.diary else "title"
        settled = item.f0 + (math.ceil(item.motion[-1][0] / 40) if item.motion else 0)
        add(kind, item.cut, [item.f0, item.f1], {"item_id": item.id},
            {"motion": overlap(item.shown, [[item.f0, settled]]),
             "read": overlap(item.shown, [[settled, item.f1]])})
    for item in plan.accents:
        add("accent", item.cut, [item.f0, item.f1], {"item_id": item.id},
            {"motion": item.moving, "read": item.read})
    for item in plan.reactions:
        add("reaction", item.cut, [item.f0, item.f1], {"item_id": item.id},
            {"motion": item.shown}, reaction_kind=item.kind)
    cuts = sorted(plan.cuts, key=lambda c: (c.f0, c.order))
    for cut in cuts:
        if hasattr(cut, "retime"):
            first = cut.f0 + cut.retime["at_ms"] // 40
            last = first + cut.retime["duration_ms"] // 40
            need(edit.shown_throughout(plan, cut, first - 1, last + 1)
                 and not overlap(hidden, [[first - 1, last + 1]]), cut.id)
            span = [first, last + 1]
            add("retime", cut.id, span, {"frames": span}, {"before": [[first - 1, first]],
                "motion": [[first, last]], "return": [[last, last + 1]]})
        if cut.zoom:
            cues = list(camera(plan, cut, hidden))
            for span, phases in cues:
                add("zoom", cut.id, span, {"frames": span}, phases)
        if cut.under:
            interval = [cut.f0, cut.under.f1]
        elif cut.fade_in:
            interval = [cut.f0, min(cut.f1, cut.f0 + cut.fade_in)]
        elif cut.f0 and visible_cut(plan, cut.f0 - 1) != cut.id:
            interval = [cut.f0, cut.f0 + 1]
        else:
            interval = None
        if interval and any(c is cut for c in edit.visible(plan, cut.f0)):
            a, b = interval
            add("transition", cut.id, interval, {"frames": interval},
                {"before": subtract([[max(0, a - 1), a]], hidden), "motion": subtract([interval], hidden)})
        if cut.fade_out:
            interval = [max(cut.f0, cut.f1 - cut.fade_out), cut.f1]
            add("transition", cut.id, interval, {"frames": interval}, {"motion": subtract([interval], hidden)})
    anchors = {cut.id: cut.f0 for cut in plan.cuts}
    for item in plan.sfx:
        span = frame_span(item.s0, item.s1)
        ref = {"asset_id": item.asset_id, "start_ms": item.s0 // 48 - anchors[item.cut] * 40,
               "samples": [item.s0, item.s1]}
        add("sfx", item.cut, span, ref, {"sound": [span]}, "technical")
    plan.story_items = result
    return result


def effect_windows(plan, spec, cuts, reaction_kind=None, *, claimed=None):
    result = []
    for index, item in enumerate(catalog(plan)):
        cut, phases = item["cut_id"], item["phases"]
        if claimed is not None and index not in claimed:
            continue
        if item["kind"] != spec or cut not in cuts or (
                reaction_kind and reaction_kind != item.get("reaction_kind")):
            continue
        keys = {"kinetic": ("motion",), "zoom": ("motion", "return"), "transition": ("motion",),
                "location": ("read",), "retime": ("motion",)}.get(spec, tuple(phases))
        for phase in keys:
            for a, b in overlap(phases.get(phase, []), [item["frames"]]):
                result.append([cut, a, b])
    return result


def audible(clip):
    """Use the same guard and integer mute boundaries as clip_audio."""
    return subtract([[clip.s0, clip.s1]],
                    [[clip.s0 + a, clip.s0 + b] for a, b in library.muted_samples(clip)])


def cue_window(clip, a, b):
    base = Fraction(clip.entry["audio"]["time_base"])
    shift = nearest(clip.begin * RATE) - clip.s0
    low = max(clip.s0, math.floor(a * base * RATE) - shift)
    high = min(clip.s1, math.ceil(b * base * RATE) - shift)
    return [low, high] if low < high else None


def join_window(sample, total, related):
    lo = max(0, sample - 12 * SAMPLES)
    hi = min(total * SAMPLES, sample + 12 * SAMPLES)
    touched = [(a, b) for a, b in related if a < hi and lo < b]
    return frame_span(min([lo, *(a for a, _ in touched)]), max([hi, *(b for _, b in touched)]))


def audio_joins(plan, cues=()):
    """Detect clip changes, split edits and overlap ends independently of decoration choices."""
    sources = [(clip.id, a, b) for clip in plan.clips for a, b in audible(clip)]
    boundaries = {n for _, a, b in sources for n in (a, b)}
    screens = {f * SAMPLES for cut in plan.cuts for f in (cut.f0, cut.f1)}
    edges = boundaries | {n for n in screens if any(a < n < b for _, a, b in sources)}
    related = [row["ref"]["samples"] for row in cues
               if row["method"] == "listening" and "purpose" in row["ref"]]
    result = []
    for sample in sorted(n for n in edges if 0 < n < plan.frames * SAMPLES):
        ids = sorted({clip for clip, a, b in sources if a <= sample <= b})
        frame = sample // SAMPLES
        cut = visible_cut(plan, frame) or visible_cut(plan, frame - 1) or ids[0]
        result.append({"cut_id": cut, "ref": {"clip_ids": ids, "sample": sample},
                       "windows": [join_window(sample, plan.frames, related)]})
    return result


def owner_at(beats, frame, fallback):
    for tick in (frame, frame - 1):
        for beat in beats:
            a, b = beat["frames"]
            if a <= tick < b:
                return beat["beat_id"]
    return fallback


def audio_targets(plan, beats, declared, *, interim=False):
    """Include speech even if a beat says to hold or contains no decorative item."""
    result = list(declared)
    clips = {c.id: c for c in plan.clips}
    heard = defaultdict(list)
    for row in result:
        if row["method"] == "listening":
            heard[row["ref"]["clip_id"]].append(row["ref"]["samples"])
    for caption in plan.captions:
        clip = clips[caption.audio]
        spans = coverage.pts(clip.entry, "sound", [caption.speech])
        for a, b in overlap(spans, [clip.pts]):
            samples = cue_window(clip, a, b)
            need(samples and not subtract([samples], audible(clip)), clip.id)
            if not subtract([samples], heard[clip.id]):
                continue
            ref = {"clip_id": clip.id, "source": library.label(clip.entry), "source_pts": [a, b],
                   "time_base": clip.entry["audio"]["time_base"], "samples": samples, "purpose": "dialogue"}
            owner = owner_at(beats, caption.f0, caption.cut)
            result.append(target(owner, "source_audio", caption.cut, ref, "sound",
                                 [frame_span(*samples)], "listening"))
            heard[clip.id].append(samples)
    if interim:
        for clip in plan.clips:
            for a, b in subtract(audible(clip), heard[clip.id]):
                base = Fraction(clip.entry["audio"]["time_base"])
                shift = nearest(clip.begin * RATE) - clip.s0
                pts = [max(clip.pts[0], math.floor(Fraction(a + shift, RATE) / base)),
                       min(clip.pts[1], math.ceil(Fraction(b + shift, RATE) / base))]
                ref = {"clip_id": clip.id, "source": library.label(clip.entry), "source_pts": pts,
                       "time_base": clip.entry["audio"]["time_base"], "samples": [a, b]}
                result.append(target(clip.id, "source_audio", clip.id, ref, "sound",
                                     [frame_span(a, b)], "listening"))
    for join in audio_joins(plan, result):
        cut, ref = join["cut_id"], join["ref"]
        owner = owner_at(beats, ref["sample"] // SAMPLES, cut)
        result.append(target(owner, "audio_join", cut, ref, "sound", join["windows"], "listening"))
    return result


def resolve_audio(clip, cue, beat, evidence):
    need(isinstance(cue, dict) and set(cue) == CUE and clip is not None, beat["beat_id"])
    a, b = cue["start_pts"], cue["end_pts"]
    track = clip.entry["audio"]
    need(type(a) is type(b) is int and clip.pts[0] <= a < b <= clip.pts[1]
         and cue["time_base"] == track["time_base"]
         and cue["purpose"] in ("dialogue", "reply", "laugh", "tail", "ambience"), clip.id)
    source = library.label(clip.entry)
    spans = evidence(cue["source_ref"]).get((source, "sound"), [])
    need(not subtract([[a, b]], spans), clip.id)
    samples = cue_window(clip, a, b)
    need(samples and not subtract([samples], audible(clip)), clip.id)
    window = frame_span(*samples)
    need(overlap([window], [beat["frames"]]), beat["beat_id"])
    ref = {"clip_id": clip.id, "source": source, "source_pts": [a, b], "time_base": track["time_base"],
           "samples": samples, "purpose": cue["purpose"]}
    method = "technical" if cue["purpose"] == "ambience" else "listening"
    return target(beat["beat_id"], "source_audio", beat["cut_id"], ref, "sound", [window], method)


def references(plan, task, record, book, report):
    """Resolve committed range IDs or this assignment's observations within explicit grants."""
    allowed = production.source_scope([*task["inputs"], *production.leaned(task)])
    rows = {}
    if task["profile"] in ("balanced", "conform"):
        rows = {row["range_id"]: row for group in coverage.records(record, report)[0].values()
                for row in group if row["method"] not in coverage.UNHEARD}
    elif direction_first(record):
        rows = {row["range_id"]: row for row in coverage.shared_rows(record, task, book)}
    cache = {}

    def evidence(key):
        need(named(key), task["id"])
        if key in cache:
            return cache[key]
        found = {}
        if key in rows:
            row = rows[key]
            source = row["source"]
            found[source, row["track"]] = row["spans"]
        else:
            try:
                sample = coverage.evidence(plan.run, task, key, book=book, record=record)
            except (OSError, WorkshopError):
                need(False, key)
            source = sample["source"]
            if sample["sound"]["status"] == "ok":
                found[source, "sound"] = [sample["sound"]["source_pts"]]
            if sample["picture"]["status"] == "ok":
                picture = sample["picture"]["frames"]
                found[source, "picture"] = [[f["at_pts"], f["at_pts"] + 1]
                                             if type(f.get("at_pts")) is int else [0, 1] for f in picture]
        need(library.current(book, source) and source in allowed, key)
        entry = library.find(book, source.split("/")[0])
        valid = {pair: overlap(parts, coverage.pts(entry, pair[1], allowed[source][pair[1]]))
                 for pair, parts in found.items()}
        need(any(valid.values()), key)
        cache[key] = valid
        return valid

    return evidence


def match_item(item, catalog_rows, end):
    need(isinstance(item, dict) and frames(item.get("frames"), end))
    kind, cut = item.get("kind"), item.get("cut_id")
    fields = {"kind", "cut_id", "frames"}
    if kind in TEXT:
        fields.add("item_id")
        need(named(item.get("item_id")), cut)
    elif kind == "sfx":
        fields |= {"asset_id", "start_ms"}
        need(type(item.get("start_ms")) is int and named(item.get("asset_id")), cut)
    else:
        need(kind in ("zoom", "transition", "retime"), cut)
    need(set(item) == fields, cut)
    matches = []
    for i, actual in enumerate(catalog_rows):
        if actual["kind"] != kind or actual["cut_id"] != cut:
            continue
        if kind in TEXT and actual["ref"]["item_id"] != item["item_id"]:
            continue
        if kind == "sfx" and any(actual["ref"][k] != item[k] for k in ("asset_id", "start_ms")):
            continue
        if kind in ("zoom", "transition", "retime") and actual["frames"] != item["frames"]:
            continue
        matches.append(i)
    need(len(matches) == 1 and catalog_rows[matches[0]]["frames"] == item["frames"], cut)
    return matches[0]


def next_picture(plan, edges, cut, start):
    """First handoff to a different visible picture after this beat starts."""
    first = visible_cut(plan, start)
    for tick in edges:
        if tick <= start or tick >= plan.frames:
            continue
        layers = edit.visible(plan, tick)
        if not layers:
            return None, None
        top = layers[-1].id
        if top != cut and (top != first or all(layer.id != cut for layer in layers)):
            return top, tick
    return None, None


def check_beats(plan, document, rows, evidence, items, title_cuts):
    need(isinstance(rows, list) and rows)
    sequences = {s["id"]: {c["id"] for c in s["cuts"]} for s in document["sequences"]}
    need(len(sequences) == len(document["sequences"]) and all(named(key) for key in sequences))
    cuts = {c.id: c for c in plan.cuts}
    clips = {c.id: c for c in plan.clips}
    # A subtitle in the same shot cannot inherit the episode title's exemption.
    episode_title = min((item for item in items if item["kind"] == "title"
                         and item["cut_id"] in title_cuts),
                        key=lambda item: item["frames"][0], default=None)
    edges = sorted({tick for c in plan.cuts for tick in (c.f0, c.f1)} | edit.scene_edges(plan))
    seen, owners, audio, returns = set(), {}, [], {}
    fields = BEAT | {"trigger", "intent", "intensity"} if plan.expressive else BEAT
    for beat in rows:
        need(isinstance(beat, dict) and set(beat) == fields)
        if plan.expressive:
            need(beat["intensity"] in ("L1", "L2", "L3", "L4")
                 and all(named(beat[k]) and len(beat[k]) <= 120 for k in ("trigger", "intent")))
        key, cut_id = beat["beat_id"], beat["cut_id"]
        need(all(named(beat[k]) for k in ("beat_id", "event_id", "sequence_id", "cut_id", "focus", "reason"))
             and key not in seen and cut_id in sequences.get(beat["sequence_id"], ())
             and frames(beat["frames"], plan.frames), key)
        seen.add(key)
        a, b = beat["frames"]
        cut = cuts.get(cut_id)
        need(cut and cut.f0 <= a < b <= cut.f1 and edit.shown_throughout(plan, cut, a, b), key)
        refs = beat["source_refs"]
        need(isinstance(refs, list) and (refs or beat["focus"] == "title") and len(set(refs)) == len(refs), key)
        tracks = list(coverage.used_tracks(plan, a, b))
        anchor = library.label(cut.entry)
        ticks = {0}
        if cut.entry["kind"] != "still":
            clock = plan.guard.tracks(cut.entry).pts
            ticks = {clock[pick] for pick in cut.picks[a - cut.f0:b - cut.f0]}
        anchored = False
        for ref in refs:
            data = evidence(ref)
            need(any(overlap(data.get((source, track), []), [span]) for source, track, span in tracks), key)
            anchored |= any(lo <= tick < hi for lo, hi in data.get((anchor, "picture"), ()) for tick in ticks)
        if refs:
            need(anchored, key)
        chosen = beat["items"]
        back, next_id = beat["return_frame"], beat["next_cut_id"]
        need(isinstance(chosen, list), key)
        if beat["choice"] == "hold":
            need(not chosen and back is None and next_id is None, key)
        else:
            need(beat["choice"] == "emphasize" and chosen and (back is None) != (next_id is None), key)
            if next_id is not None:
                following, back = next_picture(plan, edges, cut_id, a)
                need(named(next_id) and following == next_id, key)
            else:
                need(type(back) is int and a < back and (back < cut.f1 or back == cut.f1 == plan.frames)
                     and any(c is cut for c in edit.visible(plan, min(back, plan.frames - 1))), key)
            returns[key] = back
        for item in chosen:
            i = match_item(item, items, plan.frames)
            actual = items[i]
            active = [span for phase, windows in actual["phases"].items() if phase != "before"
                      for span in overlap(windows, [actual["frames"]])]
            shown = overlap(active, [beat["frames"]])
            need(i not in owners and shown and shown[0][0] < back, key)
            owners[i] = key
        if beat["focus"] == "title":
            need(any(item["kind"] == "title" and item["cut_id"] == cut_id for item in chosen), key)
            if not refs:
                need(len(chosen) == 1 and episode_title and episode_title["cut_id"] == cut_id
                     and chosen[0]["item_id"] == episode_title["ref"]["item_id"], key)
        if beat["focus"] == "opening":
            need(any(other["event_id"] == beat["event_id"] and other["focus"] not in ("opening", "title")
                     and other["frames"][0] >= b for other in rows), key)
        cues = beat["audio_cues"]
        need(isinstance(cues, list) and (beat["audio_reason"] is None and cues or named(beat["audio_reason"])), key)
        for cue in cues:
            audio.append(resolve_audio(clips.get(cue.get("clip_id")), cue, beat, evidence))
    need({beat["sequence_id"] for beat in rows} == set(sequences))
    return owners, audio, returns


def check_visits(plan, rows, beats, evidence, story):
    need(isinstance(rows, list))
    pins = {pin.id: pin for pin in plan.titles if pin.pin}
    facts = defaultdict(list)
    for name, value in re.findall(r"^### fact ([^\s]+)\n([^\n]+)$", story, re.MULTILINE):
        facts[name].append(value.strip())
    if not rows:
        need(re.search(r"^### visits\n[^\s#][^\n]*", story, re.MULTILINE), "visits")
    owners, seen = {}, {row["beat_id"] for row in beats}
    for visit in rows:
        need(isinstance(visit, dict) and set(visit) == VISIT)
        key, event = visit["visit_id"], visit["event_id"]
        frame, disclosure = visit["arrival_frame"], visit["disclosure"]
        related = [beat for beat in beats if beat["event_id"] == event]
        need(named(key) and key not in seen and named(event) and type(frame) is int
             and 0 <= frame < plan.frames and disclosure in ("public_address", "name_only", "region_only", "omit")
             and any(beat["cut_id"] == visit["cut_id"] and beat["frames"][0] <= frame < beat["frames"][1]
                     for beat in related), key)
        seen.add(key)
        reason = visit["reason"]
        need(named(reason) or reason is None and disclosure == "public_address", key)
        if disclosure == "omit":
            need(visit["name_ref"] is visit["address_ref"] is visit["pin_id"] is None, key)
            continue
        pin = pins.get(visit["pin_id"])
        need(pin and pin.id not in owners and pin.visit_id == key and frame <= pin.f0
             and bool(pin.address) == (disclosure == "public_address"), key)
        need(any(beat["cut_id"] == pin.cut and beat["frames"][0] <= pin.f0 < beat["frames"][1]
                 for beat in related) and (pin.cut == visit["cut_id"] or named(reason)), key)
        refs = {ref for beat in related for ref in beat["source_refs"]}
        for ref, text in ((visit["name_ref"], pin.text), (visit["address_ref"], pin.address)):
            if text is None:
                need(ref is None, key)
            else:
                need(named(ref) and ((ref in refs and evidence(ref)) or facts.get(ref) == [text]), key)
        owners[pin.id] = key
    need(owners.keys() == pins.keys(), "visits")
    return owners


def item_targets(item, owner):
    return [target(owner, item["kind"], item["cut_id"], item["ref"], phase, windows, item["method"])
            for phase, windows in item["phases"].items()]


def index(plan, document, handoff, task, *, report=None, record, book):
    """Bind each declared occurrence to actual edit facts after the current masks have been restored."""
    home = f"{production.BASE}/{plan.run}/{task['output']}"
    path = f"{home}/story.md"
    need(path in task["outputs"], "story")
    data = read_bytes(inside(path, home), "story.md")
    items = catalog(plan)
    beats, visits = handoff["beats"], handoff["visits"]
    evidence = references(plan, task, record, book, report)
    try:
        title_cuts = set()
        if task["profile"] in ("balanced", "conform"):
            for spec in record["brief"]["requirements"]:
                if spec["id"] in task["effects"] and spec.get("effect") == "title":
                    title_cuts.update(task["placements"].get(spec["id"], []))
        owners, audio, returns = check_beats(plan, document, beats, evidence, items, title_cuts)
        pins = check_visits(plan, visits, beats, evidence, data.decode("utf-8"))
        result, claimed = [], set(owners)
        for i, item in enumerate(items):
            kind, cut = item["kind"], item["cut_id"]
            if kind == "location":
                owner = pins[item["ref"]["item_id"]]
                claimed.add(i)
                if i in owners:
                    linked = next(b for b in beats if b["beat_id"] == owners[i])
                    visit = next(v for v in visits if v["visit_id"] == owner)
                    need(visit["event_id"] == linked["event_id"], owner)
            elif i in owners:
                owner = owners[i]
            elif kind == "transition":
                continue
            elif kind in TEXT and item["ref"]["item_id"] is None:
                # Unreferenced text keeps its legacy identity. It cannot satisfy a named item.
                owner = cut
                item = item | {"ref": {"frames": item["frames"]}}
            else:
                need(False, cut)
            need(item["phases"], cut)
            result.extend(item_targets(item, owner))
        zoomed = {item["cut_id"] for item in items if item["kind"] == "zoom"}
        for cut in plan.cuts:
            need(not cut.zoom or cut.id in zoomed, cut.id)
        hidden = edit.covered_ranges(plan)
        for beat in beats:
            if beat["choice"] == "hold":
                continue
            back = returns[beat["beat_id"]]
            tick = min(back, plan.frames - 1)
            visual_kind = next((item["kind"] for item in reversed(beat["items"])
                                if item["kind"] != "sfx"), "transition")
            result.append(target(beat["beat_id"], visual_kind, beat["cut_id"],
                                 {"return_frame": back}, "return", subtract([[tick, tick + 1]], hidden)))
        result.extend(audio_targets(plan, beats, audio))
        need(len({t["target_id"] for t in result}) == len(result))
        for key in task["effects"]:
            spec = next(i for i in record["brief"]["requirements"] if i["id"] == key)
            windows = effect_windows(plan, spec["effect"], task["placements"][key],
                                     spec.get("reaction_kind"), claimed=claimed)
            need(windows, key)
            task["effects"][key] = windows
    except (AttributeError, KeyError, TypeError, ValueError, IndexError):
        need(False, task["id"])
    task.update(visits=visits, beats=beats, story_sha256=digest(data))
    return result


def clipped(targets, spans):
    return [row | {"windows": pieces} for row in targets if (pieces := overlap(row["windows"], spans))]


def interim(plan, spans):
    """A user-requested interim piece has a snapshot but no Director handoff yet."""
    rows = []
    for item in catalog(plan):
        if item["ref"].get("item_id", True) is None:
            item = item | {"ref": {"frames": item["frames"]}}
        rows.extend(item_targets(item, item["cut_id"]))
    rows.extend(audio_targets(plan, [], [], interim=True))
    return clipped(rows, spans)


def binding(task):
    if stable_digest(task["targets"]) != task["targets_sha256"]:
        raise WorkflowIssue("blocked", "basis_changed")
    return {key: task[key] for key in ("targets_sha256", "visual", "handoff_sha256", "story_sha256",
                                       "listening_basis")}


def proxy_missing(targets):
    """Only global even frames survive a full 25/2 preview. Audio keeps its sample clock."""
    return any(a + a % 2 >= b for row in targets if row["method"] == "visual" for a, b in row["windows"])


def recovered(plan, targets, segments):
    """Only the file assembled from these particular replacement segments needs these joins."""
    result = []
    speech = [row["ref"]["samples"] for row in targets if row["kind"] == "source_audio"
              and row["method"] == "listening" and "purpose" in row["ref"]]
    for frame in sorted({f for part in segments for f in part["joins"]}):
        sample = frame * SAMPLES
        cut = visible_cut(plan, frame) or visible_cut(plan, frame - 1)
        span = join_window(sample, plan.frames, speech)
        clips = sorted(clip.id for clip in plan.clips if overlap(audible(clip),
                       [[span[0] * SAMPLES, span[1] * SAMPLES]]))
        owner = cut or (clips[0] if clips else "recovery")
        ref = {"recovered_frame": frame}
        result.append(target(owner, "transition", owner, ref, "return", [span]))
        if clips:
            ref = ref | {"sample": sample, "clip_ids": clips}
            result.append(target(owner, "audio_join", owner, ref, "sound", [span], "listening"))
    return result


def for_output(targets, frames, fps, *, detail_index=None, piece_index=None):
    """Intersect on the global 25 fps clock. File identity stays separate even for equal windows."""
    part = {}
    if detail_index is not None:
        part["detail_index"] = detail_index
    if piece_index is not None:
        part["piece_index"] = piece_index
    if len(part) > 1 or fps not in ("25", "25/2"):
        raise WorkflowIssue("blocked", "basis_changed")
    current = clipped(targets, [frames])
    if fps == "25/2" and proxy_missing(current):
        raise WorkflowIssue("review", "proxy_frame_missing")
    return [row | part | {"fps": fps} for row in current]


def output_windows(plan, targets, movie, **index):
    repairs = recovered(plan, targets, movie.get("recovered_segments", []))
    return for_output([*targets, *repairs], movie["frames"], movie["fps"], **index)


def require_seen(expected, observed):
    """An observation belongs to a specific file, target, cut, method and contiguous phase."""
    indexes = {"detail_index", "piece_index"}
    required = {"target_id", "cut_id", "from_frame", "to_frame", "method", "result"}

    def key(row):
        return row["target_id"], row.get("detail_index"), row.get("piece_index")

    def missing(row=None, **extra):
        if row:
            extra.update({k: row[k] for k in ("target_id", "cut_id", "detail_index", "piece_index",
                                               "from_frame", "to_frame") if k in row})
        raise WorkflowIssue("review", "story_check_required", **extra)

    planned = {key(row): row for row in expected}
    if len(planned) != len(expected):
        raise WorkflowIssue("blocked", "basis_changed")
    if not isinstance(observed, list):
        missing()
    seen = defaultdict(list)
    for row in observed:
        if not isinstance(row, dict) or not required <= row.keys() <= required | indexes:
            missing()
        files = indexes.intersection(row)
        if (len(files) > 1 or any(type(row[k]) is not int or row[k] < 0 for k in files)
                or not named(row["target_id"]) or not named(row["cut_id"])):
            missing()
        expected_row = planned.get(key(row))
        a, b = row["from_frame"], row["to_frame"]
        if (not expected_row or expected_row["cut_id"] != row["cut_id"]
                or expected_row["method"] != row["method"] or type(a) is not int or type(b) is not int
                or not any(lo <= a < b <= hi for lo, hi in expected_row["windows"])
                or (row["method"] == "visual" and expected_row["fps"] == "25/2" and a + a % 2 >= b)):
            missing(row)
        if expected_row.get("pending_audio"):
            if row["result"] != "listen_pending":
                missing(row)
        elif row["result"] != "verified" and not (
                expected_row["kind"] == "sfx" and row["method"] == "technical"
                and row["result"] == "listen_pending"):
            missing(row)
        seen[key(row)].append([a, b])
    gaps = []
    for name, row in planned.items():
        unseen = subtract(row["windows"], seen[name])
        if row["method"] == "visual" and row["fps"] == "25/2":
            unseen = [[a, b] for a, b in unseen if a + a % 2 < b]
        if unseen:
            gaps.append({k: row[k] for k in ("target_id", "cut_id", "phase", *sorted(indexes)) if k in row}
                        | {"windows": unseen})
    if gaps:
        missing(pending_count=len(gaps), pending=gaps[:12])


def joint_review(windows):
    """Share a viewing interval, retaining each target's own confirmation."""
    groups = defaultdict(list)
    for row in windows:
        for a, b in row["windows"]:
            groups[row.get("detail_index"), row.get("piece_index"), a, b].append(row["target_id"])
    return [{"detail_index": detail, "piece_index": piece, "frames": [a, b], "targets": targets}
            for (detail, piece, a, b), targets in groups.items() if len(targets) > 1]
