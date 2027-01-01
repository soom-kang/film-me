"""보호 렌더, 동결, Master.

출력 프레임마다 정해 둔 원본 프레임만 읽고, 층마다 먼저 가린 뒤 합성한다. 미리보기를 만들 때 그때의
판단을 frozen에 모으고, Master는 동결한 판단과 지금의 철회와 허락을 함께 읽는다. 감독이 그린 그림은 gfx가
만든 무음 결과만 얹으며, 여기서 그림의 코드를 실행하지 않는다. 장면 합성은 가림을 마친 층에만 적용하고,
사람의 윤곽과 대상의 움직임은 한 번만 구해 동결한다.

모델 세션이 쓰는 pilot과 revisions 폴더에서는 edit.json만 읽는다. 만든 결과와 동결본은 모두
private/renders에 두고, 해제하고 전달한 사본만 packet으로 나간다.

계약 1.4는 같은 렌더러를 쓰되 Guard, packet, 장부를 거치지 않는다. 원본은 direct가 바로 읽고, 가림은 편집에
적은 effects뿐이다. 결과의 번호 대신 파일의 상대 경로를 돌려준다. 이 파일의 끝에 따로 모았다.
"""

import json
import math
import os
import secrets
from fractions import Fraction
from types import SimpleNamespace

from . import blur, effects, gfx, lettering, orientation, place, production, sync
from .bridge import Chain, raw_input, record as layer_record, tools
from .core import (
    CLEAN, RATE, ROOT, Study, WorkshopError, cache_dir, cache_key, contract_fields, creative,
    digest, ffmpeg, file_digest, folder, inside, lock, making, now, numbered, owner as run_owner,
    parse_json, private_dir, publish,
    read_bytes, ready, regular, require_role, run_dir, run_record, safe_name, scratch, single,
    supports_story,
    write_json,
)
from .direct import Direct, Frames
from .edit import (
    OUTPUT, acting, composer, cue, framing, in_ms, load_plan, range_scope, shown_art, timeline,
    turn_of, visible,
)
from .guard import (
    Guard, frozen_rows, holds_place, job_record, overlap, packet_views, received, subtract,
    track_file,
)
from .library import (
    DEMUXERS, TAGS, TO_709, assert_current, find, identity, label, load_book, source_path,
)
from .render import (
    QUALITY, agrees, assemble, covers, display_count, during, edit_folder, encoding,
    fading, filled, frame_size, spans, subtitles, tint,
)
from .sight import decisions, empty, feed, moments, outline, paint, sharpen

FULL = (OUTPUT["width"], OUTPUT["height"])
FINISHED = ("edit.snapshot.json", "timeline.json", "frames.jsonl", "preview.mp4")
JUDGED = (orientation.FILE, sync.FILE, place.FILE)
SKIN, LIMITS, GRAPHICS = "skin.json", "limits.json", "graphics.json"
# 1.4가 동결하는 원본의 실제 프레임 시각과 얼굴 가림의 자리
CLOCKS, BLURS = "clocks.json", "blur.json"
# 분석이 아니라 그림, 합성 자료, 글꼴의 실제 파일을 동결하는 폴더
KEPT = ("graphics", "scene", "fonts")


# 피부 보정. 어디를 얼마나 고칠지는 미리보기 전에 한 번만 정하고 Master는 그 값을 그대로 쓴다.

def settle_skin(plan):
    """컷마다 원본 프레임별 얼굴 자리, 윤곽, 세기를 정한다. 확실하지 않은 프레임에서는 꺼진다."""
    guard = plan.guard
    for cut in plan.cuts:
        if not cut.skin:
            continue
        (track, strength), positions = cut.skin, sorted(set(cut.picks))
        window, spots = guard.skin_spots(cut.entry, track, positions)
        shapes = outline(plan.run, guard, cut.entry, spots)
        curve = guard.skin_curve(cut.entry, window, shapes.keys(), positions)
        cut.curve = {}
        for index in positions:
            power = round(strength * curve[index], 4) if index in shapes else 0
            cut.curve[index] = {"circle": [round(value, 5) for value in spots[index]],
                                "strength": power, "shape": shapes[index]} if power else None


def skin_record(plan):
    """동결할 피부 판단. 원본의 내용, 사람 번호, PTS에 묶는다."""
    return {"cuts": [
        {"cut": cut.id, "source": label(cut.entry), "sha256": cut.entry["sha256"],
         "track": cut.skin[0], "strength": cut.skin[1], "frames": [
             {"pts": pts, "skin": cut.curve[index]} for pts, index in
             zip(moments(plan.guard.tracks(cut.entry), sorted(cut.curve)), sorted(cut.curve))]}
        for cut in plan.cuts if cut.skin]}


def restore_skin(plan):
    """동결한 판단을 그대로 되돌린다. 얼굴을 다시 찾지 않으며, 맞지 않으면 만들지 않고 멈춘다."""
    record = plan.guard.study.read(SKIN)
    rows = {row["cut"]: row for row in record["cuts"]} if record else None
    if rows is None or rows.keys() != {cut.id for cut in plan.cuts if cut.skin}:
        raise WorkshopError("동결한 피부 판단이 편집과 다릅니다. 새 revision을 만드세요.")
    for cut in plan.cuts:
        if not cut.skin:
            continue
        row, positions = rows[cut.id], sorted(set(cut.picks))
        bound = [row["source"], row["sha256"], row["track"], row["strength"]]
        if (bound != [label(cut.entry), cut.entry["sha256"], *cut.skin]
                or [frame["pts"] for frame in row["frames"]]
                != moments(plan.guard.tracks(cut.entry), positions)):
            raise WorkshopError("동결한 피부 판단이 편집과 다릅니다. 새 revision을 만드세요.")
        cut.curve = {index: frame["skin"] for index, frame in zip(positions, row["frames"])}


# 그래픽, 글자, 합성. 무엇을 어디에 어떤 곡선으로 그렸는지 한 번만 정하고 Master는 그 값과 맞춰 본다.

def permit_graphics(run, data, bond):
    """그래픽, 글자 스타일, 장면 합성은 run.json에 정한 감독의 세션이 자기 packet으로 만든 판에서만 쓴다."""
    edit = parse_json(data, "edit.json") if creative(run) else {}
    if not edit.get("graphics") and not edit.get("composites"):
        return
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    if (not bond or bond["role"] != "director" or not filled(record, "director")
            or record["director"] != bond["session"]):
        raise WorkshopError("그래픽, 글자 스타일, 장면 합성은 사용자가 정한 감독의 세션만 쓸 수 있습니다. "
                            "run.json의 director와 이 폴더를 맡은 director packet의 세션이 같아야 합니다.")


def families(plan):
    """이 편집의 글자에 쓰는 글꼴 이름."""
    items = (*plan.captions, *plan.titles, *plan.diary, *plan.accents) if plan.creative else ()
    return sorted({item.style.font if item.style else lettering.BASIC for item in items})


def plain_files(base):
    """폴더 안의 (상대 이름, 파일). 링크나 특수 파일이 섞여 있으면 쓰지 않는다."""
    found = []
    for path in [base, *sorted(base.rglob("*"))] if os.path.lexists(base) else ():
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise WorkshopError("그래픽, 합성, 글꼴 자료에 일반 파일이 아닌 것이 있습니다.")
        if path.is_file():
            found.append((path.relative_to(base).as_posix(), path))
    return found


def link_into(home, name, path):
    target = home / name
    target.parent.mkdir(parents=True, exist_ok=True)
    os.link(regular(path, "합성 자료"), target)


def settle_look(plan, room, low, high):
    """피부, 글꼴, 합성에 쓸 윤곽과 움직임을 한 번 정한다. 만들 구간에 합성이 없으면 찾지 않는다."""
    if plan.single:
        # 합성은 자기 구간 전체의 화면을 보므로 만들 구간 밖이라도 거기에 걸린 가림까지 정한다.
        acts = acting(plan, low, high)
        blur.settle(plan, min([low, *(row["f0"] for row in acts)]),
                    max([high, *(row["f1"] for row in acts)]))
    else:
        settle_skin(plan)
    plan.fonts = {family: lettering.stock(plan.run, family) for family in families(plan)}
    if acting(plan, low, high):
        room.mkdir(mode=0o700)
        composer().prepare(plan, room, layer_sheet, span=(low, high))
        files = {}
        for name, path in plain_files(room):
            path.chmod(0o400)
            files[name] = file_digest(path)
        plan.scene = SimpleNamespace(room=room, files=files)


def restore_look(plan, home, room):
    """동결한 피부, 글꼴, 합성을 그대로 되돌린다. 얼굴, 사람의 윤곽, 대상을 다시 찾지 않는다."""
    if plan.single:
        blur.restore(plan, plan.guard.study.read(BLURS))
    else:
        restore_skin(plan)
    files = plan.guard.study.files
    for family in families(plan):
        path, content = lettering.face(family)
        name = f"fonts/{content}{path.suffix}"
        if files.get(name) != content:
            raise WorkshopError("동결한 글꼴이 이 기기의 글꼴과 다릅니다. 새 revision을 만드세요.")
        plan.fonts[family] = home / name, content
    if plan.effects:
        kept = {name.removeprefix("scene/"): content for name, content in files.items()
                if name.startswith("scene/")}
        room.mkdir(mode=0o700)
        for name in kept:
            link_into(room, name, home / "scene" / name)
        composer().restore(plan, room)
        plan.scene = SimpleNamespace(room=room, files=kept)


