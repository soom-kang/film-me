"""자막과 지명의 글자 스타일.

발화, 독백과 제목은 각자의 근거와 시간을 유지하고 모두 ASS 하나로 그린다.
움직임은 출력 프레임마다 값을 계산하므로 시사본과 Master가 같은 곡선을 쓴다. 좌표는 1080p 기준이다.
"""

import functools
import itertools
import os
import shutil
import unicodedata
from pathlib import Path

from .core import WorkshopError, cache_dir, file_digest, ready, regular, scratch

# 스타일을 고르지 않은 자막과 지명의 글꼴
BASIC = "Apple SD Gothic Neo"
# These presets are sealed from palette 3 onward. Keep the older lettering signature stable.
PIN_LAYOUT = {"revision": 1, "name": (122, 60), "gap": 8, "ratio": 0.8, "width": 1690}
ACCENT_LOOK = {"revision": 1, "font": BASIC, "size": 86, "color": "#FFE35A",
               "outline": 5, "margin": 60}
ACCENT_MOTIONS = {
    "snap": ((0, 0, 0, 1, 0.78, "cut"), (80, 0, 0, 1, 1.16, "smooth"),
             (160, 0, 0, 1, 1.00, "smooth")),
    "rebound": ((0, 0, 0, 1, 0.76, "cut"), (80, 0, -8, 1, 1.14, "smooth"),
                (160, 0, 3, 1, 0.96, "smooth"), (240, 0, 0, 1, 1.00, "smooth")),
}
# 이 기기에 이미 있는 글꼴만 쓴다. 내려받거나 비슷한 이름의 글꼴로 바꾸지 않는다.
FONTS = {"local-ko-01": (BASIC, "/System/Library/Fonts/AppleSDGothicNeo.ttc")}
PRESETS = {
    "plain": {"font_size": 54, "bold": True, "color": "#FFFFFF", "outline": 3, "spacing": 0},
    "aside": {"font_size": 44, "bold": False, "color": "#FFFFFF", "outline": 2.5, "spacing": 0},
    "place": {"font_size": 40, "bold": False, "color": "#FFFFFF", "outline": 2, "spacing": 2},
}
LIMITS = {"font_size": (28, 84), "outline": (1, 6), "spacing": (-2, 12), "margin_y": (60, 240)}
ALIGNS = {"left": 1, "center": 2, "right": 3}
LOOK = (*LIMITS, "bold", "color", "align")
# 글자는 첫 프레임부터 읽을 수 있어야 하므로 이보다 흐리게 시작하지 않는다.
READABLE = 0.6
DRIFT, SCALE = 60, (0.9, 1.1)
# 키 하나는 (첫 프레임부터의 ms, dx, dy, 불투명도, 배율, 그 키로 들어가는 완급)이다.
MOTIONS = {
    "none": (),
    "rise-small": ((0, 0, 14, 0.7, 1, "smooth"), (220, 0, 0, 1, 1, "smooth")),
    "soft": ((0, 0, 0, READABLE, 1, "smooth"), (200, 0, 0, 1, 1, "smooth")),
}
KINETIC = {**MOTIONS, "pop": ((0, 0, 4, 1, 0.92, "smooth"), (120, 0, 0, 1, 1.1, "smooth"),
                              (280, 0, 0, 1, 1, "smooth"))}
