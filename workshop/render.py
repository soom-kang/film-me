"""계획을 짧은 화면 조각과 하나의 소리 타임라인으로 렌더링한다.

여기의 명령은 v1.0 Run을 기존과 똑같이 처리한다. 조각을 잇고 소리를 섞는 부분과 자막은 v1.1도 함께
쓴다. v1.1의 가림과 동결은 protected.py에 있다.
"""

import itertools
import math
import os
import secrets
import shutil
from fractions import Fraction

from . import effects, lettering
from .core import (
    CLEAN, ENGINES, RATE, ExecutionError, WorkflowIssue, WorkshopError, cache_dir, cache_key, ffmpeg,
    file_digest, folder,
    inside, legacy_only, lock, numbered, parse_json, publish, read_bytes, ready, regular,
    run_dir, safe_name, scratch, write_json,
)
from .edit import acting, load_plan, mask_edges, scene_edges, timeline, visible
from .library import (
    BLOCK, FRAME_BYTES, TAGS, TO_709, clip_audio, identity, source_input, source_path, tone,
)

ENGINE = ENGINES["1.0"]
QUALITY = {"preview": ["-preset", "veryfast", "-crf", "21"],
           "master": ["-preset", "slow", "-crf", "16"]}
FROZEN = ("edit.snapshot.json", "timeline.json", "preview.mp4", "binding.json")


def spans(plan, low, high):
    edges = sorted({0, plan.frames, *(f for c in plan.cuts for f in (c.f0, c.f1)),
                    *scene_edges(plan)})
    size = int(plan.fps * 12)
    for begin, end in itertools.pairwise(edges):
        for start in range(begin, end, size):
            a, b = max(start, low), min(start + size, end, high)
            if a < b:
                yield a, b


def picture(index, entry, begin, end, f0, low, fps):
    """원본 PTS를 조각의 0초 기준으로 옮긴다. 프레임을 자기 PTS보다 먼저 보이지 않는다.

    여유는 원본 시계의 한 눈금, 곧 기록할 때 생긴 반올림만큼만 둔다. 첫 프레임은 검은 틈을
    막으려고 항목의 시작까지 당기되, 시작에서 0.1초 안에 있을 때만 그렇게 한다.
    """
    video = entry["video"]
    if entry["kind"] == "still":
        return f"[{index}:{video['stream']}]settb=1/1000000,setpts=0"
    base = Fraction(video["time_base"])
    slack = min(base + Fraction(2, 1000000), 1 / (4 * fps))
    stop = "" if end is None else f":end_pts={math.ceil(end / base)}"
    shift = round((begin + (low - f0) / fps + slack) * 1000000)
    start = round(((f0 - low) / fps - slack) * 1000000)
    moved = f"PTS{-shift:+d}"
    return (f"[{index}:{video['stream']}]settb={video['time_base']},"
            f"trim=start_pts={math.ceil(begin / base)}{stop},settb=1/1000000,"
            f"setpts='if(eq(N,0)*lte({moved},{start + 100000}),min({start},{moved}),{moved})'")


def look(cut, width, height):
    parts = [tone(cut.entry).rstrip(",")] if tone(cut.entry) else []
    if cut.crop:
        x, y, w, h = cut.crop
        parts.append(f"crop=w=iw*{w}:h=ih*{h}:x=iw*{x}:y=ih*{y}")
    mode = "increase" if cut.fit == "cover" else "decrease"
    parts.append(f"scale={width}:{height}:force_original_aspect_ratio={mode}:"
                 "force_divisible_by=2:out_color_matrix=bt709:out_range=tv,setsar=1")
    return ",".join([*parts, *tint(cut.grade), "format=yuv420p"])


def tint(values):
    """전역 색. 값이 없으면 아무것도 하지 않는다."""
    values, parts = dict(values), []
    if warmth := values.pop("temperature", 0):
        amount = round(warmth * 0.12, 4)
        parts.append(f"format=gbrp,colorbalance=rs={amount}:bs={-amount}:rm={amount}:"
                     f"bm={-amount},{TO_709},format=yuv444p")
    if values:
        parts.append("eq=" + ":".join(f"{k}={v}" for k, v in sorted(values.items())))
    return parts


