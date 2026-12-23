"""원본 목록, 버전, 프록시, 구간 보기, 한국어 전사.

원본 ms는 첫 표시 프레임을 0으로 센다. 그보다 먼저 시작한 소리는 음수다.
만든 파일의 시각은 언제나 `원본 ms = 파일 ms + offset_ms`로 되돌린다.
"""

import json
import math
import os
import re
from datetime import datetime
from fractions import Fraction
from pathlib import Path, PurePosixPath

from .core import (
    CLEAN, RATE, ROOT, WorkshopError, cache_dir, cache_key, execute, ffmpeg, file_digest, inside,
    lock, nearest, parse_json, read_bytes, ready, run_dir, safe_name, scratch, tool, write_json,
)

DEMUXERS = {
    ".mov": "mov", ".mp4": "mov", ".m4v": "mov", ".m4a": "mov",
    ".mkv": "matroska", ".webm": "matroska", ".wav": "wav", ".flac": "flac",
    ".jpg": "jpeg_pipe", ".jpeg": "jpeg_pipe", ".png": "png_pipe",
}
MODEL = "mlx-community/whisper-large-v3-mlx"
STILL_PROXY_MS = 5000
STILL_VIEW_LIMIT_MS = 600000
SMALL = ("scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2:"
         "out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p")
PROXY = {
    "filter": SMALL,
    "video": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-bf", "0", "-a53cc", "0",
              "-fps_mode", "passthrough", "-enc_time_base", "1:90000",
              "-video_track_timescale", "90000"],
    "audio": ["-c:a", "aac", "-b:a", "160k"],
}
ALPHA = re.compile(r"yuva|gbrap|rgba|bgra|argb|abgr|ya8|ya16|pal8")


def identity(entry):
    """결과를 바꾸는 원본 사실 전부. 캐시 키와 고정값에 똑같이 쓴다."""
    return {key: entry[key] for key in
            ("id", "version", "sha256", "kind", "demuxer", "video", "audio")}


def overlay_ready(run, entry):
    """이 Run의 assets에 등록한 알파 PNG와 MOV만 받는다. demuxer가 같은 MP4, M4V는 제외한다."""
    path, video = PurePosixPath(entry["path"]), entry["video"]
    return (path.is_relative_to(f"work/film-flow/{run}/assets")
            and path.suffix.lower() in (".png", ".mov") and video and video["alpha"])


def trusted(entry):
    """sources.json의 값은 경로와 명령 인자가 되므로 형식을 모두 확인한 뒤에만 쓴다."""
    try:
        still, video, audio = entry["kind"] == "still", entry["video"], entry["audio"]
        demuxer = DEMUXERS[PurePosixPath(entry["path"]).suffix.lower()]
        good = (
            safe_name(entry["id"], "원본 ID") == entry["id"]
            and isinstance(entry["version"], str)
            and entry["version"].strip() and entry["version"].isprintable()
            and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
            and entry["demuxer"] == demuxer and still == demuxer.endswith("_pipe")
            and (video or audio)
            and (still or entry["kind"] == ("video" if video else "audio"))
            and all(type(entry[key]) is int for key in ("size", "mtime_ns", "ctime_ns"))
            and (not video or (isinstance(video["transfer"], str)
                               and type(video["alpha"]) is bool
                               and video["rotation"] in (0, 90, 180, 270)))
        )
        for info in (video, audio):
            if info is None:
                continue
            good = good and type(info["stream"]) is int and info["stream"] >= 0
            if not still:
                good = (good and re.fullmatch(r"[1-9][0-9]*/[1-9][0-9]*", info["time_base"])
                        and type(info["first_pts"]) is int and type(info["end_pts"]) is int
                        and info["first_pts"] < info["end_pts"])
    except (KeyError, TypeError, AttributeError):
        good = False
    if not good:
        raise WorkshopError("sources.json에 형식이 잘못된 원본 항목이 있습니다.")
    return entry


