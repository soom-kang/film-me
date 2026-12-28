"""로컬 FilmVision의 빌드와 실행, 프로세스 사이를 잇는 파이프.

프레임은 디스크에 펼치지 않고 파이프로만 흐른다. 어느 한쪽이라도 실패하면 모두 멈추고, 만들던
파일은 부른 쪽의 scratch와 함께 사라진다. FilmVision에는 네트워크 기능이 없다.
"""

import functools
import itertools
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

from .core import (
    ExecutionError, WorkshopError, digest, execute, ffmpeg_args, file_digest, folder, quiet_env, ready, reason_in,
    tool,
)

HERE = Path(__file__).resolve().parent / "vision"
# Stream.swift의 toolVersion, protocolVersion과 같은 값이다.
VERSION = "1.3.0"
PROTOCOL = 2
ELLIPSE_PROTOCOL = 3
RAW = "rgba64le"
SEEN = "bgra"
FAULTS = {
    "usage": "명령 형식이 다릅니다.",
    "job": "작업 기록을 읽을 수 없습니다.",
    "input": "받은 프레임 수나 크기가 약속과 다릅니다.",
    "order": "프레임의 원본 시각이 작업 기록과 맞지 않습니다.",
    "output": "결과를 끝까지 쓰지 못했습니다.",
    "render": "프레임을 끝까지 그리지 못했습니다.",
    "vision": "이 macOS의 Vision이 요청을 처리하지 못했습니다.",
    "memory": "프레임을 담을 메모리가 부족합니다.",
}


def sources():
    return [HERE / "Package.swift", *sorted((HERE / "Sources").rglob("*.swift"))]


def mark(path):
    """파일이 바뀌면 반드시 달라지는 값. 같은 명령 안에서 도구가 교체돼도 알아낸다."""
    seen = os.stat(path)
    return str(path), seen.st_ino, seen.st_size, seen.st_mtime_ns, seen.st_ctime_ns


@functools.lru_cache(maxsize=8)
def content(marked):
    return file_digest(marked[0])


