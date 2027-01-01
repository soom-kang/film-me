"""감독이 고른 장면 합성을 계획에 묶고, 이미 보호한 화면 위에 그린다.

두 화면 나란히(split), 움직이는 화면(moving_frame), 사람 뒤 배치(behind_person), 대상 따라가기(follow),
직접 그린 모양의 전환(matte_transition)을 맡는다. 편집 시각과 소리는 바꾸지 않는다. 자리, 윤곽, 글자는
prepare에서 한 번만 정하고 Master는 restore로 같은 값을 읽는다. 좌표는 모두 1920x1080 기준이며 필터에는
숫자와 이 기기의 파일만 들어간다.
"""

import itertools
import math
import os
import re
import unicodedata
from fractions import Fraction

from . import lettering, orientation, subject, sync
from .core import (
    WorkshopError, file_digest, nearest, parse_json, read_bytes, regular, safe_name, write_json,
)
from .edit import (
    EASES, framing, link_dissolves, need, number, to_frames, turn_of, visible, window,
)
from .library import DEMUXERS, TAGS, TO_709, label
from .subject import CANVAS, FRAME

FILE = "compose.json"
ROW = {"effect", "centers", "rects", "mask", "script", "files"}
CONTENT = ("title_id", "caption_id", "graphic")
# 종류마다 id, kind, in_ms, out_ms 말고 꼭 적을 필드와 골라 적을 필드.
KINDS = {
    "behind_person": (("clip", "space", "box"), CONTENT),
    "follow": (("clip", "target", "box"), (*CONTENT, "ease_ms")),
    "moving_frame": (("clip", "keys"), ("border",)),
    "split": (("clips", "boxes", "audio_cut_id"), ("simultaneous",)),
    "matte_transition": (("clips", "graphic"), ()),
}
# 화면의 구조를 바꾸는 합성. 같은 프레임에 다른 합성과 함께 쓰지 않는다.
STRUCTURE = ("moving_frame", "split", "matte_transition")
SMALLEST, SMALLEST_PICTURE = 16, 96
# 같은 순간이라고 보여 줄 두 화면이 어긋나도 되는 한계(ms). clock.json에 적은 오차까지 더해 잰다.
APART = 100
FINE = "+accurate_rnd+full_chroma_int"


# 계획

def bind(plan, raw):
    """composites를 확인해 plan.effects에 둔다. 하나라도 맞지 않으면 아무것도 묶지 않는다."""
    plan.effects, plan.staged = [], {}
    if not isinstance(raw, list):
        raise WorkshopError("composites는 목록이어야 합니다.")
    if not raw:
        return
    # 보이는 층을 보려면 dissolve가 이어져 있어야 한다. 뒤에 다시 불러도 결과는 같다.
    link_dissolves(plan)
    found = [read(plan, row) for row in raw]
    untangle(found)
    plan.effects = found


def read(plan, raw):
    """합성 하나. 적은 값을 그대로 두고 출력 프레임 f0, f1만 더한다."""
    kind = raw.get("kind") if isinstance(raw, dict) else None
    if not isinstance(kind, str) or kind not in KINDS:
        raise WorkshopError(f"composites: kind는 {', '.join(KINDS)} 가운데 하나입니다.")
    required, optional = KINDS[kind]
    need(raw, {"id", "kind", "in_ms", "out_ms", *required}, optional, f"composites {kind}")
    where = raw["id"]
    if not isinstance(where, str) or safe_name(where, "합성 ID") != where:
        raise WorkshopError("composites: ID는 완성형 한글과 영문, 숫자로 적으세요.")
    effect, (begin, end) = {k: v for k, v in raw.items() if k != "note"}, window(raw, where)
    if "graphic" in raw and kind not in STRUCTURE:
        # 새로 놓는 그림은 overlays의 그림과 같이 양 끝을 올림한다.
        first, last = math.ceil(begin * plan.fps), math.ceil(end * plan.fps)
        if last <= first:
            raise WorkshopError(f"{where}: 한 프레임보다 짧은 구간입니다.")
    else:
        first, last = to_frames(begin, end, plan.fps, where)
    effect |= {"f0": first, "f1": last}
    READ[kind](plan, effect, members(plan, effect))
    return effect


