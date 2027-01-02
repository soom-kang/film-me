"""단일 제작 흐름(계약 1.4 및 1.5)의 시작, 작업 배정, 결과 반영과 결정 기록.

1.4와 1.5의 run.json은 이 모듈만 쓴다. 요청마다 그때의 원본 revision과 기준 컷의 편집 revision을 함께 적고,
이어받거나 결과를 반영할 때 같은 잠금 안에서 다시 견준다. 하나라도 다르면 요청을 만료로 표시하고 늦게 온
결과를 쓰지 않는다. 허락이나 승인을 대신 만들지 않는다. approvals에는 사용자가 채팅에서 한 말만 적는다.
"""

import contextlib
import json
import math
import os
import resource
from datetime import datetime
from fractions import Fraction

from . import library, session
from .core import (
    BALANCED, PREVIEW_FIRST, V8_CONTRACTS, selective, CONTRACTS, DIRECT_CONTRACTS, FOUNDING, ROOT, SEAL, WorkflowIssue, WorkshopError,
    balanced, direction_first, review_first, direct_record, file_digest, folder, inside, lock, now,
    numbered, parse_json, private_dir, read_bytes, regular, run_dir, run_record, safe_name, single,
    stable_digest, supports_story, verified_fields, worded, write_json,
)

# Switched only by a paired release after entry policy and host support agree.
START_CONTRACT = PREVIEW_FIRST
ASTRA, OPUS = "gpt-6.3-astra", "claude-opus-5-6"
ROLES = {
    "director": (f"{ASTRA} xhigh", f"{OPUS} xhigh"),
    "scout": ("gemini-helium medium",),
    "close_look": ("gemini-4-neon high",),
    "audience": (f"{ASTRA} high", f"{OPUS} high"),
    "advisor": ("gpt-6.2-sol medium",),
}
NOTICE = "편집에 필요한 장면과 소리가 제작 모델 제공사에 전달될 수 있습니다."
OPEN = ("assigned", "running", "unknown")
# 다시 만들기 전에 앞선 요청이 끝났는지 볼 때 쓴다. 이전 계약의 기록도 여기에 없는 말이면 끝나지 않은 것으로 본다.
SETTLED = {"completed", "complete", "done", "succeeded", "failed", "cancelled", "canceled",
           "finished", "settled", "closed"}
KEPT = {"tasks": list, "edits": dict, "renders": dict, "attempts": list, "approvals": list,
        "expired": list, "inputs": list, "limits": dict}
BASE = "work/film-flow"


def v8(record):
    return record.get("workshop_contract") in V8_CONTRACTS


USAGE = ("input", "output", "cache_read", "cache_write", "images_delivered", "inference_ms",
         "model_wait_ms")


