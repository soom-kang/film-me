"""로컬에서 사람을 찾고, 가린 관찰본을 만들고, 사용자 검토본을 보여 준다.

원본을 디코드하는 곳은 이 기기의 Workshop뿐이다. 여기서 만든 파일은 private 안에 남고, 모델에게는
guard의 해제와 전달을 거친 사본만 간다.
"""

import json
import math
import os
import secrets
from collections import defaultdict
from fractions import Fraction
from types import SimpleNamespace

from . import orientation
from .bridge import (
    RAW, SEEN, Chain, compose_header, detect_header, outline_header, raw_input, record, stamps,
    tools, write_job,
)
from .cadence import runs, stagger
from .core import (
    CLEAN, RATE, WorkshopError, cache_dir, cache_key, confirm, digest, ffmpeg, issue, lock, nearest,
    only_user, parse_json, read_bytes, ready, run_dir, scratch, upcoming, write_json,
)
from .guard import (
    EDGE, FACE, FOLLOWED, FRONT, HEAD, HELD, TRACKING, Guard, Tracks, extent, frozen_rows, merge,
    overlap, pick_source, scope_item, span_of, subtract, track_file, turn_parts,
)
from .library import (
    PROXY, TAGS, TO_709, audio_chain, clip_audio, develop, hear, identity, label, load_book,
    origin, play, save_book, source_input, source_path, tone,
)

SCAN_SIDE, WATCH_SIDE, CHUNK, TICKS = 1920, 1280, 360, 90000
NATIVE = 16384
INTERVAL, FINE_INTERVAL, BRIDGE = 5, 3, 45
MARGIN = {"face": 1.25, "head": 1.15, "follow": 1.3, "lost": 1.5}
SMALL_FACE, CROWD, SPLIT_ROOM = 12, 8, 15
WORD_ROOM = 150


# 사람 찾기

def look(run, entry, side, turn, tiles, interval, span=None):
    """실제 PTS와 프레임마다 본 사람을 돌려준다. span은 [처음, 끝) PTS다."""
    video, still = entry["video"], entry["kind"] == "still"
    scale = min(1, side / max(video["width"], video["height"]))
    size = [max(2, 2 * round(video[key] * scale / 2)) for key in ("width", "height")]
    base = Fraction(1, 1000) if still else Fraction(video["time_base"])
    cut = "trim=end_frame=1,setpts=0," if still else ""
    if span:
        cut = f"trim=start_pts={span[0]}:end_pts={span[1]},"
    clock = f"{base.numerator}:{base.denominator}"
    graph = (f"[0:{video['stream']}]settb={base},{cut}split=2[a][b];"
             f"[a]scale={size[0]}:{size[1]},{develop(entry)},format={SEEN}[v];"
             "[b]scale=2:2,format=gray[t]")
    timing = ["-fps_mode", "passthrough", "-enc_time_base", clock, "-c:v", "rawvideo"]
    source = source_input(source_path(run, entry), entry, span[0] * base if span else Fraction(0))
    with scratch(run) as room:
        with Chain(room) as chain:
            job = write_job(room / "job", detect_header(size, turn, interval, BRIDGE, tiles))
            eye = chain.ffmpeg("-noautorotate", "-copyts", *source, "-filter_complex", graph,
                               "-map", "[v]", *timing, "-f", "rawvideo", "pipe:1",
                               "-map", "[t]", *timing, "-f", "framecrc", "pts.txt", read=True)
            seen = []
            for line in chain.vision("detect", job, eye).stdout:
                row = json.loads(line)
                if row["i"] != len(seen):
                    raise WorkshopError(f"{entry['id']}: 추적 결과의 프레임 순서가 어긋났습니다.")
                seen.append(row["seen"])
        pts = stamps(room / "pts.txt")
    if (len(pts) != len(seen) or chain.reports[0]["reads"] != len(pts)
            or any(b <= a for a, b in zip(pts, pts[1:]))):
        raise WorkshopError(f"{entry['id']}: 프레임의 PTS가 비었거나 거꾸로 가서 보류합니다.")
    return pts, seen, size


def certainty(person):
    """놓쳤거나 누구인지 가를 수 없으면 HELD다. HELD에는 어떤 예외도 적용하지 않는다."""
    if person["u"] or person["k"] == "lost":
        return HELD
    return {"head": HEAD, "follow": FOLLOWED}.get(person["k"], FRONT if person["f"] else FACE)