def members(plan, effect):
    """합성에 쓰는 컷. 구간 내내 있어야 하고, 다른 컷이나 정하지 않은 dissolve와 겹치면 안 된다."""
    where, first, last = effect["id"], effect["f0"], effect["f1"]
    names = effect["clips"] if "clips" in effect else [effect["clip"]]
    known = {cut.id: cut for cut in plan.cuts}
    if (not isinstance(names, list) or len(names) != (2 if "clips" in effect else 1)
            or any(not isinstance(name, str) or name not in known for name in names)
            or len(set(names)) != len(names)):
        raise WorkshopError(f"{where}: 화면이 있는 컷의 ID를 {'서로 다르게 둘' if 'clips' in effect else '하나'} "
                            "적으세요.")
    cuts = [known[name] for name in names]
    if any(not cut.f0 <= first < last <= cut.f1 for cut in cuts):
        raise WorkshopError(f"{where}: 컷이 합성 구간 전체를 덮어야 합니다. 짧은 컷을 늘리지 않으니 구간을 "
                            "줄이거나 다시 편집하세요.")
    moments = {first, *(f for cut in plan.cuts for f in (cut.f0, cut.f1) if first < f < last)}
    allowed = [[name] for name in names] if effect["kind"] == "split" else [names]
    if any([cut.id for cut in visible(plan, frame)] not in allowed for frame in moments):
        raise WorkshopError(f"{where}: 이 구간의 일부에서 다른 컷이 보이거나 dissolve와 겹칩니다. 적은 컷만 "
                            "보이는 구간으로 줄이세요.")
    return cuts


def box_of(value, where, least=SMALLEST):
    width, height = CANVAS
    if (not isinstance(value, list) or len(value) != 4 or any(type(v) is not int for v in value)
            or min(value[:2]) < 0 or min(value[2:]) < least
            or value[0] + value[2] > width or value[1] + value[3] > height):
        raise WorkshopError(f"{where}: 상자는 {width}x{height} 안의 정수 [x, y, 폭, 높이]이고 한 변이 "
                            f"{least} 이상이어야 합니다.")
    return value


def job_of(plan, effect):
    """합성에 쓰는 그림의 작업. 정지 그림만 구간만큼 유지하고 전환에는 움직이는 그림만 쓴다."""
    name, count = effect["graphic"], effect["f1"] - effect["f0"]
    job = plan.jobs.get(name) if isinstance(name, str) else None
    if not job:
        raise WorkshopError(f"{effect['id']}: graphic은 gfx로 만들어 이 판에 묶은 그림이어야 합니다.")
    if job["frames"] != count and (job["frames"] != 1 or effect["kind"] in STRUCTURE):
        raise WorkshopError(f"{effect['id']}: {name}은 {job['frames']}프레임인데 {count}프레임 구간에 "
                            "썼습니다. 길이를 맞추세요.")
    return job


def words_of(plan, effect):
    """합성에 쓰는 지명이나 대사. 글은 여기서 받지 않고 titles와 captions의 항목만 가리킨다."""
    title = "title_id" in effect
    name = effect["title_id" if title else "caption_id"]
    item = next((row for row in (plan.titles if title else plan.captions)
                 if isinstance(name, str) and row.id == name), None)
    if not item:
        raise WorkshopError(f"{effect['id']}: {'titles' if title else 'captions'}에 적은 id여야 합니다.")
    if hasattr(item, "phrases") or hasattr(item, "avoid"):
        raise WorkshopError(f"{effect['id']}: 구절 애니메이션과 자동 배치는 장면 합성과 분리하세요.")
    if getattr(item, "pin", False):
        raise WorkshopError(f"{effect['id']}: 장소 핀은 좌상단에 유지하고 장면 합성에 쓰지 마세요.")
    return item


def read_placed(plan, effect, cuts):
    """사람 뒤에 두거나 대상을 따라가는 장식, 지명, 대사 하나."""
    where, chosen = effect["id"], [key for key in CONTENT if key in effect]
    if len(chosen) != 1:
        raise WorkshopError(f"{where}: {', '.join(CONTENT)} 가운데 하나만 적으세요.")
    box_of(effect["box"], where)
    if chosen == ["graphic"]:
        job_of(plan, effect)
    else:
        item = words_of(plan, effect)
        if (item.f0, item.f1) != (effect["f0"], effect["f1"]):
            raise WorkshopError(f"{where}: 지명이나 자막이 보이는 시각과 합성의 in_ms, out_ms가 같아야 "
                                "합니다.")
    if effect["kind"] == "follow":
        subject.target_box(effect)
        number(effect, "ease_ms", 0, 1000, 0, whole=True)
    elif effect["space"] not in ("screen", "picture"):
        raise WorkshopError(f"{where}: space는 screen 또는 picture입니다.")


