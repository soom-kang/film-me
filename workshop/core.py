"""경로, JSON, 잠금, 캐시, 외부 프로세스처럼 모든 모듈이 함께 쓰는 기반."""

import contextlib
import errno
import fcntl
import hashlib
import json
import math
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from fractions import Fraction
from functools import lru_cache
from pathlib import Path, PurePosixPath

ROOT = Path.cwd().resolve()
ENGINES = {"1.0": "3", "1.1": "4", "1.2": "5", "1.3": "5", "1.4": "6", "1.5": "7", "1.6": "7", "1.7": "7", "1.8": "7", "1.9": "7", "1.10": "7"}
# New films use the latest paired Skill. Existing seals retain their original patch version.
SINGLE = "1.4"
BALANCED = "1.5"
SELECTIVE = "1.6"
DIRECTION = "1.7"
REVIEW = "1.8"
SCENE = "1.9"
PREVIEW_FIRST = "1.10"
V8_CONTRACTS = (BALANCED, SELECTIVE, DIRECTION, REVIEW, SCENE, PREVIEW_FIRST)
DIRECT_CONTRACTS = (SINGLE, *V8_CONTRACTS)
SINGLE_SKILLS = ("1.4.0", "1.4.1")
BALANCED_SKILLS = ("1.5.0", "1.5.1", "1.5.2", "1.5.3", "1.5.4", "1.5.5", "1.5.6", "1.5.7")
# Only a paired release can opt in. The sealed Run version selects the palette.
STORY_SKILLS: tuple[str, ...] = ("1.5.7",)
CONTRACTS = {number: {"skill_version": SINGLE_SKILLS[-1] if number == SINGLE else f"{number}.0",
                      "workflow": "v7", "workshop_contract": number, "engine": ENGINES[number]}
             for number in ("1.1", "1.2", "1.3", SINGLE)}
CONTRACTS[BALANCED] = {"skill_version": BALANCED_SKILLS[-1], "workflow": "v8",
                       "workshop_contract": BALANCED, "engine": ENGINES[BALANCED]}
CONTRACTS[SELECTIVE] = dict(CONTRACTS[BALANCED], workshop_contract=SELECTIVE, skill_version="1.6.0")
CONTRACTS[DIRECTION] = dict(CONTRACTS[SELECTIVE], workshop_contract=DIRECTION, skill_version="1.7.0")
CONTRACTS[REVIEW] = dict(CONTRACTS[DIRECTION], workshop_contract=REVIEW, skill_version="1.8.0")
CONTRACTS[SCENE] = dict(CONTRACTS[REVIEW], workshop_contract=SCENE, skill_version="1.9.0")
CONTRACTS[PREVIEW_FIRST] = dict(CONTRACTS[SCENE], workshop_contract=PREVIEW_FIRST, skill_version="1.10.0")


def review_first(record):
    return record.get("workshop_contract") in (REVIEW, SCENE, PREVIEW_FIRST) and direction_first(record)


def selective(record):
    return any(all(record.get(k) == v for k, v in CONTRACTS[number].items())
               for number in (SELECTIVE, DIRECTION, REVIEW, SCENE, PREVIEW_FIRST))


def direction_first(record):
    brief = record.get("brief") or {}
    return (record.get("workshop_contract") in (DIRECTION, REVIEW, SCENE, PREVIEW_FIRST) and selective(record)
            and brief.get("source_mode") == "local" and brief.get("listening_policy") == "selective")


# v1.1 동결본에 봉인한 값. Run마다 다른 값은 contract_fields(run)로 읽는다.
CONTRACT = CONTRACTS["1.1"]
# private에서 사용자가 적는 실작 허용 기록과, 그 기록을 확인한 뒤 Workshop이 남기는 v1.2 계약 표시.
BOUNDARY, SEAL = "boundary.json", "contract.json"
PERSONAL = "personal.json"
# 1.4에서 start가 한 번만 적고 그 뒤로 바꾸지 않는 값
FOUNDING = ("owner", "workspace", "work")
RUN_CHECKS = ("permission", "workshop", "tools")
ROLE_CHECKS = ("files", "network", "continuity")
RATE = 48000
CLEAN = ["-map_metadata", "-1", "-map_metadata:s", "-1", "-map_chapters", "-1", "-dn", "-sn",
         "-fflags", "+bitexact",
         "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-movflags", "+faststart"]
