"""계약 1.5의 관찰 근거, 감독 판단과 허용한 원본 구간의 차이."""

import itertools
import math
import re
from collections import Counter, defaultdict
from fractions import Fraction

from . import library, production, samples
from .core import (
    RATE, WorkflowIssue, WorkshopError, balanced, digest, inside, nearest, now, parse_json,
    lock, open_regular, private_dir, read_bytes, run_dir, run_record, safe_name, stable_digest,
    direction_first, supports_story,
)
from .guard import merge, overlap, subtract

TRACKS = {"picture": "video", "sound": "audio"}
UNHEARD = {"listen_required", "unavailable"}


def receipts(run, task, *, create=False):
    key = stable_digest([task["id"], task["session"], task["request"]]) if task else "owner"
    if create:
        return private_dir(run, f"observations/{key}")
    base = f"{production.BASE}/{safe_name(run, 'RUN_ID')}/private/observations"
    return inside(f"{base}/{key}", base)


def register(run, task, result, metadata, bundle, output):
    """다른 후보가 재사용했는지, 얼마나 걸렸는지는 로컬에만 기록한다."""
    path = receipts(run, task, create=True) / f"{result['evidence_id']}.json"
    proof = {**metadata, "binding": stable_digest(result), "at": now()}
    samples.publish_observation(bundle, output, path, proof)


def _observation_record(run, task, evidence_id, *, book=None, record=None):
    """배정과 발급 기록을 확인한다. 이 단계의 시각 색인만으로는 표본을 재사용하지 않는다."""
    record = record or run_record(run)[1]
    live = production.pick(record, task["id"])
    if (not production.v8(record) or live["expired"] or not task["session"]
            or (live["state"] not in ("assigned", "running") and not live["adopted"])
            or any(live[key] != task[key] for key in ("session", "request", "inputs", "output"))):
        raise WorkshopError("관찰 배정이 만료되었습니다.")
    production.transport(record["limits"], task["model"], "해당 관찰 근거를 쓸 수 없습니다.")
    book = book or library.load_book(run)
    grants = production.source_scope(live["inputs"])
    current = _issued(run, live, evidence_id, record, book, grants)
    if live.get("sound_narrowings"):
        # A narrowed survey has no base. Even a picture-only sheet can depend on
        # a mixed receipt, possibly through multiple earlier --seen requests.
        visited = {evidence_id}
        todo = list(current[0]["picture"].get("references", {}))
        while todo:
            ref = todo.pop()
            if ref in visited:
                continue
            visited.add(ref)
            linked, _, _ = _issued(run, live, ref, record, book, grants)
            todo.extend(linked["picture"].get("references", {}))
    return current


def _issued(run, live, evidence_id, record, book, grants):
    if not isinstance(evidence_id, str) or not re.fullmatch("[a-f0-9]{32}", evidence_id):
        raise WorkshopError("관찰 근거 ID를 확인하세요.")
    home = f"{production.BASE}/{run}"
    if live:
        home += f"/{live['output']}"
    root = inside(f"{home}/observations/{evidence_id}", home)
    try:
        path = receipts(run, live) / f"{evidence_id}.json"
        receipt = samples.published_receipt(path, root)
        if receipt is None:
            raise WorkshopError("발급되지 않은 관찰입니다.")
        proof, result = samples.read_observation(receipt, root, "source")
    except (OSError, KeyError, TypeError, ValueError, WorkshopError):
        raise WorkshopError("이 배정에서 발급한 원본 관찰을 확인할 수 없습니다.") from None
    if not library.current(book, result["source"]):
        raise WorkshopError("관찰한 원본이 현재 판과 다릅니다.")
    entry = library.find(book, result["source"].split("/")[0])
    span = "all" if entry["kind"] == "still" else [[result["from_ms"], result["to_ms"]]]
    requested = {kind: [] if result[kind]["status"] == "not_requested" else span for kind in TRACKS}
    if live and requested["sound"] and any(production.barred({"sources": change["excluded"]}, entry, requested)
                                  for change in live.get("sound_narrowings", ())):
        raise WorkflowIssue("blocked", "excluded_sound_receipt")
    if production.barred(record["limits"], entry, requested):
        raise WorkshopError("사용자가 제한한 관찰 구간입니다.")
    if result["sound"].get("file"):
        require(live is not None)
        production.audio_route(live, live.get("audio_tool"))
        if supports_story(record):
            from . import listening
            listening.require(not requested["picture"] and result["sound"]["transcript"]["status"] == "not_requested")
            listening.authorize(record, live, entry, result["from_ms"], result["to_ms"])
    from .observe import within
    within(grants, entry, requested)
    return result, root, proof["files"]


