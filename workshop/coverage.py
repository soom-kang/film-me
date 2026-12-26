"""계약 1.5의 관찰 근거, 감독 판단과 허용한 원본 구간의 차이."""

import math
import re
from collections import defaultdict
from fractions import Fraction

from . import library, production, samples
from .core import (
    RATE, WorkflowIssue, WorkshopError, balanced, digest, inside, nearest, now, parse_json,
    open_regular, private_dir, read_bytes, run_record, safe_name, stable_digest, write_json,
)
from .guard import overlap, subtract

TRACKS = {"picture": "video", "sound": "audio"}
UNHEARD = {"listen_required", "unavailable"}


def receipts(run, task, *, create=False):
    key = stable_digest([task["id"], task["session"], task["request"]]) if task else "owner"
    if create:
        return private_dir(run, f"observations/{key}")
    base = f"{production.BASE}/{safe_name(run, 'RUN_ID')}/private/observations"
    return inside(f"{base}/{key}", base)


def register(run, task, result, metadata):
    """다른 후보가 재사용했는지, 얼마나 걸렸는지는 로컬에만 기록한다."""
    path = receipts(run, task, create=True) / f"{result['evidence_id']}.json"
    write_json(path, {**metadata, "binding": stable_digest(result), "at": now()},
               new=True, mode=0o400)
    return path


def evidence(run, task, evidence_id, *, book=None, record=None):
    """자기 배정에서 발급한 원본 관찰만 확인한다. 파일 생성은 청취나 판독의 증거가 아니다."""
    if not isinstance(evidence_id, str) or not re.fullmatch("[a-f0-9]{32}", evidence_id):
        raise WorkshopError("관찰 근거 ID를 확인하세요.")
    record = record or run_record(run)[1]
    live = production.pick(record, task["id"])
    if (not production.v8(record) or live["expired"] or not task["session"]
            or (live["state"] not in ("assigned", "running") and not live["adopted"])
            or any(live[key] != task[key] for key in ("session", "request", "inputs", "output"))):
        raise WorkshopError("관찰 배정이 만료되었습니다.")
    production.transport(record["limits"], task["model"], "해당 관찰 근거를 쓸 수 없습니다.")
    home = f"{production.BASE}/{run}/{live['output']}"
    root = inside(f"{home}/observations/{evidence_id}", home)
    try:
        path = receipts(run, live) / f"{evidence_id}.json"
        proof = parse_json(read_bytes(path, "관찰 근거"), "관찰 근거")
        result = parse_json(read_bytes(root / "observation.json", "관찰 결과"), "관찰 결과")
        if (result.get("clock") != "source" or result.get("evidence_id") != evidence_id
                or stable_digest(result) != proof["binding"]
                or proof["files"] != {name: digest(read_bytes(root / name, "관찰 자료"))
                                      for name in samples.files(result)}):
            raise WorkshopError("관찰 결과와 발급한 자료가 다릅니다.")
    except (OSError, KeyError, TypeError, ValueError, WorkshopError):
        raise WorkshopError("이 배정에서 발급한 원본 관찰을 확인할 수 없습니다.") from None
    book = book or library.load_book(run)
    if not library.current(book, result["source"]):
        raise WorkshopError("관찰한 원본이 현재 판과 다릅니다.")
    entry = library.find(book, result["source"].split("/")[0])
    span = "all" if entry["kind"] == "still" else [[result["from_ms"], result["to_ms"]]]
    requested = {kind: [] if result[kind]["status"] == "not_requested" else span for kind in TRACKS}
    if production.barred(record["limits"], entry, requested):
        raise WorkshopError("사용자가 제한한 관찰 구간입니다.")
    if result["sound"].get("file"):
        production.audio_route(live, live.get("audio_tool"))
    from .observe import within
    within(production.source_scope(live["inputs"]), entry, requested)
    return result