def trace(seen, clock, offset, width, aspect):
    """프레임마다 빈틈없는 자취, 사용자가 볼 구간, 작은 얼굴이 있는 프레임을 만든다."""
    points, small, notes = defaultdict(list), [], defaultdict(list)

    def shown(index):
        return [clock[index], clock[index + 1] if index + 1 < len(clock) else clock[index] + 1]

    for number, people in enumerate(seen):
        index = number + offset
        for person in people:
            points[person["id"]].append((index, person))
            if person["r"] * width < SMALL_FACE:
                small.append([index, index + 1])
            if person["k"] == "lost":
                notes["놓친 사람"].append(shown(index))
            elif person["u"]:
                notes["겹쳐서 분명하지 않은 사람"].append(shown(index))
        if len(people) >= CROWD:
            notes["여러 사람"].append(shown(index))
    starts, ends = defaultdict(list), defaultdict(list)
    for spots in points.values():
        starts[spots[0][0]].append(spots[0][1])
        ends[spots[-1][0]].append(spots[-1][1])

    def joined(person, others):
        """번호만 바뀐 채 바로 옆 프레임에서 이어지면 그쪽 원이 덮으므로 앞뒤를 넓히지 않는다."""
        return any(math.hypot(other["x"] - person["x"], (other["y"] - person["y"]) * aspect)
                   < 0.5 * min(other["r"], person["r"]) for other in others)

    tracks, final = [], offset + len(seen) - 1
    for spots in points.values():
        path = []
        for (index, now), after in zip(spots, [*spots[1:], None]):
            path.append([now["x"], now["y"], now["r"] * MARGIN[now["k"]], certainty(now)])
            if not after or after[0] == index + 1:
                continue
            gap, then = after[0] - index, after[1]
            wide = max(now["r"], then["r"]) * MARGIN["lost"]
            for step in range(1, gap):
                part = step / gap
                path.append([now["x"] + (then["x"] - now["x"]) * part,
                             now["y"] + (then["y"] - now["y"]) * part, wide, HELD])
            notes["놓친 사람"].append([clock[index], clock[after[0]]])
        (first, begin), (last, end) = spots[0], spots[-1]
        lead, tail = not joined(begin, ends[first - 1]), not joined(end, starts[last + 1])
        middle = (end["r"] < end["x"] < 1 - end["r"]
                  and end["r"] < end["y"] * aspect < aspect - end["r"])
        # 추적만 하다 끝났거나 놓친 채 끝난 자취는 화면 끝이어도 나갔다고 단정하지 않는다.
        vague = end["u"] or end["k"] in ("follow", "lost")
        if tail and (middle or vague) and last < final:
            notes["화면 안에서 놓친 사람" if middle else "화면 끝에서 놓친 사람"].append(
                [clock[last], clock[last] + 1000])
        # 원이 떨리지 않도록 가까운 프레임에서 가장 큰 반지름을 쓴다.
        radii = [spot[2] for spot in path]
        for n, spot in enumerate(path):
            spot[2] = max(radii[max(0, n - 3): n + 4])
        before, behind = first, last
        while lead and before > 0 and clock[first] - clock[before - 1] <= 300:
            before -= 1
        while tail and behind < len(clock) - 1 and clock[behind + 1] - clock[last] <= 400:
            behind += 1
        path = ([[*path[0][:2], path[0][2] * 1.2, EDGE] for _ in range(first - before)] + path
                + [[*path[-1][:2], path[-1][2] * 1.2, EDGE] for _ in range(behind - last)])
        tracks.append({"first": before, "path": [
            [round(x, 5), round(y, 5), round(r, 5), s] for x, y, r, s in path]})
    holds = [[a, b, why] for why, spans in notes.items() for a, b in merge(
        [[int(a), math.ceil(b)] for a, b in spans])]
    return tracks, holds, merge(small)


def enclose(one, two, aspect):
    """두 원을 모두 덮는 가장 작은 원. 보호를 줄이지 않고 근거도 더 불확실한 쪽을 남긴다."""
    gap, state = math.hypot(two[0] - one[0], (two[1] - one[1]) * aspect), max(one[3], two[3])
    # 반올림 때문에 다시 살필 때마다 원이 조금씩 자라지 않게 한다.
    if gap + two[2] <= one[2] + 0.0001:
        return [*one[:3], state]
    if gap + one[2] <= two[2]:
        return [*two[:3], state]
    radius = (gap + one[2] + two[2]) / 2
    part = (radius - one[2]) / gap
    return [round(one[0] + (two[0] - one[0]) * part, 5),
            round(one[1] + (two[1] - one[1]) * part, 5), round(radius, 5), state]


def twins(present, spot, aspect):
    """거의 같은 자리와 크기의 자취들. 가까운 것부터이며, 앞뒤로 넓힌 자리(EDGE)는 근거로 삼지 않는다."""
    near = []
    for k, (track, n) in enumerate(present):
        x, y, radius, state = track["path"][n]
        small, large = sorted((radius, spot[2]))
        gap = math.hypot(x - spot[0], (y - spot[1]) * aspect)
        if state != EDGE and gap < 0.4 * small and large < 1.6 * small:
            near.append((gap, k))
    return [k for _, k in sorted(near)]


def fold(doc, found, clock, aspect, known):
    """새로 찾은 자취를 거의 같은 자리의 자취에만 합친다. 나머지는 새 번호로 따로 가린다.

    한 자취는 한 프레임에서 한 사람만 받는다. 짝이 여럿이거나 둘이 한 자취에 겹치면 누구의 자리인지
    정하지 않고, 걸린 자취를 모두 HELD로 낮추면서 새 원까지 덮는다. HELD에는 어떤 예외도 닿지 않는다.
    known은 앞서 살핀 원본이라 다시 확인하게 한다는 뜻이다.
    """
    low = min((track["first"] for track in found), default=0)
    high = max((track["first"] + len(track["path"]) for track in found), default=0)
    present, holds = defaultdict(list), []
    for track in doc["tracks"]:
        for index in range(max(low, track["first"]),
                           min(high, track["first"] + len(track["path"]))):
            present[index].append((track, index - track["first"]))
    taken, owners, fresh, unclear = defaultdict(set), defaultdict(dict), [], []
    for number, track in enumerate(found):
        rest = []
        for index, spot in enumerate(track["path"], track["first"]):
            same = twins(present[index], spot, aspect)
            if same:
                if spot[3] == EDGE:
                    continue
                old, n = present[index][same[0]]
                if len(same) == 1 and same[0] not in taken[index]:
                    owners[old["id"]][index] = number
                else:
                    for one, k in (present[index][place] for place in same):
                        owners[one["id"]].pop(index, None)
                        if one["path"][k][3] < HELD:
                            one["path"][k][3] = HELD
                            unclear.append([index, index + 1])
                taken[index].update(same)
                old["path"][n] = enclose(old["path"][n], spot, aspect)
            elif rest and rest[-1]["first"] + len(rest[-1]["path"]) == index:
                rest[-1]["path"].append(spot)
            else:
                rest.append({"first": index, "path": [spot]})
        fresh += [part for part in rest if any(spot[3] != EDGE for spot in part["path"])]
    holds += [[int(clock[a]), math.ceil(clock[b - 1]) + 1, "겹쳐서 분명하지 않은 사람"]
              for a, b in merge(unclear)]
    holds += divide(doc, owners, clock)
    for part in fresh:
        last = part["first"] + len(part["path"]) - 1
        doc["tracks"].append({"id": new_number(doc), **part})
        holds.append([int(clock[part["first"]]), math.ceil(clock[last]) + 1,
                      "다시 살펴 새로 찾은 사람"])
    return holds if known else []


def new_number(doc):
    """한 번도 쓰지 않은 사람 번호. 나누어 없앤 번호를 다시 쓰면 옛 예외가 새 사람에게 붙는다."""
    used = [int(track["id"][1:]) for track in doc["tracks"]]
    doc["count"] = max([doc.get("count", 0), *used]) + 1
    return f"T{doc['count']:04d}"


