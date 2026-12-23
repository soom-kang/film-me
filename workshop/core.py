"""경로, JSON, 잠금, 캐시, 외부 프로세스처럼 모든 모듈이 함께 쓰는 기반."""

import contextlib
import fcntl
import hashlib
import json
import math
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from fractions import Fraction
from pathlib import Path, PurePosixPath

ROOT = Path.cwd().resolve()
ENGINE = "3"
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


def cache_dir(run, name):
    return folder(f"cache/{safe_name(run, 'RUN_ID')}/{name}")


def cache_key(run, *parts):
    """캐시는 항상 Run과 엔진 버전에 묶는다. 나머지는 호출한 쪽의 실제 의존값이다."""
    body = json.dumps([ENGINE, safe_name(run, "RUN_ID"), *parts], ensure_ascii=False,
                      sort_keys=True, default=str)
    return digest(body.encode())[:40]


def ready(path):
    """완성된 캐시가 있는지 본다. 링크나 폴더가 놓여 있으면 쓰지 않는다."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise WorkshopError("캐시 자리에 일반 파일이 아닌 것이 있습니다.")
    return path.exists()


@contextlib.contextmanager
def scratch(run):
    with tempfile.TemporaryDirectory(dir=cache_dir(run, "tmp")) as room:
        yield Path(room)


@contextlib.contextmanager
def lock(directory):
    """한 Run에는 한 번에 하나의 Workshop writer만 허용한다."""
    flags = os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
    handle = os.open(directory / ".workshop.lock", flags, 0o600)
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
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


def read_bytes(path, what):
    return regular(path, what).read_bytes()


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


def execute(args, cwd=None, stdout=None, capture=False):
    """셸 없이 실행한다. 도구가 낸 문구에는 경로와 메타데이터가 섞이므로 그대로 옮기지 않는다."""
    env = {key: value for key, value in os.environ.items() if key != "FFREPORT"}
    output = subprocess.PIPE if capture else (stdout or subprocess.DEVNULL)
    done = subprocess.run(
        args, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.PIPE, cwd=cwd, env=env
    )
    message, name = done.stderr.decode("utf-8", "replace"), Path(args[0]).name
    reason = next((text for mark, text in REASONS.items() if mark in message), None)
    lines = len(message.strip().splitlines())
    # macOS 창 시스템도 ffplay의 stderr에 알림을 쓰므로 ffplay만 줄 수로 실패를 단정하지 않는다.
    if done.returncode or reason or (lines and name != "ffplay"):
        raise WorkshopError(f"{name} 실행 실패 ({done.returncode}): "
                            f"{reason or '도구가 오류를 알렸습니다.'}")
    if lines:
        print(f"{name}: 오류나 시스템 알림이 {lines}줄 있었습니다. "
              "끝까지 재생됐는지 확인하세요.", file=sys.stderr)
    return done.stdout


def ffmpeg(*args, cwd=None, stdout=None):
    base = [tool("ffmpeg"), "-nostdin", "-hide_banner", "-v", "error", "-n", "-xerror",
            "-abort_on", "empty_output+empty_output_stream"]
    return execute([*base, *map(str, args)], cwd=cwd, stdout=stdout)
