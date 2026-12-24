"""v1.1의 보호 렌더, 동결, Master.

출력 프레임마다 정해 둔 원본 프레임만 읽고, 층마다 먼저 가린 뒤 합성한다. 미리보기를 만들 때 그때의
판단을 frozen에 모으고, Master는 동결한 판단과 지금의 철회와 허락을 함께 읽는다.

모델 세션이 쓰는 pilot과 revisions 폴더에서는 edit.json만 읽는다. 만든 결과와 동결본은 모두
private/renders에 두고, 해제하고 전달한 사본만 packet으로 나간다.
"""

import json
import math
import os
import secrets
from fractions import Fraction
from types import SimpleNamespace

from . import orientation, place, sync
from .bridge import Chain, raw_input, tools
from .core import (
    CLEAN, CONTRACT, RATE, ROOT, Study, WorkshopError, cache_dir, cache_key, digest, ffmpeg,
    file_digest, folder, inside, lock, numbered, parse_json, private_dir, publish, read_bytes,
    ready, regular, run_dir, safe_name, scratch, write_json,
)
from .edit import OUTPUT, cue, load_plan, range_scope, timeline, visible, zoom_at
from .guard import (
    Guard, frozen_rows, holds_place, overlap, packet_views, received, subtract, track_file,
)
from .library import TAGS, TO_709, identity, label, source_path
from .render import (
    QUALITY, agrees, assemble, covers, edit_folder, encoding, fading, filled, frame_size, spans,
    subtitles, tint,
)
from .sight import decisions, empty, feed, moments, outline, paint, sharpen

FULL = (OUTPUT["width"], OUTPUT["height"])
FINISHED = ("edit.snapshot.json", "timeline.json", "frames.jsonl", "preview.mp4")
JUDGED = (orientation.FILE, sync.FILE, place.FILE)
SKIN, LIMITS = "skin.json", "limits.json"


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


# 화면 조각

def draw(plan, cut, n, canvas, read=True):
    """전체 출력의 n번째 프레임에서 이 컷이 쓰는 변환."""
    index = cut.picks[n - cut.f0]
    moment = Fraction(n - cut.f0) * 1000 / plan.fps
    return paint(plan.guard, cut.entry, index, canvas, read, True, cut.crop, cut.fit,
                 zoom_at(cut.zoom, moment), cut.curve[index] if cut.skin else None)


def layer_sheet(plan, cut, low, high, canvas):
    rows, indices, last = [], [], None
    for n in range(low, high):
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
    size = orientation.upright(entry["video"], turn)
    wide = 2 * max(1, round(width * item.w / 2))
    canvas = (wide, 2 * max(1, round(wide * size[1] / size[0] / 2)))
    rows, indices, last = [], [], None
    for n in range(low, high):
        if item.f0 <= n < item.f1:
            index = item.picks[n - item.f0]
            rows.append(paint(guard, entry, index, canvas, index != last, True, None, "cover"))
            last = index
        else:
            index = None
            rows.append(empty(canvas))
        indices.append(index)
    return SimpleNamespace(entry=entry, rows=rows, indices=indices, canvas=canvas, alpha=True)


def segment(plan, low, high, width, height, quality):
    """보호한 화면 조각 하나. 같은 변환과 같은 원본일 때만 캐시를 다시 쓴다."""
    run, fps, count, graph = plan.run, plan.fps, high - low, []
    layers = visible(plan, low)
    overlays = [item for item in plan.overlays if item.f0 < high and item.f1 > low]
    sheets = [layer_sheet(plan, cut, low, high, (width, height)) for cut in layers]
    sheets += [asset_sheet(plan, item, low, high, width) for item in overlays]

    def ground(name):
        graph.append(f"color=c=black:s={width}x{height}:r={fps},trim=end_frame={count},"
                     f"format=yuv420p,{TAGS}[{name}]")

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
    if len(layers) == 2:
        top = layers[1]
        total = top.under.f1 - top.f0 + 1
        graph.append(f"[v0][v1]blend=all_expr='A+(B-A)*(N+{low - top.f0 + 1})/{total}'[mix]")
        current = "mix"
    for number, item in enumerate(overlays, len(layers)):
        graph += [f"[{number}:v]{TO_709},format=yuva420p[a{number}]",
                  f"[{current}][a{number}]overlay=x={round(width * item.x)}:"
                  f"y={round(height * item.y)}:eof_action=repeat[o{number}]"]
        current = f"o{number}"
    script = subtitles(plan, low, high, width, height)
    finish = [*(["ass=filename=captions.ass"] if script else []),
              *covers(layers, low, high, width, height, fps),
              "format=yuv420p", TAGS, f"settb={1 / fps}"]
    graph.append(f"[{current}]{','.join(finish)}[out]")
    encode = encoding(quality, fps, count)
    used = [[identity(s.entry), digest(json.dumps(s.rows).encode()), s.indices, s.canvas, s.alpha]
            for s in sheets]
    key = cache_key(run, "segment", used, graph, script, encode, tools())
    target = cache_dir(run, "segments") / f"{key}.mp4"
    if not ready(target):
        with scratch(run) as room:
            (room / "captions.ass").write_text(script, encoding="utf-8")
            with Chain(room) as chain:
                feeds, inputs = [], []
                for number, sheet in enumerate(sheets):
                    shown = feed(chain, room, f"s{number}", run, sheet.entry,
                                 plan.guard.tracks(sheet.entry), sheet.indices, sheet.rows,
                                 sheet.canvas, sheet.alpha)
                    feeds.append(shown)
                    inputs += raw_input(sheet.canvas, fps, shown.stdout.fileno())
                chain.ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
                             *encode, "out.mp4", feeds=feeds, frames=count)
            for sheet in sheets:
                source_path(run, sheet.entry)
            os.replace(room / "out.mp4", target)
    return target