def common(run, first, second):
    """비교 직전에 두 후보의 실제 공통 자료와 내용을 대조한다. 배정별 파일명은 비교에서 제외한다."""
    if (first["id"] == second["id"] or not first.get("pair_id")
            or production.pilot_basis(first) != production.pilot_basis(second)):
        return False
    book, record = library.load_book(run), run_record(run)[1]

    def issued(task):
        found, seen = set(), defaultdict(list)
        for path in receipts(run, task).glob("*.json"):
            sample = evidence(run, task, path.stem, book=book, record=record)
            row = parse_json(read_bytes(path, "관찰 근거"), "관찰 근거")
            # 전사 실패 뒤에도 실제 발급된 화면과 음량은 쌍에 포함한다.
            material = {k: v for k, v in sample.items() if k not in ("sound", "evidence_id")}
            sound = {k: v for k, v in sample["sound"].items() if k != "transcript"}
            found.add(stable_digest([material, sound, row["files"]]))
            if sample["sound"]["transcript"]["status"] == "failed":
                continue
            found.add(row["sample"])
            entry = library.find(book, sample["source"].split("/")[0])
            for track in TRACKS:
                if sample[track]["status"] != "ok":
                    continue
                info = entry[TRACKS[track]]
                base = Fraction(info.get("time_base", "1/1000"))
                spans = ([sample["sound"]["source_pts"]] if track == "sound"
                         else pts(entry, track, [[sample["from_ms"], sample["to_ms"]]]))
                seen[sample["source"], base].extend(spans)
        for moment in task["common"]["moments"]:
            spans = seen[moment["source_revision"], Fraction(moment["time_base"])]
            if not any(a <= moment["pts"] < b for a, b in spans):
                return set()
        return found

    left, right = issued(first), issued(second)
    return bool(left and left == right)


def require(condition):
    if not condition:
        raise WorkshopError("coverage.json의 원본 판, 구간, 관찰 근거와 감독 판단을 확인하세요.")


def name(row):
    key = row["range_id"]
    require(isinstance(key, str) and safe_name(key, "구간 ID") == key)
    return key


def pts(entry, track, spans):
    """원본 ms의 [시작, 끝)에 있는 트랙별 정수 PTS. 사진은 내부에서만 [0, 1)로 센다."""
    if not spans:
        return []
    if entry["kind"] == "still":
        return [[0, 1]]
    info = entry[TRACKS[track]]
    extent = [[info["first_pts"], info["end_pts"]]]
    if spans == "all":
        return extent
    zero, base = library.origin(entry), Fraction(info["time_base"])

    def tick(ms):
        return math.ceil((zero + Fraction(ms, 1000)) / base)

    return overlap(extent, [[tick(a), tick(b)] for a, b in spans])


def span_of(row, entry, track):
    if entry["kind"] == "still":
        require(track == "picture" and row["photo_id"] == library.label(entry)
                and not set(row).intersection({"start_pts", "end_pts", "time_base"}))
        return [0, 1]
    info = entry[TRACKS[track]]
    a, b = row["start_pts"], row["end_pts"]
    require("photo_id" not in row and row["time_base"] == info["time_base"]
            and type(a) is int and type(b) is int and info["first_pts"] <= a < b <= info["end_pts"])
    return [a, b]


def observed(row, book, task, lookup):
    """관찰한 트랙 및 실제로 발급한 구간의 합집합 안에서만 미확인 부분을 뺀다."""
    source, track, method = row["source"], row["track"], row["method"]
    require(library.current(book, source) and track in TRACKS)
    entry = library.find(book, source.split("/")[0])
    refs = row["evidence"]
    require(isinstance(refs, list) and (refs or method in UNHEARD))
    if track == "sound" and not entry["audio"]:
        # 무음 영상은 화면만 집계한다. 필수 소리 자체가 없다고 보고한 경우에만 별도로 보류한다.
        require(method == "unavailable" and row["unverified"] == [] and refs
                and not set(row).intersection({"start_pts", "end_pts", "time_base", "photo_id"}))
        for ref in refs:
            sample = lookup(ref)
            require(sample["source"] == source and sample["sound"]["status"] == "no_stream")
        return {"range_id": name(row), "source": source, "track": track, "method": method,
                "reason": production.words(row["reason"], "reason"), "evidence": refs, "spans": []}
    require(entry[TRACKS[track]] and (method == "samples" if track == "picture" else
                                     method in UNHEARD | {"heard", "indirect", "mix"}))
    a, b = span_of(row, entry, track)
    scope = production.source_scope(task["inputs"]).get(source, {}).get(track, [])
    require(not subtract([[a, b]], pts(entry, track, scope)))
    holes = row["unverified"]
    require(isinstance(holes, list) and all(
        isinstance(piece, list) and len(piece) == 2 and all(type(v) is int for v in piece)
        and a <= piece[0] < piece[1] <= b for piece in holes))
    covered = []
    for ref in refs:
        sample = lookup(ref)
        require(sample["source"] == source)
        data = sample[track]
        if method in UNHEARD:
            continue
        require(data["status"] == "ok")
        if track == "picture":
            require(data["frames"] and (entry["kind"] == "still"
                    or any(a <= frame["at_pts"] < b for frame in data["frames"])))
            covered.extend(pts(entry, track, [[sample["from_ms"], sample["to_ms"]]]))
        else:
            require(data["levels"] and (method != "heard" or data.get("file") == "audio.wav"))
            covered.append(data["source_pts"])
    result = {"range_id": name(row), "source": source, "track": track, "evidence": refs,
              "method": method, "spans": [[a, b]] if method in UNHEARD else subtract([[a, b]], holes)}
    if method in UNHEARD:
        result["reason"] = production.words(row["reason"], "reason")
    else:
        require(not subtract([[a, b]], covered + holes))
    return result