def divide(doc, owners, clock):
    """앞선 번호 안에서 주인이 바뀐 자취를 나눈다. 앞뒤 모두 새 번호를 받아 예외를 물려받지 않는다.

    예외가 어느 쪽 사람의 것이었는지 알 수 없기 때문이다. 주인을 모르는 사이는 HELD로 낮춘다. 앞서
    나눈 자리(cut)에서 몇 프레임 안에 다시 갈리면 같은 경계로 보고, 더 나누지 않은 채 그 사이를 낮추고
    번호만 새로 준다. 이미 모두 낮춘 자리면 그대로 둔다. 그래서 같은 곳을 거듭 살펴도 번호와 보류가
    끝없이 새로 생기지 않는다.
    """
    tracks, holds = [], []
    doc["count"] = max([doc.get("count", 0), *(int(track["id"][1:]) for track in doc["tracks"])])
    for track in doc["tracks"]:
        path, start = track["path"], track["first"]
        stop, cut = start + len(path), track.get("cut", [False, False])
        marks, edges, renew = sorted(owners[track["id"]].items()), [], False
        for (a, one), (b, two) in zip(marks, marks[1:]):
            if one == two:
                continue
            if cut[0] and b - start <= SPLIT_ROOM:
                between = path[:b - start]
            elif cut[1] and stop - a - 1 <= SPLIT_ROOM:
                between = path[a + 1 - start:]
            else:
                between = path[a + 1 - start:b - start]
                edges.append(b)
            if edges[-1:] == [b] or any(spot[3] < HELD for spot in between):
                renew = True
                holds.append([int(clock[a]), math.ceil(clock[b]) + 1000, "같은 사람인지 다시 확인"])
            for spot in between:
                spot[3] = max(spot[3], HELD)
        if not renew:
            tracks.append(track)
            continue
        bounds = [start, *edges, stop]
        for begin, end in zip(bounds, bounds[1:]):
            doc["count"] += 1
            tracks.append({"id": f"T{doc['count']:04d}", "first": begin,
                           "path": path[begin - start:end - start],
                           "cut": [begin != start or cut[0], end != stop or cut[1]]})
    doc["tracks"] = tracks
    return holds


def tell(doc, since, seen, changed):
    """새로 생긴 보류를 적는다. seen은 같은 이유로 이미 알린 구간을 빼고, changed는 모두 적는다.

    사용자가 확인을 마친 곳이 다시 살필 때마다 같은 이유로 보류되지 않게 한다. 사람이 새로 나왔거나
    번호가 갈린 곳은 changed로 와서 반드시 다시 확인한다.
    """
    for begin, end, why in seen:
        told = [[a, b] for a, b, reason, _ in doc["holds"] if reason == why]
        doc["holds"] += [[a, b, why, since] for a, b in subtract([[begin, end]], told)]
    doc["holds"] += [[*hold, since] for hold in changed]


def frame_clock(entry, pts):
    if entry["kind"] == "still":
        return [0]
    base, zero = Fraction(entry["video"]["time_base"]), origin(entry)
    return [float((value * base - zero) * 1000) for value in pts]


def examine(run, entry, turns, doc=None):
    """원본 하나를 처음부터 끝까지 살핀다. 앞선 기록이 있으면 보호를 합치고 번호를 지킨다.

    turns는 발행한 방향이다. 첫 구간의 방향으로 전체를 본 뒤, 방향이 다른 구간은 그 방향으로 한 번
    더 본다.
    """
    print(f"{entry['id']}: 사람을 찾고 있습니다.", flush=True)
    turn = orientation.turn_at(turns, entry, entry["video"].get("first_pts"))[0]
    pts, seen, size = look(run, entry, SCAN_SIDE, turn, False, INTERVAL)
    clock, since = frame_clock(entry, pts), upcoming(run)
    aspect = entry["video"]["height"] / entry["video"]["width"]
    tracks, holds, small = trace(seen, clock, 0, size[0], aspect)
    known, real = bool(doc), None if entry["kind"] == "still" else pts
    if known and doc["pts"] != real:
        raise WorkshopError(f"{entry['id']}: 디코드한 프레임이 앞선 기록과 다릅니다.")
    if not doc or doc.get("tracking") != TRACKING:
        # 구판에서 서로 다른 사람을 한 번호로 합쳤을 수 있다. 새 탐지에는 옛 번호와 예외를 넘기지 않는다.
        prior = doc or {}
        count = max([prior.get("count", 0), *(int(t["id"][1:]) for t in prior.get("tracks", []))])
        doc = {"source": label(entry), "sha256": entry["sha256"], "tracking": TRACKING,
               "tracks": [], "count": count, "holds": list(prior.get("holds", [])),
               "pts": real, "fine": []}
        if known:
            doc["holds"].append([*extent(entry, "picture"), "추적 방식 변경", since])
    tell(doc, since, holds, fold(doc, tracks, clock, aspect, known))
    other = [[a, b] for a, b, way in orientation.headings(turns, entry, real, 0, len(clock))
             if way != turn]
    if other:
        refine(run, entry, turns, doc, other, known, fine=False)
    if max(entry["video"]["width"], entry["video"]["height"]) <= SCAN_SIDE:
        doc["fine"] = [[0, len(clock)]]
    if small:
        refine(run, entry, turns, doc, small, known)
    return doc


def refine(run, entry, turns, doc, spans, known=True, fine=True):
    """고른 구간을 그때의 방향으로 다시 찾는다. 앞뒤 15프레임을 함께 본다.

    fine이면 축소하지 않은 원본 해상도와 겹친 조각으로 본다. 사람을 이미 찾았는지와 관계없다.
    """
    clock, since = frame_clock(entry, doc["pts"]), upcoming(run)
    aspect = entry["video"]["height"] / entry["video"]["width"]
    side, interval = (NATIVE, FINE_INTERVAL) if fine else (SCAN_SIDE, INTERVAL)
    wide = merge([[max(0, a - 15), min(len(clock), b + 15)] for a, b in spans])
    for first, last, turn in [part for a, b in wide
                              for part in orientation.headings(turns, entry, doc["pts"], a, b)]:
        span = None if entry["kind"] == "still" else (doc["pts"][first], doc["pts"][last - 1] + 1)
        pts, seen, size = look(run, entry, side, turn, fine, interval, span)
        if span and pts != doc["pts"][first:last]:
            raise WorkshopError(f"{entry['id']}: 정밀 추적의 프레임이 앞선 기록과 다릅니다.")
        tracks, holds, small = trace(seen, clock, first, size[0], aspect)
        if fine:
            doc["fine"] = merge([*doc["fine"], [first, last]])
        holds += [[int(clock[a]), math.ceil(clock[b - 1]) + 1, "작은 얼굴"] for a, b in small]
        tell(doc, since, holds, fold(doc, tracks, clock, aspect, known))