# 편집 준비

def chosen_director(run):
    """감독을 지정했거나 승인 1에서 골랐으면 run.json의 director에 세션이 적혀 있다."""
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    return filled(record, "director")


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
    if known:
        raise WorkshopError(f"{home} 폴더를 맡은 packet을 거뒀습니다. 사용자가 guard packet으로 새 대상을 "
                            "정하고 자료를 다시 전달해야 합니다.")
    if blind or packets or chosen_director(guard.run):
        raise WorkshopError(f"{home} 폴더를 맡은 packet이 없습니다. 사용자가 guard packet으로 맡을 사람을 "
                            "먼저 정해야 합니다.")
    return None


def bind(run, kind, directory, data, packet, strict=True, bare=False):
    """지금의 결정과, 이 출력을 맡은 packet이 실제로 받은 범위로 편집을 읽는다."""
    guard, plain = Guard(run), kind == "pilot" and not chosen_director(run)
    bond = owner(guard, f"{kind}/{directory.name}", packet, plain)
    if bond:
        guard.lens = packet_views(guard, bond["packet"])
    plan = load_plan(run, data, strict, guard, plain, bare)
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


def recheck(run, plan):
    """만드는 동안 들어온 철회나 보류를 마지막으로 본다. 근거로 쓴 전달과 packet도 그대로여야 한다."""
    live = Guard(run)
    if why := live.conflict(plan.scope, plan.guard.facts(plan.scope, plan.places)):
        raise WorkshopError(why[1])
    if plan.bond:
        packet = live.row(plan.bond, "packet")["packet"]
        if (plan.bond in live.lifted
                or set(plan.grounds) - {row["id"] for row in received(live, packet)}):
            raise WorkshopError("만드는 동안 이 packet이나 받은 자료를 거둬 결과를 버렸습니다.")
    return live


def enroll(plan, kind, path, parents=(), *, scope=None):
    """결과물을 등록한다. 쓴 전달과 만든 packet을 물려주므로 하나라도 거두면 이 결과물도 막힌다."""
    return Guard(plan.run, lens=plan.guard.lens).register(
        kind, path, plan.scope if scope is None else scope, parents, plan.places,
        plan.grounds, plan.bond)


def write_frames(plan, target):
    """출력 번호마다 층과 오버레이에 실제로 쓴 원본 프레임과 구도를 한 줄씩 적는다."""
    guard = plan.guard

    def seen(item, index):
        entry, tracks = item.entry, guard.tracks(item.entry)
        row = {"source": entry["id"], "version": entry["version"],
               "pts": None if tracks.still else tracks.pts[index],
               "time_base": None if tracks.still else entry["video"]["time_base"]}
        circles, boxes, clear = guard.veils(entry, index, True)
        return row | {"veiled": len(circles), "boxes": len(boxes),
                      "open": [spot[0] for spot in clear]}

    with open(target, "x", encoding="utf-8") as handle:
        for low, high in spans(plan, 0, plan.frames):
            layers = visible(plan, low)
            for n in range(low, high):
                rows = []
                for order, cut in enumerate(layers):
                    index, shape = cut.picks[n - cut.f0], draw(plan, cut, n, FULL)
                    size = orientation.upright(cut.entry["video"], shape["rotate"])
                    top = order and layers[1]
                    rows.append({"cut": cut.id, **seen(cut, index), "rotate_cw": shape["rotate"],
                                 "tilt_deg": shape["tilt"], "crop": shape["crop"],
                                 "place": shape["place"],
                                 "pixels": orientation.enlargement(size, shape),
                                 "skin": shape["skin"]["strength"] if shape["skin"] else 0,
                                 "mix": round((n - top.f0 + 1) / (top.under.f1 - top.f0 + 1), 6)
                                 if top else 1})
                above = [{"cut": item.cut, **seen(item, item.picks[n - item.f0])}
                         for item in plan.overlays if item.f0 <= n < item.f1]
                handle.write(json.dumps({"n": n, "layers": rows, "overlays": above},
                                        ensure_ascii=False) + "\n")
    return file_digest(target)


