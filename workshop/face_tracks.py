"""계약 1.5의 로컬 얼굴 위치 분석과 25 fps 가림 대조.

검출·추적 캐시는 작품 안의 원본 좌표만 공유한다. 배정에 보이는 별칭과 역할, 출력 좌표,
프레임별 판정은 따로 둔다. 감지기는 승인된 로컬 파일이 있을 때만 연다. 수동 가림에는 필요 없다.
"""

import itertools
import math
import platform
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from types import SimpleNamespace

from . import edit, orientation
from .bridge import Chain, stamps
from .core import (
    WorkflowIssue, digest, inside, lock, parse_json, private_dir, read_bytes, ready,
    safe_name, scratch, stable_digest, write_json,
)
from .library import label, load_book, origin, source_path, source_reader
from .sight import decode, moments

MODEL = "cache/models/face_detection_yunet_2023mar.onnx"
APPROVAL = "cache/models/yunet-approved.json"
MODEL_SHA256 = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"
OPENCV = "4.13.0"
DETECT = {"side": 640, "score": 0.7, "nms": 0.3, "top_k": 500, "version": 1}
LINK = {"iou": 0.25, "ema": 0.63, "fast_ema": 0.92, "gap_ms": 250, "rebind_iou": 0.5,
        "version": 1}
MASK = {"margin": 1.23, "privacy_margin": 1.42, "sigma": {
    "light": 0.075, "standard": 0.15, "strong": 0.23}, "version": 1}
SPAN = {"source_revision", "scene", "time_base", "start_pts", "end_pts"}


def require(ok, reason):
    if not ok:
        raise WorkflowIssue("blocked", reason)


def name(word):
    return isinstance(word, str) and bool(word.strip()) and word.isprintable() and len(word) <= 128


def references(values):
    return (isinstance(values, list) and bool(values)
            and all(name(x) and safe_name(x, "근거 ID") == x for x in values)
            and len(values) == len(set(values)))


def read_blurs(raw, cut, fps, where):
    """수동 위치와 분석 참조를 한 효과 안에서 섞지 않는다. 시간은 컷의 첫 표시 프레임 기준이다."""
    rows, found = edit.listed(raw, "effects", where), []
    require(cut or not (rows or raw.get("presence")), "picture_required")
    for row in rows:
        manual = isinstance(row, dict) and "target" in row
        required = {"type", "start_ms", "end_ms"}
        if manual:
            edit.need(row, required | {"target"}, {"keys", "box", "temporary", "preset", "strength"},
                      where)
            require(("box" in row) != ("keys" in row), "manual_position_required")
            # 구 계약과 같은 좌표와 키 구간 검사를 재사용한다. 수동 box는 고정한 하나의 키다.
            raw_item = {k: v for k, v in row.items() if k not in ("temporary", "preset", "strength")}
            item, = edit.read_blurs({"effects": [raw_item]}, cut, fps, where)
            if item.box:
                item.keys = [(row["start_ms"], item.box)]
            if "temporary" in row:
                edit.need(row["temporary"], {"method", "reason"}, (), where)
                require(all(name(row["temporary"][k]) for k in ("method", "reason")),
                        "temporary_reason_required")
        else:
            edit.need(row, required | {"analysis", "selection", "preset", "strength"}, {"tracks"},
                      where)
            selection, ids = row["selection"], row.get("tracks", [])
            require(row["type"] == edit.FACE_BLUR and name(row["analysis"])
                    and selection in ("include", "exclude", "all")
                    and (ids == [] if selection == "all" else references(ids)), "invalid_selection")
            start, end = (edit.number(row, k, 0, 10**9, whole=True) for k in ("start_ms", "end_ms"))
            f0, f1 = (cut.f0 + math.ceil(Fraction(ms, 1000) * fps) for ms in (start, end))
            require(cut.f0 <= f0 < f1 <= cut.f1, "invalid_mask_range")
            item = SimpleNamespace(target=selection, f0=f0, f1=f1, box=None, keys=[], spots=None)
        item.analysis = row.get("analysis")
        item.tracks = row.get("tracks", [])
        item.selection = row.get("selection", "manual")
        item.temporary = row.get("temporary")
        item.preset, item.strength = row.get("preset", "auto"), row.get("strength", "standard")
        require((item.preset == "auto" and item.strength in ("standard", "light"))
                or (item.preset == "privacy" and item.strength == "strong"), "invalid_mask_preset")
        found.append(item)
    return found


def runtime():
    """반입 결정과 실제 바이너리·모델을 확인한다. 부족하면 추적을 생략하고 수동 근거만 대조한다."""
    manifest = inside(APPROVAL, "cache/models")
    if not ready(manifest) or platform.system() != "Darwin" or platform.machine() != "arm64":
        return None
    approved = parse_json(read_bytes(manifest, "YuNet 반입 기록"), "YuNet 반입 기록")
    path = inside(MODEL, "cache/models")
    if approved.get("approved") is not True or not ready(path):
        return None
    data = read_bytes(path, "YuNet")
    if digest(data) != MODEL_SHA256 or approved.get("sha256") != MODEL_SHA256:
        return None
    try:
        import cv2
        import numpy
    except (ImportError, OSError):
        return None
    if (cv2.__version__ != OPENCV or approved.get("opencv") != OPENCV
            or not hasattr(cv2, "FaceDetectorYN")):
        return None
    return SimpleNamespace(cv=cv2, np=numpy, data=data, model=approved["sha256"],
                           version=cv2.__version__)


def read_local(path):
    item = parse_json(read_bytes(path, "얼굴 분석"), "얼굴 분석")
    require("value" in item and item.get("hash") == stable_digest([path.name, item["value"]]),
            "face_cache_changed")
    return item["value"]


def save_local(path, value):
    with lock(path.parent, wait=True):
        if ready(path):
            require(read_local(path) == value, "face_cache_changed")
        else:
            write_json(path, {"hash": stable_digest([path.name, value]), "value": value},
                       new=True, mode=0o400)


