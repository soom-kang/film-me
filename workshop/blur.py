"""요청받은 사람의 얼굴을 요청받은 시간에만 가린다.

계약 1.5는 face_tracks가 등장 근거와 마스크를 대조한다. 그 동결본은 회전 후의 타원 좌표다.
계약 1.4는 컷에 face_blur가 있을 때만 쓴다. 그 컷의 그 구간만 FilmVision으로 보고, 다른 원본이나 구간은
살피지 않는다. 찾은 사람을 번호나 허락으로 남기지 않는다. 자리는 미리보기에서 한 번만 정해 동결하므로 Master는
사람을 다시 찾지 않는다.

원은 [x, y, 반지름]이고 회전 전 저장 픽셀의 비율이다. FilmVision이 회전, 크롭, 확대보다 먼저 원 안을 흐리므로
구도를 바꾸거나 합성에 써도 같은 얼굴을 덮는다. 누구인지 분명하지 않으면 짐작해 덮지 않고 멈춘다.
"""

import itertools
import math
import os
from fractions import Fraction

from . import orientation
from .bridge import tools
from .core import (
    WorkshopError, cache_dir, cache_key, nearest, parse_json, read_bytes, ready, scratch, write_json,
)
from .edit import FACE_BLUR, turn_of
from .library import identity, label, source_path
from .sight import FINE_INTERVAL, INTERVAL, MARGIN, NATIVE, SCAN_SIDE, look

# 줄인 화면으로 먼저 찾고, 분명하지 않을 때만 원본 해상도로 한 번 더 찾는다.
LOOKS = (SCAN_SIDE, False, INTERVAL), (NATIVE, True, FINE_INTERVAL)
# 대상을 잠깐 놓쳐도 마지막 자리를 넓혀 덮어 두는 가장 긴 원본 프레임 수.
PATIENCE = 10
STEADY = 3
# 화면 가운데에 있는 사람이라고 하려면 다음 사람보다 이만큼(화면 폭의 비율) 더 가까워야 한다.
CENTERED = 0.1
INSTEAD = ("그 사람이 보이는 때로 구간을 줄이거나, keys로 자리를 직접 적거나, 대체 컷이나 다른 구도를 "
           "쓰세요.")


class Unclear(WorkshopError):
    """가릴 사람을 하나로 정하거나 끝까지 따라갈 수 없다."""


def settle(plan, low, high):
    """출력 [low, high)에 걸친 가림의 자리를 프레임마다 정한다."""
    if getattr(plan, "balanced", False):
        # 효과가 없는 컷도 face_tracks의 등장 대조를 끝낸 판이어야 한다.
        binding = getattr(plan, "face_binding", {})
        if (binding.get("edit") != plan.digest or
                (plan.has_reactions and binding.get("visual") != plan.visual_key)):
            raise WorkshopError("편집에 맞는 얼굴 분석 또는 동결본이 필요합니다.")
        return
    for cut in plan.cuts:
        for item in cut.blurs:
            if item.spots is None and item.f0 < high and item.f1 > low:
                item.spots = (placed if item.keys else tracked)(plan, cut, item)


def circles(cut, n):
    """출력 n번째 프레임에서 이 컷에 덮을 원. 자리를 정하지 않은 가림을 빠뜨린 채 그리지 않는다."""
    found = []
    for item in cut.blurs:
        if item.f0 <= n < item.f1:
            if item.spots is None:
                raise WorkshopError(f"{cut.id}: {item.target}을 가릴 자리를 정하지 않았습니다.")
            spots = item.spots[n - item.f0]
            if hasattr(item, "selection"):
                found.extend({"ellipse": orientation.ellipse_to_stored(
                    cut.entry["video"], item.rotate, spot)} for spot in spots)
            else:
                found += spots
    return found


