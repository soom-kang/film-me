"""허용된 조사 구간을 작은 페이지로 처리한다. 각 창은 observe와 같은 발급 절차를 거친다."""

import itertools
import sys
from types import SimpleNamespace

from . import coverage, edit_samples, library, observe, production, protected, render
from .core import (
    Busy, ExecutionError, WorkflowIssue, WorkshopError, digest, direct_record, lock, run_dir, safe_name,
    review_first, stable_digest,
)
from .guard import extent, overlap

PAGE = 12


def windows(start, end, size, *, seam=0):
    """소리의 리샘플링 경계에서만 같은 허용 범위 안으로 조금 겹친다."""
    while start < end:
        stop = min(start + size, end)
        yield start, stop
        if stop == end:
            break
        start = stop - seam


def representative_windows(spans, sound):
    """Sample on the permitted clock without crossing an excluded gap."""
    length = sum(b - a for a, b in spans)
    count = 3 if length > 30000 else 1
    for index in range(count):
        point = length * (2 * index + 1) // (2 * count)
        for start, end in spans:
            if point < end - start:
                width = min(end - start, 3000 if sound else 1000)
                left = min(end - width, start + max(0, point - width // 2))
                yield left, left + width
                break
            point -= end - start


def source_windows(args, batch):
    # Sound boundaries never move the picture grid. Combine only identical requests.
    for alias in args.sources:
        entry = batch.entries[alias]
        given = batch.grants[library.label(entry)]
        tracks = {}
        for kind, stream in (("picture", "video"), ("sound", "audio")):
            if (args.no_picture if kind == "picture" else not args.sound):
                continue
            scope = given[kind]
            if not scope or not entry[stream]:
                continue
            span = extent(entry, kind)
            if entry["kind"] == "still" and scope != "all":
                raise WorkshopError("사진 관찰에는 전체 화면 배정이 필요합니다.")
            spans = [span] if scope == "all" else overlap([span], scope)
            if args.representative:
                spans = representative_windows(spans, kind == "sound")
            for start, end in spans:
                for key in windows(start, end, batch.size, seam=2 if kind == "sound" else 0):
                    tracks.setdefault(key, set()).add(kind)
        if not tracks:
            raise WorkshopError(f"{alias}에 요청한 트랙의 관찰 가능 구간이 없습니다.")
        for (a, b), kinds in sorted(tracks.items()):
            yield SimpleNamespace(**(vars(args) | {
                "source": alias, "from_ms": a, "to_ms": b, "no_picture": "picture" not in kinds,
                "sound": "sound" in kinds, "transcribe": args.transcribe and "sound" in kinds}))


def edit_windows(args, batch):
    """Align most joins with the full render so its guarded segments can be used again."""
    plan = batch.plan
    if args.to_ms > plan.frames * 40:
        raise WorkshopError("편집의 길이를 벗어납니다.")
    start, end = args.from_ms, args.to_ms
    edges = [b * 40 for _, b in render.spans(plan, 0, plan.frames) if start < b * 40 < end]
    edges.append(end)
    index = 0
    while start < end:
        stop = min(start + batch.size, end)
        while index < len(edges) and edges[index] <= stop:
            index += 1
        if index and edges[index - 1] > start:
            stop = edges[index - 1]
        yield SimpleNamespace(**(vars(args) | {"source": None, "from_ms": start, "to_ms": stop}))
        start = stop


def page(args):
    if not 1 <= args.fps <= 24 or not 0 <= args.offset <= sys.maxsize - PAGE - 1 or (
            not args.sound and (args.no_picture or args.transcribe)):
        raise WorkshopError("survey의 fps, offset과 소리 요청을 확인하세요.")
    if args.edit:
        if args.from_ms is None or args.to_ms is None or not 0 <= args.from_ms < args.to_ms:
            raise WorkshopError("편집 조사에는 0ms부터의 유효한 시작과 끝이 필요합니다.")
    elif (args.from_ms is not None or args.to_ms is not None
          or (args.sources and len(set(args.sources)) != len(args.sources))):
        raise WorkshopError("원본 조사는 중복 없는 ID 목록으로 요청합니다. 지정 구간은 observe를 쓰세요.")
    with lock(run_dir(args.run), wait=True):
        directory, record = direct_record(args.run)
        task = observe.assignment(args, record)
        if not production.v8(record) or not task:
            raise WorkshopError("survey는 계약 1.5의 연결한 작업에서만 씁니다.")
        if args.representative and (not review_first(record) or args.edit or args.fps != 1
                                    or args.transcribe or args.sound != args.no_picture):
            raise WorkshopError("--representative는 1.8~1.10 local selective 원본 화면 또는 --no-picture --sound 전용입니다.")
        if args.compare and (not args.compact or task.get("profile") != "balanced"
                             or task["role"] != "director" or task["session"] != record["director"]):
            raise WorkshopError("--compare는 선택된 본편 감독의 survey --compact에만 씁니다.")
        size = 30000 if args.no_picture else min(30000, 48000 // args.fps)
        batch = SimpleNamespace(task=task, owner=record["owner"], limits=record["limits"],
                                catalog={}, entries=None, plan=None, size=size,
                                grants=production.source_scope(task["inputs"]), skipped=[])
        if args.edit:
            target, _ = observe.observation_target(args, directory, record, task, batch=batch)
            batch.entries = target.used
        else:
            grants = batch.grants
            allowed = {label.partition("/")[0] for label in grants}
            book = library.load_book(args.run, page=batch.catalog)
            batch.entries = observe.inputs(args.run, record, task, book, batch=batch)
            if args.assigned:
                args.sources = []
                for label, grant in grants.items():
                    alias = label.partition("/")[0]
                    entry = batch.entries[alias]
                    if ((not args.no_picture and grant["picture"] and entry["video"])
                            or (args.sound and grant["sound"] and entry["audio"])):
                        args.sources.append(alias)
                    else:
                        batch.skipped.append(alias)
                if not args.sources:
                    raise WorkflowIssue("blocked", "survey_stopped", skipped=batch.skipped,
                                        message="현재 배정에 요청한 트랙이 없습니다.")
            if any(safe_name(s, "원본 ID") not in allowed for s in args.sources):
                raise WorkshopError("배정받은 원본 ID만 지정하세요.")
        batch.refs = observe.references(args, record, task, book=batch.catalog["book"])
    inputs = (["edit", digest(target.data), task.get("snapshot"), args.from_ms, args.to_ms] if args.edit
              else [[name, library.identity(batch.entries[name])] for name in args.sources])
    if args.representative:
        inputs.append(["representative-v1"])
    if batch.refs:
        inputs.append(["reference", batch.refs.key])
    batch.cursor = stable_digest(["edit-survey-v1" if args.edit else "survey-v1",
                                  args.run, args.task, task["request"], task["session"],
                                  batch.limits, inputs, size, args.fps, args.no_picture, args.sound,
                                  args.transcribe])[:32]
    if (args.offset or args.cursor is not None) and args.cursor != batch.cursor:
        raise WorkflowIssue("blocked", "survey_changed", message="처음과 같은 조사 조건과 cursor가 필요합니다.")
    if args.edit:
        from . import profiles
        with protected.working(args.run, task["output"].split("/")[0], target.directory):
            batch.target = target
            batch.tools = protected.tools()
            batch.plan = protected.open_direct(args.run, target.directory, target.data)
            protected.heed(batch.plan, lambda entry, wanted: observe.within(target.scope, entry, wanted))
            batch.face_preview = (None if args.no_picture else
                                  profiles.observe_masks(args.run, record, task, batch.plan))
            batch.edit_key = edit_samples.page_key(batch, not args.no_picture)
    sequence = edit_windows(args, batch) if args.edit else source_windows(args, batch)
    selected = list(itertools.islice(sequence, args.offset, args.offset + PAGE + 1))
    if not selected:
        raise WorkshopError("조사 범위와 다음 창의 offset을 확인하세요.")
    return batch, selected


def compact(rows, args, repeated):
    """모음 경로를 ID로 한 번만 표시한다. 소리 누락과 복구한 연결점은 숨기지 않는다."""
    columns = ["id", "from_ms", "to_ms", "picture", "referenced", "sound"]
    if not args.edit:
        columns.insert(1, "source")
    if args.compare:
        columns.append("picture_content_id")
    result = {"columns": columns, "windows": [], "clock": rows[0]["clock"],
              "fps": None if args.no_picture else args.fps}
    if args.edit:
        result.update(rev=rows[0]["rev"], face_preview=rows[0].get("face_preview"))
    for item in rows:
        picture, sound = item["picture"], item["sound"]
        if item.get("capture_hint"):
            result.setdefault("capture_hints", {})[item["source"]] = item["capture_hint"]
        key = item["path"].split("/")[-1]
        row = [key] if args.edit else [key, item["source"]]
        count = picture["count"] if picture["status"] == "ok" else picture["status"]
        track = sound["status"]
        if track != "not_requested":
            track = {k: v for k, v in sound.items() if k not in (
                "peak_rms_dbfs_1s", "transcript", "content_id")}
            if sound.get("peak_rms_dbfs_1s"):
                track["peak_rms_dbfs"] = max(
                    (v for v in sound["peak_rms_dbfs_1s"] if v is not None), default=None)
            speech = sound["transcript"]
            tag = sound.get("content_id")
            if args.compare and tag:
                track["content_id"] = tag
            if tag in repeated:
                track["transcript"] = {"status": speech["status"], "same_as": repeated[tag],
                                       "segment_count": len(speech["segments"])}
            elif speech["status"] != "not_requested":
                track["transcript"] = speech
        row.extend([item["from_ms"], item["to_ms"], count, picture.get("referenced", 0), track])
        if args.compare:
            row.append(picture.get("content_id"))
        result["windows"].append(row)
        if item.get("recovered_segments"):
            result.setdefault("recovered_segments", []).extend(item["recovered_segments"])
        if "segment_frames" in picture:
            result["segment_frames"] = result.get("segment_frames", 0) + picture["segment_frames"]
    return result


def needs_replan(error, item, batch):
    # The reader can detect a replacement before the CLI updates the source register.
    if isinstance(error, WorkflowIssue) and error.reason == "source_changed":
        return True
    try:
        with lock(run_dir(item.run), wait=True):
            _, record, task = observe.binding(item, batch=batch)
            library.load_book(item.run, page=batch.catalog)
            if task["base"] and production.edit_bytes(item.run, task["base"]) != batch.base_data:
                raise WorkshopError("기준 편집이 바뀌었습니다.")
            if item.edit:
                protected.same_edit(batch.target.directory, batch.plan)
                protected.same_tools(batch.tools)
            if batch.refs and batch.refs.prior and coverage.picture_base(record, task) != batch.refs.prior:
                raise WorkshopError("기준 판이 바뀌었습니다.")
    except (WorkshopError, OSError, KeyError, TypeError, ValueError):
        return True
    return False


def interruption(error, item, batch, current):
    """Preserve recovery offsets, but never return paths for an invalidated page."""
    if needs_replan(error, item, batch):
        current.update(replan_required=True, completed_count=len(current["completed"]), completed=[])
    if isinstance(error, WorkflowIssue):
        error.fields.update(current)
        return error
    if isinstance(error, Busy):
        return WorkflowIssue("unknown", "request_in_progress", **current)
    if isinstance(error, ExecutionError):
        return WorkflowIssue("failed", "local_execution", **current, retryable=False, message=str(error))
    if isinstance(error, OSError):
        return WorkflowIssue("failed", "local_io", **current, errno=error.errno,
                             retryable=error.errno in (4, 11, 35, 60))
    if isinstance(error, WorkshopError):
        reason = "survey_changed" if current.get("replan_required") else "survey_stopped"
        return WorkflowIssue("blocked", reason, **current, message=str(error))
    return WorkflowIssue("failed", type(error).__name__, **current, retryable=False)


def collect(args):
    """Do not resubmit completed windows after a local failure. Never print stale media on error."""
    batch, selected = page(args)
    rows, repeated = [], {}
    current = {"page_offset": args.offset, "cursor": batch.cursor, "completed": []}
    if batch.skipped and not args.offset:
        current["skipped"] = batch.skipped
    try:
        for index, item in enumerate(selected[:PAGE], args.offset):
            current.update(offset=index, interval_ms=[item.from_ms, item.to_ms])
            rows.append(observe.collect(item, batch=batch))
            current["completed"].append(rows[-1]["path"])
        # On a final check failure reopen the same page, never skip to the next page.
        current.update(offset=args.offset, phase="page_check",
                       interval_ms=[selected[0].from_ms, item.to_ms] if args.edit else None)
        with lock(run_dir(args.run), wait=True):
            target, record, book = observe.observation_state(item, batch=batch)
            library.assert_current(args.run, batch.entries.values())
            if batch.refs and batch.refs.prior and coverage.picture_base(record, batch.task) != batch.refs.prior:
                raise WorkshopError("표본을 참조한 기준 판이 달라졌습니다.")
            if args.edit:
                if batch.target != target or batch.tools != protected.tools():
                    raise WorkshopError("묶음 관찰 중 편집이나 도구가 바뀌었습니다.")
                protected.unchanged(target.directory, batch.plan)
            elif args.compare and args.transcribe:
                repeated = coverage.repeated_speech(args.run, record, book, batch.task, rows)
        result = compact(rows, args, repeated) if args.compact else {"windows": rows}
    except Exception as error:
        raise interruption(error, item, batch, current) from None
    if batch.skipped and not args.offset:
        result["skipped"] = batch.skipped
    return {**result, "cursor": batch.cursor,
            "next_offset": args.offset + PAGE if len(selected) > PAGE else None}