# Only direct motion on a spoken caption may use these presets. Keep the legacy palette intact.
SPEECH = {
    "kick": ((0, 0, 6, 1, 0.91, "smooth"), (80, 0, -5, 1, 1.10, "smooth"),
             (160, 0, 2, 1, 0.97, "smooth"), (240, 0, 0, 1, 1, "smooth")),
    "bounce": ((0, 0, 0, 1, 1, "smooth"), (80, 0, -32, 1, 1.06, "smooth"),
               (160, 0, 0, 1, 0.98, "smooth"), (240, 0, -14, 1, 1.03, "smooth"),
               (320, 0, 0, 1, 1, "smooth")),
}
ACCENT = r"{\1c&H59D7FF&}"
# ASS vector coordinates on the 1920 × 1080 canvas. The inner contour winds backwards.
PIN = (r"{\an7\pos(72,62)\p1\bord2\shad0\1c&H4545EF&\3c&HFFFFFF&}"
       "m 17 46 b 15 43 0 28 0 17 b 0 7 7 0 17 0 b 27 0 34 7 34 17 "
       "b 34 28 19 43 17 46 m 17 10 b 13 10 10 13 10 17 b 10 21 13 24 17 24 "
       r"b 21 24 24 21 24 17 b 24 13 21 10 17 10{\p0}")


def bind(item, raw, where, fps, *, title=False, speech=False, diary=False):
    """Validate the built-in presets before observation, adoption or rendering."""
    item.pin, item.emphasis = raw.get("pin", False), None
    if type(item.pin) is not bool:
        raise WorkshopError(f"{where}: pin은 true 또는 false입니다.")
    if "emphasis" in raw:
        word = raw["emphasis"]
        if not isinstance(word, str) or not word.strip() or not word.isprintable():
            raise WorkshopError(f"{where}: emphasis는 강조할 단어입니다.")
        word = unicodedata.normalize("NFC", word)
        if item.text.find(word) == -1 or item.text.find(word) != item.text.rfind(word):
            raise WorkshopError(f"{where}: emphasis는 자막 안에 한 번만 나오는 구절이어야 합니다.")
        item.emphasis = word
    item.motion = item.style.keys if item.style else ()
    if "motion" in raw:
        name = raw["motion"]
        motions = KINETIC | SPEECH if speech else KINETIC
        if not isinstance(name, str) or name not in motions or item.motion:
            raise WorkshopError(f"{where}: 움직임은 스타일 또는 자막에 내장 motion 한 개만 적으세요.")
        item.motion = motions[name]
    look = item.style.look if item.style else {}
    if item.pin and (item.motion or look.get("align", "left") != "left"
                     or look.get("margin_y", 60) != 60):
        raise WorkshopError(f"{where}: 핀은 움직이지 않는 좌상단 지명에만 쓸 수 있습니다.")
    if not (diary or item.motion or item.emphasis or item.pin):
        return
    hold = (item.f1 - item.f0) * 1000 / fps - (item.motion[-1][0] if item.motion else 0)
    if hold < (800 if item.pin else 400):
        raise WorkshopError(f"{where}: 움직임 뒤 글자를 읽을 시간이 부족합니다.")
    scale = max([1, *(key[4] for key in item.motion)])
    size = look.get("font_size", 48 if title else 54)
    for line in item.text.splitlines():
        units = sum(1 if unicodedata.east_asian_width(c) in "WF" else 0.65 for c in line)
        width = (size * units + look.get("spacing", 0) * len(line)) * scale
        if not line.strip() or width > (1690 if item.pin else 1720):
            raise WorkshopError(f"{where}: 글자가 안전 영역을 넘습니다. 두 줄 안에서 나누세요.")


def escape(text):
    clean = text.replace("\\", "\\\u2060").replace("{", "\\{").replace("}", "\\}")
    return "\\N".join(clean.splitlines())


def words(item):
    """Escape each author-provided span before adding only Workshop-owned ASS tags."""
    word = getattr(item, "emphasis", None)
    if not word:
        return escape(item.text)

    def highlight(line):
        before, match, after = line.partition(word)
        if not match:
            return escape(line)
        return escape(before) + ACCENT + escape(word) + r"{\1c}" + escape(after)

    return "\\N".join(highlight(line) for line in item.text.splitlines())


@functools.lru_cache(maxsize=8)
def content(path, size, changed):
    return file_digest(path)


def hashed(path):
    seen = os.stat(regular(path, "글꼴"))
    return content(path, seen.st_size, seen.st_mtime_ns)