def heading(plan, cut, item):
    """가림 구간의 회전. 중간에 바뀌면 적은 좌표의 뜻도 바뀌므로 나누게 한다."""
    tracks = plan.guard.tracks(cut.entry)
    turns = {turn_of(plan, cut, None if tracks.still else tracks.pts[index])[0]
             for index in set(cut.picks[item.f0 - cut.f0:item.f1 - cut.f0])}
    if len(turns) > 1:
        raise WorkshopError(f"{cut.id}: {item.target}의 가림 구간에서 원본의 방향이 바뀝니다. 방향마다 "
                            "effects를 나누세요.")
    return turns.pop()


# 직접 적은 자리

def between(keys, moment):
    """moment ms일 때의 상자. 두 점 사이는 곧게 잇는다."""
    if moment <= keys[0][0]:
        return keys[0][1]
    for (begin, one), (end, two) in itertools.pairwise(keys):
        if moment < end:
            part = float((moment - begin) / (end - begin))
            return [a + (b - a) * part for a, b in zip(one, two)]
    return keys[-1][1]


def placed(plan, cut, item):
    """적은 상자를 모두 덮는 원."""
    video, rotate, spots = cut.entry["video"], heading(plan, cut, item), []
    width, height = orientation.upright(video, rotate)
    for n in range(item.f0, item.f1):
        x, y, w, h = between(item.keys, Fraction(n - cut.f0) * 1000 / plan.fps)
        u, v = orientation.to_stored(x + w / 2, y + h / 2, rotate)
        radius = math.hypot(w * width, h * height) / 2 / video["width"]
        spots.append([[round(u, 5), round(v, 5), round(radius, 5)]])
    return spots


# 요청한 구간에서 따라가기

def tracked(plan, cut, item):
    """고른 얼굴을 구간의 원본 프레임마다 따라간다. 같은 요청이면 앞서 구한 자리를 다시 쓴다."""
    run, entry, tracks = plan.run, cut.entry, plan.guard.tracks(cut.entry)
    used, rotate = cut.picks[item.f0 - cut.f0:item.f1 - cut.f0], heading(plan, cut, item)
    first, last = used[0], used[-1]
    span = None if tracks.still else (tracks.pts[first], tracks.pts[last] + 1)
    key = cache_key(run, FACE_BLUR, identity(entry), span, rotate, item.target, item.box, LOOKS,
                    MARGIN, PATIENCE, STEADY, tools())
    target = cache_dir(run, "blurs") / f"{key}.json"
    if not ready(target):
        print(f"{cut.id}: 요청한 구간에서 {item.target}의 얼굴을 찾습니다.", flush=True)
        path = search(plan, cut, item, rotate, span)
        with scratch(run) as room:
            write_json(room / "path.json", {"path": path}, mode=0o400)
            source_path(run, entry)
            os.replace(room / "path.json", target)
    path = parse_json(read_bytes(target, "얼굴의 자리"), "얼굴의 자리")["path"]
    if len(path) != last - first + 1:
        raise WorkshopError(f"{cut.id}: 보관한 얼굴의 자리가 구간과 다릅니다.")
    return [path[index - first] for index in used]


def search(plan, cut, item, rotate, span):
    tracks, failure = plan.guard.tracks(cut.entry), None
    first, last = cut.picks[item.f0 - cut.f0], cut.picks[item.f1 - 1 - cut.f0]
    wanted = [0] if tracks.still else tracks.pts[first:last + 1]
    for side, tiles, interval in LOOKS:
        pts, seen, _ = look(plan.run, cut.entry, side, rotate, tiles, interval, span)
        if pts != wanted:
            raise WorkshopError(f"{cut.id}: 얼굴을 찾은 프레임이 편집에 고른 프레임과 다릅니다.")
        try:
            return steady(follow(plan, cut, item, seen, rotate))
        except Unclear as error:
            failure = error
    raise failure


