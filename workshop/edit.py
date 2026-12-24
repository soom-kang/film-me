"""edit.json을 읽어 프레임과 샘플 단위 계획으로 바꾼다. 모르는 필드는 오류다."""

import itertools
import math
import re
import unicodedata
from fractions import Fraction
from types import SimpleNamespace

from . import orientation, place
from .cadence import CADENCES, SPEEDS, pick, pick_asset
from .core import RATE, WorkshopError, digest, nearest, parse_json, safe_name
from .guard import extent, join_scope, overlap, public_label, scope_item, subtract
from .library import find, identity, load_book, origin, overlay_ready, source_path

OUTPUT = {"width": 1920, "height": 1080, "fps": "30/1"}
EASES = ("linear", "smooth", "cut")
MIN_PEAK = 1.3
# 단어의 시각은 조금씩 어긋나므로 지운 소리의 앞뒤 0.15초에 걸친 말도 자막으로 내지 않는다.
MUTE_ROOM = Fraction(150, 1000)
SLIP = Fraction(1, 20)
TAIL = Fraction(1, 5), Fraction(3, 10), Fraction(1, 2)
UNSURE = re.compile(r"[\[({【（]\s*확인\s*필요")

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
        fade_out=nearest(millis(raw, "fade_out_ms", 0) * RATE), mutes=[], near=[])
    if clip.s1 <= clip.s0:
        raise WorkshopError(f"{where}: 한 샘플보다 짧은 소리입니다.")
    return clip


def fixed_output(edit):
    """v1.1은 계약과 출력 조건을 편집 파일에도 적는다. 빠지거나 다르면 옛 계약으로 읽지 않는다."""
    need(edit, {"contract", "rev", "sources", "sequences", "music", "output"}, (), "edit")
    output = edit["output"]
    need(output, OUTPUT, (), "output")
    if edit["contract"] != "1.1" or any(output[key] != value for key, value in OUTPUT.items()):
        raise WorkshopError("edit: contract는 \"1.1\", output은 1920, 1080, \"30/1\"이어야 합니다.")
    if edit["music"] != []:
        raise WorkshopError("edit: v1.1은 음악을 넣지 않습니다. music은 빈 목록이어야 합니다.")


def load_plan(run, data, strict=False, guard=None, plain=False, bare=False):
    """편집 파일을 계획으로 바꾼다. guard가 있으면 v1.1이고 보호, 방향, 실제 프레임까지 확인한다.

    plain은 감독이 정해지지 않은 Pilot이다. 피부 보정을 쓸 수 없다. bare는 자막 시각을 구하는 cue가
    쓴다. 아직 시각이 맞지 않는 자막과 지명을 묶지 않으므로 이 계획으로는 렌더링하지 않는다.
    """
    edit = parse_json(data, "edit.json")
    if guard:
        fixed_output(edit)
    else:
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
        titles=[], places={}, guard=guard, bindings={key: identity(e) for key, e in entries.items()})
    for sequence in listed(edit, "sequences", "edit"):
        need(sequence, {"id", "cuts"}, {"change"}, "sequence")
        for raw in listed(sequence, "cuts", "sequence"):
            need(raw, {"id", "source", "transition", "captions", "color", "protection"},
                 {"video", "audio", "crop", "fit", "overlays", *(["titles"] if guard else [])},
                 "cut")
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
    if any(item.f1 > plan.frames for item in plan.captions + plan.overlays + plan.titles):
        raise WorkshopError("자막이나 오버레이가 편집 끝을 넘습니다.")
    refuse_hidden_masks(plan)
    if guard:
        settle(plan, guard, plain)
        if not bare:
            bind_captions(plan)
            bind_titles(plan, guard)
    return plan