def permitted_seen(run, record, task, seen, book):
    """Discard only stale tail references before deriving the replay key."""
    allowed = []
    for ref in seen:
        try:
            _observation_record(run, task, ref, book=book, record=record)
        except WorkflowIssue as error:
            if error.reason != "excluded_sound_receipt":
                raise
        else:
            allowed.append(ref)
    return allowed


def _verify_files(root, files):
    try:
        samples.verify_files(root, files)
    except (OSError, WorkshopError):
        raise WorkshopError("이 배정에서 발급한 원본 관찰을 확인할 수 없습니다.") from None


def evidence(run, task, evidence_id, *, book=None, record=None):
    """Resolve an assigned receipt or an explicitly shared initial owner observation."""
    if (record and task and direction_first(record) and task["role"] == "director"
            and isinstance(evidence_id, str) and evidence_id.startswith("owner-")):
        shared = (task.get("common") or {}).get("owner_refs", [])
        if task.get("profile") in ("balanced", "conform"):
            shared = {ref for prior in record["tasks"] if prior.get("profile") == "pilot"
                      and prior["adopted"] and not prior["expired"]
                      and prior["session"] == task["session"] == record.get("director")
                      for ref in prior["common"].get("owner_refs", [])}
        require(book is not None and isinstance(shared, (list, set)) and evidence_id in shared)
        production.transport(record["limits"], task["model"], "관찰 자료 사용이 제한됩니다.")
        result, root, files = _issued(run, None, evidence_id[6:], record, book,
                                      production.source_scope(task["inputs"]))
    else:
        result, root, files = _observation_record(run, task, evidence_id, book=book, record=record)
    _verify_files(root, files)
    return result


def picture_base(record, task):
    """직전 채택본의 같은 감독이 같은 조건으로 본 구간만 원본 참조 후보로 쓴다."""
    place = task["base"]
    row = record["edits"].get(place)
    if row and not row.get("expired") and place == "revisions/" + (record["latest_rev"] or ""):
        prior = production.pick(record, row["task"])
        if (prior["state"] == "completed" and prior["adopted"] and not prior["expired"]
                and prior["output"] == place and prior.get("coverage") and all(
                    prior.get(k) == task.get(k) for k in
                    ("role", "profile", "session", "model", "direction", "policy", "height"))):
            return prior
    raise WorkflowIssue("blocked", "invalid_picture_base")


def repeated_speech(run, record, book, task, rows):
    """Only shorten a transcript already covered by this Director's latest adopted edit."""
    if not task.get("base") or not any(row["sound"].get("content_id") for row in rows):
        return {}
    try:
        prior = picture_base(record, task)
    except WorkflowIssue:
        return {}
    index = {tag: ref for row in prior["coverage"]["ranges"]
             for tag, ref in row.get("speech_windows", {}).items()}
    grants = production.source_scope(task["inputs"])
    matches = {}
    for row in rows:
        sound = row["sound"]
        tag = sound.get("content_id")
        if (tag not in index or sound.get("shortfall_pts")
                or not sound["transcript"]["segments"]):
            continue
        # The sealed index is only a lookup hint. Confirm the original receipt and text.
        issued, root, files = _observation_record(run, prior, index[tag], book=book, record=record)
        if not all(issued[k] == row[k] for k in ("source", "from_ms", "to_ms")):
            continue
        # A former mixed bundle may include pictures outside today's explicit grant.
        picture = grants.get(row["source"], {}).get("picture", [])
        if (issued["picture"]["status"] != "not_requested" and picture != "all"
                and subtract([[row["from_ms"], row["to_ms"]]], picture)):
            continue
        original = issued["sound"]
        if (original.get("content_id") == tag and not original.get("file")
                and not original.get("shortfall_pts")
                and samples.summary(issued)["sound"]["transcript"] == sound["transcript"]):
            _verify_files(root, files)
            matches[tag] = index[tag]
    return matches


