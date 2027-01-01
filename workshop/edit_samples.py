"""계약 1.5의 편집 조사. 출력과 분리해 요청한 화면과 믹스만 준비한다."""

import math
import secrets
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from functools import partial
from io import StringIO
from subprocess import PIPE

from . import effects, lettering, library, production, protected, render, samples
from .bridge import stamps
from .core import (
    RATE, WorkshopError, cache_dir, cache_key, ffmpeg, file_digest, inside, private_dir, regular,
    stable_digest,
)


def page_key(batch, picture):
    """같은 배정 안에서만 중단된 페이지의 편집 표본을 다시 찾는다."""
    plan = batch.plan
    fonts = {name: lettering.stock(plan.run, name)[1] for name in protected.families(plan)} if picture else {}
    return cache_key(plan.run, "edit-survey-v1", batch.cursor, batch.tools, batch.task["height"],
                     batch.task["policy"], batch.target.scope, effects.events(plan),
                     plan.digest, plan.bindings, batch.face_preview, fonts, library.MODEL, library.SMALL,
                     {name: job["sha256"] for name, job in plan.jobs.items()},
                     *([plan.visual_key] if plan.has_reactions else []))


def receipts(run, task, *, create=False):
    owner = stable_digest([task["id"], task["session"], task["request"]])
    if create:
        return private_dir(run, f"edit-survey/{owner}")
    root = f"{production.BASE}/{run}/private/edit-survey"
    return inside(f"{root}/{owner}", root)


def receipt(batch, start, end):
    key = stable_digest([batch.edit_key, start, end])[:32]
    return key, receipts(batch.plan.run, batch.task, create=True) / f"{key}.json"


def fingerprint(root, result):
    return {name: file_digest(regular(root / name, "편집 관찰 자료")) for name in samples.files(result)}


def register(path, root, result, output):
    picture = result["picture"]
    proof = {"binding": stable_digest(result), "files": fingerprint(root, result),
             "pictures": len(picture["frames"]), "sheets": int("sheet" in picture),
             "segment_frames": picture.get("segment_frames", 0),
             "mix_windows": int(result["sound"]["status"] == "ok")}
    samples.publish_observation(root, output, path, proof)


def issued(run, target, key, path):
    """편집 자료는 원본 관찰의 evidence_id가 될 수 없다."""
    home = f"{production.BASE}/{run}/{target.task['output']}"
    root = inside(f"{home}/observations/{key}", home)
    try:
        proof, result = samples.read_observation(path, root, "edit")
        samples.verify_files(root, proof["files"])
    except (OSError, KeyError, TypeError, ValueError, WorkshopError):
        raise WorkshopError("이미 발급한 편집 관찰 자료를 확인할 수 없습니다.") from None
    return {"path": f"observations/{key}", "reused": True, **samples.summary(result)}


