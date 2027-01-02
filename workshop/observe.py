"""배정과 입력을 추출 전과 발행 직전에 대조하고 요청한 자료만 함께 놓는다."""

import os
import secrets
import sys
from contextlib import nullcontext, redirect_stdout
from types import SimpleNamespace

from . import library, production, protected, samples, session
from .core import (
    WorkshopError, digest, direct_record, file_digest, inside, lock, parse_json, read_bytes, regular,
    now, review_first, run_dir, run_record, safe_name, scratch, stable_digest, supports_story, verified_fields, write_json,
)
from .guard import subtract


def options(args):
    length = args.to_ms - args.from_ms
    if not 0 < length <= 30_000:
        raise WorkshopError("관찰할 구간은 시작부터 끝 직전까지 1~30000ms입니다.")
    if not 1 <= args.fps <= 24 or (not args.no_picture and length * args.fps > 48_000):
        raise WorkshopError("--fps는 1~24입니다. 구간을 나눠 한 번에 48장 이내로 요청하세요.")
    if not args.sound and (args.no_picture or args.audio or args.transcribe):
        raise WorkshopError("--no-picture, --audio, --transcribe에는 --sound가 필요합니다.")
    if args.source is not None:
        safe_name(args.source, "원본 ID")
    elif args.from_ms < 0:
        raise WorkshopError("편집 시각은 0ms부터입니다.")


def within(allowed, entry, wanted):
    given = allowed.get(library.label(entry), {})
    for kind, spans in wanted.items():
        granted = given.get(kind, [])
        if spans and granted != "all" and (spans == "all" or subtract(spans, granted)):
            raise WorkshopError("배정받은 원본 판이나 화면·소리 구간을 벗어납니다.")


def references(args, record, task, *, book=None):
    """표본 참조는 선택된 감독의 원본 모음에서만 명시적으로 요청한다."""
    from . import coverage

    seen = getattr(args, "seen", None) or []
    changes = getattr(args, "changes", False)
    if not seen and not changes:
        return None
    if (not task or task.get("profile") != "balanced" or task["role"] != "director"
            or task["session"] != record.get("director") or not args.overview or args.edit
            or args.preview or args.no_picture or len(seen) > 48
            or len(seen) != len(set(seen))):
        raise WorkshopError("표본 참조는 본편 감독의 원본 화면 모음에만 사용합니다. 근거 ID는 최대 48개입니다.")
    prior = coverage.picture_base(record, task) if changes else None
    if seen and task.get("sound_narrowings"):
        seen = coverage.permitted_seen(args.run, record, task, seen, book or library.load_book(args.run))
        if not seen and not prior:
            return None
    key = stable_digest([seen, [prior["id"], prior["coverage"]["sha256"]] if prior else None])
    return SimpleNamespace(key=key, prior=prior, seen=seen, cache={})


def pilot(record, task):
    """비교 시 두 유효한 시안의 입력이 같아야 한다. 단독 시안도 WAV는 받지 않는다."""
    if record["stage"] != "pilot" or record["director"] not in (None, task["session"]):
        raise WorkshopError("지금 진행 중인 시안이 아닙니다.")
    if production.v8(record):
        if task.get("profile") == "micro":
            return
        pair = task.get("pair_id")
        peers = [row for row in record["tasks"]
                 if row.get("profile") == "pilot" and row.get("pair_id") == pair
                 and not row["expired"] and (row["state"] in production.OPEN
                     or (row["adopted"] and not record["edits"].get(row["output"], {}).get("expired")))]
        if (not pair or not task.get("common") or task not in peers or len(peers) != 2
                or len({row["session"] for row in peers}) != 2
                or {row["model"] for row in peers} != set(production.ROLES["director"])
                or any(not row["session"] or row["state"] == "unknown"
                       or production.pilot_basis(row) != production.pilot_basis(task)
                       for row in peers)):
            raise WorkshopError("비교 시안의 공통 자료와 유효한 배정을 확인하세요.")
        for peer in peers:
            production.transport(record["limits"], peer["model"], "비교할 자료를 열 수 없습니다.")
        return
    latest = {row["output"].casefold(): row for row in record["tasks"]
              if row["role"] == "director" and row["output"].startswith("pilot/")}
    for peer in latest.values():
        if (peer is task or peer["expired"] or (peer["state"] not in production.OPEN
                and (not peer["adopted"] or record["edits"].get(peer["output"], {}).get("expired")))):
            continue
        # 둘 다 연결 기록이 없는 초기 1.4 요청이면 시각만으로 별개의 비교라고 단정하지 않는다.
        if (("pilot_peers" in task or "pilot_peers" in peer)
                and peer["id"] not in task.get("pilot_peers", ())
                and task["id"] not in peer.get("pilot_peers", ())):
            continue
        if peer["state"] == "unknown" or production.pilot_basis(peer) != production.pilot_basis(task):
            raise WorkshopError("비교할 시안의 배정 상태와 공통 원본 판, 화면·소리 구간을 확인하세요.")


