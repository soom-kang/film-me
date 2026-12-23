"""edit.json을 읽어 프레임과 샘플 단위 계획으로 바꾼다. 모르는 필드는 오류다."""

import itertools
import math
import unicodedata
from fractions import Fraction
from types import SimpleNamespace

from .core import RATE, WorkshopError, digest, nearest, parse_json, safe_name
from .library import find, identity, load_book, overlay_ready, source_path

GRADES = {
    "none": {},
    "dawn-match": {"temperature": 0.25, "contrast": 1.03, "saturation": 0.94, "gamma": 1.05},
    "warm": {"temperature": 0.3},
    "cool": {"temperature": -0.3},
    "soft": {"contrast": 0.95, "saturation": 0.92, "gamma": 1.03},
}
LIMITS = {"temperature": (-1, 1), "brightness": (-0.3, 0.3), "contrast": (0.5, 1.5),
          "saturation": (0, 2), "gamma": (0.5, 2)}


def need(raw, required, optional, where):
    if not isinstance(raw, dict):
        raise WorkshopError(f"{where}: 객체여야 합니다.")
    missing = set(required) - raw.keys()
    extra = raw.keys() - set(required) - set(optional) - {"note"}
    if missing or extra:
        raise WorkshopError(
            f"{where}: 빠진 필드 {sorted(missing)}, 지원하지 않는 필드 {len(extra)}개")


def listed(raw, key, where):
    value = raw.get(key, [])
    if not isinstance(value, list):
        raise WorkshopError(f"{where}: {key}는 목록이어야 합니다.")
    return value


def number(raw, key, low, high, default=None, whole=False):
    value = raw.get(key, default)
    if type(value) not in ((int,) if whole else (int, float)) or not low <= value <= high:
        raise WorkshopError(f"{key}: {low}~{high} 범위의 {'정수' if whole else '수'}여야 합니다.")
    return value


def millis(raw, key, default=None):
    return Fraction(number(raw, key, 0, 10**9, default, whole=True), 1000)


def window(raw, where):
    begin, end = millis(raw, "in_ms"), millis(raw, "out_ms")
    if begin >= end:
        raise WorkshopError(f"{where}: out_ms가 in_ms보다 뒤여야 합니다.")
    return begin, end


def within(raw, item, where):
    """보호 구간이 대상 밖으로 나가면 일부만 적용하지 않고 거부한다."""
    begin, end = window(raw, where)
    if begin * 1000 < math.floor(item.place * 1000) or end * 1000 > math.ceil(item.stop * 1000):
        raise WorkshopError(f"{where}: protection 구간이 컷의 화면이나 소리 구간을 벗어납니다.")
    return begin, end


def to_frames(begin, end, fps, where):
    first, last = nearest(begin * fps), nearest(end * fps)
    if last <= first:
        raise WorkshopError(f"{where}: 한 프레임보다 짧은 구간입니다.")
    return first, last


def ratio(value, where):
    try:
        return Fraction(value if isinstance(value, str) else None)
    except (TypeError, ValueError, ZeroDivisionError):
        raise WorkshopError(f"{where}: \"1/600\" 같은 분수 문자열이어야 합니다.") from None


def source_range(raw, info, where):
    if not info:
        raise WorkshopError(f"{where}: 원본에 해당 스트림이 없습니다.")
    base = ratio(raw["time_base"], where)
    if base != Fraction(info["time_base"]):
        raise WorkshopError(f"{where}: time_base가 원본과 다릅니다.")
    first = number(raw, "in_pts", -(2**62), 2**62, whole=True)
    last = number(raw, "out_pts", -(2**62), 2**62, whole=True)
    if not info["first_pts"] <= first < last <= info["end_pts"]:
        raise WorkshopError(f"{where}: PTS 범위가 원본을 벗어납니다.")
    return first * base, last * base


def rectangle(raw):
    x, y = number(raw, "x", 0, 1), number(raw, "y", 0, 1)
    w, h = number(raw, "w", 0.01, 1), number(raw, "h", 0.01, 1)
    if x + w > 1.000001 or y + h > 1.000001:
        raise WorkshopError("사각형이 화면을 벗어납니다.")
    return x, y, w, h