def fading(cut, offset, count, fps):
    fades, length = "", cut.f1 - cut.f0
    if cut.fade_in > offset:
        fades += f",fade=t=in:st=0:d={float(cut.fade_in / fps):.6f}"
    if cut.fade_out and length - cut.fade_out < offset + count:
        start = max(0, length - cut.fade_out)
        fades += (f",fade=t=out:st={float(start / fps):.6f}:"
                  f"d={float((length - start) / fps):.6f}")
    return f",setpts=PTS+{offset}{fades},setpts=PTS-{offset}" if fades else ""


def covers(layers, low, high, width, height, fps):
    """자막과 오버레이보다 위에 놓이는 검은 면."""
    for mask in (m for cut in layers for m in cut.masks):
        begin, end = mask[-2:]
        if begin < high and end > low:
            left, top, right, bottom = mask_edges(mask, width, height)
            yield (f"drawbox=x={left}:y={top}:w={right - left}:h={bottom - top}:"
                   f"color=black:t=fill{during(begin - low, end - low, high - low, fps)}")


def encoding(quality, fps, count):
    limit = ["-frames:v", str(count)] if count is not None else []
    return [*limit, "-r", str(fps), "-c:v", "libx264", "-profile:v", "high",
            *QUALITY[quality], "-bf", "0", "-g", str(round(fps * 2)),
            "-x264-params", "stitchable=1", "-video_track_timescale", timescale(fps),
            *CLEAN, "-an"]


def during(begin, end, count, fps):
    if begin <= 0 and end >= count:
        return ""
    half = Fraction(1, 2)
    a, b = float((begin - half) / fps), float((end - half) / fps)
    return f":enable='between(t,{a:.6f},{b:.6f})'"


def subtitles(plan, low, high, width, height, only_id=None):
    """자막과 지명을 ASS 하나로 그린다. 문구마다 기본 모양이나 고른 스타일 가운데 하나만 쓴다.

    합성이 사람 뒤 같은 곳에 직접 놓는 문구는 여기서 빼고, 합성이 only_id로 그 문구 하나만 받아 간다. 그래서
    한 문구를 두 번 그리지 않는다.
    """
    def stamp(frame):
        value = max(0, round((frame - Fraction(1, 2)) / plan.fps * 100))
        return f"0:{value // 6000:02d}:{value // 100 % 60:02d}.{value % 100:02d}"

    def say(begin, end, style, text):
        end = min(end, high + int(plan.fps)) - low
        events.append(f"Dialogue: {layer},{stamp(max(0, begin - low))},{stamp(end)},"
                      f"{style},,0,0,0,,{text}")

    events, place_style, styled = [], [], {}
    scale = 1080 / min(width, height)
    canvas = round(width * scale), round(height * scale)
    # A composite asking for one text layer must never inherit the screen graphics.
    layer = 0
    if only_id is None:
        for mark in plan.reactions:
            if mark.kind != "shake" and mark.f0 < high and low < mark.f1:
                for begin, end, graphic in mark.poses:
                    if begin < high and low < end:
                        say(begin, end, "Bottom", graphic)
        if events:
            layer = 1
        for accent in plan.accents:
            if accent.f0 < high and low < accent.f1:
                for begin, end, tags in accent.poses:
                    if begin < high and low < end:
                        say(begin, end, "Bottom", tags + lettering.words(accent))
    taken = {effect[key] for effect in acting(plan, low, high) for key in ("title_id", "caption_id")
             if effect.get(key)}
    diary_ids = {d.id for d in plan.diary}
    for item in [*plan.captions, *plan.titles, *plan.diary]:
        if item.id != only_id if only_id is not None else item.id in taken:
            continue
        if item.f0 < high and item.f1 > low:
            text = lettering.words(item)
            if item.id in diary_ids:
                text = r"{\q2}" + text
            place = "title" if item in plan.titles else "top" if item.top else "bottom"
            motion, pin = getattr(item, "motion", None), getattr(item, "pin", False)
            name = {"title": "Place"}.get(place, place.capitalize())
            if hasattr(item, "phrases"):
                if item.style:
                    name, _ = styled.setdefault(item.style.id, (f"Type{len(styled)}", item.style))
                anchor = lettering.phases(item.style, place, item.f0, item.f0 + 1,
                                          plan.fps, *canvas, motion=())[0][2]
                for frame in range(max(low, item.f0), min(high, item.settled)):
                    say(frame, frame + 1, name, anchor + lettering.phrase_text(item, frame))
                if item.settled < high:
                    say(item.settled, item.f1, name, anchor + lettering.phrase_text(item, item.settled))
                continue
            if not item.style and not (motion or pin):
                say(item.f0, item.f1, name, text)
                continue
            if item.style:
                name, _ = styled.setdefault(item.style.id, (f"Type{len(styled)}", item.style))
            if pin:
                say(item.f0, item.f1, "Place", lettering.PIN)
                if plan.has_story:
                    for line in lettering.pin_lines(item):
                        say(item.f0, item.f1, name, line)
                    continue
            for begin, end, tags in lettering.phases(item.style, place, item.f0, item.f1, plan.fps,
                                                     *canvas, motion=motion, pin=pin):
                if begin < high and end > low:
                    say(begin, end, name, tags + text)
    if not events:
        return ""
    look_line = ("Apple SD Gothic Neo,54,&H00FFFFFF,&H00FFFFFF,&H00202020,&H80000000,-1,0,0,0,"
                 "100,100,0,0,1,3,0")
    if plan.titles:
        place_style = [f"Style: Place,{look_line.replace(',54,', ',48,', 1)},7,72,80,60,1"]
    return "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {canvas[0]}",
        f"PlayResY: {canvas[1]}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Bottom,{look_line},2,80,80,64,1", f"Style: Top,{look_line},8,80,80,64,1",
        *place_style, *(lettering.style_line(*pair) for pair in styled.values()), "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *events, ""])


