"""장면 합성에 쓸 사람의 윤곽과 대상의 움직임을 구한다. compose만 부른다.

원본이 아니라 이미 가리고 방향과 구도까지 잡은 화면만 본다. 결과는 private에만 남고, 미리보기 때 정한
값을 동결하므로 Master는 이 모듈을 부르지 않는다. 놓치거나 분명하지 않으면 짐작해 채우지 않고 멈춘다.
"""

import json
import os
from collections import deque
from fractions import Fraction

from .bridge import PROTOCOL, RAW, Chain, tools, write_job
from .core import (
    WorkshopError, cache_dir, cache_key, digest, nearest, parse_json, read_bytes, ready, scratch,
    write_json,
)
from .library import identity, source_path
from .sight import feed

CANVAS = 1920, 1080
FRAME = CANVAS[0] * CANVAS[1]
LONGEST = 30
# 한 프레임에 화면의 이만큼 넘게 구도가 바뀌면 이어진 움직임으로 보지 않는다.
LEAP = 0.2
# 화면에서 사람이 차지하는 비율. SEEN부터 있다고 보고 GONE 아래면 없다고 본다.
SEEN, GONE = 0.004, 0.001
NEAR, RIM = 3, 0.15
FAINT = bytes(range(128))
INSTEAD = "구간을 줄이거나, 고정한 배치로 바꾸거나, 이 효과를 빼세요."
LOST = {"vague": "따라갈 대상이 분명하지 않습니다. 첫 화면에서 대상을 또렷하게 담은 상자로 다시 고르세요.",
        "edge": f"대상이 화면 밖으로 나갑니다. {INSTEAD}",
        "lost": f"대상을 놓쳤습니다. {INSTEAD}"}


def prepare(plan, effect, room, layer_provider):
    """behind_person이면 {"mask": 파일 이름}, follow면 {"centers": 프레임마다의 중심}을 준다.

    mask는 room 안에 놓는 1920x1080 gray8 연속 프레임이다. 중심은 왼쪽 위가 0인 화면 비율이다. 피부
    보정까지 정해진 plan을 받아야 최종 화면과 같은 화면을 본다.
    """
    kind = effect.get("kind")
    if kind not in ("behind_person", "follow"):
        raise WorkshopError(f"{effect.get('id')}: 사람이나 대상을 찾는 효과가 아닙니다.")
    cut, low, high = located(plan, effect)
    aim = {"target": target_box(effect)} if kind == "follow" else {}
    sheet = layer_provider(plan, cut, low, high, CANVAS)
    if tuple(sheet.canvas) != CANVAS or len(sheet.rows) != high - low:
        raise WorkshopError(f"{effect['id']}: 분석할 화면의 크기나 수가 구간과 다릅니다.")
    if aim and len({row["rotate"] for row in sheet.rows}) > 1:
        raise WorkshopError(f"{effect['id']}: 화면의 방향이 바뀌는 구간에서는 대상을 따라갈 수 없습니다. "
                            f"{INSTEAD}")
    notes = annotate(plan, sheet, low)
    key = cache_key(plan.run, "subject", kind, identity(sheet.entry), sheet.indices,
                    digest(json.dumps([sheet.rows, notes]).encode()), aim, tools())
    target = cache_dir(plan.run, "subjects") / f"{key}.{'json' if aim else 'gray'}"
    if not ready(target):
        print(f"{effect['id']}: {'대상의 움직임' if aim else '사람의 윤곽'}을 찾습니다.", flush=True)
        with scratch(plan.run) as work:
            made = work / target.name
            (follow if aim else matte)(plan, effect, sheet, notes, aim, work, made)
            source_path(plan.run, sheet.entry)
            made.chmod(0o400)
            os.replace(made, target)
    if aim:
        return {"centers": parse_json(read_bytes(target, "추적"), "추적")["centers"]}
    # 같은 컷의 같은 구간을 두 효과가 쓰면 파일 하나를 함께 가리킨다.
    if not ready(room / target.name):
        os.link(target, room / target.name)
    return {"mask": target.name}


def located(plan, effect):
    """효과가 가리키는 컷과 출력 프레임 [low, high)."""
    cut = next((cut for cut in plan.cuts if cut.id == effect.get("clip")), None)
    low, high = effect.get("f0"), effect.get("f1")
    if not cut or type(low) is not int or type(high) is not int or not cut.f0 <= low < high <= cut.f1:
        raise WorkshopError(f"{effect.get('id')}: 효과의 구간이 컷의 화면 안에 있어야 합니다.")
    if high - low > LONGEST * plan.fps:
        raise WorkshopError(f"{effect['id']}: 사람 뒤 배치와 따라가기는 한 번에 {LONGEST}초까지입니다. "
                            "구간을 나누세요.")
    return cut, low, high


def target_box(effect):
    box = effect.get("target")
    if (not isinstance(box, (list, tuple)) or len(box) != 4
            or any(type(value) not in (int, float) for value in box)
            or not (0 <= box[0] < box[0] + box[2] <= 1.000001
                    and 0 <= box[1] < box[1] + box[3] <= 1.000001)):
        raise WorkshopError(f"{effect['id']}: target은 첫 화면 안의 [x, y, 폭, 높이] 비율이어야 합니다.")
    return list(box)