REASONS = {
    "moov atom not found": "끝까지 저장되지 않은 파일입니다.",
    "No space left": "디스크 공간이 부족합니다.",
    "Operation not permitted": "파일 접근 권한이 없습니다.",
    "Permission denied": "파일 접근 권한이 없습니다.",
    "No such filter": "ffmpeg-full에 필요한 필터가 없습니다.",
    "Unknown encoder": "ffmpeg-full에 필요한 인코더가 없습니다.",
    "Invalid data found": "파일이 손상되었거나 확장자와 형식이 다릅니다.",
    "Empty output": "이 구간에서 화면이나 소리가 나오지 않았습니다.",
}
_NAME = re.compile(r"[0-9A-Za-z가-힣][0-9A-Za-z가-힣._-]{0,63}")
# 경로의 어느 부분이 링크여도 열지 않는다. macOS에만 있는 값이다.
NO_LINKS = getattr(os, "O_NOFOLLOW_ANY", os.O_NOFOLLOW)


class WorkshopError(Exception):
    """사용자가 고칠 수 있는 입력 문제나 실제 작업 실패. 문구에 경로를 넣지 않는다."""


class Busy(WorkshopError):
    """Another writer still holds the request."""


class ExecutionError(WorkshopError):
    """The local command actually ran and failed."""

    def __init__(self, message, *, tool=None, returncode=None):
        super().__init__(message)
        self.tool, self.returncode = tool, returncode


class WorkflowIssue(WorkshopError):
    """Expected v8 stop with a small, safe machine-readable response."""

    def __init__(self, status, reason, **fields):
        super().__init__(reason)
        self.status, self.reason, self.fields = status, reason, fields


def nearest(value):
    return math.floor(value + Fraction(1, 2))


def safe_name(value, what):
    value = unicodedata.normalize("NFC", str(value))
    if not _NAME.fullmatch(value):
        raise WorkshopError(f"{what}에 쓸 수 없는 문자가 있습니다.")
    return value


def numbered(value, letter):
    if not re.fullmatch(rf"{letter}(0[1-9]|[1-9][0-9]+)", value):
        raise WorkshopError(f"{letter}01처럼 번호를 붙인 이름만 쓸 수 있습니다.")
    return value


def inside(value, *bases):
    """허용한 폴더 안의 상대 경로만 받고, 중간이나 끝에 심볼릭 링크가 있으면 거부한다."""
    text = unicodedata.normalize("NFC", str(value))
    path = PurePosixPath(text)
    if path.is_absolute() or ".." in path.parts or any(ord(c) < 32 for c in text):
        raise WorkshopError("프로젝트 안의 상대 경로만 쓸 수 있습니다.")
    allowed = [PurePosixPath(base).parts for base in bases]
    if not any(path.parts[: len(base)] == base for base in allowed):
        raise WorkshopError("허용한 폴더 밖의 경로입니다.")
    current = ROOT
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise WorkshopError("심볼릭 링크가 있는 경로는 쓸 수 없습니다.")
    return current


def folder(value):
    path = inside(value, "cache", "work/film-flow", "output/film-flow")
    path.mkdir(parents=True, exist_ok=True)
    return path


def run_dir(run):
    path = inside(f"work/film-flow/{safe_name(run, 'RUN_ID')}", "work/film-flow")
    if not path.is_dir():
        raise WorkshopError("Run 폴더가 없습니다. Coordinator가 먼저 만들어야 합니다.")
    return path


def supports_story(record):
    return selective(record) or (record.get("workflow") == "v8"
            and record.get("workshop_contract") == BALANCED
            and record.get("engine") == ENGINES[BALANCED]
            and record.get("skill_version") in STORY_SKILLS
            and record.get("skill_version") in BALANCED_SKILLS)


def run_record(run):
    """run.json과 그 폴더. 다른 Run의 기록을 옮겨 놓았으면 멈춘다."""
    directory = run_dir(run)
    record = parse_json(read_bytes(directory / "run.json", "run.json"), "run.json")
    if record.get("run") != directory.name:
        raise WorkshopError("run.json의 run이 이 Run과 다릅니다.")
    return directory, record