def drawing(plan):
    """그림, 글자, 합성에 실제로 쓴 값과 놓은 순서. JSON으로 읽은 것과 바로 견줄 수 있는 모양이다."""
    placed = [{"graphic": item.graphic, "job": item.job["id"], "cut": item.cut, "x": item.x,
               "y": item.y, "w": item.w, "frames": [item.f0, item.f1]} for item in plan.decorations]
    letters = [{"id": item.id, "text": item.text, "frames": [item.f0, item.f1],
                "style": item.style.id} for item in (*plan.captions, *plan.titles) if item.style]
    used = {row["style"] for row in letters}
    return json.loads(json.dumps({
        "jobs": {name: job_record(job) for name, job in sorted(plan.jobs.items())},
        "placed": placed, "letters": letters,
        "styles": [lettering.record(plan.styles[name]) for name in sorted(used)],
        "fonts": {family: lettering.face(family)[1] for family in families(plan)},
        "composites": plan.composed, **effects.freeze(plan)}))


def frozen_files(home):
    """동결한 그림, 합성 자료, 글꼴의 파일과 해시."""
    return {f"{base}/{name}": file_digest(path) for base in KEPT
            for name, path in plain_files(home / base)}


def still_allowed(live, plan):
    """쓴 그래픽의 packet, 해제, 재료를 지금 기준으로 다시 본다."""
    for job in plan.jobs.values():
        if why := live.current(job_record(job)):
            raise WorkshopError(f"화면에 쓴 그래픽을 더 쓸 수 없습니다. {why[1]}")


def authorize(run, live, plan, data):
    """만든 packet, 받은 자료, 실작 허용 기록의 역할·모델·세션, 정해진 감독을 지금 기록으로 다시 본다."""
    making(run)
    bond = live.row(plan.bond, "packet") if plan.bond else None
    if live.personal and not bond:
        raise WorkshopError("Personal 편집에는 승인받은 배정이 필요합니다.")
    if bond:
        require_role(run, bond["role"], bond["model"], bond["session"], allow=bond.get("allow"))
        if (plan.bond in live.lifted
                or set(plan.grounds) - {row["id"] for row in received(live, bond["packet"])}):
            raise WorkshopError("이 판을 맡은 packet이나 받은 자료를 거둬 결과를 내지 않습니다.")
    permit_graphics(run, data, bond)
    still_allowed(live, plan)


def same_edit(directory, plan):
    if digest(read_bytes(directory / "edit.json", "edit.json")) != plan.digest:
        raise WorkshopError("만드는 동안 edit.json이 바뀌어 결과를 확정하지 않았습니다.")


# 화면 조각

def sized(width, part, size):
    """화면 폭의 비율로 놓는 그림의 픽셀 크기. 가로세로 비율을 지키고 짝수로 맞춘다."""
    wide = 2 * max(1, round(width * part / 2))
    return wide, 2 * max(1, round(wide * size[1] / size[0] / 2))


def art_chain(item, low, high, canvas, fps):
    """그래픽에서 이 조각에 보일 프레임만 출력 번호에 맞춘다. 정지 그림은 한 장을 유지한다."""
    first, last = max(low, item.f0) - item.f0, min(high, item.f1) - item.f0
    if item.job["frames"] == 1:
        first, last = 0, 1
    chain = [f"trim=start_frame={first}:end_frame={last}", f"settb={1 / fps}",
             f"setpts=N+{max(0, item.f0 - low)}"]
    if tuple(item.job["size"]) != canvas:
        # 투명한 픽셀의 색이 가장자리에 번지지 않도록 알파를 곱한 채로 크기를 바꾼다.
        chain += ["format=gbrap16le", "premultiply=inplace=1",
                  f"scale={canvas[0]}:{canvas[1]}:flags=bilinear+accurate_rnd+full_chroma_int",
                  "unpremultiply=inplace=1"]
    return ",".join([*chain, TO_709, "format=yuva420p"])


def art_input(job):
    demuxer = DEMUXERS.get(job["path"].suffix.lower())
    if not demuxer:
        raise WorkshopError("그래픽 결과의 형식을 읽을 수 없습니다. gfx로 다시 만드세요.")
    return ["-protocol_whitelist", "file", "-f", demuxer, "-i", str(job["path"])]


def draw(plan, cut, n, canvas, read=True):
    """전체 출력의 n번째 프레임에서 이 컷이 쓰는 변환."""
    index = cut.picks[n - cut.f0]
    zoom = framing(cut, n, plan.fps)
    if plan.single:
        tracks = plan.guard.tracks(cut.entry)
        pts = None if tracks.still else tracks.pts[index]
        turn = turn_of(plan, cut, pts)
        shape = orientation.layout(orientation.upright(cut.entry["video"], turn[0]), turn[1],
                                   cut.crop, cut.fit, canvas, zoom)
        return layer_record(read, turn, (blur.circles(cut, n), []), shape, 0 if tracks.still else pts)
    return paint(plan.guard, cut.entry, index, canvas, read, True, cut.crop, cut.fit, zoom,
                 cut.curve[index] if cut.skin else None)


def layer_sheet(plan, cut, low, high, canvas, *, picks=None):
    rows, indices, last = [], [], None
    for n in (range(low, high) if picks is None else picks):
        index = cut.picks[n - cut.f0]
        rows.append(draw(plan, cut, n, canvas, index != last))
        indices.append(index)
        last = index

    def bare(row):
        x, y, w, h = row["place"]
        return x > 0.01 or y > 0.01 or x + w < canvas[0] - 0.01 or y + h < canvas[1] - 0.01

    # 색을 만질 때 검은 여백까지 바뀌지 않도록 여백이 있는 컷은 투명으로 받는다.
    alpha = bool(tint(cut.grade)) and any(bare(row) for row in rows)
    return SimpleNamespace(entry=cut.entry, rows=rows, indices=indices, canvas=canvas, alpha=alpha)


def asset_sheet(plan, item, low, high, width):
    guard, entry = plan.guard, item.entry
    turn = orientation.turn_at(guard.turns, entry, entry["video"].get("first_pts"))[0]
    canvas = sized(width, item.w, orientation.upright(entry["video"], turn))
    rows, indices, last = [], [], None
    for n in range(low, high):
        if item.f0 <= n < item.f1:
            index = item.picks[n - item.f0]
            if plan.balanced:
                rows.append(draw(plan, item, n, canvas, index != last))
            else:
                rows.append(paint(guard, entry, index, canvas, index != last, True, None, "cover"))
            last = index
        else:
            index = None
            rows.append(empty(canvas))
        indices.append(index)
    return SimpleNamespace(entry=entry, rows=rows, indices=indices, canvas=canvas, alpha=True)


def compose_scene(plan, low, high, width, height, graph, extra):
    """가린 층을 합성에 넘기고, 결과의 이름과 화면을 바꾸는 값을 준다.

    합성이 이 조각에 쓰려고 새로 만든 파일(문구 하나의 ASS 등)도 센다. 앞 조각이 남긴 것은 먼저 치운다.
    """
    room, files = plan.scene.room, plan.scene.files
    for name, path in plain_files(room):
        if name not in files:
            path.unlink()
    current = composer().render(plan, low, high, width, height, graph, "v0", extra, room)
    made = {name: file_digest(path) for name, path in plain_files(room) if name not in files}
    rows = [row for row in plan.composed if row["f0"] < high and row["f1"] > low]
    return current, ["scene", rows, files, made]


def survey_segment(plan, low, high, width, height, quality, *, requested):
    """발행할 표본의 위치와 인코딩한 조각 안의 위치를 함께 돌려준다."""
    picks = [n for n in requested if low <= n < high]
    if not picks:
        return None
    layers = visible(plan, low)
    # Transitions, temporal graphics and overlapping layers need the ordinary clock.
    sparse = (len(picks) < high - low and len(layers) == 1 and not acting(plan, low, high)
              and not fading(layers[0], low - layers[0].f0, high - low, plan.fps)
              and not any(x.f0 < high and x.f1 > low for x in (*plan.overlays, *plan.decorations)))
    path = segment(plan, low, high, width, height, quality, picks=picks if sparse else None)
    indices = list(range(len(picks))) if sparse else [n - low for n in picks]
    return path, indices, len(picks) if sparse else high - low


