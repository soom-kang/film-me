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
from pathlib import Path, PurePosixPath

ROOT = Path.cwd().resolve()
ENGINES = {"1.0": "3", "1.1": "4"}
CONTRACT = {"skill_version": "1.1.0", "workflow": "v7", "workshop_contract": "1.1",
            "engine": ENGINES["1.1"]}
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


def contract(run):
    """run.json이 정한 Workshop 계약. 편집 파일이 없어도 모든 명령이 이 값부터 읽는다.

    v1.1은 다섯 값이 모두 맞아야 하고, v1.0은 기록으로 확인된 Run만 받는다. 어느 쪽도 아니면
    추측하지 않는다. private 폴더는 v1.1만 만들므로 기록을 고쳐 강등한 Run을 알아낼 수 있다.
    """
    directory = run_dir(run)
    record = parse_json(read_bytes(directory / "run.json", "run.json"), "run.json")
    if record.get("run") != directory.name:
        raise WorkshopError("run.json의 run이 이 Run과 다릅니다.")
    if record.get("skill_version") == "1.0.0":
        plain = ("workshop_contract" not in record and record.get("workflow") in (None, "v7")
                 and record.get("engine") in (None, ENGINES["1.0"]))
        if not plain or os.path.lexists(directory / "private"):
            raise WorkshopError("v1.0.0과 v1.1.0 기록이 섞인 Run입니다. 계약을 낮추지 않습니다.")
        return "1.0"
    wrong = sorted(key for key, value in CONTRACT.items() if record.get(key) != value)
    if wrong:
        raise WorkshopError(f"run.json의 계약 값이 없거나 다릅니다: {', '.join(wrong)}")
    return "1.1"


def modern(run):
    return contract(run) == "1.1"


def legacy_only(run):
    """v1.0 함수는 가리지 않은 파일과 경로를 돌려준다. v1.1 Run에서는 어디서 불러도 멈춘다."""
    if modern(run):
        raise WorkshopError("v1.1 Run에서는 쓸 수 없는 예전 방식입니다. 보호를 거치는 명령을 쓰세요.")


def private_dir(run, name=""):
    """v1.1의 원본, 추적, 보호 전 중간 파일을 두는 곳. 소유자만 열 수 있다."""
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
    """v1.1의 캐시는 해제 전 자료이므로 공용 cache/가 아니라 private 안에 둔다."""
    if modern(run):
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
    place = private_dir(run, "tmp") if modern(run) else cache_dir(run, "tmp")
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
            raise WorkshopError("다른 Workshop 작업이 이 Run에 쓰고 있습니다.") from None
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
        raise WorkshopError(f"{name} 실행 실패 ({done.returncode}): "
                            f"{reason or '도구가 오류를 알렸습니다.'}")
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
        raise WorkshopError("ffmpeg가 약속한 길이까지 쓰지 못해 결과를 버렸습니다.")
    return said
