"""촬영 위치 후보와 공개할 지명을 나눈다.

좌표는 private의 분석에만 남고 요약, 편집 파일, 동결본에 넣지 않는다. 역지오코딩은 사용자가 직접 놓은
로컬 표만 쓴다. 표가 없으면 하지 않은 것으로 적는다. 좌표만으로 가게 이름을 정하지 않는다.
"""

import csv
import json
import math
import re
import unicodedata

from .core import (
    WorkshopError, cache_dir, cache_key, digest, issue, lock, private_dir, ready, regular, run_dir,
    write_json,
)
from .guard import PLACES as FILE
from .guard import Guard, pick_source, scope_item
from .library import exif, ffprobe, label, source_path

TABLE = "gazetteer.tsv"
COLUMNS = ["name", "region", "lat", "lon", "kind", "radius_m"]
PRIVATE = {"home", "lodging", "hospital", "work", "school", "private"}
POINT = re.compile(r"([+-][0-9]{1,3}(?:\.[0-9]+)?)([+-][0-9]{1,3}(?:\.[0-9]+)?)")


def gather(run, entry):
    """컨테이너와 스트림, 사진에 적힌 위치와 촬영 시각."""
    path, tags = source_path(run, entry), {}
    data = json.loads(ffprobe(path, entry["demuxer"], "-show_entries", "format_tags:stream_tags",
                              "-of", "json"))
    for part in [data.get("format", {}), *data.get("streams", [])]:
        for key, value in part.get("tags", {}).items():
            tags.setdefault(key.lower(), str(value))
    photo, point = exif(path), None
    for key in ("com.apple.quicktime.location.iso6709", "location", "location-eng"):
        if found := POINT.match(tags.get(key, "")):
            point = [float(found[1]), float(found[2])]
            break
    taken = (tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time")
             or photo.get("taken_at"))
    return {"source": label(entry), "point": point or photo.get("point"), "taken_at": taken}


def gazetteer(run):
    """사용자가 허락해 둔 로컬 지명 표. 없으면 None이다."""
    path = private_dir(run) / TABLE
    if not path.exists() and not path.is_symlink():
        return None
    with open(regular(path, "지명 표"), encoding="utf-8", newline="") as handle:
        table = csv.DictReader(handle, delimiter="\t")
        if table.fieldnames != COLUMNS:
            raise WorkshopError(f"지명 표의 첫 줄은 {', '.join(COLUMNS)} 순서여야 합니다.")
        try:
            return [{"name": row["name"], "region": row["region"], "kind": row["kind"],
                     "point": (float(row["lat"]), float(row["lon"])),
                     "radius": float(row["radius_m"])} for row in table]
        except (TypeError, ValueError):
            raise WorkshopError("지명 표에 수로 읽을 수 없는 값이 있습니다.") from None


def distance(one, two):
    a, b = math.radians(one[0]), math.radians(two[0])
    step = math.radians(two[1] - one[1])
    core = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(step / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(min(1, core)))


def candidates(point, table):
    """가까운 이름 후보. 사적인 장소가 하나라도 걸리면 이름을 모두 가린다."""
    near = sorted((gap, row["name"], row["region"], row["kind"]) for row in table
                  if (gap := distance(point, row["point"])) <= row["radius"])
    if any(kind in PRIVATE for *_, kind in near):
        return {"withheld": True, "names": []}
    return {"withheld": False,
            "names": [{"name": name, "region": region} for _, name, region, _ in near[:5]]}


def plain(text):
    """띄어쓰기와 대소문자, 글자 조합 방식이 달라도 같은 이름으로 본다."""
    return "".join(unicodedata.normalize("NFC", text).casefold().split())


def private_names(run):
    """로컬 표에서 사적인 장소로 적은 이름. 밖으로 나가는 글과 지명에 들어가면 안 된다."""
    return {name for row in gazetteer(run) or [] if row["kind"] in PRIVATE
            if (name := plain(row["name"]))}


def reveals(text, names):
    """이름을 알리지 않고 들어 있는지만 답한다."""
    body = plain(text)
    return any(name in body for name in names)


def scan(run, source_id=None, version=None):
    """위치를 로컬에서 읽고, 좌표를 뺀 요약만 결과물로 등록한다."""
    with lock(run_dir(run)):
        guard, table = Guard(run), gazetteer(run)
        chosen = ([pick_source(guard, source_id, version)] if source_id
                  else list(guard.entries.values()))
        changes, rows = {}, []
        for entry in chosen:
            facts = gather(run, entry)
            changes[f"locations/{digest(label(entry).encode())[:16]}.json"] = facts
            row = {"source": entry["id"], "version": entry["version"]}
            found = candidates(facts["point"], table) if facts["point"] and table is not None else {}
            if found.get("withheld"):
                # 사적인 장소에 있던 때와 위치가 있었다는 사실도 요약에 남기지 않는다.
                row |= {"withheld": True}
            else:
                row |= {"taken_at": facts["taken_at"], "has_location": bool(facts["point"]), **found}
            rows.append(row)
        if not rows:
            raise WorkshopError("위치를 읽을 원본이 없습니다.")
        issue(run, changes)
        body = {"lookup": "로컬 지명 표로 찾음" if table is not None else "역지오코딩 미수행",
                "note": "후보일 뿐이다. 간판, 대화, 랜드마크와 맞을 때만 지명으로 쓴다.",
                "sources": rows}
        target = cache_dir(run, "places") / f"{cache_key(run, 'places', body)}.json"
        if not ready(target):
            write_json(target, body, new=True, mode=0o400)
        product = Guard(run).register("places", target,
                                      [scope_item(entry, [], []) for entry in chosen])
    return {"product": product["id"], "lookup": body["lookup"], "sources": len(rows)}


def parse(run, data):
    """관찰자가 근거와 대조해 적은 지명. 좌표나 사적인 장소는 받지 않는다."""
    if set(data) != {"places"} or not isinstance(data["places"], list):
        raise WorkshopError("places.json에는 places 목록만 둡니다.")
    hidden = private_names(run)
    found, keys = {}, {"place_id", "label", "level", "state", "public", "evidence"}
    for number, row in enumerate(data["places"], 1):
        where = f"지명 {number}"
        if not isinstance(row, dict) or set(row) != keys:
            raise WorkshopError(f"{where}: 필드는 {', '.join(sorted(keys))}입니다.")
        name, text = row["place_id"], row["label"]
        if not isinstance(name, str) or not re.fullmatch(r"L[0-9]{2,}", name) or name in found:
            raise WorkshopError(f"{where}: place_id는 L01처럼 겹치지 않게 적습니다.")
        if (not isinstance(text, str) or not text.strip() or not text.isprintable()
                or len(text) > 30 or re.search(r"[0-9]+\.[0-9]{3}", text)):
            raise WorkshopError(f"{where}: 표시할 이름은 30자 안이며 좌표를 넣지 않습니다.")
        if (row["level"] not in ("place", "region") or row["state"] not in ("confirmed", "held")
                or type(row["public"]) is not bool):
            raise WorkshopError(f"{where}: level, state, public 값이 다릅니다.")
        if (not isinstance(row["evidence"], list) or not row["evidence"]
                or not all(isinstance(item, str) and item.strip() for item in row["evidence"])):
            raise WorkshopError(f"{where}: 실제로 보고 들은 근거를 적어야 합니다.")
        if row["public"] and reveals(text, hidden):
            raise WorkshopError(f"{where}: 사적인 장소라 공개 지명으로 쓸 수 없습니다.")
        found[name] = row
    return found