def reface(run, entry, before, after, doc):
    """방향이 달라진 구간을 모두 새 방향으로 다시 찾아 앞선 보호에 합친다."""
    parts = orientation.turned(before, after, entry, doc["pts"])
    if parts:
        print(f"{entry['id']}: 방향이 바뀐 구간에서 사람을 다시 찾습니다.", flush=True)
        spans = [[a, b] for a, b, _ in parts]
        refine(run, entry, after, doc, spans, fine=False)
        if max(entry["video"]["width"], entry["video"]["height"]) > SCAN_SIDE:
            doc["fine"] = subtract(doc["fine"], spans)
    return bool(parts)


def inspect(run, source_id, version, begin, end):
    """사용자가 고른 구간을 원본 해상도로 다시 찾는다. 아무도 찾지 못한 구간에도 쓴다."""
    with lock(run_dir(run)):
        guard = Guard(run)
        entry = pick_source(guard, source_id, version)
        begin, end = span_of(entry, begin, end, ("picture",))
        source_path(run, entry, strict=True)
        tracks = guard.tracks(entry, needed=False)
        if not tracks:
            past = guard.study.read(track_file(entry))
            tracks = Tracks(entry, examine(run, entry, guard.turns, past))
        doc, frames = tracks.doc, tracks.between(begin, end)
        if not frames:
            raise WorkshopError(f"{entry['id']}: 이 구간에는 프레임이 없습니다.")
        refine(run, entry, guard.turns, doc, [[frames.start, frames.stop]])
        issue(run, {track_file(entry): doc})
        guard = Guard(run)
        moved = guard.sweep()
    return {"inspected": entry["id"], "ms": [begin, end], "analysis": guard.study.version,
            "withdrawn": moved, "next": "사용자가 guard review --full로 확인하고 guard clear로 풉니다."}


def scan(run, source_id=None, version=None, again=False, speech=True):
    """등록한 원본에서 사람을 찾고 전사를 준비한다. 결과는 로컬에만 있고 모두 보류로 시작한다."""
    done, moved = [], []
    with lock(run_dir(run)):
        guard = Guard(run)
        chosen = ([pick_source(guard, source_id, version)] if source_id
                  else list(guard.entries.values()))
        moved.extend(guard.sweep())
        for entry in chosen:
            source_path(run, entry, strict=True)
            past = guard.study.read(track_file(entry)) if entry["video"] else None
            if entry["video"] and (again or not past or past.get("tracking") != TRACKING):
                issue(run, {track_file(entry): examine(run, entry, guard.turns, past)})
                guard = Guard(run)
                # 새 보류를 반영한 직후에 거둔다. 전사 또는 다음 원본 읽기가 실패해도 사본을 남기지 않는다.
                moved.extend(guard.sweep())
            if speech and entry["audio"]:
                hear(run, entry)
            done.append(entry["id"])
    return {"scanned": done, "analysis": guard.study.version, "withdrawn": moved,
            "next": ("사용자가 personal approve로 목록을 승인하고 남은 보류는 따로 확인하세요."
                     if guard.personal else "사용자가 guard review로 확인해야 쓸 수 있습니다.")}


def sharpen(run, guard, wanted):
    """편집에 쓴 구간을 원본 해상도로 다시 추적한다. 바뀐 것이 있으면 True다."""
    changes = {}
    for entry, first, last in wanted:
        doc = changes.get(track_file(entry)) or guard.study.read(track_file(entry))
        left = subtract([[first, last]], doc["fine"])
        if left:
            print(f"{entry['id']}: 채택한 구간을 원본 해상도로 다시 추적합니다.", flush=True)
            refine(run, entry, guard.turns, doc, left)
            changes[track_file(entry)] = doc
    if changes:
        issue(run, changes)
    return bool(changes)


# 가린 화면 만들기

def paint(guard, entry, index, canvas, read, faces=True, crop=None, fit="contain", zoom=None,
          skin=None):
    """원본 프레임 하나를 출력 화면에 놓는 변환 기록."""
    tracks = guard.tracks(entry)
    pts = 0 if tracks.still else tracks.pts[index]
    turn = orientation.turn_at(guard.turns, entry, None if tracks.still else pts)
    shape = orientation.layout(orientation.upright(entry["video"], turn[0]), turn[1], crop, fit,
                               canvas, zoom)
    circles, boxes, _ = guard.veils(entry, index, faces)
    return record(read, turn, ([[round(v, 5) for v in spot] for spot in circles], boxes), shape,
                  pts, skin)


def empty(canvas):
    return record(False, (0, 0), ([], []), {"cover": 1, "crop": [0, 0, 1, 1],
                                            "place": [0, 0, *canvas]}, blank=True)


