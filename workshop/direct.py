"""계약 1.4와 1.5의 편집과 렌더가 읽는 원본 자료.

Guard 대신 원본 항목, 실제 프레임 시각, 화면 방향만 준다. 사람 추적, 보류, 허락, 전달은 다루지 않으며
그런 기록이 있는 것처럼 꾸미지도 않는다. 요청받은 얼굴 가림은 컷의 편집 효과로 따로 처리한다.
"""

import functools
import math
from bisect import bisect_left
from fractions import Fraction

from . import orientation
from .bridge import stamps
from .core import (
    WorkshopError, balanced, cache_dir, cache_key, ffmpeg, lock, parse_json, private_dir,
    read_bytes, ready, scratch, single, study, write_json,
)
from .library import current, identity, label, load_book, origin, source_input, source_path


def ascending(pts):
    return (isinstance(pts, list) and bool(pts) and all(type(value) is int for value in pts)
            and all(a < b for a, b in zip(pts, pts[1:])))


def frame_times(run, entry):
    """디코더가 실제로 내보내는 원본 PTS 전부. 얼굴은 찾지 않고, 바뀌지 않은 파일은 한 번만 읽는다.

    화면을 만들 때와 같은 디코드 경로를 쓰므로 고른 프레임과 어긋나지 않는다. 평균 fps로 셈하지 않는다.
    """
    key = cache_key(run, "frames", identity(entry))
    if balanced(run):
        with lock(private_dir(run, f"frame-times/{key}"), wait=True):
            return read_times(run, entry, key, announce=False)
    return read_times(run, entry, key, announce=True)


def read_times(run, entry, key, *, announce):
    video, path = entry["video"], source_path(run, entry)
    base = Fraction(video["time_base"])
    target = cache_dir(run, "frames") / f"{entry['id']}-{key}.json"
    if not ready(target):
        if announce:
            print(f"{entry['id']}: 프레임 시각을 읽습니다.", flush=True)
        with scratch(run) as room:
            ffmpeg("-noautorotate", "-copyts", *source_input(path, entry, Fraction(0)),
                   "-filter_complex",
                   f"[0:{video['stream']}]settb={base},scale=2:2,format=gray[t]", "-map", "[t]",
                   "-fps_mode", "passthrough", "-enc_time_base",
                   f"{base.numerator}:{base.denominator}", "-c:v", "rawvideo", "-f", "framecrc",
                   "pts.txt", cwd=room)
            pts = stamps(room / "pts.txt")
        # 읽는 동안 파일이 바뀌었으면 옛 단서에 새 시각을 묶지 않는다.
        source_path(run, entry)
        if not ascending(pts):
            raise WorkshopError(f"{entry['id']}: 프레임의 시각이 비었거나 거꾸로 가서 쓸 수 없습니다. "
                                "대체 컷을 고르세요.")
        write_json(target, {"pts": pts}, mode=0o400)
    pts = parse_json(read_bytes(target, "프레임 시각"), "프레임 시각").get("pts")
    if not ascending(pts):
        raise WorkshopError(f"{entry['id']}: 보관한 프레임 시각이 잘못되었습니다. 이 캐시를 지우고 다시 "
                            "하세요.")
    return pts


class Frames:
    """원본 하나의 실제 프레임 시각. 사진에는 시간축이 없으므로 pts가 None이고 자리는 0 하나다."""

    def __init__(self, entry, pts):
        video = entry["video"]
        self.still, self.pts = entry["kind"] == "still", pts
        self.width, self.height = video["width"], video["height"]
        self.base = Fraction(1, 1000) if self.still else Fraction(video["time_base"])
        self.zero = origin(entry)

    def ms(self, index):
        """첫 표시 프레임을 0으로 센 원본 ms."""
        return 0 if self.still else (self.pts[index] * self.base - self.zero) * 1000

    def index_at(self, milliseconds):
        """그 시각 이후 첫 프레임의 자리."""
        if self.still:
            return 0 if milliseconds <= 0 else 1
        moment = (Fraction(milliseconds, 1000) + self.zero) / self.base
        return bisect_left(self.pts, math.ceil(moment))

    def between(self, begin, end):
        return range(self.index_at(begin), self.index_at(end))


class Direct:
    """1.4와 1.5에서 Guard 자리에 넣는 자료. 읽기만 하고 아무 결정도 기록하지 않는다.

    turns는 orientation의 함수에 그대로 넘긴다. 비어 있으면 파일에 적힌 회전을 자동으로 따르고, 편집이
    명시한 회전만 rotate로 더한다.
    """

    def __init__(self, run):
        if not single(run):
            raise WorkshopError("이 작품은 처음 계약의 보호 기록으로만 읽습니다.")
        self.run, self.turns, self.cached = run, {}, {}
        book, hashed = load_book(run), balanced(run)
        self.entries = {label(entry): entry for entry in book["sources"]
                        if not hashed or current(book, label(entry))}

    @functools.cached_property
    def study(self):
        """발행한 clock.json과 places.json. 없으면 빈 묶음이며 제작의 조건이 아니다."""
        return study(self.run)

    def entry(self, key):
        if key not in self.entries:
            raise WorkshopError("편집에 쓴 원본이 sources.json에 없습니다.")
        return self.entries[key]

    def tracks(self, entry):
        """이 원본의 Frames. 처음 쓸 때만 시각을 읽는다."""
        name = label(entry)
        if name not in self.cached:
            if not entry["video"]:
                raise WorkshopError(f"{entry['id']}: 화면이 없는 원본입니다.")
            pts = None if entry["kind"] == "still" else frame_times(self.run, entry)
            self.cached[name] = Frames(entry, pts)
        return self.cached[name]

    def rotate(self, entry, rotate_cw, tilt_deg=0, first=None, last=None):
        """편집에 명시한 방향을 원본 PTS [first, last)에 적용한다. 사진은 구간을 적지 않는다."""
        still, video = entry["kind"] == "still", entry["video"]
        if not video:
            raise WorkshopError(f"{entry['id']}: 화면이 없는 원본입니다.")
        if (type(rotate_cw) is not int or rotate_cw not in orientation.TURNS
                or type(tilt_deg) not in (int, float)
                or not -orientation.MAX_TILT <= tilt_deg <= orientation.MAX_TILT):
            raise WorkshopError(f"{entry['id']}: 회전은 0, 90, 180, 270이고 기울기는 "
                                f"{orientation.MAX_TILT}도 안이어야 합니다.")
        if still:
            first, last = 0, 1
        else:
            first = video["first_pts"] if first is None else first
            last = video["end_pts"] if last is None else last
        if first >= last:
            raise WorkshopError(f"{entry['id']}: 회전할 구간이 비었습니다.")
        rows = self.turns.setdefault(label(entry), [])
        if any(row["in_pts"] < last and first < row["out_pts"]
               and (row["rotate_cw"], row["tilt_deg"]) != (rotate_cw, tilt_deg) for row in rows):
            raise WorkshopError(f"{entry['id']}: 같은 원본 구간에 서로 다른 회전을 적었습니다.")
        rows.append({"in_pts": first, "out_pts": last, "rotate_cw": rotate_cw,
                     "tilt_deg": tilt_deg, "state": "fixed"})

    def mutes(self, entry):
        """원본 전체에 걸린 음소거는 없다. 지울 소리는 edit.json의 컷에 적는다."""
        return []

    def veils(self, entry, index, plain=True):
        """기본 화면에는 가림이 없다. 모양은 Guard.veils와 같은 (원, 네모, 드러낸 사람)이다."""
        return [], [], []
