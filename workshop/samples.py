"""배정과 경로를 확인한 뒤 한 구간의 관찰 자료만 만든다."""

import math
import os
import re
import tempfile
import time
import wave
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from subprocess import PIPE

from . import library
from .bridge import stamps
from .core import (
    RATE, WorkshopError, cache_key, digest, ffmpeg, lock, parse_json, private_dir, read_bytes,
    regular, stable_digest, write_json,
)


def files(result):
    """추출기가 정한 한 구간의 파일명만 허용한다."""
    names = [item["file"] for item in result["picture"]["frames"]]
    if any(not re.fullmatch(r"frame-[0-9]{3}\.png", name) for name in names):
        raise WorkshopError("관찰 이미지 이름을 확인하세요.")
    if "file" in result["sound"]:
        if result["sound"]["file"] != "audio.wav":
            raise WorkshopError("관찰 소리 이름을 확인하세요.")
        names.append("audio.wav")
    return names


def copied(source, target, result):
    """수신 폴더와 로컬 계산 결과는 언제나 별도 파일이다."""
    hashes = {}
    for name in files(result):
        data = read_bytes(source / name, "관찰 자료")
        hashes[name] = digest(data)
        with (target / name).open("xb") as handle:
            os.fchmod(handle.fileno(), 0o400)
            handle.write(data)
    return hashes


def cached(run, room, path, entry, start, end, limits, validate, **options):
    """요청한 원본과 설정이 정확히 같은 경우에만 재사용한다. 권한은 호출할 때마다 별도로 확인한다."""
    key = cache_key(run, "source-samples", library.identity(entry), start, end, options,
                    limits, library.MODEL, library.SMALL, RATE)
    base = private_dir(run, f"samples/{key}")
    started = time.monotonic()
    with lock(base, wait=True):
        validate()
        saved = base / "bundle"
        hit = os.path.lexists(saved)
        if hit:
            if saved.is_symlink() or not saved.is_dir():
                raise WorkshopError("관찰 자료를 확인할 수 없습니다.")
            manifest = parse_json(read_bytes(saved / "index.json", "관찰 목록"), "관찰 목록")
            result = manifest["result"]
            hashes = copied(saved, room, result)
            if manifest["binding"] != stable_digest([key, result, hashes]):
                raise WorkshopError("확인한 원본 판의 관찰 자료와 일치하지 않습니다.")
        else:
            result = extract(room, path, entry, start, end, **options)
            validate()
            with tempfile.TemporaryDirectory(dir=base) as temp:
                staged = Path(temp) / "bundle"
                staged.mkdir(mode=0o700)
                hashes = copied(room, staged, result)
                # 다시 시도할 수 있는 전사 실패는 다음 요청의 확정 결과로 남기지 않는다.
                if result["sound"]["transcript"]["status"] != "failed":
                    write_json(staged / "index.json", {"result": result, "binding":
                               stable_digest([key, result, hashes])}, new=True, mode=0o400)
                    os.rename(staged, saved)
    return result, {"files": hashes, "sample": stable_digest([key, result, hashes]), "hit": hit,
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "generated_frames": 0 if hit else len(result["picture"]["frames"])}


def extract(room, path, entry, start_ms, end_ms, *, offset_ms, fps, picture, sound,
            transcribe, audio):
    """원본 또는 편집 ms의 [start_ms, end_ms). 렌더 파일의 첫 프레임은 offset_ms에 있다."""
    duration = end_ms - start_ms
    if not 0 < duration <= 30000 or type(fps) is not int or not 1 <= fps <= 24:
        raise WorkshopError("관찰은 한 번에 30초 이내, 1~24 fps로 요청하세요.")
    count = math.ceil(Fraction(duration * fps, 1000))
    if picture and count > 48:
        raise WorkshopError("관찰 이미지가 48장을 넘습니다. 구간을 나누거나 fps를 낮추세요.")
    if not sound and (not picture or transcribe or audio):
        raise WorkshopError("소리만 보거나 전사, WAV를 요청할 때는 --sound가 필요합니다.")
    if room.is_symlink() or any(room.iterdir()):
        raise WorkshopError("관찰 자료를 만들 빈 임시 폴더가 필요합니다.")
    if entry is None:
        entry = library.describe(path, stored=True, direct=True)
    elif offset_ms or (entry["kind"] == "still" and start_ms):
        raise WorkshopError("원본의 오프셋과 사진의 시작은 0ms여야 합니다.")

    # 편집 구간은 프레임 경계부터 렌더하므로 오프셋이 정수 ms가 아닐 수 있다.
    zero = library.origin(entry) - Fraction(offset_ms, 1000)
    begin, end = zero + Fraction(start_ms, 1000), zero + Fraction(end_ms, 1000)
    images = {"status": "not_requested", "frames": []}
    speech = {"status": "unavailable" if transcribe else "not_requested", "segments": []}
    track = {"status": "not_requested", "levels": [], "transcript": speech}
    if picture:
        images["status"] = "no_stream"
        if entry["video"]:
            rows = frames(room, path, entry, begin, end, zero, fps, count)
            images.update(status="ok" if rows else "no_frames", frames=rows)
    if sound:
        track["status"] = "no_stream"
        if entry["audio"]:
            track["status"] = "no_samples"
            track.update(recording(room, path, entry, begin, end, zero, transcribe, audio))
    return {"picture": images, "sound": track}