def read_moving(plan, effect, cuts):
    """화면 전체를 상자에 담아 옮긴다. 비율을 지키므로 그림 밖을 읽거나 일부를 늘리지 않는다."""
    where, keys = effect["id"], effect["keys"]
    if not isinstance(keys, list) or len(keys) < 2:
        raise WorkshopError(f"{where}: keys에는 시작과 끝 상자가 필요합니다.")
    before = None
    for key in keys:
        need(key, {"at_ms", "box"}, {"ease"}, f"{where}: keys")
        at, (_, _, w, h) = number(key, "at_ms", 0, 10**9, whole=True), box_of(
            key["box"], where, SMALLEST_PICTURE)
        if abs(w * CANVAS[1] - h * CANVAS[0]) > CANVAS[0]:
            raise WorkshopError(f"{where}: 상자는 화면과 같은 16:9여야 합니다.")
        if key.get("ease", "smooth") not in EASES:
            raise WorkshopError(f"{where}: ease는 {', '.join(EASES)} 가운데 하나입니다.")
        if at if before is None else at <= before:
            raise WorkshopError(f"{where}: keys의 시각은 합성의 시작인 0부터 차례로 커져야 합니다.")
        before = at
    if before > math.ceil((effect["f1"] - effect["f0"]) * 1000 / plan.fps):
        raise WorkshopError(f"{where}: keys의 시각이 합성 구간을 넘습니다.")
    if "border" in effect:
        need(effect["border"], {"width", "color"}, (), f"{where}: border")
        number(effect["border"], "width", 1, 40, whole=True)
        color = effect["border"]["color"]
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            raise WorkshopError(f"{where}: border의 color는 \"#FFFFFF\" 같은 값이어야 합니다.")
    refuse_masks(plan, effect, cuts)


def read_split(plan, effect, cuts):
    where, boxes = effect["id"], effect["boxes"]
    if not isinstance(boxes, list) or len(boxes) != 2:
        raise WorkshopError(f"{where}: boxes에는 칸 두 개가 필요합니다.")
    (ax, ay, aw, ah), (bx, by, bw, bh) = (box_of(box, where, SMALLEST_PICTURE) for box in boxes)
    if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
        raise WorkshopError(f"{where}: 두 칸이 겹칩니다.")
    refuse_masks(plan, effect, cuts)
    one_voice(plan, effect)
    # 같은 순간인지는 보일 원본 프레임을 고른 뒤 align이 본다.
    if type(effect.get("simultaneous", True)) is not bool:
        raise WorkshopError(f"{where}: simultaneous는 true나 false입니다.")


def read_transition(plan, effect, cuts):
    """이미 있는 dissolve의 겹침 전체만 대신한다. 겹침을 늘리거나 일부만 바꾸지 않는다."""
    under, top = cuts
    if top.under is not under or (effect["f0"], effect["f1"]) != (top.f0, under.f1):
        raise WorkshopError(f"{effect['id']}: clips는 dissolve로 이어진 앞뒤 컷이고, 구간은 두 컷이 겹친 "
                            "구간과 정확히 같아야 합니다.")
    wide, tall = job_of(plan, effect)["size"]
    if abs(wide * CANVAS[1] - tall * CANVAS[0]) * 100 > wide * CANVAS[1]:
        raise WorkshopError(f"{effect['id']}: 전환에 쓰는 그림은 화면과 같은 16:9여야 합니다.")


READ = {"behind_person": read_placed, "follow": read_placed, "moving_frame": read_moving,
        "split": read_split, "matte_transition": read_transition}


def refuse_masks(plan, effect, cuts):
    """화면을 옮기면 완성 화면에 고정한 검은 면이 대상을 놓친다. 전체를 덮는 면만 그대로 둔다."""
    if any(begin < effect["f1"] and end > effect["f0"] and (x, y, w, h) != (0, 0, 1, 1)
           for cut in cuts for x, y, w, h, begin, end in cut.masks):
        instead = ("얼굴이면 화면과 함께 움직이는 컷의 effects로 가리거나 합성을 빼세요." if plan.single else
                   "새 구도에 맞춘 보호를 사용자가 guard box로 정하거나 합성을 빼세요.")
        raise WorkshopError(f"{effect['id']}: 컷에 mask가 있는 구간의 화면은 옮길 수 없습니다. {instead}")


def one_voice(plan, effect):
    """대화의 기준은 소리 컷 하나다. 다른 칸은 화면만 두고, 다른 컷의 J/L 소리는 편집대로 둔다."""
    where, name, step = effect["id"], effect["audio_cut_id"], 1 / plan.fps
    begin, end = effect["f0"] * step, effect["f1"] * step
    voice = next((clip for clip in plan.clips if clip.id == name), None)
    if not voice or voice.place > begin + step or voice.stop < end - step:
        raise WorkshopError(f"{where}: audio_cut_id는 합성 구간 내내 소리가 이어지는 컷이어야 합니다.")
    if any(clip.id in effect["clips"] and clip is not voice and clip.place < end
           and clip.stop > begin for clip in plan.clips):
        raise WorkshopError(f"{where}: 대화의 기준이 아닌 칸에도 소리가 있습니다. 그 컷의 소리를 빼거나 구간 "
                            "밖으로 옮기세요.")


def align(plan):
    """같은 순간이라고 한 split을 모두 맞춰 본다. settle이 출력 프레임마다 보일 원본 프레임을 고른 뒤 부른다."""
    cuts = {cut.id: cut for cut in plan.cuts}
    for effect in plan.effects:
        if effect["kind"] == "split" and effect.get("simultaneous", True):
            same_moment(plan, effect, *(cuts[name] for name in effect["clips"]))


