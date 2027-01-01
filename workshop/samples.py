"""배정과 경로를 확인한 뒤 한 구간의 관찰 자료만 만든다."""

import math
import os
import re
import stat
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
    RATE, WorkshopError, cache_key, digest, ffmpeg, inside, lock, parse_json, private_dir,
    publish, read_bytes, regular, stable_digest, write_json,
)


def files(result):
    """추출기가 정한 한 구간의 파일명만 허용한다."""
    names = [item["file"] for item in result["picture"]["frames"]]
    if any(not re.fullmatch(r"frame-[0-9]{3}\.png", name) for name in names):
        raise WorkshopError("관찰 이미지 이름을 확인하세요.")
    if "sheet" in result["picture"]:
        if not names or result["picture"]["sheet"] != "sheet.jpg":
            raise WorkshopError("관찰 모음의 파일 이름을 확인하세요.")
        names.append("sheet.jpg")
    if "file" in result["sound"]:
        if result["sound"]["file"] != "audio.wav":
            raise WorkshopError("관찰 소리 이름을 확인하세요.")
        names.append("audio.wav")
    return names


def _read_receipt(path):
    proof = parse_json(read_bytes(path, "관찰 발급 기록"), "관찰 발급 기록")
    # Cache hits and elapsed time cannot be reconstructed from the images.
    if "publication" in proof or "receipt_digest" in proof:
        recorded = proof.pop("receipt_digest", None)
        if proof.get("publication") != "bundle-v1" or recorded != stable_digest([path.stem, proof]):
            raise WorkshopError("관찰 발급 기록이 달라졌습니다.")
    return proof


def published_receipt(path, output):
    """결과 폴더 이동이 발급 시점이다. 그 직후 중단됐다면 준비 기록으로 대조한다."""
    if (not re.fullmatch(r"[a-f0-9]{32}", path.stem) or output.name != path.stem
            or output.parent.is_symlink()):
        raise WorkshopError("관찰 결과 폴더를 확인하세요.")
    if not os.path.lexists(output):
        if os.path.lexists(path) and _read_receipt(path).get("publication"):
            raise WorkshopError("발급을 마친 관찰 자료가 사라졌습니다.")
        return None
    if output.is_symlink() or not output.is_dir():
        raise WorkshopError("관찰 결과 폴더를 확인하세요.")
    pending = path.with_suffix(".pending")
    proof = path if os.path.lexists(path) else pending
    if not os.path.lexists(proof):
        return None
    manifest = regular(output / "observation.json", "관찰 결과")
    if proof == pending:
        # A folder by itself is insufficient to complete a prepared publication.
        staged = _read_receipt(proof)
        observed = parse_json(read_bytes(manifest, "관찰 결과"), "관찰 결과")
        if staged.get("publication") != "bundle-v1" or stable_digest(observed) != staged.get("binding"):
            raise WorkshopError("관찰 결과와 발급 준비 기록이 다릅니다.")
    return regular(proof, "관찰 발급 기록")


def finish_receipt(receipt):
    """Run 잠금 안에서 새로 발행했거나 파일 대조를 마친 중단 건만 확정한다."""
    if receipt.suffix == ".pending":
        publish(receipt, receipt.with_suffix(".json"))


def _observation_parent(run, task):
    home = f"work/film-flow/{run}" + (f"/{task['output']}" if task else "")
    return inside(f"{home}/observations", home)


def _receipt_paths(directory):
    """확정 직후 준비 기록도 남았다면 같은 발급본을 한 번만 다룬다."""
    try:
        info = directory.lstat()
    except FileNotFoundError:
        return
    if not stat.S_ISDIR(info.st_mode):
        raise WorkshopError("관찰 발급 기록 폴더를 확인하세요.")
    for entry in directory.iterdir():
        if entry.suffix == ".json":
            yield entry
        elif entry.suffix == ".pending" and not os.path.lexists(entry.with_suffix(".json")):
            yield entry.with_suffix(".json")