def decode(chain, name, run, entry, tracks, used, pixels):
    """고른 원본 프레임만 순서대로 내보내고, 실제로 나온 PTS를 `name.pts`에 따로 적는다."""
    video = entry["video"]
    base = Fraction(1, 1000) if tracks.still else Fraction(video["time_base"])
    if tracks.still:
        begin, cut = Fraction(0), "trim=end_frame=1,setpts=0"
    else:
        first, last = tracks.pts[used[0]], tracks.pts[used[-1]]
        terms = [f"eq(pts,{a})" if a == b else f"between(pts,{a},{b})"
                 for a, b in runs(tracks.pts, used)]
        # 긴 60→25 fps 선택식에서도 파서가 왼쪽으로 수백 단계 내려가지 않게 한다.
        # 항은 모두 0 또는 1이다. 합의 순서만 바꾸며 실제 출력 PTS 대조는 그대로 둔다.
        if "sha256" in entry and "revision" in entry:
            while len(terms) > 16:
                terms = ["(" + "+".join(terms[i:i + 16]) + ")" for i in range(0, len(terms), 16)]
        chosen = "+".join(terms)
        begin, cut = first * base, (f"trim=start_pts={first}:end_pts={last + 1},"
                                    f"select='{chosen}'")
    graph = (f"[0:{video['stream']}]settb={base},{cut},split=2[a][b];"
             f"[a]{develop(entry)},format={pixels}[v];[b]scale=2:2,format=gray[t]")
    timing = ["-fps_mode", "passthrough", "-enc_time_base", f"{base.numerator}:{base.denominator}",
              "-c:v", "rawvideo"]
    return chain.ffmpeg(
        "-noautorotate", "-copyts", *source_input(source_path(run, entry), entry, begin),
        "-filter_complex", graph, "-map", "[v]", *timing, "-f", "rawvideo", "pipe:1",
        "-map", "[t]", *timing, "-f", "framecrc", f"{name}.pts", read=True)


def moments(tracks, used):
    return [0 if tracks.still else tracks.pts[index] for index in used]


def feed(chain, room, name, run, entry, tracks, indices, rows, canvas, keep_alpha=False):
    """고른 원본 프레임만 디코드해 FilmVision에 넘긴다. PTS가 어긋나면 Chain이 결과를 버린다.

    줄마다 고른 프레임의 실제 PTS와 새로 읽을지를 함께 묶는다. 반복한 줄은 앞서 읽은 프레임을, 빈 줄은
    아무 프레임도 가리키지 않는다. 다른 프레임의 가림이 붙은 줄이 하나라도 있으면 시작하지 않는다.
    """
    video, used = entry["video"], []
    for index, row in zip(indices, rows, strict=True):
        moment = None if index is None else 0 if tracks.still else tracks.pts[index]
        fresh = index is not None and used[-1:] != [index]
        if [row["blank"], row["pts"], row["read"]] != [index is None, moment, fresh]:
            raise WorkshopError(f"{entry['id']}: 화면 한 줄의 원본 시각이 고른 프레임과 다릅니다.")
        if fresh:
            used.append(index)
    if any(b <= a for a, b in zip(used, used[1:])):
        raise WorkshopError(f"{entry['id']}: 고른 프레임이 차례로 이어지지 않습니다.")
    source = decode(chain, name, run, entry, tracks, used, RAW) if used else None
    header = compose_header((video["width"], video["height"]), canvas, len(rows), len(used),
                            video["alpha"], keep_alpha)
    return chain.vision("compose", write_job(room / f"{name}.job", header, rows), source,
                        len(rows), name, moments(tracks, used))


def outline(run, guard, entry, spots):
    """허락받은 사람의 얼굴 윤곽을 원본 해상도에서 찾는다. 분명하지 않은 프레임은 빠진다.

    좌표가 든 결과는 private 캐시와 동결본에만 남는다.
    """
    if not spots:
        return {}
    tracks, used, video = guard.tracks(entry), sorted(spots), entry["video"]
    pts = moments(tracks, used)
    rows = [{"pts": moment, "circle": [round(value, 5) for value in spots[index]],
             "turn": orientation.turn_at(guard.turns, entry, None if tracks.still else moment)[0]}
            for index, moment in zip(used, pts)]
    key = cache_key(run, "outline", identity(entry), digest(json.dumps(rows).encode()), tools())
    target = cache_dir(run, "outlines") / f"{key}.json"
    if not ready(target):
        print(f"{entry['id']}: 피부 보정에 쓸 윤곽을 찾습니다.", flush=True)
        with scratch(run) as room:
            with Chain(room) as chain:
                eye = decode(chain, "a", run, entry, tracks, used, SEEN)
                job = write_job(room / "job",
                                outline_header((video["width"], video["height"]), len(rows)), rows)
                found = [json.loads(line) for line in
                         chain.vision("outline", job, eye, len(rows), "a", pts).stdout]
            if [row["pts"] for row in found] != pts:
                raise WorkshopError(f"{entry['id']}: 윤곽의 프레임이 고른 프레임과 다릅니다.")
            source_path(run, entry)
            write_json(room / "shapes.json", {"shapes": [row.get("shape") for row in found]},
                       mode=0o400)
            os.replace(room / "shapes.json", target)
    shapes = parse_json(read_bytes(target, "윤곽"), "윤곽")["shapes"]
    return {index: shape for index, shape in zip(used, shapes, strict=True) if shape}


def watch_size(guard, entry, index, side=WATCH_SIDE):
    tracks = guard.tracks(entry)
    pts = None if tracks.still else tracks.pts[index]
    size = orientation.upright(entry["video"], orientation.turn_at(guard.turns, entry, pts)[0])
    scale = min(1, side / max(size))
    return tuple(max(2, 2 * round(value * scale / 2)) for value in size)


def piece(run, guard, entry, frames, ticks, picture, faces, canvas):
    """관찰본의 한 조각. 각 프레임은 원본의 실제 간격을 지키고 보류한 프레임은 검게 비운다."""
    tracks, rows, indices = guard.tracks(entry), [], []
    for index in frames:
        moment = tracks.ms(index)
        seen = any(a <= moment < b for a, b in picture)
        indices.append(index if seen else None)
        rows.append(paint(guard, entry, index, canvas, True, faces) if seen else empty(canvas))
    local = [tick - ticks[0] for tick in ticks]
    settings = [*PROXY["video"], "-g", "60", "-x264-params", "stitchable=1"]
    key = cache_key(run, "piece", identity(entry), digest(json.dumps(rows).encode()), indices,
                    local, canvas, settings, tools())
    target = cache_dir(run, "pieces") / f"{key}.mp4"
    if not ready(target):
        with scratch(run) as room:
            with Chain(room) as chain:
                shown = feed(chain, room, "a", run, entry, tracks, indices, rows, canvas)
                chain.ffmpeg(*raw_input(canvas, 30, shown.stdout.fileno()), "-filter_complex",
                             f"[0:v]{TO_709},format=yuv420p,{TAGS},settb=1/{TICKS},"
                             f"setpts='{stagger(local)}'[v]", "-map", "[v]", "-frames:v",
                             len(rows), *settings, *CLEAN, "-an", "out.mp4", feeds=[shown],
                             frames=len(rows))
            source_path(run, entry)
            os.replace(room / "out.mp4", target)
    return target