def grade(raw):
    if isinstance(raw, str):
        raw = {"preset": raw}
    need(raw, (), {"preset", *LIMITS}, "color")
    if raw.get("preset", "none") not in GRADES:
        raise WorkshopError(f"color: {', '.join(GRADES)} 중에서 고르세요.")
    values = GRADES[raw.get("preset", "none")] | {k: v for k, v in raw.items() if k in LIMITS}
    return {key: number(values, key, *LIMITS[key]) for key in values}


def audio_clip(raw, entry, where):
    need(raw, {"in_pts", "out_pts", "time_base", "place_ms"},
         {"gain_db", "fade_in_ms", "fade_out_ms", "low_boom"}, where)
    begin, end = source_range(raw, entry["audio"], where)
    place = millis(raw, "place_ms")
    stop = place + end - begin
    if raw.get("low_boom", "none") not in ("none", "mild"):
        raise WorkshopError(f"{where}: low_boom은 none 또는 mild입니다.")
    clip = SimpleNamespace(
        id=where, entry=entry, begin=begin, end=end, place=place, stop=stop,
        s0=nearest(place * RATE), s1=nearest(stop * RATE), pts=[raw["in_pts"], raw["out_pts"]],
        gain=number(raw, "gain_db", -60, 12, 0), mild=raw.get("low_boom") == "mild",
        fade_in=nearest(millis(raw, "fade_in_ms", 0) * RATE),
        fade_out=nearest(millis(raw, "fade_out_ms", 0) * RATE), mutes=[])
    if clip.s1 <= clip.s0:
        raise WorkshopError(f"{where}: 한 샘플보다 짧은 소리입니다.")
    return clip


def load_plan(run, data, strict=False):
    edit = parse_json(data, "edit.json")
    need(edit, {"rev", "sources", "sequences", "music"}, {"output"}, "edit")
    output = edit.get("output", {})
    need(output, (), {"width", "height", "fps"}, "output")
    width = number(output, "width", 320, 4096, 1920, whole=True)
    height = number(output, "height", 320, 4096, 1080, whole=True)
    fps = ratio(output.get("fps", "30000/1001"), "fps")
    if width % 2 or height % 2 or not 10 <= fps <= 60:
        raise WorkshopError("output: 크기는 짝수, fps는 10~60이어야 합니다.")
    book, entries, paths = load_book(run), {}, {}
    if not isinstance(edit["sources"], dict):
        raise WorkshopError("sources는 원본 ID와 버전을 묶는 객체여야 합니다.")
    for source_id, version in edit["sources"].items():
        if not isinstance(version, str):
            raise WorkshopError("sources의 버전은 문자열이어야 합니다.")
        entries[source_id] = find(book, source_id, version)
        paths[source_id] = source_path(run, entries[source_id], strict)

    def bound(source_id, where):
        if not isinstance(source_id, str) or source_id not in entries:
            raise WorkshopError(f"{where}: sources에 버전을 묶지 않은 원본입니다.")
        return entries[source_id]

    def unique(raw, where):
        name = raw["id"]
        if (not isinstance(name, str) or not name.strip() or not name.isprintable()
                or name in seen):
            raise WorkshopError(f"{where}: ID가 비었거나 겹치거나 쓸 수 없는 문자가 있습니다.")
        seen.add(name)
        return name

    seen = set()
    plan = SimpleNamespace(
        run=safe_name(run, "RUN_ID"), rev=edit["rev"], digest=digest(data), fps=fps,
        width=width, height=height, paths=paths, cuts=[], clips=[], captions=[], overlays=[],
        bindings={key: identity(e) for key, e in entries.items()})
    for sequence in listed(edit, "sequences", "edit"):
        need(sequence, {"id", "cuts"}, {"change"}, "sequence")
        for raw in listed(sequence, "cuts", "sequence"):
            need(raw, {"id", "source", "transition", "captions", "color", "protection"},
                 {"video", "audio", "crop", "fit", "overlays"}, "cut")
            add_cut(plan, raw, unique(raw, "cut"), bound)
    for raw in listed(edit, "music", "edit"):
        need(raw, {"id", "source", "in_pts", "out_pts", "time_base", "place_ms"},
             {"gain_db", "fade_in_ms", "fade_out_ms", "low_boom"}, "music")
        name = unique(raw, "music")
        body = {k: v for k, v in raw.items() if k not in ("id", "source")}
        plan.clips.append(audio_clip(body, bound(raw["source"], name), name))
    link_dissolves(plan)
    plan.frames = max([c.f1 for c in plan.cuts] +
                      [math.ceil(c.stop * fps) for c in plan.clips], default=0)
    if not plan.frames:
        raise WorkshopError("편집에 컷이 없습니다.")
    if any(item.f1 > plan.frames for item in plan.captions + plan.overlays):
        raise WorkshopError("자막이나 오버레이가 편집 끝을 넘습니다.")
    refuse_hidden_masks(plan)
    return plan