def frames(room, path, entry, begin, end, zero, fps, count):
    """요청 시작부터 1/fps초씩 나눠 각 칸에 실제로 들어온 첫 프레임만 고른다."""
    video = entry["video"]
    still = entry["kind"] == "still"
    if still:
        base, first, count = Fraction(1, 1000), 0, 1
        cut = "trim=end_frame=1,setpts=0"
    else:
        base = Fraction(video["time_base"])
        first = max(video["first_pts"], math.ceil(begin / base))
        stop = min(video["end_pts"], math.ceil(end / base))
        if first >= stop:
            return []
        # 경계를 정수 PTS로 올림한다. 빈 칸을 건너뛰어도 다음 화면을 한 번만 채택한다.
        edges = {math.ceil((begin + Fraction(i, fps)) / base) - first for i in range(1, count)}
        crosses = ["isnan(prev_selected_pts)"]
        crosses.extend(f"gte(pts,{p})*lt(prev_selected_pts,{p})" for p in sorted(edges) if p > 0)
        cut = (f"trim=start_pts={first}:end_pts={stop},setpts=PTS{-first:+d},"
               f"select='gt({'+'.join(crosses)},0)'")
    look = library.tone(entry) + library.FLIP[video["rotation"]] + library.SMALL
    graph = (f"[0:{video['stream']}]settb={base},{cut},split[v][t];"
             f"[v]{look},format=rgb24,sidedata=mode=delete,metadata=mode=delete[p];"
             "[t]scale=2:2,format=gray[time]")
    timing = ["-fps_mode", "passthrough", "-enc_time_base", f"{base.numerator}:{base.denominator}",
              "-frames:v", count]
    # 짧은 구간에는 PTS가 하나도 없을 수 있다. 나머지 디코드 오류는 그대로 중단한다.
    with tempfile.TemporaryDirectory(dir=room) as temp:
        table = Path(temp) / "times.txt"
        ffmpeg("-abort_on", "0", "-noautorotate", "-copyts", *library.source_input(path, entry, begin),
               "-filter_complex", graph, "-map", "[p]", *timing, "-map_metadata", "-1",
               "-map_metadata:s", "-1", "-map_chapters", "-1", "-c:v", "png", "frame-%03d.png",
               "-map", "[time]", *timing, "-c:v", "rawvideo", "-f", "framecrc", table, cwd=room)
        pts = stamps(table)
    rows, previous = [], -1
    for i, tick in enumerate(pts, 1):
        moment = (tick + first) * base
        slot = 0 if still else math.floor((moment - begin) * fps)
        if slot <= previous or i > count or (not still and not begin <= moment < end):
            raise WorkshopError("관찰 화면의 순서나 시각이 요청 구간과 다릅니다.")
        previous = slot
        image = regular(room / f"frame-{i:03d}.png", "관찰 이미지")
        rows.append({"at_ms": None if still else float((moment - zero) * 1000), "file": image.name})
        if "sha256" in entry and "revision" in entry:
            rows[-1]["at_pts"] = None if still else tick + first
    if len(list(room.iterdir())) != len(rows):
        raise WorkshopError("관찰 이미지 수와 실제 프레임 시각 수가 다릅니다.")
    return rows