def segment(plan, low, high, width, height, quality):
    """화면 조각 하나를 만든다. 같은 Run에서 의존하는 값이 모두 같으면 캐시를 다시 쓴다."""
    fps, count = plan.fps, high - low
    inputs, used, entries, graph = [], [], [], []

    def add(entry, seconds):
        args = source_input(plan.paths[entry["id"]], entry, seconds)
        inputs.extend(args)
        entries.append(entry)
        used.append([identity(entry), *args[:-1]])
        return len(used) - 1

    def canvas(label):
        graph.append(f"color=c=black:s={width}x{height}:r={fps},trim=end_frame={count},"
                     f"format=yuv420p,{TAGS}[{label}]")

    layers = visible(plan, low)
    for number, cut in enumerate(layers):
        offset = low - cut.f0
        index = add(cut.entry, cut.begin + offset / fps)
        canvas(f"b{number}")
        graph.append(f"{picture(index, cut.entry, cut.begin, cut.end, cut.f0, low, fps)},"
                     f"{look(cut, width, height)}[l{number}]")
        graph.append(f"[b{number}][l{number}]overlay=x=(W-w)/2:y=(H-h)/2:eof_action=repeat,"
                     f"settb={1 / fps}{fading(cut, offset, count, fps)}[v{number}]")
    if not layers:
        canvas("v0")
    current = "v0"
    if len(layers) == 2:
        top = layers[1]
        total = top.under.f1 - top.f0 + 1
        graph.append(f"[v0][v1]blend=all_expr='A+(B-A)*(N+{low - top.f0 + 1})/{total}'[mix]")
        current = "mix"
    for number, item in enumerate(o for o in plan.overlays if o.f0 < high and o.f1 > low):
        entry, begin, last = item.entry, Fraction(0), Fraction(0)
        if entry["kind"] != "still":
            info = entry["video"]
            begin, last = (info[k] * Fraction(info["time_base"]) for k in ("first_pts", "end_pts"))
        # 자산이 끝난 뒤의 조각도 마지막 프레임을 읽도록, 찾는 위치를 자산의 끝에서 멈춘다.
        index = add(entry, min(begin + max(0, low - item.f0) / fps, last))
        graph.append(f"{picture(index, entry, begin, None, item.f0, low, fps)},"
                     f"scale={2 * max(1, round(width * item.w / 2))}:-2:out_color_matrix=bt709:"
                     f"out_range=tv,format=yuva420p[a{number}]")
        graph.append(f"[{current}][a{number}]overlay=x={round(width * item.x)}:"
                     f"y={round(height * item.y)}:eof_action=repeat"
                     f"{during(item.f0 - low, item.f1 - low, count, fps)}[o{number}]")
        current = f"o{number}"
    script = subtitles(plan, low, high, width, height)
    finish = [*(["ass=filename=captions.ass"] if script else []),
              *covers(layers, low, high, width, height, fps),
              "format=yuv420p", TAGS, f"settb={1 / fps}"]
    graph.append(f"[{current}]{','.join(finish)}[out]")
    encode = encoding(quality, fps, count)
    key = cache_key(plan.run, "segment", used, graph, script, encode)
    target = cache_dir(plan.run, "segments") / f"{key}.mp4"
    if not ready(target):
        with scratch(plan.run) as room:
            (room / "captions.ass").write_text(script, encoding="utf-8")
            ffmpeg("-copyts", *inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
                   *encode, "out.mp4", cwd=room)
            for entry in entries:
                source_path(plan.run, entry)
            os.replace(room / "out.mp4", target)
    return target