def picture_matches(run, task, entry, result, hashes, *, seen, previous, cache):
    """두 발급본에서 원본 판, PTS, PNG 바이트가 모두 일치하는 번호만 모음에서 뺀다."""
    frames, source = result["picture"]["frames"], library.label(entry)
    if not frames:
        return {}
    ticks = {f["at_pts"] if entry["kind"] != "still" else 0:
             (i, hashes[f["file"]]) for i, f in enumerate(frames, 1)}
    if len(ticks) != len(frames):
        raise WorkshopError("같은 시각에 원본 표본이 여러 장입니다.")
    candidates = [(task, ref, None) for ref in seen]
    if previous:
        for row in previous["coverage"]["ranges"]:
            if row["source"] != source or row["track"] != "picture" or row["method"] != "samples":
                continue
            allowed = {t for t in ticks if any(a <= t < b for a, b in row["spans"])}
            if not allowed:
                continue
            # Bounds come from the sealed observations, never the Director's report.
            # Older reports fall back to the signed-off observation times below.
            bounds = row.get("picture_windows")
            for i, ref in enumerate(row["evidence"]):
                if bounds is None or any(bounds[i][0] <= t < bounds[i][1] for t in allowed):
                    candidates.append((previous, ref, allowed))
    if not candidates:
        return {}
    record = run_record(run)[1]
    book = library.load_book(run)
    matches = defaultdict(list)
    for owner, ref, allowed in candidates:
        key = (owner["id"], ref)
        if key not in cache:
            issued, root, files = _observation_record(run, owner, ref, book=book, record=record)
            if issued["picture"]["status"] != "ok":
                raise WorkshopError("이미 본 화면은 유효한 화면 표본이 있는 근거만 지정하세요.")
            indexed = {0 if f["at_pts"] is None else f["at_pts"]: files[f["file"]]
                       for f in issued["picture"]["frames"]}
            cache[key] = (issued["source"], indexed, root, files)
        label, indexed, root, files = cache[key]
        if label != source:
            continue
        common_ticks = ticks.keys() & indexed.keys()
        if allowed is not None:
            common_ticks &= allowed
        if common_ticks and files is not None:
            _verify_files(root, files)
            cache[key] = (label, indexed, root, None)
        for tick in common_ticks:
            if ticks[tick][1] == indexed[tick]:
                matches[ref].append(ticks.pop(tick)[0])
    return {ref: sorted(indices) for ref, indices in matches.items()}


def shared_rows(record, task, book):
    """Resolve only explicitly named common observations inside this Director's grants."""
    common = task.get("common") or {}
    selected = common.get("range_ids", [])
    owners = common.get("owner_refs", [])
    for keys in (selected, owners):
        require(isinstance(keys, list) and all(isinstance(key, str) for key in keys)
                and len(keys) == len(set(keys)))
    rows = {row["range_id"]: row for group in records(record)[0].values() for row in group}
    grants = production.source_scope(task["inputs"])
    for key in selected:
        row = rows.get(key)
        require(row and row["method"] in ("samples", "indirect", "mix")
                and library.current(book, row["source"]) and row["source"] in grants)
        entry = library.find(book, row["source"].split("/")[0])
        require(not subtract(row["spans"], pts(entry, row["track"], grants[row["source"]][row["track"]])))
        yield row
    for ref in owners:
        require(ref.startswith("owner-"))
        sample = evidence(record["run"], task, ref, book=book, record=record)
        for track in TRACKS:
            if sample[track]["status"] != "ok":
                continue
            item = dict(range_id=f"{ref}-{track}", track=track, evidence=[ref])
            require(item["range_id"] not in rows)
            lookup = {ref: sample}.__getitem__
            yield observed(reviewed(item, book, lookup), book, task, lookup)