def add_cut(plan, raw, where, bound):
    fps, entry = plan.fps, bound(raw["source"], where)
    if raw["transition"] not in ("cut", "dissolve"):
        raise WorkshopError(f"{where}: transition은 cut 또는 dissolve입니다.")
    video, audio, cut, clip = raw.get("video"), raw.get("audio"), None, None
    if not video and not audio:
        raise WorkshopError(f"{where}: video나 audio가 필요합니다.")
    if video:
        fades = {"fade_in_ms", "fade_out_ms"}
        if entry["kind"] == "still":
            need(video, {"duration_ms", "place_ms"}, fades, where)
            begin, end = Fraction(0), millis(video, "duration_ms")
        else:
            need(video, {"in_pts", "out_pts", "time_base", "place_ms"}, fades, where)
            begin, end = source_range(video, entry["video"], where)
        place = millis(video, "place_ms")
        stop = place + end - begin
        first, last = to_frames(place, stop, fps, where)
        crop = raw.get("crop")
        if crop is not None:
            need(crop, {"x", "y", "w", "h"}, (), "crop")
        if raw.get("fit", "contain") not in ("contain", "cover"):
            raise WorkshopError(f"{where}: fit은 contain 또는 cover입니다.")
        cut = SimpleNamespace(
            id=where, entry=entry, begin=begin, end=end, place=place, stop=stop,
            order=len(plan.cuts), f0=first, f1=last, grade=grade(raw["color"]),
            crop=rectangle(crop) if crop else None, fit=raw.get("fit", "contain"), masks=[],
            fade_in=nearest(millis(video, "fade_in_ms", 0) * fps),
            fade_out=nearest(millis(video, "fade_out_ms", 0) * fps),
            dissolve=raw["transition"] == "dissolve", under=None)
        plan.cuts.append(cut)
    if audio:
        clip = audio_clip(audio, entry, where)
        plan.clips.append(clip)
    for guard in listed(raw, "protection", where):
        add_guard(guard, cut, clip, fps, where)
    for caption in listed(raw, "captions", where):
        need(caption, {"text", "in_ms", "out_ms"}, {"position"}, where)
        first, last = to_frames(*window(caption, where), fps, where)
        if not isinstance(caption["text"], str) or not caption["text"].strip():
            raise WorkshopError(f"{where}: 자막 글이 비었습니다.")
        if caption.get("position", "bottom") not in ("bottom", "top"):
            raise WorkshopError(f"{where}: position은 bottom 또는 top입니다.")
        plan.captions.append(SimpleNamespace(
            text=unicodedata.normalize("NFC", caption["text"]), f0=first, f1=last,
            top=caption.get("position") == "top"))
    for overlay in listed(raw, "overlays", where):
        need(overlay, {"source", "in_ms", "out_ms", "x", "y", "w"}, (), where)
        first, last = to_frames(*window(overlay, where), fps, where)
        asset = bound(overlay["source"], where)
        if not overlay_ready(plan.run, asset):
            raise WorkshopError(f"{where}: 오버레이는 이 Run의 assets에 등록한 "
                                "알파 PNG나 알파 MOV만 됩니다.")
        plan.overlays.append(SimpleNamespace(
            cut=where, entry=asset, f0=first, f1=last, x=number(overlay, "x", 0, 1),
            y=number(overlay, "y", 0, 1), w=number(overlay, "w", 0.01, 1)))


def add_guard(guard, cut, clip, fps, where):
    kind = guard.get("type") if isinstance(guard, dict) else None
    if kind == "mask" and cut:
        need(guard, {"type", "x", "y", "w", "h"}, {"in_ms", "out_ms"}, where)
        first, last = cut.f0, cut.f1
        if "in_ms" in guard or "out_ms" in guard:
            begin, end = within(guard, cut, where)
            first, last = max(first, math.floor(begin * fps)), min(last, math.ceil(end * fps))
        if first >= last:
            raise WorkshopError(f"{where}: mask가 덮을 프레임이 없습니다.")
        cut.masks.append((*rectangle(guard), first, last))
    elif kind == "mute" and clip:
        need(guard, {"type", "in_ms", "out_ms"}, (), where)
        clip.mutes.append(within(guard, clip, where))
    else:
        raise WorkshopError(f"{where}: 이 컷에 적용할 수 없는 protection입니다.")


