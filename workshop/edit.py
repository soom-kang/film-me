"""edit.json을 읽어 프레임과 샘플 단위 계획으로 바꾼다. 모르는 필드는 오류다."""

import itertools
import json
import math
import re
import unicodedata
from fractions import Fraction
from types import SimpleNamespace

from . import effects, gfx, lettering, orientation, place, reactions
from .cadence import CADENCES, SPEEDS, pick, pick_asset, retime_frames
from .core import (
    RATE, REVIEW, SCENE, PREVIEW_FIRST, direct_record, review_first, WorkshopError, balanced, contract_fields, creative, digest, nearest, parse_json, safe_name,
    single, stable_digest,
)
from .guard import extent, join_scope, overlap, public_label, scope_item, subtract
from .library import find, identity, load_book, origin, overlay_ready, source_reader

OUTPUT = {"width": 1920, "height": 1080, "fps": "30/1"}
EASES = ("linear", "smooth", "cut")
DRAWN = ("remotion", "hyperframes")
# 계약 1.4의 컷 효과. 자리를 적지 않아도 첫 화면에서 고를 수 있는 대상의 이름이다.
FACE_BLUR = "face_blur"
PLACED_PEOPLE = ("left_person", "right_person", "center_person", "only_person")
MIN_PEAK = 1.3
# 단어의 시각은 조금씩 어긋나므로 지운 소리의 앞뒤 0.15초에 걸친 말도 자막으로 내지 않는다.
MUTE_ROOM = Fraction(150, 1000)
SLIP = Fraction(1, 20)
TAIL = Fraction(1, 5), Fraction(3, 10), Fraction(1, 2)
UNSURE = re.compile(r"[\[({【（]\s*확인\s*필요")

GRADES = {
    "none": {},
    "dawn-match": {"temperature": 0.25, "contrast": 1.03, "saturation": 0.94, "gamma": 1.05},
    "warm": {"temperature": 0.3},
    "cool": {"temperature": -0.3},
    "soft": {"contrast": 0.95, "saturation": 0.92, "gamma": 1.03},
}
LIMITS = {"temperature": (-1, 1), "brightness": (-0.3, 0.3), "contrast": (0.5, 1.5),
          "saturation": (0, 2), "gamma": (0.5, 2)}


def need(raw, required, optional, where):
    if not isinstance(raw, dict):
        raise WorkshopError(f"{where}: 객체여야 합니다.")
    missing = set(required) - raw.keys()
    extra = raw.keys() - set(required) - set(optional) - {"note"}
    if missing or extra:
        raise WorkshopError(
            f"{where}: 빠진 필드 {sorted(missing)}, 지원하지 않는 필드 {len(extra)}개")


def listed(raw, key, where):
    value = raw.get(key, [])
    if not isinstance(value, list):
        raise WorkshopError(f"{where}: {key}는 목록이어야 합니다.")
    return value


def number(raw, key, low, high, default=None, whole=False):
    value = raw.get(key, default)
    if type(value) not in ((int,) if whole else (int, float)) or not low <= value <= high:
        raise WorkshopError(f"{key}: {low}~{high} 범위의 {'정수' if whole else '수'}여야 합니다.")
    return value


def millis(raw, key, default=None):
    return Fraction(number(raw, key, 0, 10**9, default, whole=True), 1000)


def window(raw, where):
    begin, end = millis(raw, "in_ms"), millis(raw, "out_ms")
    if begin >= end:
        raise WorkshopError(f"{where}: out_ms가 in_ms보다 뒤여야 합니다.")
    return begin, end


def within(raw, item, where):
    """보호 구간이 대상 밖으로 나가면 일부만 적용하지 않고 거부한다."""
    begin, end = window(raw, where)
    if begin * 1000 < math.floor(item.place * 1000) or end * 1000 > math.ceil(item.stop * 1000):
        raise WorkshopError(f"{where}: protection 구간이 컷의 화면이나 소리 구간을 벗어납니다.")
    return begin, end


def to_frames(begin, end, fps, where):
    first, last = nearest(begin * fps), nearest(end * fps)
    if last <= first:
        raise WorkshopError(f"{where}: 한 프레임보다 짧은 구간입니다.")
    return first, last


def ratio(value, where):
    try:
        return Fraction(value if isinstance(value, str) else None)
    except (TypeError, ValueError, ZeroDivisionError):
        raise WorkshopError(f"{where}: \"1/600\" 같은 분수 문자열이어야 합니다.") from None


def source_range(raw, info, where):
    if not info:
        raise WorkshopError(f"{where}: 원본에 해당 스트림이 없습니다.")
    base = ratio(raw["time_base"], where)
    if base != Fraction(info["time_base"]):
        raise WorkshopError(f"{where}: time_base가 원본과 다릅니다.")
    first = number(raw, "in_pts", -(2**62), 2**62, whole=True)
    last = number(raw, "out_pts", -(2**62), 2**62, whole=True)
    if not info["first_pts"] <= first < last <= info["end_pts"]:
        raise WorkshopError(f"{where}: PTS 범위가 원본을 벗어납니다.")
    return first * base, last * base


def rectangle(raw):
    x, y = number(raw, "x", 0, 1), number(raw, "y", 0, 1)
    w, h = number(raw, "w", 0.01, 1), number(raw, "h", 0.01, 1)
    if x + w > 1.000001 or y + h > 1.000001:
        raise WorkshopError("사각형이 화면을 벗어납니다.")
    return x, y, w, h


def grade(raw):
    if isinstance(raw, str):
        raw = {"preset": raw}
    need(raw, (), {"preset", *LIMITS}, "color")
    if raw.get("preset", "none") not in GRADES:
        raise WorkshopError(f"color: {', '.join(GRADES)} 중에서 고르세요.")
    values = GRADES[raw.get("preset", "none")] | {k: v for k, v in raw.items() if k in LIMITS}
    return {key: number(values, key, *LIMITS[key]) for key in values}


def audio_clip(raw, entry, where):
    need(raw, {"in_pts", "out_pts", "time_base", "place_ms"},
         {"gain_db", "fade_in_ms", "fade_out_ms", "low_boom"}, where)
    begin, end = source_range(raw, entry["audio"], where)
    place = millis(raw, "place_ms")
    stop = place + end - begin
    if raw.get("low_boom", "none") not in ("none", "mild"):
        raise WorkshopError(f"{where}: low_boom은 none 또는 mild입니다.")
    clip = SimpleNamespace(
        id=where, entry=entry, begin=begin, end=end, place=place, stop=stop,
        s0=nearest(place * RATE), s1=nearest(stop * RATE), pts=[raw["in_pts"], raw["out_pts"]],
        gain=number(raw, "gain_db", -60, 12, 0), mild=raw.get("low_boom") == "mild",
        fade_in=nearest(millis(raw, "fade_in_ms", 0) * RATE),
        fade_out=nearest(millis(raw, "fade_out_ms", 0) * RATE), mutes=[], near=[])
    if clip.s1 <= clip.s0:
        raise WorkshopError(f"{where}: 한 샘플보다 짧은 소리입니다.")
    return clip


def fixed_output(run, edit, drawn):
    """보호 Run은 계약과 출력 조건을 편집 파일에도 적는다. 빠지거나 다르면 옛 계약으로 읽지 않는다."""
    options = {"graphics", "composites"} if drawn else set()
    expected = OUTPUT
    if balanced(run):
        options.add("sfx")
        expected = OUTPUT | {"fps": "25/1"}
    need(edit, {"contract", "rev", "sources", "sequences", "music", "output"}, options, "edit")
    output, version = edit["output"], contract_fields(run)["workshop_contract"]
    need(output, OUTPUT, (), "output")
    if edit["contract"] != version or any(output[key] != value for key, value in expected.items()):
        raise WorkshopError(f'edit: contract는 "{version}", output은 1920, 1080, '
                            f'"{expected["fps"]}"이어야 합니다.')
    if edit["music"] != []:
        raise WorkshopError(f"edit: v{version}은 음악을 넣지 않습니다. music은 빈 목록이어야 합니다.")