def add_cut(plan, raw, where, bound):
    fps, entry = plan.fps, bound(raw["source"], where)
    if raw["transition"] not in ("cut", "dissolve"):
        raise WorkshopError(f"{where}: transition은 cut 또는 dissolve입니다.")
    video, audio, cut, clip = raw.get("video"), raw.get("audio"), None, None
    if not video and not audio:
        raise WorkshopError(f"{where}: video나 audio가 필요합니다.")
    if video:
        options, speed, cadence = {"fade_in_ms", "fade_out_ms"}, Fraction(1), 30
        options |= {"zoom", "skin"} if plan.guard else set()
        if entry["kind"] == "still":
            need(video, {"duration_ms", "place_ms"}, options, where)
            begin, end = Fraction(0), millis(video, "duration_ms")
        else:
            options |= {"speed", "cadence"} if plan.guard else set()
            need(video, {"in_pts", "out_pts", "time_base", "place_ms"}, options, where)
            begin, end = source_range(video, entry["video"], where)
            speed, cadence = SPEEDS.get(video.get("speed", "1/1")), video.get("cadence", 30)
            if speed is None or type(cadence) is not int or cadence not in CADENCES:
                raise WorkshopError(f"{where}: speed는 \"1/1\"이나 \"1/2\", cadence는 24, 25, "
                                    "30입니다.")
        start = millis(video, "place_ms")
        stop = start + (end - begin) / speed
        first, last = to_frames(start, stop, fps, where)
        crop = raw.get("crop")
        if crop is not None:
            need(crop, {"x", "y", "w", "h"}, (), "crop")
        if raw.get("fit", "contain") not in ("contain", "cover"):
            raise WorkshopError(f"{where}: fit은 contain 또는 cover입니다.")
        cut = SimpleNamespace(
            id=where, entry=entry, begin=begin, end=end, place=start, stop=stop,
            speed=speed, cadence=cadence, pts=(video.get("in_pts"), video.get("out_pts")),
            zoom=zoom_keys(video.get("zoom"), (last - first) * 1000 / fps, where),
            skin=skin_choice(video.get("skin"), where),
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
        spoken = {"audio_cut_id", "speech_in_ms", "speech_out_ms"} if plan.guard else set()
        need(caption, {"text", "in_ms", "out_ms"} | spoken, {"position"}, where)
        first, last = to_frames(*window(caption, where), fps, where)
        if not isinstance(caption["text"], str) or not caption["text"].strip():
            raise WorkshopError(f"{where}: 자막 글이 비었습니다.")
        if caption.get("position", "bottom") not in ("bottom", "top"):
            raise WorkshopError(f"{where}: position은 bottom 또는 top입니다.")
        plan.captions.append(SimpleNamespace(
            text=unicodedata.normalize("NFC", caption["text"]), f0=first, f1=last, cut=where,
            top=caption.get("position") == "top", audio=caption.get("audio_cut_id"),
            speech=[caption.get("speech_in_ms"), caption.get("speech_out_ms")]))
    for title in listed(raw, "titles", where):
        need(title, {"place_id", "in_ms", "out_ms"}, (), where)
        first, last = to_frames(*window(title, where), fps, where)
        plan.titles.append(SimpleNamespace(place=title["place_id"], text="", f0=first, f1=last))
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


def zoom_keys(raw, length, where):
    """확대의 키프레임. 시각은 컷의 출력 시작부터, 중심은 기본 구도의 비율로 센다."""
    if raw is None:
        return []
    if not isinstance(raw, list) or not raw:
        raise WorkshopError(f"{where}: zoom은 비어 있지 않은 목록이어야 합니다.")
    keys = []
    for item in raw:
        need(item, {"at_ms", "scale", "cx", "cy"}, {"ease"}, "zoom")
        at = number(item, "at_ms", 0, 10**9, whole=True)
        scale, half = number(item, "scale", 1, 8), 0.5 / item["scale"]
        cx, cy = number(item, "cx", 0, 1), number(item, "cy", 0, 1)
        if any(not half - 1e-6 <= value <= 1 - half + 1e-6 for value in (cx, cy)):
            raise WorkshopError(f"{where}: {at}ms의 확대 창이 화면을 벗어납니다. 중심이나 배율을 "
                                "고치세요.")
        if item.get("ease", "smooth") not in EASES:
            raise WorkshopError(f"{where}: ease는 {', '.join(EASES)} 가운데 하나입니다.")
        if at > length or (keys and at <= keys[-1][0]):
            raise WorkshopError(f"{where}: zoom의 시각은 컷 안에서 차례로 커져야 합니다.")
        keys.append((at, scale, cx, cy, item.get("ease", "smooth")))
    if max(key[1] for key in keys) < MIN_PEAK:
        raise WorkshopError(f"{where}: 확대를 쓰면 강조점이 {MIN_PEAK}배 이상이어야 합니다. "
                            "아니면 zoom을 빼세요.")
    return keys


def zoom_at(keys, moment):
    """컷 시작부터 moment ms일 때의 (배율, cx, cy). ease는 그 키로 들어가는 움직임이다.

    보이는 창의 크기와 중심을 함께 이으므로 두 키가 화면 안이면 사이도 화면 안이다.
    """
    if not keys:
        return None
    if moment <= keys[0][0]:
        return keys[0][1:4]
    for a, b in itertools.pairwise(keys):
        if moment < b[0]:
            part = float(moment - a[0]) / (b[0] - a[0])
            part = {"linear": part, "smooth": part * part * (3 - 2 * part), "cut": 0.0}[b[4]]
            size = 1 / a[1] + (1 / b[1] - 1 / a[1]) * part
            return 1 / size, a[2] + (b[2] - a[2]) * part, a[3] + (b[3] - a[3]) * part
    return keys[-1][1:4]


def skin_choice(raw, where):
    if raw is None:
        return None
    need(raw, {"track_id", "strength"}, (), f"{where}: skin")
    if not isinstance(raw["track_id"], str):
        raise WorkshopError(f"{where}: skin의 track_id는 사람 번호입니다.")
    return raw["track_id"], number(raw, "strength", 0, 1)


def in_ms(entry, begin, end):
    """초로 센 원본 구간을 이 구간을 모두 덮는 원본 ms로 바꾼다."""
    zero = origin(entry)
    return [math.floor((begin - zero) * 1000), math.ceil((end - zero) * 1000)]


def settle(plan, guard, plain):
    """허락한 범위를 확인하고, 출력 프레임마다 보일 원본 프레임을 정한다."""
    scope, plan.wanted = [], []
    for item, asset in [*((cut, False) for cut in plan.cuts),
                        *((overlay, True) for overlay in plan.overlays)]:
        entry, count, moving = item.entry, item.f1 - item.f0, item.entry["kind"] != "still"
        tracks, picture = guard.tracks(entry), extent(entry, "picture")
        if not moving:
            item.picks = [0] * count
        elif asset:
            item.picks = pick_asset(tracks.pts, tracks.base, count)
        else:
            picture = in_ms(entry, item.begin, item.end)
            try:
                item.picks = pick(tracks.pts, tracks.base, *item.pts, item.speed, item.cadence,
                                  count)
            except WorkshopError as error:
                raise WorkshopError(f"{item.id}: {error}") from None
        span = item.pts if moving and not asset else (None, None)
        if not asset and not orientation.decided(guard.turns, entry, *span):
            raise WorkshopError(f"{item.id}: 쓰인 구간의 방향이 확정되지 않았습니다. "
                                "orientation.json을 먼저 발행하세요.")
        if not asset and item.skin:
            allow_skin(guard, item, picture, plain)
        # 입력은 가려진 층까지 모두 허락받아야 한다. 얼굴 공개 범위는 합성 순서가 정해진 뒤 센다.
        scope.append(scope_item(entry, [picture], []))
        plan.wanted.append((entry, min(item.picks), max(item.picks) + 1))
    for clip in plan.clips:
        sound, zero = in_ms(clip.entry, clip.begin, clip.end), origin(clip.entry)
        scope.append(scope_item(clip.entry, [], [sound]))
        clip.near = list(clip.mutes)
        for a, b in guard.mutes(clip.entry):
            shift = clip.place - clip.begin + zero
            first, last = Fraction(a, 1000) + shift, Fraction(b, 1000) + shift
            clip.near.append((first - MUTE_ROOM, last + MUTE_ROOM))
            begin, end = max(clip.place, first), min(clip.stop, last)
            if begin < end:
                clip.mutes.append((begin, end))
    plan.scope = join_scope([*scope, *picture_scope(plan, 0, plan.frames)])
    guard.require(plan.scope)


def picture_scope(plan, low, high):
    """렌더와 같은 층과 출력 프레임을 쓴다. 가려졌다 다시 나타나는 두 구간을 잇지 않는다."""
    edges = {n for item in (*plan.cuts, *plan.overlays) for n in (item.f0, item.f1)}
    # 마지막에 그리는 전면 mask는 dissolve 두 층과 오버레이까지 모두 덮는다.
    black = [(a, b) for cut in plan.cuts for x, y, w, h, a, b in cut.masks
             if (x, y, w, h) == (0, 0, 1, 1)]
    edges.update(n for pair in black for n in pair)
    boundaries = [low, *sorted(n for n in edges if low < n < high), high]
    for a, b in itertools.pairwise(boundaries):
        hidden = any(first <= a < last for first, last in black)
        layers = visible(plan, a) + [o for o in plan.overlays if o.f0 <= a < o.f1]
        for item in layers:
            picks = item.picks[a - item.f0:b - item.f0]
            tracks = plan.guard.tracks(item.entry)
            picture = [[math.floor(tracks.ms(picks[0])), math.floor(tracks.ms(picks[-1])) + 1]]
            faces = [] if hidden else plan.guard.face_spans(item.entry, picture, picks)
            yield scope_item(item.entry, picture, [], faces)


def range_scope(plan, low, high):
    """부분 출력에 남은 화면과 소리. 말끝 뒤에 자막만 남아도 그 말의 허락이 필요하다."""
    items = list(picture_scope(plan, low, high))
    first, last = round(low / plan.fps * RATE), round(high / plan.fps * RATE)
    for clip in plan.clips:
        a, b = max(first, clip.s0), min(last, clip.s1)
        sound = [caption.speech for caption in plan.captions if caption.audio == clip.id
                 and caption.f0 < high and caption.f1 > low]
        if a < b:
            shift = nearest(clip.begin * RATE) - clip.s0
            sound.append(in_ms(clip.entry, Fraction(a + shift, RATE), Fraction(b + shift, RATE)))
        if sound:
            whole = in_ms(clip.entry, clip.begin, clip.end)
            items.append(scope_item(clip.entry, [], overlap(sound, [whole])))
    return join_scope(items)


def allow_skin(guard, cut, picture, plain):
    track, _ = cut.skin
    if plain:
        raise WorkshopError(f"{cut.id}: 감독을 정하기 전의 Pilot에는 피부 보정을 쓰지 않습니다.")
    given = [span for row, spans in guard.revealed(cut.entry, [picture])
             if row["track"] == track and row["skin"] for span in spans]
    if subtract([picture], given):
        raise WorkshopError(f"{cut.id}: 사용자가 이 구간의 {track}에 피부 보정을 허락하지 않았거나, 이 "
                            "packet으로 받은 화면에서 가려진 얼굴입니다.")


def spoken_at(clip, begin, end):
    """원본 ms로 적힌 말이 편집에서 실제로 들리는 시각(초). 없는 말이 섞인 구간이면 None이다.

    ms로 옮길 때 생긴 0.05초까지의 차이만 소리의 처음과 끝에 맞춘다.
    """
    shift = clip.place - clip.begin + origin(clip.entry)
    begin, end = Fraction(begin, 1000) + shift, Fraction(end, 1000) + shift
    if not clip.place - SLIP <= begin < end <= clip.stop + SLIP:
        return None
    begin, end = max(begin, clip.place), min(end, clip.stop)
    return (begin, end) if begin < end else None


def silenced(clip, begin, end):
    return any(a < end and b > begin for a, b in clip.near)


def bind_captions(plan):
    """자막을 실제로 들리는 소리에 묶는다. J컷과 L컷에서도 화면이 아니라 소리를 따른다.

    말이 시작된 뒤 첫 프레임에 나와 말이 끝날 때까지 있고, 끝난 뒤에는 0.2~0.5초만 남는다. 같은
    자리의 다음 자막이 그 안에 나오거나 편집이 끝나면 더 일찍 내려도 된다.
    """
    clips = {clip.id: clip for clip in plan.clips}
    short, _, long = TAIL
    for top in (False, True):
        rows = sorted((c for c in plan.captions if c.top == top), key=lambda c: c.f0)
        for item, after in zip(rows, [*rows[1:], None]):
            clip, whole = clips.get(item.audio), all(type(value) is int for value in item.speech)
            if not clip or not whole:
                raise WorkshopError(f"{item.cut}: 자막에는 소리가 있는 컷의 audio_cut_id와 원본 ms로 "
                                    "적은 발화 구간이 필요합니다.")
            heard = spoken_at(clip, *item.speech)
            if not heard:
                raise WorkshopError(f"{item.cut}: 자막의 발화가 {clip.id}의 소리 구간 밖입니다.")
            begin, end = heard
            if silenced(clip, begin, end):
                raise WorkshopError(f"{item.cut}: 지운 소리의 말은 자막으로 낼 수 없습니다.")
            if UNSURE.search(item.text):
                raise WorkshopError(f"{item.cut}: 확인하지 못한 말은 자막으로 낼 수 없습니다. 말을 "
                                    "확인하거나 자막에서 빼세요.")
            if len(item.text.splitlines()) > 2:
                raise WorkshopError(f"{item.cut}: 자막은 두 줄까지입니다.")
            if item.f0 != math.ceil(begin * plan.fps):
                raise WorkshopError(f"{item.cut}: 자막은 말이 시작된 뒤 첫 프레임에 나와야 합니다. cue로 "
                                    "시각을 맞추세요.")
            if item.f1 < math.ceil(end * plan.fps):
                raise WorkshopError(f"{item.cut}: 말이 끝나기 전에 자막이 사라집니다.")
            if item.f1 > math.ceil((end + long) * plan.fps):
                raise WorkshopError(f"{item.cut}: 자막이 말끝에서 0.5초 넘게 남습니다.")
            if after and after.f0 < item.f1:
                raise WorkshopError(f"{after.cut}: 앞 자막과 겹칩니다. 앞 자막을 먼저 내리세요.")
            rest = math.ceil((end + short) * plan.fps)
            if item.f1 < min(rest, plan.frames) and not (after and after.f0 <= rest):
                raise WorkshopError(f"{item.cut}: 말끝 뒤에 자막을 0.2초 이상 남기세요.")


def bind_titles(plan, guard):
    """확인하고 공개하기로 한 지명만 보여 준다. 다른 곳에 다녀온 뒤에만 같은 지명을 다시 띄운다."""
    places, before = guard.study.read(place.FILE, {}), None
    for item in sorted(plan.titles, key=lambda title: title.f0):
        text = public_label(places.get(item.place)) if isinstance(item.place, str) else None
        if not text:
            raise WorkshopError("titles: 확인하고 공개하기로 한 place_id만 쓸 수 있습니다.")
        if before and item.f0 < before.f1:
            raise WorkshopError(f"titles: {item.place}가 앞 지명과 겹칩니다.")
        if before and (item.place == before.place or text == before.text):
            raise WorkshopError(f"titles: {item.place}는 바로 앞에 표시한 장소입니다. 장소가 바뀔 때만 "
                                "띄웁니다.")
        item.text, before = text, item
        plan.places[item.place] = text


def cue(plan, name, speech):
    """전사의 원본 ms를 자막에 적을 편집 ms로 바꾼다. 말끝 뒤에 0.3초를 남긴다."""
    clip = next((clip for clip in plan.clips if clip.id == name), None)
    if not clip:
        raise WorkshopError("그 ID의 소리 컷이 없습니다.")
    heard = spoken_at(clip, *speech)
    if not heard:
        raise WorkshopError("발화가 이 컷의 소리 구간 밖입니다.")
    begin, end = heard
    first = math.ceil(begin * plan.fps)
    last = min(plan.frames, max(first + 1, math.ceil((end + TAIL[1]) * plan.fps)))
    if last <= first:
        raise WorkshopError("이 말을 보여 줄 프레임이 편집에 남아 있지 않습니다.")
    return {"audio_cut_id": name, "speech_in_ms": speech[0], "speech_out_ms": speech[1],
            "in_ms": nearest(first * 1000 / plan.fps), "out_ms": nearest(last * 1000 / plan.fps),
            "muted": silenced(clip, begin, end)}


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

    items = [*plan.cuts, *plan.overlays, *plan.captions, *plan.titles]
    edges = sorted({0, plan.frames, *(f for item in items for f in (item.f0, item.f1))})
    video = []
    for a, b in itertools.pairwise(edges):
        layers, overlays = [], []
        for cut in visible(plan, a):
            times = [min(cut.end, cut.begin + (f - cut.f0) / plan.fps * cut.speed)
                     for f in (a, b)]
            layers.append({"cut": cut.id} | reference(cut.entry, *times))
            if plan.guard and cut.entry["kind"] != "still":
                layers[-1] |= {"speed": str(cut.speed), "cadence": cut.cadence}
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
        if plan.guard:
            video[-1]["titles"] = [t.text for t in plan.titles if t.f0 <= a < t.f1]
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