def film(run, guard, entry, begin, end, picture, voice, faces, target, side=WATCH_SIDE):
    """[begin, end) ms의 관찰본. 화면과 소리의 원본 시각 차이를 그대로 둔다."""
    start, pieces, ticks = origin(entry) + Fraction(begin, 1000), [], []
    frames = list(guard.tracks(entry).between(begin, end)) if picture else []
    if frames:
        tracks, base = guard.tracks(entry), Fraction(entry["video"]["time_base"])
        canvas = watch_size(guard, entry, frames[0], side)
        ticks = [nearest((tracks.pts[index] * base - start) * TICKS) for index in frames]
        for at in range(0, len(frames), CHUNK):
            part = slice(at, at + CHUNK)
            pieces.append((ticks[at], piece(run, guard, entry, frames[part], ticks[part], picture,
                                            faces, canvas)))
            print(f"관찰본 {min(at + CHUNK, len(frames))}/{len(frames)} 프레임", flush=True)
    inputs, maps = [], []
    order = cache_dir(run, "pieces") / f"list-{secrets.token_hex(8)}.txt"
    try:
        if pieces:
            starts = [nearest(Fraction(tick * 10**6, TICKS)) for tick, _ in pieces]
            lines = []
            for number, (_, path) in enumerate(pieces):
                lines.append(f"file '{path.name}'")
                if number + 1 < len(pieces):
                    size = starts[number + 1] - starts[number]
                    lines.append(f"duration {size // 10**6}.{size % 10**6:06d}")
            order.write_text("\n".join(lines) + "\n", encoding="ascii")
            inputs += ["-itsoffset", f"{max(0, ticks[0]) / TICKS:.6f}", "-protocol_whitelist",
                       "file", "-f", "concat", "-i", order]
            maps += ["-map", "0:v:0", "-c:v", "copy", "-video_track_timescale", TICKS]
        if voice:
            count = nearest(Fraction(end - begin, 1000) * RATE)
            silent = merge([*subtract([[begin, end]], voice),
                            *overlap(guard.mutes(entry), [[begin, end]])])
            clip = SimpleNamespace(
                entry=entry, begin=start, end=origin(entry) + Fraction(end, 1000), s0=0, s1=count,
                mild=False, gain=0, fade_in=0, fade_out=0,
                mutes=[(Fraction(a - begin, 1000), Fraction(b - begin, 1000)) for a, b in silent])
            sound = clip_audio(run, source_path(run, entry), clip)
            inputs += ["-f", "f32le", "-ar", RATE, "-ac", 2, "-i", sound]
            maps += ["-map", f"{1 if pieces else 0}:a:0", *PROXY["audio"]]
        if not maps:
            raise WorkshopError("이 구간에는 보여 줄 화면도 소리도 없습니다.")
        ffmpeg(*inputs, *maps, *CLEAN, target)
    finally:
        order.unlink(missing_ok=True)


def photo(run, guard, entry, faces, target, side=WATCH_SIDE):
    canvas = watch_size(guard, entry, 0, side)
    rows = [paint(guard, entry, 0, canvas, True, faces)]
    with scratch(run) as room:
        with Chain(room) as chain:
            shown = feed(chain, room, "a", run, entry, guard.tracks(entry), [0], rows, canvas)
            chain.ffmpeg(*raw_input(canvas, 30, shown.stdout.fileno()), "-vf",
                         "scale=out_range=pc,format=yuvj420p", "-frames:v", 1, "-c:v", "mjpeg",
                         "-q:v", 3, "-map_metadata", -1, "-fflags", "+bitexact", "-flags:v",
                         "+bitexact", "-f", "mjpeg", "out.jpg", feeds=[shown], frames=1)
        os.replace(room / "out.jpg", target)


def decisions(guard):
    rows = frozen_rows(guard)
    return digest(json.dumps([TRACKING, rows], ensure_ascii=False, sort_keys=True).encode())


def scope_for(guard, slot, entry, kind, faces=False):
    """역할별로 다른 구간을 허락한 경우에도 해당 수신자의 허락만으로 사본을 만든다."""
    bond = guard.bond(slot)
    grant = next(row for row in guard.kinds["grant"] if row["allow"] == bond["allow"])
    if kind not in grant["kinds"] or (faces and not grant["faces"]):
        raise WorkshopError("슬롯이 허용한 결과물 종류와 얼굴 설정을 확인하세요.")
    for part in grant["scope"]:
        if part["source"] == label(entry) and part["sha256"] == entry["sha256"]:
            return part
    raise WorkshopError("이 슬롯에 허락한 원본 판이 아닙니다.")