def font(name):
    """등록한 글꼴의 이름과 파일 해시. 파일이 없으면 다른 글꼴로 그리지 않고 멈춘다."""
    if not isinstance(name, str) or name not in FONTS:
        raise WorkshopError(f"font: {', '.join(FONTS)} 중에서 고르세요.")
    family = FONTS[name][0]
    return family, face(family)[1]


def face(family):
    """글꼴 이름이 지금 가리키는 이 기기의 파일과 그 해시."""
    path = next((Path(place) for name, place in FONTS.values() if name == family), None)
    if not path:
        raise WorkshopError("등록하지 않은 글꼴로는 글자를 그리지 않습니다.")
    return path, hashed(path)


def stock(run, family):
    """글꼴 파일의 private 사본과 해시. 렌더와 동결은 이름으로 찾은 글꼴이 아니라 이 파일을 쓴다."""
    path, wanted = face(family)
    target = cache_dir(run, "fonts") / f"{wanted}{path.suffix}"
    if not ready(target):
        with scratch(run) as room:
            made = room / target.name
            shutil.copyfile(path, made)
            made.chmod(0o400)
            os.replace(made, target)
    if hashed(target) != wanted:
        raise WorkshopError("보관한 글꼴이 이 기기의 글꼴과 다릅니다. private/cache/fonts를 비우고 다시 "
                            "하세요.")
    return target, wanted


def record(style):
    """동결하고 견줄 값. 프리셋의 이름이 아니라 실제로 그린 수치를 남긴다."""
    return {"id": style.id, "font": style.font, "font_sha256": style.font_sha256,
            "look": style.look, "keys": style.keys}


def value_at(keys, moment):
    """첫 프레임부터 moment ms일 때의 (dx, dy, 불투명도, 배율)."""
    if not keys:
        return 0, 0, 1, 1
    if moment <= keys[0][0]:
        return keys[0][1:5]
    for a, b in itertools.pairwise(keys):
        if moment < b[0]:
            part = float(moment - a[0]) / (b[0] - a[0])
            part = {"linear": part, "smooth": part * part * (3 - 2 * part), "cut": 0.0}[b[5]]
            return tuple(p + (q - p) * part for p, q in zip(a[1:5], b[1:5]))
    return keys[-1][1:5]


def pin_layout(item, canvas):
    """One fixed label, with its optional second line on the same 1080p ASS canvas."""
    look = item.style.look if item.style else {}
    scale = min(canvas[0] / 1920, canvas[1] / 1080)
    x, y = (round(v * scale) for v in PIN_LAYOUT["name"])
    size = round(look.get("font_size", 48) * scale)
    small = round(size * PIN_LAYOUT["ratio"])
    limit = round(PIN_LAYOUT["width"] * scale)
    second = y + size + round(PIN_LAYOUT["gap"] * scale)
    edge = look.get("outline", 3) * scale
    item.ink = [(item.f0, item.f1, tuple(v * scale for v in (70, 60, 108, 110)))]
    for text, font_size, top in ((item.text, size, y), (item.address, small, second)):
        if not text:
            continue
        units = sum(1 if unicodedata.east_asian_width(c) in "WF" else 0.65 for c in text)
        width = font_size * units + scale * (look.get("spacing", 0) * len(text) + 2 * look.get("outline", 3))
        if width > limit:
            raise WorkshopError(f"{item.id}: 장소명 또는 주소가 안전 폭을 넘습니다. 표시할 문구를 확인하세요.")
        item.ink.append((item.f0, item.f1, (x - edge, top - edge, x + width, top + font_size + edge)))
    return {"name_xy": [x, y], "address_xy": [x, second],
            "name_size": size, "address_size": small, "max_width": limit}


def pin_lines(item):
    layout = item.layout
    for line, text in (("name", item.text), ("address", item.address)):
        if text:
            x, y = layout[line + "_xy"]
            size = layout[line + "_size"]
            yield f"{{\\an7\\pos({x},{y})\\q2\\fs{size}}}" + escape(text)


