"""구간별 방향과 화면 구도 계산.

방향은 저장 픽셀에서 바른 화면까지의 전체 회전이다. 디코드에서는 자동회전을 끄고, 여기서 만든
회전과 기울기와 구도를 FilmVision이 한 번의 변환으로 적용한다. 다른 곳에서는 돌리지 않는다.
"""

import math
from bisect import bisect_left

from .core import WorkshopError
from .library import label, overlay_ready

TURNS = (0, 90, 180, 270)
MAX_TILT = 15
FILE = "orientation.json"


def upright(video, rotate):
    size = video["width"], video["height"]
    return size[::-1] if rotate in (90, 270) else size


def cover(size, tilt):
    """기울기를 바로잡은 뒤 빈 모서리가 남지 않게 하는 최소 배율."""
    angle = math.radians(abs(tilt))
    width, height = size
    return max((width * math.cos(angle) + height * math.sin(angle)) / width,
               (width * math.sin(angle) + height * math.cos(angle)) / height)


def to_stored(x, y, rotate):
    """바른 화면의 비율 좌표를 회전 전 저장 픽셀의 비율로 되돌린다."""
    return {0: (x, y), 90: (y, 1 - x), 180: (1 - x, 1 - y), 270: (1 - y, x)}[rotate]


def box_to_stored(box, rotate):
    x, y, w, h = box
    a, b = to_stored(x, y, rotate), to_stored(x + w, y + h, rotate)
    return [min(a[0], b[0]), min(a[1], b[1]), abs(a[0] - b[0]), abs(a[1] - b[1])]


def ellipse_to_stored(video, rotate, ellipse):
    """원본 좌표로 한 번만 역회전한다. 두 반축과 Gaussian σ의 단위는 저장 화면 폭이다."""
    x, y, rx, ry, angle, sigma = ellipse
    w, h = upright(video, rotate)
    scale = video["width"]
    return [*to_stored(x, y, rotate), rx * w / scale, ry * h / scale,
            angle - math.radians(rotate), sigma * w / scale]


def to_upright(x, y, rotate):
    return {0: (x, y), 90: (1 - y, x), 180: (1 - x, 1 - y), 270: (y, 1 - x)}[rotate]


def rows(published, entry):
    return published.get(label(entry), [])


def decided(published, entry, first=None, last=None):
    """[first, last) 전체의 방향이 확정됐는지. 범위를 빼면 원본 전체다."""
    if not entry["video"]:
        return True
    found = rows(published, entry)
    if entry["kind"] != "still" and first is not None:
        found = [row for row in found if row["in_pts"] < last and row["out_pts"] > first]
    return bool(found) and all(row["state"] == "fixed" for row in found)


def turn_at(published, entry, pts):
    """그 프레임에 적용할 (회전, 기울기). 정해지지 않았으면 파일에 적힌 방향을 임시로 쓴다."""
    for row in rows(published, entry):
        inside = entry["kind"] == "still" or row["in_pts"] <= pts < row["out_pts"]
        if inside and row["state"] == "fixed":
            return row["rotate_cw"], row["tilt_deg"]
    return entry["video"]["rotation"], 0


def headings(published, entry, pts, first, last):
    """[first, last) 프레임을 회전이 같은 것끼리 나눠 (처음, 끝, 회전)으로 준다."""
    if entry["kind"] == "still":
        return [(first, last, turn_at(published, entry, None)[0])]
    edges = [first]
    for row in rows(published, entry):
        at = bisect_left(pts, row["in_pts"])
        if edges[-1] < at < last:
            edges.append(at)
    parts = []
    for a, b in zip(edges, [*edges[1:], last]):
        turn = turn_at(published, entry, pts[a])[0]
        if parts and parts[-1][2] == turn:
            parts[-1] = (parts[-1][0], b, turn)
        else:
            parts.append((a, b, turn))
    return parts


def turned(before, after, entry, pts):
    """회전이 달라진 프레임 구간과 새 회전. 없어진 경계와 새로 생긴 경계를 모두 본다."""
    if entry["kind"] == "still":
        now = turn_at(after, entry, None)[0]
        return [(0, 1, now)] if now != turn_at(before, entry, None)[0] else []
    whole = 0, len(pts)
    edges = sorted({a for past in (before, after) for a, *_ in headings(past, entry, pts, *whole)})
    changed = []
    for a, b in zip(edges, [*edges[1:], len(pts)]):
        now = turn_at(after, entry, pts[a])[0]
        if now != turn_at(before, entry, pts[a])[0]:
            changed.append((a, b, now))
    return changed