# 동결

def freeze(plan, room):
    """이 판이 쓴 분석과 결정, 만든 사람이 받은 범위를 모은다. 위치 좌표와 허락 기록은 넣지 않는다."""
    guard, home = plan.guard, room / "frozen"
    home.mkdir(mode=0o700)
    names = {track_file(guard.entry(item["source"])) for item in plan.scope if item["picture"]}
    names |= {name for name in JUDGED if name in guard.study.files}
    files = {}
    for name in sorted(names):
        (home / name).parent.mkdir(exist_ok=True)
        os.link(regular(guard.study.directory / name, "분석"), home / name)
        files[name] = guard.study.files[name]
    limits = {"bond": plan.bond, "releases": plan.grounds, "views": guard.lens}
    for name, body in (("guard.json", {"rows": frozen_rows(guard)}), (SKIN, skin_record(plan)),
                       (LIMITS, limits)):
        write_json(home / name, body, mode=0o400)
        files[name] = file_digest(home / name)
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
    past = Guard(run, rows["rows"], analysis, limits["views"])
    return past, limits, file_digest(home / "manifest.json")


def seal(plan, kind, hashes):
    """이 판을 이루는 모든 값. JSON으로 읽은 것과 바로 견줄 수 있는 모양으로 만든다."""
    body = {"run": plan.run, "rev": plan.rev, "kind": kind, **CONTRACT, "output": OUTPUT,
            "edit_sha256": plan.digest, "sources": plan.bindings, "scope": plan.scope,
            "bond": plan.bond, "releases": plan.grounds,
            "facts": plan.guard.facts(plan.scope, plan.places), "quality": QUALITY,
            "tools": tools(), **hashes}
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
        settle_skin(plan)
        with scratch(run) as room:
            made = room / "render"
            made.mkdir(mode=0o700)
            hashes = {"frames_sha256": write_frames(plan, made / "frames.jsonl"),
                      "frozen_sha256": freeze(plan, made)}
            assemble(plan, 0, plan.frames, "preview", made / "preview.mp4", segment)
            (made / "edit.snapshot.json").write_bytes(data)
            write_json(made / "timeline.json", {"rev": plan.rev, "edit_sha256": plan.digest,
                                                "engine": CONTRACT["engine"]} | timeline(plan))
            hashes |= {"timeline_sha256": file_digest(made / "timeline.json"),
                       "preview_sha256": file_digest(made / "preview.mp4")}
            write_json(made / "binding.json", seal(plan, kind, hashes))
            for item in (*FINISHED, "binding.json"):
                (made / item).chmod(0o400)
            fresh(recheck(run, plan), made / "preview.mp4", made / "timeline.json")
            same_tools(used)
            os.rename(made, home)
        shown = enroll(plan, "pilot" if kind == "pilot" else "preview", home / "preview.mp4")
        lines = enroll(plan, "timeline", home / "timeline.json", [shown["id"]])
    return {"rev": plan.rev, "product": shown["id"], "timeline": lines["id"],
            "binding_sha256": file_digest(home / "binding.json"),
            "preview_sha256": hashes["preview_sha256"]}