def common(run, first, second):
    """비교 직전에 두 후보의 실제 공통 자료와 내용을 대조한다. 배정별 파일명은 비교에서 제외한다."""
    if (first["id"] == second["id"] or not first.get("pair_id")
            or production.pilot_basis(first) != production.pilot_basis(second)):
        return False
    book, record = library.load_book(run), run_record(run)[1]

    def issued(task, pictures):
        found, seen = set(), defaultdict(list)
        for path in samples.published_receipts(run, task, receipts(run, task)):
            sample, root, files = _observation_record(run, task, path.stem, book=book, record=record)
            _verify_files(root, files)
            row = parse_json(read_bytes(path, "관찰 근거"), "관찰 근거")
            # 전사 실패 뒤에도 실제 발급된 화면과 음량은 쌍에 포함한다.
            material = {k: v for k, v in sample.items() if k not in ("sound", "evidence_id")}
            sound = {k: v for k, v in sample["sound"].items() if k != "transcript"}
            if (supports_story(record) and sample["picture"]["status"] == "ok"
                    and sample["sound"]["status"] == "not_requested"):
                # 발급 형식이 달라도 실제 원본·창·fps·시각·PTS·PNG는 모두 같아야 한다.
                picture = {k: v for k, v in sample["picture"].items() if k != "sheet"}
                pngs = {k: v for k, v in files.items() if k != "sheet.jpg"}
                content = stable_digest([material | {"picture": picture}, sample["sound"], pngs])
                found.add(content)
                pictures[content][row["sample"], files.get("sheet.jpg")] = (root, sample, row)
            else:
                found.add(stable_digest([material, sound, files]))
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
        if direction_first(record):
            for row in shared_rows(record, task, book):
                entry = library.find(book, row["source"].split("/")[0])
                base = Fraction(entry[TRACKS[row["track"]]].get("time_base", "1/1000"))
                seen[row["source"], base].extend(row["spans"])
                found.add(stable_digest(row))
        for moment in task["common"]["moments"]:
            spans = seen[moment["source_revision"], Fraction(moment["time_base"])]
            if not any(a <= moment["pts"] < b for a, b in spans):
                return set()
        return found

    a, b = defaultdict(dict), defaultdict(dict)
    left, right = issued(first, a), issued(second, b)
    if not left or left != right or a.keys() != b.keys():
        return False
    for content, issued_left in a.items():
        issued_right = b[content]
        if issued_left.keys() == issued_right.keys():
            continue
        if len(issued_left) != 1 or len(issued_right) != 1:
            return False
        plain, overview = next(iter(issued_left.values())), next(iter(issued_right.values()))
        if "sheet" in plain[1]["picture"]:
            plain, overview = overview, plain
        entry = library.find(book, plain[1]["source"].split("/")[0])
        if not samples.matching_sheet(run, record["limits"], entry, plain, overview):
            return False
    return True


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


def observed(row, book, task, lookup, *, owner=None):
    """관찰한 트랙 및 실제로 발급한 구간의 합집합 안에서만 미확인 부분을 뺀다."""
    source, track, method = row["source"], row["track"], row["method"]
    require(library.current(book, source) and track in TRACKS)
    if not owner or method != "heard":
        require(not {"return_refs", "note_ref"}.intersection(row))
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
    covered, windows = [], []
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
            times = [0] if entry["kind"] == "still" else [frame["at_pts"] for frame in data["frames"]]
            windows.append([min(times), max(times) + 1])
            covered.extend(pts(entry, track, [[sample["from_ms"], sample["to_ms"]]]))
        else:
            require(data["levels"] and (method != "heard" or data.get("file") == "audio.wav"))
            covered.append(data["source_pts"])
    result = {"range_id": name(row), "source": source, "track": track, "evidence": refs,
              "method": method, "spans": [[a, b]] if method in UNHEARD else subtract([[a, b]], holes)}
    if track == "sound" and method in ("indirect", "mix") and task.get("grant_basis"):
        speech = [lookup(ref)["sound"]["transcript"] for ref in refs]
        result["analyzed"] = bool(speech) and all(item["status"] == "ok" for item in speech)
        result["uncertain"] = any(not item.get("segments") for item in speech)
    if windows and task.get("profile") == "balanced":
        result["picture_windows"] = windows
    if owner and method == "heard":
        from . import listening
        stream = entry["audio"]["stream"]
        spans, events = listening.confirmed_spans(
            task, row, {ref: lookup(ref) for ref in refs}, owner=owner, stream=stream)
        result.update(spans=spans, events=events, stream=stream, time_base=row["time_base"],
                      note_ref=listening.reference(row["note_ref"]))
    if method in UNHEARD:
        result["reason"] = production.words(row["reason"], "reason")
    else:
        require(not subtract([[a, b]], covered + holes))
        if track == "sound" and task.get("profile") == "balanced":
            for ref in refs:
                sound = lookup(ref)["sound"]
                if (sound.get("content_id") and not sound.get("file") and not sound.get("shortfall_pts")
                        and sound["transcript"]["status"] == "ok" and sound["transcript"]["segments"]
                        and not subtract([sound["source_pts"]], result["spans"])):
                    result.setdefault("speech_windows", {})[sound["content_id"]] = ref
    return result