def observe(run, kind, source_id, version, begin=None, end=None, faces=False, sound=True, *, slot=None):
    """프록시나 구간 보기를 가린 상태로 만들고 결과물로 등록한다. 전달은 따로 해제해야 한다."""
    with lock(run_dir(run)):
        guard = Guard(run)
        entry = pick_source(guard, source_id, version)
        still = entry["kind"] == "still"
        begin, end = (0, 1) if still else span_of(entry, begin, end, ("picture", "sound"))
        source_path(run, entry, strict=True)
        picture = guard.allowed(entry, "picture", begin, end)
        voice = guard.allowed(entry, "sound", begin, end) if sound else []
        if slot is not None:
            limits = scope_for(guard, slot, entry, "still" if still else kind, faces)
            picture = overlap(picture, limits["picture"])
            voice = overlap(voice, limits["sound"])
        if not picture and not voice:
            if guard.personal:
                raise WorkshopError("보여 줄 수 있는 구간이 없습니다. 승인 목록과 guard status의 보류를 확인하세요.")
            raise WorkshopError(f"{entry['id']}: 아직 보여 줄 수 있는 구간이 없습니다. "
                                "사용자가 guard review와 guard clear로 먼저 확인해야 합니다.")
        # 요청 옵션이 같아도 화면이 보류되면 소리만 담아야 한다. 등록할 범위 자체를 캐시에 묶는다.
        exposed = guard.face_spans(entry, picture) if faces and picture else []
        scope = [scope_item(entry, picture, voice, exposed)]
        key = cache_key(run, "watch", identity(entry), decisions(guard), guard.study.version, begin,
                        end, bool(faces), bool(sound), scope, tools())
        target = cache_dir(run, "watch") / f"{entry['id']}-{key}{'.jpg' if still else '.mp4'}"
        if not ready(target):
            with scratch(run) as room:
                made = room / f"made{target.suffix}"
                if still:
                    photo(run, guard, entry, faces, made)
                else:
                    film(run, guard, entry, begin, end, picture, voice, faces, made)
                made.chmod(0o400)
                os.replace(made, target)
        product = guard.register("still" if still else kind, target, scope)
        if kind == "proxy":
            book = load_book(run)
            for row in book["sources"]:
                if label(row) == label(entry):
                    row["proxy"] = {"product": product["id"], "offset_ms": begin}
            save_book(run, book)
    whole = {name: span for name in ("picture", "sound") if (span := extent(entry, name))}
    return {"product": product["id"], "source": entry["id"], "version": entry["version"],
            "offset_ms": begin, "faces": bool(faces),
            "held_picture_ms": subtract(overlap([[begin, end]], [whole["picture"]]), picture)
            if "picture" in whole else [],
            "held_sound_ms": subtract(overlap([[begin, end]], [whole["sound"]]), voice)
            if "sound" in whole and sound else []}


def transcript(run, source_id, version, *, slot=None):
    """지울 말과 보류 구간의 단어를 뺀 전사. 가리기 전 전사는 private에만 남는다."""
    with lock(run_dir(run)):
        guard = Guard(run)
        entry = pick_source(guard, source_id, version)
        if not entry["audio"]:
            raise WorkshopError(f"{entry['id']}: 소리 스트림이 없는 원본은 전사할 수 없습니다.")
        whole = extent(entry, "sound")
        voice = guard.allowed(entry, "sound", *whole)
        if slot is not None:
            voice = overlap(voice, scope_for(guard, slot, entry, "transcript")["sound"])
        if not voice:
            raise WorkshopError(f"{entry['id']}: 소리가 모두 보류 상태입니다. 사용자의 확인이 필요합니다.")
        closed = [[a - WORD_ROOM, b + WORD_ROOM]
                  for a, b in [*guard.mutes(entry), *subtract([whole], voice)]]
        raw = parse_json(read_bytes(hear(run, entry), "전사"), "전사")
        lines = [line for part in raw["segments"] if (line := redact(part, closed))]
        body = {"source": entry["id"], "version": entry["version"], "offset_ms": 0,
                "time": "단어와 문장의 시각은 이미 원본 ms입니다.", "segments": lines}
        key = cache_key(run, "script", identity(entry), body)
        target = cache_dir(run, "scripts") / f"{entry['id']}-{key}.json"
        if not ready(target):
            write_json(target, body, new=True, mode=0o400)
        product = guard.register("transcript", target, [scope_item(entry, [], voice)])
    return {"product": product["id"], "source": entry["id"], "version": entry["version"]}


def redact(part, closed):
    def hidden(item):
        return bool(overlap([[item["in_ms"], max(item["out_ms"], item["in_ms"] + 1)]], closed))

    kept = [word for word in part["words"] if not hidden(word)]
    if len(kept) == len(part["words"]) and not (hidden(part) and not kept):
        return part
    if not kept:
        return None
    return {"text": " ".join(word["text"] for word in kept), "in_ms": kept[0]["in_ms"],
            "out_ms": kept[-1]["out_ms"], "words": kept}


# 사용자 로컬 검토

def stamp(milliseconds):
    value = max(0, round(milliseconds / 10))
    return f"{value // 360000}:{value // 6000 % 60:02d}:{value // 100 % 60:02d}.{value % 100:02d}"


def ring(x, y, radius):
    """ASS 도형으로 그린 원. 네 곡선으로 잇는다."""
    k, r = 0.5523 * radius, radius
    corners = [(x + r, y + k, x + k, y + r, x, y + r), (x - k, y + r, x - r, y + k, x - r, y),
               (x - r, y - k, x - k, y - r, x, y - r), (x + k, y - r, x + r, y - k, x + r, y)]
    curves = " ".join("b " + " ".join(str(round(v)) for v in corner) for corner in corners)
    return f"m {round(x + r)} {round(y)} {curves}"


def marks(guard, entry, begin, end, canvas, turn):
    """사람 번호, 확인할 이유, 좌표 눈금을 검토 화면에 얹는 자막."""
    tracks, (width, height), events = guard.tracks(entry), canvas, []
    wide = entry["video"]["width"] / orientation.upright(entry["video"], turn)[0] * width
    length = len(tracks.pts or [0])

    def say(a, b, text):
        events.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},M,,0,0,0,,{text}")

    for tick in range(1, 10):
        say(0, end - begin, f"{{\\an8\\pos({round(width * tick / 10)},2)\\fs14}}.{tick}")
        say(0, end - begin, f"{{\\an4\\pos(2,{round(height * tick / 10)})\\fs14}}.{tick}")
    for moment in range(begin, end, 200):
        index, at = min(tracks.index_at(moment), length - 1), moment - begin
        opened = {item[0] for item in guard.veils(entry, index, True)[2]}
        for name, x, y, radius, state in tracks.at(index):
            u, v = orientation.to_upright(x, y, turn)
            u, v, r = u * width, v * height, radius * wide
            color = "00FF00" if name in opened else "0000FF" if state == HELD else "00FFFF"
            say(at, at + 200, f"{{\\an7\\pos(0,0)\\bord2\\shad0\\1a&HFF&\\3c&H{color}&\\p1}}"
                              f"{ring(u, v, r)}{{\\p0}}")
            say(at, at + 200, f"{{\\an2\\pos({round(u)},{round(max(20, v - r))})\\fs22"
                              f"\\c&H{color}&}}{name}")
        if (moment - begin) % 1000 < 200:
            say(at, at + 1000, f"{{\\an3\\fs22}}{entry['id']} {moment}ms")
    for a, b, why, _ in tracks.doc["holds"]:
        if a < end and b > begin:
            say(max(a, begin) - begin, min(b, end) - begin, f"{{\\an1\\fs26\\c&H00A5FF&}}확인 {why}")
    return "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}", "",
        "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, "
        "BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
        "Style: M,Apple SD Gothic Neo,22,&H00FFFFFF,&H00202020,&H80000000,-1,1,2,0,2,16,16,16", "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *events, ""])