def same_moment(plan, effect, one, two):
    """두 칸이 정말 같은 때인지 실제로 고른 프레임의 PTS와 clock.json으로 확인한다.

    처음과 끝이 맞아도 속도, cadence, 가변 간격 때문에 가운데가 벌어질 수 있으므로 출력 프레임을 모두 본다.
    확인할 수 없으면 같은 순간으로 보이지 않는다.
    """
    where, names = effect["id"], [label(cut.entry) for cut in (one, two)]
    line = (Fraction(1), Fraction(0), 0) if names[0] == names[1] else next(
        (row[1:] for row in sync.lines(plan.guard.study.read(sync.FILE, {}), names[0])
         if row[0] == names[1]), None)
    if not line or "still" in (one.entry["kind"], two.entry["kind"]):
        raise WorkshopError(f"{where}: 두 칸의 공통 시각을 확인할 수 없습니다. clock.json에서 두 원본을 맞추거나, "
                            "같은 순간이 아니면 simultaneous를 false로 적으세요.")

    (rate, shift, doubt), low, high = line, effect["f0"], effect["f1"]
    ones, twos = (map(plan.guard.tracks(cut.entry).ms, cut.picks[low - cut.f0:high - cut.f0])
                  for cut in (one, two))
    for n, (first, second) in enumerate(zip(ones, twos, strict=True), low):
        if abs(rate * first + shift - second) + doubt > APART:
            raise WorkshopError(f"{where}: 출력 {nearest(Fraction(n * 1000) / plan.fps)}ms 근처에서 두 칸에 "
                                f"보이는 프레임의 시각이 오차를 더해 {APART}ms 넘게 어긋납니다. 컷의 위치를 "
                                "맞추거나, 같은 순간이 아니면 simultaneous를 false로 적으세요.")


def untangle(effects):
    """한 프레임에 구조를 바꾸는 합성은 하나만 두고, 나머지도 종류마다 하나씩만 겹친다."""
    if len({effect["id"] for effect in effects}) != len(effects):
        raise WorkshopError("composites: ID가 겹칩니다.")
    said = [effect[key] for effect in effects for key in CONTENT[:2] if key in effect]
    if len(set(said)) != len(said):
        raise WorkshopError("composites: 지명이나 자막 하나를 두 합성에 쓸 수 없습니다.")
    for one, two in itertools.combinations(effects, 2):
        kinds = one["kind"], two["kind"]
        if one["f0"] < two["f1"] and two["f0"] < one["f1"] and (
                kinds[0] == kinds[1] or any(kind in STRUCTURE for kind in kinds)):
            raise WorkshopError(f"{one['id']}, {two['id']}: 같은 구간에 함께 쓸 수 없는 합성입니다. 구간을 "
                                "나누거나 하나를 빼세요.")


def active(plan, low, high):
    return [effect for effect in plan.effects if effect["f0"] < high and effect["f1"] > low]


def edges(plan):
    """합성이 시작하고 끝나는 프레임. 화면 조각은 여기서 반드시 나뉜다."""
    return {frame for effect in plan.effects for frame in (effect["f0"], effect["f1"])}


def layers(plan, frame, base):
    """그 프레임에 실제로 보이는 컷. split은 칸의 순서대로 두 컷이고 나머지는 원래의 층과 같다."""
    for effect in active(plan, frame, frame + 1):
        if effect["kind"] == "split":
            cuts = {cut.id: cut for cut in plan.cuts}
            return [cuts[name] for name in effect["clips"]]
    return base


# 자리와 글자

def travel(keys, moment):
    """moment ms일 때의 상자. ease는 그 키로 들어가는 움직임이다."""
    if moment <= keys[0]["at_ms"]:
        return keys[0]["box"]
    for a, b in itertools.pairwise(keys):
        if moment < b["at_ms"]:
            part = float(moment - a["at_ms"]) / (b["at_ms"] - a["at_ms"])
            part = {"linear": part, "smooth": part * part * (3 - 2 * part),
                    "cut": 0.0}[b.get("ease", "smooth")]
            return [p + (q - p) * part for p, q in zip(a["box"], b["box"])]
    return keys[-1]["box"]


def seat(plan, effect):
    """상자 안의 실제 자리. 그림은 비율을 지켜 상자 가운데에 넣는다."""
    x, y, w, h = effect["box"]
    if "graphic" not in effect:
        return x, y, w, h
    wide, tall = job_of(plan, effect)["size"]
    gain = min(w / wide, h / tall)
    return x + (w - wide * gain) / 2, y + (h - tall * gain) / 2, wide * gain, tall * gain