def assignment(args, record):
    """명령 인자에서 세션을 받지 않는다. Orca가 알려 준 현재 세션을 기록한 값과 대조한다."""
    actor = os.environ.get("ORCA_AGENT_SESSION_ID", "")
    if not session.SESSION.fullmatch(actor):
        raise WorkshopError("현재 Orca 세션을 확인할 수 없습니다.")
    if args.task is None:
        session.owner(record)
        if (args.source is None or args.audio or record["stage"] != "prepare"
                or any(row["role"] not in ("scout", "close_look")
                       or row["state"] not in ("completed", "cancelled", "failed")
                       for row in record["tasks"])):
            raise WorkshopError("--task 생략은 원래 owner의 최초 원본 관찰에만 씁니다. WAV는 만들지 않습니다.")
        lead = record.get("coordinator", {"model": session.MODEL, "effort": session.EFFORT})
        production.transport(record["limits"], f"{lead['model']} {lead['effort']}", "최초 관찰을 멈춥니다.")
        return None
    task = production.pick(record, safe_name(args.task, "요청 ID"))
    session.worker(record, task)
    if (task["session"] != actor or actor == record["owner"] or task["expired"] is not None
            or task["state"] not in ("assigned", "running") or task["adopted"] is not None
            or task["ended_at"] is not None
            or record["stage"] not in ("prepare", "pilot", "edit", "review", "master")):
        raise WorkshopError("현재 세션에 유효한 관찰 배정이 없습니다. 담당 세션과 요청 상태를 확인하세요.")
    role = task["role"]
    if (role not in ("director", "scout", "close_look", "audience") or args.preview != (role == "audience")
            or (args.edit and role != "director")):
        raise WorkshopError("이 역할에 맡긴 관찰 대상이 아닙니다.")
    if role == "director":
        production.spot(task["output"], "pilot", "revisions")
        if task["output"].startswith("pilot/"):
            pilot(record, task)
        else:
            production.require_active(record, task)
            if not any(item["approval"] == 1 for item in record["approvals"]):
                raise WorkshopError("지금 유효한 방향 결정이 없습니다.")
    else:
        production.spot(task["output"], "packets")
    production.staffed(record, role, task["model"], task["user_request"])
    if args.audio:
        if production.selective(record):
            session.audio_route(record, task, task.get("audio_tool"))
        production.audio_route(task, task.get("audio_tool"))
        if supports_story(record) and role != "audience":
            from . import listening
            listening.require(args.source is not None and args.no_picture and args.sound
                              and not args.transcribe and listening.eligible(record, task))
    return task


