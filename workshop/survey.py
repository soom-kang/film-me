"""허용된 조사 구간을 작은 페이지로 처리한다. 각 창은 observe와 같은 발급 절차를 거친다."""

import itertools
import sys
from types import SimpleNamespace

from . import edit_samples, library, observe, production, protected, render
from .core import (
    Busy, ExecutionError, WorkflowIssue, WorkshopError, digest, direct_record, lock, run_dir, safe_name,
    stable_digest,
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


def source_windows(args, batch):
    # Sound boundaries never move the picture grid. Combine only identical requests.
    grants = production.source_scope(batch.task["inputs"])
    for alias in args.sources:
        entry = batch.entries[alias]
        given = grants[library.label(entry)]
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
        size = 30000 if args.no_picture else min(30000, 48000 // args.fps)
        batch = SimpleNamespace(task=task, limits=record["limits"], plan=None, size=size,
                                refs=observe.references(args, record, task), skipped=[])
        if args.edit:
            target, _ = observe.observation_target(args, directory, record, task)
        else:
            grants = production.source_scope(task["inputs"])
            allowed = {label.partition("/")[0] for label in grants}
            batch.entries = observe.inputs(args.run, record, task, library.load_book(args.run))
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
    inputs = (["edit", digest(target.data), task.get("snapshot"), args.from_ms, args.to_ms] if args.edit
              else [[name, library.identity(batch.entries[name])] for name in args.sources])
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


def compact(rows, args):
    """모음 경로를 ID로 한 번만 표시한다. 소리 누락과 복구한 연결점은 숨기지 않는다."""
    columns = ["id", "from_ms", "to_ms", "picture", "referenced", "sound"]
    if not args.edit:
        columns.insert(1, "source")
    result = {"columns": columns, "windows": [], "clock": rows[0]["clock"],
              "fps": None if args.no_picture else args.fps}
    if args.edit:
        result.update(rev=rows[0]["rev"], face_preview=rows[0].get("face_preview"))
    for item in rows:
        picture, sound = item["picture"], item["sound"]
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
            if sound["transcript"]["status"] != "not_requested":
                track["transcript"] = sound["transcript"]
        row.extend([item["from_ms"], item["to_ms"], count, picture.get("referenced", 0), track])
        result["windows"].append(row)
        if item.get("recovered_segments"):
            result.setdefault("recovered_segments", []).extend(item["recovered_segments"])
        if "segment_frames" in picture:
            result["segment_frames"] = result.get("segment_frames", 0) + picture["segment_frames"]
    return result


def collect(args):
    """Do not resubmit completed windows after a local failure. Never print stale media on error."""
    batch, selected = page(args)
    rows = []
    for index, item in enumerate(selected[:PAGE], args.offset):
        current = {"page_offset": args.offset, "offset": index, "cursor": batch.cursor,
                   "interval_ms": [item.from_ms, item.to_ms],
                   "completed": [r["path"] for r in rows]}
        if batch.skipped and not args.offset:
            current["skipped"] = batch.skipped
        try:
            rows.append(observe.collect(item, batch=batch))
        except WorkflowIssue as error:
            error.fields.update(current)
            raise
        except Busy:
            raise WorkflowIssue("unknown", "request_in_progress", **current) from None
        except ExecutionError as error:
            raise WorkflowIssue("failed", "local_execution", **current, retryable=False,
                                message=str(error)) from None
        except OSError as error:
            raise WorkflowIssue("failed", "local_io", **current, errno=error.errno,
                                retryable=error.errno in (4, 11, 35, 60)) from None
        except WorkshopError as error:
            raise WorkflowIssue("blocked", "survey_stopped", **current, message=str(error)) from None
        except Exception as error:
            # Match the CLI's last-resort failure without losing the completed windows.
            raise WorkflowIssue("failed", type(error).__name__, **current, retryable=False) from None
    result = compact(rows, args) if args.compact else {"windows": rows}
    if batch.skipped and not args.offset:
        result["skipped"] = batch.skipped
    return {**result, "cursor": batch.cursor,
            "next_offset": args.offset + PAGE if len(selected) > PAGE else None}