def render_range(run, kind, name, start_ms, end_ms, full=False, packet=None):
    """편집의 일부만 만든다. full이면 확대와 가림을 1080p 크기로 살필 수 있다. 결과는 private에만 있다."""
    directory = edit_folder(run, kind, name)
    with lock(run_dir(run)):
        used = tools()
        plan = prepare(run, kind, directory, read_bytes(directory / "edit.json", "edit.json"),
                       packet)
        low = math.floor(Fraction(start_ms, 1000) * plan.fps)
        high = min(plan.frames, math.ceil(Fraction(end_ms, 1000) * plan.fps))
        if not 0 <= low < high:
            raise WorkshopError("편집 안에 있는 구간이 아닙니다.")
        size = FULL if full else frame_size(plan, "preview")
        key = cache_key(run, "range", kind, directory.name, plan.digest, plan.bindings, size,
                        QUALITY["preview"], low, high, decisions(plan.guard),
                        plan.guard.study.version, plan.guard.lens, plan.bond, plan.grounds, used)
        target = cache_dir(run, "ranges") / f"{key}.mp4"
        if not ready(target):
            settle_skin(plan)
            with scratch(run) as room:
                assemble(plan, low, high, "preview", room / "out.mp4", segment, size)
                same_tools(used)
                (room / "out.mp4").chmod(0o400)
                os.replace(room / "out.mp4", target)
        recheck(run, plan)
        # 입력 권한과 철회 근거는 편집 전체에 유지하고, 수신 허락만 출력 구간으로 한정한다.
        product = enroll(plan, "range", target, scope=range_scope(plan, low, high))
    return {"product": product["id"], "rev": plan.rev, "size": list(size),
            "edit_ms": [round(low * 1000 / plan.fps), round(high * 1000 / plan.fps)]}


def caption_time(run, kind, name, cut, speech, packet=None):
    """자막에 적을 시각만 구한다. 렌더링하지 않지만 폴더를 맡은 packet의 조건을 똑같이 적용한다."""
    directory = edit_folder(run, kind, name)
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


# Master

def approved(run, directory, attempt, target):
    """동결한 판단과 지금의 상태를 모두 새로 읽어 이 출력이 허락되는지 확인한다.

    출력에는 private의 동결본만 쓴다. 편집 폴더의 edit.json은 그 뒤에 바뀌지 않았는지 볼 때만 읽는다.
    """
    home = stored(run, "revisions", directory)
    data = read_bytes(home / "edit.snapshot.json", "edit.snapshot.json")
    if read_bytes(directory / "edit.json", "edit.json") != data:
        raise WorkshopError("미리보기 뒤에 edit.json이 바뀌었습니다. 새 revision을 만드세요.")
    past, limits, frozen_digest = thaw(run, home)
    plan = load_plan(run, data, True, past)
    plan.bond, plan.grounds = limits["bond"], limits["releases"]
    restore_skin(plan)
    with scratch(run) as room:
        hashes = {"frames_sha256": write_frames(plan, room / "frames.jsonl"),
                  "frozen_sha256": frozen_digest,
                  "timeline_sha256": file_digest(regular(home / "timeline.json", "timeline")),
                  "preview_sha256": file_digest(regular(home / "preview.mp4", "preview"))}
    if file_digest(regular(home / "frames.jsonl", "프레임 표")) != hashes["frames_sha256"]:
        raise WorkshopError("프레임 표가 동결한 값과 다릅니다. 새 revision을 만드세요.")
    binding = parse_json(read_bytes(home / "binding.json", "binding.json"), "binding.json")
    if binding != seal(plan, "revisions", hashes) or plan.rev != directory.name:
        raise WorkshopError("편집, 원본, 보호, 도구, 미리보기 가운데 동결한 값과 다른 것이 있습니다. "
                            "새 revision을 만드세요.")
    live = Guard(run)
    if why := live.conflict(plan.scope, binding["facts"]):
        raise WorkshopError(f"{why[1]} 새 revision과 승인 2가 필요합니다.")
    source = finished(live, home, "preview")
    if [source["bond"], source["releases"]] != [plan.bond, plan.grounds]:
        raise WorkshopError("미리보기를 만든 packet이나 근거가 동결한 값과 다릅니다. 새 revision을 만드세요.")
    sealed = file_digest(home / "binding.json")
    require_attempt(run, plan.rev, hashes["preview_sha256"], sealed, attempt, target)
    return plan, sealed, source, live


def require_attempt(run, rev, preview_hash, sealed, attempt, target):
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    approvals, attempts = record.get("approvals"), record.get("attempts")
    if not isinstance(approvals, list) or not isinstance(attempts, list):
        raise WorkshopError("run.json의 approvals와 attempts는 목록이어야 합니다.")
    wanted = {"approval": 2, "rev": rev, "preview_sha256": preview_hash, "binding_sha256": sealed}
    if not any(agrees(row, wanted) and filled(row, "text") and filled(row, "at")
               for row in approvals):
        raise WorkshopError("이 판과 맞고 승인 문장과 시각이 있는 승인 2 기록이 없습니다.")
    running = [row for row in attempts if isinstance(row, dict) and row.get("status") == "running"]
    if len(running) != 1 or not agrees(running[0], {"rev": rev, "attempt": attempt,
                                                    "path": target}):
        raise WorkshopError("이 출력과 맞는 running 실행 기록이 Run 전체에서 하나여야 합니다.")