def shifts(plan, effect):
    """확대하기 전 화면의 점이 실제로 보이는 자리. 프레임마다 (배율, 가로 이동, 세로 이동)이다.

    화면을 그릴 때와 같은 원본 프레임, 방향, 구도, 확대로 orientation.layout을 불러 따로 어림하지 않는다.
    구간 안에서 방향이나 기울기가 바뀌면 같은 점이 다른 곳으로 가므로 맞추지 않고 멈춘다.
    """
    cut, moves, before = next(cut for cut in plan.cuts if cut.id == effect["clip"]), [], None
    tracks = plan.guard.tracks(cut.entry)
    for n in range(effect["f0"], effect["f1"]):
        pts = None if tracks.still else tracks.pts[cut.picks[n - cut.f0]]
        turn = turn_of(plan, cut, pts)
        if before and turn != before:
            moment = nearest(Fraction(n * 1000) / plan.fps)
            raise WorkshopError(f"{effect['id']}: 출력 {moment}ms 근처에서 원본의 방향이나 기울기가 바뀌어 "
                                "picture로 놓을 수 없습니다. 구간을 나누거나 space를 screen으로 바꾸세요.")
        before, size = turn, orientation.upright(cut.entry["video"], turn[0])
        (x, y, wide, _), (left, top, shown, _) = (
            orientation.layout(size, turn[1], cut.crop, cut.fit, CANVAS, zoom)["place"]
            for zoom in (None, framing(cut, n, plan.fps)))
        gain = shown / wide
        moves.append((gain, left - x * gain, top - y * gain))
    return moves


def route(plan, effect, centers):
    """출력 프레임마다의 자리. 화면 밖으로 나가면 잘라 쓰거나 안으로 밀지 않고 멈춘다."""
    kind, count, rects = effect["kind"], effect["f1"] - effect["f0"], []
    if kind in ("split", "matte_transition"):
        return None
    if kind == "moving_frame":
        rects = [travel(effect["keys"], n * 1000 / plan.fps) for n in range(count)]
    elif kind == "follow":
        if not isinstance(centers, list) or len(centers) != count:
            raise WorkshopError(f"{effect['id']}: 추적한 프레임의 수가 구간과 다릅니다.")
        # 첫 프레임에 놓은 간격을 지킨다. ease_ms만큼 앞선 자리까지 평균해 늦고 부드럽게 따라간다.
        (x, y, w, h), start = seat(plan, effect), centers[0]
        lag = nearest(effect.get("ease_ms", 0) * plan.fps / 1000)
        for n in range(count):
            near = centers[max(0, n - lag):n + 1]
            dx, dy = ((sum(axis) / len(near) - zero) * size
                      for axis, zero, size in zip(zip(*near), start, CANVAS))
            rects.append([x + dx, y + dy, w, h])
    else:
        x, y, w, h = seat(plan, effect)
        moves = shifts(plan, effect) if effect["space"] == "picture" else [(1, 0, 0)] * count
        rects = [[x * gain + dx, y * gain + dy, w * gain, h * gain] for gain, dx, dy in moves]
    for n, (x, y, w, h) in enumerate(rects):
        if min(x, y) < -0.5 or x + w > CANVAS[0] + 0.5 or y + h > CANVAS[1] + 0.5:
            moment = nearest(Fraction((effect["f0"] + n) * 1000) / plan.fps)
            raise WorkshopError(f"{effect['id']}: 출력 {moment}ms 근처에서 배치가 화면 밖으로 나갑니다. "
                                "box나 구간을 바꾸거나 이 효과를 빼세요.")
    return [[round(float(value), 3) for value in rect] for rect in rects]


def shape_of(plan, item):
    """글자의 (모양, 움직임, 정렬, 아래 자막인지). style_ref가 없으면 기본 ASS의 값이다."""
    title = any(row is item for row in plan.titles)
    plain = {"font_size": 48 if title else 54, "outline": 3, "spacing": 0}
    look, keys = (item.style.look, item.style.keys) if item.style else (plain, ())
    align = lettering.ALIGNS[look.get("align", "left" if title else "center")]
    return look, getattr(item, "motion", keys), align, not title and not item.top


def roomy(plan, effect):
    """글자를 자르거나 멋대로 줄을 바꾸지 않도록, 넉넉히 잰 크기가 상자를 넘으면 멈춘다."""
    item = words_of(plan, effect)
    look, keys, _, _ = shape_of(plan, item)
    rows, size, (_, _, w, h) = item.text.splitlines(), look["font_size"], effect["box"]
    wide = max((sum(1 if unicodedata.east_asian_width(mark) in "WF" else 0.65 for mark in row) * size
                + look["spacing"] * len(row) for row in rows), default=0)
    grown, rim = max([1, *(key[4] for key in keys)]), 2 * look["outline"]
    if not rows or wide * grown + rim > w or len(rows) * size * grown + rim > h:
        raise WorkshopError(f"{effect['id']}: 글자가 상자보다 큽니다. box를 넓히거나 글자 크기를 줄이세요.")