def read_report(run, task, *, draft=False):
    """채택할 기록과 내부 초안의 근거를 같은 방식으로 대조한다."""
    home = f"{production.BASE}/{run}/{task['output']}"
    path = f"{home}/coverage.json"
    if not (inside(path, home).exists() if draft else path in task["outputs"]):
        return
    director = task["role"] == "director" and task["output"].startswith("revisions/")
    require(director or task["role"] in ("scout", "close_look"))
    raw = read_bytes(inside(path, home), "coverage.json")
    data = parse_json(raw, "coverage.json")
    require(not data.keys() - {"ranges", "decisions"}
            and isinstance(data.get("ranges"), list) and isinstance(data.get("decisions", []), list))
    book, record, cache = library.load_book(run), run_record(run)[1], {}

    def lookup(ref):
        if ref not in cache:
            result = evidence(run, task, ref, book=book, record=record)
            cache[ref] = result
        return cache[ref]

    try:
        rows = [observed(row, book, task, lookup) for row in data["ranges"]]
        existing = {row["range_id"] for past in record["tasks"]
                    for row in past.get("coverage", {}).get("ranges", [])}
        keys = {row["range_id"] for row in rows}
        require(len(keys) == len(rows) and keys.isdisjoint(existing))
        decisions = {}
        if data.get("decisions"):
            note = f"{home}/moments.md"
            require(director and (draft or note in task["outputs"])
                    and read_bytes(inside(note, home), "moments.md").strip())
            grants = production.source_scope([*task["inputs"], *production.leaned(task)])
            refs = {row["range_id"]: row for group in records(record)[0].values() for row in group}
            for item in data["decisions"]:
                key = name(item)
                require(key not in decisions and item["decision"] in ("keep", "drop"))
                if key not in keys:
                    require(key in refs)
                    ref = refs[key]
                    source, track = ref["source"], ref["track"]
                    require(library.current(book, source) and source in grants and ref["spans"])
                    entry = library.find(book, source.split("/")[0])
                    require(not subtract(ref["spans"], pts(entry, track, grants[source][track])))
                decisions[key] = {"decision": item["decision"],
                                  "reason": production.words(item["reason"], "reason")}
        return {"ranges": rows, "decisions": decisions, "sha256": digest(raw)}
    except (AttributeError, KeyError, TypeError, ValueError):
        raise WorkshopError("coverage.json의 구간과 판단 필드가 올바르지 않습니다.") from None


def seal(run, task):
    """유효한 결과를 인계할 때만 채택한다. 이후에는 배정 폴더의 수정 가능한 문장을 읽지 않는다."""
    if report := read_report(run, task):
        task["coverage"] = report


def records(record, draft=None):
    """현재 감독의 판단과 실제 인계한 관찰 범위만 집계한다."""
    groups, decisions = defaultdict(list), {}
    direction = next((a for a in record["approvals"] if a["approval"] == 1), None)
    selected = record.get("director") if direction else None
    limits = record["limits"]
    for task in record["tasks"]:
        report = task.get("coverage")
        if not report or task["state"] != "completed" or not task["adopted"] or task["expired"]:
            continue
        if (not limits["external"] or task["model"] in limits["models"]
                or task["model"].split()[0] in limits["models"]):
            continue
        if task["role"] == "director":
            if (not selected or task["session"] != selected
                    or task.get("direction") != stable_digest(direction)):
                continue
            decisions.update(report["decisions"])
        for row in report["ranges"]:
            groups[row["source"], row["track"]].append(row)
    if draft:
        decisions.update(draft["decisions"])
        for row in draft["ranges"]:
            groups[row["source"], row["track"]].append(row)
    return groups, decisions