def check_base(run, record, task, book, *, batch=None):
    """Recheck the live base even when a page can reuse the same explicit grants."""
    if task["base"]:
        base = production.spot(task["base"], "pilot", "revisions")
        data = None
        if batch is not None:
            data = production.edit_bytes(run, base)
            if batch.entries is not None:
                # Binding, limits and source register already matched for this window.
                if data != batch.base_data:
                    raise WorkshopError("묶음 관찰 중 기준 편집이 바뀌었습니다.")
                library.assert_current(run, batch.base_entries)
                return
            batch.base_data = data
        cuts, given = production.grounds(run, record, base, list(task["cuts"]), task["inputs"],
                                         book=book, data=data)
        if task.get("mask_recovery"):
            _, given = production.grounds(run, record, base, [], task["inputs"], book=book, data=data)
        if (cuts, given) != (task["cuts"], task["basis"]):
            raise WorkshopError("배정 뒤 기준 판이나 맡긴 컷이 바뀌었습니다.")
    elif task["basis"] or task["cuts"]:
        raise WorkshopError("배정의 기준 판을 확인할 수 없습니다.")


def inputs(run, record, task, book, *, batch=None):
    """배정 시의 기준 컷과 원본 revision을 재구성한다."""
    check_base(run, record, task, book, batch=batch)
    used = {}
    latest = {item["id"]: item for item in book["sources"]}
    for row in [*task["inputs"], *production.leaned(task)]:
        name = row["source"].partition("/")[0]
        if production.barred(record["limits"], {"id": name}, row):
            raise WorkshopError("사용자가 쓰지 말라고 한 구간이 있는 배정입니다. 요청을 중지하세요.")
        if row["revision"] is None and row not in task["inputs"]:
            continue
        entry = latest.get(name)
        if (not entry or library.label(entry) != row["source"] or entry["revision"] != row["revision"]
                or entry.get("superseded")):
            raise WorkshopError("배정한 원본 판이 바뀌었습니다. 최신 배정을 확인하세요.")
        used[name] = entry
    library.assert_current(run, used.values())
    if batch is not None and task["base"]:
        batch.base_entries = [used[row["source"].partition("/")[0]] for row in production.leaned(task)
                              if row["revision"] is not None]
    return used


def source(args, record, task, book, target, *, grants=None):
    if task and not any(row["source"].partition("/")[0] == args.source for row in task["inputs"]):
        raise WorkshopError("배정받은 원본이 아닙니다.")
    entry = library.find(book, args.source)
    low, high = library.limits(entry)
    still = entry["kind"] == "still"
    if not low <= args.from_ms < args.to_ms <= high or (still and args.from_ms != 0):
        raise WorkshopError("원본 구간을 벗어납니다. 사진은 0ms부터 요청하세요.")
    span = "all" if still else [[args.from_ms, args.to_ms]]
    wanted = {"picture": [] if args.no_picture else span, "sound": span if args.sound else []}
    if production.barred(record["limits"], entry, wanted):
        raise WorkshopError("사용자가 쓰지 말라고 한 원본이나 구간입니다.")
    if task:
        within(grants if grants is not None else production.source_scope(task["inputs"]), entry, wanted)
    if args.audio and supports_story(record):
        from . import listening
        listening.authorize(record, task, entry, args.from_ms, args.to_ms)
        if production.selective(record):
            from . import selection
            target.window = selection.window(record, task, entry, args.from_ms, args.to_ms)
    target.entry = entry
    target.path = library.source_path(args.run, entry)