def load_plan(run, data, strict=False, guard=None, plain=False, bare=False, bond_id=None,
              frozen=None, *, pilot=False):
    """편집 파일을 계획으로 바꾼다. guard가 있으면 보호, 방향, 실제 프레임까지 확인한다.

    plain은 감독이 정해지지 않은 Pilot이다. 피부 보정을 쓸 수 없다. bare는 자막 시각을 구하는 cue가
    쓴다. 아직 시각이 맞지 않는 자막과 지명, 만들지 않은 그래픽과 그것을 쓰는 합성을 묶지 않으므로 이
    계획으로는 렌더링하지 않는다. bond_id는 이 판을 맡은 packet의 기록이고, frozen이 있으면 그래픽을
    거기에서만 읽는다.

    계약 1.4에서는 guard 자리에 direct.Direct를 받는다. 허락과 전수 방향 판정을 묻지 않고, 실제로 쓴 원본만
    열어 변경 단서에 묶는다.
    """
    edit, alone = parse_json(data, "edit.json"), bool(guard) and single(run)
    drawn = alone or (bool(guard) and creative(run))
    if guard:
        fixed_output(run, edit, drawn)
    else:
        need(edit, {"rev", "sources", "sequences", "music"}, {"output"}, "edit")
    output = edit.get("output", {})
    need(output, (), {"width", "height", "fps"}, "output")
    width = number(output, "width", 320, 4096, 1920, whole=True)
    height = number(output, "height", 320, 4096, 1080, whole=True)
    fps = ratio(output.get("fps", "30000/1001"), "fps")
    if width % 2 or height % 2 or not 10 <= fps <= 60:
        raise WorkshopError("output: 크기는 짝수, fps는 10~60이어야 합니다.")
    book, entries, paths = load_book(run), {}, {}
    read_source = source_reader(run)
    if not isinstance(edit["sources"], dict):
        raise WorkshopError("sources는 원본 ID와 버전을 묶는 객체여야 합니다.")
    for source_id, version in edit["sources"].items():
        if not isinstance(version, str):
            raise WorkshopError("sources의 버전은 문자열이어야 합니다.")
        entries[source_id] = find(book, source_id, version)
        if not alone:
            paths[source_id] = read_source(entries[source_id], strict)

    def bound(source_id, where):
        if not isinstance(source_id, str) or source_id not in entries:
            raise WorkshopError(f"{where}: sources에 버전을 묶지 않은 원본입니다.")
        if source_id not in paths:
            # 1.4는 쓰지 않은 원본이 바뀌어도 이 편집을 막지 않는다.
            paths[source_id] = read_source(entries[source_id])
        return entries[source_id]

    def unique(raw, where):
        name = raw["id"]
        if (not isinstance(name, str) or not name.strip() or not name.isprintable()
                or name in seen):
            raise WorkshopError(f"{where}: ID가 비었거나 겹치거나 쓸 수 없는 문자가 있습니다.")
        seen.add(name)
        return name

    seen, modern = set(), alone and balanced(run)
    plan = SimpleNamespace(
        run=safe_name(run, "RUN_ID"), rev=edit["rev"], digest=digest(data), fps=fps,
        width=width, height=height, paths=paths, cuts=[], clips=[], captions=[], overlays=[],
        titles=[], places={}, guard=guard, sources=[],
        bindings={} if alone else {key: identity(e) for key, e in entries.items()},
        single=alone, creative=drawn, graphics={}, styles={}, decorations=[], jobs={}, effects=[],
        composed=[], scene=None, fonts={}, balanced=modern, display_fps=fps,
        pilot=modern and pilot, sfx=[], diary=[], reactions=[], accents=[], recovered_segments=[])
    if modern:
        plan.palette = effects.palette(run)
    plan.has_reactions = modern and plan.palette["version"] in (2, 3, 4)
    plan.review_first = modern and edit["contract"] in (REVIEW, SCENE, PREVIEW_FIRST) and review_first(direct_record(run)[1])
    plan.has_story = modern and plan.palette["version"] in (3, 4)
    plan.expressive = modern and plan.palette["version"] == 4
    for raw in listed(edit, "graphics", "edit") if drawn else ():
        add_graphic(plan, raw, unique)
    sequences = listed(edit, "sequences", "edit")
    for sequence in sequences:
        need(sequence, {"id", "cuts"}, {"change"}, "sequence")
        for raw in listed(sequence, "cuts", "sequence"):
            usual = {"transition", "captions", "color", "protection"}
            extra = {"video", "audio", "crop", "fit", "overlays", *(["titles"] if guard else [])}
            if alone:
                usual, extra = set(), extra | usual | {"effects", "rotate_cw", "tilt_deg"}
            if modern:
                extra.add("presence")
            if plan.has_reactions:
                extra.update(("diary", "reactions"))
            if plan.has_story:
                extra.add("accents")
            need(raw, {"id", "source"} | usual, extra, "cut")
            add_cut(plan, raw, unique(raw, "cut"), bound, unique)
    if plan.diary or plan.reactions or plan.accents:
        # Sequence IDs were historically separate. Keep that behavior for existing cut IDs.
        sequence_ids = {s["id"] for s in sequences if isinstance(s["id"], str)}
        for accent in (*plan.diary, *plan.reactions, *plan.accents):
            if accent.id in sequence_ids:
                raise WorkshopError(f"{accent.where}: 시퀀스와 다른 ID를 쓰세요.")
    for raw in listed(edit, "music", "edit"):
        need(raw, {"id", "source", "in_pts", "out_pts", "time_base", "place_ms"},
             {"gain_db", "fade_in_ms", "fade_out_ms", "low_boom"}, "music")
        name = unique(raw, "music")
        body = {k: v for k, v in raw.items() if k not in ("id", "source")}
        plan.clips.append(audio_clip(body, bound(raw["source"], name), name))
    plan.frames = max([c.f1 for c in plan.cuts] +
                      [math.ceil(c.stop * fps) for c in plan.clips], default=0)
    if not plan.frames:
        raise WorkshopError("편집에 컷이 없습니다.")
    scenes = listed(edit, "composites", "edit") if drawn else []
    if modern:
        if plan.pilot and scenes:
            raise WorkshopError("Pilot은 내장 효과와 컷 전환만 쓸 수 있습니다.")
        effects.bind(plan, listed(edit, "sfx", "edit"))
    if scenes and not bare:
        bind_scenes(plan, scenes, unique, bond_id, frozen)
    link_dissolves(plan)
    if any(item.f1 > plan.frames for item in plan.captions + plan.overlays + plan.titles):
        raise WorkshopError("자막이나 오버레이가 편집 끝을 넘습니다.")
    if not scenes or not bare:
        # 합성을 묶지 않은 계획에서는 합성으로만 보이는 컷을 가려진 컷과 구별할 수 없다.
        refuse_hidden_masks(plan)
    if alone:
        plan.sources = [entries[name] for name in paths]
        plan.bindings = {name: identity(entries[name]) for name in paths}
        settle_single(plan)
    elif guard:
        settle(plan, guard, plain)
    if guard:
        if plan.effects:
            composer().align(plan)
        if not bare:
            settle_graphics(plan, bond_id, frozen)
            if plan.expressive:
                place_captions(plan)
            bind_captions(plan)
            if alone:
                space_titles(plan)
                if plan.has_reactions:
                    settle_accents(plan)
                    # Bind the resolved presets and per-frame transforms as well as the edit bytes.
                    plan.visual_key = stable_digest(effects.freeze(plan))
            else:
                bind_titles(plan, guard)
    return plan


def turn_of(plan, cut, pts):
    """그 프레임에 적용할 (회전, 기울기). 1.4에서 컷에 직접 적은 방향이 다른 어떤 방향보다 앞선다."""
    return cut.turn or orientation.turn_at(plan.guard.turns, cut.entry, pts)


def add_graphic(plan, raw, unique):
    """그래픽 정의 하나. 직접 그린 그림은 plan.graphics에, 글자 스타일은 plan.styles에 둔다."""
    engine = raw.get("engine") if isinstance(raw, dict) else None
    if plan.pilot and engine != "type":
        raise WorkshopError("Pilot은 내장 글자 스타일만 쓸 수 있습니다.")
    if engine == "type":
        need(raw, {"id", "engine", "preset", "font", "motion"},
             () if plan.pilot else lettering.LOOK, "graphics")
        if plan.pilot and not isinstance(raw["motion"], str):
            raise WorkshopError("Pilot은 내장 motion만 쓸 수 있습니다.")
    elif engine in DRAWN:
        need(raw, {"id", "engine", "entry", "size", "frames"},
             {"job_id", "materials", "props", "seed"}, "graphics")
    else:
        raise WorkshopError(f"graphics: engine은 type, {', '.join(DRAWN)} 가운데 하나입니다.")
    name = unique(raw, "graphics")
    if safe_name(name, "그래픽 ID") != name:
        raise WorkshopError("graphics: ID는 완성형 한글과 영문, 숫자로 적으세요.")
    if engine == "type":
        plan.styles[name] = type_style(raw, name, plan.balanced, plan.expressive)
    else:
        plan.graphics[name] = raw


