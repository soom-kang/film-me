"""사람 보호, 사용 허락, 해제와 철회.

기본값은 모두 가림이고 모두 보류다. 사용자의 결정은 private/guard.json에 덧붙이기만 하며 지우지
않는다. 여기에는 캐시나 렌더 상태를 넣지 않는다. 캐시가 있어도 허락은 매번 이 기록에서 읽는다.
"""

import hashlib
import json
import math
import os
import re
import shutil
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from pathlib import PurePosixPath

from . import orientation, sync
from .core import (
    ROOT, WorkshopError, confirm, creative, digest, file_digest, folder, inside, lock, making, now,
    is_personal, numbered, open_regular, parse_json, personal_consent, private_dir, publish,
    read_bytes, regular, require_role, run_dir, safe_name, scratch, stable_digest, study, write_json,
)
from .library import coverage, find, label, load_book, origin, source_path

FILE = "guard.json"
PLACES = "places.json"
LETTERS = {"product": "P", "grant": "G", "packet": "K", "release": "R", "delivery": "V",
           "placed": "L", "withdraw": "W", "exposure": "X", "graphic": "B", "vetted": "U",
           "allow": "A"}
DECISIONS = ("exempt", "clear", "hold", "box", "circle", "mute", "lift")
KINDS = ("proxy", "view", "still", "transcript", "note", "places", "range", "pilot", "preview",
         "timeline", "neutral", "master")
# 받은 사람이 원본의 화면과 소리를 보게 되는 종류. 편집 결과, 전사, 글로는 원본을 더 쓸 수 없다.
VIEWS = ("proxy", "view", "still")
# 원본 화면 위에 글자와 그림을 얹어 조립한 종류. v1.2에서는 화면 범위가 없으면 해제하지 않는다.
COMPOSED = ("range", "pilot", "preview", "neutral", "master")
WHO = ("role", "model", "session", "purpose")
FRONT, FACE, HEAD, FOLLOWED, HELD, EDGE = range(6)
SURE = (FRONT, FACE, HEAD, FOLLOWED)
SKIN_RAMP = 300
# 이 규칙 이전의 자취, 사람 번호와 가림 결과를 새 결과의 근거로 섞지 않는다.
TRACKING = "pairwise-v1"
_shapes = {}


# 구간 계산. 모두 원본 ms의 [시작, 끝)이다.

def merge(spans):
    result = []
    for begin, end in sorted(spans):
        if begin >= end:
            continue
        if result and begin <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([begin, end])
    return result


def subtract(spans, holes):
    left = merge(spans)
    for begin, end in merge(holes):
        left = [piece for a, b in left
                for piece in ([a, min(b, begin)], [max(a, end), b]) if piece[0] < piece[1]]
    return left


def overlap(first, second):
    return merge([max(a, c), min(b, d)] for a, b in first for c, d in second)


def extent(entry, kind):
    """화면이나 소리가 있는 전체 구간. 사진은 [0, 1)로 센다."""
    if entry["kind"] == "still":
        return [0, 1] if kind == "picture" else None
    return coverage(entry, "video" if kind == "picture" else "audio")


def track_file(entry):
    return f"tracks/{entry['id']}-{digest((label(entry) + entry['sha256']).encode())[:16]}.json"