def segment(plan, low, high, width, height, quality, *, picks=None):
    """보호한 화면 조각 하나. 같은 변환과 같은 원본일 때만 캐시를 다시 쓴다."""
    run, fps, count, graph = plan.run, plan.fps, high - low, []
    layers, acts, extra, scene = visible(plan, low), acting(plan, low, high), [], None
    overlays = [item for item in plan.overlays if item.f0 < high and item.f1 > low]
    arts = [item for item in plan.decorations if item.f0 < high and item.f1 > low]
    if picks is not None:
        if (not plan.balanced or quality != "preview" or plan.display_fps != fps or fps != 25
                or not 1 <= len(picks) <= 48 or picks != sorted(set(picks))
                or picks[0] < low or picks[-1] >= high or len(layers) != 1 or acts or overlays or arts
                or fading(layers[0], low - layers[0].f0, count, fps)):
            raise WorkshopError("이 조각은 편집 표본만 따로 합성할 수 없습니다.")
        count = len(picks)
    sheets = [layer_sheet(plan, cut, low, high, (width, height), picks=picks) for cut in layers]
    sheets += [asset_sheet(plan, item, low, high, width) for item in overlays]

    def ground(name):
        graph.append(f"color=c=black:s={width}x{height}:r={fps},trim=end_frame={count},"
                     f"format=yuv420p,{TAGS}[{name}]")

    def lay(number, item, chain, when=""):
        """그림 하나를 지금까지의 화면 위에 놓는다."""
        graph.extend([f"[{number}:v]{chain}[a{number}]",
                      f"[{current}][a{number}]overlay=x={round(width * item.x)}:"
                      f"y={round(height * item.y)}:eof_action=repeat{when}[o{number}]"])
        return f"o{number}"

    for number, (cut, sheet) in enumerate(zip(layers, sheets)):
        fades = fading(cut, low - cut.f0, count, fps)
        if sheet.alpha:
            ground(f"b{number}")
            graph += [f"[{number}:v]{TO_709},format=yuva444p,split=2[c{number}][k{number}]",
                      f"[k{number}]alphaextract[m{number}]",
                      f"[c{number}]format=yuv444p,{','.join(tint(cut.grade))},format=yuv444p"
                      f"[g{number}]", f"[g{number}][m{number}]alphamerge[l{number}]",
                      f"[b{number}][l{number}]overlay=eof_action=repeat,settb={1 / fps}{fades}"
                      f"[v{number}]"]
        else:
            chain = [TO_709, "format=yuv420p", *tint(cut.grade), "format=yuv420p", TAGS,
                     f"settb={1 / fps}"]
            graph.append(f"[{number}:v]{','.join(chain)}{fades}[v{number}]")
    if not layers:
        ground("v0")
    current = "v0"
    if acts:
        # 두 층을 섞는 일까지 합성이 맡는다. 추가 입력은 층, 오버레이, 그림 다음 번호부터 쓴다.
        current, scene = compose_scene(plan, low, high, width, height, graph, extra)
    elif len(layers) == 2:
        top = layers[1]
        total = top.under.f1 - top.f0 + 1
        graph.append(f"[v0][v1]blend=all_expr='A+(B-A)*(N+{low - top.f0 + 1})/{total}'[mix]")
        current = "mix"
    for number, item in enumerate(overlays, len(layers)):
        current = lay(number, item, f"{TO_709},format=yuva420p")
    for number, item in enumerate(arts, len(sheets)):
        canvas = sized(width, item.w, item.job["size"])
        current = lay(number, item, art_chain(item, low, high, canvas, fps),
                      during(item.f0 - low, item.f1 - low, count, fps))
    script = subtitles(plan, low, high, width, height)
    typeset = "ass=filename=captions.ass" + (":fontsdir=fonts" if plan.fonts else "")
    finish = [*([typeset] if script else []),
              *covers(layers, low, high, width, height, fps),
              "format=yuv420p", TAGS, f"settb={1 / fps}"]
    displayed = display_count(plan, low, high)
    if picks is not None:
        # draw() used the absolute edit frame. ASS and drawbox also need the actual
        # time within this span. Pack the clock only after the last timed filter.
        ticks = "+".join(f"{n - low}*eq(N,{i})" for i, n in enumerate(picks))
        finish = [f"setpts='{ticks}'", *finish, "setpts=N"]
        displayed = count
    if not displayed:
        raise WorkshopError("이 조각에는 표시할 프레임이 없습니다.")
    if plan.display_fps != fps:
        # Apply masks, dissolves and motion on the edit clock. Decimate once at the output.
        finish += [f"select='eq(mod(n,2),{low % 2})'", f"settb={1 / plan.display_fps}", "setpts=N"]
    graph.append(f"[{current}]{','.join(finish)}[out]")
    # Drain the input even when the last edit frame is discarded. Chain checks the count.
    encode = encoding(quality, plan.display_fps, displayed if plan.display_fps == fps else None)
    jobs = [item.job for item in arts]
    jobs += [plan.jobs[effect["graphic"]] for effect in acts if effect.get("graphic")]
    used = [[identity(s.entry), digest(json.dumps(s.rows).encode()), s.indices, s.canvas, s.alpha]
            for s in sheets]
    used += [[job["id"], job["sha256"], job["path"].suffix] for job in jobs]
    if picks is not None:
        used.append(["survey", picks])
    if plan.balanced:
        used.append(["display", fps, plan.display_fps, displayed, width, height])
        for layer in (*layers, *overlays):
            used.append([getattr(layer, "speed", 1), layer.crop, layer.zoom, layer.fit,
                         [(getattr(item, "effective", item.preset), item.strength)
                          for item in layer.blurs
                          if item.f0 < high and item.f1 > low]])
    if plan.fonts:
        used.append(["fonts", sorted(content for _, content in plan.fonts.values())])
    drawn = graph
    if acts:
        # 합성 자료가 놓인 임시 폴더의 이름은 화면을 바꾸지 않으므로 키에서 뺀다.
        text = json.dumps([graph, extra], ensure_ascii=False, default=str)
        drawn = text.replace(str(plan.scene.room), "scene")
        used.append(scene)
    key = cache_key(run, "segment", used, drawn, script, encode, tools())
    target = cache_dir(run, "segments") / f"{key}.mp4"
    if not ready(target):
        with scratch(run) as room:
            (room / "captions.ass").write_text(script, encoding="utf-8")
            for path, _ in plan.fonts.values():
                link_into(room, f"fonts/{path.name}", path)
            for name, path in plain_files(plan.scene.room) if acts else ():
                link_into(room, name, path)
            with Chain(room) as chain:
                feeds, inputs = [], []
                for number, sheet in enumerate(sheets):
                    shown = feed(chain, room, f"s{number}", run, sheet.entry,
                                 plan.guard.tracks(sheet.entry), sheet.indices, sheet.rows,
                                 sheet.canvas, sheet.alpha)
                    feeds.append(shown)
                    inputs += raw_input(sheet.canvas, fps, shown.stdout.fileno())
                for item in arts:
                    inputs += art_input(item.job)
                for args in extra:
                    inputs += args
                chain.ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
                             *encode, "out.mp4", feeds=feeds, frames=displayed)
            for sheet in sheets:
                source_path(run, sheet.entry)
            for job in jobs:
                if file_digest(regular(job["path"], "그래픽")) != job["sha256"]:
                    raise WorkshopError(f"{job['id']}: 그래픽의 내용이 작업 기록과 달라 결과를 버렸습니다.")
            os.replace(room / "out.mp4", target)
    return target


# 편집 준비

def chosen_director(run):
    """감독을 지정했거나 승인 1에서 골랐으면 run.json의 director에 세션이 적혀 있다."""
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    return filled(record, "director")


def undecided(run, kind):
    """감독을 정하기 전의 Pilot인지."""
    return kind == "pilot" and not chosen_director(run)


def stored(run, kind, directory):
    """만든 결과와 동결본을 두는 곳. 편집 폴더와 이름만 같고 모델 세션에는 열리지 않는다."""
    home = private_dir(run, f"renders/{kind}") / directory.name
    return inside(home.relative_to(ROOT), "work/film-flow")


def owner(guard, home, packet, blind):
    """이 출력을 맡은 packet의 기록. 아무에게도 맡기지 않은 Run이면 이 기기에서만 쓰는 작업이라 None이다.

    --packet을 빼도 맡은 사람이 있으면 그 사람이 받은 범위를 적용한다. 맡았던 packet을 모두 거뒀거나,
    다른 판은 맡겨 두고 이 판만 맡은 사람이 없으면 한계 없이 만들지 않고 멈춘다.
    """
    if packet:
        bond = guard.bond(safe_name(packet, "packet 이름"))
        if not holds_place(bond, home):
            raise WorkshopError(f"이 packet의 대상은 {home} 폴더를 맡지 않았습니다.")
        return bond
    packets = [row for row in guard.rows if row["type"] == "packet"]
    known = [row for row in packets if holds_place(row, home)]
    live = [row for row in known if row["id"] not in guard.lifted]
    if len(live) > 1:
        raise WorkshopError(f"{home} 폴더를 맡은 packet이 여럿입니다. --packet으로 하나를 고르세요.")
    if live:
        return live[0]
    if guard.personal:
        raise WorkshopError(f"{home}의 유효한 배정이 없습니다. 승인한 새 폴더와 personal bind를 확인하세요.")
    if known:
        raise WorkshopError(f"{home} 폴더를 맡은 packet을 거뒀습니다. 사용자가 guard packet으로 새 대상을 "
                            "정하고 자료를 다시 전달해야 합니다.")
    if blind or packets or chosen_director(guard.run):
        raise WorkshopError(f"{home} 폴더를 맡은 packet이 없습니다. 사용자가 guard packet으로 맡을 사람을 "
                            "먼저 정해야 합니다.")
    return None


def bind(run, kind, directory, data, packet, strict=True, bare=False):
    """지금의 결정과, 이 출력을 맡은 packet이 실제로 받은 범위로 편집을 읽는다."""
    guard, plain = Guard(run), undecided(run, kind)
    bond = owner(guard, f"{kind}/{directory.name}", packet, plain)
    if bond:
        require_role(run, bond["role"], bond["model"], bond["session"], allow=bond.get("allow"))
        guard.lens = packet_views(guard, bond["packet"])
    permit_graphics(run, data, bond)
    plan = load_plan(run, data, strict, guard, plain, bare, bond["id"] if bond else None)
    if plan.rev != directory.name:
        raise WorkshopError("edit.json의 rev와 폴더 이름이 다릅니다.")
    confine(plan, bond)
    return plan


def confine(plan, bond):
    """packet의 대상이 받은 원본 구간만 썼는지 보고, 실제로 쓴 전달의 해제를 근거로 남긴다."""
    plan.bond, grounds = bond["id"] if bond else None, set()
    for item in plan.scope if bond else ():
        views = plan.guard.delivered(plan.guard.entry(item["source"]))
        for kind in ("picture", "sound"):
            if subtract(item[kind], [span for view in views for span in view[kind]]):
                raise WorkshopError(f"{item['source'].split('/')[0]}: 이 packet으로 받은 범위를 "
                                    "벗어난 구간을 썼습니다. 접근을 넓히지 않고 멈춥니다. 필요한 구간의 "
                                    "프록시나 보기를 해제해 전달한 뒤 다시 하세요.")
            grounds |= {view["release"] for view in views if overlap(item[kind], view[kind])}
    if plan.jobs:
        # 감독이 그림을 그릴 때 받아 둔 자료도 근거다. 하나라도 거두면 이 판도 함께 막힌다.
        given = {row["id"] for row in received(plan.guard, bond["packet"])}
        for name, job in plan.jobs.items():
            if set(job["releases"]) - given:
                raise WorkshopError(f"{name}: 이 packet에 지금 없는 자료를 근거로 만든 그래픽입니다. gfx로 "
                                    "다시 만드세요.")
            grounds |= set(job["releases"])
    plan.grounds = sorted(grounds)