def recording(room, path, entry, begin, end, zero, transcribe, audio):
    """녹음과 겹치는 부분만 남긴다. 리샘플링 전에 원래 표본 단위로 양끝을 자른다."""
    info = entry["audio"]
    base = Fraction(info["time_base"])
    begin = max(begin, info["first_pts"] * base)
    end = min(end, info["end_pts"] * base)
    if begin >= end:
        return {}
    rate = library.ffprobe(path, entry["demuxer"], "-select_streams", str(info["stream"]),
                           "-show_entries", "stream=sample_rate", "-of", "default=nw=1:nk=1").strip()
    if not rate.isdigit() or int(rate) <= 0:
        raise WorkshopError("원본 소리의 표본 주파수를 읽을 수 없습니다.")
    rate = int(rate)
    start, last = math.ceil(begin * rate), math.ceil(end * rate)
    first, stop = math.ceil(begin * RATE), math.ceil(end * RATE)
    if start >= last or first >= stop:
        return {}
    chain = library.audio_chain(Fraction(first, RATE), Fraction(stop, RATE))
    graph = (f"[0:{info['stream']}]asettb=1/{rate},atrim=start_pts={start}:end_pts={last},"
             f"{chain},aformat=sample_rates={RATE}:channel_layouts=stereo,atrim=end_sample={stop - first}")
    with tempfile.TemporaryDirectory(dir=room) as temp:
        extra = []
        if transcribe:
            graph += ",asplit[voice]"
            extra = ["-map", "[voice]", "-ac", 1, "-ar", 16000, "-f", "s16le", "voice.pcm"]
        data = ffmpeg("-abort_on", "0", "-copyts", *library.source_input(path, entry, begin),
                      "-filter_complex", graph + "[a]", "-map", "[a]", "-f", "s16le", "pipe:1",
                      *extra, cwd=temp, stdout=PIPE)
        if not data:
            return {}
        if len(data) % 4 or len(data) > (stop - first) * 4:
            raise WorkshopError("관찰 소리의 표본 수가 요청 구간과 다릅니다.")
        offset = (Fraction(first, RATE) - zero) * 1000
        limit = min((end - zero) * 1000, offset + Fraction(len(data) * 1000, 4 * RATE))
        result = {"status": "ok", "in_ms": float(offset), "out_ms": float(limit),
                  "levels": levels(data, offset, limit)}
        if "sha256" in entry and "revision" in entry:
            result["source_pts"] = [math.ceil(begin / base), math.ceil((limit / 1000 + zero) / base)]
        if transcribe:
            # 라이브러리 경고에 모델 이름이나 로컬 경로가 있어도 관찰 결과에는 넣지 않는다.
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                result["transcript"] = transcript(Path(temp) / "voice.pcm", offset, limit)
    if audio:
        with (room / "audio.wav").open("xb") as stream, wave.open(stream, "wb") as wav:
            wav.setparams((2, 2, RATE, 0, "NONE", ""))
            wav.writeframes(data)
        result["file"] = "audio.wav"
    return result


def levels(data, offset, limit):
    """48 kHz 스테레오의 100ms별 RMS. 두 채널 모두 0이면 dBFS 값은 없다."""
    samples, block = memoryview(data).cast("h"), 2 * RATE // 10
    rows = []
    for i in range(0, len(samples), block):
        part = samples[i:i + block]
        power = sum(x * x for x in part) / len(part)
        start = offset + i // block * 100
        rows.append({"in_ms": float(start), "out_ms": float(min(start + 100, limit)),
                     "rms_dbfs": round(10 * math.log10(power / 32768**2), 2) if power else None})
    return rows


def transcript(path, offset, limit):
    """자른 소리만 로컬 모델에 준다. 빈 전사와 실패를 구분하고 도구의 내부 정보는 내보내지 않는다."""
    def timed(item, key):
        start = max(offset, offset + round(float(item["start"]) * 1000))
        stop = min(limit, offset + round(float(item["end"]) * 1000))
        if start < stop and (text := item[key].strip()):
            return {"in_ms": float(start), "out_ms": float(stop), "text": text}

    os.environ["HF_HUB_OFFLINE"] = "1"
    try:
        import mlx_whisper
        import numpy
        from huggingface_hub import try_to_load_from_cache

        config = try_to_load_from_cache(library.MODEL, "config.json")
        samples = numpy.fromfile(path, dtype=numpy.int16).astype(numpy.float32)
        if not isinstance(config, str) or not len(samples):
            return {"status": "failed", "segments": []}
        result = mlx_whisper.transcribe(samples / 32768.0, path_or_hf_repo=str(Path(config).parent),
                                        language="ko", word_timestamps=True,
                                        condition_on_previous_text=False)
        rows = []
        for item in result["segments"]:
            if row := timed(item, "text"):
                row["words"] = [word for w in item.get("words", []) if (word := timed(w, "word"))]
                rows.append(row)
        return {"status": "ok", "segments": rows}
    except Exception:
        return {"status": "failed", "segments": []}
