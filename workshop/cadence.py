"""출력 프레임마다 실제 원본 프레임을 고른다.

fps는 편집 시간축이다. speed는 원본을 재생하는 속도, cadence는 1초에 고르는 화면의 수다.
평균 fps로 계산하지 않고 원본에 있는 PTS만 쓴다.
"""

import math
from bisect import bisect_left, bisect_right
from fractions import Fraction

from .core import WorkshopError

FPS = Fraction(30)
SPEEDS = {"1/1": Fraction(1), "1/2": Fraction(1, 2)}
CADENCES = (24, 25, 30)
LATE = Fraction(1, 10)


def pick(pts, base, first, last, speed, cadence, count, fps=FPS, *, clock_map=None):
    """[first, last) 안의 프레임 자리를 count개 돌려준다. n은 항상 컷의 시작부터 센다.

    목표 시각보다 늦지 않은 마지막 프레임을 고른다. 첫 프레임이 늦으면 0.1초까지만 당기고,
    그보다 늦거나 비어 있으면 컷 앞의 프레임으로 채우지 않고 멈춘다.
    """
    low, high = bisect_left(pts, first), bisect_left(pts, last)
    if low == high or (pts[low] - first) * base > LATE:
        raise WorkshopError("컷의 시작에서 0.1초 안에 쓸 수 있는 원본 프레임이 없습니다.")
    if speed == Fraction(5, 12):
        # 평균 fps, 59.94 또는 드롭 프레임은 1:1 대응이 아니다. 끝 경계까지 PTS를 확인한다.
        if (fps != 25 or pts[low] != first or high - low != count
                or any((pts[index] - first) * base * 60 != index - low for index in range(low, high))
                or (last - first) * base * 60 != count):
            raise WorkshopError("5/12는 정확히 60 fps인 원본의 프레임 경계에서만 쓸 수 있습니다.")
        return list(range(low, high))
    begin, chosen = first * base, []
    for n in range(count):
        # Keep fractional retime ticks until the original PTS lookup, including VFR sources.
        tick = clock_map.get(n, n) if clock_map else n
        target = begin + (tick / fps if clock_map else speed * Fraction(n * cadence // fps, cadence))
        chosen.append(max(low, bisect_right(pts, math.floor(target / base), low, high) - 1))
    return chosen


def pick_asset(pts, base, count, fps=FPS):
    """투명 영상은 첫 프레임부터 1배속으로 보여 주고 끝나면 마지막 프레임을 유지한다."""
    begin = pts[0] * base
    return [max(0, bisect_right(pts, math.floor((begin + n / fps) / base)) - 1)
            for n in range(count)]


def runs(frames, positions):
    """고른 프레임을 이어진 구간으로 묶는다. ffmpeg의 select 식을 짧게 유지하기 위해서다."""
    groups = []
    for at in positions:
        if groups and at == groups[-1][1] + 1:
            groups[-1][1] = at
        else:
            groups.append([at, at])
    return [(frames[a], frames[b]) for a, b in groups]


def stagger(ticks):
    """가변 간격을 그대로 되살리는 setpts 식. N번째 프레임이 ticks[N]에 놓인다."""
    if len(ticks) < 2:
        return str(ticks[0])
    steps = sorted(b - a for a, b in zip(ticks, ticks[1:]))
    usual = steps[len(steps) // 2]
    parts, drift = [f"{ticks[0]}+N*{usual}"], 0
    for n, tick in enumerate(ticks):
        extra = tick - ticks[0] - n * usual
        if extra != drift:
            parts.append(f"gte(N,{n})*({extra - drift})")
            drift = extra
    return "+".join(parts)


def retime_frames(spec, count):
    """Sparse source clock in edit-frame units. Keep duration, order and endpoints."""
    if (not isinstance(spec, dict) or set(spec) != {"preset", "at_ms", "duration_ms"}
            or spec["preset"] not in ("freeze", "ramp-in", "ramp-out")
            or any(type(spec[k]) is not int or spec[k] % 40 for k in ("at_ms", "duration_ms"))):
        raise WorkshopError("retime: preset, 40ms 단위 at_ms와 duration_ms가 필요합니다.")
    first, length = spec["at_ms"] // 40, spec["duration_ms"] // 40
    last = first + length
    if not (1 <= first and 6 <= length <= 75 and last < count):
        raise WorkshopError("retime: 6~75프레임과 앞뒤 원속도 화면을 확보하세요.")
    result = {}
    for step in range(1, length):
        if spec["preset"] == "freeze":
            offset = max(0, 2 * step - length)
        else:
            # Quadratic clock with slope from 0.5 to 1.5, or the reverse.
            offset = Fraction(step * (length - step), 2 * length)
            offset = step + (offset if spec["preset"] == "ramp-out" else -offset)
        result[first + step] = first + offset
    return result
