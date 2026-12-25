"""현재 Orca 채팅이 연결한 Codex 스레드의 열린 턴만 조회한다."""

import os
import re
from pathlib import Path

from .core import ROOT, WorkshopError, open_regular, parse_json

MODEL, EFFORT = "gpt-6.3-astra", "xhigh"
SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def _rollout(thread):
    directory = Path.home() / ".codex" / "sessions"
    if directory.parent.is_symlink() or directory.is_symlink():
        raise WorkshopError("세션 기록 경로에 링크가 있습니다. 호스트에서 원래 기록을 확인하세요.")

    def unreadable(error):
        raise error

    found = None
    for folder, _, names in directory.walk(on_error=unreadable):
        for name in names:
            if name.startswith("rollout-") and name.endswith(f"-{thread}.jsonl"):
                if found is not None:
                    raise WorkshopError("같은 스레드의 기록이 여러 개입니다. Orca에서 현재 연결을 확인하세요.")
                found = folder / name
    if found is None:
        raise WorkshopError("현재 스레드의 기록이 없습니다. Orca에서 연결된 호스트를 확인하세요.")
    return found


def _object(value):
    if not isinstance(value, dict):
        raise WorkshopError("세션 메타데이터 형식을 확인할 수 없습니다. 호스트에서 다시 확인하세요.")
    return value


def _records(file):
    for line in file:
        if not line.endswith(b"\n"):
            raise WorkshopError("세션 기록이 아직 완성되지 않았습니다. 같은 턴에서 다시 조회하세요.")
        row = parse_json(line, "세션 기록")
        kind = row.get("type")
        if kind == "event_msg":
            payload = _object(row.get("payload"))
            event = payload.get("type")
            if event in ("task_started", "task_complete", "turn_aborted", "shutdown_complete",
                         "thread_settings_applied"):
                yield event, payload
            elif not isinstance(event, str):
                raise WorkshopError("세션 이벤트 형식이 불분명합니다. 호스트에서 다시 확인하세요.")
        elif kind in ("session_meta", "turn_context", "token_usage_record"):
            yield kind, _object(row.get("payload"))
        elif not isinstance(kind, str):
            raise WorkshopError("세션 기록의 종류가 불분명합니다. 호스트에서 다시 확인하세요.")


def _check_turn(record, turn):
    if record.get("turn_id") != turn or record.get("root_turn_id") != turn:
        raise WorkshopError("현재 턴과 다른 기록이 섞여 있습니다. Orca의 원래 채팅에서 확인하세요.")


def _settings(record):
    if record.get("model") not in (None, "", MODEL) or record.get("reasoning_effort") not in (None, "", EFFORT):
        raise WorkshopError("적용된 설정이 Coordinator의 지정값과 다릅니다. Orca에서 모델과 추론 강도를 확인하세요.")


def _open_turn(file, thread):
    records = _records(file)
    kind, meta = next(records, (None, {}))
    # session_meta.session_id는 Codex 식별자다. Orca 채팅 번호와 비교하지 않는다.
    if kind != "session_meta" or meta.get("id") != thread or meta.get("session_id") != thread:
        raise WorkshopError("현재 Codex 스레드와 세션 기록이 다릅니다. Orca에서 연결을 확인하세요.")
    if (meta.get("originator") != "orca_desktop" or meta.get("source") != "vscode"
            or meta.get("thread_source") != "user"):
        raise WorkshopError("Orca의 주 채팅을 확인할 수 없습니다. Coordinator 채팅에서 다시 조회하세요.")
    if meta.get("cwd") != str(ROOT):
        raise WorkshopError("세션의 프로젝트가 다릅니다. Film Me를 연 채팅에서 확인하세요.")
    del meta
    # 이전 턴의 설정이나 모델을 현재 턴의 근거로 삼지 않는다.
    start = None
    for kind, data in records:
        if kind == "session_meta":
            raise WorkshopError("한 기록에 여러 세션이 있습니다. Orca에서 연결을 확인하세요.")
        if kind == "task_started":
            if start is not None:
                raise WorkshopError("열린 턴이 여러 개입니다. Orca에서 현재 턴을 확인하세요.")
            start = file.tell(), data
        elif kind in ("task_complete", "turn_aborted", "shutdown_complete"):
            start = None
    if start is None:
        raise WorkshopError("열린 턴이 없습니다. 현재 Orca 채팅에서 다시 조회하세요.")
    offset, data = start
    turn = data.get("turn_id")
    if not isinstance(turn, str) or not UUID.fullmatch(turn):
        raise WorkshopError("현재 턴 번호가 불분명합니다. Orca에서 다시 확인하세요.")
    _check_turn(data, turn)
    if "turn_attribution" in data:
        origin = _object(data["turn_attribution"])
        _check_turn(origin, turn)
        if origin.get("parent_turn_id") is not None or origin.get("initiating_agent_path") is not None:
            raise WorkshopError("보조 세션의 기록입니다. Coordinator 채팅에서 다시 조회하세요.")
    file.seek(offset)
    return turn