def choose(cut, item, people, rotate):
    """구간의 첫 화면에서 가릴 사람 하나. 맞는 사람이 없거나 둘 이상이면 고르지 않는다."""
    video = cut.entry["video"]
    width = orientation.upright(video, rotate)[0]
    row = sorted(((orientation.to_upright(person["x"], person["y"], rotate), person)
                  for person in people if person["k"] != "lost"), key=lambda pair: pair[0])
    if item.box:
        x, y, w, h = item.box
        row = [pair for pair in row if x <= pair[0][0] <= x + w and y <= pair[0][1] <= y + h]
        clear = len(row) == 1
    elif item.target == "only_person":
        clear = len(row) == 1
    elif item.target == "center_person":
        row.sort(key=lambda pair: abs(pair[0][0] - 0.5))
        gaps = [abs(spot[0] - 0.5) for spot, _ in row]
        clear = len(row) > 1 and gaps[1] - gaps[0] > CENTERED
    else:
        row = row[::-1] if item.target == "right_person" else row
        # 위아래로 서 있는 두 사람은 왼쪽과 오른쪽으로 가를 수 없다.
        clear = len(row) > 1 and (abs(row[0][0][0] - row[1][0][0]) * width
                                  > row[0][1]["r"] * video["width"] / 2)
    if not clear or row[0][1]["u"]:
        where = "box 안에" if item.box else "첫 화면에"
        raise Unclear(f"{cut.id}: {item.target}을 하나로 정할 수 없습니다. {where} 알아본 사람이 {len(row)}명"
                      "입니다. 화면을 보고 얼굴 하나만 담은 box를 적으세요. 그래도 분명하지 않으면 사용자에게 "
                      "위치나 옷차림을 한 번만 물으세요.")
    return row[0][1]


def kin(one, two, aspect):
    """번호가 바뀌었어도 앞 프레임의 그 사람으로 볼 수 있을 만큼 가깝고 크기가 비슷한지."""
    small, large = sorted((one["r"], two["r"]))
    mixed = one["k"] != two["k"]
    gap = math.hypot(two["x"] - one["x"], (two["y"] - one["y"]) * aspect)
    return large < (3 if mixed else 2) * small and gap < (0.5 if mixed else 0.8) * large


def follow(plan, cut, item, seen, rotate):
    """원본 프레임마다 덮을 원. 다른 사람으로 옮겨 붙을 수 있으면 잇지 않고 멈춘다.

    FilmVision은 사람이 스치거나 다시 나타나면 번호를 새로 준다. 그때는 가까운 후보가 하나뿐일 때만 잇는다.
    겹쳐서 가를 수 없는 짧은 동안에는 겹친 사람까지 함께 덮는다.
    """
    video = cut.entry["video"]
    now, vague, path = choose(cut, item, seen[0], rotate), 0, []

    def missed(at):
        first = cut.picks[item.f0 - cut.f0]
        n = next(n for n in range(item.f0, item.f1) if cut.picks[n - cut.f0] - first >= at)
        moment = nearest(Fraction(n - cut.f0) * 1000 / plan.fps)
        return Unclear(f"{cut.id}: 컷의 {moment}ms 근처에서 {item.target}을 놓쳤거나 다른 사람과 가를 수 "
                       f"없습니다. {INSTEAD}")

    for at, people in enumerate(seen):
        near = [person for person in people if kin(now, person, video["height"] / video["width"])]
        same = next((person for person in people if person["id"] == now["id"]), None)
        if not same and len(near) != 1:
            raise missed(at)
        now = same or near[0]
        vague = vague + 1 if now["u"] or now["k"] == "lost" else 0
        if vague > PATIENCE:
            raise missed(at - vague + 1)
        mingled = [person for person in near if person["id"] != now["id"]] if now["u"] else []
        path.append([[person["x"], person["y"], person["r"] * MARGIN[person["k"]]]
                     for person in (now, *mingled)])
    if now["k"] == "lost":
        # 다시 나타난 것을 보지 못했으므로 마지막 자리가 맞는지 알 수 없다.
        raise missed(len(seen) - vague)
    return path


def steady(path):
    """원이 떨리거나 갑자기 줄지 않도록 가까운 프레임에서 가장 큰 반지름을 쓴다."""
    wide = [max(radius for _, _, radius in spots) for spots in path]
    return [[[round(x, 5), round(y, 5), round(max(wide[max(0, n - STEADY):n + STEADY + 1]), 5)]
             for x, y, _ in spots] for n, spots in enumerate(path)]