def open_view(run, guard, entry, begin, end, target, side=WATCH_SIDE):
    """가리지 않은 원본에 사람 번호를 얹은 로컬 검토본. 등록하지 않으므로 해제할 수 없다.

    부른 쪽이 방향이 하나인 구간만 넘긴다. 그래야 눈금에서 읽은 좌표를 그대로 되돌릴 수 있다.
    """
    video, audio, still = entry["video"], entry["audio"], entry["kind"] == "still"
    start, stop = (origin(entry) + Fraction(value, 1000) for value in (begin, end))
    graph, maps = [], []
    with scratch(run) as room:
        if video:
            tracks = guard.tracks(entry)
            index = min(tracks.index_at(begin), len(tracks.pts or [0]) - 1)
            turn = orientation.turn_at(guard.turns, entry, None if still else tracks.pts[index])[0]
            canvas = watch_size(guard, entry, index, side)
            sized = (f"scale={canvas[0]}:{canvas[1]}:out_color_matrix=bt709:out_range=tv,setsar=1,"
                     "format=yuv420p")
            flip = {0: "", 90: "transpose=clock,", 180: "hflip,vflip,", 270: "transpose=cclock,"}
            (room / "marks.ass").write_text(marks(guard, entry, 0 if still else begin,
                                                  5000 if still else end, canvas, turn),
                                            encoding="utf-8")
            if still:
                head = "loop=loop=50:size=1,settb=1/10,setpts=N,fps=10,trim=end_frame=50"
            else:
                base = Fraction(video["time_base"])
                head = (f"settb={base},trim=start_pts={math.ceil(start / base)}:"
                        f"end_pts={math.ceil(stop / base)},settb=1/{TICKS},"
                        f"setpts=PTS{-nearest(start * TICKS):+d}")
            graph.append(f"[0:{video['stream']}]{head},{tone(entry)}{flip[turn]}{sized},"
                         "ass=filename=marks.ass[v]")
            maps += ["-map", "[v]", *PROXY["video"]]
        if audio and overlap([extent(entry, "sound")], [[begin, end]]):
            graph.append(f"[0:{audio['stream']}]{audio_chain(start, stop)}[a]")
            maps += ["-map", "[a]", *PROXY["audio"]]
        ffmpeg("-noautorotate", "-copyts", *source_input(source_path(run, entry), entry, start),
               "-filter_complex", ";".join(graph), *maps, *CLEAN, "out.mp4", cwd=room)
        os.replace(room / "out.mp4", target)


def review(run, source_id, version, begin=None, end=None, veiled=False, full=False):
    """사용자가 로컬에서 사람 번호와 가림을 확인한다. 모델 세션에서는 열리지 않는다.

    방향이 바뀌는 원본은 구간마다 따로 재생한다. full이면 줄이지 않은 원본 크기로 본다.
    """
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    still = entry["kind"] == "still"
    begin, end = (0, 1) if still else span_of(entry, begin, end, ("picture", "sound"))
    if entry["video"]:
        guard.tracks(entry)
    confirm("가린 화면을 재생합니다." if veiled else
            "가리지 않은 원본을 이 기기에서만 재생합니다. 화면을 다른 곳에 공유하지 마세요.", entry["id"])
    parts, side = turn_parts(guard, entry, begin, end), NATIVE if full else WATCH_SIDE
    for number, (low, high) in enumerate(parts, 1):
        if len(parts) > 1:
            print(f"방향이 다른 구간 {number}/{len(parts)}. {low}~{high}ms")
        with lock(run_dir(run)):
            source_path(run, entry, strict=True)
            key = cache_key(run, "review", identity(entry), decisions(guard), guard.study.version,
                            low, high, veiled, side, tools())
            target = cache_dir(run, "review") / f"{key}{'.jpg' if veiled and still else '.mp4'}"
            if not ready(target):
                if not veiled:
                    open_view(run, guard, entry, low, high, target, side)
                else:
                    veiled_view(run, guard, entry, low, high, target, side)
        play(target)
        print(f"원본 ms = 화면 ms + ({low}).")
    print("확인한 뒤 guard exempt, circle, box, mute, clear로 정하세요.")


def veiled_view(run, guard, entry, begin, end, target, side):
    """지금 결정대로 가린 로컬 검토본. 보류 구간도 보여 주므로 결과물로 등록하지 않는다."""
    whole = [[begin, end]]
    with scratch(run) as room:
        made = room / f"made{target.suffix}"
        if entry["kind"] == "still":
            photo(run, guard, entry, True, made, side)
        else:
            film(run, guard, entry, begin, end, overlap([extent(entry, "picture") or [0, 0]], whole),
                 overlap([extent(entry, "sound") or [0, 0]], whole), True, made, side)
        os.replace(made, target)


def show(run, name):
    """등록한 결과물을 사용자가 이 기기에서 본다. 모델에게 주는 해제와는 다른 일이다."""
    only_user()
    guard = Guard(run)
    product = guard.row(name, "product")
    path = guard.product_path(product)
    if why := guard.authority(product):
        print(f"주의. {why[1]} 승인이나 전달에는 쓸 수 없습니다.")
    if path.suffix in (".mp4", ".jpg"):
        play(path)
    else:
        print(path.read_text(encoding="utf-8"))


def speech(run, source_id, version):
    """가리기 전 전사를 사용자의 터미널에만 보여 준다. 지울 말의 시각을 찾는 데 쓴다."""
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    confirm("가리지 않은 전사를 이 터미널에 표시합니다. 다른 곳에 붙여 넣지 마세요.", entry["id"])
    with lock(run_dir(run)):
        raw = parse_json(read_bytes(hear(run, entry), "전사"), "전사")
    for part in raw["segments"]:
        print(f"{part['in_ms']:>9} ~ {part['out_ms']:>9}  {part['text']}")