def declaration(directory, record):
    """시작 전에도 읽을 수 있는 선언. 구 계약에는 mode를 추가할 수 없다."""
    number = record.get("workshop_contract")
    if number != "1.3" and "mode" in record:
        raise WorkshopError("기존 Run의 제작 모드는 바꿀 수 없습니다.")
    if record.get("skill_version") == "1.0.0":
        plain = ("workshop_contract" not in record and record.get("workflow") in (None, "v7")
                 and record.get("engine") in (None, ENGINES["1.0"]))
        if not plain or os.path.lexists(directory / "private"):
            raise WorkshopError("v1.0.0과 보호 계약의 기록이 섞인 Run입니다. 계약을 낮추지 않습니다.")
        return {"workshop_contract": "1.0"}
    if not isinstance(number, str) or number not in CONTRACTS:
        raise WorkshopError("run.json의 Workshop 계약이 없거나 다릅니다.")
    fields = dict(CONTRACTS[number])
    if (number == SINGLE and record.get("skill_version") in SINGLE_SKILLS
            or number == BALANCED and record.get("skill_version") in BALANCED_SKILLS):
        fields["skill_version"] = record["skill_version"]
    if number == "1.3":
        if record.get("mode") not in ("protected", "personal"):
            raise WorkshopError("제작 모드가 없거나 다릅니다. 새 Run에는 protected 또는 personal을 적습니다.")
        fields["mode"] = record["mode"]
    wrong = sorted(key for key, value in fields.items() if record.get(key) != value)
    if wrong:
        raise WorkshopError(f"run.json의 계약 값이 없거나 다릅니다: {', '.join(wrong)}")
    return fields


@lru_cache(maxsize=1)
def contract_header(data):
    """동일한 바이트에서 선언 필드만 공유한다. 작업과 제한, 확인 기록은 매번 장부에서 읽는다."""
    record = parse_json(data, "run.json")
    return {k: record[k] for k in ("run", *FOUNDING, "skill_version", "workflow",
                                    "workshop_contract", "engine", "mode", "coordinator") if k in record}


def header(run):
    directory = run_dir(run)
    record = contract_header(read_bytes(directory / "run.json", "run.json"))
    if record.get("run") != directory.name:
        raise WorkshopError("run.json의 run이 이 Run과 다릅니다.")
    return directory, record


def declared(run):
    return declaration(*header(run))


def direct_record(run):
    """같은 잠금에서 읽은 한 판의 선언, 시작 표시와 실제 배정을 대조한다."""
    directory, record = run_record(run)
    fields = declaration(directory, record)
    if fields["workshop_contract"] not in DIRECT_CONTRACTS:
        raise WorkshopError("이 명령은 계약 1.4와 v8에서만 씁니다.")
    started(directory, record, fields)
    return directory, record


def verified_fields(run):
    """최초 계약과 일치하는 값만 동결한다. 구 계약의 직렬화는 유지한다."""
    directory, record = header(run)
    fields = declaration(directory, record)
    number = fields["workshop_contract"]
    if number in DIRECT_CONTRACTS:
        started(directory, record, fields)
    elif number in ("1.2", "1.3"):
        keep_contract(run, fields)
    elif number == "1.1" and any(os.path.lexists(run_dir(run) / "private" / name)
                                 for name in (BOUNDARY, SEAL, PERSONAL)):
        raise WorkshopError("서로 다른 계약의 기록이 섞인 Run입니다. 계약을 낮추지 않습니다.")
    return fields


def single(run):
    """단일 제작 흐름의 Run인지. mode가 없다는 사실로 짐작하지 않고 적힌 계약만 본다."""
    return declared(run)["workshop_contract"] in DIRECT_CONTRACTS


def balanced(run):
    return contract(run) in V8_CONTRACTS


def started(directory, record, fields):
    """1.4는 start가 남긴 표시와 run.json을 맞춰 본다. 허용 기록이나 역할 증명은 읽지도 만들지도 않는다."""
    home = directory / "private"
    if any(os.path.lexists(home / name) for name in (BOUNDARY, PERSONAL)):
        raise WorkshopError("이전 계약의 허용 기록이 섞인 Run입니다. 새 작품은 새 Run으로 시작하세요.")
    if not os.path.lexists(home / SEAL):
        raise WorkshopError("시작을 마치지 않은 Run입니다. start로 먼저 만드세요.")
    sealed = parse_json(read_bytes(home / SEAL, "계약 표시"), "계약 표시")
    wanted = {"run": directory.name, **fields, **{key: record.get(key) for key in FOUNDING}}
    if fields["workshop_contract"] in (SELECTIVE, DIRECTION, REVIEW, SCENE, PREVIEW_FIRST):
        lead = record.get("coordinator")
        if (not isinstance(lead, dict) or set(lead) != {"agent", "model", "effort", "orca_session",
                "thread", "start_turn", "evidence_source"} or lead["agent"] != "codex"
                or not worded(*lead.values()) or lead["orca_session"] != wanted["owner"]):
            raise WorkshopError("Coordinator 시작 근거가 없거나 다릅니다.")
        wanted["coordinator"] = lead
    if sealed != wanted or not worded(sealed["owner"], sealed["work"]):
        raise WorkshopError("계약 표시가 run.json과 다릅니다. 기록을 고쳐 맞추지 말고 owner가 확인하세요.")
    if sealed["workspace"] != str(ROOT):
        raise WorkshopError("이 Run을 시작한 작업공간이 아닙니다. 원래 작업공간에서 이어 가세요.")