def edit(args, task, book, target, *, record, prior=None, report=None, submitted=False, planning=False):
    """원본을 디코드하기 전, 편집이 참조하는 컷과 오버레이부터 배정과 대조한다."""
    if supports_story(record) and not planning:
        from . import coverage, listening
        if prior is not None and prior.hearing:
            coverage.unchanged_report(args.run, task, prior.hearing)
            report = prior.hearing
        target.hearing = listening.require_ready(args.run, record, book, task, draft=report,
                                                submitted=submitted, partial=not submitted)
    kind, name = task["output"].split("/")
    target.directory = protected.edit_folder(args.run, kind, name)
    base = f"{production.BASE}/{args.run}/private/renders"
    if os.path.lexists(inside(f"{base}/{task['output']}", base)):
        raise WorkshopError("이미 결과를 만든 판입니다. 작업 중인 편집만 관찰하세요.")
    target.data = read_bytes(target.directory / "edit.json", "edit.json")
    if production.selective(record) and not planning:
        from .core import digest
        if task["listening_plans"][-1]["edit"] != digest(target.data):
            raise WorkshopError("현재 편집표로 청취 계획을 갱신하세요.")
    if prior is not None:
        if target.data != prior.data or target.directory != prior.directory:
            raise WorkshopError("묶음 관찰 중 편집이 바뀌었습니다.")
        target.scope = prior.scope
        return
    document = parse_json(target.data, "edit.json")
    if planning:
        target.has_composites = bool(document.get("composites"))
    target.scope = production.source_scope([*task["inputs"], *production.leaned(task)])
    try:
        for sequence in document["sequences"]:
            for cut in sequence["cuts"]:
                for entry, wanted in production.cut_media(book, document["sources"], cut):
                    within(target.scope, entry, wanted)
    except (KeyError, TypeError, AttributeError):
        raise WorkshopError("edit.json의 원본 판과 컷 구간을 확인할 수 없습니다.") from None


def preview(args, record, task, target):
    """관객에게는 최신 전체 시사본만 쓴다. 재렌더하거나 원본, 편집, 제작진 정보를 반환하지 않는다."""
    run, base = args.run, production.spot(task["base"], "revisions")
    rev = base.partition("/")[2]
    if production.v8(record):
        from . import deliveries
        first = record.get("first_full")
        if not first or first != task.get("audience") or first["place"] != base:
            raise WorkshopError("첫 전체 프리뷰에 연결한 Audience 배정만 허용합니다.")
        row = deliveries.rendered(run, record, base, "balanced", first["render_id"], active=False)
        if not row["full_ready"] or row["preview_sha256"] != first["sha256"]:
            raise WorkshopError("배정된 첫 프리뷰가 바뀌었습니다.")
        target.path, target.render = inside(row["path"], f"{production.BASE}/{run}/private/renders"), row
        return
    if (task["cuts"] or task["inputs"] or not task["basis"]["edit"] or rev != record["latest_rev"]
            or record["stage"] not in ("review", "master")
            or not any(row["approval"] == 1 for row in record["approvals"])
            or any(row is not task and row["session"] == task["session"] for row in record["tasks"])):
        raise WorkshopError("새 관객 세션과 현재 전체 시사본의 배정을 확인하세요.")
    given = protected.commissioned(run, record, base)
    row = record["renders"][base]["result"]
    directory = protected.edit_folder(run, "revisions", rev)
    home = protected.stored(run, "revisions", directory)
    movie = regular(home / "preview.mp4", "시사본")
    sealed = read_bytes(home / "binding.json", "시사본 기록")
    binding = parse_json(sealed, "시사본 기록")
    edit_data = read_bytes(directory / "edit.json", "편집")
    match = {"kind": "revisions", "rev": rev, "task": given["task"]}
    wanted = {**match, "run": run, **verified_fields(run), "edit_sha256": digest(edit_data),
              "preview_sha256": row["preview_sha256"],
              "sources": {k: library.identity(v) for k, v in target.used.items()}}
    if (not protected.agrees(row, match) or row["path"] != protected.placed_at(movie)
            or row["binding_sha256"] != digest(sealed)
            or not protected.agrees(binding, wanted)
            or edit_data != read_bytes(home / "edit.snapshot.json", "동결 편집")
            or file_digest(movie) != row["preview_sha256"]):
        raise WorkshopError("배정된 판과 시사본이 다릅니다.")
    target.path, target.render = movie, row


def snapshot(args):
    return observation_state(args)[0]