def _active(file, thread):
    turn = _open_turn(file, thread)
    context = None
    for kind, data in _records(file):
        if kind == "turn_context":
            _check_turn(data, turn)
            if data.get("cwd") != str(ROOT):
                raise WorkshopError("현재 턴의 작업 경로가 다릅니다. Film Me 채팅에서 확인하세요.")
            pair = data.get("model"), data.get("effort")
            if context is not None and context != pair:
                raise WorkshopError("현재 턴의 모델이나 추론 강도가 바뀌었습니다. 새 턴에서 확인하세요.")
            context = pair
        elif kind == "thread_settings_applied":
            applied = _object(data.get("thread_settings"))
            if data.get("thread_id") != thread or applied.get("cwd") != str(ROOT):
                raise WorkshopError("적용된 설정의 스레드나 프로젝트가 다릅니다. Orca에서 확인하세요.")
            _settings(applied)
            mode = _object(applied.get("collaboration_mode", {}))
            _settings(_object(mode.get("settings", {})))
        elif kind == "token_usage_record":
            _check_turn(data, turn)
            if data.get("thread_id") != thread or data.get("session_id") != thread:
                raise WorkshopError("다른 스레드의 모델 기록이 있습니다. Orca에서 연결을 확인하세요.")
            if data.get("model") != MODEL:
                raise WorkshopError("실제 사용 모델이 없거나 다릅니다. Orca에서 현재 모델을 확인하세요.")
        else:
            raise WorkshopError("조회 중 턴이 바뀌었습니다. 현재 Orca 채팅에서 다시 조회하세요.")

    if not context or not all(context):
        raise WorkshopError("현재 턴의 모델이나 추론 강도가 비어 있습니다. Orca에서 다시 확인하세요.")
    model, effort = context
    if model != MODEL or effort != EFFORT:
        raise WorkshopError("Coordinator 설정이 다릅니다. Orca에서 gpt-6.3-astra와 xhigh를 확인하세요.")
    return {"thread": thread, "turn": turn, "model": model, "effort": effort}


def current() -> dict:
    """Orca에서 받은 채팅 번호와 Codex의 실행 메타데이터만 반환한다."""
    session = os.environ.get("ORCA_AGENT_SESSION_ID", "")
    thread = os.environ.get("CODEX_THREAD_ID", "")
    if not SESSION.fullmatch(session) or not UUID.fullmatch(thread):
        raise WorkshopError("Orca 채팅이나 Codex 스레드 번호를 확인할 수 없습니다. 주 채팅에서 조회하세요.")
    try:
        if ROOT != Path(__file__).resolve().parents[1]:
            raise WorkshopError("현재 폴더가 Film Me 프로젝트와 다릅니다. 프로젝트 루트에서 조회하세요.")
        path = _rollout(thread)
        with open_regular(path, "현재 세션 기록") as file:
            status = os.fstat(file.fileno())
            if status.st_nlink != 1:
                raise WorkshopError("세션 기록에 링크가 있습니다. 호스트에서 원래 기록을 확인하세요.")
            result = _active(file, thread)
            after = path.stat(follow_symlinks=False)
            if (not os.path.samestat(status, after) or file.tell() != status.st_size
                    or status.st_size != after.st_size or status.st_mtime_ns != after.st_mtime_ns):
                raise WorkshopError("조회 중 세션 기록이 바뀌었거나 중복됩니다. 같은 채팅에서 다시 조회하세요.")
    except (OSError, RuntimeError, ValueError):
        raise WorkshopError("세션 기록을 읽을 수 없습니다. 접근 가능한 호스트에서 다시 확인하세요.") from None
    return {**result, "orca_session": session, "source": "codex_rollout"}


def coordinator() -> dict:
    """새 작품을 시작할 채팅. 확인하지 못하면 시작하지 않으며, 값을 손으로 적어 대신하는 길은 없다."""
    try:
        return current()
    except WorkshopError as error:
        raise WorkshopError(f"{error} 새 작품은 Orca에서 {MODEL} {EFFORT}로 연 주 채팅에서만 시작합니다. 만든 "
                            "것은 없고 브리프는 그대로입니다. 그 채팅에서 같은 start를 다시 실행하세요.") from None


def resume(owner: str) -> None:
    """작품 기록은 시작한 채팅에서만 고친다. 접근을 막는 장치가 아니라 두 채팅이 함께 쓰지 않게 하는 확인이다."""
    if os.environ.get("ORCA_AGENT_SESSION_ID", "") != owner:
        raise WorkshopError("이 작품을 시작한 Coordinator 채팅이 아닙니다. 원래 채팅에서 이어 가세요.")