def begun(run):
    """이전 계약은 이미 시작한 Run만 이어 간다. 계약 표시를 처음 남기는 일도 새로 시작하는 것으로 본다."""
    number, directory = declared(run)["workshop_contract"], run_dir(run)
    marks = ((f"private/{SEAL}",) if number in ("1.2", "1.3")
             else ("sources.json", "private/paths.json"))
    if not any(os.path.lexists(directory / name) for name in marks):
        raise WorkshopError("이전 버전으로는 새 작품을 시작하지 않습니다. 새 Run ID로 start를 실행하세요. 이미 "
                            "진행한 Run이면 시작 기록이 없어진 것이니 owner가 확인하세요.")


def contract(run):
    return verified_fields(run)["workshop_contract"]


def contract_fields(run):
    fields = verified_fields(run)
    if fields["workshop_contract"] not in CONTRACTS:
        raise WorkshopError("v1.0.0 Run에는 보호 계약 값이 없습니다.")
    return fields


def is_personal(run):
    return verified_fields(run).get("mode") == "personal"


def modern(run):
    """v1.0 이후의 계약인지. 1.4도 참이다. 권한 절차가 있는지는 single로 먼저 가른다."""
    return contract(run) in CONTRACTS


def creative(run):
    """감독 그래픽과 동결 기능을 지원하는 계약인지."""
    return contract(run) in ("1.2", "1.3", *DIRECT_CONTRACTS)


def keep_contract(run, fields):
    """v1.2 이후 Run을 처음 열 때 계약을 private에 표시하고, 그 뒤에는 표시와 맞춰 본다.

    처음에는 실작 허용 기록이 모두 갖춰져야 표시를 남긴다. 그래서 ingest를 포함한 어떤 명령도 그 전에는
    시작하지 않는다. 표시 없이 다른 자료가 있으면 다른 계약에서 옮겨 온 Run으로 보고 기록을 요구하기 전에
    멈춘다.

    표시에는 확인을 마친 첫 owner도 함께 봉인한다. owner가 바뀌었는지는 boundary가 보므로, 바뀐 뒤에도
    철회와 상태 확인은 할 수 있다.
    """
    home, value = inside(f"work/film-flow/{run}/private", "work/film-flow"), {"run": run, **fields}
    personal = fields.get("mode") == "personal"
    if os.path.lexists(home / (BOUNDARY if personal else PERSONAL)):
        raise WorkshopError("두 제작 모드의 허용 기록이 섞여 있습니다. 기존 Run의 모드를 바꾸지 마세요.")
    if os.path.lexists(home / SEAL):
        sealed = parse_json(read_bytes(home / SEAL, "계약 표시"), "계약 표시")
        if not worded(sealed.pop("owner", None)) or sealed != value:
            raise WorkshopError("계약 표시가 run.json과 다릅니다. 기록을 고쳐 맞추지 말고 owner가 확인하세요.")
        return
    allowed = (PERSONAL if personal else BOUNDARY, "gazetteer.tsv")
    if home.is_dir() and any(name not in allowed and not name.startswith(".")
                             for name in os.listdir(home)):
        raise WorkshopError("계약 표시가 없는 private 자료가 있습니다. 다른 계약으로 시작한 Run을 "
                            "올리지 않습니다. 새 Run을 만드세요.")
    if personal:
        personal_consent(run)
    else:
        boundary(run)
    write_json(private_dir(run) / SEAL, value | {"owner": owner(run)}, new=True, mode=0o400)