def detection(row, width, height):
    """상자와 두 눈을 잇는 선의 각도만 보관한다. 화면 모서리의 검출은 원본 안으로 자른다."""
    x, y, w, h, ax, ay, bx, by = map(float, row[:8])
    require(all(math.isfinite(v) for v in (x, y, w, h, ax, ay, bx, by)), "invalid_detection")
    right, bottom = min(width, x + w), min(height, y + h)
    x, y = max(0, x), max(0, y)
    require(x < right and y < bottom, "invalid_detection")
    angle = math.atan2(by - ay, bx - ax)
    return [x / width, y / height, (right - x) / width, (bottom - y) / height,
            (angle + math.pi / 2) % math.pi - math.pi / 2]


def detect(run, engine, cut, clock, indices, turn, size):
    """선택한 원본 PTS만 읽는다. 별도 MP4나 인물별 이미지 파일을 만들지 않는다."""
    cv, np = engine.cv, engine.np
    w, h = size
    with scratch(run) as room:
        # 승인 해시를 확인한 바이트만 OpenCV로 보낸다.
        local = room / "yunet.onnx"
        local.write_bytes(engine.data)
        try:
            detector = cv.FaceDetectorYN.create(
                str(local), "", size, DETECT["score"], DETECT["nms"], DETECT["top_k"],
                cv.dnn.DNN_BACKEND_OPENCV, cv.dnn.DNN_TARGET_CPU)
            result = []
            with Chain(room) as chain:
                stream = decode(chain, "face", run, cut.entry, clock, indices, "bgr24").stdout
                length = clock.width * clock.height * 3
                for _ in indices:
                    raw = stream.read(length)
                    if len(raw) != length:
                        raise WorkflowIssue("failed", "detection_decode")
                    image = np.frombuffer(raw, dtype=np.uint8).reshape(clock.height, clock.width, 3)
                    if turn:
                        image = np.rot90(image, -(turn // 90))
                    _, rows = detector.detect(cv.resize(image, size, interpolation=cv.INTER_AREA))
                    result.append([] if rows is None else [detection(r, w, h) for r in rows])
                if stream.read(1):
                    raise WorkflowIssue("failed", "detection_decode")
        except cv.error:
            raise WorkflowIssue("failed", "yunet_failed") from None
        if stamps(room / "face.pts") != moments(clock, indices):
            raise WorkflowIssue("failed", "detection_pts")
    source_path(run, cut.entry)
    return result


def iou(a, b):
    x, y, w, h = a[:4]
    u, v, s, t = b[:4]
    area = max(0, min(x + w, u + s) - max(x, u)) * max(0, min(y + h, v + t) - max(y, v))
    return area / (w * h + s * t - area)


def movement(a, b):
    return math.hypot(*[(b[d] - a[d] + (b[d + 2] - a[d + 2]) / 2)
                         / min(a[d + 2], b[d + 2]) for d in (0, 1)])


def links(before, after):
    """겹침, 이동, 크기가 모두 맞고 양방향 후보가 하나인 경우만 연결한다."""
    pairs = [(a, b) for a, one in enumerate(before) for b, two in enumerate(after)
             if iou(one, two) >= LINK["iou"] and movement(one, two) < 0.65
             and all(0.6 < one[k] / two[k] < 1.65 for k in (2, 3))]
    crossed = {i for i, one in enumerate(after) for j, two in enumerate(after)
               if i != j and iou(one, two) > 0.12}
    linked = {}
    for a, b in pairs:
        if sum(x == a or y == b for x, y in pairs) == 1 and b not in crossed:
            linked[b] = a
        else:
            crossed.add(b)
    return linked, crossed


def mix(left, right, weight):
    angle = (right[4] - left[4] + math.pi / 2) % math.pi - math.pi / 2
    return [*(a + (b - a) * weight for a, b in zip(left[:4], right[:4])),
            left[4] + angle * weight]


def follow(samples, base):
    """불확실하거나 끊어진 연결은 새 트랙이다. 두 검출 사이에서만 보간할 수 있다."""
    tracks, previous, names, unsafe, last = {}, [], {}, set(), None
    for pts, faces in samples:
        matches, crossed = links(previous, faces)
        stale = last is not None and (pts - last) * base * 1000 > LINK["gap_ms"]
        current = {}
        for i, face in enumerate(faces):
            parent = matches.get(i)
            if stale or parent is None or parent in unsafe:
                track = f"t{len(tracks) + 1:02d}"
                tracks[track] = []
                eased = face
            else:
                track = names[parent]
                delta = movement(previous[parent], face)
                eased = mix(tracks[track][-1][2], face,
                            LINK["fast_ema"] if delta > 0.12 else LINK["ema"])
            tracks[track].append([pts, face, eased, i in crossed])
            current[i] = track
        previous, names, unsafe, last = faces, current, crossed, pts
    return tracks


def sampled(run, cut, clock, scope, engine, preset, privacy, access, prior):
    """검출 키에 편집 시각·구도·속도를 넣지 않는다. 같은 원본 구간의 부족한 점만 채운다."""
    turn = scope["rotate"]
    w, h = orientation.upright(cut.entry["video"], turn)
    scale = min(1, DETECT["side"] / max(w, h))
    size = tuple(max(32, round(v * scale / 32) * 32) for v in (w, h))
    # 허용 범위를 키에 묶되, 배정 ID·세션·후보별 선택이나 역할은 넣지 않는다.
    picture = access.get(scope["source_revision"], {}).get("picture")
    require(picture, "picture_required")
    key = stable_digest([scope["source_revision"], scope["sha256"], scope["time_base"],
                         turn, size, engine.model, engine.version, DETECT, picture])
    # The same cut often returns with new role confirmations or mask geometry.
    # This key covers detections and tracks only. Frame decisions have separate dependencies.
    sample_key = stable_digest([key, scope, preset, privacy, cut.presence, LINK])
    if prior and prior.get("sample_key") == sample_key:
        return {k: prior[k] for k in ("sample_key", "hash", "tracks", "samples", "model",
                                     "opencv", "size")}
    home = private_dir(run, f"cache/faces/{key}")
    first, end = scope["start_pts"], scope["end_pts"]
    indices = ([0] if clock.still else
               range(bisect_left(clock.pts, first), bisect_left(clock.pts, end)))
    pts = moments(clock, indices)
    require(pts, "empty_scene")
    found = {}

    def fill(wanted):
        missing = []
        for index in sorted(wanted - found.keys()):
            path = home / f"{pts[index]}.json"
            if ready(path):
                found[index] = read_local(path)
            else:
                missing.append(index)
        for offset in range(0, len(missing), 256):
            part = missing[offset:offset + 256]
            rows = detect(run, engine, cut, clock, [indices[i] for i in part], turn, size)
            for i, faces in zip(part, rows, strict=True):
                save_local(home / f"{pts[i]}.json", faces)
                found[i] = faces

    # natural은 5프레임 표본 사이에 한 점을 더 둔다. privacy는 해당 원본 구간만 전수 확인한다.
    wanted, next_tick = {0, len(pts) - 1}, Fraction(0)
    for i, moment in enumerate(pts):
        tick = (moment - pts[0]) * clock.base * 25
        if tick >= next_tick:
            wanted.add(i)
            next_tick = (tick // 5 + 1) * 5
        if any(row["start_pts"] <= moment < row["end_pts"] for row in privacy):
            wanted.add(i)
    if preset == "natural":
        for a, b in itertools.pairwise(sorted(wanted)):
            if b > a + 1:
                mid = (pts[a] + pts[b]) // 2
                wanted.add(min(b - 1, max(a + 1, bisect_left(pts, mid, a, b))))
    # Only one candidate decodes missing samples for this source at a time.
    access_lock = private_dir(run, f"locks/faces/{key}")
    with lock(access_lock, wait=True):
        fill(wanted)
    # 수가 바뀌거나 빠르게 움직이거나 등장 근거와 맞지 않으면 그 사이를 매 프레임 본다.
    dense = set()
    for a, b in itertools.pairwise(sorted(found)):
        if b == a + 1:
            continue
        matches, crossed = links(found[a], found[b])
        uncertain = (crossed or len(matches) != len(found[a]) or len(matches) != len(found[b])
                     or any(movement(found[a][x], found[b][y]) > 0.2 for y, x in matches.items()))
        missed = not matches and any(row["presence"] == "visible" and row["start_pts"] < pts[b]
                                     and pts[a] < row["end_pts"] for row in cut.presence)
        if uncertain or missed:
            dense.update(range(a + 1, b))
    with lock(access_lock, wait=True):
        fill(dense)
    samples = [[pts[i], found[i]] for i in sorted(found)]
    analysis = stable_digest([key, scope["scene"], first, end, samples, LINK])
    target = home / f"tracks-{analysis}.json"
    with lock(access_lock, wait=True):
        if not ready(target):
            save_local(target, follow(samples, clock.base))
    return {"sample_key": sample_key, "hash": analysis, "tracks": read_local(target),
            "samples": [p for p, _ in samples],
            "model": engine.model, "opencv": engine.version, "size": list(size)}


def covers(row, pts):
    return row["start_pts"] <= pts < row["end_pts"]


def scope_of(plan, cut):
    clock = plan.guard.tracks(cut.entry)
    if clock.still:
        first, end = 0, 1
    elif hasattr(cut, "pts"):
        first, end = cut.pts
    else:
        first, end = clock.pts[cut.picks[0]], clock.pts[cut.picks[-1]] + 1
    turns = {edit.turn_of(plan, cut, None if clock.still else clock.pts[idx])[0]
             for idx in set(cut.picks)}
    require(len(turns) == 1, "split_scene_at_rotation")
    scenes = {p.get("scene", cut.id) for p in cut.presence if isinstance(p, dict)
              and name(p.get("scene", cut.id))}
    require(len(scenes) <= 1, "split_scene_at_cut")
    scope = {"source_revision": label(cut.entry), "scene": next(iter(scenes), cut.id),
             "time_base": str(clock.base), "start_pts": first, "end_pts": end,
             "cut": cut.id, "rotate": turns.pop(), "sha256": cut.entry["sha256"]}
    return scope, clock


def check_presence(run, task, cut, scope, observed, roles, book, record):
    """역할 관찰을 원본 구간에 묶는다. 편집 관찰, 음성 또는 캐시 적중은 등장 근거가 아니다."""
    from . import coverage
    from .guard import subtract

    spans = defaultdict(list)
    for row in cut.presence:
        edit.need(row, (SPAN - {"scene"}) | {"role", "presence", "evidence"}, {"scene", "outside"},
                  "presence")
        if "outside" in row:
            require(row["presence"] == "visible" and name(row["outside"]), "invalid_framing")
        first, end = row["start_pts"], row["end_pts"]
        require(row["role"] in roles and row["presence"] in ("visible", "uncertain", "absent")
                and row["source_revision"] == scope["source_revision"]
                and row.get("scene", cut.id) == scope["scene"]
                and row["time_base"] == scope["time_base"]
                and type(first) is type(end) is int
                and scope["start_pts"] <= first < end <= scope["end_pts"], "invalid_presence")
        seen = spans[row["role"]]
        require(not any(a < end and first < b for a, b in seen), "overlapping_presence")
        seen.append((first, end))
        if observed is None:
            # 채택 때 확인한 동결본이다. 종료한 감독의 관찰 권한을 다시 열지 않는다.
            continue
        if row["evidence"] == []:
            continue
        require(references(row["evidence"]), "invalid_presence_evidence")
        intervals = []
        for ref in row["evidence"]:
            if ref not in observed:
                observed[ref] = coverage.evidence(run, task, ref, book=book, record=record)
            evidence = observed[ref]
            picture = evidence.get("picture", {})
            require(evidence["source"] == scope["source_revision"] and evidence["clock"] == "source"
                    and picture.get("status") == "ok" and picture.get("frames"),
                    "invalid_presence_evidence")
            intervals.append([evidence["from_ms"], evidence["to_ms"]])
        a, b = [(p * Fraction(scope["time_base"]) - origin(cut.entry)) * 1000 for p in (first, end)]
        require(not subtract([[math.floor(a), math.ceil(b)]], intervals), "presence_outside_evidence")


def track_span(scene, points):
    first, last = points[0][0], points[-1][0]
    return {"start_pts": scene["start_pts"] if first == scene["samples"][0] else first,
            "end_pts": scene["end_pts"] if last == scene["samples"][-1] else last + 1}


def basis_path(run, basis):
    require(name(basis) and safe_name(basis, "분석 ID") == basis, "invalid_analysis_basis")
    return private_dir(run, "face_tracks") / f"{basis}.json"


def load_basis(run, task, basis):
    path = basis_path(run, basis)
    require(ready(path), "invalid_analysis_basis")
    data = read_local(path)
    require("src" + stable_digest(data)[:32] == basis and data["task"] == task["id"]
            and data["run"] == run and data["place"] == task["output"]
            and data["profile"] == task["profile"] and not task["expired"], "foreign_analysis")
    return data["scenes"]


def describe(run, task, basis, cuts=None):
    """owner가 허용된 원본 표본에 대조할 대표 좌표. 별도 썸네일은 남기지 않는다."""
    result = []
    for scene in load_basis(run, task, basis):
        if cuts is not None and scene["cut"] not in cuts:
            continue
        tracks = []
        for key, points in scene["tracks"].items():
            at, raw, _, ambiguous = points[len(points) // 2]
            tracks.append({"track": key, **track_span(scene, points), "sample_pts": at,
                           "box": raw[:4], "ambiguous": ambiguous})
        result.append({k: scene[k] for k in (*sorted(SPAN), "cut", "analysis", "rotate")}
                      | {"tracks": tracks})
    require(cuts is None or {r["cut"] for r in result} == set(cuts), "unknown_analysis_cut")
    return result


def confirm(run, task, basis, value, *, scenes=None):
    """역할 확인은 해당 배정의 실제 분석 판에서 끊기지 않은 구간만 받는다."""
    edit.need(value, SPAN | {"analysis", "track", "role"}, (), "role")
    require(name(value["role"]) and name(value["track"])
            and type(value["start_pts"]) is type(value["end_pts"]) is int, "invalid_role")
    if scenes is None:
        scenes = load_basis(run, task, basis)
    scene = next((s for s in scenes
                  if s["analysis"] == value["analysis"]), None)
    require(scene and all(scene[k] == value[k] for k in ("source_revision", "scene", "time_base"))
            and value["track"] in scene["tracks"], "invalid_role_track")
    points = scene["tracks"][value["track"]]
    span = track_span(scene, points)
    require(span["start_pts"] <= value["start_pts"] < value["end_pts"] <= span["end_pts"],
            "role_outside_track")
    if any(row[3] and covers(value, row[0]) for row in points):
        raise WorkflowIssue("review", "track_ambiguous")


def position(points, pts):
    """EMA 직후 위치와 현재 검출 상자가 함께 들어가게 한다. 단방향 외삽은 하지 않는다."""
    i = bisect_left(points, pts, key=lambda row: row[0])
    if i == len(points):
        return None
    t, raw, eased, unsafe = points[i]
    if unsafe:
        return None
    if t != pts:
        if not i or points[i - 1][3]:
            return None
        a, before, adjusted, _ = points[i - 1]
        fraction = (pts - a) / (t - a)
        raw, eased = mix(before, raw, fraction), mix(adjusted, eased, fraction)
    x, y, w, h, angle = eased
    cx, cy = x + w / 2, y + h / 2
    w = max(w, 2 * max(cx - raw[0], raw[0] + raw[2] - cx))
    h = max(h, 2 * max(cy - raw[1], raw[1] + raw[3] - cy))
    return [cx - w / 2, cy - h / 2, w, h, angle]


def rebind(old, new, proof):
    """양쪽의 공통 PTS 전체에서 역으로도 유일한 1:1 대응만 허용한다."""
    track = proof["track"]
    if old["hash"] == new["hash"]:
        return track
    pairs = []
    for key, rows in old["tracks"].items():
        left = {r[0]: r for r in rows if covers(proof, r[0])}
        for target, candidates in new["tracks"].items():
            right = {r[0]: r for r in candidates if covers(proof, r[0])}
            common = left.keys() & right.keys()
            if any(iou(left[t][1], right[t][1]) >= LINK["rebind_iou"] for t in common):
                pairs.append((key, target))
    matches = [b for a, b in pairs if a == track]
    if len(matches) != 1 or sum(b == matches[0] for _, b in pairs) != 1:
        return None
    target = matches[0]
    times = {t for t in set(old["samples"]) & set(new["samples"]) if covers(proof, t)}
    left, right = [{r[0]: r for r in rows if covers(proof, r[0])}
                   for rows in (old["tracks"][track], new["tracks"][target])]
    if (len(times) < 2 or not times <= left.keys() & right.keys()
            or any(row[3] for row in (*left.values(), *right.values()))
            or any(iou(left[t][1], right[t][1]) < LINK["rebind_iou"] for t in times)):
        return None
    return target


def shape(item, spot, manual=False):
    x, y, w, h, angle = spot
    margin = MASK["privacy_margin" if item.preset == "privacy" else "margin"]
    # 수동으로 지정한 사각형의 네 모서리까지 타원 안에 넣는다.
    if manual:
        margin = max(math.sqrt(2), margin)
    return [x + w / 2, y + h / 2, w * margin / 2, h * margin / 2,
            angle, w * MASK["sigma"][item.strength]]


def allowed(role, item, pts, roles, privacy):
    if role in roles:
        strong = any(x["role"] == role and covers(x, pts) for x in privacy)
        require(item.strength == ("strong" if strong else "standard"), "invalid_role_strength")
    else:
        require((role == "bystander" or role.startswith("bystander-"))
                and item.strength == "light", "mask_not_requested")


def composition(plan, cut, turn):
    layout = [label(cut.entry), cut.entry["sha256"], cut.id, cut.f0, cut.f1, cut.picks,
              cut.crop, cut.fit, cut.zoom, turn, edit.acting(plan, cut.f0, cut.f1),
              [getattr(cut, k, None) for k in ("x", "y", "w")]]
    if getattr(cut, "shake", None):
        layout.append(["shake", sorted(cut.shake.items())])
    return layout


def outside(cut, scene, n, evidence, spot):
    """단순 구도에서 확인된 얼굴의 여백까지 프레임 한쪽 밖에 있을 때만 제외한다."""
    if not scene.get("framing") or evidence.get("outside") != scene["framing"]:
        return False
    size = orientation.upright(cut.entry["video"], scene["rotate"])
    zoom = edit.framing(cut, n, 25)
    layout = orientation.layout(size, 0, cut.crop, cut.fit, (1920, 1080), zoom)
    x, y, w, h = spot[:4]
    # 회전한 타원과 부드러운 외곽 전체가 들어가는 원으로 검사한다.
    radius = max(w * size[0], h * size[1]) * MASK["privacy_margin"] * 1.14 / 2
    for d, center in enumerate((x + w / 2, y + h / 2)):
        scale = layout["place"][d + 2] / layout["crop"][d + 2]
        start = layout["place"][d] + (center - layout["crop"][d]) * scale
        reach = radius * scale / size[d] + 3
        if start + reach < 0 or start - reach > (1920, 1080)[d]:
            return True
    return False


def manual_masks(plan, cut, item, clock, scene, roles, privacy, confirmations, height, profile):
    """마스크 판은 모든 표시 프레임의 원본, 구도, 위치와 강도를 묶는다."""
    from .blur import between

    item.spots = []
    turn = edit.turn_of(plan, cut, None if clock.still else scene["start_pts"])
    for n in range(item.f0, item.f1):
        pts = 0 if clock.still else clock.pts[cut.picks[n - cut.f0]]
        allowed(item.target, item, pts, roles, privacy)
        box = between(item.keys, Fraction(n - cut.f0) * 1000 / plan.fps)
        item.spots.append([shape(item, [*box, 0], True)])
    mask_id = "mask" + stable_digest([composition(plan, cut, turn), MASK,
                                      item.target, item.f0, item.f1, item.spots, item.strength,
                                      item.temporary])[:32]
    mask = {"role": item.target, "cut": cut.id, "from_frame": item.f0, "to_frame": item.f1,
            "mask_id": mask_id}
    temporary = bool(item.temporary)
    proof = next((p for p in confirmations if p["kind"] == ("temporary" if temporary else "manual")
                  and p["value"] == mask and p["height"] == height and p["profile"] == profile), None)
    item.confirmed = bool(proof) and not (temporary and profile == "conform")
    return mask | {"temporary": temporary, "confirmation": proof["id"] if proof else None}


def assignments(scene, previous, proofs):
    """번호가 아니라 원본·장면·시각과 확인 위치로 연결한다. 제외할 얼굴에도 같은 규칙을 쓴다."""
    result = []
    for proof in proofs:
        if proof["kind"] != "role":
            continue
        value = proof["value"]
        if value["analysis"] != previous["analysis"]:
            continue
        require(value["track"] in previous["tracks"], "invalid_role_track")
        target = rebind(previous, scene, value)
        result.append({**value, "confirmation": proof["id"], "matched": target,
                       "old_hash": previous["hash"], "new_hash": scene["hash"]})
    return result


def compare_frame(cut, scene, links, n, pts, roles, privacy, converting):
    """필수 역할과 각 효과를 별개로 확인한다. 검출 0건이라도 등장 기록을 읽는다."""
    reasons, covered = {}, set()
    lost = "track_rebind_required" if converting else "track_ambiguous"
    positions, ambiguous = {}, False
    for key, points in scene["tracks"].items():
        if points[0][0] <= pts <= points[-1][0]:
            spot = position(points, pts)
            if spot:
                positions[key] = spot
            else:
                ambiguous = True
    assigned, mapped = {}, {}
    for link in links:
        if not covers(link, pts):
            continue
        target, role = link["matched"], link["role"]
        if target not in positions:
            reasons[role] = lost
            continue
        if (target in assigned and assigned[target] != role
                or role in roles and any(k != target and v == role for k, v in assigned.items())
                or link["track"] in mapped and mapped[link["track"]] != target):
            reasons[role] = "role_conflict"
            continue
        assigned[target] = role
        mapped[link["track"]] = target

    for item in cut.blurs:
        if not item.f0 <= n < item.f1 or getattr(item, "stale", False):
            continue
        if item.selection == "manual":
            if not item.confirmed:
                reasons[item.target] = ("temporary_mask" if converting and item.temporary else
                                        "track_rebind_required" if converting else "mask_check_required")
            elif item.target in covered:
                reasons[item.target] = "mask_conflict"
            else:
                covered.add(item.target)
            continue

        selected = {mapped[t] for t in item.tracks if t in mapped}
        if len(selected) != len(item.tracks) or (ambiguous and item.selection != "include"):
            reasons["selection"] = lost if converting or ambiguous else "role_required"
            continue
        if item.selection != "include":
            selected = set(positions) - selected
        for track in sorted(selected):
            role = assigned.get(track)
            if not role:
                reasons["selection"] = "track_rebind_required" if converting else "role_required"
                continue
            allowed(role, item, pts, roles, privacy)
            if role in covered:
                reasons[role] = "mask_conflict"
                continue
            item.spots[n - item.f0].append(shape(item, positions[track]))
            covered.add(role)

    for role in roles:
        evidence = next((p for p in cut.presence if p["role"] == role and covers(p, pts)), None)
        if not evidence or not evidence["evidence"] or evidence["presence"] == "uncertain":
            reasons[role] = "presence_required"
        elif evidence["presence"] == "absent":
            if (role in covered or role in assigned.values() or ambiguous
                    or positions.keys() - assigned.keys()):
                reasons[role] = "presence_conflict"
        elif role not in covered and role not in reasons:
            if any(v == role and outside(cut, scene, n, evidence, positions[k])
                   for k, v in assigned.items()):
                continue
            reasons[role] = ("track_rebind_required" if converting else
                             "track_ambiguous" if ambiguous else
                             "role_required" if positions and role not in assigned.values()
                             else "mask_required")
    return reasons


def windows(cut, scene, clock, links, roles, privacy, converting, visible):
    """같은 원인·역할의 인접 프레임을 하나의 원인 구간으로 돌려준다."""
    current, pending = {}, []
    completed = 0
    for n in range(cut.f0, cut.f1):
        if n not in visible:
            current.clear()
            continue
        pts = 0 if clock.still else clock.pts[cut.picks[n - cut.f0]]
        failures = compare_frame(cut, scene, links, n, pts, roles, privacy, converting)
        states = {role: failures.get(role) for role in roles} | failures
        following = {}
        for role, reason in states.items():
            if role in current and current[role]["reason"] == reason:
                row = current[role]
                row["to_frame"] = n + 1
            else:
                row = {"cut": cut.id, "role": role, "reason": reason, "from_frame": n,
                       "to_frame": n + 1}
                if reason:
                    pending.append(row)
                else:
                    completed += 1
            following[role] = row
        current = following
    return completed, pending


def layers(plan):
    return [*plan.cuts, *plan.overlays]


def review_layers(plan, spans):
    """Check whole touched layers. An active composition may read beyond the requested frames."""
    if not spans or edit.acting(plan, spans[0][0], spans[-1][1]):
        return layers(plan)
    return [cut for cut in layers(plan) if any(cut.f0 < b and a < cut.f1 for a, b in spans)]


def shown(plan):
    """합성·디졸브에 남는 층을 포함해 실제 표시한 컷만 센다."""
    edges = {f for c in plan.cuts for f in (c.f0, c.f1)} | edit.scene_edges(plan)
    result = defaultdict(set)
    for a, b in itertools.pairwise(sorted(edges)):
        for cut in edit.visible(plan, a):
            result[cut.id].update(range(a, b))
    for cut in plan.overlays:
        result[cut.id].update(range(cut.f0, cut.f1))
    return result


def layouts(plan, visible, access, engine, scopes):
    """합성에 걸친 층만 다시 살핀다. 무관한 컷은 앞뒤에 합성이 있어도 복구할 수 있다."""
    keys, active, neighbors, fresh = {}, [], defaultdict(list), set()
    for cut in sorted(layers(plan), key=lambda c: c.f0):
        scope, clock = scopes[cut.id]
        turn = edit.turn_of(plan, cut, None if clock.still else scope["start_pts"])
        if (edit.acting(plan, cut.f0, cut.f1) or any(b.temporary for b in cut.blurs)
                or any(isinstance(row, dict) and "outside" in row for row in cut.presence)):
            fresh.add(cut.id)
        filters = [[b.target, b.f0, b.f1, b.keys, b.selection, b.tracks, b.preset, b.strength,
                    b.temporary] for b in cut.blurs]
        keys[cut.id] = stable_digest([
            composition(plan, cut, turn), scope, sorted(visible[cut.id]),
            [getattr(cut, k, None) for k in ("fade_in", "fade_out", "dissolve", "grade", "masks")],
            str(getattr(cut, "speed", None)), getattr(cut, "cadence", None), filters,
            getattr(cut, "skin", None), cut.presence,
            access.get(scope["source_revision"], {}).get("picture"), DETECT, LINK, MASK,
            [engine.model, engine.version] if engine else None])
        active = [other for other in active if other.f1 > cut.f0]
        for other in active:
            neighbors[cut.id].append(other.id)
            neighbors[other.id].append(cut.id)
        active.append(cut)
    return {k: stable_digest([v, [keys[n] for n in neighbors[k]]])
            for k, v in keys.items() if k not in fresh}


def recovery(record, task, recover, policy):
    """승인된 같은 감독·구도의 복구 배정만 이전 판의 근거를 읽을 수 있다."""
    source = recover["faces"]
    owner = next((row for row in record["tasks"] if row["id"] == source["task"]), None)
    require(source["policy"] == policy and not source["pending"] and owner
            and owner["session"] == task["session"] and owner["output"] == task["base"]
            and owner["adopted"] and not owner["expired"], "invalid_mask_recovery")
    if task.get("face_base"):
        require(task["face_base"] == task["base"] and task["profile"] == source["profile"] == "balanced"
                and all(owner[k] == task[k] for k in ("model", "direction", "height", "policy"))
                and task["height"] == source["height"], "invalid_face_base")
    else:
        require(task.get("mask_recovery") and task["mask_recovery"] == task["base"]
                and task["profile"] == "conform" and source["profile"] in ("balanced", "conform"),
                "invalid_mask_recovery")
    return source


def inherit(source, old, scene, proofs, height, profile, roles):
    """다른 배정의 별칭은 복사하지 않는다. 지금 배정에서 새로 확인한 구간이 우선이다."""
    for prior in source["proofs"]:
        if prior["kind"] == "manual" and prior["value"]["cut"] == scene["cut"]:
            if prior["height"] == height and prior["profile"] == profile:
                proofs.append(prior)
            continue
        if prior["kind"] != "role" or prior["value"]["analysis"] != old["analysis"]:
            continue
        value = prior["value"]
        match = rebind(old, scene, value)
        if not match:
            continue
        if any(p["kind"] == "role" and p["value"]["analysis"] == scene["analysis"]
               and (p["value"]["track"] == match
                    or value["role"] in roles and p["value"]["role"] == value["role"])
               and p["value"]["start_pts"] < value["end_pts"]
               and value["start_pts"] < p["value"]["end_pts"] for p in proofs):
            continue
        proofs.append(prior | {"previous": value, "prior_hash": old["hash"],
                               "value": value | {"track": match, "analysis": scene["analysis"]}})


def confirmations(record, task, profile):
    """Only these owner decisions can affect this Director's active face pass."""
    return [p | {"id": key} for key, p in record["confirmations"].items()
            if p["kind"] in ("role", "manual", "temporary") and p["task"] == task["id"]
            and p["profile"] == profile and p["place"] == task["output"]]


def resolved_key(binding, cut, scene, clock, links, masks):
    """Identify one completed 25 fps decision, including the actual source picks and role bindings."""
    layout = binding.get("layouts", {}).get(cut.id)
    if not layout:
        return None
    return stable_digest(["resolved-v1", binding["task"], binding["profile"], binding["height"],
                          binding["policy"], layout, scene, links, masks,
                          [b.analysis for b in cut.blurs],
                          [] if clock.still else [clock.pts[i] for i in cut.picks]])


def resolved_spots(cut, rows):
    """Only restore automatic coordinates from the verified snapshot of this same task."""
    from .blur import facts

    if len(rows) != len(cut.blurs) or any(
            row != facts(cut, item) | {"spots": row["spots"]}
            or len(row["spots"]) != item.f1 - item.f0
            for row, item in zip(rows, cut.blurs)):
        return False
    for row, item in zip(rows, cut.blurs):
        if item.selection != "manual":
            item.spots = row["spots"]
    return True


def analyze(run, record, task, plan, profile, *, height=None, frozen=None, observe=False,
            recover=None, review_spans=None, checked=None):
    """배정·원본·권한 확인 뒤에 호출한다. 공개 가능 여부는 호출자가 pending과 출력 확인으로 정한다."""
    from . import production
    from .workflow import effective_face_roles

    brief = record["brief"]
    require(plan.balanced and plan.fps == 25 and task["role"] == "director" and not task["expired"],
            "invalid_face_task")
    require(profile in ("pilot", "micro", "balanced", "conform")
            and (profile == task["profile"] or frozen and profile == "conform"
                 and task["profile"] == "balanced"), "invalid_face_profile")
    roles, permissions = effective_face_roles(brief, profile), brief.get("privacy", [])
    if height is None:
        height = (task.get("height") or 540) if profile == "balanced" else 720
    require(height in ((360, 540) if profile == "balanced" else (720,)), "invalid_mask_height")
    preset = "natural" if profile == "conform" else "fast"
    previous = frozen["faces"] if frozen else None
    policy = stable_digest([roles, permissions])
    require(not (recover and previous), "invalid_mask_recovery")
    inherited = recovery(record, task, recover, policy) if recover else None
    if previous:
        require(previous["edit"] == plan.digest and previous["task"] == task["id"]
                and (not plan.has_reactions or previous.get("visual") == plan.visual_key)
                and previous["policy"] == policy and not previous["pending"], "invalid_face_binding")
        proofs = previous["proofs"]
    else:
        proofs = confirmations(record, task, profile)

    result = {"reason": None, "pending_ranges": 0, "completed_ranges": 0, "basis": None,
              "analyses": [], "masks": [], "pending": []}
    binding = {"profile": profile, "height": height, "task": task["id"], "edit": plan.digest,
               "policy": policy, "scenes": [], "proofs": [], "links": [], "pending": [],
               "appearances": {},
               "settings": {"mask": MASK, "detect": DETECT, "link": LINK}}
    if plan.has_reactions:
        binding["visual"] = plan.visual_key
    plan.face_binding = binding
    resolved, spots = {}, defaultdict(list)
    plan.reused_face_cuts = 0
    if checked is not None:
        earlier = checked["faces"]
        require(not frozen and not observe and review_spans is None
                and profile == task["profile"] == "balanced"
                and earlier["task"] == task["id"] and earlier["profile"] == profile
                and earlier["height"] == height, "invalid_face_binding")
        resolved = earlier.get("resolved", {})
        for row in checked["blurs"]:
            spots[row["cut"]].append(row)
    if review_spans is not None:
        require(review_spans and not observe and not frozen and profile == task["profile"]
                and height == task["height"], "invalid_mask_review")
        # A scoped pass is for the private 25 fps check only. It can never be frozen.
        binding["observation"] = True
    if not roles:
        require(not any(cut.blurs or cut.presence for cut in layers(plan)), "mask_not_requested")
        return result
    if previous and profile == "conform" and any(p["kind"] == "temporary" for p in proofs):
        raise WorkflowIssue("review", "temporary_mask")
    engine = None if observe else runtime()
    observed = None if previous or observe else {}
    cached = {}
    if engine and not previous and task.get("snapshot"):
        basis = record["snapshots"][task["snapshot"]]["basis"]
        if basis and ready(basis_path(run, basis)):
            cached = {s["cut"]: s for s in load_basis(run, task, basis)}
    visible = shown(plan)
    book = load_book(run) if observed is not None else None
    read_source = source_reader(run)
    access = production.source_scope([*task["inputs"], *production.leaned(task)])
    selected = review_layers(plan, review_spans)
    need_layouts = (not observe and profile == "balanced" and not previous
                    and (review_spans is None or task.get("face_base")))
    scopes = {cut.id: scope_of(plan, cut) for cut in (layers(plan) if need_layouts else selected)}
    if need_layouts:
        binding["layouts"] = layouts(plan, visible, access, engine, scopes)
    inherited_scenes = {s["cut"]: s for s in inherited["scenes"]} if inherited else {}
    reusable_sources = set()
    if inherited and task.get("face_base"):
        owner = production.pick(record, inherited["task"])
        reusable_sources = production.matching_picture_grants(owner["inputs"], task["inputs"])
    old_scenes = {s["cut"]: s for s in previous["scenes"]} if previous else {}
    shared, rebound = [], 0
    for cut in selected:
        pending_start, mask_start = len(result["pending"]), len(result["masks"])
        scope, clock = scopes[cut.id]
        prior = None
        if inherited:
            prior = inherited_scenes.get(cut.id)
            same = prior and all(prior[k] == v for k, v in scope.items())
            if task.get("face_base"):
                layout = binding["layouts"].get(cut.id)
                if (not same or scope["source_revision"] not in reusable_sources or not layout
                        or inherited.get("layouts", {}).get(cut.id) != layout):
                    prior = None
            else:
                require(same, "invalid_mask_recovery")
        binding["appearances"][cut.id] = stable_digest([
            {k: v for k, v in row.items() if k != "outside"} if isinstance(row, dict) else row
            for row in cut.presence])
        reuse = prior and inherited["appearances"].get(cut.id) == binding["appearances"][cut.id]
        if task.get("face_base") and not reuse:
            prior = None
        check_presence(run, task, cut, scope, None if reuse else observed, roles, book, record)
        read_source(cut.entry)
        privacy = [p for p in permissions if p["source_revision"] == scope["source_revision"]]
        require(all(p["time_base"] == scope["time_base"] and p["role"] in roles for p in privacy),
                "invalid_privacy")
        old = None
        if previous:
            old = old_scenes.get(cut.id)
            require(old and all(old[k] == v for k, v in scope.items()), "invalid_face_binding")
        if observe:
            data = {"hash": None, "tracks": {}, "samples": []}
        elif old and profile == previous["profile"]:
            data = old
        elif engine and visible[cut.id]:
            data = sampled(run, cut, clock, scope, engine, preset, privacy, access, cached.get(cut.id) or prior)
        else:
            data = {"hash": None, "tracks": {}, "samples": []}
        alias = "ft" + stable_digest([run, task["id"], scope, data["hash"]])[:22]
        turn = edit.turn_of(plan, cut, None if clock.still else scope["start_pts"])
        framing = None
        if not turn[1] and not plan.effects and hasattr(cut, "pts"):
            framing = "frame" + stable_digest([task["id"], plan.rev, composition(plan, cut, turn)])[:28]
        scene = scope | data | {"analysis": alias, "framing": framing}
        binding["scenes"].append(scene)
        if prior:
            if task.get("face_base"):
                require(prior["hash"] == scene["hash"] and prior["tracks"] == scene["tracks"]
                        and prior.get("sample_key") == scene.get("sample_key"), "face_source_changed")
                shared.append(cut.id)
            inherit(inherited, prior, scene, proofs, height, profile, roles)
        links = assignments(scene, old or scene, proofs)
        binding["links"].extend(links)
        description = {k: scene[k] for k in (*sorted(SPAN), "cut", "analysis", "framing")}
        description["roles"] = [
            {"track": x["matched"], "role": x["role"], "start_pts": x["start_pts"],
             "end_pts": x["end_pts"]} for x in links if x["matched"]]
        result["analyses"].append(description)
        for item in cut.blurs:
            item.rotate = scene["rotate"]
            item.effective = "privacy" if item.preset == "privacy" else preset
            if item.selection == "manual":
                result["masks"].append(manual_masks(plan, cut, item, clock, scene, roles, privacy,
                                                    proofs, height, profile))
            else:
                item.spots = [[] for _ in range(item.f1 - item.f0)]
                item.stale = False
                if not observe:
                    ancestor = inherited_scenes.get(cut.id)
                    if ancestor and (not prior or not task.get("face_base")) and (
                            item.analysis == ancestor["analysis"]
                            or item.analysis in ancestor.get("selectors", [])):
                        item.stale = True
                        result["pending"].append({"cut": cut.id, "role": "selection",
                                                  "reason": "analysis_refresh_required",
                                                  "from_frame": item.f0, "to_frame": item.f1})
                        continue
                    if not engine and not old:
                        raise WorkflowIssue("blocked", "yunet_unavailable")
                    # The edit keeps its original selector. Rebind it only within this exact
                    # checked layer. Owner decisions always use the new, task-local analysis.
                    origin_scene = old or (prior if task.get("face_base") else None)
                    if item.analysis != (old or scene)["analysis"]:
                        require(origin_scene and (item.analysis == origin_scene["analysis"]
                                or item.analysis in origin_scene.get("selectors", [])), "foreign_analysis")
                        selectors = scene.setdefault("selectors", [])
                        if item.analysis not in selectors:
                            selectors.append(item.analysis)
                        rebound += 1
                    require(all(t in (old or scene)["tracks"] for t in item.tracks), "unknown_track")
                    if old and old["tracks"] and not scene["tracks"]:
                        result["pending"].append({"cut": cut.id, "role": "selection",
                                                  "reason": "track_rebind_required",
                                                  "from_frame": item.f0, "to_frame": item.f1})
        if not observe:
            # Check source evidence, selectors and current owner decisions above even on a hit.
            # Never reuse a pending, temporary, outside-frame or composited decision.
            key = None
            if need_layouts and review_spans is None and len(result["pending"]) == pending_start:
                key = resolved_key(binding, cut, scene, clock, links, result["masks"][mask_start:])
            old_check = resolved.get(cut.id)
            if (key and old_check and old_check["key"] == key
                    and resolved_spots(cut, spots[cut.id])):
                completed, pending = old_check["completed"], []
                plan.reused_face_cuts += 1
            else:
                completed, pending = windows(cut, scene, clock, links, roles, privacy,
                                             bool(previous and profile != previous["profile"]),
                                             visible[cut.id])
            if key and not pending:
                binding.setdefault("resolved", {})[cut.id] = {"key": key, "completed": completed}
            result["completed_ranges"] += completed
            result["pending"].extend(pending)
            if pending and observed is not None and not reuse:
                binding.setdefault("review_sources", {})[cut.id] = list(dict.fromkeys(
                    ref for row in cut.presence for ref in row["evidence"] if ref in observed))
    if observe:
        binding["observation"] = True
        return result
    if task.get("face_base") and inherited:
        binding["face_base"] = {"place": task["face_base"], "edit": inherited["edit"], "cuts": shared}
        result["reused_cuts"] = len(shared)
        result["rebound_selectors"] = rebound
    references_used = {x["confirmation"] for x in [*binding["links"], *result["masks"]]}
    binding["proofs"] = [p for p in proofs if p["id"] in references_used]
    binding["masks"] = result["masks"]
    binding["pending"] = result["pending"]
    if result["pending"]:
        result["pending_ranges"] = len(result["pending"])
        result["reason"] = result["pending"][0]["reason"]
    if review_spans is not None:
        return result
    data = {"task": task["id"], "place": task["output"], "run": run, "profile": profile,
            "scenes": binding["scenes"]}
    basis = "src" + stable_digest(data)[:32]
    if not previous:
        path = basis_path(run, basis)
        if ready(path):
            require(read_local(path) == data, "analysis_changed")
        else:
            save_local(path, data)
        result["basis"] = basis
    return result