# 동결

def facts(cut, item):
    row = {"cut": cut.id, "source": label(cut.entry), "target": item.target,
           "frames": [item.f0, item.f1]}
    if hasattr(item, "selection"):
        row.update(analysis=item.analysis, selection=item.selection, tracks=item.tracks,
                   strength=item.strength, preset=item.effective, rotate=item.rotate,
                   temporary=item.temporary is not None)
    return row


def record(plan):
    """동결할 가림. 좌표가 들어 있으므로 private의 동결본에만 둔다."""
    if getattr(plan, "balanced", False):
        settle(plan, 0, plan.frames)
        if plan.face_binding.get("observation"):
            raise WorkshopError("관찰용 위치는 동결할 수 없습니다.")
        return {"faces": plan.face_binding, "blurs": [
            facts(cut, item) | {"spots": item.spots} for cut in (*plan.cuts, *plan.overlays)
            for item in cut.blurs]}
    return {"blurs": [facts(cut, item) | {"spots": item.spots}
                      for cut in plan.cuts for item in cut.blurs]}


def restore(plan, kept):
    """동결한 자리를 그대로 되돌린다. 얼굴을 다시 찾지 않으며, 편집과 다르면 만들지 않는다."""
    changed = WorkshopError("동결한 얼굴 가림이 편집과 다릅니다. 새 revision을 만드세요.")
    rows = kept.get("blurs") if isinstance(kept, dict) else None
    balanced = getattr(plan, "balanced", False)
    layers = plan.cuts
    if balanced:
        from .face_tracks import scope_of
        binding = kept.get("faces") if isinstance(kept, dict) else None
        if (not isinstance(binding, dict) or binding.get("edit") != plan.digest
                or (plan.has_reactions and binding.get("visual") != plan.visual_key)
                or binding.get("observation") or binding.get("profile") not in
                ("pilot", "micro", "balanced", "conform")):
            raise changed
        layers = [*layers, *plan.overlays]
        scenes = {s["cut"]: s for s in binding["scenes"]}
        if scenes or any(cut.blurs or cut.presence for cut in layers):
            for cut in layers:
                scope, _ = scope_of(plan, cut)
                if any(scenes.get(cut.id, {}).get(k) != v for k, v in scope.items()):
                    raise changed
    items = [(cut, item) for cut in layers for item in cut.blurs]
    if not isinstance(rows, list) or len(rows) != len(items):
        raise changed
    for (cut, item), row in zip(items, rows):
        if not isinstance(row, dict):
            raise changed
        spots = row.get("spots")
        if balanced:
            item.rotate = scenes[cut.id]["rotate"]
            item.effective = ("privacy" if item.preset == "privacy" else
                              "natural" if binding["profile"] == "conform" else "fast")
            if not isinstance(spots, list) or not all(isinstance(frame, list) and all(
                    isinstance(e, list) and len(e) == 6 and all(
                        type(v) in (int, float) and math.isfinite(v) for v in e)
                    and 0 <= e[0] <= 1 and 0 <= e[1] <= 1 and min(e[2], e[3], e[5]) > 0
                    for e in frame) for frame in spots):
                raise changed
        if (row != facts(cut, item) | {"spots": spots} or not isinstance(spots, list)
                or len(spots) != item.f1 - item.f0
                or ((not balanced or item.keys) and not all(spots))):
            raise changed
        item.spots = spots
    if balanced:
        plan.face_binding = binding


def summary(plan, low, high):
    """[low, high)에 적용한 가림. 만든 뒤 화면에서 확인할 곳을 알린다."""
    def milliseconds(frame):
        return nearest(Fraction(frame) * 1000 / plan.fps)

    layers = [*plan.cuts, *plan.overlays] if getattr(plan, "balanced", False) else plan.cuts
    return [{"cut": cut.id, "type": FACE_BLUR, "target": item.target,
             "edit_ms": [milliseconds(max(low, item.f0)), milliseconds(min(high, item.f1))]}
            for cut in layers for item in cut.blurs if item.f0 < high and item.f1 > low]