def owner(run):
    """run.json의 owner. 처음 봉인한 뒤에는 그 세션에서 바뀌지 않는다."""
    directory, record = run_record(run)
    value, seal = record.get("owner"), directory / "private" / SEAL
    if not worded(value):
        raise WorkshopError("run.json의 owner에 이 Run을 만든 Coordinator의 실제 세션을 적어야 합니다.")
    if (os.path.lexists(seal)
            and parse_json(read_bytes(seal, "계약 표시"), "계약 표시").get("owner") != value):
        raise WorkshopError("run.json의 owner가 이 Run을 시작한 세션과 다릅니다. 기록을 고쳐 맞추지 말고 "
                            "사용자가 확인하세요.")
    return value


def exact(value, keys, where):
    if not isinstance(value, dict) or value.keys() != set(keys):
        raise WorkshopError(f"boundary.json의 {where}에는 {', '.join(keys)}를 빠짐없이, 그것만 적습니다.")
    return value


def worded(*values):
    return all(isinstance(value, str) and value.strip() and value.isprintable()
               and len(value) <= 128 for value in values)


def already(value):
    """시간대가 있고 아직 오지 않은 때가 아닌 확인 시각."""
    try:
        moment = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    return moment.tzinfo is not None and moment <= datetime.now().astimezone()


def all_allowed(checks, keys, where):
    for key, row in exact(checks, keys, where).items():
        exact(row, ("state", "basis", "at"), f"{where}.{key}")
        if row["state"] != "allowed":
            raise WorkshopError(f"boundary.json의 {where}.{key}가 allowed가 아닙니다. 거절, 미결정, 확인 "
                                "불가는 모두 중단입니다.")
        if not worded(row["basis"]) or not already(row["at"]):
            raise WorkshopError(f"boundary.json의 {where}.{key}에는 근거의 식별자와, 시간대가 있는 지난 "
                                "확인 시각이 필요합니다.")


def boundary(run):
    """사용자가 private에 직접 적은 실작 허용 기록. 하나라도 빠지거나 allowed가 아니면 멈춘다.

    실행 환경이 이미 강제한 경계를 사용자가 확인했다는 기록이다. 격리를 만들거나 대신하지 않는다.
    coordinator는 한 명이고 run.json의 owner와 같은 세션이어야 한다.
    """
    run = safe_name(run, "RUN_ID")
    path = inside(f"work/film-flow/{run}/private/{BOUNDARY}", "work/film-flow")
    if not os.path.lexists(path):
        raise WorkshopError("실작 허용 기록이 없습니다. 사용자가 docs/workspace.md의 형식대로 "
                            "private/boundary.json을 직접 적은 뒤 시작합니다.")
    with open_regular(path, BOUNDARY) as file:
        state = os.fstat(file.fileno())
        if state.st_uid != os.getuid() or state.st_mode & 0o077:
            raise WorkshopError("boundary.json은 사용자만 읽고 쓸 수 있어야 합니다. 소유자를 확인하고 권한을 "
                                "600으로 바꾸세요.")
        record = parse_json(file.read(), BOUNDARY)
    exact(record, ("run", "workshop_contract", "checks", "roles"), "최상위")
    fields = declared(run)
    if (fields.get("mode") == "personal" or record["run"] != run
            or record["workshop_contract"] != fields["workshop_contract"]):
        raise WorkshopError("boundary.json이 이 Run의 Protected 계약과 다릅니다.")
    all_allowed(record["checks"], RUN_CHECKS, "checks")
    if not isinstance(record["roles"], list):
        raise WorkshopError("boundary.json의 roles는 목록이어야 합니다.")
    for number, row in enumerate(record["roles"]):
        exact(row, ("role", "model", "session", "checks"), f"roles[{number}]")
        if not worded(row["role"], row["model"], row["session"]):
            raise WorkshopError(f"boundary.json의 roles[{number}]에는 실제 역할, 모델, 세션을 적어야 합니다.")
        all_allowed(row["checks"], ROLE_CHECKS, f"roles[{number}].checks")
    if len({row["session"] for row in record["roles"]}) != len(record["roles"]):
        raise WorkshopError("boundary.json의 roles에는 세션마다 한 줄만 적습니다.")
    leads = [row for row in record["roles"] if row["role"].strip().casefold() == "coordinator"]
    if [row["role"] for row in leads] != ["coordinator"]:
        raise WorkshopError("boundary.json의 roles에는 coordinator를 정확히 한 줄 적어야 합니다.")
    if leads[0]["session"] != owner(run):
        raise WorkshopError("boundary.json의 coordinator 세션이 run.json의 owner와 다릅니다. 사용자가 이 Run을 "
                            "만든 세션을 확인하세요.")
    return record