def published_receipts(run, task, directory):
    """Pilot 비교는 중단된 준비 기록만 건너뛰고 발급본에 문제가 있으면 멈춘다."""
    parent = _observation_parent(run, task)
    for path in _receipt_paths(directory):
        if receipt := published_receipt(path, parent / path.stem):
            yield receipt


def read_observation(receipt, output, clock):
    """발급한 결과와 같은지 확인한 뒤에만 파일 목록을 쓴다."""
    proof = _read_receipt(receipt)
    result = parse_json(read_bytes(output / "observation.json", "관찰 결과"), "관찰 결과")
    if (result.get("clock") != clock or (clock == "source" and result.get("evidence_id") != receipt.stem)
            or stable_digest(result) != proof["binding"] or not isinstance(proof["files"], dict)
            or set(proof["files"]) != set(files(result))):
        raise WorkshopError("관찰 결과와 발급한 자료가 다릅니다.")
    return proof, result


def verify_files(output, expected):
    """근거 채택과 발급본 재사용에는 파일 내용까지 대조한다."""
    if any(digest(read_bytes(output / name, "관찰 자료")) != value
           for name, value in expected.items()):
        raise WorkshopError("관찰 결과와 발급한 자료가 다릅니다.")


def _file_hint(root, expected):
    """사용량 집계 전용. 옮기거나 변경한 파일은 내용으로 다시 확인한다."""
    hints = []
    for name, value in sorted(expected.items()):
        info = (root / name).lstat()
        if not stat.S_ISREG(info.st_mode):
            raise WorkshopError("일반 관찰 파일이 아닙니다.")
        hints.append([name, value, *library.revision_hint(info), info.st_ctime_ns])
    return stable_digest(hints)


def _check_counts(proof, result):
    """집계에 쓰는 숫자는 관찰 결과와 비교한다. 구판에 없던 발급 수는 추정하지 않는다."""
    picture = result["picture"]
    frames, sheets = len(picture["frames"]), int("sheet" in picture)
    if result["clock"] == "edit":
        expected = dict(pictures=frames, sheets=sheets, segment_frames=picture.get("segment_frames", 0),
                        mix_windows=int(result["sound"]["status"] == "ok"))
    else:
        hit, elapsed = proof["hit"], proof["elapsed_ms"]
        if type(hit) is not bool or type(elapsed) is not int or elapsed < 0:
            raise WorkshopError("관찰 기록의 캐시 또는 추출 시간을 확인하세요.")
        hits = proof.get("track_hits", {})
        if "track_hits" in proof:
            requested = {k for k in ("picture", "sound") if result[k]["status"] != "not_requested"}
            if (not isinstance(hits, dict) or set(hits) != requested
                    or any(type(v) is not bool for v in hits.values()) or all(hits.values()) != hit):
                raise WorkshopError("관찰 기록의 트랙별 캐시 정보가 다릅니다.")
        expected = {"generated_frames": 0 if hits.get("picture", hit) else frames}
        if "publication" in proof or "issued_frames" in proof:
            expected["issued_frames"] = frames
        if "publication" in proof or "sheets" in proof or sheets:
            expected["sheets"] = sheets
        if "references" in picture or "referenced_frames" in proof:
            expected["referenced_frames"] = sum(map(len, picture.get("references", {}).values()))
    if any(type(proof.get(k)) is not int or proof[k] != n or n < 0 for k, n in expected.items()):
        raise WorkshopError("관찰 기록의 집계와 발급 자료가 다릅니다.")


def metered_receipts(run, task, directory, clock):
    """집계는 손상 건을 따로 세고 다른 발급본이나 모델 사용량 보고를 막지 않는다."""
    try:
        parent = _observation_parent(run, task)
    except (OSError, WorkshopError):
        # The private receipts are still enumerable. Never follow an unsafe output path.
        parent = None
    for path in _receipt_paths(directory):
        if parent is None:
            yield None
            continue
        output = parent / path.stem
        try:
            receipt = published_receipt(path, output)
            if receipt is None:
                continue
            proof, result = read_observation(receipt, output, clock)
            _check_counts(proof, result)
            if _file_hint(output, proof["files"]) != proof.get("file_hint"):
                verify_files(output, proof["files"])
        except (OSError, WorkshopError, KeyError, TypeError, ValueError, AttributeError):
            proof = None
        yield proof