def pieces(entry, track, exclusions, rows):
    """허용 구간을 모든 관찰 시작·끝 PTS에서 나눠 겹쳐 본 시간을 한 번만 센다."""
    blocked = [span for restriction in exclusions for span in pts(entry, track, restriction)]
    allowed = subtract(pts(entry, track, "all"), blocked)
    edges = {tick for row in rows for span in row["spans"] for tick in span}
    for begin, end in allowed:
        bounds = [begin, *sorted(k for k in edges if begin < k < end), end]
        for a, b in zip(bounds, bounds[1:]):
            present = [row for row in rows if any(c <= a and b <= d for c, d in row["spans"])]
            key = {"source": library.label(entry), "track": track}
            if entry["kind"] == "still":
                key["photo_id"] = library.label(entry)
            else:
                key.update(time_base=entry[TRACKS[track]]["time_base"], start_pts=a, end_pts=b)
            yield key, present


def conclusion(present, decisions):
    if not present:
        return "observation_required"
    methods = {row["method"] for row in present}
    judged = {row["method"] for row in present if row["range_id"] in decisions}
    if "heard" not in judged:
        if "unavailable" in methods:
            return "audio_unavailable"
        if "listen_required" in methods:
            return "listen_required"
    return None if judged else "decision_required"


def totals(record, book, changed=(), unreadable=(), *, draft=None):
    groups, decisions = records(record, draft)
    limits, excluded, failed = defaultdict(list), set(), {}
    for item in record["limits"]["sources"]:
        production.words(item.get("reason"), "reason")
        if item["ranges"] == "all" and "track" not in item:
            excluded.add(item["source"])
        for track in TRACKS:
            if item.get("track", track) == track:
                limits[item["source"], track].append(item["ranges"])
    for row in book["failures"]:
        if row["id"] not in excluded:
            failed[row["id"]] = row["reason"]
    pending, mix, allowed, completed = [], [], set(), defaultdict(list)
    complete = 0
    for item in book["sources"]:
        source, alias = library.label(item), item["id"]
        if not library.current(book, source):
            continue
        for track in TRACKS:
            if not item[TRACKS[track]]:
                reports = groups[source, track]
                if track == "sound" and reports and "all" not in limits[alias, track]:
                    pending.append({"source": source, "track": track, "reason": "audio_unavailable",
                                    "range_ids": [row["range_id"] for row in reports]})
                continue
            for key, present in pieces(item, track, limits[alias, track], groups[source, track]):
                allowed.add(source)
                reason = conclusion(present, decisions)
                if alias in failed:
                    reason = failed[alias]
                elif source in changed:
                    reason = "source_changed"
                elif source in unreadable:
                    reason = "source_unreadable"
                if reason:
                    pending.append({**key, "reason": reason,
                                    "range_ids": [row["range_id"] for row in present]})
                else:
                    complete += 1
                    completed[source, track].append([key.get("start_pts", 0), key.get("end_pts", 1)])
                    if any(row["method"] == "mix" and row["range_id"] in decisions for row in present):
                        mix.append(key)
    # 대체 파일의 길이를 알 수 없으면 항목 단위로만 남긴다. 복구하면 해당 트랙이 이 자리를 대신한다.
    known = {e["id"] for e in book["sources"] if library.current(book, library.label(e))}
    pending.extend({"source": alias, "reason": reason} for alias, reason in failed.items()
                   if alias not in known)
    blocked = sum(row["reason"] not in {"observation_required", "decision_required",
                                       "listen_required"} for row in pending)
    status = "blocked" if blocked or not allowed else "review" if pending else "ready"
    reason = ("source_changed" if changed else "source_unreadable" if unreadable else
              "inputs_unresolved" if failed else "no_usable_input" if not allowed else
              "audio_unavailable" if blocked else "coverage_incomplete" if pending else None)
    return {"status": status, "reason": reason, "total_ranges": complete + len(pending),
            "completed_ranges": complete, "pending_ranges": len(pending), "blocked_ranges": blocked,
            "pending": pending, "mix_checks": mix}, allowed, completed


