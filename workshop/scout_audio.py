"""Film Me의 Gemini Scout에 이미 발급한 WAV 하나를 stdio MCP로 반환한다."""

import base64
import io
import json
import os
import re
import secrets
import sys
import wave
from pathlib import Path

if __name__ == "__main__":
    # MCP 호스트의 작업 폴더나 모듈 검색 경로를 쓰지 않는다.
    project = Path(__file__).resolve().parents[1]
    os.chdir(project)
    sys.path.insert(0, str(project))

from workshop import coverage, library, listening, production, session
from workshop.core import (
    RATE, ROOT, WorkshopError, digest, lock, now, open_regular, parse_json, private_dir,
    read_bytes, run_dir, safe_name, stable_digest, supports_story, write_json,
)

TOOL = listening.SCOUT_TOOL
SCHEMA = {
    "name": TOOL,
    "_meta": {"antigravity/alwaysLoad": True},
    "description": "Return one authorized Workshop Scout observation as an embedded audio/wav resource. "
                   "Report missing audio. No file paths, no other sources.",
    "inputSchema": {
        "type": "object", "additionalProperties": False,
        "properties": {key: {"type": "string"} for key in ("run", "task", "evidence_id")},
        "required": ["run", "task", "evidence_id"],
    },
}


def bind_conversation(run, task):
    """owner의 update에서만 호출한다. 배정받은 사람이 알려 준 대화 번호는 쓰지 않는다."""
    listening.require(task["role"] == "scout" and task["model"] == "gemini-helium medium"
                      and task["dispatch"] and task["session"], "audio_session_unavailable")
    dispatch = session._local_orca("orchestration", "worker-show", "--dispatch", task["dispatch"],
                                   "--full")
    projection, worker = dispatch.get("projection") or {}, dispatch.get("worker") or {}
    launch = (worker.get("startOptions") or {}).get("launch") or {}
    listening.require(projection.get("runId") == run
                      and projection.get("dispatchId") == task["dispatch"]
                      and (projection.get("liveness") or {}).get("verdict") == "live"
                      and (projection.get("provider") or {}).get("model") == "gemini-helium"
                      and (launch.get("effective") or {}).get("effort") == "medium"
                      and [r.get("sessionId") for r in worker.get("residualResources", [])
                           if r.get("sessionId")] == [task["session"]], "audio_session_unavailable")
    result = session._local_orca("search", run, "--scope", "conversation", "--agent", "antigravity",
                                 "--path", str(ROOT), "--sort", "newest", "--limit", "20", "--fresh")
    # Orca의 직접 배정은 주 채팅과 달리 subagentSource가 orca다.
    matches = [row for row in result.get("hits", []) if row.get("agent") == "antigravity"
               and (row.get("structuredSession") or {}).get("sessionId") == task["session"]
               and row.get("cwd") == str(ROOT) and row.get("subagentSource") == "orca"
               and (row.get("source") or {}).get("presence") == "present"]
    listening.require(len(matches) == 1, "audio_session_unavailable")
    chat = session._local_orca("agent", "show", "orca_session_id:" + task["session"])
    places = chat.get("places") or []
    workspace = matches[0]["structuredSession"].get("workspaceId")
    listening.require(chat.get("orcaSessionId") == task["session"] and chat.get("kind") == "chat"
                      and isinstance(workspace, str) and workspace.endswith(f"::{ROOT}")
                      and len(places) == 1 and places[0].get("worktreeId") == workspace
                      and places[0].get("orcaSessionId") == task["session"]
                      and places[0].get("agent") == "antigravity" and places[0].get("hostId") == "local",
                      "audio_session_unavailable")
    conversation = matches[0].get("sessionId")
    listening.require(isinstance(conversation, str) and session.UUID.fullmatch(conversation)
                      and task.get("audio_conversation", conversation) == conversation,
                      "audio_session_unavailable")
    task["audio_conversation"] = conversation


def _issued(run, record, task, evidence):
    book = library.load_book(run)
    sample, root, files = coverage._observation_record(run, task, evidence, book=book, record=record)
    sound = sample["sound"]
    listening.require(sound.get("file") == "audio.wav" and sound["status"] == "ok"
                      and sample["picture"]["status"] == "not_requested"
                      and sound["transcript"]["status"] == "not_requested")
    entry = library.find(book, sample["source"].split("/")[0])
    library.assert_current(run, [entry])
    with open_regular(root / "audio.wav", "Scout WAV") as file:
        data = file.read(30 * RATE * 4 + 45)
    listening.require(len(data) <= 30 * RATE * 4 + 44 and digest(data) == files["audio.wav"])
    with wave.open(io.BytesIO(data)) as audio:
        frames = audio.getnframes()
        listening.require(audio.getparams()[:3] == (2, 2, RATE)
                          and 0 < frames <= 30 * RATE and len(data) == 44 + frames * 4)
    return sample, entry["audio"], data


def _proof(task, sample, track, size, sha256, call, ref):
    a, b = sample["sound"]["source_pts"]
    return {
        "task": task["id"], "session": task["session"], "dispatch": task["dispatch"],
        "conversation": task["audio_conversation"], "tool": TOOL,
        "binding": listening.binding(task, sample, track["stream"]),
        "source": sample["source"], "stream": track["stream"], "time_base": track["time_base"],
        "type": "resource", "mimeType": "audio/wav", "bytes": size, "sha256": sha256,
        "uri": f"filmme-audio://observation/{sample['evidence_id']}.wav",
        "item": {"response_ref": ref, "tool_call_ref": call, "block_index": 0,
                 "evidence_id": sample["evidence_id"], "start_pts": a, "end_pts": b},
    }