def layout(size, tilt, crop, fit, canvas, zoom=None):
    """바른 화면의 어느 부분이 출력 픽셀의 어디에 놓이는지 구한다. zoom은 (배율, cx, cy)다."""
    width, height = canvas
    x, y, w, h = crop or (0.0, 0.0, 1.0, 1.0)
    real = w * size[0], h * size[1]
    scale = (max if fit == "cover" else min)(width / real[0], height / real[1])
    wide, tall = real[0] * scale, real[1] * scale
    place = [(width - wide) / 2, (height - tall) / 2, wide, tall]
    if zoom:
        gain, cx, cy = zoom
        left, top = cx * width - width / (2 * gain), cy * height - height / (2 * gain)
        place = [(place[0] - left) * gain, (place[1] - top) * gain, wide * gain, tall * gain]
    return {"cover": round(cover(size, tilt), 6), "crop": [x, y, w, h],
            "place": [round(value, 4) for value in place]}


def enlargement(size, shape):
    """원본 픽셀 하나가 출력에서 차지하는 픽셀 수. 1보다 크면 원본보다 크게 늘린 것이다."""
    return round(shape["place"][2] / (shape["crop"][2] * size[0]) * shape["cover"], 3)


def parse(entry, spans):
    """관찰자가 적은 한 원본의 방향을 확인한다. 영상은 전체 구간을 빈틈없이 덮어야 한다."""
    name, still, video = entry["id"], entry["kind"] == "still", entry["video"]
    if not video or not isinstance(spans, list) or not spans or (still and len(spans) != 1):
        raise WorkshopError(f"{name}: 방향 구간이 없거나 이 원본에 맞지 않습니다.")
    keys = {"rotate_cw", "tilt_deg", "intent", "evidence", "state"}
    keys |= set() if still else {"in_pts", "out_pts"}
    result, edge = [], None if still else video["first_pts"]
    for row in spans:
        if not isinstance(row, dict) or set(row) != keys:
            raise WorkshopError(f"{name}: 방향 구간의 필드가 다릅니다.")
        tilt = row["tilt_deg"]
        if (row["rotate_cw"] not in TURNS or type(row["rotate_cw"]) is not int
                or type(tilt) not in (int, float) or not -MAX_TILT <= tilt <= MAX_TILT):
            raise WorkshopError(f"{name}: rotate_cw는 0, 90, 180, 270이고 tilt_deg는 "
                                f"{MAX_TILT}도 안이어야 합니다.")
        if row["intent"] not in ("upright", "keep") or (row["intent"] == "keep" and tilt):
            raise WorkshopError(f"{name}: intent는 upright나 keep이고 keep에는 기울기 보정을 "
                                "함께 쓰지 않습니다.")
        if row["state"] not in ("fixed", "held", "omitted"):
            raise WorkshopError(f"{name}: state는 fixed, held, omitted 가운데 하나입니다.")
        if not isinstance(row["evidence"], str) or not row["evidence"].strip():
            raise WorkshopError(f"{name}: 화면에서 본 근거나 제외한 이유를 적어야 합니다.")
        if not still:
            first, last = row["in_pts"], row["out_pts"]
            if type(first) is not int or type(last) is not int or first != edge or last <= first:
                raise WorkshopError(f"{name}: 방향 구간은 원본의 처음부터 빈틈없이 이어져야 합니다.")
            edge = last
        result.append(dict(row))
    if not still and edge != video["end_pts"]:
        raise WorkshopError(f"{name}: 방향 구간이 원본의 끝까지 이어지지 않습니다.")
    return result


def open_sources(published, entries, run):
    """Edit 전에 방향을 정해야 하는데 남아 있는 원본. 제외한 자료는 이유를 적은 것만 뺀다.

    같은 ID는 마지막 버전만 보고, 화면에 얹는 투명 자산은 촬영본이 아니므로 세지 않는다.
    """
    left = []
    for entry in {entry["id"]: entry for entry in entries}.values():
        if entry["video"] and not overlay_ready(run, entry):
            found = rows(published, entry)
            if not found or any(row["state"] == "held" for row in found):
                left.append(entry["id"])
    return left
