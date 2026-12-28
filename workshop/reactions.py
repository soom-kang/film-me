"""주 영상의 짧은 구도 변화와 내장 반응 표시. 전체 편집의 25 fps 시계를 쓴다."""

import math

from .core import WorkshopError

# The director supplies only timing, geometry and a strength. The shapes and ASS tags stay local.
KINDS = {
    "shake": (6, 10, ()),
    "impact": (6, 14, ("center", "radius")),
    "arrow": (10, 40, ("tail", "tip")),
    "ring": (10, 40, ("center", "radius")),
}
WIDTH, HEIGHT = 1920, 1080
STRENGTHS = {
    "bold": {"stroke": 12, "border": 3, "reach": 82, "overscan": 0.04},
    "light": {"stroke": 7, "border": 2, "reach": 54, "overscan": 0.022},
}
# Change this revision when the path construction or camera curve changes.
REVISION = 1


def displacement(index, count, strength):
    """Relative to the current zoom window, with no movement at either join."""
    if index in (0, count - 1):
        return 1, 0, 0
    phase = index / (count - 1)
    envelope = min(1, index / 2, (count - 1 - index) / 2) * (1 - 0.62 * phase)
    gain = 1 + STRENGTHS[strength]["overscan"] * envelope
    margin = (1 - 1 / gain) / 2
    angle = 2 * math.tau * phase
    return gain, margin * 0.96 * math.sin(angle), margin * 0.81 * math.cos(angle + 0.28)


def point(value, name):
    if not (isinstance(value, list) and len(value) == 2 and
            all(type(v) in (int, float) and 0 <= v <= 1 for v in value)):
        raise WorkshopError(f"{name}은 0~1 범위의 [x, y] 좌표입니다.")
    return complex(value[0] * WIDTH, value[1] * HEIGHT)


def unit(angle):
    return complex(math.cos(angle), math.sin(angle))


def arrow(tail, tip, stroke, progress):
    vector = tip - tail
    length = abs(vector)
    if length < 1:
        raise WorkshopError("화살표의 시작점과 끝점을 떨어뜨려 주세요.")
    direction = vector / length
    size = length * progress
    head = min(3.3 * stroke, size * 0.60)
    side = 1j * direction * min(stroke / 2, head / 4)
    end = tail + direction * size
    neck = end - direction * head
    return [[tail + side, neck + side, neck + 4 * side, end,
             neck - 4 * side, neck - side, tail - side]]


def ring(center, radius, style, progress):
    # The radius protects the subject. Keep even the chords and their outline outside it.
    steps = math.ceil(96 * progress)
    inner_edge = (radius + style["border"] + 0.5) / math.cos(math.pi * progress / steps)
    spokes = [unit(math.tau * (progress * i / steps - 0.25)) for i in range(steps + 1)]
    outer = [center + (inner_edge + style["stroke"]) * d for d in spokes]
    inner = [center + inner_edge * d for d in reversed(spokes)]
    # A closed annulus needs two opposite contours so the border has no radial seam.
    return [outer, inner] if progress == 1 else [outer + inner]


def rays(center, radius, style, phase):
    marks = []
    reach = style["reach"]
    for i in range(12):
        d = unit(math.tau * (i + 0.18) / 12)
        length = reach * (1 if i % 2 else 0.66)
        start = center + (radius + style["border"] + 0.5 + 22 * phase) * d
        end = start + d * length * (0.36 + 0.64 * math.sin(math.pi * phase))
        side = 1j * d * style["stroke"] * (0.72 if i % 2 else 0.48)
        marks.append([start, end + side, end - side])
    return marks


def vector(contours, border, alpha):
    """Position the path by its bounding box. Four drawing units equal one canvas pixel."""
    points = [p for path in contours for p in path]
    x, y = min(p.real for p in points), min(p.imag for p in points)
    pad = border + 1
    if (x < pad or y < pad or max(p.real for p in points) > WIDTH - pad
            or max(p.imag for p in points) > HEIGHT - pad):
        raise WorkshopError("반응 표시가 화면 밖으로 나갑니다. 위치나 크기를 조정하세요.")
    paths = []
    for path in contours:
        coords = [f"{round((p.real - x) * 4)} {round((p.imag - y) * 4)}" for p in path]
        paths.append(f"m {coords[0]} l " + " ".join(coords[1:]))
    tags = (rf"{{\an7\pos({x:.2f},{y:.2f})\p3\bord{border}\shad0"
            rf"\1c&H59D7FF&\3c&H20181A&\alpha&H{alpha:02X}&}}")
    return tags + " ".join(paths) + r"{\p0}"


def drawings(raw, kind, strength, first, last):
    """Compute and bound every displayed pose, including the entrance and release."""
    style = STRENGTHS[strength]
    count = last - first
    if kind == "arrow":
        tail, tip = point(raw["tail"], "tail"), point(raw["tip"], "tip")
    else:
        center = point(raw["center"], "center")
        value = raw["radius"]
        if type(value) not in (int, float) or not 0 < value <= 0.5:
            raise WorkshopError("radius는 0보다 크고 0.5 이하인 화면 높이 비율입니다.")
        radius = value * HEIGHT
    index = 0
    while index < count:
        progress = 1 - (1 - min(1, (index + 1) / 6)) ** 2
        if kind == "arrow":
            contours = arrow(tail, tip, style["stroke"], progress)
        elif kind == "ring":
            contours = ring(center, radius, style, progress)
        else:
            contours = rays(center, radius, style, index / (count - 1))
        # Hold the completed drawing, then reduce opacity for the last two frames.
        end = count - 2 if kind != "impact" and index == 5 else index + 1
        graphic = vector(contours, style["border"], max(0, index - count + 3) * 82)
        yield first + index, first + end, graphic
        index = end