def reviewed(item, book, lookup):
    """같은 판단을 내린 한 트랙의 연속된 실측 범위만 줄여 적을 수 있다."""
    fields = {"range_id", "track", "evidence"}
    require(set(item) in (fields, fields | {"decision", "reason"}))
    refs, track = item["evidence"], item["track"]
    require(track in TRACKS and isinstance(refs, list) and refs and len(set(refs)) == len(refs))
    source = lookup(refs[0])["source"]
    entry = library.find(book, source.split("/")[0])
    spans = []
    for ref in refs:
        sample = lookup(ref)
        data = sample[track]
        require(sample["source"] == source and data["status"] == "ok")
        if track == "picture":
            spans.extend(pts(entry, track, [[sample["from_ms"], sample["to_ms"]]]))
        else:
            spans.append(data["source_pts"])
    joined = merge(spans)
    if len(joined) != 1:
        raise WorkflowIssue("review", "disjoint_review", range_id=name(item))
    row = {"range_id": name(item), "source": source, "track": track, "evidence": refs,
           "unverified": [], "method": "samples" if track == "picture" else "indirect"}
    if entry["kind"] == "still":
        row["photo_id"] = source
    else:
        row.update(start_pts=joined[0][0], end_pts=joined[0][1],
                   time_base=entry[TRACKS[track]]["time_base"])
    return row


def notes(raw, rows):
    """Link a heard range to one nonempty local section without copying its contents."""
    sections = defaultdict(list)
    current = None
    for line in raw.decode("utf-8").splitlines():
        heading = re.fullmatch(r"(#{1,6})\s+(.+)", line.strip())
        if heading:
            current = heading[2].strip() if heading[1] == "###" else None
            if current:
                sections[current].append(False)
        elif current and line.strip():
            sections[current][-1] = True
    for row in rows:
        if "note_ref" in row and sections[row["note_ref"]] != [True]:
            raise WorkflowIssue("review", "listening_note_required", range_id=row["range_id"])


