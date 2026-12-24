"""자막과 지명의 글자 스타일.

감독은 모양과 움직임만 고른다. 글자와 시각은 확인한 대사와 지명에서만 오고, 모두 ASS 하나로 그린다.
움직임은 출력 프레임마다 값을 계산하므로 시사본과 Master가 같은 곡선을 쓴다. 좌표는 1080p 기준이다.
"""

import functools
import itertools
import os
import shutil
from pathlib import Path

from .core import WorkshopError, cache_dir, file_digest, ready, regular, scratch

# 스타일을 고르지 않은 자막과 지명의 글꼴
BASIC = "Apple SD Gothic Neo"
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


def style_line(name, style):
    look = style.look
    red, green, blue = (look["color"][at:at + 2].upper() for at in (1, 3, 5))
    ink = f"&H00{blue}{green}{red}"
    return (f"Style: {name},{style.font},{look['font_size']},{ink},{ink},&H00202020,&H80000000,"
            f"{-1 if look['bold'] else 0},0,0,0,100,100,{look['spacing']},0,1,{look['outline']},0,"
            "2,80,80,64,1")


def phases(style, place, first, last, fps, width, height):
    """[first, last)를 모양이 같은 프레임끼리 묶어 (시작, 끝, 앞에 붙일 태그)로 준다.

    place는 bottom, top, title이다. 정렬과 여백을 따로 정하지 않으면 기본 자막과 지명의 자리를 쓴다.
    """
    look, title = style.look, place == "title"
    align = look.get("align", "left" if title else "center")
    side, margin = 72 if title else 80, look.get("margin_y", 60 if title else 64)
    x = {"left": side, "center": width / 2, "right": width - side}[align]
    y = height - margin if place == "bottom" else margin
    corner, found = ALIGNS[align] + (0 if place == "bottom" else 6), []
    for frame in range(first, last):
        dx, dy, opacity, scale = value_at(style.keys, (frame - first) * 1000 / fps)
        size = round(scale * 100, 2)
        tags = (f"{{\\an{corner}\\pos({round(x + dx, 2)},{round(y + dy, 2)})\\fscx{size}"
                f"\\fscy{size}\\alpha&H{round((1 - opacity) * 255):02X}&}}")
        if found and found[-1][2] == tags:
            found[-1][1] = frame + 1
        else:
            found.append([frame, frame + 1, tags])
    return found
