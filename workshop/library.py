"""원본 목록, 버전, 프록시, 구간 보기, 한국어 전사.

원본 ms는 첫 표시 프레임을 0으로 센다. 그보다 먼저 시작한 소리는 음수다.
만든 파일의 시각은 언제나 `원본 ms = 파일 ms + offset_ms`로 되돌린다.
"""

import hashlib
import json
import math
import os
import re
import struct
import time
import unicodedata
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import PurePosixPath

from .core import (
    V8_CONTRACTS, CLEAN, CONTRACTS, DIRECT_CONTRACTS, RATE, ROOT, WorkflowIssue, WorkshopError,
    balanced, cache_dir, cache_key, contract, creative,
    execute, ffmpeg, file_digest, inside, legacy_only, lock, making, modern, nearest, open_regular,
    parse_json, private_dir, read_bytes, ready, run_dir, run_record, safe_name, scratch, single,
    supports_story, tool, verified_fields, write_json,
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
TAGS = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
TO_709 = "scale=out_color_matrix=bt709:out_range=tv"
BLOCK = RATE * 60
FRAME_BYTES = 8
MARKS = ("size", "mtime_ns", "ctime_ns")
LOCAL = ("path", *MARKS)
LOCKED = ("id", "version", "sha256", "kind", "demuxer", "video", "audio")
# 저장된 화면을 시계 방향으로 돌리는 필터. 자동회전을 끈 1.4의 보기에만 쓴다.
FLIP = {0: "", 90: "transpose=clock,", 180: "hflip,vflip,", 270: "transpose=cclock,"}


def label(entry):
    """원본 하나를 가리키는 안전한 이름. 파일 이름과 관계가 없다."""
    return f"{entry['id']}/{entry['version']}"


def proof(entry):
    """원본 내용을 대신하는 필드의 이름. 1.4는 전체 해시 대신 파일 변경 단서를 쓴다."""
    return "sha256" if "sha256" in entry else "revision"


def identity(entry):
    """결과를 바꾸는 원본 사실 전부. 캐시 키와 고정값에 똑같이 쓴다."""
    return {key: entry[key] for key in
            ("id", "version", proof(entry), "kind", "demuxer", "video", "audio")}


def overlay_ready(run, entry):
    """이 Run의 assets에 등록한 알파 PNG와 MOV만 받는다. demuxer가 같은 MP4, M4V는 제외한다."""
    path, video = PurePosixPath(entry["path"]), entry["video"]
    return (path.is_relative_to(f"work/film-flow/{run}/assets")
            and path.suffix.lower() in (".png", ".mov") and video and video["alpha"])


def traced(entry, direct, hashed):
    """1.4는 변경 단서만, 1.5는 단서와 전체 해시를 함께 보관한다."""
    if direct:
        clue = entry["revision"]
        if not (isinstance(clue, list) and len(clue) == 4 and all(type(v) is int for v in clue)):
            return False
        if not hashed:
            return "sha256" not in entry
        hint = entry.get("last_checked", [*clue, entry["ctime_ns"]])
        return (isinstance(hint, list) and len(hint) == 5 and all(type(v) is int for v in hint)
                and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
                and type(entry["ctime_ns"]) is int and type(entry.get("superseded", False)) is bool)
    return (re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
            and all(type(entry[key]) is int for key in MARKS))


def _capture_time(raw):
    """Parse strict stream times without interpreting a missing offset as local time."""
    if not isinstance(raw, str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\d(?:[T ]\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:?\d\d)?)?", raw):
        return None
    if len(raw) > 10 and re.search(r"[+-]\d\d:?[6-9]\d$", raw):
        return None
    try:
        stamp = datetime.fromisoformat(raw)
    except ValueError:
        return None
    offset = stamp.utcoffset()
    precision = "day" if len(raw) == 10 else "fraction" if "." in raw else "second"
    local = stamp.replace(tzinfo=None)
    return {"local_time": (local.date().isoformat() if precision == "day" else
                           local.isoformat(timespec="microseconds" if precision == "fraction" else "seconds")),
            "precision": precision,
            "utc_offset_minutes": None if offset is None else int(offset.total_seconds() // 60)}


def capture_hint(streams):
    """Keep only whitelisted time fields, never a raw tag dictionary."""
    values = []
    for stream in streams:
        if stream.get("codec_type") not in ("video", "audio") or stream.get("disposition", {}).get("attached_pic"):
            continue
        tags = stream.get("tags") or {}
        if isinstance(tags, dict) and (value := _capture_time(tags.get("creation_time"))):
            values.append(value)
    if not values:
        return None

    def instant(value):
        offset = value["utc_offset_minutes"]
        if offset is None:
            return ("day" if value["precision"] == "day" else "local",
                    datetime.fromisoformat(value["local_time"]))
        # Compare absolute instants even when two devices wrote different offsets or precision.
        wall = datetime.fromisoformat(value["local_time"]) - datetime.min
        return "utc", wall - timedelta(minutes=offset)

    first = values[0]
    return dict(first, source_tag="creation_time",
                conflict=any(instant(v) != instant(first) for v in values[1:]))


def _time_fields(entry):
    count, hint = entry["audio_stream_count"], entry["capture_hint"]
    if type(count) is not int or count < 0 or bool(count) != bool(entry["audio"]):
        return False
    if hint is None:
        return True
    if not isinstance(hint, dict):
        return False
    offset = hint["utc_offset_minutes"]
    parsed = _capture_time(hint["local_time"])
    return (parsed is not None and parsed["utc_offset_minutes"] is None
            and (offset is None or type(offset) is int and -1440 < offset < 1440
                 and parsed["precision"] != "day")
            and type(hint["conflict"]) is bool and hint == dict(
                parsed, utc_offset_minutes=offset, source_tag="creation_time", conflict=hint["conflict"]))


def trusted(entry, stored=False, direct=False, *, hashed=False, story=False):
    """sources.json의 값은 경로와 명령 인자가 되므로 형식을 모두 확인한 뒤에만 쓴다.

    stored는 v1.1의 항목이다. 크기는 회전 전 저장 픽셀이고 방향이 분명하지 않아도 등록한다.
    direct는 1.4와 1.5의 항목이다. 화면은 stored와 같게 적고 1.5에서는 해시도 확인한다.
    """
    try:
        still, video, audio = entry["kind"] == "still", entry["video"], entry["audio"]
        demuxer = DEMUXERS[PurePosixPath(entry["path"]).suffix.lower()]
        good = (
            safe_name(entry["id"], "원본 ID") == entry["id"]
            and isinstance(entry["version"], str)
            and entry["version"].strip() and entry["version"].isprintable()
            and traced(entry, direct, hashed)
            and (_time_fields(entry) if story else not {"capture_hint", "audio_stream_count"}.intersection(entry))
            and entry["demuxer"] == demuxer and still == demuxer.endswith("_pipe")
            and (video or audio)
            and (still or entry["kind"] == ("video" if video else "audio"))
            and (not video or (isinstance(video["transfer"], str)
                               and type(video["alpha"]) is bool
                               and video["rotation"] in (0, 90, 180, 270)))
            and (not video or not stored
                 or (type(video["settled"]) is bool and isinstance(video["matrix"], str)
                     and all(type(video[key]) is int and 2 <= video[key] <= 16384
                             for key in ("width", "height"))))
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


def load_book(run, *, page=None):
    fields = verified_fields(run)
    number = fields["workshop_contract"]
    path = run_dir(run) / "sources.json"
    stored, direct = number in CONTRACTS, number in DIRECT_CONTRACTS
    data = read_bytes(path, "sources.json") if path.exists() or path.is_symlink() else None
    if page is not None:
        # Only a single v8 survey page may reuse a parsed book. Reopen the file
        # every time, even if its stat hints have not changed.
        if number not in V8_CONTRACTS or data is None:
            raise WorkshopError("묶음 관찰의 원본 목록을 확인할 수 없습니다.")
        if page:
            if page["run"] != run or page["data"] != data:
                raise WorkshopError("묶음 관찰 중 원본 목록이 바뀌었습니다.")
            return page["book"]
    book = parse_json(data, "sources.json") if data is not None else {}
    for key in ("sources", "failures"):
        rows = book.setdefault(key, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise WorkshopError(f"sources.json의 {key}는 객체 목록이어야 합니다.")
    if stored and not direct:
        attach_records(run, book)
    hashed = number in V8_CONTRACTS
    story = supports_story(fields)
    for entry in book["sources"]:
        trusted(entry, stored, direct, hashed=hashed, story=story)
    if hashed:
        for item in book["failures"]:
            if (not isinstance(item.get("id"), str) or not re.fullmatch(r"[SF][0-9]+", item["id"])
                    or not isinstance(item.get("path"), str) or item.get("reason") not in (
                        "registration_pending", "user_excluded", "source_unreadable",
                        "source_unresolved", "source_changed")):
                raise WorkshopError("미결 원본의 로컬 별칭과 등록 사유를 확인하세요.")
    if direct and len({label(entry) for entry in book["sources"]}) != len(book["sources"]):
        raise WorkshopError("sources.json에 번호와 버전이 같은 원본이 두 번 있습니다.")
    if page is not None:
        page.update(run=run, data=data, book=book)
    return book


def read_records(run):
    """등록할 때 private에 적은 원본 기록. 아직 없으면 None이다."""
    path = private_dir(run) / "paths.json"
    if not path.exists() and not path.is_symlink():
        return None
    table = parse_json(read_bytes(path, "로컬 원본 기록"), "로컬 원본 기록")
    for key in ("sources", "failures"):
        rows = table.get(key)
        if not isinstance(rows, dict) or not all(isinstance(row, dict) for row in rows.values()):
            raise WorkshopError("로컬 원본 기록의 형식이 잘못되었습니다. 등록을 멈춥니다.")
    return table


def attach_records(run, book):
    """v1.1의 원본 사실은 private의 기록이 기준이고 sources.json은 번호를 보여 주는 목록이다.

    목록이 사라졌거나 일부만 남았으면 기록에서 되살린다. 기록과 다르거나 기록에 없는 항목은 믿지
    않고 멈춘다. 그래서 번호를 S001부터 다시 매기거나 다른 원본에 옛 번호를 붙이는 일이 없다.
    """
    table = read_records(run)
    if table is None:
        if book["sources"] or book["failures"]:
            raise WorkshopError("로컬 원본 기록이 없습니다. 번호를 새로 매기지 않고 멈춥니다. "
                                "private/paths.json을 되살리세요.")
        return
    shown = {}
    for entry in book["sources"]:
        name = f"{entry.get('id')}/{entry.get('version')}"
        row = table["sources"].get(name)
        if (row is None or name in shown or any(key in entry for key in LOCAL)
                or any(entry.get(key) != row.get(key) for key in LOCKED)):
            raise WorkshopError("sources.json이 등록할 때의 로컬 원본 기록과 다릅니다. "
                                "sources.json을 고치지 말고 owner가 확인하세요.")
        shown[name] = entry
    if any(row.get("id") not in table["failures"] for row in book["failures"]):
        raise WorkshopError("sources.json에 로컬 기록에 없는 등록 실패가 있습니다.")
    for name, row in table["sources"].items():
        if name != f"{row.get('id')}/{row.get('version')}":
            raise WorkshopError("로컬 원본 기록의 번호와 내용이 맞지 않습니다.")
    book["sources"] = [row | {"proxy": shown.get(name, {}).get("proxy")}
                       for name, row in table["sources"].items()]
    book["failures"] = [dict(row) for row in table["failures"].values()]


def save_book(run, book):
    directory = run_dir(run)
    if single(run) and balanced(run):
        write_json(directory / "sources.json", book, mode=0o600)
        return
    if single(run) or not modern(run):
        write_json(directory / "sources.json", book)
        return
    path = private_dir(run) / "paths.json"
    table = read_records(run) or {"sources": {}, "failures": {}}
    for entry in book["sources"]:
        row, past = {key: entry[key] for key in (*LOCKED, *LOCAL)}, table["sources"].get(label(entry))
        if past is not None and past != row:
            raise WorkshopError(f"{entry['id']}: 이미 등록한 버전의 기록은 바꾸지 않습니다.")
        table["sources"][label(entry)] = row
    for row in book["failures"]:
        table["failures"].setdefault(row["id"], row)

    def public(row):
        return {key: value for key, value in row.items() if key not in LOCAL}

    # 로컬 기록을 먼저 쓴다. 여기서 끊기면 다음에 읽을 때 기록에서 목록을 되살린다.
    write_json(path, table, mode=0o600)
    write_json(directory / "sources.json", {"sources": [public(e) for e in book["sources"]],
                                            "failures": [public(r) for r in book["failures"]]})


def find(book, source_id, version=None):
    for entry in reversed(book["sources"]):
        if entry["id"] == source_id and version in (None, entry["version"]):
            return entry
    raise WorkshopError("요청한 원본 ID와 버전이 sources.json에 없습니다.")


def locate(run, value):
    return inside(value, "input", f"work/film-flow/{safe_name(run, 'RUN_ID')}/assets")


def marks(stat):
    return {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns, "ctime_ns": stat.st_ctime_ns}


def source_revision(path):
    """1.4의 파일 변경 단서. 이 값까지 똑같게 바꿔치기한 파일은 알아내지 못한다."""
    return revision_hint(path.stat())


def revision_hint(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def unchanged_hint(entry, info):
    """마지막 내용 확인 뒤의 파일 단서. 배정에 기록된 최초 revision은 바꾸지 않는다."""
    return [*revision_hint(info), info.st_ctime_ns] == entry.get(
        "last_checked", [*entry["revision"], entry["ctime_ns"]])


def fingerprint(path, metrics):
    """열어 둔 파일과 경로가 읽기 전후 같은 대상을 가리키는지 확인한다."""
    with open_regular(path, "원본") as stream:
        before = os.fstat(stream.fileno())
        if not os.path.samestat(before, path.stat(follow_symlinks=False)):
            raise WorkshopError("원본 경로가 바뀌었습니다.")
        digest = hashlib.sha256()
        count = 0
        while data := stream.read(1024 * 1024):
            digest.update(data)
            count += len(data)
            metrics["bytes_read"] += len(data)
        same_file(path, before)
        after = os.fstat(stream.fileno())
        if marks(after) != marks(before) or count != before.st_size:
            raise WorkshopError("읽는 동안 원본이 바뀌었습니다.")
    return digest.hexdigest(), before


def same_file(path, before):
    inside(path.relative_to(ROOT), "input", "work/film-flow")
    after = path.stat(follow_symlinks=False)
    if not os.path.samestat(before, after) or marks(before) != marks(after):
        raise WorkshopError("읽는 동안 원본 경로 또는 파일이 바뀌었습니다.")


def current(book, name):
    """파일을 다시 읽지 않고 현재 판인지 확인한다. 내용 대조는 recheck가 맡는다."""
    if not isinstance(name, str):
        return False
    alias = name.partition("/")[0]
    entry = next((e for e in reversed(book["sources"]) if e["id"] == alias), None)
    return bool(entry and label(entry) == name and not entry.get("superseded"))


def source_path(run, entry, strict=False):
    """등록한 버전과 같은 파일일 때만 경로를 준다. strict는 항상 내용을 다시 읽는다.

    1.4는 strict여도 전체를 해시하지 않고 변경 단서만 맞춰 본다.
    """
    return source_reader(run)(entry, strict)


def source_reader(run):
    """한 번의 파일 묶음 대조에서만 계약을 공유한다. 파일과 권한은 매번 다시 연다."""
    direct = single(run)
    hashed = direct and balanced(run)

    def read(entry, strict=False):
        return _source_path(run, entry, strict, direct, hashed)

    return read


def _source_path(run, entry, strict, direct, hashed):
    if hashed:
        if entry.get("superseded"):
            raise WorkflowIssue("blocked", "source_changed", changed=[label(entry)], unreadable=[])
        try:
            path = locate(run, entry["path"])
            # 캐시를 쓰더라도 원본 파일 자체를 여는 권한이 아직 있어야 한다.
            with open_regular(path, "원본") as stream:
                info = os.fstat(stream.fileno())
                same_file(path, info)
            if not entry.get("sha256"):
                raise WorkshopError("원본 해시를 확인할 수 없습니다.")
            if strict or not unchanged_hint(entry, info):
                content, _ = fingerprint(path, {"bytes_read": 0})
                if content != entry["sha256"]:
                    raise WorkflowIssue("blocked", "source_changed", changed=[label(entry)], unreadable=[])
        except WorkflowIssue:
            raise
        except (OSError, WorkshopError):
            raise WorkflowIssue("blocked", "source_unreadable", changed=[], unreadable=[label(entry)]) from None
        return path
    path = locate(run, entry["path"])
    name = f"{entry['id']} / {entry['version']}"
    if not path.is_file():
        raise WorkshopError(f"원본이 없습니다: {name}")
    if direct:
        if source_revision(path) != tuple(entry["revision"]):
            raise WorkshopError(f"원본이 바뀌었습니다. 다시 연 뒤 이 원본을 쓴 컷만 고치세요: {name}")
        return path
    same = all(entry[key] == value for key, value in marks(path.stat()).items())
    if (strict or not same) and file_digest(path) != entry["sha256"]:
        raise WorkshopError(f"원본 내용이 등록한 버전과 다릅니다: {name}")
    return path


def outdated(run, entries):
    """지금 파일과 맞지 않는 항목의 (이름, 이유). 이 이름을 쓴 컷, 효과, 캐시, 출력만 만료시킨다."""
    found, read = {}, source_reader(run)
    for entry in entries:
        name = label(entry)
        if name not in found:
            try:
                read(entry)
                found[name] = None
            except WorkflowIssue:
                raise
            except WorkshopError as error:
                found[name] = str(error)
            except OSError:
                found[name] = f"원본을 읽을 수 없습니다: {entry['id']} / {entry['version']}"
    return [(name, why) for name, why in found.items() if why]


def assert_current(run, entries):
    """쓰려는 항목이 모두 지금 파일과 맞을 때만 지나간다."""
    if left := outdated(run, entries):
        raise WorkshopError(" ".join(why for _, why in left))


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


def turn_hint(stream, orientation):
    """파일에 적힌 회전과 그 정보가 분명한지. v1.1은 충돌하거나 비스듬해도 미확정으로 등록한다."""
    rows = [row["rotation"] for row in stream.get("side_data_list", []) if "rotation" in row]
    tag = stream.get("tags", {}).get("rotate")
    try:
        exact = round(-float(rows[0])) % 360 if rows else None
        named = round(float(tag)) % 360 if tag is not None else None
    except ValueError:
        return 0, False
    known = {value for value in (exact, named, orientation) if value is not None}
    turn = next((v for v in (exact, named, orientation) if v is not None), 0)
    return 90 * nearest(Fraction(turn, 90)) % 360, len(known) < 2 and turn % 90 == 0


def exif(path):
    """JPEG의 방향, 촬영 시각, GPS만 읽는다. 읽을 수 없으면 빈 값이다."""
    found = {}
    if path.suffix.lower() not in (".jpg", ".jpeg"):
        return found
    with open(path, "rb") as handle:
        data = handle.read(1 << 18)
    at = data.find(b"Exif\0\0", 0, 1 << 17)
    if at < 0:
        return found
    body = data[at + 6:]
    order = {b"II": "<", b"MM": ">"}.get(body[:2])
    sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}

    def table(start):
        rows = {}
        for index in range(struct.unpack_from(order + "H", body, start)[0]):
            tag, kind, count = struct.unpack_from(order + "HHI", body, start + 2 + index * 12)
            size, place = sizes.get(kind, 0) * count, start + 10 + index * 12
            if not size or size > 4096:
                continue
            if size > 4:
                place = struct.unpack_from(order + "I", body, place)[0]
            raw = body[place: place + size]
            if len(raw) < size:
                continue
            if kind == 2:
                rows[tag] = raw.split(b"\0")[0].decode("ascii", "replace")
            elif kind in (3, 4):
                rows[tag] = struct.unpack(f"{order}{count}{'H' if kind == 3 else 'I'}", raw)
            elif kind == 5:
                pairs = struct.unpack(f"{order}{count * 2}I", raw)
                rows[tag] = [a / b if b else 0.0 for a, b in zip(pairs[::2], pairs[1::2])]
        return rows

    try:
        main = table(struct.unpack_from(order + "I", body, 4)[0])
        found["turn"] = {1: 0, 3: 180, 6: 90, 8: 270}.get(main.get(0x0112, (None,))[0])
        detail = table(main[0x8769][0]) if 0x8769 in main else {}
        if 0x9003 in detail:
            found["taken_at"] = detail[0x9003] + detail.get(0x9011, "")
        place = table(main[0x8825][0]) if 0x8825 in main else {}
        if {1, 2, 3, 4} <= place.keys():
            degrees = [sum(v / 60 ** n for n, v in enumerate(place[key])) for key in (2, 4)]
            found["point"] = [degrees[0] * (-1 if place[1][:1] == "S" else 1),
                              degrees[1] * (-1 if place[3][:1] == "W" else 1)]
    except (struct.error, TypeError, IndexError, KeyError):
        # 깨진 표에서 일부만 읽은 값은 근거로 쓰지 않는다.
        return {}
    return found


def describe(path, stored=False, direct=False, *, story=False):
    """파일의 트랙, 길이, 방향. direct는 1.4이며 내용 전체를 읽는 해시를 구하지 않는다."""
    demuxer = DEMUXERS.get(path.suffix.lower())
    if not demuxer:
        raise WorkshopError("지원하지 않는 파일 형식입니다.")
    before = source_revision(path) if direct else marks(path.stat())
    data = json.loads(ffprobe(path, demuxer, "-show_streams", "-of", "json"))
    still, video, audio = demuxer.endswith("_pipe"), None, None
    for stream in data.get("streams", []):
        kind = stream.get("codec_type")
        cover = stream.get("disposition", {}).get("attached_pic")
        if kind == "video" and not video and not cover:
            if stream.get("sample_aspect_ratio", "1:1") not in ("1:1", "0:1"):
                raise WorkshopError("정사각 픽셀이 아닌 영상은 지원하지 않습니다.")
            size = [stream["width"], stream["height"]]
            if stored:
                (turn, settled), (width, height) = turn_hint(stream, exif(path).get("turn")), size
            else:
                turn = rotation(stream)
                width, height = reversed(size) if turn in (90, 270) else size
            video = {"stream": stream["index"], "width": width, "height": height,
                     "rotation": turn, "transfer": stream.get("color_transfer", ""),
                     "alpha": bool(ALPHA.match(stream.get("pix_fmt", "")))}
            if stored:
                video |= {"settled": settled, "matrix": stream.get("color_space", "")}
            if not still:
                video |= clock(path, demuxer, stream)
        elif kind == "audio" and not audio:
            audio = {"stream": stream["index"]} | clock(path, demuxer, stream)
    if not video and not audio:
        raise WorkshopError("쓸 수 있는 영상이나 소리가 없습니다.")
    if direct:
        if source_revision(path) != before:
            raise WorkshopError("읽는 동안 파일이 바뀌었습니다. 복사가 끝난 뒤 다시 여세요.")
        facts = {"kind": "still" if still else "video" if video else "audio", "demuxer": demuxer,
                 "revision": list(before), "video": video, "audio": audio, "proxy": None}
        if story:
            streams = data.get("streams", [])
            facts.update(capture_hint=capture_hint(streams),
                         audio_stream_count=sum(s.get("codec_type") == "audio" for s in streams))
        return facts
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


def own_graphic(run, facts):
    """이 Run의 gfx가 만들었거나 VM에서 돌려받은 영상과 내용이 같은지.

    에셋이나 원본으로 다시 등록하면 그린 세션이 받은 자료와 철회가 이 영상에서 끊긴다.
    """
    home = private_dir(run) / "graphics"
    for base in home.glob("j*") if home.is_dir() else ():
        note, movie = base / "result" / "result.json", base / "return" / "output.mov"
        if os.path.lexists(note):
            result = parse_json(read_bytes(note, "그래픽 결과"), "그래픽 결과")
            if facts["sha256"] in (result.get("sha256"), result.get("received_sha256")):
                return True
        if (movie.is_file() and not movie.is_symlink() and movie.stat().st_size == facts["size"]
                and file_digest(movie) == facts["sha256"]):
            return True
    return False


def next_id(book, place):
    """같은 경로면 쓰던 번호를, 처음 보는 경로면 다음 번호를 준다."""
    known = [e["id"] for e in book["sources"] if e["path"] == place]
    numbers = [int(m[1]) for e in book["sources"] if (m := re.fullmatch(r"S([0-9]+)", e["id"]))]
    return known[-1] if known else f"S{max(numbers, default=0) + 1:03d}"


def register(run, book, value, version, source_id):
    path, stored = locate(run, value), modern(run)
    place = path.relative_to(ROOT).as_posix()
    if not path.is_file():
        raise WorkshopError("파일이 없습니다.")
    facts = describe(path, stored)
    if facts["video"] and facts["video"]["alpha"] and creative(run) and own_graphic(run, facts):
        raise WorkshopError("이 Run의 gfx가 만든 그래픽입니다. 에셋으로 다시 등록하지 않고 edit.json의 "
                            "graphics로만 씁니다.")
    chosen = source_id or next_id(book, place)
    siblings = [e for e in book["sources"] if e["id"] == chosen]
    for entry in siblings:
        if entry["path"] == place and entry["sha256"] == facts["sha256"]:
            return f"{chosen}: 이미 등록한 내용입니다 ({entry['version']})"
    if any(e["version"] == version for e in siblings):
        raise WorkshopError(f"{chosen}에서 이미 쓴 버전 이름입니다.")
    book["sources"].append(
        trusted({"id": chosen, "path": place, "version": version} | facts, stored))
    unsettled = stored and facts["video"] and not facts["video"]["settled"]
    return (f"{chosen}: {facts['kind']} 등록 ({version})"
            f"{'. 방향 정보가 분명하지 않아 미확정으로 둡니다' if unsettled else ''}")


def ingest(run, version, values, source_id=None):
    if single(run):
        raise WorkshopError("이 작품은 등록 절차 없이 지정한 경로를 바로 엽니다. ingest를 쓰지 않습니다.")
    if not version.strip() or not version.isprintable():
        raise WorkshopError("버전 이름이 비었거나 쓸 수 없는 문자가 있습니다.")
    if source_id:
        source_id = safe_name(source_id, "원본 ID")
        if len(values) != 1:
            raise WorkshopError("--id는 파일 하나에만 쓸 수 있습니다.")
    directory, seen, failed = run_dir(run), 0, 0
    with lock(directory):
        # v1.2는 원본을 열기 직전에 실작 허용 기록을 다시 읽는다.
        making(run)
        book = load_book(run)
        for place, problem in expand(run, values, bool(source_id)):
            seen += 1
            try:
                if problem:
                    raise WorkshopError(problem)
                print(register(run, book, place, version, source_id))
            except (WorkshopError, OSError, KeyError, ValueError, TypeError) as error:
                failed += 1
                known = isinstance(error, WorkshopError)
                reason = str(error) if known else "파일을 읽거나 해석할 수 없습니다."
                number = f"F{len(book['failures']) + 1:03d}"
                book["failures"].append({
                    "id": number, "path": place, "version": version, "reason": reason,
                    "at": datetime.now().astimezone().isoformat(timespec="seconds")})
                print(f"{number}: 등록 실패. {reason}")
            save_book(run, book)
    if not seen:
        raise WorkshopError("등록할 파일이 없습니다.")
    if failed:
        raise WorkshopError(f"{seen}개 가운데 {failed}개를 등록하지 못했습니다. "
                            "나머지는 등록했고, 실패는 list에 남겼습니다.")


def admit(run, book, place):
    """1.4의 파일 하나. (항목, 앞선 버전)을 주며 바뀌지 않은 파일은 다시 살피지 않는다."""
    path = locate(run, place)
    if not path.is_file():
        raise WorkshopError("일반 파일이 아닙니다.")
    with open(path, "rb"):
        pass  # 권한이 없는 파일을 손상된 파일과 구별한다.
    known = [entry for entry in book["sources"] if entry["path"] == place]
    if known and tuple(known[-1]["revision"]) == source_revision(path):
        return known[-1], None
    entry = {"id": next_id(book, place), "path": place, "version": f"v{len(known) + 1}"}
    entry = trusted(entry | describe(path, True, True), True, True)
    book["sources"].append(entry)
    return entry, known[-1]["version"] if known else None


def admit_hashed(run, book, place, metrics):
    """확정한 내용만 1.5 원본 목록에 싣는다. 같은 내용의 재연결은 새 판이 아니다."""
    path = locate(run, place)
    known = [entry for entry in book["sources"] if entry["path"] == place]
    if not known and path.suffix.lower() not in DEMUXERS:
        raise WorkshopError("지원하지 않는 파일 형식입니다.")
    content, before = fingerprint(path, metrics)
    if known:
        previous = known[-1]
        if not previous.get("superseded") and previous["sha256"] == content:
            if not unchanged_hint(previous, before):
                previous["last_checked"] = [*revision_hint(before), before.st_ctime_ns]
            return previous, None
        # 내용이 달라졌음은 확정됐다. 새 파일의 스트림을 읽을 수 없어도 옛 판은 되살리지 않는다.
        previous["superseded"] = True
    story = supports_story(verified_fields(run))
    facts = describe(path, stored=True, direct=True, story=story)
    same_file(path, before)
    entry = trusted(facts | {"id": next_id(book, place), "path": place,
                             "version": f"v{len(known) + 1}", "sha256": content,
                             "ctime_ns": before.st_ctime_ns}, True, True, hashed=True, story=story)
    book["sources"].append(entry)
    return entry, known[-1]["version"] if known else None


def record_failure(book, place, reason):
    """성공한 적이 없는 요청에만 별도 번호를 붙인다. 복구한 뒤에도 번호를 재사용하지 않는다."""
    row = next((item for item in book["failures"] if item["path"] == place), None)
    if row is None:
        alias = next((e["id"] for e in book["sources"] if e["path"] == place), None)
        if alias is None:
            book["failure_seq"] = book.get("failure_seq", 0) + 1
            alias = f"F{book['failure_seq']:03d}"
        row = {"id": alias, "path": place}
        book["failures"].append(row)
    row["reason"] = reason
    return {"id": row["id"], "reason": reason}


def recheck(run, book, labels):
    """ledger 잠금 안에서 한 작업의 원본 판마다 한 번만 다시 읽는다."""
    if not balanced(run):
        raise WorkshopError("전체 내용 대조는 계약 1.5의 원본 판에만 적용합니다.")
    metrics = {"bytes_read": 0}
    start, changed, unreadable = time.monotonic(), [], []
    entries = {label(e): e for e in book["sources"]}
    dirty = False
    for name in dict.fromkeys(labels):
        if not current(book, name):
            changed.append(name)
            continue
        old = entries[name]
        last_checked = old.get("last_checked")
        try:
            _, previous = admit_hashed(run, book, old["path"], metrics)
        except (OSError, WorkshopError, KeyError, ValueError, TypeError, OverflowError):
            if old.get("superseded"):
                changed.append(name)
                record_failure(book, old["path"], "source_changed")
                dirty = True
            else:
                unreadable.append(name)
            continue
        if old.get("last_checked") != last_checked:
            dirty = True
        if previous:
            changed.append(name)
            dirty = True
        if any(row["path"] == old["path"] for row in book["failures"]):
            book["failures"] = [row for row in book["failures"] if row["path"] != old["path"]]
            dirty = True
    if dirty:
        save_book(run, book)
    reason = "source_changed" if changed else "source_unreadable" if unreadable else None
    return {"status": "blocked" if reason else "ready", "reason": reason, "changed": changed,
            "unreadable": unreadable, "elapsed_ms": round((time.monotonic() - start) * 1000), **metrics}


def open_hashed(run, paths):
    """요청 경로를 먼저 남긴다. 먼저 지정한 사건부터 열고 다음 파일을 읽는 사이 조사할 수 있다."""
    directory = run_dir(run)
    opened, changed, ask, failures = {}, [], [], []
    metrics = {"bytes_read": 0, "elapsed_ms": 0}
    with lock(private_dir(run, "registration")):
        pending, roots = {}, []
        for value in paths:
            roots.append(PurePosixPath(unicodedata.normalize("NFC", value)))
            for place, problem in expand(run, [value], False):
                if problem and place.startswith("("):
                    place = value  # 허용 밖 경로도 원래 요청에만 묶어 다른 인자의 실패와 구별한다.
                pending[unicodedata.normalize("NFC", place)] = problem
        with lock(directory, wait=True):
            book = load_book(run)
            denied = {item["source"] for item in run_record(run)[1]["limits"]["sources"]
                      if item["ranges"] == "all" and "track" not in item}
            excluded = [PurePosixPath(row["path"]) for row in (*book["failures"], *book["sources"])
                        if row["id"] in denied]
            pending = {path: issue for path, issue in pending.items()
                       if not any(PurePosixPath(path).is_relative_to(base) for base in excluded)}
            # 비었거나 열지 못했던 폴더의 자리에는 이번에 실제로 확인한 항목들을 센다.
            parents = {str(p) for place, error in pending.items() if not error
                       for p in PurePosixPath(place).parents if any(p.is_relative_to(root) for root in roots)}
            book["failures"] = [row for row in book["failures"] if row["path"] not in parents]
            for place in pending:
                record_failure(book, place, "registration_pending")
            save_book(run, book)
        for place, problem in pending.items():
            with lock(directory, wait=True):
                book = load_book(run)
                row = next((r for r in book["failures"] if r["path"] == place), None)
                if row and any(item["source"] == row["id"] and item["ranges"] == "all" and "track" not in item
                               for item in run_record(run)[1]["limits"]["sources"]):
                    row["reason"] = "user_excluded"
                    save_book(run, book)
                    continue
                start = time.monotonic()
                try:
                    if problem or not locate(run, place).is_file():
                        raise OSError
                    entry, previous = admit_hashed(run, book, place, metrics)
                except OSError:
                    ask.append(record_failure(book, place, "source_unreadable"))
                except (WorkshopError, KeyError, ValueError, TypeError, OverflowError):
                    failures.append(record_failure(book, place, "source_unresolved"))
                else:
                    book["failures"] = [r for r in book["failures"] if r["path"] != place]
                    opened[label(entry)] = entry
                    if previous:
                        changed.append({"id": entry["id"], "version": entry["version"], "was": previous})
                metrics["elapsed_ms"] += round((time.monotonic() - start) * 1000)
                save_book(run, book)
    return {"available": len(opened), "sources": [summary(entry) for entry in opened.values()],
            "changed": changed, "excluded": {}, "ask": ask, "failures": failures, "hashing": metrics}


def open_inputs(run, paths):
    """지정한 파일과 폴더만 열어 편집용 목록에 잇는다. 1.5에서는 미결도 별칭으로 남긴다.

    1.4는 열지 못한 경로를 ask에, 지원하지 않거나 손상된 파일을 excluded에 이유별 수량으로 준다. 내용이 바뀐
    파일은 같은 ID의 다음 버전이 되고 changed에 나온다. available이 0이면 대체 자료를 요청해야 한다.
    """
    if not single(run):
        raise WorkshopError("계약 1.4의 작품에서만 경로를 바로 엽니다. 기존 작품은 처음 계약을 따릅니다.")
    if (not isinstance(paths, (list, tuple)) or not paths
            or not all(isinstance(value, str) and value.strip() for value in paths)):
        raise WorkshopError("이번 작품에 쓸 촬영 파일이나 폴더를 지정하세요.")
    if balanced(run):
        return open_hashed(run, paths)
    opened, changed, ask, excluded, seen = {}, [], [], {}, set()
    with lock(run_dir(run)):
        book = load_book(run)
        failed = {row["path"]: row for row in book["failures"]}
        for place, problem in expand(run, paths, False):
            # 폴더에서 읽은 이름과 직접 적은 이름의 한글 조합 방식이 달라도 한 파일로 본다.
            place = unicodedata.normalize("NFC", place)
            if place in seen:
                continue
            seen.add(place)
            if not problem and not os.path.lexists(ROOT / place):
                problem = "파일이나 폴더가 없습니다."
            if problem:
                ask.append({"path": place, "reason": problem})
                continue
            try:
                entry, before = admit(run, book, place)
            except OSError:
                ask.append({"path": place, "reason": "파일을 읽을 수 없습니다."})
                continue
            except (WorkshopError, KeyError, ValueError, TypeError) as error:
                reason = str(error) if isinstance(error, WorkshopError) else "파일을 해석할 수 없습니다."
                excluded[reason] = excluded.get(reason, 0) + 1
                failed[place] = {"path": place, "reason": reason}
                continue
            failed.pop(place, None)
            opened[label(entry)] = entry
            if before:
                changed.append({"id": entry["id"], "version": entry["version"], "was": before})
        book["failures"] = list(failed.values())
        save_book(run, book)
    return {"available": len(opened), "sources": [summary(entry) for entry in opened.values()],
            "changed": changed, "excluded": excluded, "ask": ask}


def summary(entry, *, share_time=False):
    """1.5의 응답에는 파일 경로와 내용 해시를 싣지 않는다."""
    row = {"id": entry["id"], "version": entry["version"], "path": entry["path"],
           "kind": entry["kind"], "video_ms": coverage(entry, "video"),
           "audio_ms": coverage(entry, "audio")}
    if entry["video"]:
        row |= {"rotate_cw": entry["video"]["rotation"], "turn_clear": entry["video"]["settled"]}
    if "sha256" in entry and "revision" in entry:
        del row["path"]
        if "audio_stream_count" in entry:
            row["audio_stream_count"] = entry["audio_stream_count"]
            if share_time and entry["capture_hint"]:
                row["capture_hint"] = entry["capture_hint"]
        row["tracks"] = {
            track: ({"photo_id": label(entry)} if entry["kind"] == "still" else
                    {key: info[key] for key in ("time_base", "first_pts", "end_pts")})
            for track, kind in (("picture", "video"), ("sound", "audio")) if (info := entry[kind])}
        if entry.get("audio_stream_count"):
            row["tracks"]["sound"]["stream"] = entry["audio"]["stream"]
    return row


def listing(run):
    """내용을 다시 읽어 버전 상태를 보여 준다. 경로는 출력하지 않는다.

    1.4는 해시를 구하지 않고 변경 단서만 보며, 사용자가 말한 파일을 찾을 수 있게 상대 경로를 함께 준다.
    """
    if balanced(run):
        from .session import resume
        resume(run_record(run)[1]["owner"])
        book = load_book(run)
        return {"sources": [summary(e) for e in book["sources"] if current(book, label(e))],
                "failures": [{"id": r["id"], "reason": r["reason"]} for r in book["failures"]]}
    book, rows = load_book(run), []
    if single(run):
        gone = dict(outdated(run, book["sources"]))
        return {"sources": [summary(entry) | {"state": gone.get(label(entry), "그대로")}
                            for entry in book["sources"]],
                "failures": book["failures"]}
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


def develop(entry):
    """v1.1의 색 준비. 자동회전하지 않은 원본을 SDR 709 RGB로 한 번만 바꾼다."""
    video, exact = entry["video"], "flags=bicubic+accurate_rnd+full_chroma_int"
    if video["transfer"] in ("arib-std-b67", "smpte2084"):
        return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv444p10le,"
                f"scale=in_color_matrix=bt709:in_range=tv:{exact}")
    known = {"bt709": "bt709", "smpte170m": "smpte170m", "bt470bg": "bt470", "bt2020nc": "bt2020"}
    guess = "bt709" if entry["kind"] == "video" and video["height"] >= 720 else "auto"
    return f"scale=in_color_matrix={known.get(video['matrix'], guess)}:{exact}"


def excerpt(run, entry, target, start, end=None):
    """원본 ms [start, end)를 보기용 파일로 만든다. 영상과 소리의 PTS는 따로 유지한다.

    1.4는 자동회전을 끄고 항목에 적힌 회전을 적용해 렌더와 같은 방향으로 보여 준다.
    """
    path, video, audio = source_path(run, entry), entry["video"], entry["audio"]
    direct = single(run)
    shown = (FLIP[video["rotation"]] if direct and video else "") + SMALL
    begin = origin(entry) + Fraction(start, 1000)
    stop = None if end is None else origin(entry) + Fraction(end, 1000)
    graph, maps = [], []

    def recorded(kind):
        span = coverage(entry, kind)
        return span and start < span[1] and (end is None or end > span[0])

    if entry["kind"] == "still":
        count = math.ceil((end - start) / 100)
        graph.append(f"[0:{video['stream']}]loop=loop={count}:size=1,settb=1/10,setpts=N,fps=10,"
                     f"trim=end_frame={count},{tone(entry)}{shown}[v]")
    elif recorded("video"):
        base = Fraction(video["time_base"])
        last = "" if stop is None else f":end_pts={math.ceil(stop / base)}"
        graph.append(f"[0:{video['stream']}]settb={video['time_base']},"
                     f"trim=start_pts={math.ceil(begin / base)}{last},settb=1/90000,"
                     f"setpts=PTS{-nearest(begin * 90000):+d},{tone(entry)}{shown}[v]")
    if graph:
        maps += ["-map", "[v]", *PROXY["video"]]
    if recorded("audio"):
        graph.append(f"[0:{audio['stream']}]{audio_chain(begin, stop)}[a]")
        maps += ["-map", "[a]", *PROXY["audio"]]
    if not graph:
        raise WorkshopError("이 구간에는 기록된 영상도 소리도 없습니다.")
    ffmpeg(*(["-noautorotate"] if direct else []), "-copyts", *source_input(path, entry, begin),
           "-filter_complex", ";".join(graph), *maps, *CLEAN, target)
    source_path(run, entry)


def unveiled_only(run):
    """가리지 않은 파일을 돌려주는 함수. v1.0과 1.4에서만 쓰고 보호 계약에서는 멈춘다."""
    if balanced(run):
        raise WorkshopError("계약 1.5의 원본 관찰은 배정한 범위에서 observe로 요청하세요.")
    if not single(run):
        legacy_only(run)


def proxy(run, source_id, version=None):
    unveiled_only(run)
    with lock(run_dir(run)):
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
        save_book(run, book)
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
    unveiled_only(run)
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
    """영상은 끝나면 닫히고, 사진은 사용자가 창을 닫을 때까지 보여 준다."""
    photo = path.suffix == ".jpg"
    execute([tool("ffplay"), "-v", "error", *([] if photo else ["-autoexit"]),
             "-protocol_whitelist", "file", "-f", "jpeg_pipe" if photo else "mov", str(path)])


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
    unveiled_only(run)
    with lock(run_dir(run)):
        return hear(run, find(load_book(run), source_id, version))


def hear(run, entry):
    """원본 소리 전체의 전사를 캐시에 만든다. v1.1에서는 가리기 전 자료라 private 안에만 있다."""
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
            "source": entry["id"], "version": entry["version"], proof(entry): entry[proof(entry)],
            "settings": settings, "offset_ms": span[0], "audio_ms": span,
            "segments": result}, new=True)
    return target


def muted_samples(clip):
    """PCM intervals relative to this clip, including the mixer's 10 ms guard."""
    count, guard = clip.s1 - clip.s0, RATE // 100
    return [[max(0, math.floor(begin * RATE) - clip.s0 - guard),
             min(count, math.ceil(end * RATE) - clip.s0 + guard)] for begin, end in clip.mutes]


def clip_audio(run, path, clip):
    """소리 클립 하나를 정확한 샘플 수의 PCM으로 만든다."""
    count, entry = clip.s1 - clip.s0, clip.entry
    chain = [audio_chain(clip.begin, clip.end)]
    if clip.mild:
        chain.append("highpass=f=70:poles=2,equalizer=f=150:t=q:w=1:g=-2")
    if clip.gain:
        chain.append(f"volume={clip.gain}dB")
    if clip.fade_in:
        chain.append(f"afade=t=in:ss=0:ns={min(clip.fade_in, count)}")
    if clip.fade_out:
        size = min(clip.fade_out, count)
        chain.append(f"afade=t=out:ss={count - size}:ns={size}")
    chain.append(f"apad=whole_len={count},atrim=end_sample={count}")
    mutes = muted_samples(clip)
    graph = f"[0:{entry['audio']['stream']}]{','.join(chain)}[a]"
    source = source_input(path, entry, clip.begin)
    key = cache_key(run, "audio", identity(entry), source[:-1], graph, mutes)
    target = cache_dir(run, "audio") / f"{key}.f32"
    if not ready(target):
        with scratch(run) as room:
            result = room / "out.f32"
            ffmpeg("-copyts", *source, "-filter_complex", graph, "-map", "[a]",
                   "-f", "f32le", result)
            source_path(run, entry)
            with open(result, "r+b") as handle:
                for a, b in mutes:
                    handle.seek(a * FRAME_BYTES)
                    for start in range(a, b, BLOCK):
                        handle.write(bytes(min(BLOCK, b - start) * FRAME_BYTES))
            os.replace(result, target)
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