def script(plan, effect, rects):
    """글자 하나만 든 ASS. 0초가 합성의 첫 프레임이다.

    글과 스타일은 평소의 자막과 같은 subtitles가 만들고, 여기서는 프레임마다의 자리와 크기만 정한다.
    """
    from .render import subtitles

    item = words_of(plan, effect)
    head, _, events = subtitles(plan, effect["f0"], effect["f1"], *CANVAS,
                                only_id=item.id).partition("\nDialogue: ")
    fields = events.partition("\n")[0].split(",", 9)
    if len(fields) != 10:
        raise WorkshopError(f"{effect['id']}: 합성에 쓸 글자를 만들지 못했습니다.")
    text = lettering.words(item)
    look, keys, align, bottom = shape_of(plan, item)

    def stamp(frame):
        value = max(0, round((frame - Fraction(1, 2)) / plan.fps * 100))
        return f"{value // 360000}:{value // 6000 % 60:02d}:{value // 100 % 60:02d}.{value % 100:02d}"

    spans = []
    for n, (x, y, w, h) in enumerate(rects):
        dx, dy, opacity, scale = lettering.value_at(keys, n * 1000 / plan.fps)
        gain = w / effect["box"][2]
        size = round(scale * gain * 100, 2)
        left, top = x + w * (align - 1) / 2 + dx * gain, y + (h if bottom else 0) + dy * gain
        tags = (f"{{\\q2\\an{align + (0 if bottom else 6)}\\pos({left:.2f},{top:.2f})\\fscx{size}"
                f"\\fscy{size}\\bord{round(look['outline'] * gain, 2)}"
                f"\\alpha&H{round((1 - opacity) * 255):02X}&}}")
        if spans and spans[-1][2] == tags:
            spans[-1][1] = n + 1
        else:
            spans.append([n, n + 1, tags])
    return "\n".join([head, *(f"Dialogue: 0,{stamp(begin)},{stamp(end)},{fields[3]},,0,0,0,,{tags}{text}"
                              for begin, end, tags in spans), ""])


# 준비와 동결

def prepare(plan, room, layer_provider, span=None):
    """자리, 윤곽, 글자를 한 번만 정해 room에 둔다. 피부 보정까지 정해진 plan을 받는다.

    span이 [low, high)면 그 구간에 걸친 합성만 준비한다. 부분 출력에서만 쓴다.
    """
    plan.staged, rows = {}, []
    for order, effect in enumerate(plan.effects):
        if span and not (effect["f0"] < span[1] and effect["f1"] > span[0]):
            continue
        kind, centers, mask, text = effect["kind"], None, None, None
        spoken = any(key in effect for key in CONTENT[:2])
        if spoken:
            roomy(plan, effect)
        if kind == "follow":
            centers = subject.prepare(plan, effect, room, layer_provider)["centers"]
        rects = route(plan, effect, centers)
        if spoken:
            text = f"text-{order:03d}.ass"
            with open(room / text, "x", encoding="utf-8") as sink:
                sink.write(script(plan, effect, rects))
            (room / text).chmod(0o400)
        if kind == "behind_person":
            mask = subject.prepare(plan, effect, room, layer_provider)["mask"]
            check_matte(effect, room, mask)
        rows.append({"effect": effect, "centers": centers, "rects": rects, "mask": mask,
                     "script": text, "files": {name: file_digest(room / name)
                                               for name in (mask, text) if name}})
    if rows:
        write_json(room / FILE, {"version": 1, "effects": rows}, new=True, mode=0o400)
    plan.staged = {row["effect"]["id"]: row for row in rows}


def check_matte(effect, room, name):
    size = FRAME * (effect["f1"] - effect["f0"])
    if os.path.basename(name) != name or regular(room / name, "윤곽").stat().st_size != size:
        raise WorkshopError(f"{effect['id']}: 사람의 윤곽이 구간의 모든 프레임을 담고 있지 않습니다.")


def restore(plan, room):
    """동결한 값을 그대로 되돌린다. 사람과 대상을 다시 찾지 않으며, 편집과 다르면 만들지 않는다."""
    plan.staged, changed = {}, WorkshopError(
        "동결한 장면 합성이 편집과 다릅니다. 새 revision을 만드세요.")
    if not plan.effects:
        if os.path.lexists(room / FILE):
            raise changed
        return
    rows = parse_json(read_bytes(room / FILE, "장면 합성"), "장면 합성").get("effects")
    if (not isinstance(rows, list) or any(not isinstance(row, dict) or row.keys() != ROW for row in rows)
            or [row["effect"] for row in rows] != plan.effects):
        raise changed
    for effect, row in zip(plan.effects, rows):
        spoken = any(key in effect for key in CONTENT[:2])
        if (row["rects"] != route(plan, effect, row["centers"]) or bool(row["script"]) != spoken
                or bool(row["mask"]) != (effect["kind"] == "behind_person")
                or row["files"].keys() != {name for name in (row["mask"], row["script"]) if name}):
            raise changed
        for name, content in row["files"].items():
            if (os.path.basename(name) != name
                    or file_digest(regular(room / name, "장면 합성")) != content):
                raise changed
        if row["mask"]:
            check_matte(effect, room, row["mask"])
        if spoken and (read_bytes(room / row["script"], "장면 합성").decode("utf-8")
                       != script(plan, effect, row["rects"])):
            raise changed
    plan.staged = {row["effect"]["id"]: row for row in rows}


