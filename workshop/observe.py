"""배정과 입력을 추출 전과 발행 직전에 대조하고 요청한 자료만 함께 놓는다."""

import os
import secrets
import sys
from contextlib import nullcontext, redirect_stdout
from types import SimpleNamespace

from . import library, production, protected, samples, session
from .core import (
    WorkshopError, balanced, digest, file_digest, inside, lock, parse_json, read_bytes, regular,
    run_dir, run_record, safe_name, scratch, single, verified_fields, write_json,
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
        session.resume(record["owner"])
        if (args.source is None or args.audio or record["stage"] != "prepare"
                or any(row["role"] not in ("scout", "close_look")
                       or row["state"] not in ("completed", "cancelled", "failed")
                       for row in record["tasks"])):
            raise WorkshopError("--task 생략은 원래 owner의 최초 원본 관찰에만 씁니다. WAV는 만들지 않습니다.")
        production.transport(record["limits"], f"{session.MODEL} {session.EFFORT}", "최초 관찰을 멈춥니다.")
        return None
    task = production.pick(record, safe_name(args.task, "요청 ID"))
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
        production.audio_route(task, task.get("audio_tool"))
    return task


def inputs(run, record, task, book):
    """배정 시의 기준 컷과 원본 revision을 재구성한다."""
    if task["base"]:
        base = production.spot(task["base"], "pilot", "revisions")
        cuts, given = production.grounds(run, record, base, list(task["cuts"]), task["inputs"])
        if task.get("mask_recovery"):
            _, given = production.grounds(run, record, base, [], task["inputs"])
        if (cuts, given) != (task["cuts"], task["basis"]):
            raise WorkshopError("배정 뒤 기준 판이나 맡긴 컷이 바뀌었습니다.")
    elif task["basis"] or task["cuts"]:
        raise WorkshopError("배정의 기준 판을 확인할 수 없습니다.")
    used = {}
    for row in [*task["inputs"], *production.leaned(task)]:
        name = row["source"].partition("/")[0]
        if production.barred(record["limits"], {"id": name}, row):
            raise WorkshopError("사용자가 쓰지 말라고 한 구간이 있는 배정입니다. 요청을 중지하세요.")
        if row["revision"] is None and row not in task["inputs"]:
            continue
        entry = library.find(book, name)
        if (library.label(entry) != row["source"] or entry["revision"] != row["revision"]
                or entry.get("superseded")):
            raise WorkshopError("배정한 원본 판이 바뀌었습니다. 최신 배정을 확인하세요.")
        used[name] = entry
    library.assert_current(run, used.values())
    return used


def source(args, record, task, book, target):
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
        within(production.source_scope(task["inputs"]), entry, wanted)
    target.entry = entry
    target.path = library.source_path(args.run, entry)


def edit(args, task, book, target):
    """원본을 디코드하기 전, 편집이 참조하는 컷과 오버레이부터 배정과 대조한다."""
    kind, name = task["output"].split("/")
    target.directory = protected.edit_folder(args.run, kind, name)
    base = f"{production.BASE}/{args.run}/private/renders"
    if os.path.lexists(inside(f"{base}/{task['output']}", base)):
        raise WorkshopError("이미 결과를 만든 판입니다. 작업 중인 편집만 관찰하세요.")
    target.data = read_bytes(target.directory / "edit.json", "edit.json")
    document = parse_json(target.data, "edit.json")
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
    """Run 잠금 안에서만 호출한다. 작업, 승인, 렌더 상태를 갱신하지 않는다."""
    if not single(args.run):
        raise WorkshopError("observe는 계약 1.4와 1.5에서만 씁니다.")
    verified_fields(args.run)
    directory, record = run_record(args.run)
    task = assignment(args, record)
    base = f"{production.BASE}/{args.run}"
    home = inside(f"{base}/{task['output']}", base) if task else directory
    target = SimpleNamespace(task=task, limits=record["limits"], owner=record["owner"], entry=None,
                             root=home)
    if not target.root.is_dir():
        raise WorkshopError("관찰 자료를 놓을 배정 폴더가 없습니다.")
    try:
        book = library.load_book(args.run)
        if task:
            target.used = inputs(args.run, record, task, book)
        if args.preview:
            preview(args, record, task, target)
        elif args.edit:
            edit(args, task, book, target)
        else:
            source(args, record, task, book, target)
    except (WorkshopError, OSError, KeyError, TypeError, ValueError):
        if args.preview:
            raise WorkshopError("현재 배정한 전체 시사본과 일치하지 않습니다. Coordinator가 판을 확인하세요.") from None
        raise
    if args.preview and args.to_ms > target.render["duration_ms"]:
        raise WorkshopError("시사본의 길이를 벗어납니다.")
    return target


def collect(args):
    options(args)
    run = safe_name(args.run, "RUN_ID")
    with lock(run_dir(run), wait=True):
        target = snapshot(args)

    def validate():
        with lock(run_dir(run), wait=True):
            if snapshot(args) != target:
                raise WorkshopError("관찰 중 배정이나 입력이 바뀌었습니다.")

    guard = (protected.working(run, target.task["output"].split("/")[0], target.directory)
             if args.edit else nullcontext())
    with guard, scratch(run) as room, redirect_stdout(sys.stderr):
        bundle = room / "samples"
        bundle.mkdir(mode=0o700)
        face_preview = None
        if args.edit:
            tools = protected.tools()
            plan = protected.open_direct(run, target.directory, target.data)
            protected.heed(plan, lambda entry, wanted: within(target.scope, entry, wanted))
            if args.to_ms > round(plan.frames * 1000 / plan.fps):
                raise WorkshopError("편집의 길이를 벗어납니다.")
            low, high = protected.range_frames(plan, args.from_ms, args.to_ms)
            size = None
            if plan.balanced:
                from . import profiles
                face_preview = profiles.observe_masks(run, run_record(run)[1], target.task, plan)
                height = target.task["height"]
                size = (height * 16 // 9, height)
            path = protected.make_range(plan, room, low, high, tools, size=size)
            offset = low * 1000 / plan.fps
        else:
            path, offset = target.path, 0
        settings = {"offset_ms": offset, "fps": args.fps, "picture": not args.no_picture,
                    "sound": args.sound, "transcribe": args.transcribe, "audio": args.audio}
        evidence = None
        if target.entry and balanced(run):
            result, evidence = samples.cached(run, bundle, path, target.entry, args.from_ms,
                                              args.to_ms, target.limits, validate, **settings)
            result["evidence_id"] = secrets.token_hex(16)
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
        write_json(bundle / "observation.json", result, new=True, mode=0o400)
        with lock(run_dir(run), wait=True):
            if snapshot(args) != target:
                raise WorkshopError("관찰 중 배정이나 입력이 바뀌어 자료를 놓지 않았습니다.")
            if args.edit:
                protected.unchanged(target.directory, plan)
            parent = target.root / "observations"
            parent.mkdir(exist_ok=True, mode=0o700)
            if parent.is_symlink() or not parent.is_dir():
                raise WorkshopError("관찰 자료 폴더를 확인하세요.")
            output = parent / (result.get("evidence_id") or secrets.token_hex(16))
            if os.path.lexists(output):
                raise WorkshopError("이미 있는 관찰 자료입니다. 다시 요청하세요.")
            receipt = None
            if evidence is not None:
                from . import coverage
                receipt = coverage.register(run, target.task, result, evidence)
            try:
                os.rename(bundle, output)
            except OSError:
                if receipt is not None:
                    receipt.unlink(missing_ok=True)
                raise
    return {"path": output.relative_to(target.root).as_posix(), **result}