def master(run, rev, attempt):
    """승인한 판을 원본에서 1080p로 출력한다. 시작할 때와 확정 직전에 허락을 다시 읽는다."""
    run, attempt = safe_name(run, "RUN_ID"), numbered(attempt, "a")
    directory = edit_folder(run, "revisions", rev)
    home = f"output/film-flow/{run}/{directory.name}/{attempt}"
    # 같은 Run의 Master만 직렬화한다. 렌더와 원본·전달본을 읽는 동안에도 철회를 쓸 수 있다.
    with lock(private_dir(run, "master")):
        plan, sealed, _, _ = approved(run, directory, attempt, home)
        target = inside(home, "output/film-flow")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.mkdir()
        except FileExistsError:
            raise WorkshopError("이미 쓴 attempt 폴더입니다. 다음 번호를 쓰세요.") from None
        with scratch(run) as room:
            movie = room / "master.mp4"
            assemble(plan, 0, plan.frames, "master", movie, segment)
            movie.chmod(0o400)
            content = file_digest(movie)
            _, latest, source, live = approved(run, directory, attempt, home)
            if latest != sealed:
                raise WorkshopError("출력하는 동안 동결한 값이 바뀌어 결과를 확정하지 않았습니다.")
            # 큰 파일을 읽은 뒤 발생한 철회도 놓치지 않도록 확정과 등록에만 Run 잠금을 쓴다.
            with lock(run_dir(run)):
                current = Guard(run)
                if (live.rows != current.rows or live.study.version != current.study.version
                        or live.entries != current.entries or current.refused(content)
                        or any(live.copy_mark(path) != mark for path, (mark, _) in live.copy_marks.items())):
                    raise WorkshopError("확정 직전에 권한, 원본, 분석 또는 전달본이 바뀌어 Master를 보류합니다.")
                require_attempt(run, plan.rev, source["sha256"], sealed, attempt, home)
                if digest(read_bytes(directory / "edit.json", "edit.json")) != plan.digest:
                    raise WorkshopError("확정 직전에 편집이 바뀌어 Master를 보류합니다.")
                output = inside(f"{home}/master.mp4", "output/film-flow")
                publish(movie, output)
                product = current.register("master", output, source["scope"], [source["id"]],
                                           facts=source["facts"], rendered_digest=content)
    return {"rev": plan.rev, "attempt": attempt, "path": home, "product": product["id"],
            "master_sha256": product["sha256"],
            "next": "사용자가 play로 이 파일을 처음부터 끝까지 보고 들은 뒤 승인 3을 정합니다."}


def neutral(run, packet, names):
    """두 후보의 이름을 지운 같은 규격의 사본. 대응표는 receipts에만 있다."""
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
                movie = guard.product_path(row)
                lines = parse_json(read_bytes(movie.with_name("timeline.json"), "timeline"),
                                   "timeline")
                ffmpeg("-protocol_whitelist", "file", "-f", "mov", "-i", movie,
                       "-map", "0:v:0", "-map", "0:a:0", "-vf", "scale=1280:720,setsar=1,fps=30",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-a53cc", "0", "-c:a", "aac", "-b:a", "192k", "-ar", RATE, "-ac", 2,
                       *CLEAN, room / name, lasting=lines["frames"] / Fraction(lines["fps"]))
                (room / name).chmod(0o400)
                os.utime(room / name, (0, 0))
            guard = Guard(run)
            for row, _ in rows:
                if why := guard.authority(row):
                    raise WorkshopError(why[1])
            fresh(guard, *(room / name for name in named))
            write_json(chart, {"packet": packet, "files": {
                name: {"candidate": directory.name, "preview_sha256": row["sha256"]}
                for name, (row, directory) in named.items()}}, new=True, mode=0o600)
            home.mkdir()
            for name in named:
                publish(room / name, home / name)
        shown = {name: guard.register("neutral", home / name, row["scope"], [row["id"]],
                                      facts=row["facts"])["id"] for name, (row, _) in named.items()}
    return {"packet": packet, "products": shown}