# 그리기

class Board:
    """화면 조각 하나의 합성 그래프. 모두 RGB에서 섞고 마지막에 한 번만 되돌린다."""

    def __init__(self, plan, low, high, size, graph, inputs, first, room):
        self.plan, self.low, self.high, self.count = plan, low, high, high - low
        self.width, self.height = size
        self.scale, self.step = size[0] / CANVAS[0], 1 / plan.fps
        self.graph, self.inputs, self.first, self.room, self.made = graph, inputs, first, room, 0

    def name(self):
        self.made += 1
        return f"x{self.made}"

    def link(self, sources, chain):
        name = self.name()
        self.graph.append("".join(f"[{source}]" for source in sources) + f"{chain}[{name}]")
        return name

    def twice(self, source):
        one, two = self.name(), self.name()
        self.graph.append(f"[{source}]split=2[{one}][{two}]")
        return one, two

    def open(self, demuxer, path, *options):
        self.inputs.append(["-protocol_whitelist", "file", "-f", demuxer, *map(str, options),
                            "-i", str(path)])
        return f"{self.first + len(self.inputs) - 1}:v"

    def ground(self):
        return self.link((), f"color=c=black:s={self.width}x{self.height}:r={self.plan.fps},"
                             f"trim=end_frame={self.count},format=gbrp")

    def snap(self, rect):
        """이 크기의 화면에서의 픽셀. 양 끝을 따로 맞춰 가장자리가 앞뒤로 떨리지 않는다."""
        x, y, w, h = (value * self.scale for value in rect)
        left, top = nearest(x), nearest(y)
        return left, top, max(1, nearest(x + w) - left), max(1, nearest(y + h) - top)

    def curve(self, values):
        """프레임마다의 정수를 시각 t의 식 하나로 적는다. n은 필터마다 세는 때가 달라 쓰지 않는다."""
        def part(a, b):
            if min(values[a:b]) == max(values[a:b]):
                return str(values[a])
            middle = (a + b) // 2
            edge = float((middle - Fraction(1, 2)) * self.step)
            return f"if(lt(t,{edge:.6f}),{part(a, middle)},{part(middle, b)})"
        return f"'{part(0, len(values))}'"

    def over(self, below, above, x, y):
        base = self.link([below], "format=gbrp")
        return self.link([base, above], f"overlay=x={x}:y={y}:format=gbrp:alpha=premultiplied:"
                                        "eof_action=repeat")

    def put(self, below, above, effect, row, kernel):
        """알파를 곱한 gbrap 그림을 프레임마다의 자리와 크기로 놓는다."""
        at = slice(self.low - effect["f0"], self.high - effect["f0"])
        x, y, w, h = (self.curve(axis) for axis in zip(*map(self.snap, row["rects"][at])))
        sized = self.link([above], f"scale=w={w}:h={h}:eval=frame:flags={kernel}{FINE}")
        return self.over(below, sized, x, y)

    def art(self, effect, chain):
        """직접 그린 그림에서 이 조각에 보일 프레임만 고른다. 정지 그림은 조각 내내 되풀이한다."""
        job, first = job_of(self.plan, effect), self.low - effect["f0"]
        demuxer = DEMUXERS.get(job["path"].suffix.lower())
        if not demuxer:
            raise WorkshopError("그래픽 결과의 형식을 읽을 수 없습니다. gfx로 다시 만드세요.")
        picked = (f"trim=end_frame=1,loop=loop={self.count - 1}:size=1:start=0" if job["frames"] == 1
                  else f"trim=start_frame={first}:end_frame={first + self.count}")
        return self.link([self.open(demuxer, job["path"])],
                         f"{picked},settb={self.step},setpts=N,{chain}")

    def weight(self):
        """0~255의 회색을 이 화면 크기의 섞는 비율로 바꾸는 필터."""
        return (f"format=gray,setparams=range=pc,scale={self.width}:{self.height}:"
                f"flags=bilinear{FINE},format=gbrp")

    def content(self, below, effect, row):
        """장식이나 글자 하나를 화면에 놓는다."""
        if "graphic" in effect:
            art = self.art(effect, "format=gbrap16le,premultiply=inplace=1,format=gbrap")
            return self.put(below, art, effect, row, "bilinear")
        # ASS의 0초는 합성의 첫 프레임이다. 조각의 시각을 그만큼 옮겼다가 되돌린다. 문구와 글꼴은 segment가
        # 자기 작업 폴더에 같은 이름으로 이어 둔 파일만 연다.
        shift, fonts = self.low - effect["f0"], ":fontsdir=fonts" if self.plan.fonts else ""
        return self.link([below], f"settb={self.step},setpts=PTS+{shift},"
                                  f"ass=filename={row['script']}{fonts},"
                                  f"setpts=PTS-{shift},format=gbrp")