def used_tracks(plan, low, high):
    """실제로 보이는 컷·오버레이의 원본 PTS와 들리는 클립·자막의 원본 소리 구간."""
    from . import edit
    edges = {n for item in (*plan.cuts, *plan.overlays) for n in (item.f0, item.f1)}
    edges |= edit.scene_edges(plan)
    bounds = [low, *sorted(n for n in edges if low < n < high), high]
    for a, b in zip(bounds, bounds[1:]):
        layers = edit.visible(plan, a) + [o for o in plan.overlays if o.f0 <= a < o.f1]
        for item in layers:
            span = [0, 1]
            if item.entry["kind"] != "still":
                clock = plan.guard.tracks(item.entry).pts
                picks = item.picks[a - item.f0:b - item.f0]
                span = [clock[min(picks)], clock[max(picks)] + 1]
            yield library.label(item.entry), "picture", span
    first, last = nearest(low / plan.fps * RATE), nearest(high / plan.fps * RATE)
    for clip in plan.clips:
        a, b = max(first, clip.s0), min(last, clip.s1)
        speech = [c.speech for c in plan.captions if c.audio == clip.id and c.f0 < high and low < c.f1]
        sound = pts(clip.entry, "sound", speech)
        if a < b:
            base = Fraction(clip.entry["audio"]["time_base"])
            shift = nearest(clip.begin * RATE) - clip.s0
            sound.append([math.floor(Fraction(a + shift, RATE) / base),
                          math.ceil(Fraction(b + shift, RATE) / base)])
        for span in overlap(sound, [clip.pts]):
            yield library.label(clip.entry), "sound", span


def scoped(run, record, task, plan, ranges):
    """전편 미결을 남겨 두고 요청한 편집 프레임에 필요한 근거만 판단한다. 초안을 채택하지 않는다."""
    if (not plan.balanced or task.get("profile") != "balanced" or task["expired"]
            or task["state"] not in ("assigned", "running") or task["session"] != record["director"]
            or not any(a["approval"] == 1 for a in record["approvals"])):
        raise WorkflowIssue("blocked", "inactive_director")
    production.require_active(record, task)
    book = library.load_book(run)
    draft = read_report(run, task, draft=True)
    result, _, completed = totals(record, book, draft=draft)
    missing, used = [], set()
    require(ranges)
    for a, b in ranges:
        require(type(a) is type(b) is int and 0 <= a < b <= plan.frames)
        for source, track, span in used_tracks(plan, a, b):
            used.add(source)
            if not library.current(book, source):
                raise WorkflowIssue("blocked", "source_changed")
            if subtract([span], completed[source, track]):
                missing.append((source, track, span))
    blocked = any(row["source"] in used and row["reason"] == "audio_unavailable"
                  and "start_pts" not in row for row in result["pending"])
    blocked |= any(row["reason"] not in ("observation_required", "decision_required", "listen_required")
                   and any(row["source"] == source and row.get("track") == track
                           and row.get("start_pts", 0) < b and a < row.get("end_pts", 1)
                           for source, track, (a, b) in missing)
                   for row in result["pending"])
    status = "blocked" if blocked else "review" if missing or not used else "ready"
    return {"status": status, "reason": None if status == "ready" else "coverage_incomplete",
            "pending": result["pending"], "sources": sorted(used)}


def report(run, record):
    """owner의 ledger 안에서 호출한다. 완결 직전에는 제외 판단을 포함한 허용 입력 전체를 다시 읽는다."""
    if not balanced(run) or not production.v8(record):
        raise WorkshopError("coverage는 계약 1.5에서만 씁니다.")
    book = library.load_book(run)
    result, allowed, _ = totals(record, book)
    result["hashing"] = None
    if not allowed or any(r["reason"] == "registration_pending" for r in result["pending"]):
        return result
    # 아직 조사 중인 작품은 파일이 사라졌거나 단서가 달라졌을 때만 먼저 확인한다.
    check = set(allowed) if result["status"] == "ready" else set()
    for entry in book["sources"]:
        source = library.label(entry)
        if source not in allowed or source in check:
            continue
        try:
            path = library.locate(run, entry["path"])
            with open_regular(path, "원본"):
                if not library.unchanged_hint(entry, path.stat()):
                    check.add(source)
        except (WorkshopError, OSError):
            check.add(source)
    if not check:
        return result
    try:
        result["hashing"] = production.recheck(run, record, check)
    except WorkflowIssue as issue:
        if issue.reason not in ("source_changed", "source_unreadable"):
            raise
        # recheck가 직전의 온전한 기록에 만료를 반영했다. ledger가 이전 상태로 덮어쓰지 않게 한다.
        record.update(run_record(run)[1])
        result, _, _ = totals(record, book, **issue.fields)
        result["hashing"] = record["metrics"]["hash"][-1]
    return result