def publish_observation(bundle, output, path, proof):
    """Run 잠금 안에서만 발행한다. 완성한 자료나 확정한 기록을 교체하지 않는다."""
    if os.path.lexists(output):
        raise WorkshopError("이미 있는 관찰 결과입니다.")
    if os.path.lexists(path):
        # Older versions wrote the final receipt first. Restore only the very same bytes.
        old = _read_receipt(path)
        if (old.get("publication") or old.get("binding") != proof["binding"]
                or old.get("files") != proof["files"]):
            raise WorkshopError("기존 관찰 기록과 대조할 수 없어 자료를 복원하지 않았습니다.")
        os.rename(bundle, output)
        return
    pending = path.with_suffix(".pending")
    if os.path.lexists(pending):
        regular(pending, "관찰 발급 준비 기록")
    staged = proof | {"publication": "bundle-v1", "file_hint": _file_hint(bundle, proof["files"])}
    staged["receipt_digest"] = stable_digest([path.stem, staged])
    write_json(pending, staged, mode=0o400)
    os.rename(bundle, output)
    finish_receipt(pending)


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


def sheet(room, result):
    """표본을 시간순으로 담는다. 참조한 화면도 원래의 PNG와 번호를 유지한다."""
    rendered = _sheet_bytes(room, result)
    if not rendered:
        return
    data, originals = rendered
    with (room / "sheet.jpg").open("xb") as handle:
        os.fchmod(handle.fileno(), 0o400)
        handle.write(data)
    result["picture"]["sheet"] = "sheet.jpg"
    return digest(data), originals