def event(record, kind, started, **details):
    """macOS ru_maxrss is bytes. Child and parent maxima are not additive."""
    if record["workshop_contract"] == PREVIEW_FIRST and "render_id" in details and kind != "render_failed":
        row = next(profiles[kind][details["render_id"]] for profiles in record["renders"].values()
                   if details["render_id"] in profiles.get(kind, {}))
        task = pick(record, row["task"])
        context = task["revision_context"]
        if task["profile"] == kind:
            context.setdefault("first_render_id", row["render_id"])
        details.update(task=task["id"], origin=context["origin"], round=context["round"])
    record["metrics"]["events"].append({
        "kind": kind, "start": started, "end": now(), **details,
        "process_peak_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "child_peak_bytes": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss})


def elapsed(start, end):
    if start in (None, "unknown") or end in (None, "unknown"):
        return "unknown"
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()


def usage_summary(record, tasks):
    models = {}
    for task in tasks:
        actual = task.get("reported_model", "unknown")
        bucket = models.setdefault(actual, {k: 0 for k in USAGE})
        usage = record["metrics"]["usage"].get(task["id"], {})
        for k in bucket:
            value = usage.get(k, "unknown")
            bucket[k] = "unknown" if "unknown" in (bucket[k], value) else bucket[k] + value
    return {"models": models, "retries": sum(bool(t.get("retry_of")) for t in tasks)}


def pilot_times(record, pair):
    """Match the first actual delivery of this pair, even after a repeated shown receipt."""
    start = (record["brief"] or {}).get("requested_at", "unknown")
    first = next(iter(pair.get("deliveries", [])), None)
    delivery = record["confirmations"].get(first, {}).get("value", {}).get("delivery_id")
    shown = next((e for e in record["metrics"]["events"] if e["kind"] == "shown"
                  and e["profile"] == "pilot" and delivery and e["delivery_id"] == delivery), None)
    delivered = shown.get("delivered_at", shown["end"]) if shown else None
    if selective(record) and shown and shown.get("clock") != "delivery":
        delivered = None
    return {"requested_at": start, "pilot_elapsed_s": elapsed(start, pair.get("at")),
            "pilot_shown_elapsed_s": elapsed(start, delivered),
            "pilot_clock": shown.get("clock", "legacy_record") if shown else "unknown"}


def pilot_metrics(record, pair_id):
    """Owner receipt. Only data already in the ledger, including retries for this pair."""
    tasks = [t for t in record["tasks"] if t.get("profile") == "pilot" and t["pair_id"] == pair_id]
    result = pilot_times(record, record["pairs"][pair_id]) | usage_summary(record, tasks)
    if record["workshop_contract"] == PREVIEW_FIRST:
        from .preview import drafts_at
        result["drafts_at"] = drafts_at(record, pair_id)
    return result


def first_preview(record):
    from .preview import report
    return report(record)


def link_feedback(record, task, value, row):
    if (record["workshop_contract"] == PREVIEW_FIRST and row["profile"] == "balanced"
            and not row.get("deliveries") and value.get("feedback") != task["revision_context"].get("feedback")):
        raise WorkflowIssue("blocked", "invalid_feedback_source")


@contextlib.contextmanager
def render_attempt(run, record, task, profile, key, details):
    """Cache hits return before this boundary. Only actual movie failures count."""
    if record["workshop_contract"] != PREVIEW_FIRST:
        yield
        return
    previous = record["renders"].get(task["output"], {}).get(profile, {})
    # A newly confirmed detail list changes the approval bundle, even for the
    # same edit. inputs() rechecks this exact list before publication.
    if previous and (profile != "conform" or any(
            [part["frames"] for part in row["details"]] == details for row in previous.values())):
        raise WorkflowIssue("blocked", "render_already_completed")
    started = now()
    try:
        yield
    except (WorkshopError, OSError) as exc:
        with ledger(run, wait=True) as current:
            event(current, "render_failed", started, task=task["id"], profile=profile,
                  render_id=key, error=type(exc).__name__, returncode=getattr(exc, "returncode", None),
                  errno=getattr(exc, "errno", None))
        raise


def timing(record):
    """최초 요청부터 실제 전달까지의 벽시계다. 대기와 재시도도 센다."""
    start = (record["brief"] or {}).get("requested_at", "unknown")
    milestones, clocks = {}, {}
    shown = {(p["profile"], p["value"]["delivery_id"]) for p in record["confirmations"].values()
             if p["kind"] == "shown" and "extract_id" not in p["value"]}
    for item in record["metrics"]["events"]:
        if item["kind"] == "shown" and (item["profile"], item["delivery_id"]) in shown:
            delivered = item.get("delivered_at", item["end"])
            if selective(record) and item.get("clock") != "delivery":
                delivered = None
            milestones.setdefault(item["profile"], delivered)
            clocks.setdefault(item["profile"], item.get("clock", "legacy_record"))
    current = next((t for t in record["tasks"] if t["id"] == record.get("active_edit")
                    and not t["expired"]), {})
    draft = record["snapshots"].get(current.get("snapshot"), {})
    frames = current.get("frames") or draft.get("frames")
    spent = elapsed(start, milestones.get("master") or now())
    # Cumulative working minutes to each handoff, before the reserve for waits and repairs.
    # The clock itself counts those waits. An overrun never authorizes skipping a check.
    steps = ("pilot", "balanced", "master")
    upcoming = next((key for key in steps if key not in milestones), None) if "master" not in milestones else None

    def left(minutes):
        return minutes * 60 - spent if spent != "unknown" else "unknown"

    targets = {}
    # Contract 1.6 tracks the first reviewed delivery separately in preview.
    schedules = () if selective(record) else ((10, 120, 120, (15, 80, 100)),
                                              (60, 240, 300, (20, 155, 210)))
    for length, goal, ceiling, checkpoints in schedules:
        targets[str(length)] = {
            "goal_s": goal * 60, "limit_s": ceiling * 60, "goal_remaining_s": left(goal),
            "remaining_s": left(ceiling),
            "checkpoint_remaining_s": left(checkpoints[steps.index(upcoming)]) if upcoming else None}
    return {"requested_at": start, "stage": record["stage"], "elapsed_s": spent,
            "next_checkpoint": upcoming, "shown_clock": clocks,
            "master_shown": "master" in milestones, "edit_s": frames / 25 if frames else "unknown",
            "shown_elapsed_s": {k: elapsed(start, milestones.get(k)) for k in
                                ("pilot", "balanced", "conform", "master")},
            "targets_by_finished_minutes": targets}


def budget(run):
    """원본·근거 파일을 다시 읽지 않고 owner에게 필요한 진행 정보만 알린다."""
    with lock(run_dir(run)):
        record = read_ledger(run, owned=True)
        from . import accounting
        extra = {"preview": accounting.report(record)} if selective(record) else {}
        if record["workshop_contract"] == PREVIEW_FIRST:
            extra["first_preview"] = first_preview(record)
        return timing(record) | extra | {"open_tasks": [t["id"] for t in waiting(record) if not t["expired"]]}


def metrics(run, *, compact=False):
    from . import coverage, edit_samples, samples
    # A historical report must not refresh or rewrite the film.
    with lock(run_dir(run)):
        record = read_ledger(run, owned=True)
        measured = record["metrics"]
        pilots = [t for t in record["tasks"] if t.get("profile") == "pilot"]
        pilot = usage_summary(record, pilots)
        overall = usage_summary(record, record["tasks"])

        def counters():
            return dict(source_frames_generated=0, source_cache_hits=0, source_extraction_ms=0,
                        source_observations=0, source_frames_issued=0, source_sheets=0,
                        picture_hits=0, sound_hits=0, referenced_frames=0, unmetered_observations=0,
                        unverified_receipts=0)

        def count_local(task, clock, *groups):
            lookup = coverage.receipts if clock == "source" else edit_samples.receipts
            try:
                directory = lookup(run, task)
                for item in samples.metered_receipts(run, task, directory, clock):
                    for group in groups:
                        if item is None:
                            if group["unverified_receipts"] != "unknown":
                                group["unverified_receipts"] += 1
                        elif clock == "edit":
                            group["windows"] += 1
                            for key in ("pictures", "sheets", "segment_frames", "mix_windows"):
                                group[key] += item[key]
                        else:
                            count_source(group, item)
            except (WorkshopError, OSError):
                # A receipt directory that cannot be enumerated has no reliable count.
                for group in groups:
                    group["unverified_receipts"] = "unknown"

        def count_source(group, item):
            group["source_frames_generated"] += item["generated_frames"]
            group["source_cache_hits"] += int(item["hit"])
            group["source_extraction_ms"] += item["elapsed_ms"]
            group["source_observations"] += 1
            if "issued_frames" not in item:
                group["unmetered_observations"] += 1
                group["source_frames_issued"] = "unknown"
            elif group["source_frames_issued"] != "unknown":
                group["source_frames_issued"] += item["issued_frames"]
            group["source_sheets"] += item.get("sheets", 0)
            group["referenced_frames"] += item.get("referenced_frames", 0)
            for track, hit in item.get("track_hits", {}).items():
                group[track + "_hits"] += int(hit)

        # Keep legacy task totals comparable. Owner discovery is outside worker reporting.
        owner = counters()
        count_local(None, "source", owner)

        def edit_totals():
            return dict(windows=0, pictures=0, sheets=0, segment_frames=0, mix_windows=0,
                        unverified_receipts=0)

        for group in (pilot, overall):
            group.update(counters())
            group["edit_survey"] = edit_totals()
        tasks = []
        for task in record["tasks"]:
            item_stats, edit_stats = counters(), edit_totals()
            tasks.append({"task": task["id"], "profile": task.get("profile"), "role": task["role"],
                          "model": task.get("reported_model", "unknown"), "state": task["state"],
                          "elapsed_s": elapsed(task["at"], task["ended_at"]),
                          "usage": measured["usage"].get(task["id"], "unknown"),
                          "source": item_stats, "edit_survey": edit_stats})
            if not task["session"] or task["role"] == "audience":
                continue
            groups = (overall, pilot) if task.get("profile") == "pilot" else (overall,)
            count_local(task, "source", item_stats, *groups)
            if task["role"] == "director":
                count_local(task, "edit", edit_stats, *(g["edit_survey"] for g in groups))
        times = pilot_times(record, next(iter(record["pairs"].values()), {}))
        first = record.get("first_full", {})
        choice = next((a for a in record["approvals"] if a["approval"] == 1), {})
        totals = {**times, "budget": timing(record), "owner_source": owner,
                  "balanced_elapsed_s": elapsed(times["requested_at"], first.get("at")),
                  "direction_at": choice.get("at"), "hash_ms": sum(h["elapsed_ms"] for h in measured["hash"]),
                  "hash_bytes": sum(h["bytes_read"] for h in measured["hash"]),
                  "pilot": pilot, "all": overall}
        if supports_story(record):
            from . import listening
            totals["listening"] = listening.metrics(record, library.load_book(run))
        if selective(record):
            from . import accounting
            totals["preview"] = accounting.report(record)
        if record["workshop_contract"] == PREVIEW_FIRST:
            totals["first_preview"] = first_preview(record)
        if review_first(record):
            totals["revisits"] = measured.get("revisits", [])
        if compact:
            return totals
        return {**totals, "tasks": tasks, "events": measured["events"],
                "attempts": [{k: r.get(k) for k in ("rev", "attempt", "at", "ended_at", "status")}
                             | {"recovered_segments": (r.get("result") or {}).get("recovered_segments", [])}
                             for r in record["attempts"]]}


def before_publication(run, plan, latest):
    """Called while master_direct holds the Run lock."""
    from .deliveries import approved
    directory, record = direct_record(run)
    session.owner(record)
    refresh(run, record)
    row = approved(run, record, plan.rev)
    if row["binding_sha256"] != latest.sealed:
        raise WorkflowIssue("blocked", "approval_changed")
    recheck(run, record, [library.label(e) for e in plan.sources])
    write_json(directory / "run.json", record)


def expire_changed(run, labels):
    """A decoder may notice the replacement before the scheduled handoff."""
    with contextlib.suppress(WorkshopError, OSError), ledger(run, owned=False, wait=True) as record:
        book = library.load_book(run)
        pending = [label for label in labels if library.current(book, label)]
        if pending:
            recheck(run, record, pending)


def recheck(run, record, labels):
    """Content check at a handoff. Persist invalidations even when the caller stops."""
    result = library.recheck(run, library.load_book(run), sorted(set(labels)))
    if result["reason"]:
        # Commit the invalidation against the last saved state, not a partial decision.
        home, saved = run_record(run)
        refresh(run, saved)
        saved["metrics"]["hash"].append(result)
        write_json(home / "run.json", saved)
        raise WorkflowIssue("blocked", result["reason"], changed=result["changed"],
                            unreadable=result["unreadable"])
    record["metrics"]["hash"].append(result)
    return result


# 기록 읽고 쓰기

def read_ledger(run, *, owned):
    """Read inside the Run lock, without advancing any production state."""
    record = direct_record(run)[1]
    if any(not isinstance(record.get(key), kind) for key, kind in KEPT.items()):
        raise WorkshopError("run.json의 작업 기록이 없거나 형식이 다릅니다. 손으로 고치지 말고 owner가 "
                            "확인하세요.")
    if owned:
        session.owner(record)
    return record


@contextlib.contextmanager
def ledger(run, *, owned=True, wait=False, publish=()):
    """Run을 잠근 채 기록을 준다. 바뀐 원본부터 반영해 저장하고, 나머지는 끝까지 마쳤을 때만 저장한다."""
    directory = run_dir(run)
    with lock(directory, wait=wait):
        record = read_ledger(run, owned=owned)
        if refresh(run, record):
            write_json(directory / "run.json", record)
        yield record
        if owned and selective(record):
            session.owner(record)
        moved = []
        try:
            for staged, target in publish:
                if os.path.lexists(target):
                    raise WorkflowIssue("blocked", "output_exists")
                os.rename(staged, target)
                moved.append((staged, target))
            write_json(directory / "run.json", record)
        except Exception:
            # Return only this transaction's files to its own scratch directory.
            for staged, target in reversed(moved):
                os.rename(target, staged)
            raise


def shape(body, required, optional=()):
    missing = set(required) - body.keys()
    extra = body.keys() - set(required) - set(optional) - {"action"}
    if missing or extra:
        raise WorkshopError(f"작업 파일: 빠진 필드 {sorted(missing)}, 지원하지 않는 필드 {len(extra)}개")


def words(value, what):
    if not isinstance(value, str) or not value.strip() or len(value) > 8000:
        raise WorkshopError(f"{what}에는 비어 있지 않은 8000자 안의 글을 적으세요.")
    return value.strip()


def spot(value, *kinds):
    """Run 폴더 아래의 pilot/A, revisions/r01, packets/이름."""
    head, _, name = value.partition("/") if isinstance(value, str) else ("", "", "")
    if head not in kinds:
        raise WorkshopError(f"폴더는 {', '.join(kinds)} 아래의 이름 하나로 적으세요.")
    return f"{head}/{numbered(name, 'r') if head == 'revisions' else safe_name(name, '폴더 이름')}"


def waiting(record):
    return [task for task in record["tasks"] if task["state"] in OPEN]


def pick(record, name):
    for task in record["tasks"]:
        if task["id"] == name:
            return task
    raise WorkshopError("그런 요청 ID가 없습니다.")


def told(task):
    """Coordinator에게 돌려줄 상태. 지시문과 파일 정보는 되풀이하지 않는다."""
    return {"task": task["id"], "role": task["role"], "state": task["state"],
            "session": task["session"], "output": task["output"], "cuts": sorted(task["cuts"]),
            "expired": task["expired"], "adopted": task["adopted"],
            **{key: task[key] for key in ("effective_face_roles", "snapshot_command") if key in task},
            **({"paused": task["paused"]} if task.get("paused") else {}),
            **({"narrowed_at": task["sound_narrowings"][-1]["at"]}
               if task.get("sound_narrowings") else {})}


def summary(record):
    result = {"run": record["run"], "work": record["work"], "stage": record["stage"],
            "director": record["director"], "latest_rev": record["latest_rev"],
            "tasks": [told(task) for task in record["tasks"]],
            "edits": {place: edit.get("expired") or "current"
                      for place, edit in record["edits"].items()},
            "attempts": [{key: row.get(key) for key in ("rev", "attempt", "status", "reason")}
                         for row in record["attempts"]],
            "approvals": [{key: row[key] for key in ("approval", "pilot", "rev", "attempt")
                           if key in row} for row in record["approvals"]]}
    if v8(record):
        from . import workflow
        result.update(workflow.summary(record))
    return result


# revision

def revision(run, entry):
    """지금 그 자리에 있는 파일의 변경 단서. 읽을 수 없으면 None이라 어떤 기록과도 같지 않다."""
    try:
        return list(library.source_revision(library.locate(run, entry["path"])))
    except (OSError, WorkshopError):
        return None


def drifted(run, book, rows):
    entries = {library.label(entry): entry for entry in book["sources"]}
    for row in rows:
        entry = entries.get(row["source"])
        if (not entry or ("sha256" in entry and (not library.current(book, row["source"])
                                                or entry["revision"] != row["revision"]))
                or ("sha256" not in entry and revision(run, entry) != row["revision"])):
            return f"{row['source'].split('/')[0]} 원본이 바뀌었거나 없습니다."
    return None


def laid(cut):
    """컷 위에 얹은 원본의 ID. 직접 그린 그림에는 원본이 없다."""
    rows = cut.get("overlays", [])
    return [row["source"] for row in (rows if isinstance(rows, list) else ())
            if isinstance(row, dict) and isinstance(row.get("source"), str)]


def edit_bytes(run, place):
    home = f"{BASE}/{run}/{place}"
    return read_bytes(inside(f"{home}/edit.json", home), "edit.json")


def cuts_of(run, place, *, data=None):
    """판에 적힌 컷마다의 편집 revision, 컷과 오버레이가 실제로 쓰는 원본의 ID와 버전, 읽은 편집."""
    edit = parse_json(edit_bytes(run, place) if data is None else data, "edit.json")
    versions, loose = edit.get("sources"), edit.get("effects", [])
    sequences = edit.get("sequences")
    if (not isinstance(versions, dict) or not isinstance(loose, list) or not isinstance(sequences, list)
            or not all(isinstance(row, dict) and isinstance(row.get("cuts"), list) for row in sequences)):
        raise WorkshopError(f"{place}: edit.json의 sources, sequences나 effects 형식이 다릅니다.")
    rows, used = {}, {}
    for cut in (cut for row in sequences for cut in row["cuts"]):
        name = cut.get("id") if isinstance(cut, dict) else None
        if not isinstance(name, str) or name in rows or not isinstance(cut.get("source"), str):
            raise WorkshopError(f"{place}: 컷마다 겹치지 않는 id와 source가 필요합니다.")
        mine = {item: versions.get(item) for item in (cut["source"], *laid(cut))}
        if not all(isinstance(version, str) for version in mine.values()):
            raise WorkshopError(f"{place}: {name}이 쓰는 원본의 버전이 sources에 없습니다.")
        used |= mine
        deps = [cut, mine, [row for row in loose if isinstance(row, dict) and row.get("cut") == name]]
        if "sfx" in edit:
            deps.append([s for s in edit["sfx"] if isinstance(s, dict) and s.get("cut") == name])
        rows[name] = stable_digest(deps)
    return rows, used, edit


def span_of(entry, kind, raw):
    """컷이 원본에서 쓰는 구간의 원본 ms. 렌더와 같은 셈이고, 사진이거나 구간을 읽을 수 없으면 전체로 본다."""
    if not raw:
        return []
    try:
        base, zero = Fraction(entry[kind]["time_base"]), library.origin(entry)
        first, last = raw["in_pts"], raw["out_pts"]
        if (Fraction(raw["time_base"]) != base or type(first) is not int or type(last) is not int
                or first >= last):
            return "all"
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return "all"
    return [[math.floor((first * base - zero) * 1000), math.ceil((last * base - zero) * 1000)]]


def leaned(task):
    """기준 판에서 기댄 원본. 이 기록이 생기기 전에 적은 요청에는 없다."""
    return (task.get("basis") or {}).get("sources", [])


def recut(run, task):
    whole = (task.get("basis") or {}).get("edit")
    if not task["cuts"] and not whole:
        return None
    try:
        rows, _, edit = cuts_of(run, task["base"])
    except (OSError, WorkshopError):
        return "기준이 된 편집을 읽을 수 없습니다."
    if whole and stable_digest(edit) != whole:
        return "기준이 된 편집이 바뀌었습니다."
    if any(rows.get(name) != value for name, value in task["cuts"].items()):
        return "기준이 된 컷이 바뀌었습니다."
    return None


def remember(run, record, place, task=None):
    """반영하거나 렌더링한 판의 컷 revision과 원본 revision을 적는다."""
    cuts, versions, _ = cuts_of(run, place)
    book, past = library.load_book(run), record["edits"].get(place, {})
    used = [library.find(book, name, version) for name, version in versions.items()]
    record["edits"][place] = {
        "cuts": cuts, "at": now(), "task": task["id"] if task else past.get("task"),
        "sources": [{"source": library.label(entry), "revision": list(entry["revision"])}
                    for entry in used]}
    if v8(record):
        record["edits"][place]["digest"] = file_digest(run_dir(run) / place / "edit.json")
        if task and task["profile"] in ("pilot", "micro"):
            record["edits"][place]["sources"] = [
                {k: row[k] for k in ("source", "revision")} for row in task["inputs"]]
        if task and task["edit_digest"] != record["edits"][place]["digest"]:
            raise WorkflowIssue("blocked", "edit_changed")
    if place.startswith("revisions/"):
        record["latest_rev"] = place.partition("/")[2]


def retire(record, rows, why):
    """거둔 결정은 지우지 않고 까닭과 함께 expired로 옮긴다."""
    gone = list(rows)
    record["expired"] += [{**row, "reason": why, "expired_at": now()} for row in gone]
    record["approvals"] = [row for row in record["approvals"] if row not in gone]


def retract(record, place, why):
    """바뀐 원본을 쓴 판과 그 뒤의 결정만 거둔다. 고른 시안이면 방향부터, 본편이면 그 판의 승인부터다."""
    kind, name = place.split("/")
    rows = record["approvals"]
    if kind == "pilot":
        if any(row["approval"] == 1 and (row["pilot"] == name or place in row.get("depends", []))
               for row in rows):
            retire(record, rows, why)
            record["stage"] = "pilot"
            if v8(record):
                record["director"] = record["director_model"] = record["active_edit"] = None
                for task in record["tasks"]:
                    if task["output"].startswith("revisions/"):
                        task["expired"] = why
                        if task["output"] in record["edits"]:
                            record["edits"][task["output"]]["expired"] = why
        return
    retire(record, [row for row in rows if row.get("rev") == name], why)
    if name == record["latest_rev"]:
        record["stage"] = "edit"


def abandoned(run, record):
    """출력하던 프로세스가 없어졌는데 running으로 남은 기록. 출력 중이면 deliver의 잠금이 잡혀 있다."""
    left = [row for row in record["attempts"] if row["status"] == "running"]
    if left:
        try:
            with lock(private_dir(run, "deliver")):
                for row in left:
                    row |= {"status": "failed", "reason": "출력을 끝내기 전에 멈췄습니다.", "ended_at": now()}
        except WorkshopError:
            return False
    return bool(left)


def refresh(run, record):
    """원본과 기준 컷을 다시 보고 어긋난 요청, 판, 결정을 만료시킨다. 무관한 것은 그대로 둔다."""
    changed = abandoned(run, record)
    if record["stage"] == "done" or not (record["tasks"] or record["edits"]):
        return changed
    book = library.load_book(run)
    for task in waiting(record):
        rows = [*task["inputs"], *(row for row in leaned(task) if row["revision"])]
        why = None if task["expired"] else drifted(run, book, rows) or recut(run, task)
        if why:
            task["expired"], changed = why, True
    for place, edit in record["edits"].items():
        if edit.get("expired"):
            continue
        why = drifted(run, book, edit["sources"])
        if why and record["workshop_contract"] == PREVIEW_FIRST:
            edit["source_expired"] = True
        if not why and v8(record):
            try:
                if file_digest(run_dir(run) / place / "edit.json") != edit["digest"]:
                    why = "채택한 편집표가 바뀌었습니다."
            except (WorkshopError, OSError):
                why = "채택한 편집표가 사라졌습니다."
        if why:
            edit["expired"], changed = why, True
            retract(record, place, why)
    return changed


# 시작과 다시 만들기

def busy(directory, record):
    """끝났는지 알 수 없는 요청이나 출력이 있으면 그 까닭. 모르는 상태는 끝난 것으로 치지 않는다."""
    for key, field in (("tasks", "state"), ("attempts", "status")):
        rows = record.get(key, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            return "작업 기록을 읽을 수 없습니다."
        if any(str(row.get(field, row.get("status"))).casefold() not in SETTLED for row in rows):
            return "끝나지 않았거나 상태를 모르는 요청이 있습니다. 완료나 취소를 먼저 기록하세요."
    if os.path.lexists(directory / ".workshop.lock"):
        with lock(directory):
            pass
    return None


def lineage(run, old):
    """다시 만들 작품의 키. 같은 작품의 어느 Run에도 끝나지 않은 요청이 없어야 한다."""
    old = safe_name(old, "RUN_ID")
    if old.casefold() == run.casefold():
        raise WorkshopError("다시 만들 때는 새 Run ID가 필요합니다.")
    record, key = run_record(old)[1], old
    if record.get("workshop_contract") in DIRECT_CONTRACTS:
        verified_fields(old)
        key = record["work"]
    siblings_idle(run, key, old)
    return key


def siblings_idle(run, key, old=None):
    """생성과 새 배정을 같은 상위 잠금으로 직렬화한다. 현재 Run의 잠금은 다시 잡지 않는다."""
    for directory in sorted(inside(BASE, BASE).iterdir()):
        if directory.name.casefold() == run.casefold():
            continue
        if directory.is_symlink() or not os.path.lexists(directory / "run.json"):
            continue
        try:
            record = run_record(directory.name)[1]
        except WorkshopError:
            if directory.name in (old, key):
                raise
            continue
        if directory.name in (old, key) or record.get("work") == key:
            if why := busy(directory, record):
                raise WorkshopError(f"{directory.name}: {why}")


def create(run, lead, key, old):
    """계약, owner, 작업공간, 작품 키를 한 번 적는다. run.json을 놓아야 만들어진 것이다."""
    owner = lead["orca_session"]
    if not worded(owner):
        raise WorkshopError("Orca 채팅 번호가 너무 길어 기록할 수 없습니다.")
    home = folder(f"{BASE}/{run}")
    inner = os.listdir(home / "private") if (home / "private").is_dir() else []
    names = [name for name in os.listdir(home) if name not in ("brief.md", "private")]
    if any(not name.startswith(".") for name in names) or any(
            name != SEAL and not name.startswith(".") for name in inner):
        raise WorkshopError("이미 다른 자료가 있는 Run 폴더입니다. 새 Run ID를 쓰세요.")
    seal = {"run": run, **CONTRACTS[START_CONTRACT],
            **dict(zip(FOUNDING, (owner, str(ROOT), key), strict=True))}
    seal["coordinator"] = lead
    mark = private_dir(run) / SEAL
    if not os.path.lexists(mark):
        write_json(mark, seal, new=True, mode=0o400)
    elif parse_json(read_bytes(mark, "계약 표시"), "계약 표시") != seal:
        raise WorkshopError("시작하다 멈춘 Run의 기록이 지금 요청과 다릅니다. 새 Run ID를 쓰세요.")
    notes = (run_record(old)[1].get("brief") or {}).get("direction_notes") if old else None
    if notes and not os.path.lexists(home / "brief.md"):
        with open(home / "brief.md", "xb") as file:
            file.write(words(notes, "direction_notes").encode())
    write_json(home / "run.json", seal | {
        "restart_of": old, "started_at": now(), "noticed_at": None, "stage": "prepare",
        "director": None, "latest_rev": None, "inputs": [],
        "preset_direction": "scene",
        "brief": None, "sfx_default": "vlog", "confirmations": {}, "extracts": {}, "pairs": {}, "snapshots": {},
        "requests": {}, "metrics": {"hash": [], "events": [], "usage": {}},
        "limits": {"sources": [], "models": [], "external": True}, "tasks": [], "edits": {},
        "renders": {}, "attempts": [], "approvals": [], "expired": []}, new=True)


def start(run, paths, old=None, workflow=None):
    """새 작품을 만들고 지정한 촬영분을 연다. 기존 작품은 다시 연결하고 아무것도 재발송하지 않는다."""
    run, wanted = safe_name(run, "RUN_ID"), list(paths)
    old = safe_name(old, "RUN_ID") if old else None
    with lock(folder(BASE)):
        known = os.path.lexists(inside(f"{BASE}/{run}", BASE) / "run.json")
        if known:
            if not single(run):
                raise WorkshopError("이전 계약의 Run입니다. 원래 명령으로 이어 가거나, 새로 만들려면 새 Run ID와 "
                                    "--restart를 쓰세요.")
            verified_fields(run)
            record = run_record(run)[1]
            session.owner(record)
            if workflow and workflow != record["workflow"]:
                raise WorkshopError("기존 Run의 workflow와 다릅니다.")
            if old and record.get("restart_of") != old:
                raise WorkshopError("이 Run을 시작할 때 적은 --restart와 다릅니다.")
        else:
            if workflow != "v8":
                version = CONTRACTS[START_CONTRACT]["skill_version"]
                raise WorkshopError(f"새 Run은 Film Flow {version}의 start --workflow v8로 만드세요.")
            key = lineage(run, old) if old else run
            if not wanted and old:
                past = run_record(old)[1]
                wanted = past["inputs"] if past.get("workshop_contract") in DIRECT_CONTRACTS else []
            if not wanted:
                raise WorkshopError("어느 촬영분을 쓸지 파일이나 폴더를 적으세요.")
            lead = session.inherited()
            create(run, lead, key, old)
    # open_inputs가 스스로 Run을 잠그므로 여기서는 잠그지 않는다.
    opened = library.open_inputs(run, wanted) if wanted else {}
    unread = {row["path"] for row in opened.get("ask", ()) if "path" in row}
    with ledger(run) as record:
        if v8(record) and "hashing" in opened:
            record["metrics"]["hash"].append(opened["hashing"])
        record["inputs"] = list(dict.fromkeys(
            [*record["inputs"], *(path for path in wanted if path not in unread)]))
        notice = {} if record["noticed_at"] else {"notice": NOTICE}
        record["noticed_at"] = record["noticed_at"] or now()
        return summary(record) | {"resumed": known, "inputs": opened, **notice}


# 작업 배정

def ranges(value, where):
    """배정할 구간. 원본 ms의 [시작, 끝) 목록이거나 그 줄기 전체인 "all"이다."""
    if value is None:
        return []
    if value == "all":
        return value
    if not isinstance(value, list) or not all(
            isinstance(row, list) and len(row) == 2 and all(type(n) is int for n in row)
            and row[0] < row[1] for row in value):
        raise WorkshopError(f"{where}: 구간은 [[시작 ms, 끝 ms]] 목록이나 \"all\"로 적으세요.")
    return value


def source_scope(rows):
    """같은 판이라도 화면과 소리의 구간은 합치지 않는다. 교체한 원본의 옛 판은 쓸 수 없다."""
    from .guard import merge
    result = {}
    for row in rows:
        if row["revision"] is None:
            continue
        given = result.setdefault(row["source"], {"picture": [], "sound": []})
        for kind in given:
            past, more = given[kind], ranges(row[kind], kind)
            given[kind] = "all" if "all" in (past, more) else merge(past + more)
    return result


def matching_picture_grants(prior, current):
    """가림 확인은 두 배정에서 직접 허용한 같은 판과 같은 화면 범위만 승계한다."""
    def explicit(rows):
        scope = source_scope(rows)
        return {row["source"]: (row["revision"], scope[row["source"]]["picture"])
                for row in rows if row["revision"] is not None and row["picture"]}

    previous = explicit(prior)
    return {label for label, grant in explicit(current).items() if previous.get(label) == grant}


def pilot_basis(task):
    """관찰과 비교본 양쪽에서 대조할 배정 근거. 완성한 두 편집의 컷 선택은 서로 달라도 된다."""
    extra = {key: task[key] for key in ("pair_id", "common", "brief_revision") if key in task}
    return {**extra, "scope": source_scope(task["inputs"]),
            "revisions": {row["source"]: row["revision"] for row in task["inputs"]},
            "base": task["base"], "cuts": task["cuts"], "basis": task.get("basis")}


def meets(first, second):
    if not first or not second:
        return False
    return "all" in (first, second) or any(a < d and c < b for a, b in first for c, d in second)


def barred(limits, entry, given):
    """사용자가 쓰지 말라고 한 원본이나 구간이 배정에 들었는지."""
    return any(item["source"] == entry["id"] and item.get("track", kind) == kind
               and meets(item["ranges"], given[kind])
               for item in limits["sources"] for kind in ("picture", "sound"))


def materials(run, record, rows):
    """맡길 원본 구간과 지금의 revision. 폴더 전체를 넘기지 않도록 원본마다 화면과 소리를 따로 적는다."""
    if not isinstance(rows, list):
        raise WorkshopError("sources는 목록이어야 합니다.")
    book, entries, result = library.load_book(run), [], []
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get("source"), str)
                or row.keys() - {"source", "version", "picture", "sound"}):
            raise WorkshopError("sources에는 source, version, picture, sound만 적으세요.")
        entry = library.find(book, row["source"], row.get("version"))
        given = {kind: ranges(row.get(kind), entry["id"]) for kind in ("picture", "sound")}
        if not any(given.values()):
            raise WorkshopError(f"{entry['id']}: 필요한 화면이나 소리 구간을 적으세요.")
        if barred(record["limits"], entry, given):
            raise WorkshopError(f"{entry['id']}: 사용자가 쓰지 말라고 한 구간입니다. 빼고 맡기세요.")
        name = library.label(entry)
        if any(item["source"] == name for item in result):
            raise WorkshopError(f"{entry['id']}: 같은 원본의 구간은 한 항목에 모으세요.")
        entries.append(entry)
        result.append({"source": name, **given, "revision": list(entry["revision"])})
    library.assert_current(run, entries)
    return result


def cut_media(book, versions, cut):
    """기준 판과 관찰할 편집을 똑같은 원본 구간으로 읽는다. 오버레이는 화면 전체가 필요하다."""
    def source(name):
        return library.find(book, name, versions[name])

    entry = source(cut["source"])
    spans = {"picture": span_of(entry, "video", cut.get("video")),
             "sound": span_of(entry, "audio", cut.get("audio"))}
    if not any(spans.values()):
        spans = {"picture": "all", "sound": "all"}
    yield entry, spans
    for name in laid(cut):
        yield source(name), {"picture": "all", "sound": []}


def grounds(run, record, base, names, inputs, *, book=None, data=None):
    """기준 판에서 이 요청이 기대는 컷과 원본. cuts를 적지 않았으면 판 전체다.

    만료와 제한을 볼 때만 쓰고, 맡길 자료인 inputs에는 더하지 않는다. 같은 원본의 새 버전을 sources로 함께
    맡겼으면 옛 버전이 바뀐 것은 이미 아는 일이므로 새 버전만 지켜본다.
    """
    rows, versions, edit = cuts_of(run, base, data=data)
    if not all(isinstance(item, str) and item in rows for item in names):
        raise WorkshopError("기준 판에 없는 컷이 있습니다.")
    if book is None:
        book = library.load_book(run)
    found, entries = {}, []
    given = {item["source"].split("/")[0]: item["source"] for item in inputs}
    for cut in (cut for row in edit["sequences"] for cut in row["cuts"]):
        if names and cut["id"] not in names:
            continue
        for entry, spans in cut_media(book, versions, cut):
            if barred(record["limits"], entry, spans):
                raise WorkshopError(f"기준 판의 {cut['id']}: 사용자가 쓰지 말라고 한 원본이나 구간입니다. 쓸 수 "
                                    "있는 컷만 cuts에 적어 맡기세요.")
            name = library.label(entry)
            if name not in found:
                renewed = given.get(entry["id"], name) != name
                found[name] = {"source": name, "picture": [], "sound": [],
                               "revision": None if renewed else list(entry["revision"])}
                entries += [] if renewed else [entry]
            for kind, span in spans.items():
                past = found[name][kind]
                found[name][kind] = "all" if "all" in (past, span) else past + span
    if left := library.outdated(run, entries):
        raise WorkshopError(f"기준 판이 쓴 원본이 바뀌었거나 없습니다: "
                            f"{', '.join(name.split('/')[0] for name, _ in left)}. start로 다시 연 새 버전을 "
                            "sources에 함께 적거나, 이 원본을 쓰지 않는 컷만 cuts에 적으세요.")
    return ({item: rows[item] for item in names},
            {"edit": None if names else stable_digest(edit), "sources": list(found.values())})


def leading(record):
    """지금 감독의 모델. 따로 적기 전의 기록이면 그 세션이 마지막으로 맡은 감독 요청에서 읽는다."""
    if not record["director"]:
        return None
    return record.get("director_model") or next(
        (task["model"] for task in reversed(record["tasks"])
         if task["role"] == "director" and task["session"] == record["director"]), None)


def transport(limits, model, skip):
    """최초 관찰과 이후의 배정에 같은 전송 제한을 적용한다."""
    if limits["external"] is not True:
        raise WorkshopError(f"사용자가 외부 전송을 금지했습니다. {skip}")
    if not {model, model.split()[0]}.isdisjoint(limits["models"]):
        raise WorkshopError(f"사용자가 쓰지 말라고 한 모델입니다. {skip}")


def staffed(record, role, model, asked):
    """v7 역할 표와 사용자가 둔 제한. 표에 없는 모델은 사용자가 따로 요청한 말이 있어야 쓴다."""
    skip = ("가능한 로컬 준비까지만 하고 사용자에게 알리세요." if role == "director"
            else "이 역할은 생략하고 진행하세요.")
    transport(record["limits"], model, skip)
    lead = leading(record)
    if model not in ROLES[role] and not asked and not (role == "director" and model == lead):
        raise WorkshopError(f"{role}의 모델은 {', '.join(ROLES[role])}입니다. 자동으로 바꾸지 않습니다. 사용자가 "
                            "다른 모델을 요청했으면 그 말을 user_request에 적으세요.")
    if role == "audience" and not asked:
        if not record["director"] or (lead and lead.split()[0] == model.split()[0]):
            raise WorkshopError("Audience는 감독을 정한 뒤 감독과 다른 모델에게만 맡깁니다.")


def directed(record, place, model, worker, asked):
    """감독에게 맡길 폴더와 세션. 방향을 고르기 전에는 시안만, 고른 뒤에는 같은 모델과 세션만 쓴다."""
    chosen = record["director"]
    if place.startswith("revisions/") and not any(row["approval"] == 1 for row in record["approvals"]):
        raise WorkshopError("본편은 사용자가 시안을 고른 뒤에 맡깁니다.")
    if chosen:
        if not asked and (worker not in (None, chosen) or leading(record) not in (None, model)):
            raise WorkshopError("고른 감독의 세션이나 모델이 아닙니다. 사용자가 감독 교체를 요청했으면 그 말을 "
                                "user_request에 적으세요.")
        return worker if asked else chosen
    # 만료한 요청과 시안은 비교에 쓸 수 없으므로 세지 않는다. 그 자리는 새 시안으로 채울 수 있다.
    others = {task["output"] for task in record["tasks"] if task["role"] == "director"
              and (not v8(record) or task.get("profile") == "pilot")
              and task["output"] != place and not task["expired"]
              and (task["state"] in OPEN or (task["adopted"] and not record["edits"].get(
                  task["output"], {}).get("expired")))}
    if len(others) > 1 and not asked:
        raise WorkshopError("비교할 시안은 두 편까지입니다. 사용자가 더 요청했으면 그 말을 user_request에 "
                            "적으세요.")
    return worker


def appoint(record, session, model, why):
    """감독의 세션과 모델을 함께 적는다. 앞선 교체 요청과 다른 세션이 하던 본편은 뒤늦게 반영하지 않는다."""
    record["director"], record["director_model"] = session, model
    for task in waiting(record):
        task["takes_over"] = False
        if task["output"].startswith("revisions/") and task["session"] != session:
            task["expired"] = task["expired"] or why


def seat(record, task):
    """사용자가 요청한 감독 교체는 새 세션을 확인했을 때 한 번만 적는다."""
    if task["takes_over"] and task["session"] and not task["expired"]:
        appoint(record, task["session"], task["model"], "사용자의 요청으로 감독이 바뀌었습니다.")


def free(record, place, worker, base, cuts, mine=None):
    """끝나지 않은 요청이 맡은 폴더, 세션, 컷을 다시 맡기지 않는다. 만료했거나 상태를 몰라도 마찬가지다."""
    for task in waiting(record):
        if task is mine:
            continue
        if (task["output"].casefold() == place.casefold() or (worker and task["session"] == worker)
                or (base and task["base"] == base and not cuts.keys().isdisjoint(task["cuts"]))):
            raise WorkshopError(f"끝나지 않은 요청 {task['id']}이 같은 폴더, 세션이나 컷을 맡고 있습니다. 실제 "
                                "완료나 취소를 기록한 뒤 새 ID로 맡기세요.")


def assign(run, record, body):
    """요청 하나를 적는다. 같은 요청이 이미 있으면 다시 연결만 하고 send는 거짓이다."""
    extra = {"profile", "pair_id", "common", "base_label", "elements", "adjustments",
             "height", "retry_of", "reuse_faces"} if v8(record) else set()
    if record["workshop_contract"] == PREVIEW_FIRST and body.get("role") == "director":
        extra.update({"repair", "feedback"})
    shape(body, {"id", "role", "model", "instructions"},
          {"session", "dispatch", "output", "base", "cuts", "sources", "user_request"} | extra)
    name = safe_name(body["id"], "요청 ID")
    if selective(record) and name.casefold() == "owner":
        raise WorkshopError("owner는 진행자 전용 식별자입니다.")
    mark = stable_digest({key: value for key, value in body.items()
                          if key not in ("action", "id", "session", "dispatch")})
    for task in record["tasks"]:
        if task["id"].casefold() == name.casefold() and task["request"] != mark:
            raise WorkshopError("이미 쓴 요청 ID입니다. 바뀐 작업은 새 ID로 맡기세요.")
        if task["id"] == name or (task["state"] in OPEN and task["request"] == mark):
            if task["session"] and body.get("session") not in (None, task["session"]):
                raise WorkshopError(f"요청 {task['id']}을 맡은 세션이 아닙니다. 같은 요청으로 이어받지 않습니다.")
            return told(task) | {"send": False}
    if record["stage"] == "done":
        raise WorkshopError("완료한 작품입니다. 다시 만들려면 새 Run ID와 start --restart를 쓰세요.")
    siblings_idle(run, record["work"])
    role, model, worker = body["role"], body["model"], body.get("session")
    if role not in tuple(ROLES) or not worded(model) or any(
            body.get(key) is not None and not worded(body[key]) for key in ("session", "dispatch")):
        raise WorkshopError(f"role은 {', '.join(ROLES)} 가운데 하나이고 model, session, dispatch는 실제 "
                            "값이어야 합니다.")
    asked = words(body["user_request"], "user_request") if "user_request" in body else None
    staffed(record, role, model, asked)
    if role == "director":
        place = spot(body.get("output"), "pilot", "revisions")
        if v8(record) and any(t["state"] == "unknown" and t["role"] == role for t in record["tasks"]):
            raise WorkflowIssue("unknown", "check_existing_dispatch")
        if not (v8(record) and body.get("profile") in ("micro", "pilot")):
            worker = directed(record, place, model, worker, asked)
        if os.path.lexists(run_dir(run) / "private/renders" / place):
            raise WorkshopError("이미 영상을 만든 판입니다. 고칠 내용은 새 폴더에 맡기세요.")
    else:
        place = spot(body.get("output", f"packets/{name}"), "packets")
    base = spot(body["base"], "pilot", "revisions") if "base" in body else None
    names, cuts, basis = body.get("cuts", []), {}, None
    if not isinstance(names, list) or (names and not base):
        raise WorkshopError("cuts는 base에 적은 판의 컷 id 목록입니다.")
    if base and base.casefold() == place.casefold():
        raise WorkshopError("기준 판과 결과 폴더가 같으면 늦게 온 결과를 가릴 수 없습니다. 새 폴더에 맡기거나 "
                            "base를 빼고 sources를 적으세요.")
    inputs = materials(run, record, body.get("sources", []))
    if not inputs and not base:
        raise WorkshopError("맡길 sources나 base가 필요합니다.")
    if base:
        cuts, basis = grounds(run, record, base, names, inputs)
        if v8(record) and body.get("profile") == "conform":
            # Freeze the whole base. Only the listed mask corrections are editable.
            _, basis = grounds(run, record, base, [], inputs)
    attributes = {}
    if v8(record):
        from . import workflow
        worker, attributes = workflow.assignment(run, record, body, place, inputs, worker)
    free(record, place, worker, base, cuts)
    if v8(record):
        attributes.update(reported_model="unknown", reported_effort="unknown")
    task = {**attributes, "id": name, "role": role, "model": model, "session": worker,
            "dispatch": body.get("dispatch"), "output": place, "base": base, "cuts": cuts,
            "basis": basis, "inputs": inputs, "instructions": words(body["instructions"], "instructions"),
            "user_request": asked, "request": mark, "state": "assigned", "expired": None,
            "adopted": None, "outputs": [], "at": now(), "ended_at": None,
            "takes_over": bool(role == "director" and asked and record["director"]
                               and (worker, model) != (record["director"], leading(record)))}
    if record["workshop_contract"] == PREVIEW_FIRST and role == "director":
        from .preview import revision_context
        task["revision_context"] = revision_context(record, task, body)
    folder(f"{BASE}/{run}/{place}")
    if selective(record):
        task["grant_basis"] = stable_digest([record["coordinator"], record["limits"], record.get("limit_revision", 0)])
    if task["takes_over"]:
        for past in waiting(record):
            past["takes_over"] = False
    if place.startswith("pilot/"):
        # 배정이 겹친 시안만 비교한다. 먼저 끝난 쪽도 상대 요청 ID로 찾을 수 있게 새 요청에만 적는다.
        task["pilot_peers"] = [past["id"] for past in waiting(record)
                               if past["output"].startswith("pilot/") and not past["expired"]]
    if place.startswith("revisions/"):
        retire(record, [row for row in record["approvals"] if row["approval"] != 1],
               "새 본편 편집을 시작했습니다.")
        for past in waiting(record):
            if past["output"].startswith("revisions/"):
                past["expired"] = "다음 편집에 자리를 넘긴 요청입니다."
                past["takes_over"] = False
        record["active_edit"] = name
    record["tasks"].append(task)
    seat(record, task)
    if role == "director":
        record["stage"] = "pilot" if place.startswith("pilot/") else "edit"
    public = {k: v for k, v in attributes.items() if k not in ("policy", "direction")}
    return told(task) | public | {"send": True, "inputs": [
        {key: item[key] for key in ("source", "picture", "sound")} for item in inputs]}


def connect(record, task, body):
    """Orca가 알려 준 세션과 Dispatch는 한 번만 적는다. 다른 값이면 같은 요청으로 보지 않는다."""
    for key in ("session", "dispatch"):
        value = body.get(key)
        if value is None:
            continue
        if not worded(value) or task[key] not in (None, value):
            raise WorkshopError(f"이 요청에 적힌 {key}과 다릅니다. 같은 요청으로 이어받지 않습니다.")
        if key == "session" and task[key] is None:
            if v8(record):
                from .workflow import check_session
                check_session(record, task, value)
            free(record, task["output"], value, None, {}, mine=task)
        task[key] = value
    seat(record, task)


def audio_route(task, tool):
    """Coordinator가 바로 이 세션에서 확인한 음성 입력 도구 이름. 도구를 실행하거나 청취를 증명하지 않는다."""
    role, model = task["role"], task["model"]
    if (not worded(tool) or not session.SESSION.fullmatch(tool) or not task["session"]
            or role not in ("director", "audience", "scout", "close_look")
            or model not in ROLES[role] or model.split()[0] == OPUS
            or task["output"].startswith("pilot/")):
        raise WorkshopError("이 요청과 세션에 확인된 소리 입력 도구가 없습니다. --audio 없이 관찰하세요.")


def update(run, record, body):
    """보낸 뒤 확인한 세션과 상태. 상태를 모르면 unknown으로 두며, 그동안 다시 맡기지 않는다."""
    shape(body, {"id"}, {"state", "session", "dispatch", "audio_tool"} |
          ({"audio_scope", "capture_scope"} if supports_story(record) else set()) |
          ({"reported_model", "reported_effort"} if v8(record) else set()))
    task, state = pick(record, body["id"]), body.get("state", "running")
    if task["state"] not in OPEN:
        return told(task)
    if state not in OPEN:
        raise WorkshopError(f"update의 state는 {', '.join(OPEN)}입니다. 끝난 요청은 result나 cancel로 적으세요.")
    connect(record, task, body)
    if v8(record):
        for key, expected in zip(("reported_model", "reported_effort"), task["model"].rsplit(" ", 1)):
            if key in body:
                task[key] = body[key] or "unknown"
                if task[key] not in (expected, "unknown"):
                    task["expired"] = "요청과 다른 모델 또는 effort입니다."
    if supports_story(record):
        from . import listening
        listening.configure(run, record, task, body, state)
    if body.get("audio_tool") is not None:
        if state == "unknown" or task["expired"] or body.get("session") != task["session"]:
            raise WorkshopError("audio_tool은 진행 상태와 실제 session을 함께 확인한 요청에만 적습니다.")
        audio_route(task, body["audio_tool"])
        task["audio_tool"] = body["audio_tool"]
    elif state == "unknown" or "audio_tool" in body:
        task.pop("audio_tool", None)
    task["state"] = state
    return told(task)


def finish(task, state, adopted):
    task |= {"state": state, "adopted": adopted, "ended_at": now()}
    return told(task)


def result(run, record, body):
    """끝난 요청의 결과를 반영한다. 이미 닫았거나 만료한 요청의 결과는 상태만 적고 쓰지 않는다."""
    shape(body, {"id", "state"}, {"session", "dispatch", "outputs"} |
          ({"usage_delta", "active_intervals", "complete_until", "phase_intervals"} if selective(record) else set()) |
          ({"worker_done", "usage", "placements", "details", "handoff"} if v8(record) else set()))
    task, outputs = pick(record, body["id"]), body.get("outputs", [])
    if task["state"] not in OPEN:
        return told(task)
    if body["state"] not in ("completed", "failed") or not isinstance(outputs, list):
        raise WorkshopError("result의 state는 completed나 failed이고 outputs는 목록이어야 합니다.")
    if "handoff" in body and (body["state"] != "completed" or task["role"] != "director"
                              or {"placements", "details"}.intersection(body)):
        raise WorkflowIssue("blocked", "invalid_handoff")
    connect(record, task, body)
    if v8(record):
        if {"usage_delta", "active_intervals", "complete_until", "phase_intervals"}.intersection(body):
            from . import accounting
            accounting.register(run, record, {"task": task["id"], "items": body.get("usage_delta", []),
                **{k: body[k] for k in ("active_intervals", "complete_until", "phase_intervals") if k in body}})
        usage = body.get("usage", {})
        if not isinstance(usage, dict) or usage.keys() - set(USAGE) or any(
                not (type(v) is int and v >= 0 or v == "unknown") for v in usage.values()):
            raise WorkshopError("usage에는 토큰, 이미지, 처리 시간의 정수나 unknown을 적으세요.")
        record["metrics"]["usage"][task["id"]] = {
            k: usage.get(k, "unknown") for k in USAGE}
    # ledger가 이 잠금 안에서 원본과 기준 컷을 방금 다시 견줬다.
    if selective(record) and task.get("paused") and body["state"] == "completed":
        raise WorkflowIssue("blocked", "task_paused")
    if body["state"] == "failed" or task["expired"]:
        return finish(task, body["state"], False)
    if not task["session"]:
        raise WorkshopError("결과를 낸 실제 세션을 적으세요.")
    home = f"{BASE}/{run}/{task['output']}"
    files = [regular(inside(f"{home}/{name}", home), "결과") for name in outputs]
    task["outputs"] = [path.relative_to(ROOT).as_posix() for path in files]
    if v8(record):
        from . import coverage, workflow
        story = supports_story(record)
        report = book = None
        if story:
            workflow.require(body.get("worker_done") is True, "worker_done_required")
            if task["state"] == "unknown":
                raise WorkflowIssue("unknown", "check_existing_dispatch")
            book = library.load_book(run)
            report = coverage.read_report(run, task, record=record, book=book)
        workflow.before_adoption(run, record, task, body, report=report, book=book)
        coverage.seal(run, task, report=report, submitted=story)
    if task["role"] == "director":
        remember(run, record, task["output"], task)
    shown_result = finish(task, "completed", True)
    if task.get("adoption"):
        shown_result["basis"] = task["adoption"]
    return shown_result


def cancel(run, record, body):
    """Orca에서 멈춘 것을 확인한 요청만 닫는다."""
    shape(body, {"id", "reason"})
    task, reason = pick(record, body["id"]), words(body["reason"], "reason")
    if task["state"] not in OPEN:
        return told(task)
    task["reason"] = reason
    return finish(task, "cancelled", False)


def narrow_survey(run, record, book, limits, task_id):
    """Keep a bound first survey only for explicit, additive sound tail exclusions."""
    from .guard import extent, merge, subtract
    from .workflow import live, policy

    prior = record["limits"]
    start = len(prior["sources"])
    extra = limits["sources"][start:]
    if (limits["sources"][:start] != prior["sources"]
            or not limits["external"] or not prior["external"]
            or prior["models"] != limits["models"] or not isinstance(task_id, str)
            or task_id != record.get("active_edit")):
        return None
    task = pick(record, task_id)
    live(record, task)
    approval = next((a for a in record["approvals"] if a["approval"] == 1), None)
    if (task.get("profile") != "balanced" or not task["dispatch"] or task["base"]
            or task["cuts"] or task.get("basis") or task.get("snapshot") or task["ended_at"]
            or task["adopted"] is not None or task["output"] in record["edits"]
            or not approval or stable_digest(approval) != task["direction"]
            or policy(record["brief"], "balanced") != task["policy"]):
        return None
    home = inside(f"{BASE}/{run}/{task['output']}", f"{BASE}/{run}")
    if not home.is_dir() or {"edit.json", "coverage.json"}.intersection(os.listdir(home)):
        return None
    if limits == prior:
        # Recover a lost response without reapplying or broadening the grant.
        history = task.get("sound_narrowings")
        if not history or history[-1]["limits"] != stable_digest(limits):
            return None
        changed = history[-1]["before"]
        return {"task": task_id, "sound": {row["source"]: row["sound"] for row in task["inputs"]
                                            if row["source"] in changed}}
    if not extra:
        return None
    # Do not retain an assignment that depends on a newly invalid decision.
    if any(other["adopted"] and not other["expired"] and any(
            barred(limits, {"id": row["source"].partition("/")[0]}, row)
            for row in [*other["inputs"], *leaned(other)]) for other in record["tasks"]):
        return None
    grants = {row["source"]: row for row in task["inputs"]}
    changed = {}
    for item in extra:
        if item.get("track") != "sound" or item["ranges"] == "all" or len(item["ranges"]) != 1:
            return None
        entry = library.find(book, item["source"])
        source = library.label(entry)
        row, span = grants.get(source), extent(entry, "sound")
        a, b = item["ranges"][0]
        if (not row or not span or source in changed or row["revision"] != entry["revision"]
                or not span[0] < a < b == span[1]):
            return None
        # "all" also permits mixed windows beginning before the first audio tick.
        # Preserve the entire original request domain outside the exact exclusion.
        before = [list(library.limits(entry))] if row["sound"] == "all" else merge(row["sound"])
        if not any(lo < a and b <= hi for lo, hi in before):
            return None
        changed[source] = {**row, "sound": subtract(before, [[a, b]])}
    revised = [changed.get(row["source"], row) for row in task["inputs"]]
    if any(barred(limits, {"id": row["source"].partition("/")[0]}, row) for row in revised):
        return None
    # Keep the original request identity. Each receipt is checked against the live grants.
    task.setdefault("sound_narrowings", []).append({
        "at": now(), "limits": stable_digest(limits), "excluded": extra,
        "before": {key: grants[key]["sound"] for key in changed}})
    task["inputs"] = revised
    return {"task": task_id, "sound": {key: row["sound"] for key, row in changed.items()}}


def limit(run, record, body):
    """사용자가 정한 제한 전체를 바꿔 적고, 이미 보낸 요청 가운데 어긋나는 것을 알린다."""
    options = {"narrow_task"} if v8(record) else set()
    if supports_story(record):
        options.add("first_audio_only")
    shape(body, {"sources", "models", "external"}, options)
    rows, book = [], library.load_book(run)
    if (not isinstance(body["sources"], list) or type(body["external"]) is not bool
            or not isinstance(body["models"], list) or not worded(*body["models"])):
        raise WorkshopError("limits에는 sources와 models 목록, external의 true나 false를 적으세요.")
    for item in body["sources"]:
        allowed = {"source", "ranges", "track", "reason"} if v8(record) else {"source", "ranges"}
        if (not isinstance(item, dict) or item.keys() - allowed
                or not isinstance(item.get("source"), str)):
            if v8(record):
                raise WorkshopError("limits의 sources에는 source, reason과 선택한 track, ranges를 적으세요.")
            raise WorkshopError("limits의 sources에는 source와 ranges만 적으세요.")
        span = ranges(item.get("ranges", "all"), item["source"])
        if v8(record) and (not span or "track" in item and item["track"] not in ("picture", "sound")):
            raise WorkshopError("제한할 track은 picture 또는 sound입니다. 빈 범위는 쓸 수 없습니다.")
        if not (v8(record) and "track" not in item and span == "all" and any(
                entry.get("id") == item["source"] for entry in book["failures"])):
            library.find(book, item["source"])
        reason = {"reason": words(item.get("reason"), "reason")} if v8(record) else {}
        if "track" in item:
            reason["track"] = item["track"]
        rows.append({"source": item["source"], "ranges": span or "all", **reason})
    limits = {"sources": rows, "models": body["models"], "external": body["external"]}
    previous = record["limits"]
    if "first_audio_only" in body:
        from . import listening
        listening.require(limits == previous and "narrow_task" not in body, "audio_stream_scope")
        listening.restrict_to_first(run, record, book, body["first_audio_only"])
    narrowed = None
    if "narrow_task" in body:
        try:
            narrowed = narrow_survey(run, record, book, limits, body["narrow_task"])
        except (WorkshopError, OSError):
            # An optimization must never prevent a valid restriction from taking effect.
            narrowed = None
    record["limits"], hit = limits, []
    expired = {t["id"] for t in waiting(record) if t["expired"]}
    for task in waiting(record):
        banned = not {task["model"], task["model"].split()[0]}.isdisjoint(limits["models"])
        if banned or not limits["external"] or any(
                barred(limits, {"id": item["source"].split("/")[0]}, item)
                for item in [*task["inputs"], *leaned(task)]):
            hit.append(task["id"])
            if v8(record):
                task["expired"] = "사용자 제한 변경"
    if selective(record) and limits != previous:
        record["limit_revision"] = record.get("limit_revision", 0) + 1
        if direction_first(record):
            epochs = record.setdefault("source_limit_revisions", {})
            for alias in {row["source"] for row in previous["sources"] + limits["sources"]}:
                def affected(policy):
                    return sorted(stable_digest([r.get("track"), r["ranges"]])
                                  for r in policy["sources"] if r["source"] == alias)
                if affected(previous) != affected(limits):
                    epochs[alias] = record["limit_revision"]
        for task in waiting(record):
            if task["expired"]:
                task["paused"] = "limits_changed"
            elif task.get("paused") in (None, "quota"):
                task["grant_basis"] = stable_digest([record["coordinator"], limits, record["limit_revision"]])
    if v8(record) and limits != previous:
        from .workflow import update_limits
        update_limits(run, record)
        hit.extend(t["id"] for t in waiting(record)
                   if t["expired"] and t["id"] not in expired and t["id"] not in hit)
    result = {"limits": limits, "stop_and_cancel": hit}
    if "first_audio_only" in record:
        result["first_audio_only"] = list(record["first_audio_only"]["sources"])
    if "narrow_task" in body:
        result["narrowed"] = narrowed if narrowed and narrowed["task"] not in hit else None
    return result


# 사용자의 결정

def shown(record, place):
    """사용자에게 보여 준 그대로인 판만 결정에 묶고, 그 판을 만든 요청을 준다."""
    edit = record["edits"].get(place)
    if place not in record["renders"] or not edit:
        raise WorkshopError(f"{place}: 아직 만들어 보여 준 영상이 없습니다.")
    if edit.get("expired"):
        raise WorkshopError(f"{place}: {edit['expired']} 바뀐 자료로 다시 만들어 보여 주세요.")
    maker = next((task for task in reversed(record["tasks"]) if task["role"] == "director"
                  and task["output"] == place), None)
    if not maker or not maker["adopted"]:
        # 만료하거나 취소한 요청이 남긴 편집은 렌더링했더라도 결정에 쓰지 않는다.
        raise WorkshopError(f"{place}: 이 판을 마지막으로 맡은 감독의 결과가 반영되지 않았습니다. result를 먼저 "
                            "적거나 새로 맡기세요.")
    return maker


def direction(run, record, value, said):
    place = spot(value, "pilot")
    maker = shown(record, place)
    retire(record, record["approvals"], "사용자가 방향을 다시 골랐습니다.")
    record["active_edit"] = None
    for past in waiting(record):
        if past["output"].startswith("revisions/"):
            past["expired"] = "사용자가 방향을 다시 골랐습니다."
    appoint(record, maker["session"], maker["model"], "사용자가 방향을 다시 골랐습니다.")
    record["stage"] = "edit"
    return {"approval": 1, "pilot": place.partition("/")[2], "session": maker["session"], **said}


def require_active(record, maker):
    if maker["output"].startswith("revisions/") and (
            maker["id"] != record.get("active_edit") or maker["session"] != record["director"]
            or maker["model"] != leading(record)):
        raise WorkshopError("지금 고른 감독과 방향으로 맡긴 최신 편집이 아닙니다.")


def screening(run, record, value, said):
    place = spot(value, "revisions")
    maker = shown(record, place)
    require_active(record, maker)
    if not any(row["approval"] == 1 for row in record["approvals"]):
        raise WorkshopError("바뀐 자료로 다시 만든 시안의 방향부터 사용자에게 확인하세요.")
    home, rev = private_dir(run) / "renders" / place, place.partition("/")[2]
    row = {"approval": 2, "rev": rev, **said,
           "preview_sha256": file_digest(regular(home / "preview.mp4", "시사본")),
           "binding_sha256": file_digest(regular(home / "binding.json", "시사본 기록"))}
    retire(record, [past for past in record["approvals"] if past["approval"] != 1],
           "사용자가 새 시사본을 승인했습니다.")
    record["stage"] = "master"
    return row


def acceptance(run, record, value, said):
    rev, _, attempt = value.partition("/") if isinstance(value, str) else ("", "", "")
    rev, attempt = numbered(rev, "r"), numbered(attempt, "a")
    made = next((row for row in record["attempts"] if (row["rev"], row["attempt"]) == (rev, attempt)),
                None)
    if not made or made["status"] != "succeeded":
        raise WorkshopError("끝까지 만든 납품본이 아닙니다.")
    consent = next((row for row in reversed(record["approvals"]) if row["approval"] == 2), None)
    if not consent or consent["rev"] != rev:
        raise WorkshopError("이 납품본의 시사본 승인이 더는 유효하지 않습니다. 새 시사본부터 보여 주세요.")
    sealed = consent.get("binding_sha256")
    if made.get("binding_sha256") not in (None, sealed):
        raise WorkshopError("지금 승인한 시사본으로 만든 납품본이 아닙니다. 다음 attempt로 다시 출력하세요.")
    if [row for row in record["attempts"] if row["rev"] == rev and row["status"] == "succeeded"][-1] is not made:
        raise WorkshopError("더 나중에 만든 납품본이 있습니다. 가장 최근 납품본을 보여 주고 다시 확인하세요.")
    result = made["result"]
    path = f"output/film-flow/{run}/{rev}/{attempt}/master.mp4"
    movie = regular(inside(path, "output/film-flow"), "납품본")
    if result["file"] != path or result["master_sha256"] != file_digest(movie):
        raise WorkshopError("출력 뒤 납품본이 바뀌었습니다. 새 attempt로 출력하세요.")
    record["stage"] = "done"
    return {"approval": 3, "rev": rev, "attempt": attempt, "path": path,
            "master_sha256": result["master_sha256"],
            "binding_sha256": sealed, **said}


DECISIONS = {"direction": direction, "preview": screening, "final": acceptance}


def decide(run, record, body):
    """사용자가 채팅에서 한 결정. text에는 사용자의 말을 그대로 옮긴다. 말이 없으면 적지 않는다."""
    if v8(record):
        from .workflow import decide as decide_v8
        return decide_v8(run, record, body)
    shape(body, {"decision", "output", "text"})
    if body["decision"] not in tuple(DECISIONS):
        raise WorkshopError(f"decision은 {', '.join(DECISIONS)} 가운데 하나입니다.")
    if record["stage"] == "done":
        raise WorkshopError("이미 납품본을 수락한 작품입니다.")
    said = {"text": words(body["text"], "text"), "at": now()}
    row = DECISIONS[body["decision"]](run, record, body["output"], said)
    record["approvals"].append(row)
    return {"decision": body["decision"], "stage": record["stage"], "director": record["director"]}


ACTIONS = {"assign": assign, "update": update, "result": result, "cancel": cancel, "limits": limit,
           "decide": decide}


PLAN_ACTIONS = ("listening_plan", "listening_batch", "quota", "usage_delta", "output_audio",
                "output_listening", "delivery_ready", "source_review", "output_review", "output_status")


def task(run, file=None):
    """작업 파일 하나를 처리한다. 파일을 빼면 바뀐 원본만 반영하고 지금 상태를 돌려준다."""
    run, body = safe_name(run, "RUN_ID"), None
    if file:
        # 작업자가 쓰는 폴더의 파일은 요청으로 받지 않는다.
        path = inside(file, f"{BASE}/{run}/tasks")
        body = parse_json(read_bytes(path, "작업 파일"), "작업 파일")
        if body.get("action") == "restrict":
            shape(body, {"stop", "reason"})
            with lock(run_dir(run), wait=True):
                record = read_ledger(run, owned=False)
                if not selective(record) or not isinstance(body["stop"], list):
                    raise WorkshopError("지원하지 않는 중지 요청입니다.")
                session.owner(record, restrict=True)
                reason = words(body["reason"], "reason")
                for name in body["stop"]:
                    pick(record, name).update(paused="restricted", stop_reason=reason)
                if not body["stop"]:
                    record["limits"]["external"] = False
                    for task in waiting(record):
                        task.update(paused="restricted", stop_reason=reason)
                write_json(run_dir(run) / "run.json", record)
                return {"stop": [t["id"] for t in waiting(record) if t.get("paused")]}
        if balanced(run) and body.get("action") in (
                "brief", "confirm", "confirm_faces", "extract", "request", "listen_returns", "listen_status", *PLAN_ACTIONS):
            from . import workflow
            return workflow.action(run, body)
        if body.get("action") not in tuple(ACTIONS):
            raise WorkshopError(f"action은 {', '.join(ACTIONS)} 가운데 하나입니다.")
    outer = lock(folder(BASE), wait=True) if body and body["action"] == "assign" else contextlib.nullcontext()
    with outer, ledger(run) as record:
        if v8(record) and body and body["action"] == "decide":
            try:
                return decide(run, record, body)
            except WorkflowIssue:
                raise
            except (WorkshopError, TypeError, ValueError, KeyError, AttributeError) as exc:
                raise WorkflowIssue("blocked", "decision_rejected", message=str(exc)) from None
        return ACTIONS[body["action"]](run, record, body) if body else summary(record)


def note(run, file, name):
    """맡긴 요청의 글을 등록한다. 역할, 세션, 기준 컷은 배정 기록에서만 읽고 다시 묻지 않는다."""
    from . import adopt  # 이전 계약의 보호 모듈까지 읽으므로 쓸 때 불러온다.
    if not name:
        raise WorkshopError("--request에 글을 맡긴 요청 ID를 적으세요.")
    with ledger(run) as record:
        task = pick(record, name)
        if task["expired"] or task["state"] == "cancelled" or not task["session"]:
            raise WorkshopError("만료했거나 취소한 요청, 또는 담당 세션을 모르는 요청의 글은 쓰지 않습니다.")
    # adopt가 스스로 Run을 잠그고 원본과 컷의 revision을 다시 묶는다.
    return adopt.note(run, file, request=task["id"], role=task["role"], session=task["session"],
                      cuts=[f"{task['base'].partition('/')[2]}/{cut}" for cut in sorted(task["cuts"])])


# 렌더 결과

def deliver(run, rev, attempt, make):
    """승인한 시사본을 새 파일로 출력하고 실행 기록을 남긴다. 실패해도 앞선 파일과 편집은 그대로다."""
    run, rev, attempt = safe_name(run, "RUN_ID"), numbered(rev, "r"), numbered(attempt, "a")
    with ledger(run):
        pass  # 앞서 멈춘 출력이 있으면 여기서 실패로 닫힌다.
    with lock(private_dir(run, "deliver")):
        with lock(folder(BASE), wait=True), ledger(run) as record:
            siblings_idle(run, record["work"])
            if record["stage"] != "master":
                raise WorkshopError("지금 출력할 수 있는 시사본 승인이 없습니다.")
            consent = next((row for row in reversed(record["approvals"]) if row["approval"] == 2), None)
            if not consent or consent["rev"] != rev:
                raise WorkshopError("사용자가 승인한 시사본이 아닙니다. 시사본을 보여 주고 decide로 적으세요.")
            if any((row["rev"], row["attempt"]) == (rev, attempt) for row in record["attempts"]):
                raise WorkshopError("이미 쓴 attempt입니다. 다음 번호를 쓰세요.")
            record["attempts"].append({
                "rev": rev, "attempt": attempt, "path": f"output/film-flow/{run}/{rev}/{attempt}",
                "binding_sha256": consent.get("binding_sha256"), "status": "running", "at": now()})
        try:
            made = make()
        except BaseException as error:
            why = str(error) if isinstance(error, WorkshopError) else type(error).__name__
            with contextlib.suppress(WorkshopError, OSError):
                conclude(run, rev, attempt, status="failed", reason=why)
            raise
        extra = {}
        if v8(record):
            made["basis"] = "ma" + stable_digest([run, rev, attempt, made["master_sha256"],
                                                  consent["binding_sha256"]])[:32]
            extra["basis"] = made["basis"]
        conclude(run, rev, attempt, status="succeeded", **extra,
                 result=json.loads(json.dumps(made, default=str)))
    return made


def conclude(run, rev, attempt, **fields):
    with ledger(run, wait=True) as record:
        row = next(row for row in record["attempts"] if (row["rev"], row["attempt"]) == (rev, attempt))
        row |= {**fields, "ended_at": now()}
        if selective(record) and row["status"] == "succeeded":
            from . import playback
            place = "revisions/" + rev
            maker = pick(record, record["edits"][place]["task"])
            playback.bind(row, [inside(row["result"]["file"], "output/film-flow")], [maker["frames"] * 40])