def draw_behind(board, effect, row, current):
    """장식이나 글자를 놓은 화면에, 같은 화면의 사람만 다시 앞에 세운다. 둘 다 이미 가린 화면이다."""
    under, person = board.twice(current)
    drawn, person = board.content(under, effect, row), board.link([person], "format=gbrp")
    source = board.open("rawvideo", board.room / row["mask"], "-pixel_format", "gray", "-video_size",
                        f"{CANVAS[0]}x{CANVAS[1]}", "-framerate", board.plan.fps,
                        "-skip_initial_bytes", (board.low - effect["f0"]) * FRAME)
    matte = board.link([source], f"trim=end_frame={board.count},settb={board.step},setpts=N,"
                                 f"{board.weight()}")
    return board.link([drawn, person, matte], "maskedmerge")


def draw_follow(board, effect, row, current):
    return board.content(current, effect, row)


def draw_moving(board, effect, row, current):
    """테두리를 화면에 먼저 그리고 함께 옮긴다. 상자 밖은 검은 바탕이다."""
    chain, border = "format=gbrp", effect.get("border")
    if border:
        thick = max(1, nearest(border["width"] * board.scale))
        chain += (f",fillborders=left={thick}:right={thick}:top={thick}:bottom={thick}:mode=fixed:"
                  f"color=0x{border['color'][1:]}")
    framed = board.link([current], f"{chain},format=gbrap")
    return board.put(board.ground(), framed, effect, row, "bicubic")


def draw_split(board, effect, row, current):
    """두 컷을 칸에 맞춰 줄이고 넘치는 쪽은 가운데를 남긴다. 어느 쪽을 남길지는 컷의 crop과 zoom이 정한다."""
    below = board.ground()
    for order, box in enumerate(effect["boxes"]):
        left, top, wide, tall = board.snap(box)
        gain = max(wide / board.width, tall / board.height)
        w, h = max(wide, nearest(board.width * gain)), max(tall, nearest(board.height * gain))
        part = board.link([f"v{order}"], f"format=gbrp,scale={w}:{h}:flags=bicubic{FINE},"
                                         f"crop={wide}:{tall}:{(w - wide) // 2}:{(h - tall) // 2},"
                                         "format=gbrap")
        below = board.over(below, part, left, top)
    return below


def draw_transition(board, effect, row, current):
    """그림의 불투명한 곳부터 다음 컷이 나온다. 그림의 색은 쓰지 않는다."""
    shape = board.art(effect, f"format=yuva444p,alphaextract,{board.weight()}")
    under, top = (board.link([name], "format=gbrp") for name in ("v0", "v1"))
    return board.link([under, top, shape], "maskedmerge")


# 한 조각에 겹치면 이 순서로 그린다. 따라가는 장식은 사람보다 앞에 있다.
DRAW = {"moving_frame": draw_moving, "split": draw_split, "matte_transition": draw_transition,
        "behind_person": draw_behind, "follow": draw_follow}


def render(plan, low, high, width, height, graph, current, inputs, room):
    """[low, high)의 합성을 graph와 inputs에 더하고 마지막 화면의 이름을 준다.

    graph에는 layers의 순서대로 [v0], [v1]이 있어야 한다. inputs에 더한 입력의 번호는 층, 기존 오버레이,
    기존 그림의 입력 다음부터 센다. 부른 쪽은 room의 파일을 ffmpeg의 작업 폴더에 같은 이름으로 잇는다.
    """
    here = active(plan, low, high)
    if not here:
        return current
    if width * CANVAS[1] != height * CANVAS[0]:
        raise WorkshopError("장면 합성은 16:9 화면에서만 씁니다.")
    if any(not effect["f0"] <= low < high <= effect["f1"] or effect["id"] not in plan.staged
           for effect in here):
        raise WorkshopError("준비하지 않았거나 화면 조각의 경계와 맞지 않는 장면 합성입니다.")
    first = len(layers(plan, low, visible(plan, low))) + sum(
        item.f0 < high and item.f1 > low for item in (*plan.overlays, *plan.decorations))
    board = Board(plan, low, high, (width, height), graph, inputs, first, room)
    for effect in sorted(here, key=lambda effect: list(DRAW).index(effect["kind"])):
        current = DRAW[effect["kind"]](board, effect, plan.staged[effect["id"]], current)
    return board.link([current], f"{TO_709},format=yuv420p,{TAGS},settb={board.step}")