def executable():
    """소스 내용이 같으면 한 번 만든 실행 파일을 다시 쓴다. 내려받는 것은 없다.

    부를 때마다 소스와 실행 파일이 빌드한 그대로인지 다시 본다.
    """
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise WorkshopError("FilmVision은 Apple Silicon macOS에서만 씁니다.")
    stamp = digest(b"\0".join(path.name.encode() + b"\0" + path.read_bytes()
                              for path in sources()))[:16]
    home = folder(f"cache/filmvision/{stamp}")
    target, built_as = home / "FilmVision", home / "FilmVision.sha256"
    if ready(target) and ready(built_as):
        if content(mark(target)) != built_as.read_text(encoding="ascii").strip():
            raise WorkshopError("FilmVision 실행 파일이 이 기기에서 빌드한 것과 다릅니다. "
                                "cache/filmvision을 비우고 다시 빌드하세요.")
        return target, stamp
    swift = shutil.which("swift")
    if not swift:
        raise WorkshopError("Swift 도구를 찾을 수 없습니다. 다른 도구로 대신하지 않습니다.")
    print("FilmVision을 이 기기에서 한 번 빌드합니다.", flush=True)
    done = subprocess.run(
        [swift, "build", "-c", "release", "--package-path", str(HERE), "--scratch-path",
         str(home / "build"), "--product", "FilmVision"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    built = home / "build" / "release" / "FilmVision"
    if done.returncode or not built.is_file():
        raise ExecutionError("FilmVision을 빌드하지 못했습니다. Swift 도구와 macOS 버전을 확인하세요.")
    temporary, noted = home / f".{os.getpid()}.tmp", home / f".{os.getpid()}.sha256"
    shutil.copy2(built, temporary)
    noted.write_text(file_digest(temporary) + "\n", encoding="ascii")
    os.replace(noted, built_as)
    os.replace(temporary, target)
    shutil.rmtree(home / "build", ignore_errors=True)
    return target, stamp


@functools.lru_cache(maxsize=4)
def versions(program, encoder):
    vision = execute([program[0], "version"], capture=True).decode().strip()
    if vision != VERSION:
        raise WorkshopError("FilmVision의 버전이 이 Workshop과 다릅니다. 같은 배포본의 파일인지 "
                            "확인하세요.")
    return vision, execute([encoder[0], "-version"], capture=True).decode().split()[2]


def tools():
    """결과를 바꿀 수 있는 도구의 버전과 실제 파일. 캐시 키와 binding.json에 함께 넣는다."""
    program, stamp = executable()
    ours, encoder = mark(program), mark(tool("ffmpeg"))
    vision, version = versions(ours, encoder)
    return {"filmvision": f"{vision}+{stamp}", "filmvision_sha256": content(ours),
            "ffmpeg": version, "ffmpeg_sha256": content(encoder),
            "macos": f"{platform.mac_ver()[0]} ({platform.release()})"}


def stamps(path):
    """framecrc 출력에 적힌 PTS. 디코더가 실제로 내보낸 순서 그대로다."""
    return [int(line.split(",")[2]) for line in path.read_text(encoding="ascii").splitlines()
            if line and line[0] != "#"]


def encoded(path):
    """ffmpeg가 끝내며 -progress로 알린 화면 수. 끝났다고 알리지 않았으면 None이다."""
    lines = path.read_text(encoding="ascii", errors="replace").split() if path.is_file() else []
    counts = [line.partition("=")[2] for line in lines if line.startswith("frame=")]
    done = lines[-1:] == ["progress=end"] and counts and counts[-1].isdigit()
    return int(counts[-1]) if done else None


class Chain:
    """앞 프로세스의 출력이 다음 프로세스의 입력이 되는 묶음."""

    def __init__(self, room):
        self.room, self.parts, self.reports, self.promises = room, [], [], []
        self.written = []

    def __enter__(self):
        return self

    def __exit__(self, kind, error, trace):
        for _, process, _ in self.parts:
            if process.stdin:
                try:
                    process.stdin.close()
                except BrokenPipeError:
                    pass
        if kind is not None and not issubclass(kind, BrokenPipeError):
            self.stop()
            return False
        self.finish()
        return False

    def start(self, args, source=None, feeds=(), write=False, read=False):
        """source는 표준 입력으로, feeds는 같은 번호의 파일 서술자로 물려준다."""
        log = tempfile.TemporaryFile(dir=self.room)
        given = [*([source] if source else []), *feeds]
        process = subprocess.Popen(
            [str(arg) for arg in args], cwd=self.room, env=quiet_env(), stderr=log,
            stdin=source.stdout if source else subprocess.PIPE if write else subprocess.DEVNULL,
            stdout=subprocess.PIPE if read else subprocess.DEVNULL,
            pass_fds=[item.stdout.fileno() for item in feeds])
        for item in given:
            # 부모가 계속 쥐고 있으면 뒤쪽이 멈췄을 때 앞쪽이 끝나지 않는다.
            item.stdout.close()
        self.parts.append((Path(str(args[0])).name, process, log))
        return process

    def ffmpeg(self, *args, frames=None, **pipes):
        """frames는 이 인코딩이 써야 할 화면 수다. ffmpeg가 끝내며 알린 수와 다르면 결과를 버린다."""
        if frames is not None:
            name = f"{len(self.written)}.progress"
            self.written.append((name, frames))
            args = ("-progress", name, *args)
        return self.start(ffmpeg_args(*args), **pipes)

    def vision(self, action, job, source, frames=None, name="", wanted=()):
        """frames는 내야 할 출력 수, wanted는 `name.pts`에 차례로 나와야 할 원본 PTS다."""
        self.promises.append((frames, name, list(wanted)))
        return self.start([executable()[0], action, job], source=source, read=True)

    def stop(self):
        for _, process, _ in self.parts:
            if process.poll() is None:
                process.kill()
        for _, process, log in self.parts:
            process.wait()
            if process.stdout and not process.stdout.closed:
                process.stdout.close()
            log.close()

    def finish(self):
        """모두 끝나기를 기다린 뒤, 가장 앞에서 난 실제 원인을 알린다."""
        faults, echoes = [], []
        for name, process, log in self.parts:
            if process.stdout and not process.stdout.closed:
                process.stdout.close()
            code = process.wait()
            log.seek(0)
            message = log.read().decode("utf-8", "replace")
            log.close()
            if name == "FilmVision":
                fault = self.judge(code, message)
            else:
                reason = reason_in(message)
                fault = (reason or "도구가 오류를 알렸습니다.") if code or message.strip() else None
            if fault:
                # 다른 쪽이 먼저 죽어 파이프가 끊긴 것은 원인이 아니라 결과다.
                echo = code == -13 or "Broken pipe" in message
                (echoes if echo else faults).append(ExecutionError(
                    f"{name} 실행 실패 ({code}): {fault}", tool=name, returncode=code))
        self.parts = []
        if faults or echoes:
            raise (faults or echoes)[0]
        self.settle()

    def settle(self):
        """고른 프레임이 고른 순서대로 흘렀는지 맞춘다. 가림은 PTS로 정하므로 어긋나면 버린다."""
        for (frames, name, wanted), report in zip(self.promises, self.reports, strict=True):
            if frames is None:
                continue
            came = stamps(self.room / f"{name}.pts") if wanted else []
            if report["frames"] != frames or report["reads"] != len(wanted) or came != wanted:
                raise ExecutionError("FilmVision이 처리한 프레임이 고른 원본 프레임과 달라 결과를 "
                                    "버렸습니다.")
        if any(encoded(self.room / name) != frames for name, frames in self.written):
            raise ExecutionError("ffmpeg가 약속한 화면 수를 쓰지 못해 결과를 버렸습니다.")

    def judge(self, code, message):
        lines = [line for line in message.splitlines() if line.startswith("{")]
        try:
            report = json.loads(lines[-1]) if lines else {}
        except ValueError:
            report = {}
        if code or not {"frames", "reads"} <= report.keys():
            return FAULTS.get(report.get("fault"), "원인을 알 수 없는 오류입니다.")
        self.reports.append(report)
        return None


def write_job(path, header, records=()):
    """첫 줄은 전체 약속, 다음 줄부터 출력 프레임 하나씩. 길어도 한 줄씩만 쓴다."""
    if "sourceAlpha" in header:
        # 구버전 디코더가 모르는 가림 필드를 무시한 채 합성하지 못하게 한다.
        if not isinstance(records, (tuple, list)):
            records = list(records)
        if any("ellipses" in row for row in records):
            header = header | {"version": ELLIPSE_PROTOCOL}
    with open(path, "x", encoding="ascii") as handle:
        for row in itertools.chain([header], records):
            handle.write(json.dumps(row, separators=(",", ":")) + "\n")
    return path


def compose_header(size, canvas, records, reads, source_alpha=False, keep_alpha=False):
    return {"version": PROTOCOL, "format": RAW, "input": list(size), "output": list(canvas),
            "records": records, "reads": reads, "sourceAlpha": source_alpha,
            "keepAlpha": keep_alpha}


def record(read, turn, veils, layout, pts=None, skin=None, blank=False):
    """출력 프레임 하나에 적용할 변환. 좌표는 회전 전 저장 픽셀의 비율이다.

    pts는 이 변환을 계산한 원본 프레임이다. FilmVision은 들고 있는 프레임과 다르면 멈춘다. 빈 화면에는
    pts도 read도 없다.
    layout은 기울기 보정이 덮는 배율 cover, 바른 화면의 crop, 출력 픽셀의 place를 담는다.
    """
    circles, boxes = veils
    if any(isinstance(item, dict) for item in circles):
        if boxes or skin or not all(isinstance(item, dict) and set(item) == {"ellipse"}
                                    and len(item["ellipse"]) == 6 for item in circles):
            raise WorkshopError("타원 가림과 앞선 계약의 필드를 한 화면에 섞을 수 없습니다.")
        layout = layout | {"ellipses": [item["ellipse"] for item in circles]}
        circles = []
    return {"read": read, "blank": blank, "pts": pts, "rotate": turn[0], "tilt": turn[1],
            "circles": circles, "boxes": boxes, "skin": skin, **layout}


def detect_header(size, turn, interval, bridge, tiles):
    return {"version": PROTOCOL, "format": SEEN, "input": list(size), "turn": turn,
            "interval": interval, "bridge": bridge, "tiles": tiles}


def outline_header(size, records):
    return {"version": PROTOCOL, "format": SEEN, "input": list(size), "records": records}


def raw_input(size, fps, descriptor):
    return ["-f", "rawvideo", "-pixel_format", RAW, "-video_size", f"{size[0]}x{size[1]}",
            "-framerate", str(fps), "-i", f"pipe:{descriptor}"]