def accent_phases(item, width, height):
    """Screen-space reaction type. Do not inherit camera displacement or caption motion."""
    look = ACCENT_LOOK
    size, outline, margin = look["size"], look["outline"], look["margin"]
    if item.role != "accent":
        size = min(68, int((width - 2 * margin - 80) / (1.3 * len(item.text))))
    ink = "".join(look["color"][at:at + 2] for at in (5, 3, 1))
    phases, item.ink = [], []
    for n in range(item.f0, item.f1):
        dx, dy, opacity, scale = value_at(item.motion, (n - item.f0) * 40)
        x, y = round(width * item.center[0] + dx, 2), round(height * item.center[1] + dy, 2)
        rx = (size * len(item.text) / 2 + outline) * scale
        ry = (size * 0.65 + outline) * scale
        if not margin + rx <= x <= width - margin - rx or not margin + ry <= y <= height - margin - ry:
            raise WorkshopError(f"{item.where}: {n * 40} ms에 글자가 안전 영역을 벗어납니다.")
        item.ink.append((n, n + 1, (x - rx, y - ry, x + rx, y + ry)))
        pct = round(scale * 100, 2)
        tags = (f"{{\\an5\\pos({x},{y})\\q2\\b1\\fs{size}\\bord{outline}\\1c&H{ink}&"
                f"\\fscx{pct}\\fscy{pct}\\alpha&H{round((1 - opacity) * 255):02X}&}}")
        if phases and phases[-1][2] == tags:
            phases[-1][1] = n + 1
        else:
            phases.append([n, n + 1, tags])
    return phases


def style_line(name, style):
    look = style.look
    red, green, blue = (look["color"][at:at + 2].upper() for at in (1, 3, 5))
    ink = f"&H00{blue}{green}{red}"
    return (f"Style: {name},{style.font},{look['font_size']},{ink},{ink},&H00202020,&H80000000,"
            f"{-1 if look['bold'] else 0},0,0,0,100,100,{look['spacing']},0,1,{look['outline']},0,"
            "2,80,80,64,1")


def phases(style, place, first, last, fps, width, height, *, motion=None, pin=False):
    """[first, last)를 모양이 같은 프레임끼리 묶어 (시작, 끝, 앞에 붙일 태그)로 준다.

    place는 bottom, top, title이다. 정렬과 여백을 따로 정하지 않으면 기본 자막과 지명의 자리를 쓴다.
    """
    look, title = style.look if style else {}, place == "title"
    keys = motion if motion is not None else style.keys
    align = look.get("align", "left" if title else "center")
    side, margin = 72 if title else 80, look.get("margin_y", 60 if title else 64)
    x = {"left": 122 if pin else side, "center": width / 2, "right": width - side}[align]
    y = height - margin if place == "bottom" else margin
    corner, found = ALIGNS[align] + (0 if place == "bottom" else 6), []
    for frame in range(first, last):
        dx, dy, opacity, scale = value_at(keys, (frame - first) * 1000 / fps)
        size = round(scale * 100, 2)
        tags = (f"{{\\an{corner}\\pos({round(x + dx, 2)},{round(y + dy, 2)})\\fscx{size}"
                f"\\fscy{size}\\alpha&H{round((1 - opacity) * 255):02X}&}}")
        if found and found[-1][2] == tags:
            found[-1][1] = frame + 1
        else:
            found.append([frame, frame + 1, tags])
    return found


DIRECTION_STYLES = {
    "dialogue": dict(PRESETS["plain"], outline=4),
    "journal": dict(PRESETS["aside"], color="#FFF4DE", spacing=1),
    "cinematic": dict(PRESETS["plain"], font_size=68, spacing=7, outline=2),
    "arrival": dict(PRESETS["place"], bold=True, spacing=1),
    "response": dict(PRESETS["plain"], font_size=64, outline=5),
    "comedy": dict(PRESETS["plain"], font_size=72, outline=6, color="#B4F8FF"),
    "headline": dict(PRESETS["plain"], font_size=84, outline=6, spacing=-1),
    "whisper": dict(PRESETS["aside"], font_size=38, color="#F0F0F0"),
}


