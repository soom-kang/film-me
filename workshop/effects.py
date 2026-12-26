"""Run-scoped preset and sound permissions for contract 1.5."""

import io
import os
import wave
from array import array
from datetime import date
from types import SimpleNamespace

from . import lettering
from .core import (
    RATE, WorkflowIssue, WorkshopError, cache_dir, cache_key, digest, inside,
    open_regular, parse_json, ready, run_record, safe_name, scratch, stable_digest,
)

MAX_MS = 5000
SAMPLES_MS = RATE // 1000
SAMPLES_FRAME = RATE // 25
PRESETS = [*lettering.PRESETS, *lettering.KINETIC, "emphasis", "pin", "zoom", "cut", "dissolve",
           "fade"]


def stock(run, name):
    home = f"work/film-flow/{safe_name(run, 'RUN_ID')}/private/sfx"
    with open_regular(inside(f"{home}/{name}", home), "효과음 자료") as handle:
        data = handle.read((1 << 20) + 1)
        if len(data) > 1 << 20 or os.fstat(handle.fileno()).st_nlink != 1:
            raise WorkshopError("효과음 자료가 1 MiB를 넘거나 다른 파일과 연결돼 있습니다.")
        return data


def samples(run, name, expected):
    data = stock(run, f"{safe_name(name, 'asset_id')}.wav")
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


def palette(run, ids=None):
    """Only the Brief can opt assets into the common palette. Keep provenance private."""
    brief = None
    if ids is None:
        brief = run_record(run)[1].get("brief")
        if not isinstance(brief, dict):
            raise WorkshopError("효과음 허용 여부를 판단할 Brief가 없습니다.")
        ids = brief.get("sfx_ids", [])
    if (not isinstance(ids, list) or not all(isinstance(i, str) and safe_name(i, "asset_id") == i
                                             for i in ids) or len(ids) != len(set(ids))):
        raise WorkshopError("Brief의 sfx_ids는 중복 없는 효과음 ID 목록이어야 합니다.")
    sounds, rights = [], []
    if ids:
        catalog = parse_json(stock(run, "catalog.json"), "효과음 목록")
        assets = catalog.get("assets")
        if (type(catalog.get("version")) is not int or catalog["version"] != 1
                or not isinstance(assets, list)):
            raise WorkshopError("효과음 목록은 version 1과 assets 목록이 필요합니다.")
        for name in sorted(ids):
            matches = [a for a in assets if isinstance(a, dict) and a.get("asset_id") == name]
            if len(matches) != 1 or not permitted(matches[0]):
                raise WorkshopError(f"{name}: 출처, 사용 조건, 영화 사용 허용 여부와 기한을 확인하세요.")
            row = matches[0]
            count = len(samples(run, name, row.get("sha256"))) // 4
            sounds.append({"asset_id": name, "duration_ms": count // SAMPLES_MS,
                           "purpose": row["purpose"], "sha256": row["sha256"]})
            rights.append(stable_digest(row))
    result = {"version": 1, "presets": PRESETS, "sfx": sounds}
    signature = stable_digest([result, rights, lettering.PRESETS, lettering.KINETIC,
                               lettering.ACCENT, lettering.PIN])
    if brief is not None and brief.get("palette") != signature:
        raise WorkflowIssue("blocked", "palette_changed")
    return result | {"sha256": signature}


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
    return {"palette": plan.palette, "sfx": events(plan)} if plan.balanced else {}


def clip(run, event):
    """Match the existing 48 kHz, two-channel f32le clip cache on Apple Silicon."""
    count = event.s1 - event.s0
    key = cache_key(run, "sfx", event.sha256, count, event.gain)
    target = cache_dir(run, "audio") / f"{key}.f32"
    if not ready(target):
        pcm = samples(run, event.asset_id, event.sha256)[:count * 4]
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