def load_book(run):
    path = run_dir(run) / "sources.json"
    if not path.exists() and not path.is_symlink():
        return {"sources": [], "failures": []}
    book = parse_json(read_bytes(path, "sources.json"), "sources.json")
    for key in ("sources", "failures"):
        rows = book.setdefault(key, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise WorkshopError(f"sources.json의 {key}는 객체 목록이어야 합니다.")
    for entry in book["sources"]:
        trusted(entry)
    return book


def find(book, source_id, version=None):
    for entry in reversed(book["sources"]):
        if entry["id"] == source_id and version in (None, entry["version"]):
            return entry
    raise WorkshopError("요청한 원본 ID와 버전이 sources.json에 없습니다.")


def locate(run, value):
    return inside(value, "input", f"work/film-flow/{safe_name(run, 'RUN_ID')}/assets")


def marks(stat):
    return {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns, "ctime_ns": stat.st_ctime_ns}


def source_path(run, entry, strict=False):
    """등록한 버전과 같은 파일일 때만 경로를 준다. strict는 항상 내용을 다시 읽는다."""
    path = locate(run, entry["path"])
    label = f"{entry['id']} / {entry['version']}"
    if not path.is_file():
        raise WorkshopError(f"원본이 없습니다: {label}")
    same = all(entry[key] == value for key, value in marks(path.stat()).items())
    if (strict or not same) and file_digest(path) != entry["sha256"]:
        raise WorkshopError(f"원본 내용이 등록한 버전과 다릅니다: {label}")
    return path


def ffprobe(path, demuxer, *options):
    return execute([tool("ffprobe"), "-v", "error", "-protocol_whitelist", "file",
                    "-f", demuxer, *options, str(path)], capture=True)


def clock(path, demuxer, stream):
    """스트림 자신의 시계만 쓴다. 헤더에 없으면 패킷을 읽고, 그래도 없으면 보류한다."""
    first, length = stream.get("start_pts"), stream.get("duration_ts")
    if first is not None and length:
        end = int(first) + int(length)
    else:
        rows = ffprobe(path, demuxer, "-select_streams", str(stream["index"]),
                       "-show_entries", "packet=pts,duration,flags", "-of", "csv=p=0"
                       ).decode().split()
        try:
            # D 표시는 재생하지 않고 버리는 패킷이다.
            packets = [[int(value) for value in row.split(",")[:2]]
                       for row in rows if "D" not in row]
            first = min(pts for pts, _ in packets) if first is None else first
            end = max(pts + size for pts, size in packets)
        except ValueError:
            raise WorkshopError("스트림의 시작이나 끝 시각이 불분명해 등록을 보류합니다.") from None
    if end <= int(first):
        raise WorkshopError("스트림 길이가 불분명해 등록을 보류합니다.")
    return {"time_base": stream["time_base"], "first_pts": int(first), "end_pts": end}


def rotation(stream):
    """화면에 적용되는 시계 방향 회전. ffmpeg는 display matrix만 자동 적용하므로 태그와 다르면 보류한다."""
    rows = [row["rotation"] for row in stream.get("side_data_list", []) if "rotation" in row]
    turn = round(-float(rows[0])) % 360 if rows else 0
    tag = stream.get("tags", {}).get("rotate")
    if turn % 90 or (tag is not None and round(float(tag)) % 360 != turn):
        raise WorkshopError("회전 정보가 분명하지 않아 등록을 보류합니다.")
    return turn


def describe(path):
    demuxer = DEMUXERS.get(path.suffix.lower())
    if not demuxer:
        raise WorkshopError("지원하지 않는 파일 형식입니다.")
    before = marks(path.stat())
    data = json.loads(ffprobe(path, demuxer, "-show_streams", "-of", "json"))
    still, video, audio = demuxer.endswith("_pipe"), None, None
    for stream in data.get("streams", []):
        kind = stream.get("codec_type")
        cover = stream.get("disposition", {}).get("attached_pic")
        if kind == "video" and not video and not cover:
            if stream.get("sample_aspect_ratio", "1:1") not in ("1:1", "0:1"):
                raise WorkshopError("정사각 픽셀이 아닌 영상은 지원하지 않습니다.")
            turn, size = rotation(stream), [stream["width"], stream["height"]]
            width, height = reversed(size) if turn in (90, 270) else size
            video = {"stream": stream["index"], "width": width, "height": height,
                     "rotation": turn, "transfer": stream.get("color_transfer", ""),
                     "alpha": bool(ALPHA.match(stream.get("pix_fmt", "")))}
            if not still:
                video |= clock(path, demuxer, stream)
        elif kind == "audio" and not audio:
            audio = {"stream": stream["index"]} | clock(path, demuxer, stream)
    if not video and not audio:
        raise WorkshopError("쓸 수 있는 영상이나 소리가 없습니다.")
    content = file_digest(path)
    if marks(path.stat()) != before:
        raise WorkshopError("읽는 동안 파일이 바뀌었습니다. 복사가 끝난 뒤 다시 등록하세요.")
    return {"kind": "still" if still else "video" if video else "audio", "demuxer": demuxer,
            "sha256": content, "video": video, "audio": audio, "proxy": None} | before


def expand(run, values, single):
    """(상대 경로, 실패 이유)를 낸다. 열지 못한 폴더와 링크도 빠뜨리지 않는다."""
    for order, value in enumerate(values, 1):
        try:
            path = locate(run, value)
            directory = path.is_dir()
        except WorkshopError as error:
            yield f"({order}번째 인자: 허용하지 않은 경로)", str(error)
            continue
        except OSError:
            yield f"({order}번째 인자: 열 수 없는 경로)", "파일이나 폴더를 열 수 없습니다."
            continue
        if not directory:
            yield os.path.relpath(path, ROOT), None
            continue
        if single:
            yield os.path.relpath(path, ROOT), "--id는 파일 하나에만 쓸 수 있습니다."
            continue
        blocked, found = [], 0
        for base, folders, names in os.walk(path, onerror=blocked.append):
            links = [name for name in folders if os.path.islink(os.path.join(base, name))]
            folders[:] = sorted(n for n in folders if n not in links and not n.startswith("."))
            for name in sorted([*names, *links]):
                if not name.startswith("."):
                    found += 1
                    yield os.path.relpath(os.path.join(base, name), ROOT), None
        for error in blocked:
            yield os.path.relpath(error.filename or path, ROOT), "폴더를 열 수 없습니다."
        if not found and not blocked:
            yield os.path.relpath(path, ROOT), "폴더에 등록할 파일이 없습니다."


def register(run, book, value, version, source_id):
    path = locate(run, value)
    label = path.relative_to(ROOT).as_posix()
    if not path.is_file():
        raise WorkshopError("파일이 없습니다.")
    facts = describe(path)
    known = [e for e in book["sources"] if e["path"] == label]
    numbers = [int(m[1]) for e in book["sources"] if (m := re.fullmatch(r"S([0-9]+)", e["id"]))]
    chosen = source_id or (known[-1]["id"] if known else f"S{max(numbers, default=0) + 1:03d}")
    siblings = [e for e in book["sources"] if e["id"] == chosen]
    for entry in siblings:
        if entry["path"] == label and entry["sha256"] == facts["sha256"]:
            return f"{chosen}: 이미 등록한 내용입니다 ({entry['version']})"
    if any(e["version"] == version for e in siblings):
        raise WorkshopError(f"{chosen}에서 이미 쓴 버전 이름입니다.")
    book["sources"].append(trusted({"id": chosen, "path": label, "version": version} | facts))
    return f"{chosen}: {facts['kind']} 등록 ({version})"


def ingest(run, version, values, source_id=None):
    if not version.strip() or not version.isprintable():
        raise WorkshopError("버전 이름이 비었거나 쓸 수 없는 문자가 있습니다.")
    if source_id:
        source_id = safe_name(source_id, "원본 ID")
        if len(values) != 1:
            raise WorkshopError("--id는 파일 하나에만 쓸 수 있습니다.")
    directory, seen, failed = run_dir(run), 0, 0
    with lock(directory):
        book = load_book(run)
        for label, problem in expand(run, values, bool(source_id)):
            seen += 1
            try:
                if problem:
                    raise WorkshopError(problem)
                print(register(run, book, label, version, source_id))
            except (WorkshopError, OSError, KeyError, ValueError, TypeError) as error:
                failed += 1
                known = isinstance(error, WorkshopError)
                reason = str(error) if known else "파일을 읽거나 해석할 수 없습니다."
                number = f"F{len(book['failures']) + 1:03d}"
                book["failures"].append({
                    "id": number, "path": label, "version": version, "reason": reason,
                    "at": datetime.now().astimezone().isoformat(timespec="seconds")})
                print(f"{number}: 등록 실패. {reason}")
            write_json(directory / "sources.json", book)
    if not seen:
        raise WorkshopError("등록할 파일이 없습니다.")
    if failed:
        raise WorkshopError(f"{seen}개 가운데 {failed}개를 등록하지 못했습니다. "
                            "나머지는 등록했고, 실패는 list에 남겼습니다.")


def listing(run):
    """내용을 다시 읽어 버전 상태를 보여 준다. 경로는 출력하지 않는다."""
    book, rows = load_book(run), []
    for entry in book["sources"]:
        try:
            source_path(run, entry, strict=True)
            state = "그대로"
        except WorkshopError as error:
            state = str(error)
        except OSError:
            state = "원본을 읽을 수 없습니다."
        rows.append({"id": entry["id"], "version": entry["version"], "state": state,
                     "kind": entry["kind"], "sha256": entry["sha256"],
                     "video_ms": coverage(entry, "video"), "audio_ms": coverage(entry, "audio")})
    failures = [{key: row.get(key) for key in ("id", "version", "reason", "at")}
                for row in book["failures"]]
    return {"sources": rows, "failures": failures}


def origin(entry):
    """원본 ms의 0점. 첫 표시 프레임이며, 소리만 있으면 첫 소리다."""
    if entry["kind"] == "still":
        return Fraction(0)
    info = entry["video"] or entry["audio"]
    return info["first_pts"] * Fraction(info["time_base"])


def coverage(entry, kind):
    """스트림이 실제로 기록된 [시작, 끝) 원본 ms. 스트림이나 시간축이 없으면 None이다."""
    info = entry[kind]
    if not info or entry["kind"] == "still":
        return None
    base, zero = Fraction(info["time_base"]), origin(entry)
    return [math.floor((info["first_pts"] * base - zero) * 1000),
            math.ceil((info["end_pts"] * base - zero) * 1000)]


def limits(entry):
    if entry["kind"] == "still":
        return 0, STILL_VIEW_LIMIT_MS
    known = [span for kind in ("video", "audio") if (span := coverage(entry, kind))]
    return min(span[0] for span in known), max(span[1] for span in known)


def source_input(path, entry, seconds):
    demuxer = DEMUXERS.get(path.suffix.lower())
    if not demuxer or demuxer != entry["demuxer"]:
        raise WorkshopError("원본 확장자와 등록한 형식이 다릅니다.")
    seek = []
    if seconds > 1 and entry["kind"] != "still":
        seek = ["-seek_timestamp", "1", "-noaccurate_seek", "-ss", f"{float(seconds - 1):.6f}"]
    return ["-protocol_whitelist", "file", "-f", demuxer, *seek, "-i", str(path)]


def audio_chain(begin, end=None):
    """원본 시각 [begin, end)를 0부터 시작하는 48kHz 스테레오로 옮긴다."""
    first = nearest(begin * RATE)
    stop = "" if end is None else f":end_pts={nearest(end * RATE)}"
    return (f"aresample={RATE}:async=1,aformat=sample_fmts=flt:channel_layouts=stereo,"
            f"asettb=1/{RATE},atrim=start_pts={first}{stop},asetpts=PTS{-first:+d},"
            "aresample=async=1:first_pts=0")


def tone(entry):
    if entry["video"]["transfer"] not in ("arib-std-b67", "smpte2084"):
        return ""
    return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")


def excerpt(run, entry, target, start, end=None):
    """원본 ms [start, end)를 보기용 파일로 만든다. 영상과 소리의 PTS는 따로 유지한다."""
    path, video, audio = source_path(run, entry), entry["video"], entry["audio"]
    begin = origin(entry) + Fraction(start, 1000)
    stop = None if end is None else origin(entry) + Fraction(end, 1000)
    graph, maps = [], []

    def recorded(kind):
        span = coverage(entry, kind)
        return span and start < span[1] and (end is None or end > span[0])

    if entry["kind"] == "still":
        count = math.ceil((end - start) / 100)
        graph.append(f"[0:{video['stream']}]loop=loop={count}:size=1,settb=1/10,setpts=N,fps=10,"
                     f"trim=end_frame={count},{tone(entry)}{SMALL}[v]")
    elif recorded("video"):
        base = Fraction(video["time_base"])
        last = "" if stop is None else f":end_pts={math.ceil(stop / base)}"
        graph.append(f"[0:{video['stream']}]settb={video['time_base']},"
                     f"trim=start_pts={math.ceil(begin / base)}{last},settb=1/90000,"
                     f"setpts=PTS{-nearest(begin * 90000):+d},{tone(entry)}{SMALL}[v]")
    if graph:
        maps += ["-map", "[v]", *PROXY["video"]]
    if recorded("audio"):
        graph.append(f"[0:{audio['stream']}]{audio_chain(begin, stop)}[a]")
        maps += ["-map", "[a]", *PROXY["audio"]]
    if not graph:
        raise WorkshopError("이 구간에는 기록된 영상도 소리도 없습니다.")
    ffmpeg("-copyts", *source_input(path, entry, begin), "-filter_complex", ";".join(graph),
           *maps, *CLEAN, target)
    source_path(run, entry)


def proxy(run, source_id, version=None):
    directory = run_dir(run)
    with lock(directory):
        book = load_book(run)
        entry = find(book, source_id, version)
        still, offset = entry["kind"] == "still", limits(entry)[0]
        end = STILL_PROXY_MS if still else None
        source_path(run, entry, strict=True)
        key = cache_key(run, "proxy", identity(entry), PROXY, offset, end)
        target = cache_dir(run, "proxy") / f"{entry['id']}-{key}.mp4"
        if not ready(target):
            with scratch(run) as room:
                excerpt(run, entry, room / "out.mp4", offset, end)
                os.replace(room / "out.mp4", target)
        entry["proxy"] = {"path": target.relative_to(ROOT).as_posix(), "offset_ms": offset,
                          "settings": PROXY}
        if still:
            entry["proxy"]["still_view_ms"] = STILL_PROXY_MS
        write_json(directory / "sources.json", book)
    print(f"원본 ms = 프록시 ms + ({offset})")
    return target


def sound_note(entry, start, end):
    """스트림이 없는 것, 이 구간에 기록이 없는 것, 기록된 소리를 구분한다."""
    span = coverage(entry, "audio")
    if not span:
        return "소리 스트림이 없는 원본입니다."
    if end <= span[0] or start >= span[1]:
        return "소리 스트림은 있지만 이 구간에는 기록이 없습니다."
    if start < span[0] or end > span[1]:
        return f"소리는 {span[0]}~{span[1]}ms에만 기록되어 있습니다. 나머지는 채운 무음입니다."
    return "구간 전체에 소리가 기록되어 있습니다."


def view(run, source_id, version, start_ms, end_ms):
    with lock(run_dir(run)):
        entry = find(load_book(run), source_id, version)
        low, high = limits(entry)
        if not low <= start_ms < end_ms <= high:
            raise WorkshopError(f"보기 구간은 {low}~{high}ms 안이어야 합니다.")
        source_path(run, entry, strict=True)
        key = cache_key(run, "view", identity(entry), PROXY, start_ms, end_ms)
        target = cache_dir(run, "views") / f"{entry['id']}-{key}.mp4"
        if not ready(target):
            with scratch(run) as room:
                excerpt(run, entry, room / "out.mp4", start_ms, end_ms)
                os.replace(room / "out.mp4", target)
    print(f"원본 ms = 보기 ms + ({start_ms})")
    print(sound_note(entry, start_ms, end_ms))
    return target


def play(path):
    execute([tool("ffplay"), "-v", "error", "-autoexit", "-protocol_whitelist", "file",
             "-f", "mov", str(path)])


def to_pts(run, source_id, version, milliseconds):
    entry = find(load_book(run), source_id, version)
    if entry["kind"] == "still":
        raise WorkshopError("사진에는 원본 시간축이 없습니다. duration_ms를 쓰세요.")
    moment, result = origin(entry) + Fraction(milliseconds, 1000), {}
    for kind in ("video", "audio"):
        result[kind] = None
        if info := entry[kind]:
            pts = nearest(moment / Fraction(info["time_base"]))
            if info["first_pts"] <= pts < info["end_pts"]:
                result[kind] = {"pts": pts, "time_base": info["time_base"]}
    return result


def transcribe(run, source_id, version=None):
    with lock(run_dir(run)):
        entry = find(load_book(run), source_id, version)
        if not entry["audio"]:
            raise WorkshopError("소리 스트림이 없는 원본은 전사할 수 없습니다.")
        settings = {"path_or_hf_repo": MODEL, "language": "ko", "word_timestamps": True,
                    "condition_on_previous_text": False}
        span = coverage(entry, "audio")
        source_path(run, entry, strict=True)
        key = cache_key(run, "transcript", identity(entry), settings, span)
        target = cache_dir(run, "transcripts") / f"{entry['id']}-{key}.json"
        if not ready(target):
            result = listen(run, entry, span[0], settings)
            write_json(target, {
                "source": entry["id"], "version": entry["version"], "sha256": entry["sha256"],
                "settings": settings, "offset_ms": span[0], "audio_ms": span,
                "segments": result}, new=True)
    return target


def listen(run, entry, offset, settings):
    """첫 소리부터 전사하고, 모든 시각을 원본 ms로 바꿔 돌려준다."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    try:
        import mlx_whisper
        import numpy
    except ImportError:
        raise WorkshopError("mlx_whisper가 없습니다. 다른 모델로 대신하지 않습니다.") from None
    begin = origin(entry) + Fraction(offset, 1000)
    with scratch(run) as room:
        path = source_path(run, entry)
        ffmpeg("-copyts", *source_input(path, entry, begin),
               "-filter_complex", f"[0:{entry['audio']['stream']}]{audio_chain(begin)}[a]",
               "-map", "[a]", "-ac", "1", "-ar", "16000", "-f", "s16le", room / "a.pcm")
        source_path(run, entry)
        samples = numpy.fromfile(room / "a.pcm", dtype=numpy.int16).astype(numpy.float32)
    try:
        result = mlx_whisper.transcribe(samples / 32768.0, **settings)
    except Exception as error:
        raise WorkshopError(f"전사 실패 ({type(error).__name__}). 모델 캐시를 확인하세요.") from None

    def timed(item, text):
        return {"text": item[text].strip(), "in_ms": round(float(item["start"]) * 1000) + offset,
                "out_ms": round(float(item["end"]) * 1000) + offset}

    return [timed(s, "text") | {"words": [timed(w, "word") for w in s.get("words", [])]}
            for s in result["segments"]]
