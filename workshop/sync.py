"""여러 기기의 시각 맞추기.

원본 PTS는 고치지 않는다. 같은 순간을 가리키는 기준점으로 원본 ms 사이의 관계만 적고, 동시에
녹음한 다른 소리를 찾을 때 쓴다.
"""

from fractions import Fraction

from .core import WorkshopError
from .library import label

FILE = "clock.json"
MAX_DRIFT = Fraction(1, 1000)


def ratio_and_shift(member):
    """기준 원본 ms = 비율 × 이 원본 ms + 이동."""
    anchors = member["anchors"]
    first, last = anchors[0], anchors[-1]
    rate = Fraction(1)
    if len(anchors) > 1:
        rate = Fraction(last["base_ms"] - first["base_ms"], last["source_ms"] - first["source_ms"])
    return rate, first["base_ms"] - rate * first["source_ms"]


def lines(clock, name):
    """name과 같은 때를 녹음한 원본마다 (이름, 비율, 이동, 오차 ms)를 낸다."""
    for group in clock.get("groups", []):
        members = {group["base"]: (Fraction(1), Fraction(0), 0)}
        for member in group["members"]:
            members[member["source"]] = (*ratio_and_shift(member), member["uncertainty_ms"])
        if name not in members:
            continue
        rate, shift, doubt = members[name]
        for other, (scale, move, unsure) in members.items():
            if other != name:
                yield other, rate / scale, (shift - move) / scale, doubt + unsure


def project(clock, name, begin, end):
    """name의 [begin, end) ms가 다른 원본에서 차지하는 구간. 오차만큼 앞뒤를 넓힌다."""
    for other, rate, shift, unsure in lines(clock, name):
        yield (other, int((begin * rate + shift - unsure) // 1),
               -int(-(end * rate + shift + unsure) // 1))


def parse(data, book):
    """관찰자가 적은 clock.json을 확인하고 원본 이름을 ID/버전으로 바꾼다."""
    known = {label(entry) for entry in book["sources"]}

    def name(row, where):
        found = isinstance(row, dict) and f"{row.get('source')}/{row.get('version')}"
        if found not in known:
            raise WorkshopError(f"{where}: 등록하지 않은 원본이나 버전입니다.")
        return found

    if set(data) != {"groups"} or not isinstance(data["groups"], list):
        raise WorkshopError("clock.json에는 groups 목록만 둡니다.")
    groups, used = [], set()
    for number, group in enumerate(data["groups"], 1):
        where = f"clock 묶음 {number}"
        if (not isinstance(group, dict) or set(group) != {"base", "members"}
                or not isinstance(group["members"], list) or not group["members"]):
            raise WorkshopError(f"{where}: base와 members가 필요합니다.")
        base, members = name(group["base"], where), []
        for row in group["members"]:
            members.append(parse_member(row, name(row, where), where))
        names = [base, *(member["source"] for member in members)]
        if len(set(names)) != len(names) or used & set(names):
            raise WorkshopError(f"{where}: 한 원본은 한 번만 적습니다.")
        used |= set(names)
        groups.append({"base": base, "members": members})
    return {"groups": groups}


def parse_member(row, name, where):
    if set(row) != {"source", "version", "anchors", "uncertainty_ms", "evidence"}:
        raise WorkshopError(f"{where}: 기준점의 필드가 다릅니다.")
    anchors, doubt = row["anchors"], row["uncertainty_ms"]
    if not isinstance(anchors, list) or not anchors or type(doubt) is not int or doubt < 0:
        raise WorkshopError(f"{where}: anchors와 uncertainty_ms가 필요합니다.")
    for anchor in anchors:
        if (not isinstance(anchor, dict) or set(anchor) != {"source_ms", "base_ms"}
                or not all(type(value) is int for value in anchor.values())):
            raise WorkshopError(f"{where}: 기준점은 source_ms와 base_ms 정수로 적습니다.")
    if any(b[key] <= a[key] for a, b in zip(anchors, anchors[1:])
           for key in ("source_ms", "base_ms")):
        raise WorkshopError(f"{where}: 기준점은 두 시각이 모두 차례로 커져야 합니다.")
    if len(anchors) == 1 and not doubt:
        raise WorkshopError(f"{where}: 기준점이 하나면 드리프트를 알 수 없으므로 오차를 적습니다.")
    if not isinstance(row["evidence"], str) or not row["evidence"].strip():
        raise WorkshopError(f"{where}: 같은 순간으로 본 소리나 동작을 적어야 합니다.")
    member = {"source": name, "anchors": anchors, "uncertainty_ms": doubt,
              "evidence": row["evidence"]}
    rate, shift = ratio_and_shift(member)
    if abs(rate - 1) > MAX_DRIFT:
        raise WorkshopError(f"{where}: 드리프트가 너무 커 같은 사건으로 묶지 않습니다.")
    # 처음과 끝을 이은 선에서 벗어난 만큼이 실제 오차다. 적은 오차보다 크면 옮긴 음소거가 빗나간다.
    away = max(abs(rate * row["source_ms"] + shift - row["base_ms"]) for row in anchors)
    if away > doubt:
        raise WorkshopError(f"{where}: 가운데 기준점이 {-(-away // 1)}ms 벗어납니다. uncertainty_ms를 "
                            "그 이상으로 적거나 기준점을 다시 고르세요.")
    return member