def _path(run, evidence):
    listening.require(isinstance(evidence, str) and re.fullmatch("[a-f0-9]{32}", evidence))
    return private_dir(run, "scout-audio") / (evidence + ".json")


def match_response(run, task, item, sample, track, *, local=False):
    """전송 기록은 필요 조건이다. owner의 호스트 응답 대조와 청취자 보고는 별도로 받는다."""
    path = _path(run, sample["evidence_id"])
    proof = parse_json(read_bytes(path, "Scout 응답"), "Scout 응답")
    if local:
        item = proof["item"]
    listening.require(proof.get("sent_at") and item == proof.get("item"),
                      "audio_return_unavailable")
    # coverage.evidence가 해당 발급본 전체의 파일 해시를 대조한 뒤에만 호출된다.
    _, root, files = coverage._observation_record(run, task, sample["evidence_id"])
    size = (root / "audio.wav").stat(follow_symlinks=False).st_size
    expected = _proof(task, sample, track, size, files["audio.wav"],
                      item["tool_call_ref"], item["response_ref"])
    listening.require(proof == expected | {"sent_at": proof["sent_at"]}, "audio_return_unavailable")
    return item


def _audio(params, rpc_id):
    args, meta = params["arguments"], params["_meta"]
    listening.require(params["name"] == TOOL and set(args) == set(SCHEMA["inputSchema"]["required"]))
    conversation = meta["antigravity.google/conversation_id"]
    listening.require(session.UUID.fullmatch(conversation)
                      and meta.get("antigravity.google/root_conversation_id", conversation) == conversation
                      and not meta.get("antigravity.google/parent_conversation_id"))
    run = safe_name(args["run"], "Run")
    with lock(run_dir(run)):
        record = production.read_ledger(run, owned=False)
        task = production.pick(record, args["task"])
        listening.require(supports_story(record) and record["stage"] != "done"
                          and task["state"] == "running" and task["ended_at"] is None
                          and task["role"] == "scout" and task["model"] == "gemini-helium medium"
                          and task.get("audio_conversation") == conversation
                          and task.get("audio_tool") == TOOL and listening.eligible(record, task))
        evidence = args["evidence_id"]
        sample, track, data = _issued(run, record, task, evidence)
        path = _path(run, evidence)
        call = "mcp-" + stable_digest([task["dispatch"], conversation, rpc_id, evidence])[:40]
        ref = "wav-" + secrets.token_hex(16)
        proof = _proof(task, sample, track, len(data), digest(data), call, ref)
        # URI는 본문에 함께 넣은 WAV의 식별자다. 파일이나 네트워크 주소를 제공하지 않는다.
        result = {"content": [
            {"type": proof["type"], "resource": {
                "uri": proof["uri"], "mimeType": proof["mimeType"],
                "blob": base64.b64encode(data).decode("ascii"),
            }},
            {"type": "text", "text": f"{TOOL} {ref} {call} {evidence}"},
        ]}
        # 부분 쓰기나 중단 뒤 같은 관찰을 재전송하지 않는다. 전송만으로 청취를 등록하지 않는다.
        session.worker(record, task)
        if production.selective(record):
            from . import selection
            selection.window(record, task, library.find(library.load_book(run), sample["source"].split("/")[0]),
                             sample["from_ms"], sample["to_ms"])
            listening.require(evidence in task["listening_batch"]["issued"])
        write_json(path, proof, new=True, mode=0o600)
        _send(rpc_id, result)
        write_json(path, proof | {"sent_at": now()}, mode=0o400)


def _send(rpc_id, result, *, error=False):
    message = {"jsonrpc": "2.0", "id": rpc_id, "error" if error else "result": result}
    sys.stdout.buffer.write(json.dumps(message, separators=(",", ":")).encode() + b"\n")
    sys.stdout.buffer.flush()


def serve():
    initialized = False
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or "id" not in request:
                continue
            method, rpc_id = request["method"], request["id"]
            params = request.get("params", {})
            if method == "initialize":
                versions = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
                version = params.get("protocolVersion")
                _send(rpc_id, {"protocolVersion": version if version in versions else versions[0],
                               "capabilities": {"tools": {}},
                               "serverInfo": {"name": "film-me", "version": production.CONTRACTS[production.START_CONTRACT]["skill_version"]}})
                initialized = True
            elif method == "ping":
                _send(rpc_id, {})
            elif initialized and method == "tools/list":
                _send(rpc_id, {"tools": [SCHEMA]})
            elif initialized and method == "tools/call":
                try:
                    _audio(params, rpc_id)
                except (WorkshopError, KeyError, TypeError, ValueError, AttributeError, wave.Error, EOFError):
                    _send(rpc_id, {"isError": True, "content": [
                        {"type": "text", "text": "audio_return_unavailable"}]})
            else:
                _send(rpc_id, {"code": -32601, "message": "Method not found"}, error=True)
        except (ValueError, KeyError, AttributeError, TypeError):
            _send(None, {"code": -32600, "message": "Invalid request"}, error=True)


if __name__ == "__main__":
    try:
        serve()
    except OSError:
        # 파이프가 끊긴 뒤에는 원문이나 경로를 출력하지 않는다.
        sys.exit(1)