def personal_consent(run):
    """개인 모드의 로컬 처리 허락. 자료 전송 허락은 장부에서 따로 확인한다."""
    directory, record = run_record(run)
    path = inside(f"work/film-flow/{run}/private/{PERSONAL}", "work/film-flow")
    if not os.path.lexists(path):
        raise WorkshopError("사용자가 먼저 자신의 터미널에서 personal start로 공유 환경 사용을 허락하세요.")
    with open_regular(path, PERSONAL) as file:
        state = os.fstat(file.fileno())
        if state.st_uid != os.getuid() or state.st_mode & 0o077:
            raise WorkshopError("Personal 허용 기록은 사용자만 열 수 있어야 합니다.")
        consent = parse_json(file.read(), PERSONAL)
    if (not already(consent.pop("at", None)) or consent != {
            "run": run, "owner": owner(run), "workshop_contract": "1.3",
            "mode": "personal", "shared_workspace": "accepted"}):
        raise WorkshopError("Personal 허락의 내용, 시각 또는 owner가 다릅니다.")
    approvals = record.get("approvals")
    if not isinstance(approvals, list) or not all(isinstance(row, dict) for row in approvals):
        raise WorkshopError("run.json에 approvals 목록이 필요합니다.")
    if (os.path.lexists(directory / "private" / "stopped.json")
            or any(row.get("approval") == 3 for row in approvals)):
        raise WorkshopError("종료된 Personal Run입니다. 상태와 철회만 확인하세요.")


def require_role(run, role, model, session, *, allow=None):
    """실제 허락과 세션을 전달과 재사용 직전에 다시 확인한다. 1.4에는 이 절차가 없다."""
    if single(run):
        return
    if is_personal(run):
        from .personal import require_recipient
        personal_consent(run)
        require_recipient(run, role, model, session, allow)
        return
    who = [role, model, session]
    if creative(run) and not any([row["role"], row["model"], row["session"]] == who
                                 for row in boundary(run)["roles"]):
        raise WorkshopError("실작 허용 기록에 이 역할, 모델, 세션이 없습니다. 사용자가 실제 격리를 확인해 "
                            "private/boundary.json에 적은 뒤 다시 하세요.")


def making(run):
    """새 자료를 만들 곳을 열기 직전. v1.2와 v1.3은 실작 허용 기록을 그때마다 다시 읽는다. 1.4는 계약만 본다.

    보류, 음소거, 철회, 상태 확인은 여기를 지나지 않으므로 기록이 막힌 뒤에도 할 수 있다.
    """
    fields = verified_fields(run)
    number = fields["workshop_contract"]
    if fields.get("mode") == "personal":
        personal_consent(run)
    elif number in ("1.2", "1.3"):
        boundary(run)
    return number in CONTRACTS


def legacy_only(run):
    """v1.0 함수는 가리지 않은 파일과 경로를 돌려준다. 보호 계약 Run에서는 어디서 불러도 멈춘다."""
    if modern(run):
        raise WorkshopError("보호 계약 Run에서는 쓸 수 없는 예전 방식입니다. 보호를 거치는 명령을 쓰세요.")


def private_dir(run, name=""):
    """보호 계약의 원본, 추적, 보호 전 중간 파일을 두는 곳. 소유자만 열 수 있다."""
    base = f"work/film-flow/{safe_name(run, 'RUN_ID')}/private"
    path = inside(f"{base}/{name}" if name else base, base)
    previous = os.umask(0o077)
    try:
        path.mkdir(parents=True, exist_ok=True)
    finally:
        os.umask(previous)
    inside(base, base).chmod(0o700)
    return path


def cache_dir(run, name):
    """보호 계약의 캐시는 해제 전 자료이므로 공용 cache/가 아니라 private 안에 둔다."""
    if making(run):
        return private_dir(run, f"cache/{name}")
    return folder(f"cache/{safe_name(run, 'RUN_ID')}/{name}")


def cache_key(run, *parts):
    """캐시는 항상 Run과 엔진 버전에 묶는다. 나머지는 호출한 쪽의 실제 의존값이다."""
    body = json.dumps([ENGINES[contract(run)], safe_name(run, "RUN_ID"), *parts],
                      ensure_ascii=False, sort_keys=True, default=str)
    return digest(body.encode())[:40]