def read_report(run, task, *, draft=False, hearing=False, record=None, book=None):
    """채택할 기록과 내부 초안의 근거를 같은 방식으로 대조한다."""
    home = f"{production.BASE}/{run}/{task['output']}"
    path = f"{home}/coverage.json"
    if not (inside(path, home).exists() if draft else path in task["outputs"]):
        return
    director = task["role"] == "director" and task["output"].startswith("revisions/")
    book, record, cache = book or library.load_book(run), record or run_record(run)[1], {}
    private = (production.selective(record) and record["brief"]["source_mode"] == "local"
               and task["role"] == "director" and task.get("profile") in ("pilot", "micro"))
    require(director or private or task["role"] in ("scout", "close_look"))
    raw = read_bytes(inside(path, home), "coverage.json")
    data = parse_json(raw, "coverage.json")
    require(not data.keys() - {"ranges", "decisions", "reviewed"}
            and isinstance(data.get("ranges"), list) and isinstance(data.get("decisions", []), list)
            and isinstance(data.get("reviewed", []), list))
    story = supports_story(record)
    owner = record["owner"] if story else None

    def lookup(ref):
        if ref not in cache:
            result = evidence(run, task, ref, book=book, record=record)
            cache[ref] = result
        return cache[ref]

    try:
        rows = [observed(row, book, task, lookup, owner=owner) for row in data["ranges"]
                if not hearing or row["method"] == "heard"]
        choices = [] if hearing else list(data.get("decisions", []))
        for item in ([] if hearing else data.get("reviewed", [])):
            rows.append(observed(reviewed(item, book, lookup), book, task, lookup, owner=owner))
            if "decision" in item:
                choices.append(item)
        if private:
            require(not choices and all(row["method"] in ("samples", "indirect", "mix") for row in rows))
        existing = {row["range_id"] for past in record["tasks"]
                    if not private and past.get("profile") not in ("pilot", "micro")
                    for row in past.get("coverage", {}).get("ranges", [])}
        keys = {row["range_id"] for row in rows}
        require(len(keys) == len(rows) and keys.isdisjoint(existing))
        decisions = {}
        result = {"ranges": rows, "decisions": decisions, "sha256": digest(raw)}
        if choices or story and any(row["method"] == "heard" for row in rows):
            note = f"{home}/moments.md"
            require(draft or note in task["outputs"])
            raw_notes = read_bytes(inside(note, home), "moments.md")
            require(raw_notes.strip())
            if story:
                notes(raw_notes, rows)
                result["notes_sha256"] = digest(raw_notes)
        if choices:
            require(director)
            grants = production.source_scope([*task["inputs"], *production.leaned(task)])
            refs = {row["range_id"]: row for group in records(record)[0].values() for row in group}
            refs.update({row["range_id"]: row for row in rows})
            for item in choices:
                key = name(item)
                require(key in refs and item["decision"] in ("keep", "drop"))
                decision = {"decision": item["decision"], "reason": production.words(item["reason"], "reason")}
                if story:
                    ref = refs[key]
                    source, track = ref["source"], ref["track"]
                    require(library.current(book, source) and source in grants and ref["spans"]
                            and ref["method"] not in UNHEARD)
                    entry = library.find(book, source.split("/")[0])
                    spans = ref["spans"]
                    if {"start_pts", "end_pts"}.intersection(item):
                        a, b = item["start_pts"], item["end_pts"]
                        require(entry["kind"] != "still" and type(a) is type(b) is int
                                and a < b and not subtract([[a, b]], spans))
                        spans = [[a, b]]
                    require(not subtract(spans, pts(entry, track, grants[source][track])))
                    decisions.setdefault(key, []).append(decision | {"spans": spans})
                    continue
                require(key not in decisions and not {"start_pts", "end_pts"}.intersection(item))
                if key not in keys:
                    require(key in refs)
                    ref = refs[key]
                    source, track = ref["source"], ref["track"]
                    require(library.current(book, source) and source in grants and ref["spans"])
                    entry = library.find(book, source.split("/")[0])
                    require(not subtract(ref["spans"], pts(entry, track, grants[source][track])))
                decisions[key] = decision
        return result
    except (AttributeError, KeyError, TypeError, ValueError):
        raise WorkshopError("coverage.json의 구간과 판단 필드가 올바르지 않습니다.") from None


def unchanged_report(run, task, report):
    home = f"{production.BASE}/{run}/{task['output']}"
    for field, name in (("sha256", "coverage.json"), ("notes_sha256", "moments.md")):
        if field in report and digest(read_bytes(inside(f"{home}/{name}", home), name)) != report[field]:
            raise WorkflowIssue("review", "coverage_changed")


def seal(run, task, *, report=None, submitted=False):
    """유효한 결과를 인계할 때만 채택한다. 이후에는 배정 폴더의 수정 가능한 문장을 읽지 않는다."""
    if not submitted:
        report = read_report(run, task)
    elif report:
        unchanged_report(run, task, report)
    if report:
        task["coverage"] = report