def timescale(fps):
    return str(fps.numerator * (1 if fps.numerator >= 1000 else 1000))


def mix_block(active, base, size, sink):
    inputs, graph = [], []
    for index, (clip, path) in enumerate(active):
        skip, delay = max(0, base - clip.s0), max(0, clip.s0 - base)
        seconds, rest = divmod(skip, RATE)
        inputs += ["-ss", seconds, "-f", "f32le", "-ar", RATE, "-ac", 2, "-i", path]
        wait = f",adelay={delay}S:all=1" if delay else ""
        graph.append(f"[{index}:a]atrim=start_sample={rest}:end_sample="
                     f"{rest + size - delay},asetpts=PTS-STARTPTS{wait}[a{index}]")
    labels = "".join(f"[a{index}]" for index in range(len(active)))
    graph.append(f"{labels}amix=inputs={len(active)}:normalize=0:duration=longest,"
                 f"apad=whole_len={size},atrim=end_sample={size}[m]")
    ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", "[m]",
           "-c:a", "pcm_f32le", "-f", "f32le", "pipe:1", stdout=sink)


def mix_audio(plan, low, total, target):
    """Mix one-minute blocks. Preserve sample offsets when a J/L cut or SFX tail crosses a block."""
    clips = [(c, clip_audio(plan.run, plan.paths[c.entry["id"]], c)) for c in plan.clips
             if c.s0 < low + total and c.s1 > low]
    clips += [(c, effects.clip(plan.run, c)) for c in plan.sfx
              if c.s0 < low + total and c.s1 > low]
    with open(target, "ab") as sink:
        for start in range(0, total, BLOCK):
            size, base = min(BLOCK, total - start), low + start
            active = [(c, p) for c, p in clips if c.s0 < base + size and c.s1 > base]
            if not active:
                sink.write(bytes(size * FRAME_BYTES))
                sink.flush()
                continue
            if not plan.balanced:
                mix_block(active, base, size, sink)
                continue
            # Each clip key already covers source revision, sample selection, mutes, gain and fades.
            deps = [(p.name, c.s0 - base, c.s1 - base) for c, p in active]
            key = cache_key(plan.run, "mix", size, deps)
            cached = cache_dir(plan.run, "mix") / f"{key}.f32"
            if not ready(cached):
                with scratch(plan.run) as room:
                    made = room / "block.f32"
                    with open(made, "xb") as block:
                        mix_block(active, base, size, block)
                    if made.stat().st_size != size * FRAME_BYTES:
                        raise WorkshopError("믹스 블록의 샘플 수가 다릅니다.")
                    os.replace(made, cached)
            if cached.stat().st_size != size * FRAME_BYTES:
                raise WorkshopError("보관한 믹스 블록의 샘플 수가 다릅니다.")
            with open(cached, "rb") as block:
                shutil.copyfileobj(block, sink)


def frame_size(plan, quality):
    width, height = plan.width, plan.height
    if quality == "preview" and min(width, height) > 720:
        scale = 720 / min(width, height)
        width, height = 2 * round(width * scale / 2), 2 * round(height * scale / 2)
    return width, height


def display_count(plan, low, high):
    """A segment beginning with an odd edit frame never restarts the display phase."""
    if plan.display_fps == plan.fps:
        return high - low
    if not plan.balanced or plan.display_fps != Fraction(25, 2):
        raise WorkshopError("허용되지 않은 표시 fps입니다.")
    return (high + 1) // 2 - (low + 1) // 2