def prepare(run, kind, directory, data, packet):
    """현재 허락으로 편집을 읽고, 채택한 구간을 원본 해상도로 추적한 뒤 다시 확인한다."""
    if kind == "revisions":
        guard = Guard(run)
        left = orientation.open_sources(guard.turns, guard.entries.values(), run)
        if left:
            raise WorkshopError("본편 전에 모든 영상과 사진의 방향을 정해야 합니다. 남은 원본은 "
                                f"{', '.join(left)}입니다.")
    plan = bind(run, kind, directory, data, packet)
    if sharpen(run, plan.guard, plan.wanted):
        Guard(run).sweep()
        plan = bind(run, kind, directory, data, packet)
    return plan


def recheck(run, plan, data):
    """만드는 동안 들어온 철회나 보류를 마지막으로 본다. 맡은 사람과 받은 자료, 감독도 그대로여야 한다."""
    live = Guard(run)
    if why := live.conflict(plan.scope, plan.guard.facts(plan.scope, plan.places)):
        raise WorkshopError(why[1])
    authorize(run, live, plan, data)
    return live


def enroll(plan, kind, path, parents=(), *, scope=None, shown=()):
    """결과물을 등록한다. 쓴 전달과 packet, 그래픽을 물려주므로 하나라도 거두면 이 결과물도 막힌다.

    보호 상태는 실제로 그릴 때 쓴 판단으로 적는다. shown은 이 결과물의 화면에 보이는 그래픽의 ID다.
    그런 결과물은 사용자가 본 뒤에만 다른 세션에 준다.
    """
    guard, scope = Guard(plan.run), plan.scope if scope is None else scope
    names = {name: guard.keep(job_record(job)) for name, job in plan.jobs.items()}
    return guard.register(
        kind, path, scope, parents, plan.places, plan.grounds, plan.bond,
        plan.guard.facts(scope, plan.places), jobs=names.values(),
        art={names[name] for name in shown})


def notice(shown):
    return {"user_check": "직접 그린 그림이 보입니다. 만든 세션이 아닌 곳에 주려면 사용자가 play로 본 뒤 "
                          "guard release를 자신의 터미널에서 실행해 확인합니다."} if shown else {}


def write_frames(plan, target):
    """출력 번호마다 층과 오버레이에 실제로 쓴 원본 프레임과 구도를 한 줄씩 적는다."""
    guard = plan.guard

    def seen(item, index):
        entry, tracks = item.entry, guard.tracks(item.entry)
        row = {"source": entry["id"], "version": entry["version"],
               "pts": None if tracks.still else tracks.pts[index],
               "time_base": None if tracks.still else entry["video"]["time_base"]}
        if plan.single:
            return row
        circles, boxes, clear = guard.veils(entry, index, True)
        return row | {"veiled": len(circles), "boxes": len(boxes),
                      "open": [spot[0] for spot in clear]}

    with open(target, "x", encoding="utf-8") as handle:
        for low, high in spans(plan, 0, plan.frames):
            layers, acts = visible(plan, low), acting(plan, low, high)
            for n in range(low, high):
                rows = []
                for order, cut in enumerate(layers):
                    index, shape = cut.picks[n - cut.f0], draw(plan, cut, n, FULL)
                    size = orientation.upright(cut.entry["video"], shape["rotate"])
                    # 합성하는 구간에서는 두 층의 비율이 하나로 정해지지 않으므로 mix를 비운다.
                    top = order and not acts and layers[1]
                    rows.append({"cut": cut.id, **seen(cut, index), "rotate_cw": shape["rotate"],
                                 "tilt_deg": shape["tilt"], "crop": shape["crop"],
                                 "place": shape["place"],
                                 "pixels": orientation.enlargement(size, shape),
                                 "skin": shape["skin"]["strength"] if shape["skin"] else 0,
                                 "mix": round((n - top.f0 + 1) / (top.under.f1 - top.f0 + 1), 6)
                                 if top else None if acts else 1})
                    if plan.single:
                        rows[-1]["blurred"] = [item.target for item in cut.blurs
                                               if item.f0 <= n < item.f1]
                above = [{"cut": item.cut, **seen(item, item.picks[n - item.f0])}
                         for item in plan.overlays if item.f0 <= n < item.f1]
                body = {"n": n, "layers": rows, "overlays": above}
                if plan.creative:
                    body["graphics"] = [
                        {"cut": item.cut, "graphic": item.graphic, "job": item.job["id"],
                         "frame": min(n - item.f0, item.job["frames"] - 1)}
                        for item in plan.decorations if item.f0 <= n < item.f1]
                    body["composites"] = [{"id": effect["id"], "kind": effect["kind"],
                                           "frame": n - effect["f0"]} for effect in acts]
                handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    return file_digest(target)


# 동결

def freeze(plan, room):
    """이 판이 쓴 분석과 결정, 그림, 합성 자료, 글꼴, 만든 사람이 받은 범위를 모은다.

    촬영 위치 좌표와 수신자 정보는 넣지 않는다. 캐시와 job 폴더를 비워도 여기 있는 파일로 Master를 만든다.
    그림의 고정한 소스와 결과는 graphics/JOB/에, 그림의 ID와 job의 짝은 graphics.json의 jobs에 있다.
    1.4에는 보호 결정과 받은 범위가 없으므로 그 자리에 프레임 시각과 얼굴 가림을 둔다.
    """
    guard, home = plan.guard, room / "frozen"
    home.mkdir(mode=0o700)
    names = {track_file(guard.entry(item["source"])) for item in plan.scope if item["picture"]}
    names |= {name for name in JUDGED if name in guard.study.files}
    if plan.single:
        bodies = ((CLOCKS, clocks(plan)), (BLURS, blur.record(plan)), (GRAPHICS, drawing(plan)))
    else:
        limits = {"bond": plan.bond, "releases": plan.grounds, "views": guard.lens}
        bodies = (("guard.json", {"rows": frozen_rows(guard)}), (SKIN, skin_record(plan)),
                  (LIMITS, limits), *([(GRAPHICS, drawing(plan))] if plan.creative else []))
    files = {}
    for name in sorted(names):
        (home / name).parent.mkdir(exist_ok=True)
        os.link(regular(guard.study.directory / name, "분석"), home / name)
        files[name] = guard.study.files[name]
    for name, body in bodies:
        write_json(home / name, body, mode=0o400)
        files[name] = file_digest(home / name)
    for job in plan.jobs.values():
        gfx.freeze(job, home)
    for path, _ in plan.fonts.values():
        link_into(home, f"fonts/{path.name}", path)
    for name in plan.scene.files if plan.scene else ():
        link_into(home, f"scene/{name}", plan.scene.room / name)
    files |= frozen_files(home)
    write_json(home / "manifest.json", {"version": guard.study.version, "files": files}, mode=0o400)
    return file_digest(home / "manifest.json")


def thaw(run, directory):
    """동결한 분석과 결정, 만든 사람이 받은 범위를 읽는다. 적힌 해시와 다르면 쓰지 않는다."""
    home = directory / "frozen"
    body = parse_json(read_bytes(home / "manifest.json", "동결 목록"), "동결 목록")
    analysis = Study(home, body.get("files") or {}, body.get("version"))
    rows, limits = analysis.read("guard.json"), analysis.read(LIMITS)
    if not rows or not isinstance(rows.get("rows"), list) or not limits:
        raise WorkshopError("동결한 보호 결정이 없습니다. 새 판을 만드세요.")
    kept = {name: content for name, content in analysis.files.items()
            if name.partition("/")[0] in KEPT}
    if frozen_files(home) != kept:
        raise WorkshopError("동결한 그래픽, 합성 자료, 글꼴이 목록과 다릅니다. 새 revision을 만드세요.")
    past = Guard(run, rows["rows"], analysis, limits["views"])
    return past, limits, file_digest(home / "manifest.json")


def seal(plan, kind, hashes):
    """이 판을 이루는 모든 값. JSON으로 읽은 것과 바로 견줄 수 있는 모양으로 만든다."""
    body = {"run": plan.run, "rev": plan.rev, "kind": kind, **contract_fields(plan.run),
            "output": OUTPUT,
            "edit_sha256": plan.digest, "sources": plan.bindings, "scope": plan.scope,
            "bond": plan.bond, "releases": plan.grounds,
            "facts": plan.guard.facts(plan.scope, plan.places), "quality": QUALITY,
            "tools": tools(), **hashes}
    if body["workshop_contract"] == "1.3":
        body["owner"] = run_owner(plan.run)
    return json.loads(json.dumps(body))


def same_tools(before):
    if tools() != before:
        raise WorkshopError("만드는 동안 FilmVision, ffmpeg, macOS 가운데 하나가 바뀌어 결과를 "
                            "버렸습니다. 다시 만드세요.")


def fresh(guard, *paths):
    """철회한 파일과 같은 내용이면 제자리에 놓기 전에 멈춘다."""
    if any(guard.refused(file_digest(path)) for path in paths):
        raise WorkshopError("철회한 결과물과 내용이 같습니다. 보호나 구간을 바꿔 다시 만드세요.")


