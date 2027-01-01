"""Run-scoped preset and sound permissions for v8."""

import io
import os
import wave
from array import array
from datetime import date
from types import SimpleNamespace

from . import lettering, reactions
from .core import (
    RATE, WorkflowIssue, WorkshopError, cache_dir, cache_key, digest, inside,
    open_regular, parse_json, ready, run_record, safe_name, scratch, selective, stable_digest,
    supports_story, write_json,
)

VLOG = "media/sfx/vlog"
MAX_MS = 5000
SAMPLES_MS = RATE // 1000
SAMPLES_FRAME = RATE // 25
PRESETS = [*lettering.PRESETS, *lettering.KINETIC, "emphasis", "pin", "zoom", "cut", "dissolve",
           "fade"]


def supports_reactions(record):
    """Use the sealed version, never the latest installed version, for existing films."""
    return record.get("skill_version") == "1.5.6" or supports_story(record)


def _home(run):
    return f"work/film-flow/{safe_name(run, 'RUN_ID')}/private/sfx"


def _stock(home, name):
    with open_regular(inside(f"{home}/{name}", home), "효과음 자료") as handle:
        data = handle.read((1 << 20) + 1)
        if len(data) > 1 << 20 or os.fstat(handle.fileno()).st_nlink != 1:
            raise WorkshopError("효과음 자료가 1 MiB를 넘거나 다른 파일과 연결돼 있습니다.")
        return data


def _samples(name, data, expected):
    if digest(data) != expected:
        raise WorkshopError(f"{name}: 효과음 해시가 다릅니다. 허용 목록과 판을 확인하세요.")
    try:
        with wave.open(io.BytesIO(data)) as source:
            count = source.getnframes()
            if ((source.getframerate(), source.getnchannels(), source.getsampwidth()) != (RATE, 2, 2)
                    or not SAMPLES_MS <= count <= SAMPLES_MS * MAX_MS):
                raise WorkshopError(f"{name}: 1~5000ms, 48kHz, stereo, 16-bit PCM WAV만 씁니다.")
            pcm = source.readframes(count)
            if len(pcm) != count * 4 or not any(pcm):
                raise WorkshopError(f"{name}: 효과음이 무음이거나 불완전합니다.")
            return pcm
    except (wave.Error, EOFError, ValueError):
        raise WorkshopError(f"{name}: 효과음 WAV를 읽을 수 없습니다.") from None


def permitted(row):
    if (row.get("scope") != "film" or row.get("approved") is not True
            or not all(isinstance(row.get(key), str) and row[key].strip()
                       for key in ("source", "license", "purpose", "expires"))):
        return False
    try:
        return row["expires"] == "never" or date.fromisoformat(row["expires"]) >= date.today()
    except ValueError:
        return False


def _palette(record, home, ids, *, snapshot=None):
    if (not isinstance(ids, list) or not all(isinstance(i, str) and safe_name(i, "asset_id") == i
                                             for i in ids) or len(ids) != len(set(ids))):
        raise WorkshopError("Brief의 sfx_ids는 중복 없는 효과음 ID 목록이어야 합니다.")
    sounds, rights = [], []
    if ids:
        catalog = parse_json(_stock(home, "catalog.json"), "효과음 목록")
        assets = catalog.get("assets")
        if (type(catalog.get("version")) is not int or catalog["version"] != 1
                or not isinstance(assets, list)):
            raise WorkshopError("효과음 목록은 version 1과 assets 목록이 필요합니다.")
        for name in sorted(ids):
            matches = [a for a in assets if isinstance(a, dict) and a.get("asset_id") == name]
            if len(matches) != 1 or not permitted(matches[0]):
                raise WorkshopError(f"{name}: 출처, 사용 조건, 영화 사용 허용 여부와 기한을 확인하세요.")
            row = matches[0]
            data = _stock(home, f"{name}.wav")
            count = len(_samples(name, data, row.get("sha256"))) // 4
            sounds.append({"asset_id": name, "duration_ms": count // SAMPLES_MS,
                           "purpose": row["purpose"], "sha256": row["sha256"]})
            rights.append(row)
            if snapshot is not None:
                with (snapshot / f"{name}.wav").open("xb") as handle:
                    os.fchmod(handle.fileno(), 0o600)
                    handle.write(data)
        if snapshot is not None:
            catalog_path = snapshot / "catalog.json"
            write_json(catalog_path, {"version": 1, "assets": rights}, new=True, mode=0o600)
            if catalog_path.stat().st_size > 1 << 20:
                raise WorkshopError("작품에 저장할 효과음 목록이 1 MiB를 넘습니다.")
    result = {"version": 1, "presets": PRESETS, "sfx": sounds}
    terms = [stable_digest(row) for row in rights]
    signature = [result, terms, lettering.PRESETS, lettering.KINETIC, lettering.ACCENT, lettering.PIN]
    if supports_reactions(record):
        result.update(version=2, presets=[*PRESETS, "diary", *lettering.SPEECH, *reactions.KINDS])
        signature.extend([lettering.SPEECH, reactions.KINDS, reactions.STRENGTHS, reactions.REVISION])
    if supports_story(record):
        result.update(version=3, presets=[*result["presets"], "address", "accent",
                                          *lettering.ACCENT_MOTIONS])
        signature.extend([lettering.PIN_LAYOUT, lettering.ACCENT_LOOK, lettering.ACCENT_MOTIONS])
    if selective(record):
        result.update(version=4, presets=[*result["presets"], *lettering.DIRECTION_STYLES,
                                          *lettering.PHRASES, *CAMERA, "freeze", "ramp-in", "ramp-out"])
        signature.extend([lettering.DIRECTION_STYLES, lettering.PHRASES, CAMERA, "phrase-camera-2"])
    return result | {"sha256": stable_digest(signature)}