class Tracks:
    """원본 하나의 실제 프레임과 사람 자취. 좌표는 회전 전 저장 픽셀의 비율이다."""

    SLOT = 256

    def __init__(self, entry, doc):
        self.doc, self.still, self.pts = doc, entry["kind"] == "still", doc["pts"]
        if doc["source"] != label(entry) or doc["sha256"] != entry["sha256"]:
            raise WorkshopError("추적 기록이 이 원본의 것이 아닙니다.")
        self.width, self.height = entry["video"]["width"], entry["video"]["height"]
        if not self.still:
            self.base, self.zero = Fraction(entry["video"]["time_base"]), origin(entry)
        self.slots = defaultdict(list)
        self.ids = {track["id"] for track in doc["tracks"]}
        for track in doc["tracks"]:
            last = track["first"] + len(track["path"]) - 1
            for slot in range(track["first"] // self.SLOT, last // self.SLOT + 1):
                self.slots[slot].append(track)

    def ms(self, index):
        return 0 if self.still else (self.pts[index] * self.base - self.zero) * 1000

    def at(self, index):
        """그 프레임에 있는 (이름, x, y, 반지름, 상태) 전부."""
        return [(track["id"], *track["path"][index - track["first"]])
                for track in self.slots.get(index // self.SLOT, ())
                if track["first"] <= index < track["first"] + len(track["path"])]

    def index_at(self, milliseconds):
        """그 시각 이후 첫 프레임의 자리."""
        if self.still:
            return 0 if milliseconds <= 0 else 1
        moment = (Fraction(milliseconds, 1000) + self.zero) / self.base
        return bisect_left(self.pts, math.ceil(moment))

    def between(self, begin, end):
        return range(self.index_at(begin), self.index_at(end))

    def spans(self):
        """자취마다 나타나는 원본 ms 구간."""
        for track in self.doc["tracks"]:
            last = track["first"] + len(track["path"]) - 1
            yield track["id"], [math.floor(self.ms(track["first"])), math.floor(self.ms(last)) + 1]


def read_rows(run):
    path = private_dir(run) / FILE
    if not path.exists() and not path.is_symlink():
        return []
    rows = parse_json(read_bytes(path, "보호 기록"), "보호 기록").get("rows")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise WorkshopError("보호 기록의 형식이 잘못되었습니다. 아무것도 허락하지 않습니다.")
    return rows


class Guard:
    """현재 결정이나 동결한 결정을 읽어 무엇을 어떻게 보여도 되는지 답한다.

    lens는 packet 하나에 실제로 놓인 원본 화면과 소리(packet_views)다. 있으면 그때 가렸던 얼굴과 지웠던
    소리를 그 뒤의 결정과 관계없이 그대로 가리고 지운다. 없으면 이 기기에서만 쓰는 작업이다.
    """

    def __init__(self, run, rows=None, analysis=None, lens=None):
        self.run, self.live_ledger, self.creative = run, rows is None, creative(run)
        self.personal = is_personal(run)
        self.lens = lens
        self.rows = read_rows(run) if rows is None else rows
        self.study = analysis or study(run)
        self.entries = {label(entry): entry for entry in load_book(run)["sources"]}
        self.turns = self.study.read(orientation.FILE, {})
        self.clock = self.study.read(sync.FILE, {"groups": []})
        self.cached = {}
        self.copy_marks = {}
        self.refresh()

    def refresh(self):
        self.lifted = {row["ref"] for row in self.rows if row["type"] in ("lift", "revoke")}
        if self.personal:
            # 슬롯 한 건에서 나온 A, K, G 중 하나를 거두면 나머지도 함께 닫는다.
            self.lifted.update(row["allow"] for row in self.rows
                               if "allow" in row and row["id"] in self.lifted)
            self.lifted.update(row["id"] for row in self.rows if row.get("allow") in self.lifted)
        # 한 번 거둔 해제는 결정을 되돌리거나 새로 허락해도 되살아나지 않는다.
        self.closed = {row["release"] for row in self.rows if row["type"] == "withdraw"}
        self.placed = {row["delivery"] for row in self.rows if row["type"] == "placed"}
        self.kinds = defaultdict(list)
        for row in self.rows:
            if row["id"] not in self.lifted:
                self.kinds[row["type"]].append(row)
        self.open, self.judged, self.asked = defaultdict(list), {}, {}
        for row in self.kinds["exempt"]:
            self.open[row["source"], row["track"]].append(row)

    def add(self, event_type, /, **fields):
        return self.add_many([(event_type, fields)])[0]

    def add_many(self, events):
        """기록을 덧붙인다. 앞선 기록은 고치거나 지우지 않는다. 파일에 쓴 뒤에만 메모리에 반영한다."""
        if not self.live_ledger:
            raise WorkshopError("동결한 결정은 고칠 수 없습니다.")
        counts = defaultdict(int)
        for row in self.rows:
            counts[row["id"][0]] += 1
        added = []
        for event_type, fields in events:
            letter = LETTERS.get(event_type, "D")
            counts[letter] += 1
            added.append({"id": f"{letter}{counts[letter]:04d}", "at": now(),
                          "type": event_type, **fields})
        write_json(private_dir(self.run) / FILE, {"rows": self.rows + added}, mode=0o600)
        self.rows.extend(added)
        self.refresh()
        return added

    def row(self, name, *kinds):
        for row in self.rows:
            if row["id"] == name and row["type"] in kinds:
                return row
        raise WorkshopError(f"그런 기록이 없습니다: {safe_name(name, '기록 번호')}")

    def entry(self, name):
        if name not in self.entries:
            raise WorkshopError("보호 기록에 있는 원본이 sources.json에 없습니다.")
        return self.entries[name]

    def live(self, kind, entry):
        name = label(entry)
        return [row for row in self.kinds[kind] if row["source"] == name]

    def delivered(self, entry):
        """lens에 든 이 원본의 전달본. 원본 내용이 달라졌으면 세지 않는다."""
        return [view for view in (self.lens or {}).get(label(entry), ())
                if view["sha256"] == entry["sha256"]]

    @property
    def lens(self):
        return self._lens

    @lens.setter
    def lens(self, value):
        """같은 시각에는 마지막으로 전달한 유효 화면 하나의 예외와 가림을 한 쌍으로 쓴다.

        동결본에는 겹침을 정리한 목록을 같은 순서로 남긴다. 소리만 받은 구간은 화면을 대체하지 않는다.
        """
        self._lens = None if value is None else {}
        for name, views in (value or {}).items():
            covered, selected = [], []
            for view in reversed(views):
                picture = subtract(view["picture"], covered)
                if picture or view["sound"]:
                    selected.append({**view, "picture": picture})
                    covered = merge(covered + picture)
            self._lens[name] = selected[::-1]

    def picture_at(self, entry, moment):
        for view in self.delivered(entry):
            if any(a <= moment < b for a, b in view["picture"]):
                return view
        return None

    # 추적과 보류

    def tracks(self, entry, needed=True):
        name = track_file(entry)
        if name not in self.cached:
            doc = self.study.read(name)
            self.cached[name] = Tracks(entry, doc) if doc and doc.get("tracking") == TRACKING else None
        if needed and not self.cached[name]:
            raise WorkshopError(f"{entry['id']}: 현재 방식의 추적 기록이 없습니다. guard scan으로 "
                                "다시 찾고 사람 번호와 가림을 확인하세요.")
        return self.cached[name]

    def held(self, entry, kind):
        """아직 쓸 수 없는 구간. 사용자가 확인하지 않은 곳은 모두 여기에 든다."""
        whole = extent(entry, kind)
        if not whole:
            return []
        clears = [row for row in self.live("clear", entry) if kind in row["media"]]
        holds = [[row["in_ms"], row["out_ms"]] for row in self.live("hold", entry)
                 if kind in row["media"]]
        opened = [[row["in_ms"], row["out_ms"]] for row in clears]
        if self.personal:
            # 목록 승인은 미검토 보류에만 적용한다. 추적 보류에는 아래의 수동 clear만 쓴다.
            opened += [span for row in self.kinds["allow"] for part in row["scope"]
                       if part["source"] == label(entry) and part["sha256"] == entry["sha256"]
                       for span in part[kind]]
        holds += subtract([whole], opened)
        if kind == "picture":
            tracks = self.tracks(entry, needed=False)
            if not tracks:
                return [whole]
            for begin, end, _, since in tracks.doc["holds"]:
                later = [[r["in_ms"], r["out_ms"]] for r in clears if r["seen"] >= since]
                holds += subtract([[begin, end]], later)
        return overlap(holds, [whole])

    def allowed(self, entry, kind, begin, end):
        whole = extent(entry, kind)
        return subtract(overlap([[begin, end]], [whole]), self.held(entry, kind)) if whole else []

    def require(self, scope):
        """쓰려는 구간에 보류가 조금이라도 있으면 멈춘다."""
        for item in scope:
            entry = self.entry(item["source"])
            for kind, word in (("picture", "화면"), ("sound", "소리")):
                left = overlap(self.held(entry, kind), item[kind])
                if left:
                    raise WorkshopError(f"{entry['id']} {left[0][0]}~{left[0][1]}ms의 {word}가 "
                                        "보류 상태입니다. 사용자의 로컬 확인이 필요합니다.")

    def mutes(self, entry, bounded=True):
        """원본에서 지울 소리. 같은 때 녹음한 다른 원본의 결정도 옮겨 온다.

        lens가 있으면 받은 전달본 어디에서도 들리지 않던 소리를 함께 지운다. 나중에 음소거를 거둬도
        그 사람에게는 다시 들리지 않는다. bounded가 거짓이면 지금의 결정만 본다.
        """
        name, spans = label(entry), []
        for row in self.kinds["mute"]:
            if row["source"] == name:
                spans.append([row["in_ms"], row["out_ms"]])
            else:
                spans += [[a, b] for other, a, b in sync.project(
                    self.clock, row["source"], row["in_ms"], row["out_ms"]) if other == name]
        if bounded and self.lens is not None:
            views = self.delivered(entry)
            heard = [span for view in views for span in subtract(view["sound"], view["mute"])]
            spans += subtract([span for view in views for span in view["sound"]], heard)
        return merge(spans)

    # 가림

    def exemption(self, entry, track, milliseconds):
        """그 순간 이 사람을 가리지 않아도 되는 결정. lens가 있으면 그 얼굴이 보이는 전달본도 있어야 한다."""
        rows = [row for row in self.open.get((label(entry), track), ())
                if row["in_ms"] <= milliseconds < row["out_ms"]]
        if rows and self.lens is not None:
            view = self.picture_at(entry, milliseconds)
            rows = [row for row in rows if view and row["id"] in view["open"]]
        return max(rows, key=lambda row: row["skin"], default=None)

    def revealed(self, entry, picture, bounded=True):
        """그 구간에서 얼굴을 드러낼 수 있는 결정과 그 부분. exemption과 같은 조건을 구간으로 센다."""
        tracks = self.tracks(entry, needed=False) if picture else None
        if not tracks:
            return []
        found = []
        for row in self.live("exempt", entry):
            if row["track"] not in tracks.ids:
                continue
            spans = overlap([[row["in_ms"], row["out_ms"]]], picture)
            if bounded and self.lens is not None:
                spans = overlap(spans, [span for view in self.delivered(entry)
                                        if row["id"] in view["open"] for span in view["picture"]])
            if spans:
                found.append((row, spans))
        return found

    def placed_by_hand(self, kind, entry, moment):
        """선택한 사본에 있던 원과 네모는 현재 더 엄격해진 가림과 함께 유지한다."""
        rows = self.live(kind, entry)
        if view := self.picture_at(entry, moment):
            kept = set(view["veil"]) & self.lifted
            rows += [row for row in self.rows if row["type"] == kind and row["id"] in kept]
        return rows

    def veils(self, entry, index, faces):
        """그 프레임에 그릴 원과 네모, 그리고 가리지 않는 사람을 돌려준다.

        놓쳤거나 누구인지 가를 수 없는 프레임과 앞뒤로 넓힌 프레임에는 예외를 적용하지 않는다.
        """
        tracks = self.tracks(entry)
        moment, aspect = tracks.ms(index), tracks.height / tracks.width
        circles, shown = [], []
        for track, x, y, radius, state in tracks.at(index):
            row = self.exemption(entry, track, moment) if faces and state in SURE else None
            if row:
                shown.append((track, x, y, radius, state, row))
            else:
                circles.append([x, y, radius])
        for row in self.placed_by_hand("circle", entry, moment):
            if spot := between_keys(row["keys"], moment):
                circles.append(spot)
        clear = []
        for item in shown:
            # 다른 사람의 원이 주인공 얼굴까지 들어오면 그동안은 주인공도 가린다.
            near = any(math.hypot(item[1] - x, (item[2] - y) * aspect)
                       < max(r + item[3] * 0.4, (r + item[3]) * 0.6) for x, y, r in circles)
            if near:
                circles.append(list(item[1:4]))
            else:
                clear.append(item)
        boxes = [row["box"] for row in self.placed_by_hand("box", entry, moment)
                 if row["in_ms"] <= moment < row["out_ms"]]
        if boxes:
            # 원 전체가 불투명한 네모 안이면 얼굴이 보이지 않는다. 조금이라도 남으면 허락을 요구한다.
            clear = [item for item in clear if not any(
                x <= item[1] - item[3] and item[1] + item[3] <= x + w
                and y <= item[2] - item[3] / aspect and item[2] + item[3] / aspect <= y + h
                for x, y, w, h in boxes)]
        return circles, boxes, clear

    def face_spans(self, entry, picture, picks=None):
        """공개할 얼굴이 남은 원본 시각만 모은다. 편집은 선택한 프레임, 관찰본은 허용 화면을 쓴다."""
        allowed = merge(span for _, spans in self.revealed(entry, picture) for span in spans)
        if not allowed:
            return []
        tracks = self.tracks(entry)
        indices = (picks if picks is not None else
                   (n for a, b in allowed for n in tracks.between(a, b)))
        spans, previous, start, last = [], None, None, None
        for index in indices:
            if index == previous:
                continue
            previous = index
            if self.veils(entry, index, True)[2]:
                last = math.floor(tracks.ms(index))
                if start is None:
                    start = last
            elif start is not None:
                spans.append([start, last + 1])
                start = None
        if start is not None:
            spans.append([start, last + 1])
        return overlap(spans, allowed)

    def skin_spots(self, entry, track, positions):
        """피부를 고를 수 있는 프레임과 얼굴 자리. 세기가 변하는 앞뒤 0.3초까지 본다.

        얼굴이 앞을 보고, 피부 보정을 허락했고, 누구의 원과도 겹치지 않는 프레임만 남긴다.
        """
        tracks, low, high = self.tracks(entry), min(positions), max(positions)
        first = tracks.index_at(tracks.ms(low) - SKIN_RAMP)
        last = min(tracks.index_at(tracks.ms(high) + SKIN_RAMP) + 1, len(tracks.pts or [0]))
        aspect, spots = tracks.height / tracks.width, {}
        for index in range(first, last):
            _, _, clear = self.veils(entry, index, True)
            mine = next((item for item in clear if item[0] == track), None)
            if not mine or mine[4] != FRONT or not mine[5]["skin"]:
                continue
            _, x, y, radius, *_ = mine
            if not any(name != track and math.hypot(a - x, (b - y) * aspect) < r + radius
                       for name, a, b, r, _ in tracks.at(index)):
                spots[index] = [x, y, radius]
        return range(first, last), spots

    def skin_curve(self, entry, window, sure, positions):
        """피부 보정의 세기 변화. 확실한 프레임에서 0.3초에 걸쳐 켜지고 꺼진다."""
        tracks = self.tracks(entry)
        if tracks.still:
            return {0: 1.0 if 0 in sure else 0.0}
        room = {}
        for order in (window, reversed(window)):
            edge = None
            for index in order:
                if index not in sure:
                    edge = tracks.ms(index)
                gap = SKIN_RAMP if edge is None else abs(tracks.ms(index) - edge)
                room[index] = min(room.get(index, SKIN_RAMP), gap)
        curve = {}
        for index in positions:
            part = min(1.0, float(room[index]) / SKIN_RAMP)
            curve[index] = part * part * (3 - 2 * part)
        return curve

    # 결과물에 쓰인 보호와 지금의 보호

    def shape(self, entry, picture):
        """그 구간의 프레임마다 누구를 어디에서 가리는지의 지문. 자취의 자리나 PTS가 바뀌면 달라진다."""
        name = track_file(entry)
        key = (name, self.study.files.get(name), json.dumps(picture))
        if key not in _shapes:
            tracks = self.tracks(entry, needed=False)
            if not tracks:
                return None
            parts, frames = [], [tracks.between(a, b) for a, b in picture]
            for track in sorted(tracks.doc["tracks"], key=lambda row: row["id"]):
                first, path = track["first"], track["path"]
                for part in frames:
                    rows = [[0 if tracks.still else tracks.pts[n], *path[n - first][:3],
                             path[n - first][3] in SURE]
                            for n in range(max(part.start, first), min(part.stop, first + len(path)))]
                    if rows:
                        parts.append(digest(json.dumps([track["id"], rows]).encode()))
            _shapes[key] = digest(json.dumps([TRACKING, parts]).encode())
        return _shapes[key]

    def facts(self, scope, places=(), bounded=True):
        """결과물을 만들 때의 보호 상태와 화면에 쓴 지명. 나중에 지금의 상태와 맞춰 본다.

        open은 실제로 드러낸 얼굴의 결정이고 mute는 실제로 지운 소리다. bounded가 거짓이면 lens 없이
        지금의 결정만 적는다.
        """
        result = []
        for item in scope:
            entry, picture = self.entry(item["source"]), item["picture"]

            def touching(kind):
                return sorted(row["id"] for row in self.live(kind, entry)
                              if overlap([[row["in_ms"], row["out_ms"]]], picture))

            result.append({
                "source": item["source"], "shape": self.shape(entry, picture) if picture else None,
                "veil": touching("circle") + touching("box"),
                "open": sorted(row["id"] for row, _ in self.revealed(entry, face_times(item), bounded)),
                "mute": overlap(self.mutes(entry, bounded), item["sound"]),
                "turn": self.turn_facts(entry, picture)})
        titles = self.study.read(PLACES, {}) if places else {}
        return {"sources": result,
                "places": {name: public_label(titles.get(name)) for name in sorted(places)}}

    def turn_facts(self, entry, picture):
        """쓰인 PTS 구간마다 보여 준 방향과, 그 가운데 확정된 구간."""
        if not picture:
            return {"show": [], "fixed": []}
        rows = orientation.rows(self.turns, entry)
        if entry["kind"] == "still":
            return {"show": [[0, 1, *orientation.turn_at(self.turns, entry, None)]],
                    "fixed": [[0, 1]] if rows and rows[0]["state"] == "fixed" else []}
        video, zero = entry["video"], origin(entry)
        base = Fraction(video["time_base"])
        used = [[math.floor((Fraction(a, 1000) + zero) / base),
                 math.ceil((Fraction(b, 1000) + zero) / base)] for a, b in picture]
        rows = rows or [{"in_pts": video["first_pts"], "out_pts": video["end_pts"], "state": ""}]
        show, fixed = [], []
        for row in rows:
            turn = list(orientation.turn_at(self.turns, entry, row["in_pts"]))
            for a, b in overlap([[row["in_pts"], row["out_pts"]]], used):
                if show and show[-1][1] == a and show[-1][2:] == turn:
                    show[-1][1] = b
                else:
                    show.append([a, b, *turn])
                if row["state"] == "fixed":
                    fixed.append([a, b])
        return {"show": show, "fixed": merge(fixed)}

    def conflict(self, scope, facts):
        """지금 상태가 만들 때와 어긋나면 (분류, 이유)를 준다.

        예외나 음소거가 느슨해진 것은 막지 않는다. 자취의 자리, 방향 구간, 지명은 달라지기만 해도 막는다.
        """
        past = facts.get("sources", []) if isinstance(facts, dict) else []
        if len(scope) != len(past):
            return "changed", "보호 상태 기록이 맞지 않습니다."
        now_facts = self.facts(scope, facts["places"], bounded=False)
        for item, then, current in zip(scope, past, now_facts["sources"]):
            entry = self.entry(item["source"])
            if entry["sha256"] != item["sha256"] or then["source"] != item["source"]:
                return "changed", "원본 버전이 바뀌었습니다."
            for kind in ("picture", "sound"):
                if overlap(self.held(entry, kind), item[kind]):
                    return "held", "쓰인 구간이 보류 상태입니다."
            if (current["shape"] != then["shape"] or set(current["veil"]) - set(then["veil"])
                    or set(then["open"]) - set(current["open"])
                    or subtract(current["mute"], then["mute"])):
                return "changed", "사람의 자취나 보호 결정이 바뀌어 다시 만들어야 합니다."
            if (current["turn"]["show"] != then["turn"]["show"]
                    or subtract(then["turn"]["fixed"], current["turn"]["fixed"])):
                return "turn", "방향 결정이 바뀌어 다시 만들어야 합니다."
        if now_facts["places"] != facts["places"] or None in facts["places"].values():
            return "changed", "화면에 쓴 지명의 이름이나 공개 여부가 바뀌어 다시 만들어야 합니다."
        return None

    # 결과물, 허락, 전달

    def refused(self, content):
        """철회한 결과물과 내용이 같은지. 캐시에서 다시 꺼내 새 번호를 받는 일을 막는다."""
        return any(row["type"] == "product" and row["id"] in self.lifted
                   and row["sha256"] == content for row in self.rows)

    def current(self, job):
        """이 그래픽을 만든 packet과 해제, 재료가 지금도 유효한지. 아니면 (분류, 이유)다.

        job 번호(j)로 거뒀든 장부의 기록 번호(B)로 거뒀든, 내용이 같은 그림은 모두 막는다.
        """
        if any(row["type"] == "graphic" and {row["id"], row["job"]["id"]} & self.lifted
               and row["job"]["sha256"] == job["sha256"] for row in self.rows):
            return "revoked", "거둔 그래픽이거나 그것과 내용이 같습니다."
        key = stable_digest(job)
        if key not in self.asked:
            from . import gfx  # gfx가 이 모듈을 읽으므로 쓸 때 불러온다.
            self.asked[key] = "changed", "그래픽의 근거가 서로를 가리킵니다."
            try:
                gfx.current(self.run, job, self)
                self.asked[key] = None
            except WorkshopError as error:
                self.asked[key] = "revoked", str(error)
            except (OSError, KeyError):
                # 깨진 기록 하나 때문에 철회와 정리가 멈추지 않게 이 그래픽만 막는다.
                self.asked[key] = "changed", "그래픽의 근거를 읽을 수 없습니다."
        return self.asked[key]

    def keep(self, job):
        """쓴 그래픽의 근거와 재료를 한 번만 적고 번호를 준다. 이 기록도 전달 허락이 아니다."""
        row = next((row for row in self.kinds["graphic"] if row["job"] == job), None)
        return (row or self.add("graphic", job=job))["id"]

    def makers(self, product):
        """이 결과물의 편집을 만든 세션. 그대로 옮긴 사본이면 앞선 결과물에서 찾는다."""
        if product["bond"]:
            return {self.row(product["bond"], "packet")["session"]}
        return {name for parent in product["parents"]
                for name in self.makers(self.row(parent, "product"))}

    def unseen(self, product, session):
        """직접 그린 그림이 보이는 결과물은 사용자가 본 뒤에만 만든 세션 밖으로 나간다.

        그림으로 그린 이름이나 문구는 알아낼 수 없기 때문이다. 확인은 번호와 해시가 같은 파일에만 통한다.
        """
        if not product.get("art") or self.makers(product) == {session}:
            return None
        if any((row["product"], row["sha256"]) == (product["id"], product["sha256"])
               for row in self.kinds["vetted"]):
            return None
        return ("직접 그린 그림이 보이는 결과물입니다. 만든 세션이 아닌 곳에 주려면 사용자가 끝까지 본 뒤 "
                "자신의 터미널에서 해제하며 확인해야 합니다.")

    def register(self, kind, path, scope, parents=(), places=(), releases=(), bond=None,
                 facts=None, *, rendered_digest=None, jobs=(), art=()):
        """로컬 결과물 하나를 해시로 등록한다. 등록은 전달 허락이 아니다.

        releases와 bond는 이 결과물을 만드는 데 쓴 전달과 만든 packet이다. 앞선 결과물을 그대로 옮긴
        것이면 그 facts를 물려받는다. jobs는 편집에 쓴 그래픽의 기록 번호, art는 그 가운데 이 결과물의
        화면에 보이는 것이다.
        """
        # Master는 잠금 밖에서 읽은 임시 파일을 같은 inode로 발행한다.
        content = rendered_digest if rendered_digest is not None else file_digest(path)
        if self.refused(content):
            raise WorkshopError("철회한 결과물과 내용이 같습니다. 보호나 구간을 바꿔 다시 만드세요.")
        fields = {"kind": kind, "file": path.relative_to(ROOT).as_posix(), "sha256": content,
                  "scope": scope, "facts": facts or self.facts(scope, places),
                  "parents": sorted(set(parents)), "releases": sorted(set(releases)), "bond": bond}
        # 그래픽이 없는 결과물의 기록은 앞선 계약과 같은 모양으로 남긴다.
        drawn = {"jobs": sorted(set(jobs)), "art": sorted(set(art))}
        fields |= {key: value for key, value in drawn.items() if value}
        for row in self.kinds["product"]:
            if all(row.get(key) == fields.get(key) for key in (*fields, *drawn)):
                return row
        return self.add("product", **fields, analysis=self.study.version)

    def authority(self, product):
        """결과물과 그 근거가 지금도 쓸 수 있는지. 아니면 (분류, 이유)다."""
        name = product["id"]
        if name not in self.judged:
            # 기록이 서로를 근거로 가리켜도 끝없이 돌지 않고 막는다.
            self.judged[name] = "changed", "결과물의 근거가 서로를 가리킵니다."
            self.judged[name] = self.judge(product)
        return self.judged[name]

    def judge(self, product):
        """앞선 결과물, 만든 packet, 근거가 된 해제와 전달본, 그래픽, 지금의 보호까지 거슬러 올라간다."""
        if product["id"] in self.lifted or self.refused(product["sha256"]):
            return "revoked", "철회한 파일이거나 그 파일과 내용이 같습니다."
        if product["bond"] in self.lifted:
            return "revoked", "이 결과물을 만든 packet을 거뒀습니다."
        for name in product["parents"]:
            if why := self.authority(self.row(name, "product")):
                return why
        copies = self.copies()
        for name in product["releases"]:
            why = self.standing(self.row(name, "release"))
            if not why:
                why = (self.loose(copies[name]) if name in copies
                       else ("revoked", "전달본이 없습니다."))
            if why:
                return why[0], f"근거가 된 해제를 더 쓸 수 없습니다. {why[1]}"
        for name in product.get("jobs", ()):
            if why := self.current(self.row(name, "graphic")["job"]):
                return why[0], f"화면에 쓴 그래픽을 더 쓸 수 없습니다. {why[1]}"
        return self.conflict(product["scope"], product["facts"])

    def product_path(self, product):
        path = inside(product["file"], f"work/film-flow/{self.run}", f"output/film-flow/{self.run}")
        if file_digest(regular(path, "결과물")) != product["sha256"]:
            raise WorkshopError("결과물의 내용이 등록한 해시와 다릅니다. 다시 만드세요.")
        return path

    def covered(self, product, grants):
        """이 해제에 묶은 허락들만으로 모자라면 이유를 준다. 이름만 같은 다른 허락은 세지 않는다."""
        if not product["scope"]:
            return "어느 원본에서 왔는지 알 수 없는 결과물은 해제할 수 없습니다."
        if (self.creative and product["kind"] in COMPOSED
                and not any(item["picture"] for item in product["scope"])):
            # L컷의 소리만 남은 구간에도 글자와 그림은 보인다. 소리 허락으로 그 화면을 내보내지 않는다.
            return ("쓰인 원본 화면이 없는 편집 결과라 해제를 보류합니다. 원본 화면이 보이는 구간으로 다시 "
                    "만드세요.")
        if any(row["id"] in self.lifted for row in grants):
            return "근거가 된 허락이 철회되었습니다."
        grants = [row for row in grants if product["kind"] in row["kinds"]]
        if product["kind"] == "master":
            # 내용이 같아도 다른 attempt의 파일이면 허락한 그 파일이 아니다.
            exact = product["id"], product["sha256"]
            grants = [row for row in grants if (row.get("product"), row.get("sha256")) == exact]
        if not grants:
            return "이 파일을 받을 허락이 없습니다."
        if why := self.unseen(product, grants[0]["session"]):
            return why
        for item in product["scope"]:
            name = item["source"].split("/")[0]
            # 화면과 소리가 비어 있어도 그 원본을 적은 허락이 있어야 한다.
            parts = [(part, row["faces"]) for row in grants for part in row["scope"]
                     if part["source"] == item["source"] and part["sha256"] == item["sha256"]]
            if not parts:
                return f"{name}은 허락한 원본이 아닙니다."
            seen = [span for part, _ in parts for span in part["picture"]]
            opened = [span for part, faces in parts if faces for span in part["picture"]]
            heard = [span for part, _ in parts for span in part["sound"]]
            if (subtract(item["picture"], seen) or subtract(face_times(item), opened)
                    or subtract(item["sound"], heard)):
                return f"{name}의 얼굴, 화면, 소리 허락 범위를 벗어납니다."
        return None

    def standing(self, release):
        """이 해제가 지금도 유효한지. 유효하지 않으면 (분류, 이유)다."""
        if release["id"] in self.lifted or release["id"] in self.closed:
            if self.personal:
                return "revoked", "닫힌 해제입니다. 재전달하지 말고 상태와 철회 사유를 확인하세요."
            return "revoked", "거둔 해제입니다. 필요하면 새로 해제하세요."
        product = self.row(release["product"], "product")
        if product["sha256"] != release["sha256"]:
            return "changed", "해제한 파일과 해시가 다릅니다."
        if why := self.authority(product):
            return why
        reason = self.covered(product, [self.row(name, "grant") for name in release["grants"]])
        return ("revoked", reason) if reason else None

    def bond(self, packet):
        """이 packet을 받기로 사용자가 확인한 대상. 정하지 않았거나 거뒀으면 멈춘다.

        v1.2에서는 실작 허용 기록에서 빠진 역할, 모델, 세션도 쓸 수 없다. 철회, 정리, 상태 확인은 이 함수를
        지나지 않으므로 그 뒤에도 할 수 있다.
        """
        for row in self.kinds["packet"]:
            if row["packet"] == packet:
                present(self.run, row)
                return row
        if self.personal:
            raise WorkshopError("유효한 배정이 없습니다. guard status에서 승인과 personal bind를 확인하세요.")
        raise WorkshopError("받는 사람을 정하지 않았거나 거둔 packet입니다. 사용자가 guard packet으로 "
                            "먼저 정해야 합니다.")

    def copies(self):
        """거두지 않은 전달본. 해제 하나에는 하나뿐이다."""
        gone = {row["delivery"] for row in self.rows if row["type"] == "withdraw"}
        return {row["release"]: row for row in self.rows
                if row["type"] == "delivery" and row["id"] not in gone}

    def copy_path(self, copy):
        place = PurePosixPath(copy["file"])
        return inside(place.parent, f"work/film-flow/{self.run}/packets") / place.name

    @staticmethod
    def copy_mark(path):
        st = path.stat(follow_symlinks=False)
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    def loose(self, copy):
        """전달본이 끝까지 놓였고 받는 사람이 그대로인지. 아니면 (분류, 이유)다."""
        if copy["id"] not in self.placed:
            return "revoked", "전달을 끝까지 마치지 못했습니다."
        if copy["bond"] in self.lifted:
            return "revoked", "받는 사람을 거둔 packet입니다."
        path = self.copy_path(copy)
        try:
            before = self.copy_mark(path)
            if self.copy_marks.get(path) == (before, copy["sha256"]):
                return None
            with open_regular(path, "전달본") as file:
                content = hashlib.file_digest(file, "sha256").hexdigest()
                same = os.path.samestat(os.fstat(file.fileno()), path.stat(follow_symlinks=False))
            if before != self.copy_mark(path):
                return "changed", "읽는 동안 전달본이 바뀌었습니다."
        except (OSError, WorkshopError):
            return "changed", "전달본이 packet에 그대로 있지 않습니다."
        if not same or content != copy["sha256"]:
            return "changed", "전달본의 내용이 전달할 때와 다릅니다."
        self.copy_marks[path] = before, content
        return None

    def withdraw(self, release, copy, why):
        """해제를 닫는다. 파일부터 치우고 기록하므로 중간에 끊겨도 다음 명령이 이어서 마친다."""
        if copy:
            path = self.copy_path(copy)
            if os.path.lexists(path):
                os.replace(path, private_dir(self.run, "quarantine") / f"{copy['id']}-{path.name}")
            if why[0] != "turn":
                self.add("exposure", delivery=copy["id"], release=release["id"],
                         product=release["product"], sha256=copy["sha256"], scope=release["scope"],
                         role=release["role"], model=release["model"], session=release["session"],
                         delivered_at=copy["at"], checked="unknown", reason=why[1])
        self.add("withdraw", delivery=copy["id"] if copy else None, release=release["id"],
                 reason=why[1])

    def sweep(self):
        """지금 허락과 맞지 않는 해제를 닫고 전달본을 격리한다. 이미 전달한 것은 노출로 남긴다.

        해제한 순서로 보므로 앞선 해제를 닫으면 그것을 근거로 쓴 노트의 해제도 함께 닫힌다.
        끝까지 마치지 못한 전달도 여기서 거둔다.
        """
        copies, moved = self.copies(), []
        for release in [row for row in self.rows if row["type"] == "release"]:
            if release["id"] in self.closed:
                continue
            copy = copies.get(release["id"])
            why = self.standing(release) or (self.loose(copy) if copy else None)
            if why:
                self.withdraw(release, copy, why)
                if copy:
                    moved.append(copy["id"])
        if moved:
            print(f"전달본 {len(moved)}개를 격리했습니다. 이미 받은 자료의 회수는 보장할 수 없습니다. "
                  "사용자에게 바로 알리세요.")
        return moved


def present(run, row):
    """현재 모드의 수신 권한을 쓸 때마다 다시 읽는다."""
    require_role(run, row["role"], row["model"], row["session"], allow=row.get("allow"))


def public_label(row):
    """지금 화면에 써도 되는 지명. 확인하지 않았거나 공개하지 않기로 했으면 None이다."""
    return row["label"].strip() if row and row["public"] and row["state"] == "confirmed" else None


def between_keys(keys, moment):
    """직접 놓은 원의 위치. 첫 점과 마지막 점 사이에서만 보인다."""
    if not keys[0][0] <= moment <= keys[-1][0]:
        return None
    for a, b in zip(keys, keys[1:]):
        if a[0] <= moment <= b[0]:
            part = float((moment - a[0]) / Fraction(b[0] - a[0])) if b[0] > a[0] else 0.0
            return [p + (q - p) * part for p, q in zip(a[1:], b[1:])]
    return list(keys[0][1:])


def face_times(item):
    """세부 구간이 없는 이전 기록은 얼굴을 허락한 화면 전체를 요구한다."""
    return item.get("face_spans", item["picture"] if item["faces"] else [])


def scope_item(entry, picture, sound, face_spans=()):
    spans = merge(face_spans)
    return {"source": label(entry), "sha256": entry["sha256"], "picture": merge(picture),
            "sound": merge(sound), "faces": bool(spans), "face_spans": spans}


def job_record(job):
    """그래픽 작업에서 이 기기의 경로만 뺀 기록. 장부와 동결본에 같은 모양으로 남긴다."""
    return json.loads(json.dumps({key: value for key, value in job.items() if key != "path"}))


def join_scope(items):
    """같은 원본을 여러 번 쓴 결과물의 범위를 원본마다 한 줄로 합친다."""
    rows = {}
    for item in items:
        row = rows.setdefault(item["source"], {**item, "picture": [], "sound": [], "face_spans": []})
        row["picture"], row["sound"] = (merge([*row[k], *item[k]]) for k in ("picture", "sound"))
        row["face_spans"] = merge(row["face_spans"] + face_times(item))
        row["faces"] = bool(row["face_spans"])
    return [rows[name] for name in sorted(rows)]


# 명령. 결정을 넓히는 명령만 사용자에게 직접 확인받는다.

def span_of(entry, begin, end, kinds):
    """생략한 끝을 원본의 처음과 끝으로 채운다."""
    whole = [span for kind in kinds if (span := extent(entry, kind))]
    if not whole:
        raise WorkshopError(f"{entry['id']}: 이 원본에는 고른 화면이나 소리가 없습니다.")
    low, high = min(span[0] for span in whole), max(span[1] for span in whole)
    begin, end = low if begin is None else begin, high if end is None else end
    if not low <= begin < end <= high:
        raise WorkshopError(f"{entry['id']}: 구간은 {low}~{high}ms 안이어야 합니다.")
    return begin, end


def pick_source(guard, source_id, version):
    return find({"sources": list(guard.entries.values())}, source_id, version)


def exempt(run, source_id, version, names, begin, end, skin):
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    begin, end = span_of(entry, begin, end, ("picture",))
    known = {track["id"] for track in guard.tracks(entry).doc["tracks"]}
    if not names or set(names) - known:
        raise WorkshopError("그런 사람 번호가 없습니다. guard tracks로 확인하세요.")
    confirm(f"{entry['id']} {begin}~{end}ms에서 {', '.join(names)}의 얼굴을 가리지 않습니다."
            f"{' 피부 보정도 허락합니다.' if skin else ''} 같은 사람이 다시 나타나면 따로 정합니다.",
            entry["id"])
    with lock(run_dir(run)):
        guard = same_study(run, guard)
        rows = [guard.add("exempt", source=label(entry), track=name, in_ms=begin, out_ms=end,
                          skin=bool(skin)) for name in names]
    return {"decisions": [row["id"] for row in rows]}


def same_study(run, before):
    """확인하는 사이에 추적이나 실작 허용이 바뀌었으면 보지 않은 내용을 허락하게 되므로 멈춘다."""
    making(run)
    guard = Guard(run)
    if guard.study.version != before.study.version:
        raise WorkshopError("확인하는 동안 분석이 바뀌었습니다. guard review부터 다시 하세요.")
    return guard


def clear(run, source_id, version, begin, end, media):
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    media = [kind for kind in media or ("picture", "sound") if extent(entry, kind)]
    begin, end = span_of(entry, begin, end, media)
    if "picture" in media:
        guard.tracks(entry)
    seen = int(guard.study.version[1:]) if guard.study.version else 0
    words = " ".join({"picture": "화면", "sound": "소리"}[kind] for kind in media)
    confirm(f"{entry['id']} {begin}~{end}ms의 {words}을(를) 로컬에서 끝까지 확인했고, 가려야 할 사람과 "
            "정보가 모두 처리되었습니다.", entry["id"])
    with lock(run_dir(run)):
        row = same_study(run, guard).add("clear", source=label(entry), in_ms=begin, out_ms=end,
                                         media=media, seen=seen)
    return {"decision": row["id"]}


def tighten(run, kind, source_id, version, begin, end, **fields):
    """보류, 음소거, 가림을 더한다. 더 엄격해지므로 바로 기록하고 전달본을 다시 살핀다."""
    with lock(run_dir(run)):
        guard = Guard(run)
        entry = pick_source(guard, source_id, version)
        begin, end = span_of(entry, begin, end, ("sound",) if kind == "mute" else
                             fields.get("media") or ("picture", "sound"))
        row = guard.add(kind, source=label(entry), in_ms=begin, out_ms=end, **fields)
        others = [other.split("/")[0] for other, *_ in
                  sync.project(guard.clock, label(entry), begin, end)] if kind == "mute" else []
        moved = guard.sweep()
    return {"decision": row["id"], "same_time_sources": others, "withdrawn": moved}


def hold(run, source_id, version, begin, end, media, reason):
    return tighten(run, "hold", source_id, version, begin, end,
                   media=list(media or ("picture", "sound")), reason=reason)


def mute(run, source_id, version, begin, end, reason):
    return tighten(run, "mute", source_id, version, begin, end, reason=reason)


def turn_parts(guard, entry, begin, end):
    """[begin, end) ms를 회전이 같은 것끼리 나눈다. 검토 화면 하나에는 방향이 하나뿐이다."""
    if not entry["video"] or entry["kind"] == "still":
        return [[begin, end]]
    tracks = guard.tracks(entry)
    edges = [begin]
    for first, *_ in orientation.headings(guard.turns, entry, tracks.pts, 0, len(tracks.pts))[1:]:
        at = math.floor(tracks.ms(first))
        if edges[-1] < at < end:
            edges.append(at)
    return [[a, b] for a, b in zip(edges, [*edges[1:], end])]


def one_turn(guard, entry, begin, end):
    """검토 화면에서 읽은 좌표는 방향이 바뀌는 곳을 넘어 쓸 수 없다."""
    parts = turn_parts(guard, entry, begin, end)
    if len(parts) > 1:
        raise WorkshopError(f"{entry['id']}: {parts[0][1]}ms에서 방향이 바뀝니다. 그 앞뒤를 나누어 "
                            "따로 정하세요.")


def shown_turn(guard, entry, milliseconds):
    """검토 화면에서 읽은 좌표를 되돌릴 때 쓸 방향."""
    tracks = guard.tracks(entry)
    index = min(tracks.index_at(milliseconds), len(tracks.pts or [0]) - 1)
    pts = None if tracks.still else tracks.pts[index]
    return orientation.turn_at(guard.turns, entry, pts)[0]


def ratios(values, count, what):
    try:
        numbers = [float(value) for value in values]
    except ValueError:
        numbers = []
    if len(numbers) != count or not all(0 <= value <= 1 for value in numbers):
        raise WorkshopError(f"{what}: 검토 화면에서 읽은 0~1 사이의 값 {count}개가 필요합니다.")
    return numbers


def box(run, source_id, version, begin, end, values, reason):
    guard = Guard(run)
    entry, area = pick_source(guard, source_id, version), ratios(values, 4, "--area")
    if area[0] + area[2] > 1 or area[1] + area[3] > 1 or not area[2] or not area[3]:
        raise WorkshopError("--area: 네모가 화면을 벗어납니다.")
    begin, end = span_of(entry, begin, end, ("picture",))
    one_turn(guard, entry, begin, end)
    stored = orientation.box_to_stored(area, shown_turn(guard, entry, begin))
    return tighten(run, "box", source_id, version, begin, end, media=["picture"],
                   box=[round(value, 5) for value in stored], reason=reason)


def circle(run, source_id, version, keys, reason):
    """놓친 사람 위에 원을 직접 놓는다. 점은 `ms,x,y,반지름`이고 사이는 곧게 잇는다."""
    guard = Guard(run)
    entry, placed = pick_source(guard, source_id, version), []
    if not entry["video"]:
        raise WorkshopError(f"{entry['id']}: 화면이 없는 원본입니다.")
    width, (low, high) = entry["video"]["width"], extent(entry, "picture")
    for text in keys:
        head, *rest = text.split(",")
        if not re.fullmatch(r"[0-9]{1,10}", head):
            raise WorkshopError("--key: 첫 값은 원본 ms 정수입니다.")
        moment = 0 if entry["kind"] == "still" else int(head)
        if not low <= moment < high:
            raise WorkshopError(f"--key: 시각은 {low}ms부터 {high}ms 전까지여야 합니다.")
        x, y, radius = ratios(rest, 3, "--key")
        turn = shown_turn(guard, entry, moment)
        radius *= orientation.upright(entry["video"], turn)[0] / width
        if round(radius, 5) <= 0:
            raise WorkshopError("--key: 반지름은 0보다 커야 합니다.")
        placed.append([moment, *orientation.to_stored(x, y, turn), radius])
    placed.sort()
    if len(placed) == 1:
        # 점이 하나면 1초 동안 두되 원본의 끝을 넘지 않는다.
        placed.append([min(placed[0][0] + 1000, high), *placed[0][1:]])
    if any(a[0] == b[0] for a, b in zip(placed, placed[1:])):
        raise WorkshopError("--key: 같은 시각의 점이 두 번 있습니다.")
    begin, end = placed[0][0], min(placed[-1][0] + 1, high)
    one_turn(guard, entry, begin, end)
    return tighten(run, "circle", source_id, version, begin, end, media=["picture"], keys=placed,
                   reason=reason)


def lift(run, name, reason):
    """앞선 결정 하나를 거둔다. 가림이나 보류를 푸는 쪽이면 실작 허용과 사용자 확인이 필요하다."""
    row = Guard(run).row(name, *DECISIONS[:-1])
    looser = row["type"] not in ("exempt", "clear")
    if looser:
        making(run)
        confirm(f"{row['source'].split('/')[0]} {row['in_ms']}~{row['out_ms']}ms의 "
                f"{row['type']} 결정을 거둡니다. 이미 거둔 해제는 되살아나지 않습니다.", name)
    with lock(run_dir(run)):
        if looser:
            making(run)
        guard = Guard(run)
        added = guard.add("lift", ref=name, reason=reason)
        moved = guard.sweep()
    return {"decision": added["id"], "withdrawn": moved}


def named(*texts):
    if any(not text.strip() or not text.isprintable() or len(text) > 128 for text in texts):
        raise WorkshopError("role, model, session, purpose, boundary는 모두 실제 값으로 적어야 합니다.")


def grant(run, role, model, session, purpose, kinds, sources, begin, end, media, faces,
          product=None):
    """받는 사람 한 명에게 무엇까지 보여 줄 수 있는지 사용자가 정한다."""
    if is_personal(run):
        raise WorkshopError("Personal은 personal approve와 bind로만 허락합니다.")
    named(role, model, session, purpose)
    require_role(run, role, model, session)
    guard, bound, exact = Guard(run), {}, ""
    if ("master" in kinds) != bool(product) or (product and set(kinds) != {"master"}):
        raise WorkshopError("master는 다른 종류와 섞지 않고 --product로 파일 하나를 정해 허락합니다.")
    if product:
        movie = guard.row(product, "product")
        if movie["kind"] != "master":
            raise WorkshopError("--product에는 master 결과물의 번호를 씁니다.")
        guard.product_path(movie)
        if why := guard.authority(movie):
            raise WorkshopError(why[1])
        bound = {"product": movie["id"], "sha256": movie["sha256"]}
        exact = f"{movie['id']} (sha256 {movie['sha256'][:12]}) 한 파일에만 적용합니다. "
    chosen = (list(guard.entries.values()) if sources == ["all"]
              else [pick_source(guard, *split_source(text)) for text in sources])
    if not chosen:
        raise WorkshopError("허락할 원본이 없습니다.")
    scope = []
    for entry in chosen:
        spans = {}
        for kind in ("picture", "sound"):
            whole = extent(entry, kind) if kind in media else None
            low, high = (whole or [0, 0])
            spans[kind] = overlap([[low if begin is None else begin, high if end is None else end]],
                                  [whole]) if whole else []
        scope.append({"source": label(entry), "sha256": entry["sha256"], **spans})
    names = ", ".join(entry["id"] for entry in chosen)
    confirm(f"{role} ({model}, 세션 {session})에게 {purpose} 목적으로 {names}의 {', '.join(kinds)}를 "
            f"줄 수 있습니다. {exact}{'소리를 포함합니다. ' if 'sound' in media else ''}"
            f"{'예외로 정한 주인공 얼굴이 보입니다.' if faces else '모든 얼굴을 가립니다.'}", role)
    with lock(run_dir(run)):
        require_role(run, role, model, session)
        row = Guard(run).add("grant", role=role, model=model, session=session, purpose=purpose,
                             kinds=sorted(set(kinds)), scope=scope, faces=bool(faces), **bound)
    return {"grant": row["id"]}


def split_source(text):
    source_id, _, version = text.partition("@")
    return source_id, version or None


def duty(text):
    """받는 사람이 쓰는 출력 폴더. Run 폴더 아래의 pilot/이름, revisions, revisions/r01만 받는다."""
    head, _, name = text.strip("/").partition("/")
    if head == "pilot" and name:
        return f"pilot/{safe_name(name, '후보 이름')}"
    if head == "revisions":
        return f"revisions/{numbered(name, 'r')}" if name else "revisions"
    raise WorkshopError("--output에는 pilot/A, revisions, revisions/r01처럼 맡은 출력 폴더를 적습니다.")


def holds_place(bond, place):
    """이 packet의 대상이 그 폴더를 쓰기로 정했는지. macOS에서는 a와 A가 같은 폴더일 수 있다."""
    place = place.casefold()
    return any(place == own or place.startswith(f"{own}/")
               for own in map(str.casefold, bond["outputs"]))


def assign(run, packet, role, model, session, purpose, boundary, outputs):
    """첫 전달 전에 packet 하나를 받는 사람 한 명에게 묶는다. 바꾸지 못하고 거두기만 한다.

    이 기록이 격리를 만들지는 않는다. 실행 환경이 이미 강제한 경계를 사용자가 확인해 적는 것이다.
    v1.2는 packet 하나에 출력 폴더를 하나까지만 맡기고, 본편은 run.json에 정한 감독에게만 맡긴다.
    """
    if is_personal(run):
        raise WorkshopError("Personal은 personal bind로만 packet을 연결합니다.")
    named(role, model, session, purpose, boundary)
    packet, outputs = safe_name(packet, "packet 이름"), sorted({duty(text) for text in outputs or ()})

    def narrow():
        if not outputs or not creative(run):
            return
        if len(outputs) > 1 or outputs == ["revisions"]:
            raise WorkshopError("--output에는 지금 맡길 출력 폴더 하나만 적습니다. Pilot과 본편을 함께 맡기거나 "
                                "revisions 전체를 맡기지 말고 pilot/A나 revisions/r01처럼 하나를 정하세요.")
        if outputs[0].startswith("revisions/"):
            record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
            if role != "director" or record.get("director") != session:
                raise WorkshopError("본편 폴더는 run.json의 director에 적힌 세션에 director 역할로만 맡깁니다.")

    require_role(run, role, model, session)
    narrow()
    confirm(f"{packet} packet을 {role} ({model}, 세션 {session})에게만 줍니다. 목적은 {purpose}입니다. "
            f"맡은 출력 폴더는 {', '.join(outputs) or '없음'}입니다.\n"
            f"이 세션이 packet과 맡은 폴더 밖을 열지 못하도록 실행 환경에서 이미 막았습니다. "
            f"막은 방법은 다음과 같습니다. {boundary}", packet)
    with lock(run_dir(run)):
        require_role(run, role, model, session)
        narrow()
        guard, who = Guard(run), {"role": role, "model": model, "session": session}
        if any(row["packet"].casefold() == packet.casefold() for row in guard.rows
               if row["type"] in ("packet", "delivery")):
            raise WorkshopError("이미 쓴 packet 이름입니다. 새 이름을 쓰세요.")
        for row in guard.kinds["packet"]:
            shared = any(holds_place(row, own) or holds_place({"outputs": outputs}, other)
                         for own in outputs for other in row["outputs"])
            if shared and any(row[key] != value for key, value in who.items()):
                raise WorkshopError("다른 받는 사람이 맡고 있는 출력 폴더입니다. 먼저 그 packet을 거두세요.")
            if shared and guard.creative:
                raise WorkshopError("이 세션의 다른 packet이 이미 맡고 있는 출력 폴더입니다. 그 packet을 이어 "
                                    "쓰거나 새 폴더를 맡기세요.")
        folder(f"work/film-flow/{guard.run}/packets/{packet}")
        row = guard.add("packet", packet=packet, **who, purpose=purpose, boundary=boundary,
                        outputs=outputs)
    return {"packet": row["id"], "name": packet, "outputs": outputs}


def vouch(run, product_name, grant_name):
    """직접 그린 그림을 만든 세션 밖으로 해제할 때만 사용자에게 묻는다. 확인한 파일의 해시를 돌려준다."""
    guard = Guard(run)
    product, given = guard.row(product_name, "product"), guard.row(grant_name, "grant")
    present(run, given)
    if not guard.unseen(product, given["session"]):
        return None
    confirm(f"{product['id']}를 play로 처음부터 끝까지 보았습니다. 그린 그림 안에 개인정보, 허락받지 않은 "
            "인용이나 닮은꼴, 확인하지 않은 대사와 지명이 없습니다. 이 확인은 이 파일 하나에만 쓰며 전달 "
            "허락을 대신하지 않습니다.", product["sha256"][:12])
    return product["sha256"]


def release(run, product_name, grant_names, *, slot=None):
    """허락한 범위 안에서 파일 하나, 받는 사람 하나에 묶인 해제를 만든다."""
    if is_personal(run) != (slot is not None):
        raise WorkshopError("제작 모드와 해제 절차가 다릅니다. Personal은 personal share를 쓰세요.")
    watched = vouch(run, product_name, grant_names[0])
    with lock(run_dir(run)):
        guard = Guard(run)
        product = guard.row(product_name, "product")
        given = [guard.row(name, "grant") for name in dict.fromkeys(grant_names)]
        if any(row[key] != given[0][key] for row in given for key in WHO):
            raise WorkshopError("받는 사람이나 목적이 다른 허락은 함께 쓸 수 없습니다.")
        if any(product["kind"] not in row["kinds"] for row in given):
            raise WorkshopError("이 종류의 파일을 허락하지 않은 grant가 섞여 있습니다.")
        present(run, given[0])
        if slot is not None:
            bond = guard.bond(slot)
            if (len(given) != 1 or given[0]["allow"] != bond["allow"]
                    or given[0]["id"] in guard.lifted):
                raise WorkshopError("현재 슬롯의 허락과 다릅니다.")
            if (product["kind"] in ("pilot", "range", "timeline", "preview")
                    and bond["role"] != "audience" and product["bond"] != bond["id"]):
                raise WorkshopError("편집본은 그 판을 맡은 슬롯만 받을 수 있습니다.")
            if bond["role"] == "audience" and product_name != bond["preview"]:
                raise WorkshopError("관객을 배정할 때 정한 첫 전체 시사본과 다릅니다.")
            # 같은 요청이 동시에 들어와도 하나의 해제만 만든다. 철회 이력도 찾는다.
            for old in guard.rows:
                if old["type"] != "release" or old["grants"] != [given[0]["id"]]:
                    continue
                if old["product"] == product_name:
                    if why := guard.standing(old):
                        raise WorkshopError(why[1])
                    return {"release": old["id"], "product": product_name, "sha256": old["sha256"]}
                if bond["role"] == "audience":
                    raise WorkshopError("관객은 한 시사본만 받습니다. 다른 판은 다시 허락하세요.")
        guard.product_path(product)
        if why := guard.authority(product):
            raise WorkshopError(why[1])
        if watched and watched == product["sha256"]:
            guard.add("vetted", product=product["id"], sha256=watched)
        if reason := guard.covered(product, given):
            if slot is not None:
                raise WorkshopError(f"{reason} 범위를 줄이거나 새 슬롯을 승인받으세요.")
            raise WorkshopError(f"{reason} 허락이 여럿이면 --grant를 모두 적으세요.")
        row = guard.add("release", product=product["id"], sha256=product["sha256"],
                        grants=[row["id"] for row in given], scope=product["scope"],
                        analysis=product["analysis"], **{key: given[0][key] for key in WHO})
    return {"release": row["id"], "product": product["id"], "sha256": product["sha256"]}


def deliver(run, release_name, packet, *, personal=False):
    """해제한 파일의 사본을 그 받는 사람의 packet에 놓는다. 전달 직전에 허락을 다시 읽는다.

    전달 기록을 먼저 남긴 뒤 파일을 보인다. 끝내지 못하면 파일을 치우고, 기록조차 쓰지 못하면 다음
    명령의 sweep이 마치지 못한 전달로 보고 거둔다.
    """
    packet = safe_name(packet, "packet 이름")
    with lock(run_dir(run)):
        guard = Guard(run)
        if guard.personal != personal:
            raise WorkshopError("제작 모드와 전달 절차가 다릅니다. Personal은 personal share를 쓰세요.")
        guard.sweep()
        row, bond = guard.row(release_name, "release"), guard.bond(packet)
        if why := guard.standing(row):
            raise WorkshopError(why[1])
        if any(bond[key] != row[key] for key in WHO):
            raise WorkshopError("이 packet을 받기로 한 역할, 모델, 세션, 목적이 해제와 다릅니다.")
        if personal:
            if any(guard.row(name, "grant")["allow"] != bond["allow"] for name in row["grants"]):
                raise WorkshopError("다른 슬롯에 허락한 해제입니다.")
            for item in row["scope"]:
                source_path(run, guard.entry(item["source"]), strict=True)
            if copy := guard.copies().get(release_name):
                guard.product_path(guard.row(row["product"], "product"))
                if copy["bond"] != bond["id"] or guard.loose(copy):
                    raise WorkshopError("전달본이 달라 재전송하지 않습니다.")
                return {"delivery": copy["id"], "file": copy["file"], "sha256": copy["sha256"]}
        if row["id"] in guard.copies():
            raise WorkshopError("이미 전달한 해제입니다.")
        path = guard.product_path(guard.row(row["product"], "product"))
        target = folder(f"work/film-flow/{guard.run}/packets/{packet}") / (row["id"] + path.suffix)
        if os.path.lexists(target):
            raise WorkshopError("packet에 같은 이름의 파일이 이미 있습니다. 새 packet을 쓰세요.")
        place = target.relative_to(ROOT).as_posix()
        with scratch(run) as room:
            copy = room / "copy"
            shutil.copyfile(path, copy)
            if file_digest(copy) != row["sha256"]:
                raise WorkshopError("복사한 파일의 해시가 해제한 값과 다릅니다.")
            copy.chmod(0o444)
            # 큰 파일을 옮기는 동안 격리가 바뀌었을 수 있으므로 보이기 직전에 다시 읽는다.
            present(run, bond)
            added = guard.add("delivery", release=row["id"], packet=packet, bond=bond["id"],
                              file=place, sha256=row["sha256"])
            try:
                publish(copy, target)
                guard.add("placed", delivery=added["id"])
            except BaseException:
                guard.withdraw(row, added, ("revoked", "전달을 끝까지 마치지 못했습니다."))
                raise
    return {"delivery": added["id"], "file": place, "sha256": row["sha256"]}


def revoke(run, name, reason):
    """해제, 결과물, 허락, packet, 그래픽, 그림 확인 가운데 하나를 철회한다. 승인과 캐시보다 앞선다."""
    if not reason.strip():
        raise WorkshopError("철회 이유를 적어야 합니다.")
    with lock(run_dir(run), wait=True):
        guard = Guard(run)
        guard.row(name, "release", "product", "grant", "packet", "graphic", "vetted", "allow")
        before = set(guard.closed)
        added = guard.add("revoke", ref=name, reason=reason)
        moved = guard.sweep()
        shut = sorted(guard.closed - before)
    result = {"decision": added["id"], "withdrawn": moved, "unusable_releases": shut}
    if guard.personal:
        result["notice"] = "이미 받은 자료의 회수는 보장할 수 없습니다. 노출 기록을 확인하세요."
    return result


def note_exposure(run, name, checked):
    with lock(run_dir(run)):
        guard = Guard(run)
        row = guard.row(name, "exposure")
        kept = {key: value for key, value in row.items() if key not in ("id", "at", "type")}
        added = guard.add("exposure", **(kept | {"checked": checked, "of": name}))
    return {"exposure": added["id"]}


def listing(run, source_id, version):
    """사람 번호와 나타나는 시각. 좌표는 보여 주지 않는다."""
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    return {"source": entry["id"], "version": entry["version"], "tracks": [
        {"track": name, "ms": span, "exempt": [row["id"] for row in
                                               guard.open.get((label(entry), name), ())]}
        for name, span in guard.tracks(entry).spans()]}


def recover(run):
    """끝까지 마치지 못한 전달과 닫지 못한 해제를 다른 명령보다 먼저 정리한다."""
    with lock(run_dir(run)):
        Guard(run).sweep()


def status(run):
    """원본마다 무엇이 남았는지와 해제의 현재 상태. 이름, 경로, 좌표는 내지 않는다."""
    with lock(run_dir(run)):
        guard = Guard(run)
        guard.sweep()
        return overview(guard)


def overview(guard):
    rows = []
    for entry in guard.entries.values():
        tracks = guard.tracks(entry, needed=False) if entry["video"] else None
        rows.append({
            "source": entry["id"], "version": entry["version"], "kind": entry["kind"],
            "scanned": bool(tracks) if entry["video"] else None,
            "orientation": orientation.decided(guard.turns, entry) if entry["video"] else None,
            "tracks": len(tracks.doc["tracks"]) if tracks else 0,
            "held_picture_ms": guard.held(entry, "picture"),
            "held_sound_ms": guard.held(entry, "sound"),
            "check_ms": [[a, b, why] for a, b, why, _ in tracks.doc["holds"]] if tracks else []})
    copies = guard.copies()
    packets = [{"id": row["id"], "packet": row["packet"], **{key: row[key] for key in WHO},
                "outputs": row["outputs"]} for row in guard.kinds["packet"]]
    releases = []
    for row in (row for row in guard.rows if row["type"] == "release"):
        copy = copies.get(row["id"])
        why = guard.standing(row) or (guard.loose(copy) if copy else None)
        releases.append({"release": row["id"], "product": row["product"], "role": row["role"],
                         "session": row["session"], "packet": copy["packet"] if copy else None,
                         "state": why[1] if why else "유효"})
    result = {"analysis": guard.study.version, "sources": rows, "packets": packets,
              "releases": releases,
              "exposures": [row["id"] for row in guard.rows if row["type"] == "exposure"]}
    if guard.personal:
        result.update(personal_status(guard, releases, copies))
    return result


def personal_status(guard, releases, copies):
    """승인과 배정, 전달 단계는 종료·철회 뒤에도 구별한다."""
    result = {"mode": "personal", "active": True, "slots": []}
    try:
        personal_consent(guard.run)
    except WorkshopError as error:
        result.update(active=False, reason=str(error))
    links = {row["allow"]: row for row in guard.rows if row["type"] == "packet"}
    grants = {row["allow"]: row["id"] for row in guard.rows if row["type"] == "grant"}
    for row in guard.rows:
        if row["type"] != "allow":
            continue
        link = links.get(row["id"], {})
        state = "bound" if link else "approved"
        if row["id"] in guard.lifted:
            state = "revoked"
        elif not result["active"]:
            state = "inactive"
        result["slots"].append({
            "slot": row["slot"], "approval": row["id"], "state": state,
            "role": row["role"], "model": row["model"], "outputs": row["outputs"],
            "packet": link.get("id"), "grant": grants.get(row["id"]),
            "session": link.get("session"), "dispatch": link.get("dispatch"),
            "preview": link.get("preview"), "digest": row["digest"]})
    placed = {row["delivery"]: row["id"] for row in guard.kinds["placed"]}
    checked = {}
    for item in releases:
        row = guard.row(item["release"], "release")
        grant = guard.row(row["grants"][0], "grant")
        delivery = copies.get(row["id"], {}).get("id")
        item.update(slot=guard.row(grant["allow"], "allow")["slot"], delivery=delivery,
                    placed=placed.get(delivery), reusable=False)
        if row["id"] in guard.closed or not result["active"]:
            continue
        try:
            present(guard.run, grant)
            guard.product_path(guard.row(row["product"], "product"))
            for part in row["scope"]:
                name = part["source"]
                if name not in checked:
                    checked[name] = False
                    source_path(guard.run, guard.entry(name), strict=True)
                    checked[name] = True
                if not checked[name]:
                    raise WorkshopError("원본이 등록한 판과 일치하는지 확인할 수 없습니다.")
            item["reusable"] = bool(item["placed"])
        except (WorkshopError, OSError):
            item["state"] = "원본, 결과물 또는 배정을 확인할 수 없습니다. 재사용과 재전달을 멈추세요."
    return result


def frozen_rows(guard):
    """동결본에 가림 판단에 필요한 구간만 둔다. 수신자, 전달과 노출 이력은 남기지 않는다."""
    rows = [row for row in guard.rows if row["type"] in DECISIONS]
    if guard.personal:
        rows += [{key: row[key] for key in ("id", "type", "scope")} for row in guard.kinds["allow"]]
    return rows


def received(guard, packet):
    """그 packet에 끝까지 놓였고, 내용이 그대로이며, 지금도 유효한 해제."""
    given = []
    for name, copy in guard.copies().items():
        release_row = guard.row(name, "release")
        if copy["packet"] == packet and not guard.loose(copy) and not guard.standing(release_row):
            given.append(release_row)
    return given


def packet_views(guard, packet):
    """그 packet에 지금 놓여 있는 원본 화면과 소리를 원본마다 해제별로 준다. Guard의 lens로 쓴다.

    구간만이 아니라 그때 드러낸 얼굴(open), 그린 원과 네모(veil), 지운 소리(mute)를 함께 준다. 가린
    사본만 받은 사람의 편집이 얼굴이나 소리를 되살리지 못하게 하기 위해서다.
    """
    views = defaultdict(list)
    for row in received(guard, packet):
        product = guard.row(row["product"], "product")
        if product["kind"] in VIEWS:
            for item, then in zip(product["scope"], product["facts"]["sources"], strict=True):
                views[item["source"]].append({
                    "release": row["id"], "sha256": item["sha256"], "picture": item["picture"],
                    "sound": item["sound"], "open": then["open"], "veil": then["veil"],
                    "mute": then["mute"]})
    return dict(views)