def preview(run, kind, name, packet=None):
    """전체 미리보기를 만들고 그때의 편집, 프레임 표, 보호, 방향, 지명, 도구를 한 판으로 동결한다.

    한 판은 private 안에서 모두 만든 뒤 폴더째 한 번에 놓는다. 편집 폴더에는 아무것도 쓰지 않는다.
    """
    if single(run):
        return preview_direct(run, kind, name, packet)
    directory = edit_folder(run, kind, name)
    with lock(run_dir(run)):
        home = stored(run, kind, directory)
        if os.path.lexists(home):
            raise WorkshopError("이미 결과를 만든 판입니다. 새 이름이나 새 번호를 쓰세요.")
        if any(os.path.lexists(directory / n) for n in (*FINISHED, "frozen", "binding.json")):
            raise WorkshopError("편집 폴더에 결과와 같은 이름의 파일이 있습니다. 편집 폴더에는 입력만 두고 "
                                "새 이름이나 새 번호를 쓰세요.")
        data, used = read_bytes(directory / "edit.json", "edit.json"), tools()
        plan = prepare(run, kind, directory, data, packet)
        art = shown_art(plan, 0, plan.frames)
        with scratch(run) as room:
            settle_look(plan, room / "scene", 0, plan.frames)
            made = room / "render"
            made.mkdir(mode=0o700)
            hashes = {"frames_sha256": write_frames(plan, made / "frames.jsonl"),
                      "frozen_sha256": freeze(plan, made)}
            assemble(plan, 0, plan.frames, "preview", made / "preview.mp4", segment)
            (made / "edit.snapshot.json").write_bytes(data)
            write_json(made / "timeline.json",
                       {"rev": plan.rev, "edit_sha256": plan.digest,
                        "engine": contract_fields(run)["engine"]} | timeline(plan))
            hashes |= {"timeline_sha256": file_digest(made / "timeline.json"),
                       "preview_sha256": file_digest(made / "preview.mp4")}
            write_json(made / "binding.json", seal(plan, kind, hashes))
            for item in (*FINISHED, "binding.json"):
                (made / item).chmod(0o400)
            fresh(recheck(run, plan, data), made / "preview.mp4", made / "timeline.json")
            same_tools(used)
            same_edit(directory, plan)
            os.rename(made, home)
        shown = enroll(plan, "pilot" if kind == "pilot" else "preview", home / "preview.mp4",
                       shown=art)
        lines = enroll(plan, "timeline", home / "timeline.json", [shown["id"]])
    return {"rev": plan.rev, "product": shown["id"], "timeline": lines["id"],
            "binding_sha256": file_digest(home / "binding.json"),
            "preview_sha256": hashes["preview_sha256"], **notice(art)}


def reopen(run, kind, directory, packet, room):
    """동결한 v1.2 판을 구간본에 쓰도록 되돌린다. 바뀐 편집이나 그 뒤의 판단을 섞지 않는다."""
    past = revive(run, kind, directory, room)
    bond = owner(past.live, f"{kind}/{directory.name}", packet, undecided(run, kind))
    if (bond["id"] if bond else None) != past.plan.bond:
        raise WorkshopError("동결한 판을 만든 packet이 아닙니다. 새 판을 만드세요.")
    return past.plan, past.data, past.sealed


def render_range(run, kind, name, start_ms, end_ms, full=False, packet=None):
    """편집의 일부만 만든다. full이면 확대와 가림을 1080p 크기로 살필 수 있다. 결과는 private에만 있다.

    v1.2에서 이미 동결한 판이면 그 판의 편집과 자료로만 만든다.
    """
    if single(run):
        return range_direct(run, kind, name, start_ms, end_ms, full, packet)
    directory = edit_folder(run, kind, name)
    with lock(run_dir(run)), scratch(run) as room:
        used, sealed = tools(), None
        if creative(run) and os.path.lexists(stored(run, kind, directory)):
            plan, data, sealed = reopen(run, kind, directory, packet, room / "frozen")
        else:
            data = read_bytes(directory / "edit.json", "edit.json")
            plan = prepare(run, kind, directory, data, packet)
        low = math.floor(Fraction(start_ms, 1000) * plan.fps)
        high = min(plan.frames, math.ceil(Fraction(end_ms, 1000) * plan.fps))
        if not 0 <= low < high:
            raise WorkshopError("편집 안에 있는 구간이 아닙니다.")
        size = FULL if full else frame_size(plan, "preview")
        key = cache_key(run, "range", kind, directory.name, plan.digest, plan.bindings, size,
                        QUALITY["preview"], low, high, decisions(plan.guard),
                        plan.guard.study.version, plan.guard.lens, plan.bond, plan.grounds, used,
                        *([drawing(plan), sealed] if plan.creative else []))
        target = cache_dir(run, "ranges") / f"{key}.mp4"
        if not ready(target):
            if not sealed:
                settle_look(plan, room / "scene", low, high)
            assemble(plan, low, high, "preview", room / "out.mp4", segment, size)
            same_tools(used)
            (room / "out.mp4").chmod(0o400)
            os.replace(room / "out.mp4", target)
        recheck(run, plan, data)
        if sealed:
            same_edit(directory, plan)
        # 입력 권한과 철회 근거는 편집 전체에 유지하고, 수신 허락만 출력 구간으로 한정한다.
        shown = shown_art(plan, low, high)
        product = enroll(plan, "range", target, scope=range_scope(plan, low, high), shown=shown)
    return {"product": product["id"], "rev": plan.rev, "size": list(size),
            "edit_ms": [round(low * 1000 / plan.fps), round(high * 1000 / plan.fps)],
            **notice(shown)}


def caption_time(run, kind, name, cut, speech, packet=None):
    """자막에 적을 시각만 구한다. 렌더링하지 않지만 폴더를 맡은 packet의 조건을 똑같이 적용한다."""
    directory = edit_folder(run, kind, name)
    if single(run):
        gfx.without_packet(packet)
        if supports_story(contract_fields(run)):
            from . import observe, workflow
            with lock(run_dir(run)):
                record = production.read_ledger(run, owned=False)
                matches = [t for t in production.waiting(record) if not t["expired"]
                           and t["output"] == f"{kind}/{name}" and t["role"] == "director"]
                workflow.require(len(matches) == 1, "inactive_director")
                args = SimpleNamespace(task=matches[0]["id"], preview=False, edit=True, audio=False)
                task = observe.assignment(args, record)
                return cue(workflow.draft(run, record, task, bare=True), cut, speech)
        plan = open_direct(run, directory, read_bytes(directory / "edit.json", "edit.json"), bare=True)
        return cue(plan, cut, speech)
    with lock(run_dir(run)):
        plan = bind(run, kind, directory, read_bytes(directory / "edit.json", "edit.json"), packet,
                    strict=False, bare=True)
    return cue(plan, cut, speech)


def finished(guard, home, kind):
    """동결본의 미리보기에 해당하는 결과물 기록. 철회했거나 지금 허락과 다르면 멈춘다."""
    movie = regular(home / "preview.mp4", "preview.mp4")
    content = file_digest(movie)
    for row in guard.rows:
        if (row["type"] == "product" and row["kind"] == kind and row["sha256"] == content
                and guard.product_path(row).samefile(movie)):
            if why := guard.authority(row):
                raise WorkshopError(why[1])
            return row
    raise WorkshopError("이 미리보기는 등록된 결과물이 아닙니다. 새 판을 만드세요.")


# 동결한 판과 Master

def revive(run, kind, directory, room):
    """동결한 판을 그 판단 그대로 되돌리고, 지금의 철회와 허락으로도 쓸 수 있는지 확인한다.

    출력에는 private의 동결본만 쓴다. 편집 폴더의 edit.json은 그 뒤에 바뀌지 않았는지 볼 때만 읽는다.
    room에는 이 판을 다 쓸 때까지 남길 합성 자료를 잇는다.
    """
    home = stored(run, kind, directory)
    data = read_bytes(home / "edit.snapshot.json", "edit.snapshot.json")
    if read_bytes(directory / "edit.json", "edit.json") != data:
        raise WorkshopError("미리보기 뒤에 edit.json이 바뀌었습니다. 새 revision을 만드세요.")
    past, limits, frozen_digest = thaw(run, home)
    plan = load_plan(run, data, True, past, undecided(run, kind), bond_id=limits["bond"],
                     frozen=home / "frozen")
    plan.bond, plan.grounds = limits["bond"], limits["releases"]
    room.mkdir(mode=0o700)
    restore_look(plan, home / "frozen", room / "scene")
    if plan.creative and past.study.read(GRAPHICS) != drawing(plan):
        raise WorkshopError("동결한 그래픽, 글자, 합성이 편집과 다릅니다. 새 revision을 만드세요.")
    hashes = {"frames_sha256": write_frames(plan, room / "frames.jsonl"),
              "frozen_sha256": frozen_digest,
              "timeline_sha256": file_digest(regular(home / "timeline.json", "timeline")),
              "preview_sha256": file_digest(regular(home / "preview.mp4", "preview"))}
    if file_digest(regular(home / "frames.jsonl", "프레임 표")) != hashes["frames_sha256"]:
        raise WorkshopError("프레임 표가 동결한 값과 다릅니다. 새 revision을 만드세요.")
    binding = parse_json(read_bytes(home / "binding.json", "binding.json"), "binding.json")
    if binding != seal(plan, kind, hashes) or plan.rev != directory.name:
        raise WorkshopError("편집, 원본, 보호, 도구, 미리보기 가운데 동결한 값과 다른 것이 있습니다. "
                            "새 revision을 만드세요.")
    live = Guard(run)
    if why := live.conflict(plan.scope, binding["facts"]):
        raise WorkshopError(f"{why[1]} 새 revision과 승인 2가 필요합니다.")
    authorize(run, live, plan, data)
    source = finished(live, home, "pilot" if kind == "pilot" else "preview")
    recorded = {row["job"]["id"]: row["job"] for row in
                (live.row(name, "graphic") for name in source.get("jobs", ()))}
    if ([source["bond"], source["releases"]] != [plan.bond, plan.grounds]
            or recorded != {job["id"]: job_record(job) for job in plan.jobs.values()}):
        raise WorkshopError("미리보기를 만든 packet이나 근거가 동결한 값과 다릅니다. 새 revision을 만드세요.")
    return SimpleNamespace(plan=plan, data=data, source=source, live=live,
                           sealed=file_digest(home / "binding.json"))