def stable_digest(value):
    """순서와 표기가 달라져도 같은 내용이면 같은 값이 나온다."""
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True).encode())


class Study:
    """한 번 발행한 분석 묶음. 읽을 때마다 발행 당시의 해시와 맞춰 본다."""

    def __init__(self, directory, files, version):
        self.directory, self.files, self.version = directory, files, version

    def read(self, name, default=None):
        if name not in self.files:
            return default
        data = read_bytes(self.directory / name, "분석")
        if digest(data) != self.files[name]:
            raise WorkshopError("분석 파일이 발행한 내용과 다릅니다. 이 버전을 쓰지 않습니다.")
        return parse_json(data, "분석")


def study(run):
    """가장 최근의 분석. 아직 없으면 빈 묶음이다."""
    base = private_dir(run, "analysis")
    names = sorted((p.name for p in base.iterdir() if re.fullmatch(r"A[0-9]{4,}", p.name)),
                   key=lambda name: int(name[1:]))
    if not names:
        return Study(base, {}, None)
    manifest = parse_json(read_bytes(base / names[-1] / "manifest.json", "분석 목록"), "분석 목록")
    if manifest.get("version") != names[-1] or not isinstance(manifest.get("files"), dict):
        raise WorkshopError("분석 목록이 올바르지 않습니다.")
    return Study(base / names[-1], manifest["files"], names[-1])


def issue(run, changes):
    """바뀐 분석만 새로 쓰고 나머지는 이어받아 다음 버전으로 한꺼번에 발행한다."""
    past = study(run)
    base = private_dir(run, "analysis")
    version = f"A{int(past.version[1:]) + 1 if past.version else 1:04d}"
    with scratch(run) as room:
        fresh, files = room / version, {}
        fresh.mkdir()
        for name in {**past.files, **changes}:
            target = fresh / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if name in changes:
                target.write_text(json.dumps(changes[name], ensure_ascii=False), encoding="utf-8")
                target.chmod(0o400)
                files[name] = file_digest(target)
            else:
                os.link(regular(past.directory / name, "분석"), target)
                files[name] = past.files[name]
        write_json(fresh / "manifest.json", {"version": version, "parent": past.version,
                                             "at": now(), "files": files}, mode=0o400)
        os.rename(fresh, base / version)
    return study(run)


def upcoming(run):
    """다음에 발행할 분석 번호. 새로 생긴 보류가 어느 확인보다 뒤인지 가리는 데 쓴다."""
    version = study(run).version
    return int(version[1:]) + 1 if version else 1


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def only_user():
    """터미널이 없는 실행은 사용자가 아니라고 본다. 모델 세션의 격리를 대신하지는 않는다."""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise WorkshopError("사용자가 자신의 터미널에서 직접 해야 하는 일입니다.")


def confirm(question, answer):
    """보호를 느슨하게 하거나 원본을 여는 일은 사용자가 자신의 터미널에서 직접 정한다."""
    only_user()
    print(question)
    if input(f"확정하려면 {answer} 를 그대로 입력하세요. ").strip() != answer:
        raise WorkshopError("확정하지 않았습니다. 바뀐 것은 없습니다.")