def brief_palette(run, record, body, stack, publish):
    """Resolve a new film's local selection once, under the owner's ledger lock."""
    home = _home(run)
    if record.get("sfx_default") != "vlog":
        ids = body.get("sfx_ids", [])
        return ids, _palette(record, home, ids)

    old = record["brief"]
    ids = body.get("sfx_ids", (old or {}).get("sfx_ids", []))
    if old is not None or body.get("sfx_ids") == []:
        return ids, _palette(record, home, ids)
    target = inside(home, home)
    if os.path.lexists(target):
        return ids, _palette(record, home, ids)

    if "sfx_ids" not in body:
        if not inside(VLOG, "media").exists():
            return [], _palette(record, home, [])
        ids = parse_json(_stock(VLOG, "pilot.json"), "브이로그 추천 효과음").get("sfx_ids")
        if not ids:
            raise WorkshopError("media/sfx/vlog/pilot.json에 추천 효과음 ID가 없습니다.")

    staged = stack.enter_context(scratch(run)) / "sfx"
    staged.mkdir(mode=0o700)
    result = _palette(record, f"{VLOG}/pack", ids, snapshot=staged)
    publish.append((staged, target))
    return ids, result


def palette(run):
    """Workers and renders only ever read the selection frozen in this Run."""
    record = run_record(run)[1]
    brief = record.get("brief")
    if not isinstance(brief, dict):
        raise WorkshopError("효과음 허용 여부를 판단할 Brief가 없습니다.")
    result = _palette(record, _home(run), brief.get("sfx_ids", []))
    if brief.get("palette") != result["sha256"]:
        raise WorkflowIssue("blocked", "palette_changed")
    return result


def bind(plan, rows):
    """Resolve cue times once on the edit clock, without extending the edit."""
    from .edit import need, number
    cuts = {cut.id: cut for cut in plan.cuts}
    assets = {row["asset_id"]: row for row in plan.palette["sfx"]}
    for row in rows:
        need(row, {"cut", "asset_id", "start_ms", "duration_ms", "gain_db"}, (), "sfx")
        name, anchor = row["asset_id"], row["cut"]
        if not isinstance(anchor, str) or anchor not in cuts:
            raise WorkshopError("sfx: 기준이 되는 화면 컷이 없습니다.")
        if not isinstance(name, str) or name not in assets:
            raise WorkshopError(f"{anchor}: 허용 목록에 없는 효과음입니다.")
        cut, asset = cuts[anchor], assets[name]
        start = number(row, "start_ms", 0, 10**9, whole=True)
        length = number(row, "duration_ms", 1, asset["duration_ms"], whole=True)
        first = cut.f0 * SAMPLES_FRAME + start * SAMPLES_MS
        last = first + length * SAMPLES_MS
        if first >= cut.f1 * SAMPLES_FRAME or last > plan.frames * SAMPLES_FRAME:
            raise WorkshopError(f"{anchor}: 효과음은 컷 안에 시작하고 편집 끝까지 끝나야 합니다.")
        plan.sfx.append(SimpleNamespace(cut=anchor, asset_id=name, sha256=asset["sha256"],
                                        s0=first, s1=last, gain=number(row, "gain_db", -60, 0)))


def current(plan):
    if plan.balanced and palette(plan.run) != plan.palette:
        raise WorkshopError("효과음 파일, 사용 조건이나 허용한 프리셋이 바뀌었습니다.")