def approved(run, directory, attempt, target, room):
    """동결한 판과 지금의 상태, 승인 2, 실행 기록을 모두 새로 읽어 이 출력이 허락되는지 확인한다."""
    past = revive(run, "revisions", directory, room)
    past.consent = require_attempt(run, past.plan.rev, past.source["sha256"], past.sealed, attempt,
                                   target)
    return past


def require_attempt(run, rev, preview_hash, sealed, attempt, target):
    """이 판의 승인 2와 하나뿐인 실행 기록을 확인하고, 맞는 승인 2 기록을 적힌 그대로 돌려준다."""
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    approvals, attempts = record.get("approvals"), record.get("attempts")
    if not isinstance(approvals, list) or not isinstance(attempts, list):
        raise WorkshopError("run.json의 approvals와 attempts는 목록이어야 합니다.")
    wanted = {"approval": 2, "rev": rev, "preview_sha256": preview_hash, "binding_sha256": sealed}
    consent = [row for row in approvals
               if agrees(row, wanted) and filled(row, "text") and filled(row, "at")]
    if not consent:
        raise WorkshopError("이 판과 맞고 승인 문장과 시각이 있는 승인 2 기록이 없습니다.")
    running = [row for row in attempts if isinstance(row, dict) and row.get("status") == "running"]
    if len(running) != 1 or not agrees(running[0], {"rev": rev, "attempt": attempt,
                                                    "path": target}):
        raise WorkshopError("이 출력과 맞는 running 실행 기록이 Run 전체에서 하나여야 합니다.")
    return consent


def master(run, rev, attempt):
    """승인한 판을 원본에서 1080p로 출력한다. 시작할 때와 확정 직전에 허락을 다시 읽는다."""
    run, attempt = safe_name(run, "RUN_ID"), numbered(attempt, "a")
    directory = edit_folder(run, "revisions", rev)
    home = f"output/film-flow/{run}/{directory.name}/{attempt}"
    if single(run):
        return master_direct(run, directory, attempt, home)
    # 같은 Run의 Master만 직렬화한다. 렌더와 원본·전달본을 읽는 동안에도 철회를 쓸 수 있다.
    with lock(private_dir(run, "master")), scratch(run) as room:
        past = approved(run, directory, attempt, home, room / "start")
        plan, sealed = past.plan, past.sealed
        target = inside(home, "output/film-flow")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.mkdir()
        except FileExistsError:
            raise WorkshopError("이미 쓴 attempt 폴더입니다. 다음 번호를 쓰세요.") from None
        movie = room / "master.mp4"
        assemble(plan, 0, plan.frames, "master", movie, segment)
        movie.chmod(0o400)
        content = file_digest(movie)
        latest = approved(run, directory, attempt, home, room / "end")
        source, live = latest.source, latest.live
        if latest.sealed != sealed:
            raise WorkshopError("출력하는 동안 동결한 값이 바뀌어 결과를 확정하지 않았습니다.")
        # 큰 파일을 읽은 뒤 발생한 철회도 놓치지 않도록 확정과 등록에만 Run 잠금을 쓴다.
        with lock(run_dir(run)):
            current = Guard(run)
            if (live.rows != current.rows or live.study.version != current.study.version
                    or live.entries != current.entries or current.refused(content)
                    or any(live.copy_mark(path) != mark for path, (mark, _) in live.copy_marks.items())):
                raise WorkshopError("확정 직전에 권한, 원본, 분석 또는 전달본이 바뀌어 Master를 보류합니다.")
            # 방금 그대로인 것을 본 전달본은 다시 읽지 않는다. 장부 밖에 있는 실작 허용 기록의 역할과 세션,
            # 정해진 감독, 재료 상태까지 여기서 마지막으로 본다.
            current.copy_marks.update(live.copy_marks)
            authorize(run, current, plan, latest.data)
            same_edit(directory, plan)
            output = inside(f"{home}/master.mp4", "output/film-flow")
            # v1.2는 해시가 같아도 시작할 때 읽은 승인 2가 문장과 시각까지 그대로일 때만 발행한다.
            consent = require_attempt(run, plan.rev, source["sha256"], sealed, attempt, home)
            if plan.creative and consent != past.consent:
                raise WorkshopError("출력하는 동안 승인 2 기록이 바뀌어 Master를 보류합니다. 승인 문장과 시각을 "
                                    "사용자와 확인한 뒤 새 attempt로 다시 하세요.")
            publish(movie, output)
            product = current.register("master", output, source["scope"], [source["id"]],
                                       facts=source["facts"], rendered_digest=content,
                                       jobs=source.get("jobs", ()), art=source.get("art", ()))
    return {"rev": plan.rev, "attempt": attempt, "path": home, "product": product["id"],
            "master_sha256": product["sha256"],
            "next": "사용자가 play로 이 파일을 처음부터 끝까지 보고 들은 뒤 승인 3을 정합니다."}


def nameless(movie, target):
    """미리보기 하나를 이름, 시각, 메타데이터가 남지 않는 비교용 규격으로 옮긴다."""
    lines = parse_json(read_bytes(movie.with_name("timeline.json"), "timeline"), "timeline")
    fps = Fraction(lines["fps"])
    if fps not in (25, 30):
        raise WorkshopError("시안의 표시 fps가 계약과 다릅니다.")
    audio = ["-c:a", "copy"] if fps == 25 else ["-c:a", "aac", "-b:a", "192k", "-ar", RATE, "-ac", 2]
    ffmpeg("-protocol_whitelist", "file", "-f", "mov", "-i", movie,
           "-map", "0:v:0", "-map", "0:a:0", "-vf", f"scale=1280:720,setsar=1,fps={fps}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-a53cc", "0", *audio, *CLEAN, target, lasting=lines["frames"] / fps)
    target.chmod(0o400)
    os.utime(target, (0, 0))


def neutral(run, packet, names):
    """두 후보의 이름을 지운 같은 규격의 사본. 대응표는 receipts에만 있다."""
    if single(run):
        return neutral_direct(run, packet, names)
    run, packet = safe_name(run, "RUN_ID"), safe_name(packet, "packet 이름")
    folders = [edit_folder(run, "pilot", name) for name in names]
    if len(folders) != 2 or folders[0].samefile(folders[1]):
        raise WorkshopError("서로 다른 두 후보가 필요합니다.")
    with lock(run_dir(run)):
        guard, chart = Guard(run), folder(f"work/film-flow/{run}/receipts")
        chart, home = chart / f"neutral-map-{packet}.json", private_dir(run, "neutral") / packet
        if os.path.lexists(chart) or os.path.lexists(home):
            raise WorkshopError("이미 쓴 이름입니다. 새 이름을 쓰세요.")
        rows = [(finished(guard, stored(run, "pilot", directory), "pilot"), directory)
                for directory in folders]
        makers = {guard.row(row["bond"], "packet")["session"] for row, _ in rows if row["bond"]}
        if len(makers) != 2:
            raise WorkshopError("서로 다른 두 세션이 각자의 packet으로 만든 Pilot만 비교합니다.")
        secrets.SystemRandom().shuffle(rows)
        named = dict(zip(("pilot-a.mp4", "pilot-b.mp4"), rows))
        with scratch(run) as room:
            for name, (row, _) in named.items():
                nameless(guard.product_path(row), room / name)
            guard = Guard(run)
            for row, _ in rows:
                if why := guard.authority(row):
                    raise WorkshopError(why[1])
            fresh(guard, *(room / name for name in named))
            files = {}
            for name, (row, directory) in named.items():
                files[name] = {"candidate": directory.name, "preview_sha256": row["sha256"]}
                if guard.personal:
                    files[name]["pilot"] = row["id"]
            write_json(chart, {"packet": packet, "files": files}, new=True, mode=0o600)
            home.mkdir()
            for name in named:
                publish(room / name, home / name)
        shown = {name: guard.register("neutral", home / name, row["scope"], [row["id"]],
                                      facts=row["facts"], jobs=row.get("jobs", ()),
                                      art=row.get("art", ()))["id"]
                 for name, (row, _) in named.items()}
    return {"packet": packet, "products": shown}


# 계약 1.4. 권한 장부 없이 같은 편집 자료로 시안, 시사본, 구간본, 비교본, 납품본을 만든다.

class Kept(Direct):
    """동결한 판이 읽는 자료. 프레임 시각과 같은 순간의 기록은 지금의 분석이 아니라 동결본에서 온다."""

    def __init__(self, run, analysis):
        super().__init__(run)
        self.study, self.clocks = analysis, analysis.read(CLOCKS)

    def tracks(self, entry):
        name = label(entry)
        if name not in self.cached and entry["video"] and entry["kind"] != "still":
            if name not in self.clocks:
                raise WorkshopError(f"{entry['id']}: 동결본에 프레임 시각이 없습니다. 새 판을 만드세요.")
            self.cached[name] = Frames(entry, self.clocks[name])
        return super().tracks(entry)


def clocks(plan):
    """화면에 쓴 원본의 실제 프레임 시각 전부. 이 값이 있으면 고른 프레임을 그대로 되살릴 수 있다."""
    entries = {label(item.entry): item.entry for item in (*plan.cuts, *plan.overlays)}
    return {name: plan.guard.tracks(entry).pts for name, entry in sorted(entries.items())
            if entry["kind"] != "still"}


def working(run, kind, directory):
    """판마다 따로 잠근다. 두 시안을 함께 만들고, 만드는 동안에도 작업 기록을 쓸 수 있다."""
    return lock(private_dir(run, f"locks/{kind}/{directory.name}"))


