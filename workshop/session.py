"""현재 Orca 채팅이 연결한 Codex 스레드의 열린 턴만 조회한다."""

import os
import re
import subprocess
from pathlib import Path

from .core import ROOT, WorkshopError, open_regular, parse_json

MODEL, EFFORT = "gpt-6.3-astra", "xhigh"
SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
ORCA = "/Applications/Orca.app/Contents/Resources/bin/orca"


def _local_orca(*args):
    """로컬 Orca의 읽기 전용 응답만 사용한다. 대화와 오류 원문은 남기지 않는다."""
    if os.environ.get("ORCA_CLI_COMMAND", ORCA) != ORCA:
        raise WorkshopError("현재 채팅의 Orca 실행 경로를 확인할 수 없습니다.")
    try:
        reply = subprocess.run(
            [ORCA, *args, "--environment", "local", "--json"], cwd=ROOT,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=12, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise WorkshopError("로컬 Orca에서 채팅 연결 정보를 가져올 수 없습니다.") from None
    data = parse_json(reply.stdout, "Orca 응답")
    if reply.returncode or data.get("ok") is not True:
        if isinstance(data.get("error"), dict) and data["error"].get("code") == "runtime_access_denied":
            raise WorkshopError("샌드박스에서 로컬 Orca 연결이 차단됐습니다. 호스트에서 다시 조회하세요.")
        raise WorkshopError("로컬 Orca의 채팅 연결 조회가 실패했습니다.")
    return _object(data.get("result"))


def _desktop_binding(session, thread, path, *, inherit=False):
    """Codex Desktop만으로는 Orca를 식별할 수 없다. 현재 채팅과 같은 스레드의 연결을 요구한다."""
    if _local_orca("search", "--index-status").get("enabled") is not True:
        raise WorkshopError("Orca 대화 인덱스가 꺼져 있어 Codex Desktop 연결을 확인할 수 없습니다.")
    # 검색어는 후보를 좁히는 용도다. 본문이나 제목은 연결 근거로 쓰지 않는다.
    result = _local_orca("search", "film-flow", "--scope", "conversation", "--agent", "codex",
                         "--path", str(ROOT), "--sort", "newest", "--limit", "100" if inherit else "20", "--fresh")
    hits = result.get("hits")
    if not isinstance(hits, list):
        raise WorkshopError("Orca 검색 결과를 읽을 수 없습니다.")
    matches = [hit for hit in hits if _object(hit).get("sessionId") == thread]
    if len(matches) != 1:
        raise WorkshopError("Orca에서 이 프로젝트의 Film Flow 스레드를 하나로 확인할 수 없습니다.")
    hit = matches[0]
    link, source = _object(hit.get("structuredSession")), _object(hit.get("source"))
    if (hit.get("agent") != "codex" or hit.get("subagentSource") is not None
            or hit.get("cwd") != str(ROOT) or link.get("sessionId") != session
            or source.get("presence") != "present" or source.get("filePath") != str(path)):
        raise WorkshopError("Orca 채팅과 Codex 스레드 또는 프로젝트 연결이 다릅니다.")

    chat = _local_orca("agent", "show", f"orca_session_id:{session}")
    places = chat.get("places")
    if (chat.get("orcaSessionId") != session or chat.get("kind") != "chat"
            or not isinstance(places, list) or len(places) != 1):
        raise WorkshopError("현재 열린 Orca 주 채팅을 하나로 확인할 수 없습니다.")
    place = _object(places[0])
    workspace = place.get("worktreeId")
    if (place.get("hostId") != "local" or place.get("agent") != "codex"
            or place.get("kind") != "chat" or place.get("orcaSessionId") != session
            or not isinstance(workspace, str) or workspace != link.get("workspaceId")
            or not workspace.endswith(f"::{ROOT}")):
        raise WorkshopError("현재 열린 Orca 채팅이 이 Film Me 작업공간과 다릅니다.")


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


def _settings(record, model, effort):
    if record.get("model") not in (None, "", model) or record.get("reasoning_effort") not in (None, "", effort):
        raise WorkshopError("적용된 설정이 Coordinator의 지정값과 다릅니다. Orca에서 모델과 추론 강도를 확인하세요.")


def _open_turn(file, thread):
    records = _records(file)
    kind, meta = next(records, (None, {}))
    # session_meta.session_id는 Codex 식별자다. Orca 채팅 번호와 비교하지 않는다.
    if kind != "session_meta" or meta.get("id") != thread or meta.get("session_id") != thread:
        raise WorkshopError("현재 Codex 스레드와 세션 기록이 다릅니다. Orca에서 연결을 확인하세요.")
    originator = meta.get("originator")
    if (originator not in ("orca_desktop", "Codex Desktop") or meta.get("source") != "vscode"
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
    return turn, originator


def _active(file, thread, session, path, inherit=False, identity_only=False):
    settings, models = [], []
    turn, originator = _open_turn(file, thread)
    context = None
    for kind, data in _records(file):
        if kind == "turn_context":
            _check_turn(data, turn)
            if data.get("cwd") != str(ROOT):
                raise WorkshopError("현재 턴의 작업 경로가 다릅니다. Film Me 채팅에서 확인하세요.")
            pair = data.get("model"), data.get("effort")
            if not identity_only and context is not None and context != pair:
                raise WorkshopError("현재 턴의 모델이나 추론 강도가 바뀌었습니다. 새 턴에서 확인하세요.")
            context = pair
        elif kind == "thread_settings_applied":
            applied = _object(data.get("thread_settings"))
            if data.get("thread_id") != thread or applied.get("cwd") != str(ROOT):
                raise WorkshopError("적용된 설정의 스레드나 프로젝트가 다릅니다. Orca에서 확인하세요.")
            settings.append(applied)
            mode = _object(applied.get("collaboration_mode", {}))
            settings.append(_object(mode.get("settings", {})))
        elif kind == "token_usage_record":
            _check_turn(data, turn)
            if data.get("thread_id") != thread or data.get("session_id") != thread:
                raise WorkshopError("다른 스레드의 모델 기록이 있습니다. Orca에서 연결을 확인하세요.")
            models.append(data.get("model"))
            if not identity_only and not data.get("model"):
                raise WorkshopError("실제 사용 모델이 없거나 다릅니다. Orca에서 현재 모델을 확인하세요.")
        else:
            raise WorkshopError("조회 중 턴이 바뀌었습니다. 현재 Orca 채팅에서 다시 조회하세요.")

    if identity_only:
        if context is None:
            raise WorkshopError("현재 작업공간을 확인할 수 없습니다.")
        _desktop_binding(session, thread, path, inherit=inherit)
        return {"thread": thread, "turn": turn}
    if not context or not all(context):
        raise WorkshopError("현재 턴의 모델이나 추론 강도가 비어 있습니다. Orca에서 다시 확인하세요.")
    model, effort = context
    if not all(isinstance(v, str) and SESSION.fullmatch(v) for v in context) or any(m != model for m in models):
        raise WorkshopError("실제 응답과 실행 모델을 확인할 수 없습니다.")
    for applied in settings:
        _settings(applied, model, effort)
    if not inherit and (model != MODEL or effort != EFFORT):
        raise WorkshopError("Coordinator 설정이 다릅니다. Orca에서 gpt-6.3-astra와 xhigh를 확인하세요.")
    if inherit or originator == "Codex Desktop":
        _desktop_binding(session, thread, path, inherit=inherit)
    return {"thread": thread, "turn": turn, "model": model, "effort": effort}


def current(*, inherit=False, identity_only=False) -> dict:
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
            result = _active(file, thread, session, path, inherit, identity_only)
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


class OrcaHost:
    """Local Orca identities only. Chat text and MCP send logs are not audio receipts."""

    def current_binding(self, run, task):
        dispatch, worker = task.get("dispatch"), task.get("session")
        if not dispatch or not worker:
            return False
        result = _local_orca("orchestration", "worker-show", "--dispatch", dispatch, "--full")
        projection, state = _object(result.get("projection")), _object(result.get("worker"))
        launch = _object(_object(state.get("startOptions")).get("launch"))
        model, effort = task["model"].rsplit(" ", 1)
        sessions = [r["sessionId"] for r in state.get("residualResources", []) if r.get("sessionId")]
        if not (projection.get("runId") == run and projection.get("dispatchId") == dispatch
                and _object(projection.get("liveness")).get("verdict") == "live"
                and _object(projection.get("provider")).get("model") == model
                and _object(launch.get("effective")).get("effort") == effort and sessions == [worker]):
            return False
        chat = _local_orca("agent", "show", "orca_session_id:" + worker)
        places = chat.get("places") or []
        return (chat.get("orcaSessionId") == worker and chat.get("kind") == "chat"
                and len(places) == 1 and places[0].get("hostId") == "local"
                and places[0].get("orcaSessionId") == worker and places[0].get("kind") == "chat"
                and str(places[0].get("worktreeId")).endswith(f"::{ROOT}"))

    def supports_audio(self, model, tool):
        return False

    def can_match(self, session, tool):
        return False


# current(inherit=True) binds the actual Codex model and effort to this project's open root turn.
HOSTS = {"codex": OrcaHost()}
AUDIO_ROUTES = {}


def host(lead):
    adapter = HOSTS.get(lead["agent"])
    if adapter is None or lead["evidence_source"] != "codex_rollout":
        raise WorkshopError("주 채팅과 배정 신호를 확인할 수 없습니다.")
    return adapter


def capabilities(info):
    """Registration is distinct from live permission and per-session receipt matching."""
    adapter = HOSTS.get("codex")
    owner = f"{info['model']} {info['effort']}"
    routes = [(model, tool) for (model, tool), route in AUDIO_ROUTES.items()
              if route is not None and adapter and adapter.supports_audio(model, tool)]
    return {"local_analysis": adapter is not None,
            "verified_source": any(tool != "output_audio" for _, tool in routes),
            "verified_output": (owner, "output_audio") in routes}


def inherited():
    info = current(inherit=True)
    lead = dict(agent="codex", model=info["model"], effort=info["effort"],
                orca_session=info["orca_session"], thread=info["thread"],
                start_turn=info["turn"], evidence_source=info["source"])
    host(lead)
    return lead


def owner(record, *, restrict=False):
    from .core import selective
    resume(record["owner"])
    if selective(record):
        lead = record["coordinator"]
        info = current(inherit=True, identity_only=restrict)
        if not restrict:
            host(lead)
        if (info["thread"] != lead["thread"] or info["source"] != lead["evidence_source"]
                or not restrict and (info["model"], info["effort"]) != (lead["model"], lead["effort"])):
            raise WorkshopError("원래 주 채팅과 실행 설정에서 다시 연결하세요.")


def worker(record, task):
    from .core import selective, stable_digest
    if selective(record):
        lead = record["coordinator"]
        if (task.get("paused") or task.get("expired") or task["state"] not in ("assigned", "running")
                or task.get("grant_basis") != stable_digest([lead, record["limits"], record.get("limit_revision", 0)])
                or task["session"] == record["owner"] or not host(lead).current_binding(record["run"], task)):
            raise WorkshopError("배정·호스트 설정 또는 현재 허가를 확인할 수 없어 발급을 멈춥니다.")


def audio_route(record, task, tool):
    lead = record["coordinator"]
    mode = "output_mode" if tool == "output_audio" else "source_mode"
    if record["brief"][mode] != "verified":
        raise WorkshopError("로컬 검토에서는 오디오를 전송하지 않습니다.")
    route = AUDIO_ROUTES.get((task["model"], tool))
    if (route is None or not host(lead).supports_audio(task["model"], tool)
            or not host(lead).can_match(task["session"], tool)):
        raise WorkshopError("실제 오디오 수신 대조를 지원하는 연결이 없습니다.")
    return route


def received(record, task, tool, item, issued):
    audio_route(record, task, tool)
    block = host(record["coordinator"]).response_block(
        task["session"], item["tool_call_ref"], item["response_ref"], item["block_index"])
    if not isinstance(block, dict) or any(block.get(k) != v for k, v in {
            **issued, **item, "session": task["session"], "model": task["model"],
            "tool": tool, "type": "audio"}.items()):
        raise WorkshopError("발급한 소리와 실제 수신 블록이 일치하지 않습니다.")