def records(record, draft=None):
    """현재 감독의 판단과 실제 인계한 관찰 범위만 집계한다."""
    groups, decisions = defaultdict(list), {}
    direction = next((a for a in record["approvals"] if a["approval"] == 1), None)
    selected = record.get("director") if direction else None
    limits = record["limits"]
    story = supports_story(record)

    def add_choices(report, index):
        if not story:
            decisions.update(report["decisions"])
            return
        for key, choices in report["decisions"].items():
            decisions.setdefault(key, []).extend(choice | {"revision": index} for choice in choices)

    for index, task in enumerate(record["tasks"]):
        report = task.get("coverage")
        if not report or task["state"] != "completed" or not task["adopted"] or task["expired"]:
            continue
        if (not limits["external"] or task["model"] in limits["models"]
                or task["model"].split()[0] in limits["models"]):
            continue
        if task["role"] == "director":
            if task.get("profile") in ("pilot", "micro"):
                continue
            if (not selected or task["session"] != selected
                    or task.get("direction") != stable_digest(direction)):
                continue
            add_choices(report, index)
        for row in report["ranges"]:
            if story and row["method"] == "heard":
                from . import listening
                if not listening.eligible(record, task):
                    continue
            groups[row["source"], row["track"]].append(row)
    if draft:
        add_choices(draft, len(record["tasks"]))
        for row in draft["ranges"]:
            groups[row["source"], row["track"]].append(row)
    return groups, decisions


def pieces(entry, track, exclusions, rows, decisions=None, extra=()):
    """허용 구간을 모든 관찰 시작·끝 PTS에서 나눠 겹쳐 본 시간을 한 번만 센다."""
    blocked = [span for restriction in exclusions for span in pts(entry, track, restriction)]
    allowed = subtract(pts(entry, track, "all"), blocked)
    edges = {tick for row in rows for span in row["spans"] for tick in span}
    if decisions:
        edges.update(tick for row in rows for choice in decisions.get(row["range_id"], ())
                     for span in choice["spans"] for tick in span)
    edges.update(tick for gap in extra for tick in gap)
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


def active_choices(present, decisions, a, b):
    active = [(choice, row["method"]) for row in present for choice in decisions.get(row["range_id"], ())
              if any(c <= a and b <= d for c, d in choice["spans"])]
    latest = max((choice["revision"] for choice, _ in active), default=None)
    return [(choice["decision"], method) for choice, method in active if choice["revision"] == latest]


def conclusion(present, decisions, *, active=None):
    if not present:
        return "observation_required"
    if active is not None:
        if not active:
            return "decision_required"
        if len({decision for decision, _ in active}) > 1:
            return "decision_conflict"
        return None
    methods = {row["method"] for row in present}
    judged = {row["method"] for row in present if row["range_id"] in decisions}
    if "heard" not in judged:
        if "unavailable" in methods:
            return "audio_unavailable"
        if "listen_required" in methods:
            return "listen_required"
    return None if judged else "decision_required"


def representative(parts, primary):
    """Report sampled decisions only. Unsampled tails never count as observed or heard."""
    first = next(parts, None)
    if first is None:
        return
    found = False
    for key, present in itertools.chain([first], parts):
        if present:
            found = True
            yield key, present
    if primary and not found:
        yield first