def type_style(raw, name, modern=False, expressive=False):
    """프리셋에서 시작해 적은 값만 바꾼 글자 모양. 문구와 시각은 여기에 들어오지 않는다."""
    presets = lettering.PRESETS | lettering.DIRECTION_STYLES if expressive else lettering.PRESETS
    if not isinstance(raw["preset"], str) or raw["preset"] not in presets:
        raise WorkshopError(f"{name}: preset은 {', '.join(presets)} 중에서 고르세요.")
    look = dict(presets[raw["preset"]])
    look |= {key: number(raw, key, *lettering.LIMITS[key]) for key in lettering.LIMITS if key in raw}
    look |= {key: raw[key] for key in ("bold", "color", "align") if key in raw}
    if type(look["bold"]) is not bool:
        raise WorkshopError(f"{name}: bold는 true나 false입니다.")
    if not isinstance(look["color"], str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", look["color"]):
        raise WorkshopError(f"{name}: color는 \"#FFFFFF\" 같은 값이어야 합니다.")
    if look.get("align", "center") not in tuple(lettering.ALIGNS):
        raise WorkshopError(f"{name}: align은 {', '.join(lettering.ALIGNS)} 가운데 하나입니다.")
    family, content = lettering.font(raw["font"])
    return SimpleNamespace(id=name, font=family, font_sha256=content, look=look,
                           keys=motion_keys(raw["motion"], name, modern))


def motion_keys(raw, name, modern=False):
    """글자의 움직임. 이름을 고르거나 첫 프레임부터의 키프레임을 직접 적는다."""
    motions = lettering.KINETIC if modern else lettering.MOTIONS
    if isinstance(raw, str) and raw in motions:
        return motions[raw]
    if not isinstance(raw, list) or not raw:
        raise WorkshopError(f"{name}: motion은 {', '.join(motions)} 중 하나이거나 "
                            "키프레임 목록이어야 합니다.")
    keys, drift = [], lettering.DRIFT
    for item in raw:
        need(item, {"at_ms"}, {"dx", "dy", "opacity", "scale", "ease"}, "motion")
        at, ease = number(item, "at_ms", 0, 10000, whole=True), item.get("ease", "smooth")
        if ease not in EASES or (keys and at <= keys[-1][0]):
            raise WorkshopError(f"{name}: motion의 시각은 차례로 커지고 ease는 {', '.join(EASES)} "
                                "가운데 하나여야 합니다.")
        keys.append((at, number(item, "dx", -drift, drift, 0), number(item, "dy", -drift, drift, 0),
                     number(item, "opacity", lettering.READABLE, 1, 1),
                     number(item, "scale", *lettering.SCALE, 1), ease))
    return tuple(keys)


def style_of(plan, raw, where):
    """style_ref가 없으면 기본 ASS로 그린다. 적었는데 쓸 수 없으면 문구를 빼지 않고 조립을 멈춘다."""
    if "style_ref" not in raw:
        return None
    name = raw["style_ref"]
    if not isinstance(name, str) or name not in plan.styles:
        raise WorkshopError(f"{where}: style_ref는 graphics에 적은 type 스타일이어야 합니다. 직접 그린 "
                            "그림은 자막이나 지명을 대신하지 않습니다.")
    return plan.styles[name]


def add_decoration(plan, raw, cut, where):
    """직접 그린 그림의 배치. 양 끝을 올림한 프레임에 놓고, 작업은 settle_graphics에서 묶는다."""
    need(raw, {"graphic", "in_ms", "out_ms", "x", "y", "w"}, (), where)
    name, (begin, end) = raw["graphic"], window(raw, where)
    if not isinstance(name, str) or name not in plan.graphics:
        raise WorkshopError(f"{where}: graphic은 graphics에 적은 그림의 ID여야 합니다. 글자 스타일은 "
                            "style_ref로 씁니다.")
    first, last = math.ceil(begin * plan.fps), math.ceil(end * plan.fps)
    if not cut or not cut.f0 <= first < last <= cut.f1:
        raise WorkshopError(f"{where}: 그래픽은 이 컷의 화면이 있는 구간 안에만 놓습니다.")
    plan.decorations.append(SimpleNamespace(
        cut=where, graphic=name, job=None, f0=first, f1=last, x=number(raw, "x", 0, 1),
        y=number(raw, "y", 0, 1), w=number(raw, "w", 0.01, 1)))


def bind_job(plan, name, bond_id, frozen):
    """직접 그린 그림 하나를 이 판에서 만든 작업에 묶는다."""
    if name in plan.jobs:
        return
    raw = plan.graphics[name]
    if not isinstance(raw.get("job_id"), str) or not raw["job_id"]:
        raise WorkshopError(f"{name}: job_id가 없습니다. gfx로 만든 뒤 받은 번호를 적으세요.")
    job = gfx.resolve(plan.run, plan.rev, raw, bond_id, frozen)
    if [job["id"], job["frames"], list(job["size"])] != [raw["job_id"], raw["frames"], raw["size"]]:
        raise WorkshopError(f"{name}: 작업의 번호, 길이, 크기가 편집과 다릅니다. gfx로 다시 만드세요.")
    plan.jobs[name] = job


def composer():
    """장면 합성. compose가 편집과 렌더를 읽으므로 쓸 때 불러온다."""
    from . import compose
    return compose


def bind_scenes(plan, rows, unique, bond_id, frozen):
    """합성의 뜻은 compose가 읽는다. 여기서는 합성이 쓰는 그림을 먼저 묶고, 동결해 견줄 결정을 남긴다."""
    for raw in rows:
        if not isinstance(raw, dict) or "id" not in raw:
            raise WorkshopError("composites: 항목마다 id가 있는 객체여야 합니다.")
        unique(raw, "composites")
        if "graphic" in raw:
            if not isinstance(raw["graphic"], str) or raw["graphic"] not in plan.graphics:
                raise WorkshopError("composites: graphic은 graphics에 적은 그림의 ID여야 합니다.")
            bind_job(plan, raw["graphic"], bond_id, frozen)
    composer().bind(plan, rows)
    # compose가 함께 둔 로컬 경로 같은 값은 결정이 아니므로 비운다.
    plan.composed = json.loads(json.dumps(plan.effects, default=lambda _: None))


def acting(plan, low, high):
    """[low, high)에 걸친 합성. 렌더 조각은 합성의 처음과 끝에서 나뉘므로 조각 전체에 걸친다."""
    return [effect for effect in plan.effects if effect["f0"] < high and effect["f1"] > low]


def scene_edges(plan):
    """합성 때문에 보이는 층이 바뀔 수 있는 프레임."""
    return set(composer().edges(plan)) if plan.effects else set()


def shown_art(plan, low, high):
    """[low, high)의 화면에 쓴 직접 그린 그림의 ID. 합성에만 쓴 그림도 센다."""
    placed = {item.graphic for item in plan.decorations if item.f0 < high and item.f1 > low}
    acts = acting(plan, low, high)
    return placed | {effect["graphic"] for effect in acts if effect.get("graphic")}


def settle_graphics(plan, bond_id, frozen):
    """배치한 그림을 이 판에서 만든 작업에 묶는다. 배치하지 않은 정의는 아직 만들지 않아도 된다."""
    cuts = {cut.id: cut for cut in plan.cuts}
    for item in plan.decorations:
        bind_job(plan, item.graphic, bond_id, frozen)
        item.job = plan.jobs[item.graphic]
        # 한 장짜리 정지 그림만 놓은 길이만큼 유지한다.
        if item.job["frames"] not in (1, item.f1 - item.f0):
            raise WorkshopError(f"{item.cut}: {item.graphic}은 {item.job['frames']}프레임인데 "
                                f"{item.f1 - item.f0}프레임 구간에 놓았습니다. 길이를 맞추세요.")
        if not shown_throughout(plan, cuts[item.cut], item.f0, item.f1):
            raise WorkshopError(f"{item.cut}: {item.graphic}을 놓은 구간의 일부에서 이 컷이 보이지 "
                                "않습니다. 보이는 구간으로 줄이세요.")


def cut_turn(raw, entry, where):
    """1.4에서 컷에 직접 적은 (회전, 기울기). 적지 않았으면 None이고 파일에 적힌 방향을 쓴다."""
    if "rotate_cw" not in raw and "tilt_deg" not in raw:
        return None
    rotate = raw.get("rotate_cw", entry["video"]["rotation"])
    if type(rotate) is not int or rotate not in orientation.TURNS:
        raise WorkshopError(f"{where}: rotate_cw는 0, 90, 180, 270 가운데 하나입니다.")
    return rotate, number(raw, "tilt_deg", -orientation.MAX_TILT, orientation.MAX_TILT, 0)


def unit_box(value, where):
    if (not isinstance(value, list) or len(value) != 4
            or any(type(part) not in (int, float) for part in value)
            or not (0 <= value[0] < value[0] + value[2] <= 1.000001
                    and 0 <= value[1] < value[1] + value[3] <= 1.000001)):
        raise WorkshopError(f"{where}: box는 바로 세운 화면 안의 [x, y, 폭, 높이] 비율이어야 합니다.")
    return value


def read_blurs(raw, cut, fps, where):
    """컷의 얼굴 가림. 시각은 속도까지 적용한 컷의 첫 표시 프레임을 0ms로 세고 끝을 뺀다.

    좌표는 회전한 뒤, 기울기와 크롭과 확대를 적용하기 전 화면의 비율이다. box는 구간의 첫 화면에서 따라갈
    얼굴을 고르는 상자이고, keys는 추적하지 않고 직접 적은 자리다. 실제 자리는 blur가 정한다.
    """
    rows, found = listed(raw, "effects", where), []
    if rows and not cut:
        raise WorkshopError(f"{where}: effects는 화면이 있는 컷에만 씁니다.")
    for item in rows:
        need(item, {"type", "target", "start_ms", "end_ms"}, {"box", "keys"}, f"{where}: effects")
        if item["type"] != FACE_BLUR:
            raise WorkshopError(f"{where}: effects의 type은 {FACE_BLUR}입니다.")
        target, count = item["target"], cut.f1 - cut.f0
        if (not isinstance(target, str) or not target.strip() or not target.isprintable()
                or len(target) > 64):
            raise WorkshopError(f"{where}: effects의 target에는 가릴 사람을 가리키는 짧은 이름을 적으세요.")
        start, end = (number(item, key, 0, 10**9, whole=True) for key in ("start_ms", "end_ms"))
        first = math.ceil(Fraction(start, 1000) * fps)
        last = min(count, math.ceil(Fraction(end, 1000) * fps))
        if end > math.ceil(count * 1000 / fps) or first >= last:
            raise WorkshopError(f"{where}: {target}의 가림 구간이 비었거나 컷의 길이를 넘습니다. 시각은 컷의 "
                                "첫 화면부터 셉니다.")
        if "box" in item and "keys" in item:
            raise WorkshopError(f"{where}: effects에는 box와 keys 가운데 하나만 적으세요.")
        keys = blur_keys(item["keys"], start, (last - 1) * 1000 / fps, where) if "keys" in item else []
        box = unit_box(item["box"], where) if "box" in item else None
        if not keys and not box and target not in PLACED_PEOPLE:
            raise WorkshopError(f"{where}: {target}이 누구인지 정할 수 없습니다. 화면에서 분명하지 않으면 "
                                "사용자에게 위치나 옷차림을 한 번만 묻고, 그 얼굴을 담은 box를 적거나 target을 "
                                f"{', '.join(PLACED_PEOPLE)} 가운데 하나로 적으세요.")
        found.append(SimpleNamespace(target=target, f0=cut.f0 + first, f1=cut.f0 + last, box=box,
                                     keys=keys, spots=None))
    return found


def blur_keys(rows, start, final, where):
    """직접 적은 자리. 점 하나는 구간 내내 두고, 여럿이면 구간의 첫 화면과 마지막 화면까지 덮어야 한다."""
    if not isinstance(rows, list) or not rows:
        raise WorkshopError(f"{where}: effects의 keys는 비어 있지 않은 목록이어야 합니다.")
    keys = []
    for row in rows:
        need(row, {"at_ms", "box"}, (), f"{where}: effects의 keys")
        at = number(row, "at_ms", 0, 10**9, whole=True)
        if keys and at <= keys[-1][0]:
            raise WorkshopError(f"{where}: effects의 keys는 시각이 차례로 커져야 합니다.")
        keys.append((at, unit_box(row["box"], where)))
    if len(keys) > 1 and (keys[0][0] > start or keys[-1][0] < math.floor(final)):
        raise WorkshopError(f"{where}: effects의 keys가 가림 구간의 처음이나 끝을 덮지 않습니다.")
    return keys


def add_cut(plan, raw, where, bound, unique):
    fps, entry = plan.fps, bound(raw["source"], where)
    if raw.get("transition", "cut") not in ("cut", "dissolve"):
        raise WorkshopError(f"{where}: transition은 cut 또는 dissolve입니다.")
    video, audio, cut, clip = raw.get("video"), raw.get("audio"), None, None
    if not video and not audio:
        raise WorkshopError(f"{where}: video나 audio가 필요합니다.")
    if video:
        options = {"fade_in_ms", "fade_out_ms"}
        speed, cadence = Fraction(1), int(fps) if plan.balanced else 30
        options |= {"zoom"} if plan.guard else set()
        if plan.expressive:
            options.update(("camera", "retime"))
            if "camera" in video and "zoom" in video:
                raise WorkshopError(f"{where}: camera와 zoom 중 하나만 쓰세요.")
        # 피부 보정은 사용자가 허락한 사람 번호를 쓰는 앞선 계약에만 있다.
        options |= {"skin"} if plan.guard and not plan.single else set()
        if entry["kind"] == "still":
            need(video, {"duration_ms", "place_ms"}, options, where)
            begin, end = Fraction(0), millis(video, "duration_ms")
        else:
            options |= {"speed", "cadence"} if plan.guard else set()
            need(video, {"in_pts", "out_pts", "time_base", "place_ms"}, options, where)
            begin, end = source_range(video, entry["video"], where)
            speeds = SPEEDS | {"5/12": Fraction(5, 12)} if plan.balanced else SPEEDS
            speed = speeds.get(str(video.get("speed", "1/1")))
            cadence = video.get("cadence", cadence)
            if plan.balanced:
                if speed is None or type(cadence) is not int or cadence != 25:
                    raise WorkshopError(f"{where}: v8은 speed 1/1, 1/2, 5/12와 cadence 25를 씁니다.")
                if speed != 1 and audio:
                    raise WorkshopError(f"{where}: 느린 화면은 동기 소리가 없는 삽입 컷에서만 씁니다.")
            elif speed is None or type(cadence) is not int or cadence not in CADENCES:
                raise WorkshopError(f"{where}: speed는 \"1/1\"이나 \"1/2\", cadence는 24, 25, "
                                    "30입니다.")
        start = millis(video, "place_ms")
        stop = start + (end - begin) / speed
        first, last = to_frames(start, stop, fps, where)
        crop = raw.get("crop")
        if crop is not None:
            need(crop, {"x", "y", "w", "h"}, (), "crop")
        if raw.get("fit", "contain") not in ("contain", "cover"):
            raise WorkshopError(f"{where}: fit은 contain 또는 cover입니다.")
        cut = SimpleNamespace(
            id=where, entry=entry, begin=begin, end=end, place=start, stop=stop,
            speed=speed, cadence=cadence, pts=(video.get("in_pts"), video.get("out_pts")),
            zoom=zoom_keys(effects.camera_keys(video["camera"], (last - first) * 40, where)
                           if "camera" in video else video.get("zoom"), (last - first) * 1000 / fps, where),
            skin=skin_choice(video.get("skin"), where),
            order=len(plan.cuts), f0=first, f1=last, grade=grade(raw.get("color", "none")),
            crop=rectangle(crop) if crop else None, fit=raw.get("fit", "contain"), masks=[],
            fade_in=nearest(millis(video, "fade_in_ms", 0) * fps),
            fade_out=nearest(millis(video, "fade_out_ms", 0) * fps),
            dissolve=raw.get("transition") == "dissolve", under=None,
            turn=cut_turn(raw, entry, where) if plan.single else None, blurs=[])
        if "retime" in video:
            if audio or speed != 1 or entry["kind"] == "still":
                raise WorkshopError(f"{where}: retime은 동기 소리 없는 1배속 동영상 삽입 컷만 가능합니다.")
            cut.clock_map = retime_frames(video["retime"], last - first)
            cut.retime = video["retime"]
        plan.cuts.append(cut)
    if plan.single:
        if not cut and ("rotate_cw" in raw or "tilt_deg" in raw):
            raise WorkshopError(f"{where}: rotate_cw와 tilt_deg는 화면이 있는 컷에만 씁니다.")
        if plan.balanced:
            from . import face_tracks
            if cut:
                cut.presence = listed(raw, "presence", where)
            elif "presence" in raw:
                raise WorkshopError(f"{where}: presence는 화면이 있는 컷에만 씁니다.")
            blurs = face_tracks.read_blurs(raw, cut, fps, where)
        else:
            blurs = read_blurs(raw, cut, fps, where)
        if cut:
            cut.blurs = blurs
    if audio:
        clip = audio_clip(audio, entry, where)
        plan.clips.append(clip)
    for guard in listed(raw, "protection", where):
        add_guard(guard, cut, clip, fps, where)
    if plan.has_reactions:
        for field in ("diary", "reactions"):
            if field in raw and not cut:
                raise WorkshopError(f"{where}: {field}는 주 영상 컷에만 씁니다.")
            for row in listed(raw, field, where):
                read_accent(plan, cut, field, row, unique)
    if plan.has_story and "accents" in raw:
        if not cut:
            raise WorkshopError(f"{where}: accents는 주 영상 컷에만 씁니다.")
        for row in listed(raw, "accents", where):
            read_caption_accent(plan, cut, row, unique)
    named = {"id", "style_ref"} if plan.creative else set()
    for caption in listed(raw, "captions", where):
        spoken = {"audio_cut_id", "speech_in_ms", "speech_out_ms"} if plan.guard else set()
        options = {"position"} | named
        if plan.balanced:
            options |= {"emphasis", "motion"}
        if plan.expressive:
            options.update(("phrases", "avoid"))
        need(caption, {"text", "in_ms", "out_ms"} | spoken, options, where)
        first, last = to_frames(*window(caption, where), fps, where)
        if not isinstance(caption["text"], str) or not caption["text"].strip():
            raise WorkshopError(f"{where}: 자막 글이 비었습니다.")
        if "avoid" in caption:
            boxes = listed(caption, "avoid", where)
            if "position" in caption or not 1 <= len(boxes) <= 16:
                raise WorkshopError(f"{where}: avoid는 고정 position 없이 화면 영역 1~16개를 씁니다.")
            for box in boxes:
                need(box, {"x", "y", "w", "h"}, (), where)
        if caption.get("position", "bottom") not in ("bottom", "top"):
            raise WorkshopError(f"{where}: position은 bottom 또는 top입니다.")
        plan.captions.append(SimpleNamespace(
            text=unicodedata.normalize("NFC", caption["text"]), f0=first, f1=last, cut=where,
            top=caption.get("position") == "top", audio=caption.get("audio_cut_id"),
            speech=[caption.get("speech_in_ms"), caption.get("speech_out_ms")],
            id=unique(caption, where) if "id" in caption else None,
            style=style_of(plan, caption, where)))
        if plan.balanced:
            lettering.bind(plan.captions[-1], caption, where, fps, speech=plan.has_reactions)
            if "avoid" in caption:
                plan.captions[-1].avoid = [rectangle(box) for box in boxes]
            if "phrases" in caption:
                if "id" not in caption:
                    raise WorkshopError(f"{where}: 구절 동작을 인계할 자막 id가 필요합니다.")
                lettering.bind_phrases(plan.captions[-1], caption["phrases"], where)
    # 1.4의 타이틀은 보일 글을 편집에 바로 적는다. 앞선 계약은 확인한 place_id만 받는다.
    source = "text" if plan.single else "place_id"
    for title in listed(raw, "titles", where):
        pin = plan.has_story and isinstance(title, dict) and title.get("pin") is True
        required = {source, "in_ms", "out_ms"} | ({"id", "visit_id"} if pin else set())
        options = named | ({"pin"} if plan.balanced else set()) | ({"address"} if pin else set())
        need(title, required, options, where)
        first, last = to_frames(*window(title, where), fps, where)
        plan.titles.append(SimpleNamespace(
            place=title.get("place_id"), text=title_text(title, where) if plan.single else "",
            f0=first, f1=last,
            id=unique(title, where) if "id" in title else None, style=style_of(plan, title, where)))
        if plan.balanced:
            lettering.bind(plan.titles[-1], title, where, fps, title=True)
        if plan.has_story:
            item = plan.titles[-1]
            item.cut = where
            if pin:
                if not cut or not cut.f0 <= first < cut.f1:
                    raise WorkshopError(f"{where}: 핀이 처음 보이는 주 영상 컷에 적으세요.")
                item.visit_id = title["visit_id"]
                if not isinstance(item.visit_id, str) or safe_name(item.visit_id, "visit_id") != item.visit_id:
                    raise WorkshopError(f"{where}: 방문 ID를 확인하세요.")
                item.text = single_line(title["text"], where)
                item.address = single_line(title["address"], where) if "address" in title else None
                if item.address and last - first < 75:
                    raise WorkshopError(f"{where}: 주소를 읽을 수 있게 3초 이상 표시하세요.")
                item.layout = lettering.pin_layout(item, (plan.width, plan.height))
    for index, overlay in enumerate(listed(raw, "overlays", where), 1):
        if plan.pilot:
            raise WorkshopError(f"{where}: Pilot은 외부 오버레이 대신 허용된 컷과 내장 효과만 씁니다.")
        if plan.creative and isinstance(overlay, dict) and "graphic" in overlay:
            add_decoration(plan, overlay, cut, where)
            continue
        need(overlay, {"source", "in_ms", "out_ms", "x", "y", "w"},
             {"effects", "presence"} if plan.balanced else (), where)
        first, last = to_frames(*window(overlay, where), fps, where)
        asset = bound(overlay["source"], where)
        if plan.single:
            if not asset["video"] or not asset["video"]["alpha"]:
                raise WorkshopError(f"{where}: 오버레이는 투명한 PNG나 알파 MOV만 됩니다.")
        elif not overlay_ready(plan.run, asset):
            raise WorkshopError(f"{where}: 오버레이는 이 Run의 assets에 등록한 "
                                "알파 PNG나 알파 MOV만 됩니다.")
        plan.overlays.append(SimpleNamespace(
            cut=where, entry=asset, f0=first, f1=last, x=number(overlay, "x", 0, 1),
            y=number(overlay, "y", 0, 1), w=number(overlay, "w", 0.01, 1)))
        if plan.balanced:
            item = plan.overlays[-1]
            item.id = unique({"id": f"{where}-overlay-{index}"}, "overlay")
            item.turn, item.zoom, item.crop, item.fit = None, [], None, "cover"
            item.presence = listed(overlay, "presence", item.id)
            item.blurs = face_tracks.read_blurs(overlay, item, fps, item.id)


def single_line(value, where):
    if not isinstance(value, str) or not value.isprintable() or not value.strip():
        raise WorkshopError(f"{where}: 제어 문자나 개행 없이 한 줄로 적으세요.")
    return " ".join(unicodedata.normalize("NFC", value).split())


def read_caption_accent(plan, cut, row, unique):
    need(row, {"id", "text", "in_ms", "out_ms", "center", "motion"}, {"role"} if plan.review_first else (), cut.id)
    key = unique(row, "accents")
    first, last = to_frames(*window(row, key), plan.fps, key)
    where = f"{cut.id} accents {key} [{row['in_ms']}, {row['out_ms']}) ms"
    text = single_line(row["text"], where)
    role = row.get("role", "accent")
    if role not in ("accent", "creative", "thought"):
        raise WorkshopError(f"{where}: role은 accent, creative 또는 thought입니다.")
    if role != "accent":
        text = f"(상상 속마음) {text}" if role == "thought" else f"({text})"
        if len(text) > 28:
            raise WorkshopError(f"{where}: 표식 포함 28자 이내로 줄이세요.")
    elif len(text) > 8:
        raise WorkshopError(f"{where}: 의성어는 1~8자로 적고 연출 메모는 story.md에 둡니다.")
    low, high = (16, 30) if role == "accent" else (25, 100)
    if (row["in_ms"] % 40 or row["out_ms"] % 40 or not cut.f0 <= first < last <= cut.f1
            or not low <= last - first <= high):
        raise WorkshopError(f"{where}: 이 컷 안에서 40 ms 경계에 맞춘 {low}~{high}프레임이 필요합니다.")
    center, motion = row["center"], row["motion"]
    if (not isinstance(center, list) or len(center) != 2
            or any(type(v) not in (int, float) or not 0 <= v <= 1 for v in center)
            or not isinstance(motion, str) or motion not in lettering.ACCENT_MOTIONS):
        raise WorkshopError(f"{where}: center는 두 개의 0~1 좌표, motion은 snap 또는 rebound입니다.")
    item = SimpleNamespace(id=key, cut=cut.id, text=text, f0=first, f1=last, where=where,
                           center=center, motion_name=motion, motion=lettering.ACCENT_MOTIONS[motion],
                           style=None)
    item.role = role
    item.poses = lettering.accent_phases(item, plan.width, plan.height)
    plan.accents.append(item)


def read_accent(plan, cut, field, row, unique):
    """독백과 반응의 편집 시각은 컷 상대 시각이 아니다. 표시할 수 없는 요청은 잘라 쓰지 않는다."""
    if not isinstance(row, dict):
        raise WorkshopError(f"{cut.id}: {field} 항목은 객체여야 합니다.")
    name = row.get("id")
    label = name if isinstance(name, str) and name.isprintable() else "?"
    times = [row.get(k) if type(row.get(k)) is int else "?" for k in ("in_ms", "out_ms")]
    where = f"{cut.id} {field} {label} [{times[0]}, {times[1]}) ms"
    try:
        required = {"id", "in_ms", "out_ms"}
        if "note" in row:
            raise WorkshopError("연출 메모는 story.md에 적으세요.")
        if field == "diary":
            need(row, required | {"text"}, {"motion"}, field)
        else:
            kind = row.get("kind")
            if not isinstance(kind, str) or kind not in reactions.KINDS:
                raise WorkshopError("kind는 shake, impact, arrow, ring 중 하나입니다.")
            minimum, maximum, geometry = reactions.KINDS[kind]
            need(row, required | {"kind", *geometry}, {"strength"}, field)
        unique(row, field)
        begin, end = window(row, field)
        if any(t % 40 for t in times):
            raise WorkshopError("표시 시각을 40 ms 경계에 맞추세요.")
        first, last = to_frames(begin, end, plan.fps, field)
        if not cut.f0 <= first < last <= cut.f1:
            raise WorkshopError("표시 구간이 이 영상 컷을 벗어납니다.")
        item = SimpleNamespace(id=name, cut=cut.id, f0=first, f1=last, where=where)
        if field == "diary":
            bind_diary(item, row, plan.fps)
            plan.diary.append(item)
            return
        item.kind, item.strength = kind, row.get("strength", "bold")
        if not isinstance(item.strength, str) or item.strength not in reactions.STRENGTHS:
            raise WorkshopError("strength는 bold 또는 light입니다.")
        count = last - first
        if not minimum <= count <= maximum:
            raise WorkshopError(f"{kind}는 {minimum}~{maximum}프레임 안에 배치하세요.")
        if kind == "shake":
            item.poses = [reactions.displacement(i, count, item.strength) for i in range(count)]
        else:
            item.poses = list(reactions.drawings(row, kind, item.strength, first, last))
        plan.reactions.append(item)
    except WorkshopError as error:
        raise WorkshopError(f"{where}: {error}") from None


def bind_diary(item, row, fps):
    text, motion = row["text"], row.get("motion", "soft")
    if not isinstance(text, str) or motion not in ("none", "soft"):
        raise WorkshopError("독백에는 text와 soft 또는 none을 씁니다.")
    lines = [line.strip() for line in unicodedata.normalize("NFC", text).split("\n")]
    if len(lines) > 2 or any(not s or not s.isprintable() for s in lines):
        raise WorkshopError("독백은 빈 줄 없이 한두 줄로 적으세요.")
    text = "\n".join(lines)
    if text[0] in "(（" and text[-1] in ")）":
        depth = 0
        for char in text[:-1]:
            depth += (char in "(（") - (char in ")）")
            if depth == 0:
                break
        if depth == 1:
            raise WorkshopError("독백의 바깥 괄호는 자동으로 붙습니다. 본문만 적으세요.")
    item.text, item.top, item.style = f"( {text} )", False, None
    if len(item.text) > 80:
        raise WorkshopError("독백은 괄호와 공백을 포함해 80자까지입니다.")
    lettering.bind(item, {"motion": motion}, "diary", fps, diary=True)


def mask_edges(mask, width, height):
    """Use the same outward rounding for the topmost protection and its visible intervals."""
    x, y, w, h = mask[:4]
    return (2 * math.floor(x * width / 2), 2 * math.floor(y * height / 2),
            2 * math.ceil((x + w) * width / 2), 2 * math.ceil((y + h) * height / 2))


def covered_screen(masks, width, height):
    """A set of adjacent or overlapping masks can hide the whole frame together."""
    boxes = [mask_edges(m, width, height) for m in masks]
    edges = sorted({0, width, *(x for box in boxes for x in (box[0], box[2]) if 0 < x < width)})
    for left, right in itertools.pairwise(edges):
        bands = [(y, bottom) for x, y, end, bottom in boxes if x <= left and right <= end]
        if subtract([(0, height)], bands):
            return False
    return True


def covered_ranges(plan):
    # refuse_hidden_masks already requires each mask's cut to remain visible over its span.
    masks = [m for cut in plan.cuts for m in cut.masks]
    edges = sorted({edge for mask in masks for edge in mask[-2:]})
    hidden = []
    for a, b in itertools.pairwise(edges):
        active = [m for m in masks if m[-2] <= a and b <= m[-1]]
        # Do not credit a subpixel gap that closes when scaled to an allowed preview size.
        if active and any(covered_screen(active, h * 16 // 9, h) for h in (1080, 720, 540, 360)):
            hidden.append((a, b))
    return hidden


def obscured_type(plan, item):
    """Exclude contact with a topmost protection box at any permitted output size."""
    hidden = []
    for cut in plan.cuts:
        for mask in cut.masks:
            start, end = mask[-2:]
            if end <= item.f0 or item.f1 <= start:
                continue
            for height in (1080, 720, 540, 360):
                width = height * 16 // 9
                left, top, right, bottom = mask_edges(mask, width, height)
                for a, b, (x0, y0, x1, y1) in item.ink:
                    if (a < end and start < b
                            and x0 * width < right * plan.width and left * plan.width < x1 * width
                            and y0 * height < bottom * plan.height and top * plan.height < y1 * height):
                        hidden.append([max(a, start), min(b, end)])
    return hidden


def settle_accents(plan):
    """모든 컷, 발화, 겹친 층과 화면 구도가 확정된 뒤 충돌을 확인한다."""
    cuts = {cut.id: cut for cut in plan.cuts}
    diary_ids = {d.id for d in plan.diary}
    if plan.diary:
        # Other captions may overlap each other. Keep the latest end across both positions.
        latest, diary = None, None
        for item in sorted([*plan.captions, *plan.titles, *plan.diary, *plan.accents], key=lambda c: c.f0):
            if diary and diary.f1 > item.f0:
                other = item.id or getattr(item, "cut", "titles")
                raise WorkshopError(f"{diary.where}: {other} 글자와 겹칩니다.")
            if item.id in diary_ids:
                if latest and latest.f1 > item.f0:
                    other = latest.id or getattr(latest, "cut", "titles")
                    raise WorkshopError(f"{item.where}: {other} 글자와 겹칩니다.")
                if not shown_throughout(plan, cuts[item.cut], item.f0, item.f1):
                    raise WorkshopError(f"{item.where}: 화면에 보이는 컷에 독백을 놓으세요.")
                diary = item
            if latest is None or latest.f1 < item.f1:
                latest = item
    active = []
    for item in sorted(plan.reactions, key=lambda r: r.f0):
        cut = cuts[item.cut]
        active = [other for other in active if other.f1 > item.f0]
        for other in active:
            if {item.kind, other.kind} != {"shake", "impact"}:
                raise WorkshopError(f"{item.where}: {other.id}와 겹칩니다. shake와 impact만 겹칠 수 있습니다.")
        active.append(item)
        if acting(plan, item.f0, item.f1):
            raise WorkshopError(f"{item.where}: 장면 합성과 시간을 나누세요.")
        for n in range(item.f0, item.f1):
            layers = visible(plan, n)
            if len(layers) != 1 or layers[0] is not cut:
                raise WorkshopError(f"{item.where}: {n * 40} ms에 이 컷만 보이는 구간이 필요합니다.")
        if item.kind == "shake":
            bind_shake(plan, cut, item)
    hidden = covered_ranges(plan)
    if plan.has_story:
        for item in [*plan.captions, *plan.titles]:
            blocked = obscured_type(plan, item) if item.pin else hidden
            item.shown = subtract([[item.f0, item.f1]], blocked)
            if item.pin:
                if not any(c is cuts[item.cut] for c in visible(plan, item.f0)):
                    raise WorkshopError(f"{item.id}: 핀의 첫 프레임에 도착 컷이 보여야 합니다.")
                if (not item.shown or item.shown[0][0] != item.f0
                        or not any(b - a >= (75 if item.address else 20) for a, b in item.shown)):
                    raise WorkshopError(f"{item.id}: 보호막과 시간을 나눠 지명을 읽을 시간을 확보하세요.")
        previous = None
        for item in sorted(plan.accents, key=lambda c: c.f0):
            if previous and previous.f1 > item.f0 or acting(plan, item.f0, item.f1):
                raise WorkshopError(f"{item.where}: 다른 의성어나 합성과 시간을 나누세요.")
            if any([c.id for c in visible(plan, n)] != [item.cut] for n in range(item.f0, item.f1)):
                raise WorkshopError(f"{item.where}: 이 영상 하나만 보이는 구간으로 옮기세요.")
            settled = item.f0 + item.motion[-1][0] // 40
            blocked = obscured_type(plan, item)
            item.shown = subtract([[item.f0, item.f1]], blocked)
            item.moving = subtract([[item.f0, settled]], blocked)
            item.read = subtract([[settled, item.f1]], blocked)
            if not item.moving or not any(b - a >= 10 for a, b in item.read):
                raise WorkshopError(f"{item.where}: 움직임과 연속 400 ms의 읽기 시간이 필요합니다.")
            previous = item
    for caption in plan.captions:
        # Use the same rounded poses as the renderer, excluding the settled reading hold.
        caption.moving = []
        if hasattr(caption, "phrases"):
            caption.moving = subtract([[caption.f0 + at // 40,
                                        caption.f0 + (at + lettering.PHRASES[name][-1][0]) // 40]
                                       for _, at, name in caption.phrases], hidden)
            if (any(a < caption.settled and caption.f0 < b for a, b in hidden)
                    or not any(b - max(a, caption.settled) >= 10 for a, b in caption.shown)):
                raise WorkshopError(f"{caption.cut}: 가림 밖에서 구절 동작과 400ms 읽기를 확보하세요.")
        elif caption.motion:
            end = min(caption.f1, caption.f0 + math.ceil(caption.motion[-1][0] / 40) + 1)
            poses = lettering.phases(caption.style, "top" if caption.top else "bottom",
                                     caption.f0, end, plan.fps, plan.width, plan.height,
                                     motion=caption.motion)
            caption.moving = subtract([(n - 1, n) for _, n, _ in poses[:-1]], hidden)
    for item in (*plan.diary, *plan.reactions):
        # The endpoints of a shake deliberately have no displacement or extra zoom.
        trim = 1 if getattr(item, "kind", None) == "shake" else 0
        item.shown = subtract([(item.f0 + trim, item.f1 - trim)], hidden)
        if not item.shown:
            raise WorkshopError(f"{item.where}: 보호막에 모두 가려집니다. 표시 시간을 옮기세요.")
        if hidden and item.id in diary_ids:
            settled = item.f0 + (item.motion[-1][0] // 40 if item.motion else 0)
            if not any(b - max(a, settled) >= 10 for a, b in item.shown):
                raise WorkshopError(f"{item.where}: 보호막 밖에서 독백을 읽을 400 ms가 필요합니다.")


def bind_shake(plan, cut, item):
    if (any(a < item.f1 and item.f0 < b for *_, a, b in cut.masks)
            or any(o.f0 < item.f1 and item.f0 < o.f1 for o in (*plan.overlays, *plan.decorations))):
        raise WorkshopError(f"{item.where}: 고정 보호막이나 오버레이와 흔들림의 시간을 나누세요.")
    tracks = plan.guard.tracks(cut.entry)
    if not hasattr(cut, "shake"):
        cut.shake = {}
    for n, transform in enumerate(item.poses, item.f0):
        pts = None if tracks.still else tracks.pts[cut.picks[n - cut.f0]]
        rotate, tilt = turn_of(plan, cut, pts)
        size = orientation.upright(cut.entry["video"], rotate)
        base = zoom_at(cut.zoom, (n - cut.f0) * 40)
        x, y, w, h = orientation.layout(size, tilt, cut.crop, cut.fit, (1920, 1080), base)["place"]
        if x > 0 or y > 0 or x + w < 1919.999 or y + h < 1079.999:
            raise WorkshopError(f"{item.where}: {n * 40} ms의 여백 때문에 흔들 수 없습니다. 구도를 조정하세요.")
        cut.shake[n] = transform


def framing(cut, frame, fps):
    """같은 편집 프레임에서 원래 확대 창 안을 움직인다. 글자와 가림 판정에는 별도 시계를 두지 않는다."""
    zoom = zoom_at(cut.zoom, Fraction(frame - cut.f0) * 1000 / fps)
    shake = getattr(cut, "shake", None)
    if not shake or frame not in shake:
        return zoom
    gain, dx, dy = shake[frame]
    if gain == 1:
        return zoom
    scale, cx, cy = zoom or (1, 0.5, 0.5)
    return scale * gain, cx + dx / scale, cy + dy / scale


def zoom_keys(raw, length, where):
    """확대의 키프레임. 시각은 컷의 출력 시작부터, 중심은 기본 구도의 비율로 센다."""
    if raw is None:
        return []
    if not isinstance(raw, list) or not raw:
        raise WorkshopError(f"{where}: zoom은 비어 있지 않은 목록이어야 합니다.")
    keys = []
    for item in raw:
        need(item, {"at_ms", "scale", "cx", "cy"}, {"ease"}, "zoom")
        at = number(item, "at_ms", 0, 10**9, whole=True)
        scale, half = number(item, "scale", 1, 8), 0.5 / item["scale"]
        cx, cy = number(item, "cx", 0, 1), number(item, "cy", 0, 1)
        if any(not half - 1e-6 <= value <= 1 - half + 1e-6 for value in (cx, cy)):
            raise WorkshopError(f"{where}: {at}ms의 확대 창이 화면을 벗어납니다. 중심이나 배율을 "
                                "고치세요.")
        if item.get("ease", "smooth") not in EASES:
            raise WorkshopError(f"{where}: ease는 {', '.join(EASES)} 가운데 하나입니다.")
        if at > length or (keys and at <= keys[-1][0]):
            raise WorkshopError(f"{where}: zoom의 시각은 컷 안에서 차례로 커져야 합니다.")
        keys.append((at, scale, cx, cy, item.get("ease", "smooth")))
    if max(key[1] for key in keys) < MIN_PEAK:
        raise WorkshopError(f"{where}: 확대를 쓰면 강조점이 {MIN_PEAK}배 이상이어야 합니다. "
                            "아니면 zoom을 빼세요.")
    return keys


def zoom_at(keys, moment):
    """컷 시작부터 moment ms일 때의 (배율, cx, cy). ease는 그 키로 들어가는 움직임이다.

    보이는 창의 크기와 중심을 함께 이으므로 두 키가 화면 안이면 사이도 화면 안이다.
    """
    if not keys:
        return None
    if moment <= keys[0][0]:
        return keys[0][1:4]
    for a, b in itertools.pairwise(keys):
        if moment < b[0]:
            part = float(moment - a[0]) / (b[0] - a[0])
            part = {"linear": part, "smooth": part * part * (3 - 2 * part), "cut": 0.0}[b[4]]
            size = 1 / a[1] + (1 / b[1] - 1 / a[1]) * part
            return 1 / size, a[2] + (b[2] - a[2]) * part, a[3] + (b[3] - a[3]) * part
    return keys[-1][1:4]


def skin_choice(raw, where):
    if raw is None:
        return None
    need(raw, {"track_id", "strength"}, (), f"{where}: skin")
    if not isinstance(raw["track_id"], str):
        raise WorkshopError(f"{where}: skin의 track_id는 사람 번호입니다.")
    return raw["track_id"], number(raw, "strength", 0, 1)


def in_ms(entry, begin, end):
    """초로 센 원본 구간을 이 구간을 모두 덮는 원본 ms로 바꾼다."""
    zero = origin(entry)
    return [math.floor((begin - zero) * 1000), math.ceil((end - zero) * 1000)]


def title_text(title, where):
    text = title["text"]
    if not isinstance(text, str) or not text.strip() or len(text.splitlines()) > 2 or len(text) > 80:
        raise WorkshopError(f"{where}: titles의 text는 두 줄, 80자 안의 글이어야 합니다.")
    return unicodedata.normalize("NFC", text.strip())


def settle_single(plan):
    """1.4. 고른 원본의 실제 PTS에서 출력 프레임마다 보일 프레임을 정한다. 사람이나 허락은 찾지 않는다."""
    plan.scope, plan.wanted = [], []
    for item, asset in [*((cut, False) for cut in plan.cuts),
                        *((overlay, True) for overlay in plan.overlays)]:
        count = item.f1 - item.f0
        if item.entry["kind"] == "still":
            item.picks = [0] * count
            continue
        tracks = plan.guard.tracks(item.entry)
        if asset:
            item.picks = pick_asset(tracks.pts, tracks.base, count, plan.fps)
            continue
        try:
            item.picks = pick(tracks.pts, tracks.base, *item.pts, item.speed, item.cadence, count,
                              plan.fps, clock_map=getattr(item, "clock_map", None))
        except WorkshopError as error:
            raise WorkshopError(f"{item.id}: {error}") from None
    for clip in plan.clips:
        clip.near = [(first - MUTE_ROOM, last + MUTE_ROOM) for first, last in clip.mutes]
        shift = clip.place - clip.begin + origin(clip.entry)
        for a, b in plan.guard.mutes(clip.entry):
            first, last = Fraction(a, 1000) + shift, Fraction(b, 1000) + shift
            clip.near.append((first - MUTE_ROOM, last + MUTE_ROOM))
            begin, end = max(clip.place, first), min(clip.stop, last)
            if begin < end:
                clip.mutes.append((begin, end))


def settle(plan, guard, plain):
    """허락한 범위를 확인하고, 출력 프레임마다 보일 원본 프레임을 정한다."""
    scope, plan.wanted = [], []
    for item, asset in [*((cut, False) for cut in plan.cuts),
                        *((overlay, True) for overlay in plan.overlays)]:
        entry, count, moving = item.entry, item.f1 - item.f0, item.entry["kind"] != "still"
        tracks, picture = guard.tracks(entry), extent(entry, "picture")
        if not moving:
            item.picks = [0] * count
        elif asset:
            item.picks = pick_asset(tracks.pts, tracks.base, count)
        else:
            picture = in_ms(entry, item.begin, item.end)
            try:
                item.picks = pick(tracks.pts, tracks.base, *item.pts, item.speed, item.cadence,
                                  count)
            except WorkshopError as error:
                raise WorkshopError(f"{item.id}: {error}") from None
        span = item.pts if moving and not asset else (None, None)
        if not asset and not orientation.decided(guard.turns, entry, *span):
            raise WorkshopError(f"{item.id}: 쓰인 구간의 방향이 확정되지 않았습니다. "
                                "orientation.json을 먼저 발행하세요.")
        if not asset and item.skin:
            allow_skin(guard, item, picture, plain)
        # 입력은 가려진 층까지 모두 허락받아야 한다. 얼굴 공개 범위는 합성 순서가 정해진 뒤 센다.
        scope.append(scope_item(entry, [picture], []))
        plan.wanted.append((entry, min(item.picks), max(item.picks) + 1))
    for clip in plan.clips:
        sound, zero = in_ms(clip.entry, clip.begin, clip.end), origin(clip.entry)
        scope.append(scope_item(clip.entry, [], [sound]))
        # v1.2는 편집에서 직접 지운 소리에도 같은 여유를 둔다. 실제로 지우는 구간은 늘리지 않는다.
        room = MUTE_ROOM if plan.creative else 0
        clip.near = [(first - room, last + room) for first, last in clip.mutes]
        for a, b in guard.mutes(clip.entry):
            shift = clip.place - clip.begin + zero
            first, last = Fraction(a, 1000) + shift, Fraction(b, 1000) + shift
            clip.near.append((first - MUTE_ROOM, last + MUTE_ROOM))
            begin, end = max(clip.place, first), min(clip.stop, last)
            if begin < end:
                clip.mutes.append((begin, end))
    plan.scope = join_scope([*scope, *picture_scope(plan, 0, plan.frames)])
    guard.require(plan.scope)


def picture_scope(plan, low, high):
    """렌더와 같은 층과 출력 프레임을 쓴다. 가려졌다 다시 나타나는 두 구간을 잇지 않는다."""
    edges = {n for item in (*plan.cuts, *plan.overlays) for n in (item.f0, item.f1)}
    edges |= scene_edges(plan)
    # 마지막에 그리는 전면 mask는 dissolve 두 층과 오버레이까지 모두 덮는다.
    black = [(a, b) for cut in plan.cuts for x, y, w, h, a, b in cut.masks
             if (x, y, w, h) == (0, 0, 1, 1)]
    edges.update(n for pair in black for n in pair)
    boundaries = [low, *sorted(n for n in edges if low < n < high), high]
    for a, b in itertools.pairwise(boundaries):
        hidden = any(first <= a < last for first, last in black)
        layers = visible(plan, a) + [o for o in plan.overlays if o.f0 <= a < o.f1]
        for item in layers:
            picks = item.picks[a - item.f0:b - item.f0]
            tracks = plan.guard.tracks(item.entry)
            picture = [[math.floor(tracks.ms(picks[0])), math.floor(tracks.ms(picks[-1])) + 1]]
            faces = [] if hidden else plan.guard.face_spans(item.entry, picture, picks)
            yield scope_item(item.entry, picture, [], faces)


def range_scope(plan, low, high):
    """부분 출력에 남은 화면과 소리. 말끝 뒤에 자막만 남아도 그 말의 허락이 필요하다."""
    items = list(picture_scope(plan, low, high))
    first, last = round(low / plan.fps * RATE), round(high / plan.fps * RATE)
    for clip in plan.clips:
        a, b = max(first, clip.s0), min(last, clip.s1)
        sound = [caption.speech for caption in plan.captions if caption.audio == clip.id
                 and caption.f0 < high and caption.f1 > low]
        if a < b:
            shift = nearest(clip.begin * RATE) - clip.s0
            sound.append(in_ms(clip.entry, Fraction(a + shift, RATE), Fraction(b + shift, RATE)))
        if sound:
            whole = in_ms(clip.entry, clip.begin, clip.end)
            items.append(scope_item(clip.entry, [], overlap(sound, [whole])))
    return join_scope(items)


def allow_skin(guard, cut, picture, plain):
    track, _ = cut.skin
    if plain:
        raise WorkshopError(f"{cut.id}: 감독을 정하기 전의 Pilot에는 피부 보정을 쓰지 않습니다.")
    given = [span for row, spans in guard.revealed(cut.entry, [picture])
             if row["track"] == track and row["skin"] for span in spans]
    if subtract([picture], given):
        raise WorkshopError(f"{cut.id}: 사용자가 이 구간의 {track}에 피부 보정을 허락하지 않았거나, 이 "
                            "packet으로 받은 화면에서 가려진 얼굴입니다.")


def spoken_at(clip, begin, end):
    """원본 ms로 적힌 말이 편집에서 실제로 들리는 시각(초). 없는 말이 섞인 구간이면 None이다.

    ms로 옮길 때 생긴 0.05초까지의 차이만 소리의 처음과 끝에 맞춘다.
    """
    shift = clip.place - clip.begin + origin(clip.entry)
    begin, end = Fraction(begin, 1000) + shift, Fraction(end, 1000) + shift
    if not clip.place - SLIP <= begin < end <= clip.stop + SLIP:
        return None
    begin, end = max(begin, clip.place), min(end, clip.stop)
    return (begin, end) if begin < end else None


def silenced(clip, begin, end):
    return any(a < end and b > begin for a, b in clip.near)


def place_captions(plan):
    """Pick one stable band for the whole utterance using director-supplied output regions."""
    fixed = [c for c in plan.captions if not hasattr(c, "avoid")]
    masks = [m for cut in plan.cuts for m in cut.masks]

    def blocked(item):
        look = item.style.look if item.style else {}
        scale = max([1, *(k[4] for k in item.motion),
                     *(k[1] / 100 for _, _, name in getattr(item, "phrases", ())
                       for k in lettering.PHRASES[name])])
        depth = (look.get("margin_y", 64) + 1.4 * len(item.text.splitlines())
                 * look.get("font_size", 54) * scale + 80) / plan.height
        blocks = item.avoid + [m[:4] for m in masks if m[-2] < item.f1 and item.f0 < m[-1]]
        occupied = {c.top for c in fixed if c.f0 < item.f1 and item.f0 < c.f1}
        if any(c.f0 < item.f1 and item.f0 < c.f1 for c in plan.titles):
            occupied.add(True)
        if any(y < depth for _, y, _, _ in blocks):
            occupied.add(True)
        if any(y + h > 1 - depth for _, y, _, h in blocks):
            occupied.add(False)
        return occupied

    # With two bands each connected overlap group has at most two assignments.
    # Keep both orientations until the last constrained speaker has been seen.
    active, group, choices = [], [], [False, True]
    for item in sorted((c for c in plan.captions if hasattr(c, "avoid")), key=lambda c: c.f0):
        active = [(other, flip) for other, flip in active if other.f1 > item.f0]
        if not active:
            for other, flip in group:
                other.top = choices[0] ^ flip
            group, choices = [], [False, True]
        flip = not active[0][1] if active else False
        unavailable = blocked(item)
        choices = [top for top in choices if (top ^ flip) not in unavailable]
        if not choices or len(active) > 1:
            raise WorkshopError(f"{item.cut}: 위아래 자막 영역이 모두 겹칩니다. 구도와 구간을 조정하세요.")
        active.append((item, flip))
        group.append((item, flip))
    for item, flip in group:
        item.top = choices[0] ^ flip


def bind_captions(plan):
    """자막을 실제로 들리는 소리에 묶는다. J컷과 L컷에서도 화면이 아니라 소리를 따른다.

    말이 시작된 뒤 첫 프레임에 나와 말이 끝날 때까지 있고, 끝난 뒤에는 0.2~0.5초만 남는다. 같은
    자리의 다음 자막이 그 안에 나오거나 편집이 끝나면 더 일찍 내려도 된다.
    """
    clips = {clip.id: clip for clip in plan.clips}
    short, _, long = TAIL
    for top in (False, True):
        rows = sorted((c for c in plan.captions if c.top == top), key=lambda c: c.f0)
        for item, after in zip(rows, [*rows[1:], None]):
            clip, whole = clips.get(item.audio), all(type(value) is int for value in item.speech)
            if not clip or not whole:
                raise WorkshopError(f"{item.cut}: 자막에는 소리가 있는 컷의 audio_cut_id와 원본 ms로 "
                                    "적은 발화 구간이 필요합니다.")
            heard = spoken_at(clip, *item.speech)
            if not heard:
                raise WorkshopError(f"{item.cut}: 자막의 발화가 {clip.id}의 소리 구간 밖입니다.")
            begin, end = heard
            if hasattr(item, "phrases") and item.f0 + item.phrases[-1][1] // 40 >= math.ceil(end * plan.fps):
                raise WorkshopError(f"{item.cut}: 마지막 구절을 발화 중에 시작하세요.")
            if silenced(clip, begin, end):
                raise WorkshopError(f"{item.cut}: 지운 소리의 말은 자막으로 낼 수 없습니다.")
            if UNSURE.search(item.text):
                raise WorkshopError(f"{item.cut}: 확인하지 못한 말은 자막으로 낼 수 없습니다. 말을 "
                                    "확인하거나 자막에서 빼세요.")
            if len(item.text.splitlines()) > 2:
                raise WorkshopError(f"{item.cut}: 자막은 두 줄까지입니다.")
            if item.f0 != math.ceil(begin * plan.fps):
                raise WorkshopError(f"{item.cut}: 자막은 말이 시작된 뒤 첫 프레임에 나와야 합니다. cue로 "
                                    "시각을 맞추세요.")
            if item.f1 < math.ceil(end * plan.fps):
                raise WorkshopError(f"{item.cut}: 말이 끝나기 전에 자막이 사라집니다.")
            if item.f1 > math.ceil((end + long) * plan.fps):
                raise WorkshopError(f"{item.cut}: 자막이 말끝에서 0.5초 넘게 남습니다.")
            if after and after.f0 < item.f1:
                raise WorkshopError(f"{after.cut}: 앞 자막과 겹칩니다. 앞 자막을 먼저 내리세요.")
            rest = math.ceil((end + short) * plan.fps)
            if item.f1 < min(rest, plan.frames) and not (after and after.f0 <= rest):
                raise WorkshopError(f"{item.cut}: 말끝 뒤에 자막을 0.2초 이상 남기세요.")


def space_titles(plan):
    """1.4의 타이틀은 같은 자리에 놓이므로 서로 겹치지만 않으면 된다."""
    for before, item in itertools.pairwise(sorted(plan.titles, key=lambda title: title.f0)):
        if item.f0 < before.f1:
            raise WorkshopError("titles: 두 타이틀이 같은 때에 겹칩니다. 앞 타이틀을 먼저 내리세요.")


def bind_titles(plan, guard):
    """확인하고 공개하기로 한 지명만 보여 준다. 다른 곳에 다녀온 뒤에만 같은 지명을 다시 띄운다."""
    places, before = guard.study.read(place.FILE, {}), None
    for item in sorted(plan.titles, key=lambda title: title.f0):
        text = public_label(places.get(item.place)) if isinstance(item.place, str) else None
        if not text:
            raise WorkshopError("titles: 확인하고 공개하기로 한 place_id만 쓸 수 있습니다.")
        if before and item.f0 < before.f1:
            raise WorkshopError(f"titles: {item.place}가 앞 지명과 겹칩니다.")
        if before and (item.place == before.place or text == before.text):
            raise WorkshopError(f"titles: {item.place}는 바로 앞에 표시한 장소입니다. 장소가 바뀔 때만 "
                                "띄웁니다.")
        item.text, before = text, item
        plan.places[item.place] = text


def cue(plan, name, speech):
    """전사의 원본 ms를 자막에 적을 편집 ms로 바꾼다. 말끝 뒤에 0.3초를 남긴다."""
    clip = next((clip for clip in plan.clips if clip.id == name), None)
    if not clip:
        raise WorkshopError("그 ID의 소리 컷이 없습니다.")
    heard = spoken_at(clip, *speech)
    if not heard:
        raise WorkshopError("발화가 이 컷의 소리 구간 밖입니다.")
    begin, end = heard
    first = math.ceil(begin * plan.fps)
    last = min(plan.frames, max(first + 1, math.ceil((end + TAIL[1]) * plan.fps)))
    if last <= first:
        raise WorkshopError("이 말을 보여 줄 프레임이 편집에 남아 있지 않습니다.")
    return {"audio_cut_id": name, "speech_in_ms": speech[0], "speech_out_ms": speech[1],
            "in_ms": nearest(first * 1000 / plan.fps), "out_ms": nearest(last * 1000 / plan.fps),
            "muted": silenced(clip, begin, end)}


def add_guard(guard, cut, clip, fps, where):
    kind = guard.get("type") if isinstance(guard, dict) else None
    if kind == "mask" and cut:
        need(guard, {"type", "x", "y", "w", "h"}, {"in_ms", "out_ms"}, where)
        first, last = cut.f0, cut.f1
        if "in_ms" in guard or "out_ms" in guard:
            begin, end = within(guard, cut, where)
            first, last = max(first, math.floor(begin * fps)), min(last, math.ceil(end * fps))
        if first >= last:
            raise WorkshopError(f"{where}: mask가 덮을 프레임이 없습니다.")
        cut.masks.append((*rectangle(guard), first, last))
    elif kind == "mute" and clip:
        need(guard, {"type", "in_ms", "out_ms"}, (), where)
        clip.mutes.append(within(guard, clip, where))
    else:
        raise WorkshopError(f"{where}: 이 컷에 적용할 수 없는 protection입니다.")


def link_dissolves(plan):
    for cut in plan.cuts:
        if not cut.dissolve:
            continue
        below = [c for c in plan.cuts if c.f0 < cut.f0 < c.f1]
        under = max(below, key=lambda c: (c.f0, c.order), default=None)
        if not under or under.f1 > cut.f1:
            raise WorkshopError(f"{cut.id}: dissolve는 앞 컷의 끝과 화면이 겹쳐야 합니다.")
        if under.under and under.under.f1 > cut.f0:
            raise WorkshopError(f"{cut.id}: dissolve 세 개를 한꺼번에 겹칠 수 없습니다.")
        cut.under = under


def visible(plan, frame):
    """그 프레임에 실제로 보이는 컷을 아래부터 준다. 합성이 함께 보여 주는 컷도 모두 든다.

    화면, 가림, 허가 범위, 얼굴 공개, timeline과 프레임 표가 모두 이 목록 하나를 쓴다.
    """
    active, base = [c for c in plan.cuts if c.f0 <= frame < c.f1], []
    if active:
        top = max(active, key=lambda c: (c.f0, c.order))
        base = [top.under, top] if top.under and frame < top.under.f1 else [top]
    return list(composer().layers(plan, frame, base)) if acting(plan, frame, frame + 1) else base


def shown_throughout(plan, cut, begin, end):
    """[begin, end) 내내 이 컷이 화면에 보이는지. 보이는 층은 컷과 합성의 경계에서만 바뀐다."""
    edges = {f for c in plan.cuts for f in (c.f0, c.f1)} | scene_edges(plan)
    moments = {begin, *(f for f in edges if begin < f < end)}
    return all(any(layer is cut for layer in visible(plan, f)) for f in moments)


def refuse_hidden_masks(plan):
    for cut in plan.cuts:
        for *_, begin, end in cut.masks:
            if not shown_throughout(plan, cut, begin, end):
                raise WorkshopError(f"{cut.id}: mask 구간의 일부나 전체에서 이 컷이 보이지 "
                                    "않습니다. 보이는 구간으로 나누어 적으세요.")


def timeline(plan):
    """화면에 실제로 보이는 층과 소리의 위치를 원본 좌표와 함께 적는다."""
    def reference(entry, begin, end):
        found = {"source": entry["id"], "version": entry["version"]}
        if entry["kind"] != "still":
            info = entry["video"]
            base = Fraction(info["time_base"])
            found |= {"pts": [min(nearest(v / base), info["end_pts"]) for v in (begin, end)],
                      "time_base": info["time_base"]}
        return found

    def milliseconds(*values):
        return [round(float(value * 1000), 3) for value in values]

    items = [*plan.cuts, *plan.overlays, *plan.decorations, *plan.captions, *plan.titles,
             *plan.diary, *plan.reactions, *plan.accents]
    edges = sorted({0, plan.frames, *(f for item in items for f in (item.f0, item.f1)),
                    *scene_edges(plan)})
    video = []
    for a, b in itertools.pairwise(edges):
        layers, overlays = [], []
        for cut in visible(plan, a):
            times = [min(cut.end, cut.begin + (f - cut.f0) / plan.fps * cut.speed)
                     for f in (a, b)]
            layers.append({"cut": cut.id} | reference(cut.entry, *times))
            if plan.guard and cut.entry["kind"] != "still":
                layers[-1] |= {"speed": str(cut.speed), "cadence": cut.cadence}
                if plan.balanced or acting(plan, a, b):
                    if hasattr(cut, "clock_map"):
                        layers[-1]["retime"] = cut.retime
                        clock = plan.guard.tracks(cut.entry).pts
                        layers[-1]["pts"] = [clock[cut.picks[a - cut.f0]], clock[cut.picks[b - 1 - cut.f0]] + 1]
                    # pts는 끝을 뺀 계산 범위다. 합성에 든 층에는 실제로 보인 첫 프레임과 마지막 프레임도 적는다.
                    clock = plan.guard.tracks(cut.entry).pts
                    layers[-1]["shown_pts"] = [clock[cut.picks[n - cut.f0]] for n in (a, b - 1)]
            if blurs := [blur for blur in cut.blurs if blur.f0 < b and blur.f1 > a]:
                # 찾은 자리는 적지 않고 누구를 어느 출력 프레임에서 가렸는지만 남긴다.
                layers[-1]["effects"] = [{"type": FACE_BLUR, "target": blur.target,
                                          "frames": [blur.f0, blur.f1]} for blur in blurs]
        for item in (o for o in plan.overlays if o.f0 <= a < o.f1):
            info, zero = item.entry["video"], Fraction(0)
            if item.entry["kind"] != "still":
                zero = info["first_pts"] * Fraction(info["time_base"])
            times = [zero + (f - item.f0) / plan.fps for f in (a, b)]
            overlays.append({"cut": item.cut, "x": item.x, "y": item.y, "w": item.w}
                            | reference(item.entry, *times))
        video.append({"frames": [a, b], "ms": milliseconds(a / plan.fps, b / plan.fps),
                      "layers": layers, "overlays": overlays,
                      "captions": [c.text for c in plan.captions if c.f0 <= a < c.f1]})
        if plan.guard:
            video[-1]["titles"] = [t.text for t in plan.titles if t.f0 <= a < t.f1]
        if plan.diary:
            video[-1]["diary"] = [d.id for d in plan.diary if d.f0 <= a < d.f1]
        if plan.reactions:
            video[-1]["reactions"] = [r.id for r in plan.reactions if r.f0 <= a < r.f1]
        if plan.has_story:
            video[-1]["pins"] = [t.id for t in plan.titles if t.pin and t.f0 <= a < t.f1]
            video[-1]["accents"] = [t.id for t in plan.accents if t.f0 <= a < t.f1]
        if plan.creative:
            video[-1]["graphics"] = [
                {"cut": d.cut, "graphic": d.graphic, "job": d.job["id"], "x": d.x, "y": d.y, "w": d.w,
                 "frames": [0, 1] if d.job["frames"] == 1 else [a - d.f0, b - d.f0]}
                for d in plan.decorations if d.f0 <= a < d.f1]
            # 찾아낸 사람의 윤곽과 대상의 위치는 private에만 두고 여기에 적지 않는다.
            video[-1]["composites"] = [
                {"id": e["id"], "kind": e["kind"], "frames": [a - e["f0"], b - e["f0"]]}
                | ({"graphic": e["graphic"], "job": plan.jobs[e["graphic"]]["id"]}
                   if e.get("graphic") else {})
                for e in acting(plan, a, b)]
    audio = [{"id": c.id, "source": c.entry["id"], "version": c.entry["version"],
              "samples": [c.s0, c.s1], "ms": milliseconds(c.place, c.stop), "pts": c.pts,
              "time_base": c.entry["audio"]["time_base"], "gain_db": c.gain,
              "muted_ms": [milliseconds(*span) for span in c.mutes]} for c in plan.clips]
    # Film Flow's cut index describes placement. The layer spans above describe visibility.
    placements = {cut.id: {"cut": cut.id, "video_ms": milliseconds(cut.place, cut.stop)}
                  for cut in plan.cuts}
    for clip in plan.clips:
        row = placements.setdefault(clip.id, {"cut": clip.id})
        row["audio_ms"] = milliseconds(clip.place, clip.stop)
    result = {"fps": str(plan.fps), "frames": plan.frames, "sample_rate": RATE,
              "items": list(placements.values()), "video": video, "audio": audio}
    if plan.balanced:
        result |= {"display_fps": str(plan.display_fps), "sfx": effects.events(plan)}
    return result