def link_dissolves(plan):
    for cut in plan.cuts:
        if not cut.dissolve:
            continue
        below = [c for c in plan.cuts if c.f0 < cut.f0 < c.f1]
        under = max(below, key=lambda c: (c.f0, c.order), default=None)
        if not under or under.f1 > cut.f1:
            raise WorkshopError(f"{cut.id}: dissolve는 앞 컷의 끝과 화면이 겹쳐야 합니다.")
        if under.under and under.under.f1 > cut.f0:
            raise WorkshopError(f"{cut.id}: dissolve 세 개를 한꺼번에 겹칠 수 없습니다.")
        cut.under = under


def visible(plan, frame):
    """그 프레임에 실제로 보이는 컷을 아래부터 준다."""
    active = [c for c in plan.cuts if c.f0 <= frame < c.f1]
    if not active:
        return []
    top = max(active, key=lambda c: (c.f0, c.order))
    return [top.under, top] if top.under and frame < top.under.f1 else [top]


def refuse_hidden_masks(plan):
    edges = {f for c in plan.cuts for f in (c.f0, c.f1)}
    for cut in plan.cuts:
        for *_, begin, end in cut.masks:
            moments = {begin, *(f for f in edges if begin < f < end)}
            if not all(any(layer is cut for layer in visible(plan, f)) for f in moments):
                raise WorkshopError(f"{cut.id}: mask 구간의 일부나 전체에서 이 컷이 보이지 "
                                    "않습니다. 보이는 구간으로 나누어 적으세요.")


def timeline(plan):
    """화면에 실제로 보이는 층과 소리의 위치를 원본 좌표와 함께 적는다."""
    def reference(entry, begin, end):
        found = {"source": entry["id"], "version": entry["version"]}
        if entry["kind"] != "still":
            info = entry["video"]
            base = Fraction(info["time_base"])
            found |= {"pts": [min(nearest(v / base), info["end_pts"]) for v in (begin, end)],
                      "time_base": info["time_base"]}
        return found

    def milliseconds(*values):
        return [round(float(value * 1000), 3) for value in values]

    items = [*plan.cuts, *plan.overlays, *plan.captions]
    edges = sorted({0, plan.frames, *(f for item in items for f in (item.f0, item.f1))})
    video = []
    for a, b in itertools.pairwise(edges):
        layers, overlays = [], []
        for cut in visible(plan, a):
            times = [min(cut.end, cut.begin + (f - cut.f0) / plan.fps) for f in (a, b)]
            layers.append({"cut": cut.id} | reference(cut.entry, *times))
        for item in (o for o in plan.overlays if o.f0 <= a < o.f1):
            info, zero = item.entry["video"], Fraction(0)
            if item.entry["kind"] != "still":
                zero = info["first_pts"] * Fraction(info["time_base"])
            times = [zero + (f - item.f0) / plan.fps for f in (a, b)]
            overlays.append({"cut": item.cut, "x": item.x, "y": item.y, "w": item.w}
                            | reference(item.entry, *times))
        video.append({"frames": [a, b], "ms": milliseconds(a / plan.fps, b / plan.fps),
                      "layers": layers, "overlays": overlays,
                      "captions": [c.text for c in plan.captions if c.f0 <= a < c.f1]})
    audio = [{"id": c.id, "source": c.entry["id"], "version": c.entry["version"],
              "samples": [c.s0, c.s1], "ms": milliseconds(c.place, c.stop), "pts": c.pts,
              "time_base": c.entry["audio"]["time_base"], "gain_db": c.gain,
              "muted_ms": [milliseconds(*span) for span in c.mutes]} for c in plan.clips]
    # Film Flow's cut index describes placement. The layer spans above describe visibility.
    placements = {cut.id: {"cut": cut.id, "video_ms": milliseconds(cut.place, cut.stop)}
                  for cut in plan.cuts}
    for clip in plan.clips:
        row = placements.setdefault(clip.id, {"cut": clip.id})
        row["audio_ms"] = milliseconds(clip.place, clip.stop)
    return {"fps": str(plan.fps), "frames": plan.frames, "sample_rate": RATE,
            "items": list(placements.values()), "video": video, "audio": audio}