def annotate(plan, sheet, low):
    """프레임마다 그림이 놓인 자리, 최상위 검은 보호 면, 구도가 새로 시작하는지."""
    notes, before = [], None
    for n, row in enumerate(sheet.rows, low):
        place = [value / CANVAS[at % 2] for at, value in enumerate(row["place"])]
        masks = [[x, y, w, h] for cut in plan.cuts for x, y, w, h, a, b in cut.masks if a <= n < b]
        turn = row["rotate"]
        fresh = (not before or before[0] != turn
                 or any(abs(a - b) > LEAP for a, b in zip(before[1], place)))
        notes.append({"place": place, "masks": masks, "fresh": fresh})
        before = turn, place
    return notes


def watch(chain, work, action, plan, sheet, notes, aim):
    """가린 화면을 만드는 FilmVision과 그 화면을 보는 FilmVision을 잇는다."""
    shown = feed(chain, work, "a", plan.run, sheet.entry, plan.guard.tracks(sheet.entry),
                 sheet.indices, sheet.rows, CANVAS)
    header = {"version": PROTOCOL, "format": RAW, "input": list(CANVAS), "records": len(notes), **aim}
    return chain.vision(action, write_job(work / "job", header, notes), shown)


def whole(chain, came, notes):
    if came != len(notes) or chain.reports[-1]["reads"] != len(notes):
        raise WorkshopError("FilmVision이 살핀 화면의 수가 구간과 달라 결과를 버렸습니다.")


def missed(plan, effect, n, why):
    moment = nearest(Fraction((effect["f0"] + n) * 1000) / plan.fps)
    return WorkshopError(f"{effect['id']}: 출력 {moment}ms 근처에서 {why}")


# 사람의 윤곽

def solid(pixels):
    """절반 넘게 사람으로 본 픽셀의 수."""
    return len(pixels.translate(None, FAINT))


def deep(frame, place):
    """사람이 그림의 가장자리를 지나 안쪽까지 들어와 있는지."""
    (width, height), (x, y, w, h) = CANVAS, place
    left, top, right, bottom = max(0, x), max(0, y), min(1, x + w), min(1, y + h)
    side, rise = (right - left) * RIM, (bottom - top) * RIM
    a, b = round((left + side) * width), round((right - side) * width)
    rows = range(round((top + rise) * height), round((bottom - rise) * height))
    return sum(solid(frame[row * width + a:row * width + b]) for row in rows) >= SEEN / 2 * FRAME


def flicker(shares):
    """잠깐 절반 아래로 줄었다가 돌아온 첫 프레임. 사람이 아니라 윤곽이 깜박인 것이다."""
    for n, share in enumerate(shares):
        around = min(max(shares[max(0, n - NEAR):n], default=0),
                     max(shares[n + 1:n + 1 + NEAR], default=0))
        if around >= SEEN and share < around / 2:
            return n
    return None


def matte(plan, effect, sheet, notes, aim, work, made):
    """한 장씩만 메모리에 올려 파일로 잇는다. 그림 가운데에서 갑자기 생기거나 사라지면 멈춘다."""
    shares, recent = [], deque(maxlen=NEAR)
    why = f"사람의 윤곽을 놓쳤습니다. {INSTEAD}"
    with Chain(work) as chain, open(made, "xb") as sink:
        eye = watch(chain, work, "matte", plan, sheet, notes, aim)
        for n, note in enumerate(notes):
            frame = eye.stdout.read(FRAME)
            if len(frame) != FRAME:
                break
            sink.write(frame)
            if note["fresh"]:
                recent.clear()
            now = solid(frame) / FRAME, frame, note["place"]
            if recent:
                less, more = sorted((recent[0], now), key=lambda item: item[0])
                # 걸어 들어오거나 나간 사람은 가장자리에 걸려 있다. 안쪽에서 바뀌었으면 놓친 것이다.
                if less[0] < GONE and more[0] >= SEEN and deep(*more[1:]):
                    raise missed(plan, effect, n, why)
            recent.append(now)
            shares.append(now[0])
    whole(chain, len(shares), notes)
    if max(shares) < SEEN:
        raise WorkshopError(f"{effect['id']}: 이 구간에서 앞에 세울 사람을 찾지 못했습니다. {INSTEAD}")
    if (n := flicker(shares)) is not None:
        raise missed(plan, effect, n, why)


# 대상의 움직임

def steady(spots, notes):
    """앞뒤 두 프레임까지 평균해 떨림만 던다. 화면이 아니라 그림 안의 자리로 옮겨 확대와 섞이지 않는다."""
    places = [note["place"] for note in notes]
    inner = [((x - p[0]) / p[2], (y - p[1]) / p[3]) for (x, y), p in zip(spots, places)]
    centers = []
    for n, (x, y, w, h) in enumerate(places):
        reach = min(2, n, len(inner) - 1 - n)
        near = inner[n - reach:n + reach + 1]
        u, v = (sum(axis) / len(near) for axis in zip(*near))
        centers.append([round(min(1, max(0, x + u * w)), 6), round(min(1, max(0, y + v * h)), 6)])
    return centers


def follow(plan, effect, sheet, notes, aim, work, made):
    """대상의 중심을 프레임마다 하나씩 구한다. 한 프레임이라도 놓치면 결과를 남기지 않는다."""
    spots = []
    with Chain(work) as chain:
        for line in watch(chain, work, "follow", plan, sheet, notes, aim).stdout:
            row = json.loads(line)
            if row["i"] != len(spots):
                raise WorkshopError(f"{effect['id']}: 추적 결과의 프레임 순서가 어긋났습니다.")
            if "lost" in row:
                raise missed(plan, effect, row["i"], LOST[row["lost"]])
            spots.append((row["x"], row["y"]))
    whole(chain, len(spots), notes)
    write_json(made, {"centers": steady(spots, notes)})