def render_span(plan, low, high, quality, make, size):
    """Keep edit time, source picks and masks absolute. Never split the sound mix or edit."""
    try:
        return [make(plan, low, high, *size, quality)]
    except ExecutionError as error:
        if not plan.balanced or error.tool != "ffmpeg" or error.returncode != 244:
            raise
        if (high - low <= 60 or acting(plan, low, high) or
                any(item.f0 < high and item.f1 > low for item in plan.decorations)):
            raise WorkflowIssue("failed", "segment_failed", frames=[low, high], returncode=244,
                                retryable=False, message=str(error)) from None
    # One bounded attempt in shorter chunks. A 12.5 fps display keeps its global phase.
    count = math.ceil((high - low) / 60)
    edges = [low + i * (high - low) // count for i in range(count + 1)]
    print(f"ffmpeg 244, [{low},{high}) 화면을 {count}개로 나눠 다시 만듭니다.", flush=True)
    pieces = []
    for a, b in itertools.pairwise(edges):
        try:
            pieces.append(make(plan, a, b, *size, quality))
        except ExecutionError as error:
            raise WorkflowIssue("failed", "segment_failed", frames=[a, b], parent=[low, high],
                                returncode=error.returncode, retryable=False, message=str(error)) from None
    plan.recovered_segments.append({"frames": [low, high], "joins": edges[1:-1],
                                    "height": size[1], "returncode": 244})
    return pieces


def prime(plan, low, high, quality, make, size):
    """Prepare only the pieces inside this range. Never widen a snapshot's permission."""
    if plan.balanced and (make is segment or not 0 <= low < high <= plan.frames):
        raise WorkshopError("계약 1.5는 편집 범위 안에서 가림을 포함한 합성만 허용합니다.")
    pieces, progress = [], 0
    for a, b in spans(plan, low, high):
        if display_count(plan, a, b):
            pieces.extend(render_span(plan, a, b, quality, make, size))
        step = (b - low) * 10 // (high - low)
        if not plan.balanced or (high - low > 750 and step > progress):
            print(f"화면 {b - low}/{high - low} 프레임", flush=True)
            progress = step
    return pieces


def limiter(total):
    return f"alimiter=level=0:limit=0.891:latency=1,apad=whole_len={total},atrim=end_sample={total}"


def assemble(plan, low, high, quality, target, make=segment, size=None):
    size = size or frame_size(plan, quality)
    if plan.balanced:
        effects.current(plan)
        plan.display_fps = Fraction(plan.display_fps)
        if plan.display_fps == Fraction(25, 2) and (low % 2 or high % 2):
            plan.display_fps = plan.fps
            print("구간 경계가 홀수 프레임이므로 25 fps를 유지합니다.", flush=True)
    pieces = prime(plan, low, high, quality, make, size)
    first, last = round(low / plan.fps * RATE), round(high / plan.fps * RATE)
    total, step = last - first, 1 / plan.display_fps
    order = cache_dir(plan.run, "segments") / f"list-{secrets.token_hex(8)}.txt"
    try:
        with scratch(plan.run) as room:
            mix_audio(plan, first, total, room / "mix.f32")
            order.write_text("".join(f"file '{p.name}'\n" for p in pieces), encoding="ascii")
            ffmpeg("-protocol_whitelist", "file", "-f", "concat", "-i", order,
                   "-f", "f32le", "-ar", RATE, "-ac", 2, "-i", room / "mix.f32",
                   "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-bsf:v",
                   f"setts=ts=round(N*{step}/TB):duration=round({step}/TB)",
                   "-video_track_timescale", timescale(plan.display_fps),
                   "-af", limiter(total),
                   "-c:a", "aac", "-b:a", "320k" if quality == "master" else "192k",
                   *CLEAN, target, lasting=None if make is segment else Fraction(total, RATE))
            if plan.balanced:
                effects.current(plan)
    finally:
        order.unlink(missing_ok=True)


def edit_folder(run, kind, name):
    name = numbered(name, "r") if kind == "revisions" else safe_name(name, "후보 이름")
    base = f"work/film-flow/{safe_name(run, 'RUN_ID')}/{kind}"
    path = inside(f"{base}/{name}", base)
    if not path.is_dir():
        raise WorkshopError("편집 폴더가 없습니다.")
    return path


def preview(run, kind, name):
    """편집 전체를 렌더링하고, 그때의 편집, 엔진, 원본 내용, 결과를 함께 고정한다."""
    legacy_only(run)
    directory = edit_folder(run, kind, name)
    with lock(run_dir(run)):
        if any((directory / n).exists() or (directory / n).is_symlink() for n in FROZEN):
            raise WorkshopError("이미 미리보기 결과가 있습니다. 새 이름이나 새 번호를 쓰세요.")
        data = read_bytes(directory / "edit.json", "edit.json")
        plan = load_plan(run, data, strict=True)
        if plan.rev != directory.name:
            raise WorkshopError("edit.json의 rev와 폴더 이름이 다릅니다.")
        with scratch(run) as room:
            assemble(plan, 0, plan.frames, "preview", room / "preview.mp4")
            binding = {"run": plan.run, "rev": plan.rev, "engine": ENGINE,
                       "edit_sha256": plan.digest, "sources": plan.bindings,
                       "preview_sha256": file_digest(room / "preview.mp4")}
            (room / "edit.snapshot.json").write_bytes(data)
            write_json(room / "timeline.json",
                       {"rev": plan.rev, "edit_sha256": plan.digest, "engine": ENGINE}
                       | timeline(plan))
            write_json(room / "binding.json", binding)
            for item in FROZEN:
                (room / item).chmod(0o444)
                publish(room / item, directory / item)
    return binding


def render_range(run, kind, name, start_ms, end_ms):
    legacy_only(run)
    directory = edit_folder(run, kind, name)
    with lock(run_dir(run)):
        plan = load_plan(run, read_bytes(directory / "edit.json", "edit.json"), strict=True)
        low = math.floor(Fraction(start_ms, 1000) * plan.fps)
        high = min(plan.frames, math.ceil(Fraction(end_ms, 1000) * plan.fps))
        if not 0 <= low < high:
            raise WorkshopError("편집 안에 있는 구간이 아닙니다.")
        settings = [*QUALITY["preview"], *frame_size(plan, "preview"), plan.fps]
        key = cache_key(run, "range", kind, directory.name, plan.digest, plan.bindings,
                        settings, low, high)
        target = cache_dir(run, "ranges") / f"{key}.mp4"
        if not ready(target):
            with scratch(run) as room:
                assemble(plan, low, high, "preview", room / "out.mp4")
                os.replace(room / "out.mp4", target)
    return target


def agrees(row, fields):
    return isinstance(row, dict) and all(row.get(key) == value for key, value in fields.items())


def filled(row, key):
    return isinstance(row.get(key), str) and bool(row[key].strip())


def approved(run, directory, attempt, place):
    """파일과 기록을 새로 읽어 고정한 값, 승인 2, 실행 기록이 모두 같은지 맞춰 본다."""
    data = read_bytes(directory / "edit.snapshot.json", "edit.snapshot.json")
    if read_bytes(directory / "edit.json", "edit.json") != data:
        raise WorkshopError("미리보기 뒤에 edit.json이 바뀌었습니다. 새 revision을 만드세요.")
    plan = load_plan(run, data, strict=True)
    binding = {"run": run, "rev": directory.name, "engine": ENGINE, "edit_sha256": plan.digest,
               "sources": plan.bindings,
               "preview_sha256": file_digest(regular(directory / "preview.mp4", "preview.mp4"))}
    frozen = parse_json(read_bytes(directory / "binding.json", "binding.json"), "binding.json")
    if frozen != binding or plan.rev != directory.name:
        raise WorkshopError("편집, 원본, 엔진, 미리보기 가운데 고정한 값과 다른 것이 있습니다. "
                            "새 revision을 만드세요.")
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    if record.get("run") != run:
        raise WorkshopError("run.json의 run이 이 Run과 다릅니다.")
    approvals, attempts = record.get("approvals"), record.get("attempts")
    if not isinstance(approvals, list) or not isinstance(attempts, list):
        raise WorkshopError("run.json의 approvals와 attempts는 목록이어야 합니다.")
    wanted = {key: value for key, value in binding.items() if key != "run"} | {"approval": 2}
    if not any(agrees(row, wanted) and filled(row, "text") and filled(row, "at")
               for row in approvals):
        raise WorkshopError("이 편집본과 맞고 승인 문장과 시각이 있는 승인 2 기록이 없습니다.")
    mine = [row for row in attempts if agrees(row, {"rev": plan.rev, "attempt": attempt})]
    running = {"status": "running", "edit_sha256": plan.digest, "path": place}
    if len(mine) != 1 or not agrees(mine[0], running):
        raise WorkshopError("이 출력과 맞는 running 실행 기록이 정확히 하나 있어야 합니다.")
    return plan, binding


def master(run, rev, attempt):
    """Coordinator가 적은 승인과 실행 기록에 묶인 편집본만 원본에서 출력한다."""
    legacy_only(run)
    run, attempt = safe_name(run, "RUN_ID"), numbered(attempt, "a")
    directory = edit_folder(run, "revisions", rev)
    place = f"output/film-flow/{run}/{directory.name}/{attempt}"
    with lock(run_dir(run)):
        plan, binding = approved(run, directory, attempt, place)
        target = inside(place, "output/film-flow")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.mkdir()
        except FileExistsError:
            raise WorkshopError("이미 쓴 attempt 폴더입니다. 다음 번호를 쓰세요.") from None
        partial = target / "master.partial.mp4"
        assemble(plan, 0, plan.frames, "master", partial)
        if approved(run, directory, attempt, place)[1] != binding:
            raise WorkshopError("출력하는 동안 고정한 값이 바뀌어 결과를 확정하지 않았습니다.")
        content = file_digest(partial)
        partial.chmod(0o444)
        publish(partial, target / "master.mp4")
    return {"rev": plan.rev, "attempt": attempt, "path": place,
            "file": f"{place}/master.mp4", "master_sha256": content}


def neutral(run, packet, names):
    """두 후보의 이름과 메타데이터를 지운 같은 규격의 사본을 무작위 순서로 만든다."""
    legacy_only(run)
    run, packet = safe_name(run, "RUN_ID"), safe_name(packet, "packet 이름")
    if len(names) != 2:
        raise WorkshopError("후보는 정확히 둘이어야 합니다.")
    folders = [edit_folder(run, "pilot", name) for name in names]
    if folders[0].samefile(folders[1]):
        raise WorkshopError("서로 다른 두 후보가 필요합니다.")
    with lock(run_dir(run)):
        target = folder(f"work/film-flow/{run}/packets") / packet
        private = folder(f"work/film-flow/{run}/receipts") / f"neutral-map-{packet}.json"
        if any(path.exists() or path.is_symlink() for path in (target, private)):
            raise WorkshopError("이미 있는 packet입니다. 새 이름을 쓰세요.")
        candidates = []
        for directory in folders:
            binding = parse_json(read_bytes(directory / "binding.json", "binding.json"),
                                 "binding.json")
            movie = regular(directory / "preview.mp4", "preview.mp4")
            content = file_digest(movie)
            if not agrees(binding, {"run": run, "rev": directory.name,
                                    "preview_sha256": content}):
                raise WorkshopError("후보의 미리보기가 고정한 값과 다릅니다.")
            candidates.append((movie, {"candidate": directory.name, "preview_sha256": content}))
        secrets.SystemRandom().shuffle(candidates)
        named = dict(zip(("pilot-a.mp4", "pilot-b.mp4"), candidates))
        with scratch(run) as room:
            for name, (movie, _) in named.items():
                ffmpeg("-protocol_whitelist", "file", "-f", "mov", "-i", movie, "-map", "0:v:0",
                       "-map", "0:a:0", "-vf", "scale=1280:720:force_original_aspect_ratio="
                       "decrease:force_divisible_by=2,pad=1280:720:(ow-iw)/2:(oh-ih)/2,"
                       "setsar=1,fps=30000/1001", "-c:v", "libx264", "-preset", "medium",
                       "-crf", "20", "-pix_fmt", "yuv420p", "-a53cc", "0", "-c:a", "aac",
                       "-b:a", "192k", "-ar", RATE, "-ac", 2, *CLEAN, room / name)
                (room / name).chmod(0o444)
                os.utime(room / name, (0, 0))
            write_json(private, {"packet": packet,
                                 "files": {name: facts for name, (_, facts) in named.items()}},
                       new=True, mode=0o600)
            target.mkdir()
            for name in named:
                publish(room / name, target / name)
    return target