def heed(plan, check=None):
    """사용자가 쓰지 말라고 한 원본이나 구간이 편집에 들었으면 만들지 않는다."""
    limits = run_record(plan.run)[1].get("limits")
    if not limits and not check:
        return
    rows = [(item.id, item.entry, "picture", item) for item in plan.cuts]
    rows += [(item.id, item.entry, "sound", item) for item in plan.clips]
    rows += [(item.cut, item.entry, "picture", None) for item in plan.overlays]
    for name, entry, kind, item in rows:
        whole = item is None or entry["kind"] == "still"
        given = {"picture": [], "sound": []} | {
            kind: "all" if whole else [in_ms(entry, item.begin, item.end)]}
        if limits and production.barred(limits, entry, given):
            raise WorkshopError(f"{name}: 사용자가 쓰지 말라고 한 원본이나 구간입니다. 빼고 다시 편집하세요.")
        if check:
            check(entry, given)


def open_direct(run, directory, data, bare=False, kept=None, frozen=None):
    """편집을 읽어 계획으로 바꾼다. kept가 있으면 프레임 시각과 그래픽을 동결본에서만 읽는다."""
    plan = load_plan(run, data, guard=kept or Direct(run), bare=bare, frozen=frozen,
                     pilot=directory.parent.name == "pilot")
    if plan.rev != directory.name:
        raise WorkshopError("edit.json의 rev와 폴더 이름이 다릅니다.")
    heed(plan)
    return plan


def unchanged(directory, plan):
    """결과를 놓기 직전에 원본, 그래픽, 편집, 사용자가 둔 제한을 다시 본다. 하나라도 다르면 놓지 않는다."""
    assert_current(plan.run, plan.sources)
    if plan.balanced:
        effects.current(plan)
    for job in plan.jobs.values():
        gfx.current(plan.run, job)
    heed(plan)
    same_edit(directory, plan)


def bound(plan, kind, hashes):
    """이 판을 이루는 모든 값. 권한 기록이 없으므로 범위나 허락을 대신 적지 않는다."""
    return json.loads(json.dumps({
        "run": plan.run, "rev": plan.rev, "kind": kind, **contract_fields(plan.run),
        "owner": run_owner(plan.run), "output": OUTPUT | ({"fps": "25/1"} if plan.balanced else {}),
        "edit_sha256": plan.digest,
        "sources": plan.bindings, "quality": QUALITY, "tools": tools(), **hashes}))


def placed_at(path):
    return path.relative_to(ROOT).as_posix()


def commissioned(run, record, place):
    """이 판을 마지막으로 맡은 감독의 요청 ID와 그 결과로 반영한 편집. 지금도 그대로일 때만 준다.

    ledger 안에서만 부른다. 바뀐 원본은 ledger를 열 때 이미 만료로 적혀 있다. 만료하거나 취소한 요청의 결과는
    반영되지 않고, 같은 폴더를 새로 맡겼으면 마지막 요청이 달라지므로 모두 여기서 멈춘다.
    """
    task = next((row for row in reversed(record["tasks"]) if row["role"] == "director"
                 and row["output"].casefold() == place.casefold()), None)
    edit = record["edits"].get(place)
    if (not task or task["state"] != "completed" or not task["adopted"] or not edit
            or edit["task"] != task["id"]):
        raise WorkshopError(f"{place}: 이 판을 마지막으로 맡은 감독의 결과가 반영되지 않았습니다. result를 먼저 "
                            "적거나 새로 맡기세요.")
    if edit.get("expired"):
        raise WorkshopError(f"{place}: {edit['expired']} 바뀐 자료로 새로 맡기고 그 결과를 적으세요.")
    production.require_active(record, task)
    if production.cuts_of(run, place)[0] != edit["cuts"]:
        raise WorkshopError(f"{place}: 결과를 반영한 뒤 편집이 바뀌었습니다. 새 요청 ID로 맡기고 그 결과를 "
                            "적으세요.")
    return {"task": task["id"], "edit": edit}


def preview_direct(run, kind, name, packet=None):
    """전체를 만들고 원본의 변경 단서, 고른 프레임, 효과, 소리, 글자, 그래픽을 한 판으로 동결한다.

    반영한 감독의 결과로만 만든다. 만들기 전과 놓기 직전에 같은 요청과 편집인지 보고, 놓는 일과 기록을 한
    ledger에서 마친다. 끝까지 만든 뒤에만 폴더째 놓으므로, 실패하면 앞선 결과와 편집은 그대로이고 같은 이름으로
    다시 할 수 있다.
    """
    gfx.without_packet(packet)
    directory = edit_folder(run, kind, name)
    spot = f"{kind}/{directory.name}"
    with working(run, kind, directory), scratch(run) as room:
        home = stored(run, kind, directory)
        if os.path.lexists(home):
            raise WorkshopError("이미 결과를 만든 판입니다. 새 이름이나 새 번호를 쓰세요.")
        used = tools()
        with production.ledger(run, owned=False, wait=True) as record:
            given = commissioned(run, record, spot)
            data = read_bytes(directory / "edit.json", "edit.json")
        plan = open_direct(run, directory, data)
        settle_look(plan, room / "scene", 0, plan.frames)
        made = room / "render"
        made.mkdir(mode=0o700)
        hashes = {"frames_sha256": write_frames(plan, made / "frames.jsonl"),
                  "frozen_sha256": freeze(plan, made)}
        assemble(plan, 0, plan.frames, "preview", made / "preview.mp4", segment)
        (made / "edit.snapshot.json").write_bytes(data)
        write_json(made / "timeline.json", {"rev": plan.rev, "edit_sha256": plan.digest,
                                            "engine": contract_fields(run)["engine"]} | timeline(plan))
        hashes |= {"timeline_sha256": file_digest(made / "timeline.json"),
                   "preview_sha256": file_digest(made / "preview.mp4")}
        write_json(made / "binding.json", bound(plan, kind, hashes | {"task": given["task"]}))
        for item in (*FINISHED, "binding.json"):
            (made / item).chmod(0o400)
        same_tools(used)
        result = {"rev": plan.rev, "kind": kind, "task": given["task"],
                  "path": placed_at(home / "preview.mp4"),
                  "duration_ms": round(plan.frames * 1000 / plan.fps),
                  "preview_sha256": hashes["preview_sha256"],
                  "binding_sha256": file_digest(made / "binding.json"),
                  "effects": blur.summary(plan, 0, plan.frames)}
        try:
            # ledger가 이미 Run을 잠갔다. flock은 겹쳐 잡을 수 없으므로 이 안에서 Run을 다시 잠그지 않는다.
            with production.ledger(run, owned=False, wait=True) as record:
                if commissioned(run, record, spot) != given:
                    raise WorkshopError(f"{spot}: 만드는 동안 맡은 요청이나 반영한 결과가 바뀌어 영상을 놓지 "
                                        "않았습니다.")
                unchanged(directory, plan)
                production.remember(run, record, spot)
                record["renders"][spot] = {"result": json.loads(json.dumps(result, default=str)),
                                           "at": now()}
                if record["stage"] != "done":
                    record["stage"] = "pilot" if kind == "pilot" else "review"
                os.rename(made, home)
        except BaseException:
            # 놓은 뒤 기록을 저장하지 못했으면 기록에 없는 영상이 남지 않게 되돌린다.
            if os.path.lexists(home) and spot not in run_record(run)[1]["renders"]:
                os.rename(home, made)
            raise
    return result


def thaw_direct(run, home):
    """동결한 자료를 읽는다. 적힌 해시와 다르거나 빠진 파일이 있으면 쓰지 않는다."""
    body = parse_json(read_bytes(home / "manifest.json", "동결 목록"), "동결 목록")
    analysis = Study(home, body.get("files") or {}, body.get("version"))
    if any(name not in analysis.files for name in (CLOCKS, BLURS, GRAPHICS)):
        raise WorkshopError("동결한 프레임 시각이나 효과가 없습니다. 새 판을 만드세요.")
    kept = {name: content for name, content in analysis.files.items()
            if name.partition("/")[0] in KEPT}
    if frozen_files(home) != kept:
        raise WorkshopError("동결한 그래픽, 합성 자료, 글꼴이 목록과 다릅니다. 새 판을 만드세요.")
    return Kept(run, analysis), file_digest(home / "manifest.json")


def revive_direct(run, kind, directory, room, *, rendition=None):
    """동결한 판을 그대로 되돌린다. 얼굴이나 대상을 다시 찾지 않으며, 원본이 바뀌었으면 멈춘다."""
    home = stored(run, kind, directory) if not rendition else rendition
    data = read_bytes(home / "edit.snapshot.json", "edit.snapshot.json")
    if read_bytes(directory / "edit.json", "edit.json") != data:
        raise WorkshopError("시사본을 만든 뒤에 edit.json이 바뀌었습니다. 새 판을 만드세요.")
    kept, frozen_digest = thaw_direct(run, home / "frozen")
    plan = open_direct(run, directory, data, kept=kept, frozen=home / "frozen")
    room.mkdir(mode=0o700)
    restore_look(plan, home / "frozen", room / "scene")
    if kept.study.read(GRAPHICS) != drawing(plan):
        raise WorkshopError("동결한 그래픽, 글자, 합성이 편집과 다릅니다. 새 판을 만드세요.")
    hashes = {"frames_sha256": write_frames(plan, room / "frames.jsonl"),
              "frozen_sha256": frozen_digest,
              "timeline_sha256": file_digest(regular(home / "timeline.json", "timeline")),
              "preview_sha256": file_digest(regular(home / "preview.mp4", "시사본"))}
    if file_digest(regular(home / "frames.jsonl", "프레임 표")) != hashes["frames_sha256"]:
        raise WorkshopError("프레임 표가 동결한 값과 다릅니다. 새 판을 만드세요.")
    binding = parse_json(read_bytes(home / "binding.json", "binding.json"), "binding.json")
    if "task" in binding:
        # 요청을 함께 묶기 전에 만든 1.4 판에는 이 값이 없으며, 그대로 이어 간다.
        edit = run_record(run)[1]["edits"].get(f"{kind}/{directory.name}") or {}
        hashes["task"] = edit.get("task")
    if plan.balanced:
        hashes["rendition"] = binding.get("rendition")
    if binding != bound(plan, kind, hashes):
        raise WorkshopError("편집, 원본, 도구, 시사본 가운데 동결한 값과 다른 것이 있습니다. 새 판을 만드세요.")
    return SimpleNamespace(plan=plan, preview=hashes["preview_sha256"],
                           sealed=file_digest(home / "binding.json"))