def images(plan, room, bundle, args, size, low, high):
    # First displayed edit frame in each requested slot. A short final slot can be empty.
    count = math.ceil(Fraction((args.to_ms - args.from_ms) * args.fps, 1000))
    start = Fraction(args.from_ms, 1000)
    frames = [math.ceil((start + Fraction(i, args.fps)) * plan.fps) for i in range(count)]
    frames = [n for n in frames if low <= n < high]
    if not frames:
        return {"status": "no_frames", "frames": []}
    if not plan.balanced or plan.display_fps != plan.fps or plan.fps != 25 or len(frames) > 48:
        raise WorkshopError("편집 표본에는 계약 1.5의 25 fps 시간축이 필요합니다.")

    protected.settle_look(plan, room / "scene", low, high)
    make = partial(protected.survey_segment, requested=frames)
    paths, positions, total = [], [], 0
    for a, b in render.spans(plan, low, high):
        for piece in render.render_span(plan, a, b, "preview", make, size):
            if piece:
                path, indices, length = piece
                paths.append(path)
                positions.extend(total + i for i in indices)
                total += length
    if (len(positions) != len(frames) or positions != sorted(set(positions))
            or positions[0] < 0 or positions[-1] >= total):
        raise WorkshopError("조각마다 고른 편집 화면 수가 다릅니다.")

    # Preserve the timestamps from the actual files. Renumbering before this check
    # would hide a missing frame and shift every selection after the gap.
    order = cache_dir(plan.run, "segments") / f"list-{secrets.token_hex(8)}.txt"
    table = room / "times.txt"
    select = "+".join(f"eq(n,{i})" for i in positions)
    graph = ("[0:v:0]settb=1/25,split[v][t];"
             f"[v]select='{select}',{library.SMALL},format=rgb24,sidedata=mode=delete,metadata=mode=delete[p];"
             "[t]scale=2:2,format=gray[time]")
    timing = ["-fps_mode", "passthrough", "-enc_time_base", "1:25"]
    try:
        order.write_text("".join(f"file '{p.name}'\n" for p in paths), encoding="ascii")
        ffmpeg("-protocol_whitelist", "file", "-f", "concat", "-i", order,
               "-filter_complex", graph, "-map", "[p]", *timing, "-map_metadata", "-1",
               "-map_metadata:s", "-1", "-map_chapters", "-1", "-c:v", "png", "frame-%03d.png",
               "-map", "[time]", *timing, "-c:v", "rawvideo", "-f", "framecrc", table, cwd=bundle)
    finally:
        order.unlink(missing_ok=True)
    if stamps(table) != list(range(total)) or len(list(bundle.iterdir())) != len(frames):
        raise WorkshopError("편집 표본의 순서나 수가 요청과 다릅니다.")
    rows = [{"at_ms": n * 40, "file": regular(bundle / f"frame-{i:03d}.png", "편집 표본").name}
            for i, n in enumerate(frames, 1)]
    return {"status": "ok", "frames": rows, "segment_frames": total}


def mix(plan, room, args):
    first = args.from_ms * RATE // 1000
    total = (args.to_ms - args.from_ms) * RATE // 1000
    render.mix_audio(plan, first, total, room / "mix.f32")
    graph = f"[0:a]{render.limiter(total)}"
    extra = []
    speech = {"status": "not_requested", "segments": []}
    if args.transcribe:
        graph += ",asplit[voice]"
        extra = ["-map", "[voice]", "-ac", 1, "-ar", 16000, "-f", "s16le", "voice.pcm"]
    data = ffmpeg("-f", "f32le", "-ar", RATE, "-ac", 2, "-i", "mix.f32",
                  "-filter_complex", graph + "[a]", "-map", "[a]", "-f", "s16le", "pipe:1",
                  *extra, cwd=room, stdout=PIPE)
    if len(data) != total * 4:
        raise WorkshopError("편집 믹스의 표본 수가 요청 구간과 다릅니다.")
    if args.transcribe:
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            speech = samples.transcript(room / "voice.pcm", args.from_ms, args.to_ms)
    return {"status": "ok", "method": "mix_pcm", "in_ms": args.from_ms, "out_ms": args.to_ms,
            "levels": samples.levels(data, args.from_ms, args.to_ms), "transcript": speech}


def extract(batch, room, bundle, args, size, low, high):
    picture = {"status": "not_requested", "frames": []}
    sound = {"status": "not_requested", "levels": [],
             "transcript": {"status": "not_requested", "segments": []}}
    if not args.no_picture:
        picture = images(batch.plan, room, bundle, args, size, low, high)
    if args.sound:
        sound = mix(batch.plan, room, args)
    protected.same_tools(batch.tools)
    return {"picture": picture, "sound": sound}


def change_set(previous, current):
    """Review hints only. A neighbouring cut may share speech, a dissolve or a caption."""
    old, new = list(previous), list(current)
    changed = {name for name in previous.keys() | current.keys()
               if previous.get(name) != current.get(name)}
    edges = set()
    for order in (old, new):
        for index, name in enumerate(order):
            before = order[index-1] if index else None
            after = order[index+1] if index+1 < len(order) else None
            if name in changed:
                edges.update((before, after))
    # Moving an intact block changes both the broken joins and the newly adjacent cuts.
    for a, b in set(zip(old, old[1:])) - set(zip(new, new[1:])):
        edges.update((a, b))
    old_pairs = set(zip(old, old[1:]))
    for a, b in zip(new, new[1:]):
        if (a, b) not in old_pairs:
            edges.update((a, b))
    return {"changed": [name for name in new if name in changed],
            "removed": [name for name in old if name not in current],
            "adjacent": [name for name in new if name in edges - changed]}