def binding(args, *, batch=None):
    """Check the live session and grants under the Run lock, without opening media."""
    directory, record = direct_record(args.run)
    task = assignment(args, record)
    if batch is not None and (task != batch.task or record["limits"] != batch.limits
                              or record["owner"] != batch.owner):
        raise WorkshopError("묶음 관찰 중 배정이나 제한이 바뀌었습니다.")
    return directory, record, task


def observation_state(args, *, batch=None):
    """Run 잠금 안에서만 호출한다. 작업, 승인, 렌더 상태를 갱신하지 않는다."""
    directory, record, task = binding(args, batch=batch)
    target, book = observation_target(args, directory, record, task, batch=batch)
    return target, record, book


def observation_target(args, directory, record, task, *, batch=None):
    """같은 Run 잠금 안에서 확인한 배정과 원본 목록을 한 번만 읽는다."""
    base = f"{production.BASE}/{args.run}"
    home = inside(f"{base}/{task['output']}", base) if task else directory
    target = SimpleNamespace(task=task, limits=record["limits"], owner=record["owner"], entry=None,
                             root=home, balanced=production.v8(record))
    if not target.root.is_dir():
        raise WorkshopError("관찰 자료를 놓을 배정 폴더가 없습니다.")
    try:
        book = library.load_book(args.run, page=batch.catalog if batch else None)
        if batch is not None and batch.entries is not None:
            # The same validated book, grants and limits within this page.
            # source() reopens the requested file. Edits also use protected.unchanged.
            check_base(args.run, record, task, book, batch=batch)
            target.used = batch.entries
        elif task:
            target.used = inputs(args.run, record, task, book, batch=batch)
        if args.preview:
            preview(args, record, task, target)
        elif args.edit:
            edit(args, task, book, target, record=record, prior=getattr(batch, "target", None))
        else:
            source(args, record, task, book, target, grants=batch.grants if batch else None)
    except (WorkshopError, OSError, KeyError, TypeError, ValueError):
        if args.preview:
            raise WorkshopError("현재 배정한 전체 시사본과 일치하지 않습니다. Coordinator가 판을 확인하세요.") from None
        raise
    if args.preview and args.to_ms > target.render["duration_ms"]:
        raise WorkshopError("시사본의 길이를 벗어납니다.")
    return target, book


def source_notes(run, target, result, evidence):
    """요청은 했지만 실제로 얻지 못한 소리와, 같은 감독이 비교할 수 있는 자료 지문."""
    from .coverage import pts

    sound = result["sound"]
    start, end = result["from_ms"], result["to_ms"]
    if target.entry["audio"] and sound["status"] != "not_requested":
        expected = pts(target.entry, "sound", [[start, end]])
        actual = [sound["source_pts"]] if sound["status"] == "ok" else []
        sound["shortfall_pts"] = subtract(expected, actual)
    task = target.task
    if not task or task.get("profile") != "balanced":
        return
    # Do not expose cache hits, another worker's observations, or a prior decision.
    scope = [run, task["session"], task["model"], task["direction"], task["policy"],
             result["source"], library.identity(target.entry), start, end]
    for name in ("picture", "sound"):
        track = result[name]
        if track["status"] == "ok":
            files = {k: v for k, v in evidence["files"].items()
                     if k != "sheet.jpg" and (k == "audio.wav") == (name == "sound")}
            material = {k: v for k, v in track.items() if k not in ("references", "sheet")}
            tag = stable_digest([scope, name, result["fps"] if name == "picture" else None,
                                 material, files])
            track["content_id"] = tag[:32]


def response(target, path, value):
    """Add a permitted time hint only to the response, never to the observation or cache key."""
    result = {"path": path, **value}
    task = target.task
    if (target.entry and task and task.get("capture_scope")
            and library.label(target.entry) in task["capture_scope"]["sources"]
            and task["model"] == f"{task['reported_model']} {task['reported_effort']}"):
        hint = library.summary(target.entry, share_time=True).get("capture_hint")
        if hint:
            result["capture_hint"] = hint
    return result