def totals(record, book, changed=(), unreadable=(), *, draft=None):
    groups, decisions = records(record, draft)
    draft_pending = False
    sparse = direction_first(record)
    story, gaps, inaccessible = supports_story(record), defaultdict(list), {}
    if story:
        from . import listening
        required = listening.scope(record, book, "balanced", [])
        if production.selective(record):
            from . import selection
            director = next((t for t in reversed(record["tasks"]) if t.get("profile") in ("balanced", "conform")
                             and not t["expired"] and t.get("listening_plans")
                             and t.get("session") == record.get("director")
                             and (t["adopted"] or t["state"] in ("assigned", "running"))), None)
            if not director and (record.get("brief") or {}).get("source_mode") == "local":
                for (source, stream), spec in required.items():
                    if stream is None:
                        inaccessible[source] = spec["reason"]
                    else:
                        gaps[source].extend((a, b, "listening_plan_required") for a, b in spec["spans"])
                required = {}
            if director:
                plan = selection.current(record, director, required)
                if record["brief"]["source_mode"] == "local":
                    # Progress reads only sealed reports. Adoption checks the submitted draft separately.
                    draft_pending = plan.get("draft_analysis") and not director["adopted"] and draft is None
                    if not draft_pending:
                        selection.check_analysis(record, book, director, required, plan, groups)
                    required = {}
                    missing_events = set(selection.pending_local(record, plan))
                    for event in plan["events"]:
                        if event["id"] in missing_events:
                            for part in event["parts"]:
                                gaps[part["source"]].append((part["start_pts"], part["end_pts"],
                                                             "local_playback_required"))
                else:
                    required = selection.required(plan)
        for gap in listening.summary(record, book, required, groups=groups)["pending"]:
            if "start_pts" in gap:
                gaps[gap["source"]].append((gap["start_pts"], gap["end_pts"], gap["reason"]))
            else:
                inaccessible[gap["source"]] = gap["reason"]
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
            unavailable = inaccessible.get(source) if track == "sound" else None
            if unavailable:
                pending.append({"source": source, "track": track, "reason": unavailable})
                allowed.add(source)
                continue
            missing = gaps[source] if track == "sound" else []
            parts = pieces(item, track, limits[alias, track], groups[source, track],
                           decisions if story else None, [(a, b) for a, b, _ in missing])
            if sparse and not missing and alias not in failed and source not in changed and source not in unreadable:
                primary = track == "picture" or not item["video"] or not subtract(
                    pts(item, "picture", "all"),
                    [span for r in limits[alias, "picture"] for span in pts(item, "picture", r)])
                parts = representative(parts, primary)
            for key, present in parts:
                allowed.add(source)
                a, b = key.get("start_pts", 0), key.get("end_pts", 1)
                reason = next((why for c, d, why in missing if c <= a and b <= d), None)
                active = active_choices(present, decisions, a, b) if story else None
                reason = reason or conclusion(present, decisions, active=active)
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
                    if (any(method == "mix" for _, method in active) if story else
                            any(row["method"] == "mix" and row["range_id"] in decisions for row in present)):
                        mix.append(key)
    # 대체 파일의 길이를 알 수 없으면 항목 단위로만 남긴다. 복구하면 해당 트랙이 이 자리를 대신한다.
    known = {e["id"] for e in book["sources"] if library.current(book, library.label(e))}
    pending.extend({"source": alias, "reason": reason} for alias, reason in failed.items()
                   if alias not in known)
    blocked = sum(row["reason"] not in {"observation_required", "decision_required",
                                       "decision_conflict", "listen_required", "listening_plan_required", "local_playback_required"} for row in pending)
    status = "blocked" if blocked or not allowed else "review" if pending or draft_pending else "ready"
    reason = ("source_changed" if changed else "source_unreadable" if unreadable else
              "inputs_unresolved" if failed else "no_usable_input" if not allowed else
              "audio_stream_scope" if "audio_stream_scope" in inaccessible.values() else
              "audio_unavailable" if blocked else "draft_analysis" if draft_pending else
              "coverage_incomplete" if pending else None)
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
            if (not overlap([span], completed[source, track]) if direction_first(record)
                    else subtract([span], completed[source, track])):
                missing.append((source, track, span))
    blocked = any(row["source"] in used and row["reason"] in ("audio_unavailable", "audio_stream_scope")
                  and "start_pts" not in row for row in result["pending"])
    blocked |= any(row["reason"] not in ("observation_required", "decision_required", "listen_required", "listening_plan_required", "local_playback_required",
                                        "decision_conflict")
                   and any(row["source"] == source and row.get("track") == track
                           and row.get("start_pts", 0) < b and a < row.get("end_pts", 1)
                           for source, track, (a, b) in missing)
                   for row in result["pending"])
    status = "blocked" if blocked else "review" if missing or not used else "ready"
    return {"status": status, "reason": None if status == "ready" else "coverage_incomplete",
            "pending": result["pending"], "sources": sorted(used)}


def progress(run):
    """A ledger summary cannot attest to the current files or make a preview ready."""
    with lock(run_dir(run), wait=True):
        record = production.read_ledger(run, owned=True)
        if not production.v8(record):
            raise WorkshopError("coverage는 계약 1.5에서만 씁니다.")
        result, _, _ = totals(record, library.load_book(run))
    pending = result.pop("pending")
    result["mix_count"] = len(result.pop("mix_checks"))
    result["pending_by_reason"] = dict(Counter(row["reason"] for row in pending))
    result.update(progress_only=True, verified=False, hashing=None)
    if result["status"] == "ready":
        result.update(status="review", reason="coverage_verification_required")
    return result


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