def events(plan):
    return [{"cut": event.cut, "asset_id": event.asset_id, "sha256": event.sha256,
             "gain_db": event.gain, "samples": [event.s0, event.s1],
             "ms": [event.s0 // SAMPLES_MS, event.s1 // SAMPLES_MS]} for event in plan.sfx]


def freeze(plan):
    if not plan.balanced:
        return {}
    frozen = {"palette": plan.palette, "sfx": events(plan)}
    if plan.has_story:
        frozen["pins"] = [{"id": t.id, "visit_id": t.visit_id, "cut": t.cut, "frames": [t.f0, t.f1],
                           "name": t.text, "address": t.address, "layout": t.layout,
                           "style": lettering.record(t.style) if t.style else None}
                          for t in plan.titles if t.pin]
        frozen["accents"] = [{"id": t.id, "cut": t.cut, "text": t.text, "frames": [t.f0, t.f1],
                              "center": t.center, "motion": t.motion_name, "poses": stable_digest(t.poses),
                              **({"role": t.role} if t.role != "accent" else {})}
                             for t in plan.accents]
    if plan.palette["version"] == 4:
        frozen["phrases"] = [[c.id, c.cut, c.f0, c.f1, c.top, c.emphasis, c.phrases]
                             for c in plan.captions if hasattr(c, "phrases")]
        frozen["placement"] = [[c.id, c.cut, c.f0, c.top] for c in plan.captions if hasattr(c, "avoid")]
        frozen["retime"] = [[c.id, c.retime] for c in plan.cuts if hasattr(c, "retime")]
        frozen["camera"] = [[c.id, c.zoom] for c in plan.cuts if c.zoom]
    if plan.diary:
        frozen["diary"] = [{"cut": d.cut, "id": d.id, "frames": [d.f0, d.f1],
                            "text": d.text, "motion": d.motion} for d in plan.diary]
    if plan.reactions:
        frozen["reactions"] = [{"cut": r.cut, "id": r.id, "frames": [r.f0, r.f1],
                                "kind": r.kind, "strength": r.strength, "poses": stable_digest(r.poses)}
                               for r in plan.reactions]
    return frozen


def clip(run, event):
    """Match the existing 48 kHz, two-channel f32le clip cache on Apple Silicon."""
    count = event.s1 - event.s0
    key = cache_key(run, "sfx", event.sha256, count, event.gain)
    target = cache_dir(run, "audio") / f"{key}.f32"
    if not ready(target):
        name = safe_name(event.asset_id, "asset_id")
        pcm = _samples(name, _stock(_home(run), f"{name}.wav"), event.sha256)[:count * 4]
        gain = 10 ** (event.gain / 20) / 32768
        data = array("f", (sample * gain for sample in array("h", pcm)))
        if not any(data):
            raise WorkshopError(f"{event.cut}: 지정한 길이의 효과음이 무음입니다.")
        with scratch(run) as room:
            made = room / "sound.f32"
            made.write_bytes(data.tobytes())
            os.replace(made, target)
    if target.stat().st_size != count * 8:
        raise WorkshopError(f"{event.cut}: 효과음 캐시 길이가 다릅니다.")
    return target


# Entry duration, release duration. A zero duration means a one-frame cut.
CAMERA = {
    "punch-in": (0, 240), "double-punch": (0, 240), "crash-zoom": (120, 200),
    "dramatic-push": (800, 480), "reaction-hold": (160, 320), "snap-out": (200, 0),
    "slow-pull": (0, 960), "reframe": (360, 360), "follow-subject": (240, 320),
}


def camera_keys(raw, length, where):
    """Expand a cut-relative cue before the usual crop, tracking and privacy checks."""
    from .edit import need, number
    need(raw, {"preset", "at_ms", "scale", "cx", "cy", "hold_ms"}, {"to_cx", "to_cy"}, where)
    name = raw["preset"]
    if not isinstance(name, str) or name not in CAMERA:
        raise WorkshopError(f"{where}: camera 프리셋을 확인하세요.")
    start = number(raw, "at_ms", 40, length, whole=True)
    hold = number(raw, "hold_ms", 120, length, whole=True)
    scale = number(raw, "scale", 1.3, 2)
    x, y = number(raw, "cx", 0, 1), number(raw, "cy", 0, 1)
    enter, leave = CAMERA[name]
    peak = start + enter
    end = peak + hold
    if start % 40 or hold % 40 or end + leave >= length:
        raise WorkshopError(f"{where}: 40ms 경계와 컷 안의 복귀 프레임을 확보하세요.")

    def key(at, size=1, cx=0.5, cy=0.5, ease="smooth"):
        return dict(at_ms=at, scale=size, cx=cx, cy=cy, ease=ease)

    keys = [key(start - 40 if not enter else start)]
    if name == "double-punch":
        if hold < 320:
            raise WorkshopError(f"{where}: double-punch는 hold_ms 320 이상이 필요합니다.")
        first = 1 + (scale - 1) * 0.55
        ratio = (1 - 1 / first) / (1 - 1 / scale)
        keys.append(key(start, first, 0.5 + (x - 0.5) * ratio, 0.5 + (y - 0.5) * ratio, "cut"))
        peak += 200
    keys.append(key(peak, scale, x, y, "smooth" if enter else "cut"))
    if name in ("follow-subject", "reframe"):
        x, y = number(raw, "to_cx", 0, 1), number(raw, "to_cy", 0, 1)
    elif "to_cx" in raw or "to_cy" in raw:
        raise WorkshopError(f"{where}: 이동 중심은 follow-subject와 reframe에만 씁니다.")
    keys.extend([key(end if leave else end - 40, scale, x, y),
                 key(end + leave, ease="smooth" if leave else "cut")])
    return keys