# Palette 4. Each knot is (relative ms, percent size, angle in degrees).
PHRASES = {
    "word-reveal": ((0, 86, 0), (120, 100, 0)),
    "keyword-punch": ((0, 92, 0), (80, 165, 0), (240, 122, 0)),
    "elastic-pop": ((0, 75, 0), (120, 152, 0), (200, 94, 0), (320, 112, 0)),
    "slam": ((0, 190, 0), (80, 108, 0), (160, 132, 0)),
    "shake": ((0, 115, 0), (80, 121, -3), (160, 117, 3), (240, 115, 0)),
    "oversized": ((0, 125, 0), (120, 220, 0), (280, 185, 0)),
}


def bind_phrases(item, rows, where):
    """Keep speech intact. A phrase owns styling only, never a new line of dialogue."""
    if (item.motion or not isinstance(rows, list) or not 1 <= len(rows) <= 12
            or not item.text.isprintable()):
        raise WorkshopError(f"{where}: phrases는 전체 움직임 없는 한 줄 자막에 1~12개만 씁니다.")
    item.phrases = []
    look = item.style.look if item.style else {}
    width = settled = 0
    previous = -1
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"text", "at_ms", "preset"}:
            raise WorkshopError(f"{where}: 구절에는 text, at_ms, preset이 필요합니다.")
        text, at, name = row["text"], row["at_ms"], row["preset"]
        if (not isinstance(text, str) or not text.strip() or type(at) is not int or at % 40
                or at <= previous or (not item.phrases and at != 0)
                or not isinstance(name, str) or name not in PHRASES):
            raise WorkshopError(f"{where}: 구절 내용, 프리셋, 0부터 증가하는 40ms 시각을 확인하세요.")
        text = unicodedata.normalize("NFC", text)
        keys = PHRASES[name]
        units = sum(1 if unicodedata.east_asian_width(c) in "WF" else 0.75 for c in text)
        base = units * look.get("font_size", 54) + len(text) * max(0, look.get("spacing", 0))
        width += base * max(k[1] for k in keys) / 100
        settled = max(settled, at + keys[-1][0])
        item.phrases.append((text, at, name))
        previous = at
    if ("".join(t for t, _, _ in item.phrases) != item.text
            or item.emphasis and not any(item.emphasis == t.strip() for t, _, _ in item.phrases)):
        raise WorkshopError(f"{where}: 공백 포함 발화 원문과 구절을 맞추고 강조 구절을 분리하세요.")
    if width + 2 * look.get("outline", 3) > 1680 or settled + 400 > (item.f1 - item.f0) * 40:
        raise WorkshopError(f"{where}: 최대 구절 폭과 마지막 동작 뒤 400ms 읽기 시간을 확보하세요.")
    item.settled = item.f0 + settled // 40


def phrase_text(item, frame):
    """Use absolute edit frames even for extracts. Hide each later phrase until its cue."""
    chunks = [r"{\q2}"]
    for text, at, name in item.phrases:
        delta = (frame - item.f0) * 40 - at
        keys = PHRASES[name]
        _, size, angle = keys[-1]
        for (a, left, tilt), (b, right, turn) in itertools.pairwise(keys):
            if delta < b:
                part = max(0, delta - a) / (b - a)
                size, angle = left + (right - left) * part, tilt + (turn - tilt) * part
                break
        scale = round(size, 2)
        alpha = "FF" if delta < 0 else "00"
        chunks.append(f"{{\\alpha&H{alpha}&\\fscx{scale}\\fscy{scale}\\frz{angle:.2f}}}")
        marked = item.emphasis == text.strip()
        chunks.append((ACCENT if marked else "") + escape(text) + (r"{\1c}" if marked else ""))
    return "".join(chunks)