def reserve_revisit(args, record):
    """Charge a discretionary attempt under the Run lock, including failed extraction."""
    event = getattr(args, "revisit", None)
    reason = getattr(args, "reason", None)
    if event is None and reason is None:
        return
    if (not event or not reason or not args.source or not review_first(record)
            or args.to_ms - args.from_ms > 10000):
        raise WorkshopError("1.8~1.10 local selective 원본 10초 이내에서 --revisit EVENT와 --reason cut 또는 quote를 함께 쓰세요.")
    event = safe_name(event, "사건 ID")
    visits = record["metrics"].setdefault("revisits", [])
    stage = "film" if record.get("director") else "pilot"
    if any(row["event"] == event for row in visits):
        raise WorkshopError("이미 추가 조사한 사건입니다. 기존 근거로 진행하세요.")
    if sum(row["stage"] == stage for row in visits) >= (5 if stage == "film" else 2):
        raise WorkshopError("선택 추가 조사 예산을 소진했습니다. 기존 근거로 진행하세요.")
    visits.append(dict(event=event, stage=stage, reason=reason, at=now(), duration_ms=args.to_ms - args.from_ms))
    write_json(run_dir(args.run) / "run.json", record)


def collect(args, *, batch=None):
    from . import coverage, edit_samples

    options(args)
    run = safe_name(args.run, "RUN_ID")
    with lock(run_dir(run), wait=True):
        target, record, book = observation_state(args, batch=batch)
        overview = getattr(args, "overview", False)
        cues = (production.selective(record) and target.entry is not None
                and (record.get("brief") or {}).get("source_mode") == "local")
        if overview and not target.balanced:
            raise WorkshopError("관찰 모음은 계약 1.5에서만 씁니다.")
        refs = batch.refs if batch is not None else None
        if batch is None and (getattr(args, "seen", None) or getattr(args, "changes", False)):
            refs = references(args, record, target.task, book=book)
        if refs and refs.prior and coverage.picture_base(record, target.task) != refs.prior:
            raise WorkshopError("표본을 참조한 기준 판이 달라졌습니다.")
        reserve_revisit(args, record)
        repeat = None
        if hasattr(target, "window"):
            repeat = target.window["window_id"]
            source_receipt = coverage.receipts(run, target.task) / f"{repeat}.json"
            receipt = samples.published_receipt(source_receipt, target.root / "observations" / repeat)
            if receipt:
                issued = coverage.evidence(run, target.task, repeat, book=book, record=record)
                samples.finish_receipt(receipt)
                reserved = target.task["listening_batch"]["issued"]
                if repeat not in reserved:
                    reserved.append(repeat)
                    write_json(run_dir(run) / "run.json", record)
                return response(target, f"observations/{repeat}", samples.summary(issued, entry=target.entry, cues=cues))
        if batch is not None and target.entry and not hasattr(target, "window"):
            if target.entry != batch.entries[args.source]:
                raise WorkshopError("묶음 관찰 중 원본 판이 바뀌었습니다.")
            key = ["survey-v1", run, target.task["id"], target.task["session"],
                   target.task["request"], library.label(target.entry),
                   library.identity(target.entry), args.from_ms, args.to_ms,
                   None if args.no_picture else args.fps, args.sound, args.transcribe]
            if refs and not args.no_picture:
                key.append(refs.key)
            repeat = stable_digest(key)[:32]
            source_receipt = coverage.receipts(run, target.task) / f"{repeat}.json"
            receipt = samples.published_receipt(source_receipt, target.root / "observations" / repeat)
            if receipt:
                issued = coverage.evidence(run, target.task, repeat, book=book, record=record)
                samples.finish_receipt(receipt)
                return response(target, f"observations/{repeat}", samples.summary(issued, entry=target.entry, cues=cues))

    def validate():
        with lock(run_dir(run), wait=True):
            if batch is not None:
                if observation_state(args, batch=batch)[0] != target:
                    raise WorkshopError("묶음 관찰 중 입력이 바뀌었습니다.")
                return
            # Each private source cache operation reopens the live file and its grant.
            if overview and target.task and not target.task["base"]:
                _, current = direct_record(run)
                same = (assignment(args, current) == target.task and current["limits"] == target.limits
                        and current["owner"] == target.owner)
                if same and library.find(library.load_book(run), args.source) == target.entry:
                    if library.source_path(run, target.entry) == target.path:
                        return
                raise WorkshopError("관찰 중 배정이나 입력이 바뀌었습니다.")
            if snapshot(args) != target:
                raise WorkshopError("관찰 중 배정이나 입력이 바뀌었습니다.")

    guard = (protected.working(run, target.task["output"].split("/")[0], target.directory)
             if args.edit else nullcontext())
    with guard, scratch(run) as room, redirect_stdout(sys.stderr):
        bundle = room / "samples"
        bundle.mkdir(mode=0o700)
        face_preview = edit_key = edit_receipt = None
        if args.edit:
            tools = protected.tools()
            if batch is not None and batch.plan is not None:
                if batch.target != target or batch.tools != tools:
                    raise WorkshopError("묶음 관찰 중 편집이나 도구가 바뀌었습니다.")
                plan, face_preview = batch.plan, batch.face_preview
                protected.unchanged(target.directory, plan)
                edit_key, edit_receipt = edit_samples.receipt(batch, args.from_ms, args.to_ms)
                receipt = samples.published_receipt(edit_receipt, target.root / "observations" / edit_key)
                if receipt:
                    issued = edit_samples.issued(run, target, edit_key, receipt)
                    with lock(run_dir(run), wait=True):
                        if observation_state(args, batch=batch)[0] != target:
                            raise WorkshopError("편집 관찰 자료를 다시 여는 중 배정이 바뀌었습니다.")
                        protected.unchanged(target.directory, plan)
                        samples.finish_receipt(receipt)
                    return issued
            else:
                plan = protected.open_direct(run, target.directory, target.data)
                protected.heed(plan, lambda entry, wanted: within(target.scope, entry, wanted))
            if args.to_ms > round(plan.frames * 1000 / plan.fps):
                raise WorkshopError("편집의 길이를 벗어납니다.")
            low, high = protected.range_frames(plan, args.from_ms, args.to_ms)
            size = None
            if plan.balanced:
                from . import profiles
                if batch is None:
                    face_preview = profiles.observe_masks(run, run_record(run)[1], target.task, plan)
                height = target.task["height"]
                size = (height * 16 // 9, height)
            if batch is None:
                path = protected.make_range(plan, room, low, high, tools, size=size)
            offset = low * 1000 / plan.fps
        else:
            path, offset = target.path, 0
        settings = {"offset_ms": offset, "fps": args.fps, "picture": not args.no_picture,
                    "sound": args.sound, "transcribe": args.transcribe, "audio": args.audio}
        if hasattr(target, "window"):
            settings["audio_pts"] = [target.window["start_pts"], target.window["end_pts"]]
        evidence = None
        if args.edit and batch is not None:
            result = edit_samples.extract(batch, room, bundle, args, size, low, high)
            if result["sound"]["transcript"]["status"] == "failed":
                edit_key = edit_receipt = None
        elif target.entry and target.balanced:
            result, evidence = samples.cached(run, bundle, path, target.entry, args.from_ms,
                                              args.to_ms, target.limits, validate,
                                              overview=overview, **settings)
            result["evidence_id"] = (repeat if repeat and result["sound"]["transcript"]["status"] != "failed"
                                     else secrets.token_hex(16))
        else:
            result = samples.extract(bundle, path, target.entry, args.from_ms, args.to_ms, **settings)
        result |= {"clock": "source" if target.entry else "edit", "from_ms": args.from_ms,
                   "to_ms": args.to_ms, "fps": None if args.no_picture else args.fps}
        if target.entry:
            result["source"] = library.label(target.entry)
        elif args.edit:
            result["rev"] = plan.rev
            if face_preview and not args.no_picture:
                result["face_preview"] = face_preview
            if plan.recovered_segments:
                result["recovered_segments"] = list(plan.recovered_segments)
                plan.recovered_segments.clear()
        if overview:
            if refs and not args.no_picture:
                matches = coverage.picture_matches(
                    run, target.task, target.entry, result, evidence["files"],
                    seen=refs.seen, previous=refs.prior, cache=refs.cache)
                if matches:
                    result["picture"]["references"] = matches
                    evidence["referenced_frames"] = sum(map(len, matches.values()))
            sheet = samples.sheet(bundle, result)
            if evidence is not None:
                if sheet:
                    evidence["files"]["sheet.jpg"] = sheet[0]
                source_notes(run, target, result, evidence)
            elif (args.edit and sheet and target.task.get("profile") == "balanced"
                  and face_preview["state"] in ("snapshot", "not_requested")):
                # Compare only the issued pictures, never infer unchanged audio or unsampled frames.
                task = target.task
                result["picture"]["content_id"] = stable_digest([
                    run, task["session"], task["model"], task["direction"], task["policy"], task["height"],
                    args.from_ms, args.to_ms, args.fps, face_preview["state"], result["picture"]["frames"],
                    sheet[1],
                ])[:32]
        if evidence is not None:
            evidence["issued_frames"] = len(result["picture"]["frames"])
            evidence["sheets"] = int("sheet" in result["picture"])
        if hasattr(target, "window") and (result["sound"].get("file") != "audio.wav"
                or result["sound"].get("source_pts") != settings["audio_pts"]):
            raise WorkshopError("청취 창의 전체 표본을 얻지 못했습니다. 발급하지 않습니다.")
        write_json(bundle / "observation.json", result, new=True, mode=0o400)
        with lock(run_dir(run), wait=True):
            current, record, book = observation_state(args, batch=batch)
            if current != target:
                raise WorkshopError("관찰 중 배정이나 입력이 바뀌어 자료를 놓지 않았습니다.")
            if refs and refs.prior and coverage.picture_base(record, target.task) != refs.prior:
                raise WorkshopError("표본을 참조한 기준 판이 달라졌습니다.")
            if args.edit:
                protected.unchanged(target.directory, plan)
            parent = target.root / "observations"
            parent.mkdir(exist_ok=True, mode=0o700)
            if parent.is_symlink() or not parent.is_dir():
                raise WorkshopError("관찰 자료 폴더를 확인하세요.")
            output = parent / (result.get("evidence_id") or edit_key or secrets.token_hex(16))
            if os.path.lexists(output):
                if repeat and repeat == result.get("evidence_id"):
                    # An identical request may have finished while this one waited for the cache.
                    receipt = samples.published_receipt(source_receipt, output)
                    issued = coverage.evidence(run, target.task, repeat, book=book, record=record)
                    if receipt and issued == result:
                        samples.finish_receipt(receipt)
                        return response(target, f"observations/{repeat}", samples.summary(issued, entry=target.entry, cues=cues))
                if edit_receipt is not None and (receipt := samples.published_receipt(edit_receipt, output)):
                    issued = edit_samples.issued(run, target, edit_key, receipt)
                    samples.finish_receipt(receipt)
                    return issued
                raise WorkshopError("이미 있는 관찰 자료입니다. 다시 요청하세요.")
            if evidence is not None:
                coverage.register(run, target.task, result, evidence, bundle, output)
                if hasattr(target, "window"):
                    current.task["listening_batch"]["issued"].append(result["evidence_id"])
                    write_json(run_dir(run) / "run.json", record)
            elif edit_receipt is not None:
                edit_samples.register(edit_receipt, bundle, result, output)
            else:
                os.rename(bundle, output)
    value = samples.summary(result, entry=target.entry, cues=cues) if overview else result
    return response(target, output.relative_to(target.root).as_posix(), value)