def ready(path):
    """완성된 캐시가 있는지 본다. 링크나 폴더가 놓여 있으면 쓰지 않는다."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise WorkshopError("캐시 자리에 일반 파일이 아닌 것이 있습니다.")
    return path.exists()


@contextlib.contextmanager
def scratch(run):
    place = private_dir(run, "tmp") if making(run) else cache_dir(run, "tmp")
    with tempfile.TemporaryDirectory(dir=place) as room:
        yield Path(room)


@contextlib.contextmanager
def lock(directory, *, wait=False):
    """한 디렉터리의 쓰기를 직렬화한다. 철회는 다른 쓰기가 끝나는 대로 처리한다."""
    flags = os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
    handle = os.open(directory / ".workshop.lock", flags, 0o600)
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX if wait else fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Busy("다른 Workshop 작업이 이 Run에 쓰고 있습니다.") from None
        yield
    finally:
        os.close(handle)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    with open(path, "rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def parse_json(data, what):
    try:
        value = json.loads(data)
    except ValueError:
        raise WorkshopError(f"{what}이 올바른 JSON이 아닙니다.") from None
    if not isinstance(value, dict):
        raise WorkshopError(f"{what}의 최상위는 객체여야 합니다.")
    return value


def regular(path, what):
    if path.is_symlink() or not path.is_file():
        raise WorkshopError(f"{what} 파일이 없거나 일반 파일이 아닙니다.")
    return path


@contextlib.contextmanager
def open_regular(path, what):
    """링크를 따라가지 않고 일반 파일만 읽는다. 모델 세션이 쓰는 폴더는 확인한 뒤에도 바뀔 수 있다."""
    try:
        handle = os.open(regular(path, what), os.O_RDONLY | os.O_NONBLOCK | NO_LINKS)
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise WorkshopError(f"{what}: 심볼릭 링크가 있는 경로는 쓸 수 없습니다.") from None
        raise
    with open(handle, "rb") as file:
        if not stat.S_ISREG(os.fstat(handle).st_mode):
            raise WorkshopError(f"{what} 파일이 없거나 일반 파일이 아닙니다.")
        yield file


def read_bytes(path, what):
    with open_regular(path, what) as file:
        return file.read()


def publish(source, target):
    """완성한 파일을 기존 파일을 덮어쓰지 않고 제자리에 놓는다."""
    try:
        os.link(source, target)
    except FileExistsError:
        raise WorkshopError(f"이미 있는 결과는 덮어쓰지 않습니다: {target.name}") from None
    os.unlink(source)


def write_json(path, data, new=False, mode=0o644):
    temporary = path.with_name(f".{secrets.token_hex(8)}.tmp")
    try:
        with open(temporary, "x", encoding="utf-8") as handle:
            os.chmod(temporary, mode)
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        if new:
            publish(temporary, path)
        else:
            os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def tool(name):
    for prefix in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"):
        candidate = Path(prefix) / name
        if candidate.is_file():
            return str(candidate)
    found = shutil.which(name)
    if not found:
        raise WorkshopError(f"{name}을 찾을 수 없습니다. ffmpeg-full을 설치하세요.")
    return found


def quiet_env():
    """ffmpeg가 경로를 적은 보고서 파일을 남기지 않게 한다."""
    return {key: value for key, value in os.environ.items() if key != "FFREPORT"}


def reason_in(message):
    return next((text for mark, text in REASONS.items() if mark in message), None)


def execute(args, cwd=None, stdout=None, capture=False):
    """셸 없이 실행한다. 도구가 낸 문구에는 경로와 메타데이터가 섞이므로 그대로 옮기지 않는다."""
    output = subprocess.PIPE if capture else (stdout or subprocess.DEVNULL)
    done = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.PIPE,
                          cwd=cwd, env=quiet_env())
    message, name = done.stderr.decode("utf-8", "replace"), Path(args[0]).name
    reason = reason_in(message)
    lines = len(message.strip().splitlines())
    # macOS 창 시스템도 ffplay의 stderr에 알림을 쓰므로 ffplay만 줄 수로 실패를 단정하지 않는다.
    if done.returncode or reason or (lines and name != "ffplay"):
        raise ExecutionError(f"{name} 실행 실패 ({done.returncode}): "
                            f"{reason or '도구가 오류를 알렸습니다.'}",
                            tool=name, returncode=done.returncode)
    if lines:
        print(f"{name}: 오류나 시스템 알림이 {lines}줄 있었습니다. "
              "끝까지 재생됐는지 확인하세요.", file=sys.stderr)
    return done.stdout


def ffmpeg_args(*args):
    return [tool("ffmpeg"), "-nostdin", "-hide_banner", "-v", "error", "-n", "-xerror",
            "-abort_on", "empty_output+empty_output_stream", *map(str, args)]


def ffmpeg(*args, cwd=None, stdout=None, lasting=None):
    """lasting은 출력이 이어져야 할 초다. ffmpeg가 끝내며 알린 시각이 그보다 짧으면 결과를 쓰지 않는다."""
    if lasting is None:
        return execute(ffmpeg_args(*args), cwd=cwd, stdout=stdout)
    said = execute(ffmpeg_args("-progress", "pipe:1", *args), cwd=cwd, capture=True)
    lines = said.decode("ascii", "replace").split()
    ends = [line.partition("=")[2] for line in lines if line.startswith("out_time_us=")]
    short = ends and ends[-1].isdigit() and int(ends[-1]) < (lasting - Fraction(1, 4)) * 10**6
    if short or lines[-1:] != ["progress=end"]:
        raise ExecutionError("ffmpeg가 약속한 길이까지 쓰지 못해 결과를 버렸습니다.")
    return said