def _sheet_bytes(room, result):
    picture = result["picture"]
    covered = {i for indices in picture.get("references", {}).values() for i in indices}
    frames = [(i, frame) for i, frame in enumerate(picture["frames"], 1) if i not in covered]
    if not frames:
        return
    try:
        import cv2
        import numpy as np
    except ImportError:
        raise WorkshopError("화면 모음에는 로컬 OpenCV와 NumPy가 필요합니다. 개별 observe를 쓰세요.") from None

    columns = math.ceil(math.sqrt(len(frames)))
    rows = math.ceil(len(frames) / columns)
    width = min(384, 1344 // columns)
    height = round(width * 9 / 16)
    canvas = np.full((rows * (height + 20), columns * width, 3), 18, np.uint8)
    originals = []
    for index, (number, frame) in enumerate(frames):
        name = frame["file"]
        raw = read_bytes(room / name, "관찰 표본")
        originals.append(digest(raw))
        data = np.frombuffer(raw, dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if image is None:
            raise WorkshopError("관찰 모음에 넣을 화면을 읽을 수 없습니다.")
        h, w = image.shape[:2]
        scale = min(width / w, height / h)
        w, h = max(1, round(w * scale)), max(1, round(h * scale))
        left, top = index % columns * width, index // columns * (height + 20)
        x, y = left + (width - w) // 2, top + (height - h) // 2
        canvas[y:y + h, x:x + w] = cv2.resize(image, (w, h), interpolation=cv2.INTER_AREA)
        at = frame["at_ms"]
        stamp = "still" if at is None else f"{at / 1000:.3f}s"
        cv2.putText(canvas, f"{number:03d}  {stamp}", (left + 4, top + height + 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (230, 230, 230), 1, cv2.LINE_AA)
    ok, encoded = cv2.imencode(".jpg", canvas, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not ok:
        raise WorkshopError("관찰 모음을 만들지 못했습니다.")
    return encoded.tobytes(), originals


def timing_cues(sound):
    """Shortlist timing anchors without inferring speaker, mood or words from loudness."""
    levels = sound["levels"]
    words = [word for segment in sound["transcript"]["segments"] for word in segment.get("words", [])]
    cues = {}
    if words:
        gaps = [(b["in_ms"] - a["out_ms"], a["out_ms"], b["in_ms"])
                for a, b in zip(words, words[1:])]
        pauses = sorted([a, b] for gap, a, b in sorted(gaps, reverse=True)[:2] if gap >= 300)
        if pauses:
            cues["pauses_ms"] = pauses
        if gaps and min(gaps)[0] < 0:
            _, end, begin = min(gaps)
            cues["word_overlap_ms"] = [begin, end]
        duration = words[-1]["out_ms"] - words[0]["in_ms"]
        if duration > 0 and len(words) > 1:
            cues["words_per_s"] = round(len(words) * 1000 / duration, 1)
    peaks = [(r["rms_dbfs"], r["in_ms"]) for r in levels if r["rms_dbfs"] is not None]
    if peaks:
        _, at = max(peaks)
        cues["peak_ms"] = at
        word_peaks = [(level, start, word["in_ms"], word["out_ms"]) for level, start in peaks
                      for word in words if word["in_ms"] <= start < word["out_ms"]]
        if word_peaks:
            _, _, begin, end = max(word_peaks)
            cues["peak_word_ms"] = [begin, end]
        rises = [(b["rms_dbfs"] - a["rms_dbfs"], b["in_ms"]) for a, b in zip(levels, levels[1:])
                 if a["rms_dbfs"] is not None and b["rms_dbfs"] is not None]
        if rises and max(rises)[0] >= 6:
            cues["rise_ms"] = max(rises)[1]
    return cues


def summary(result, *, entry=None, cues=False):
    """대사를 한 번만 돌려준다. 단어 시각과 100ms별 음량은 observation.json에 남긴다."""
    picture, sound = result["picture"], result["sound"]
    brief = {k: v for k, v in result.items() if k not in ("picture", "sound")}
    brief["picture"] = {"status": picture["status"], "count": len(picture["frames"])}
    if "references" in picture:
        brief["picture"]["referenced"] = sum(map(len, picture["references"].values()))
    for key in ("sheet", "content_id", "segment_frames"):
        if key in picture:
            brief["picture"][key] = picture[key]
    track = {k: v for k, v in sound.items() if k not in ("levels", "transcript")}
    # This hint belongs to the response only. Do not change existing Pilot receipts or hashes.
    if entry and entry["audio"] and sound["status"] == "ok" and sound.get("shortfall_pts"):
        info = entry["audio"]
        tick, stop = sound["shortfall_pts"][-1]
        if stop == info["end_pts"]:
            first = math.floor((tick * Fraction(info["time_base"]) - library.origin(entry)) * 1000)
            track["tail_ms"] = [first, library.coverage(entry, "audio")[1]]
    if levels := sound["levels"]:
        track["peak_rms_dbfs_1s"] = [
            max((r["rms_dbfs"] for r in levels[i:i + 10] if r["rms_dbfs"] is not None), default=None)
            for i in range(0, len(levels), 10)]
    speech = sound["transcript"]
    track["transcript"] = {"status": speech["status"], "segments": [
        [r["in_ms"], r["out_ms"], r["text"]] for r in speech["segments"]]}
    if cues and levels and (anchors := timing_cues(sound)):
        track["timing_cues"] = anchors
    brief["sound"] = track
    return brief


def _source_key(run, entry, start, end, options, limits):
    return cache_key(run, "source-samples", library.identity(entry), start, end, options,
                     limits, library.MODEL, library.SMALL, RATE)


def _parts_id(entry, start, end, options, result, hashes):
    return stable_digest([library.identity(entry), start, end, options, result, hashes])


def matching_sheet(run, limits, entry, plain, overview):
    """개별 PNG와 모음의 발급 형식만 다른 경우 두 발급키와 실제 모음 바이트까지 맞춘다."""
    root, sample, proof = plain
    _, other, receipt = overview
    picture = sample["picture"]
    if (picture.get("sheet") or not picture["frames"] or picture.get("references")
            or other["picture"].get("sheet") != "sheet.jpg"
            or sample["sound"]["status"] != "not_requested"
            or sample["sound"]["transcript"]["status"] != "not_requested"):
        return False
    start, end = sample["from_ms"], sample["to_ms"]
    options = dict(offset_ms=0, fps=sample["fps"], picture=True, sound=False,
                   transcribe=False, audio=False)
    result = {"picture": picture, "sound": sample["sound"]}
    hashes = proof["files"]
    key = _source_key(run, entry, start, end, options, limits)
    if (proof["sample"] != stable_digest([key, result, hashes])
            or receipt["sample"] != _parts_id(entry, start, end, options, result, hashes)):
        return False
    data, originals = _sheet_bytes(root, sample)
    return (originals == [hashes[frame["file"]] for frame in picture["frames"]]
            and receipt["files"] == {**hashes, "sheet.jpg": digest(data)})


def cached(run, room, path, entry, start, end, limits, validate, *, overview=False, **options):
    """요청한 원본과 설정이 정확히 같은 경우에만 재사용한다. 권한은 호출할 때마다 별도로 확인한다."""
    if overview:
        # A new sound limit does not invalidate an unchanged picture. The caller has already
        # checked each requested track against the live assignment and user exclusions.
        return parts(run, room, path, entry, start, end, validate, options)
    key = _source_key(run, entry, start, end, options, limits)
    return bundle(run, room, path, entry, start, end, validate, key, options)


def parts(run, room, path, entry, start, end, validate, options):
    result, hashes, hits, elapsed, generated = {}, {}, {}, 0, 0
    for track in ("picture", "sound"):
        if not options[track]:
            continue
        picture = track == "picture"
        settings = options | {"picture": picture, "sound": not picture}
        if picture:
            settings.update(audio=False, transcribe=False)
        else:
            settings.update(fps=1)
        key = cache_key(run, "source-track", library.identity(entry), entry["revision"], start, end,
                        settings, library.SMALL if picture else [library.MODEL, RATE])
        with tempfile.TemporaryDirectory(dir=room.parent) as temp:
            local = Path(temp)
            sample, meta = bundle(run, local, path, entry, start, end, validate, key, settings)
            if (sample["sound" if picture else "picture"]["status"] != "not_requested"
                    or (not settings["audio"] and "file" in sample["sound"])
                    or (not settings["transcribe"]
                        and sample["sound"]["transcript"]["status"] != "not_requested")):
                raise WorkshopError("관찰 자료의 트랙이 요청과 다릅니다.")
            for name in files(sample):
                os.rename(local / name, room / name)
            if not result:
                result.update(sample)
            result[track] = sample[track]
            hashes.update(meta["files"])
            hits[track] = meta["hit"]
            generated += meta["generated_frames"]
            elapsed += meta["elapsed_ms"]
    return result, {"files": hashes, "hit": all(hits.values()), "track_hits": hits,
                    "elapsed_ms": elapsed, "generated_frames": generated,
                    "sample": _parts_id(entry, start, end, options, result, hashes)}


def bundle(run, room, path, entry, start, end, validate, key, options):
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
            transcribe, audio, audio_pts=None):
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
            if audio_pts is not None:
                base = Fraction(entry["audio"]["time_base"])
                low, high = (v * base for v in audio_pts)
                if not audio or picture or transcribe or not begin <= low < high <= end:
                    raise WorkshopError("청취 창과 실제 발급 범위가 다릅니다.")
                begin, end = low, high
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
    try:
        import numpy as np
    except ImportError:
        from array import array
        samples = array("h", data)
        np = None
    else:
        samples = np.frombuffer(data, dtype="<i2")
    block = 2 * RATE // 10
    rows = []
    for i in range(0, len(samples), block):
        part = samples[i:i + block]
        total = (int(np.square(part, dtype=np.int32).sum(dtype=np.int64))
                 if np is not None else sum(v * v for v in part))
        power = total / len(part)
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