def range_frames(plan, start_ms, end_ms):
    """구간본의 실제 첫 프레임과 끝 다음 프레임. 관찰 시각에는 반올림 전의 시작점을 쓴다."""
    low = math.floor(Fraction(start_ms, 1000) * plan.fps)
    high = min(plan.frames, math.ceil(Fraction(end_ms, 1000) * plan.fps))
    if not 0 <= low < high:
        raise WorkshopError("편집 안에 있는 구간이 아닙니다.")
    return low, high


def make_range(plan, room, low, high, used, *, size=None, sealed=None):
    """일반 range와 편집 관찰이 같이 쓰는 임시 구간본. 캐시로 발행할지는 호출자가 정한다."""
    if not sealed:
        settle_look(plan, room / "scene", low, high)
    path = room / "out.mp4"
    assemble(plan, low, high, "preview", path, segment, size)
    same_tools(used)
    path.chmod(0o400)
    return path


def range_direct(run, kind, name, start_ms, end_ms, full=False, packet=None):
    """편집의 일부. 이미 동결한 판이면 그 판의 자료로, 아니면 지금의 편집으로 만든다."""
    gfx.without_packet(packet)
    directory = edit_folder(run, kind, name)
    with working(run, kind, directory), scratch(run) as room:
        used, sealed = tools(), None
        if os.path.lexists(stored(run, kind, directory)):
            past = revive_direct(run, kind, directory, room / "frozen")
            plan, sealed = past.plan, past.sealed
        else:
            plan = open_direct(run, directory, read_bytes(directory / "edit.json", "edit.json"))
        low, high = range_frames(plan, start_ms, end_ms)
        size = FULL if full else frame_size(plan, "preview")
        # 가림의 자리는 편집, 원본, 방향, 도구에서 정해지므로 그 값들로 충분히 구별된다.
        key = cache_key(run, "range", kind, directory.name, plan.digest, plan.bindings, size,
                        QUALITY["preview"], low, high, plan.guard.study.files, used, drawing(plan),
                        sealed)
        target = cache_dir(run, "ranges") / f"{key}.mp4"
        if not ready(target):
            movie = make_range(plan, room, low, high, used, size=size, sealed=sealed)
            unchanged(directory, plan)
            os.replace(movie, target)
        else:
            unchanged(directory, plan)
    return {"rev": plan.rev, "kind": kind, "path": placed_at(target), "size": list(size),
            "edit_ms": [round(low * 1000 / plan.fps), round(high * 1000 / plan.fps)],
            "effects": blur.summary(plan, low, high)}


def consented(run, rev, past):
    """이 시사본을 승인한 사용자의 말. 없으면 만들거나 채워 넣지 않고 멈춘다."""
    rows = run_record(run)[1].get("approvals")
    wanted = {"approval": 2, "rev": rev, "preview_sha256": past.preview,
              "binding_sha256": past.sealed}
    found = [row for row in (rows if isinstance(rows, list) else ())
             if agrees(row, wanted) and filled(row, "text") and filled(row, "at")]
    if not found:
        raise WorkshopError("사용자가 이 시사본을 승인한 기록이 없습니다. 시사본을 보여 주고 답을 받은 뒤 task의 "
                            "decide로 적으세요.")
    return found


def master_direct(run, directory, attempt, home):
    """승인한 시사본과 같은 자료로 새 파일을 만든다. 실패하면 앞선 파일과 편집을 그대로 둔다."""
    with lock(private_dir(run, "master")), scratch(run) as room:
        if os.path.lexists(inside(home, "output/film-flow")):
            raise WorkshopError("이미 쓴 attempt 폴더입니다. 다음 번호를 쓰세요.")
        from . import profiles
        past = profiles.revive_master(run, directory, room / "start")
        plan, movie = past.plan, room / "master.mp4"
        consent = consented(run, plan.rev, past)
        assemble(plan, 0, plan.frames, "master", movie, segment)
        movie.chmod(0o400)
        content = file_digest(movie)
        latest = profiles.revive_master(run, directory, room / "end")
        with lock(run_dir(run), wait=True):
            if latest.sealed != past.sealed or consented(run, plan.rev, latest) != consent:
                raise WorkshopError("출력하는 동안 동결한 판이나 승인이 바뀌어 결과를 확정하지 않았습니다.")
            unchanged(directory, plan)
            if plan.balanced:
                production.before_publication(run, plan, latest)
            target = inside(home, "output/film-flow")
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.mkdir()
            except FileExistsError:
                raise WorkshopError("이미 쓴 attempt 폴더입니다. 다음 번호를 쓰세요.") from None
            publish(movie, target / "master.mp4")
    result = {"rev": plan.rev, "attempt": attempt, "path": home, "file": f"{home}/master.mp4",
              "master_sha256": content, "preview_sha256": past.preview,
              "next": ("전편 청취와 화면 확인 후 delivery_ready를 완료하세요."
                       if production.selective(run_record(run)[1]) else
                       "사용자에게 이 납품본을 보여 주고 수락할지 묻습니다.")}
    if plan.balanced and plan.recovered_segments:
        result["recovered_segments"] = plan.recovered_segments
    return result


def compared(run, record, directory):
    """비교할 시안의 요청, 반영한 편집, 판 기록. 반영한 결과로 만든 그대로가 아니면 멈춘다. ledger 안에서만 부른다."""
    spot, home = f"pilot/{directory.name}", stored(run, "pilot", directory)
    given, row = commissioned(run, record, spot), record["renders"].get(spot)
    if not row:
        raise WorkshopError(f"{spot}: 아직 만든 시안이 없습니다. pilot을 먼저 실행하세요.")
    sealed = read_bytes(home / "binding.json", "binding.json")
    binding = parse_json(sealed, "binding.json")
    if (row["result"].get("binding_sha256") != digest(sealed)
            or binding.get("task", given["task"]) != given["task"]
            or not agrees(binding, {
                "run": run, "rev": directory.name, "kind": "pilot", **contract_fields(run),
                "edit_sha256": digest(read_bytes(directory / "edit.json", "edit.json")),
                "preview_sha256": row["result"].get("preview_sha256")})):
        raise WorkshopError(f"{directory.name}: 시안이 만들 때의 기록과 다릅니다. 새 시안을 만드세요.")
    task = production.pick(record, given["task"])
    return given | {"binding": binding, "basis": production.pilot_basis(task)}


def neutral_direct(run, packet, names):
    """두 시안의 이름을 지운 같은 규격의 사본. 어느 쪽이 누구의 것인지는 receipts에만 적는다."""
    run, packet = safe_name(run, "RUN_ID"), safe_name(packet or "compare", "비교본 이름")
    folders = [edit_folder(run, "pilot", name) for name in names]
    if len(folders) != 2 or folders[0].samefile(folders[1]):
        raise WorkshopError("서로 다른 두 후보가 필요합니다.")
    chart = folder(f"work/film-flow/{run}/receipts") / f"neutral-map-{packet}.json"
    home, rows, book = private_dir(run, "neutral") / packet, [], load_book(run)
    with production.ledger(run, owned=False, wait=True) as record:
        given = [compared(run, record, directory) for directory in folders]
        if given[0]["basis"] != given[1]["basis"]:
            raise WorkshopError("같은 원본 판과 화면·소리 구간, 기준 편집으로 맡긴 두 시안만 비교하세요.")
    for directory, past in zip(folders, given):
        movie, binding = regular(stored(run, "pilot", directory) / "preview.mp4", "시안"), past["binding"]
        content = file_digest(movie)
        if content != binding["preview_sha256"]:
            raise WorkshopError(f"{directory.name}: 시안이 만들 때의 기록과 다릅니다. 새 시안을 만드세요.")
        entries = [find(book, row["id"], row["version"]) for row in binding["sources"].values()]
        rows.append((directory.name, movie, content, entries))
    secrets.SystemRandom().shuffle(rows)
    named = dict(zip(("pilot-a.mp4", "pilot-b.mp4"), rows))
    with scratch(run) as room:
        for name, (_, movie, _, _) in named.items():
            nameless(movie, room / name)
        with production.ledger(run, owned=False, wait=True) as record:
            if os.path.lexists(chart) or os.path.lexists(home):
                raise WorkshopError("이미 쓴 이름입니다. 새 이름을 쓰세요.")
            if [compared(run, record, directory) for directory in folders] != given:
                raise WorkshopError("비교본을 만드는 동안 시안의 요청이나 결과가 바뀌어 놓지 않았습니다.")
            assert_current(run, [entry for row in rows for entry in row[3]])
            write_json(chart, {"packet": packet, "files": {
                name: {"candidate": candidate, "preview_sha256": content}
                for name, (candidate, _, content, _) in named.items()}}, new=True, mode=0o600)
            home.mkdir()
            for name in named:
                publish(room / name, home / name)
    return {"packet": packet, "files": [placed_at(home / name) for name in named]}
