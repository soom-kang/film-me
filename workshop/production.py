"""단일 제작 흐름(계약 1.4)의 시작, 작업 배정, 결과 반영과 결정 기록.

1.4의 run.json은 이 모듈만 쓴다. 요청마다 그때의 원본 revision과 기준 컷의 편집 revision을 함께 적고,
이어받거나 결과를 반영할 때 같은 잠금 안에서 다시 견준다. 하나라도 다르면 요청을 만료로 표시하고 늦게 온
결과를 쓰지 않는다. 허락이나 승인을 대신 만들지 않는다. approvals에는 사용자가 채팅에서 한 말만 적는다.
"""

import contextlib
import json
import math
import os
from fractions import Fraction

from . import library, session
from .core import (
    CONTRACTS, FOUNDING, ROOT, SEAL, SINGLE, WorkshopError, file_digest, folder, inside, lock, now,
    numbered, parse_json, private_dir, read_bytes, regular, run_dir, run_record, safe_name, single,
    stable_digest, verified_fields, worded, write_json,
)

ASTRA, OPUS = session.MODEL, "claude-opus-5-6"
ROLES = {
    "director": (f"{ASTRA} xhigh", f"{OPUS} xhigh"),
    "scout": ("gemini-helium medium",),
    "close_look": ("gemini-4-neon high",),
    "audience": (f"{ASTRA} high", f"{OPUS} high"),
    "advisor": ("gpt-6.2-sol medium",),
}
NOTICE = "편집에 필요한 장면과 소리가 제작 모델 제공사에 전달될 수 있습니다."
OPEN = ("assigned", "running", "unknown")
# 다시 만들기 전에 앞선 요청이 끝났는지 볼 때 쓴다. 이전 계약의 기록도 여기에 없는 말이면 끝나지 않은 것으로 본다.
SETTLED = {"completed", "complete", "done", "succeeded", "failed", "cancelled", "canceled",
           "finished", "settled", "closed"}
KEPT = {"tasks": list, "edits": dict, "renders": dict, "attempts": list, "approvals": list,
        "expired": list, "inputs": list, "limits": dict}
BASE = "work/film-flow"


# 기록 읽고 쓰기

@contextlib.contextmanager
def ledger(run, *, owned=True, wait=False):
    """Run을 잠근 채 기록을 준다. 바뀐 원본부터 반영해 저장하고, 나머지는 끝까지 마쳤을 때만 저장한다."""
    directory = run_dir(run)
    with lock(directory, wait=wait):
        if not single(run):
            raise WorkshopError("start와 task는 v1.4 Run에서만 씁니다. 이전 Run은 원래 명령으로 이어 가세요.")
        verified_fields(run)
        record = run_record(run)[1]
        if any(not isinstance(record.get(key), kind) for key, kind in KEPT.items()):
            raise WorkshopError("run.json의 작업 기록이 없거나 형식이 다릅니다. 손으로 고치지 말고 owner가 "
                                "확인하세요.")
        if owned:
            session.resume(record["owner"])
        if refresh(run, record):
            write_json(directory / "run.json", record)
        yield record
        write_json(directory / "run.json", record)


def shape(body, required, optional=()):
    missing = set(required) - body.keys()
    extra = body.keys() - set(required) - set(optional) - {"action"}
    if missing or extra:
        raise WorkshopError(f"작업 파일: 빠진 필드 {sorted(missing)}, 지원하지 않는 필드 {len(extra)}개")


def words(value, what):
    if not isinstance(value, str) or not value.strip() or len(value) > 8000:
        raise WorkshopError(f"{what}에는 비어 있지 않은 8000자 안의 글을 적으세요.")
    return value.strip()


def spot(value, *kinds):
    """Run 폴더 아래의 pilot/A, revisions/r01, packets/이름."""
    head, _, name = value.partition("/") if isinstance(value, str) else ("", "", "")
    if head not in kinds:
        raise WorkshopError(f"폴더는 {', '.join(kinds)} 아래의 이름 하나로 적으세요.")
    return f"{head}/{numbered(name, 'r') if head == 'revisions' else safe_name(name, '폴더 이름')}"


def waiting(record):
    return [task for task in record["tasks"] if task["state"] in OPEN]


def pick(record, name):
    for task in record["tasks"]:
        if task["id"] == name:
            return task
    raise WorkshopError("그런 요청 ID가 없습니다.")


def told(task):
    """Coordinator에게 돌려줄 상태. 지시문과 파일 정보는 되풀이하지 않는다."""
    return {"task": task["id"], "role": task["role"], "state": task["state"],
            "session": task["session"], "output": task["output"], "cuts": sorted(task["cuts"]),
            "expired": task["expired"], "adopted": task["adopted"]}


def summary(record):
    return {"run": record["run"], "work": record["work"], "stage": record["stage"],
            "director": record["director"], "latest_rev": record["latest_rev"],
            "tasks": [told(task) for task in record["tasks"]],
            "edits": {place: edit.get("expired") or "current"
                      for place, edit in record["edits"].items()},
            "attempts": [{key: row.get(key) for key in ("rev", "attempt", "status", "reason")}
                         for row in record["attempts"]],
            "approvals": [{key: row[key] for key in ("approval", "pilot", "rev", "attempt")
                           if key in row} for row in record["approvals"]]}


# revision

def revision(run, entry):
    """지금 그 자리에 있는 파일의 변경 단서. 읽을 수 없으면 None이라 어떤 기록과도 같지 않다."""
    try:
        return list(library.source_revision(library.locate(run, entry["path"])))
    except (OSError, WorkshopError):
        return None


def drifted(run, book, rows):
    entries = {library.label(entry): entry for entry in book["sources"]}
    for row in rows:
        entry = entries.get(row["source"])
        if not entry or revision(run, entry) != row["revision"]:
            return f"{row['source'].split('/')[0]} 원본이 바뀌었거나 없습니다."
    return None


def laid(cut):
    """컷 위에 얹은 원본의 ID. 직접 그린 그림에는 원본이 없다."""
    rows = cut.get("overlays", [])
    return [row["source"] for row in (rows if isinstance(rows, list) else ())
            if isinstance(row, dict) and isinstance(row.get("source"), str)]


def cuts_of(run, place):
    """판에 적힌 컷마다의 편집 revision, 컷과 오버레이가 실제로 쓰는 원본의 ID와 버전, 읽은 편집."""
    home = f"{BASE}/{run}/{place}"
    edit = parse_json(read_bytes(inside(f"{home}/edit.json", home), "edit.json"), "edit.json")
    versions, loose = edit.get("sources"), edit.get("effects", [])
    sequences = edit.get("sequences")
    if (not isinstance(versions, dict) or not isinstance(loose, list) or not isinstance(sequences, list)
            or not all(isinstance(row, dict) and isinstance(row.get("cuts"), list) for row in sequences)):
        raise WorkshopError(f"{place}: edit.json의 sources, sequences나 effects 형식이 다릅니다.")
    rows, used = {}, {}
    for cut in (cut for row in sequences for cut in row["cuts"]):
        name = cut.get("id") if isinstance(cut, dict) else None
        if not isinstance(name, str) or name in rows or not isinstance(cut.get("source"), str):
            raise WorkshopError(f"{place}: 컷마다 겹치지 않는 id와 source가 필요합니다.")
        mine = {item: versions.get(item) for item in (cut["source"], *laid(cut))}
        if not all(isinstance(version, str) for version in mine.values()):
            raise WorkshopError(f"{place}: {name}이 쓰는 원본의 버전이 sources에 없습니다.")
        used |= mine
        rows[name] = stable_digest([cut, mine, [row for row in loose if isinstance(row, dict)
                                                and row.get("cut") == name]])
    return rows, used, edit


def span_of(entry, kind, raw):
    """컷이 원본에서 쓰는 구간의 원본 ms. 렌더와 같은 셈이고, 사진이거나 구간을 읽을 수 없으면 전체로 본다."""
    if not raw:
        return []
    try:
        base, zero = Fraction(entry[kind]["time_base"]), library.origin(entry)
        first, last = raw["in_pts"], raw["out_pts"]
        if (Fraction(raw["time_base"]) != base or type(first) is not int or type(last) is not int
                or first >= last):
            return "all"
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return "all"
    return [[math.floor((first * base - zero) * 1000), math.ceil((last * base - zero) * 1000)]]


def leaned(task):
    """기준 판에서 기댄 원본. 이 기록이 생기기 전에 적은 요청에는 없다."""
    return (task.get("basis") or {}).get("sources", [])


def recut(run, task):
    whole = (task.get("basis") or {}).get("edit")
    if not task["cuts"] and not whole:
        return None
    try:
        rows, _, edit = cuts_of(run, task["base"])
    except (OSError, WorkshopError):
        return "기준이 된 편집을 읽을 수 없습니다."
    if whole and stable_digest(edit) != whole:
        return "기준이 된 편집이 바뀌었습니다."
    if any(rows.get(name) != value for name, value in task["cuts"].items()):
        return "기준이 된 컷이 바뀌었습니다."
    return None


def remember(run, record, place, task=None):
    """반영하거나 렌더링한 판의 컷 revision과 원본 revision을 적는다."""
    cuts, versions, _ = cuts_of(run, place)
    book, past = library.load_book(run), record["edits"].get(place, {})
    used = [library.find(book, name, version) for name, version in versions.items()]
    record["edits"][place] = {
        "cuts": cuts, "at": now(), "task": task["id"] if task else past.get("task"),
        "sources": [{"source": library.label(entry), "revision": list(entry["revision"])}
                    for entry in used]}
    if place.startswith("revisions/"):
        record["latest_rev"] = place.partition("/")[2]


def retire(record, rows, why):
    """거둔 결정은 지우지 않고 까닭과 함께 expired로 옮긴다."""
    gone = list(rows)
    record["expired"] += [{**row, "reason": why, "expired_at": now()} for row in gone]
    record["approvals"] = [row for row in record["approvals"] if row not in gone]


def retract(record, place, why):
    """바뀐 원본을 쓴 판과 그 뒤의 결정만 거둔다. 고른 시안이면 방향부터, 본편이면 그 판의 승인부터다."""
    kind, name = place.split("/")
    rows = record["approvals"]
    if kind == "pilot":
        if any(row["approval"] == 1 and row["pilot"] == name for row in rows):
            retire(record, rows, why)
            record["stage"] = "pilot"
        return
    retire(record, [row for row in rows if row.get("rev") == name], why)
    if name == record["latest_rev"]:
        record["stage"] = "edit"


def abandoned(run, record):
    """출력하던 프로세스가 없어졌는데 running으로 남은 기록. 출력 중이면 deliver의 잠금이 잡혀 있다."""
    left = [row for row in record["attempts"] if row["status"] == "running"]
    if left:
        try:
            with lock(private_dir(run, "deliver")):
                for row in left:
                    row |= {"status": "failed", "reason": "출력을 끝내기 전에 멈췄습니다.", "ended_at": now()}
        except WorkshopError:
            return False
    return bool(left)


def refresh(run, record):
    """원본과 기준 컷을 다시 보고 어긋난 요청, 판, 결정을 만료시킨다. 무관한 것은 그대로 둔다."""
    changed = abandoned(run, record)
    if record["stage"] == "done" or not (record["tasks"] or record["edits"]):
        return changed
    book = library.load_book(run)
    for task in waiting(record):
        rows = [*task["inputs"], *(row for row in leaned(task) if row["revision"])]
        why = None if task["expired"] else drifted(run, book, rows) or recut(run, task)
        if why:
            task["expired"], changed = why, True
    for place, edit in record["edits"].items():
        why = None if edit.get("expired") else drifted(run, book, edit["sources"])
        if why:
            edit["expired"], changed = why, True
            retract(record, place, why)
    return changed


# 시작과 다시 만들기

def busy(directory, record):
    """끝났는지 알 수 없는 요청이나 출력이 있으면 그 까닭. 모르는 상태는 끝난 것으로 치지 않는다."""
    for key, field in (("tasks", "state"), ("attempts", "status")):
        rows = record.get(key, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            return "작업 기록을 읽을 수 없습니다."
        if any(str(row.get(field, row.get("status"))).casefold() not in SETTLED for row in rows):
            return "끝나지 않았거나 상태를 모르는 요청이 있습니다. 완료나 취소를 먼저 기록하세요."
    if os.path.lexists(directory / ".workshop.lock"):
        with lock(directory):
            pass
    return None


def lineage(run, old):
    """다시 만들 작품의 키. 같은 작품의 어느 Run에도 끝나지 않은 요청이 없어야 한다."""
    old = safe_name(old, "RUN_ID")
    if old.casefold() == run.casefold():
        raise WorkshopError("다시 만들 때는 새 Run ID가 필요합니다.")
    record, key = run_record(old)[1], old
    if record.get("workshop_contract") == SINGLE:
        verified_fields(old)
        key = record["work"]
    siblings_idle(run, key, old)
    return key


def siblings_idle(run, key, old=None):
    """생성과 새 배정을 같은 상위 잠금으로 직렬화한다. 현재 Run의 잠금은 다시 잡지 않는다."""
    for directory in sorted(inside(BASE, BASE).iterdir()):
        if directory.name.casefold() == run.casefold():
            continue
        if directory.is_symlink() or not os.path.lexists(directory / "run.json"):
            continue
        try:
            record = run_record(directory.name)[1]
        except WorkshopError:
            if directory.name in (old, key):
                raise
            continue
        if directory.name in (old, key) or record.get("work") == key:
            if why := busy(directory, record):
                raise WorkshopError(f"{directory.name}: {why}")


def create(run, lead, key, old):
    """계약, owner, 작업공간, 작품 키를 한 번 적는다. run.json을 놓아야 만들어진 것이다."""
    owner = lead["orca_session"]
    if not worded(owner):
        raise WorkshopError("Orca 채팅 번호가 너무 길어 기록할 수 없습니다.")
    home = folder(f"{BASE}/{run}")
    inner = os.listdir(home / "private") if (home / "private").is_dir() else []
    names = [name for name in os.listdir(home) if name not in ("brief.md", "private")]
    if any(not name.startswith(".") for name in names) or any(
            name != SEAL and not name.startswith(".") for name in inner):
        raise WorkshopError("이미 다른 자료가 있는 Run 폴더입니다. 새 Run ID를 쓰세요.")
    seal = {"run": run, **CONTRACTS[SINGLE],
            **dict(zip(FOUNDING, (owner, str(ROOT), key), strict=True))}
    mark = private_dir(run) / SEAL
    if not os.path.lexists(mark):
        write_json(mark, seal, new=True, mode=0o400)
    elif parse_json(read_bytes(mark, "계약 표시"), "계약 표시") != seal:
        raise WorkshopError("시작하다 멈춘 Run의 기록이 지금 요청과 다릅니다. 새 Run ID를 쓰세요.")
    note = run_dir(old) / "brief.md" if old else None
    if note and note.is_file() and not os.path.lexists(home / "brief.md"):
        # 다시 만들 때는 연출 메모만 옮긴다. 승인, 배정, 동결본은 옮기지 않는다.
        with open(home / "brief.md", "xb") as file:
            file.write(read_bytes(note, "brief.md"))
    write_json(home / "run.json", seal | {
        "restart_of": old, "started_at": now(), "noticed_at": None, "stage": "prepare",
        "director": None, "latest_rev": None, "inputs": [],
        "limits": {"sources": [], "models": [], "external": True}, "tasks": [], "edits": {},
        "renders": {}, "attempts": [], "approvals": [], "expired": []}, new=True)


def start(run, paths, old=None):
    """새 작품을 만들고 지정한 촬영분을 연다. 이미 만든 1.4 작품이면 다시 연결하고 아무것도 재발송하지 않는다."""
    run, wanted = safe_name(run, "RUN_ID"), list(paths)
    old = safe_name(old, "RUN_ID") if old else None
    with lock(folder(BASE)):
        known = os.path.lexists(inside(f"{BASE}/{run}", BASE) / "run.json")
        if known:
            if not single(run):
                raise WorkshopError("이전 계약의 Run입니다. 원래 명령으로 이어 가거나, 새로 만들려면 새 Run ID와 "
                                    "--restart를 쓰세요.")
            verified_fields(run)
            record = run_record(run)[1]
            session.resume(record["owner"])
            if old and record.get("restart_of") != old:
                raise WorkshopError("이 Run을 시작할 때 적은 --restart와 다릅니다.")
        else:
            key = lineage(run, old) if old else run
            if not wanted and old:
                past = run_record(old)[1]
                wanted = past["inputs"] if past.get("workshop_contract") == SINGLE else []
            if not wanted:
                raise WorkshopError("어느 촬영분을 쓸지 파일이나 폴더를 적으세요.")
            create(run, session.coordinator(), key, old)
    # open_inputs가 스스로 Run을 잠그므로 여기서는 잠그지 않는다.
    opened = library.open_inputs(run, wanted) if wanted else {}
    unread = {row["path"] for row in opened.get("ask", ())}
    with ledger(run) as record:
        record["inputs"] = list(dict.fromkeys(
            [*record["inputs"], *(path for path in wanted if path not in unread)]))
        notice = {} if record["noticed_at"] else {"notice": NOTICE}
        record["noticed_at"] = record["noticed_at"] or now()
        return summary(record) | {"resumed": known, "inputs": opened, **notice}


# 작업 배정

def ranges(value, where):
    """배정할 구간. 원본 ms의 [시작, 끝) 목록이거나 그 줄기 전체인 "all"이다."""
    if value is None:
        return []
    if value == "all":
        return value
    if not isinstance(value, list) or not all(
            isinstance(row, list) and len(row) == 2 and all(type(n) is int for n in row)
            and row[0] < row[1] for row in value):
        raise WorkshopError(f"{where}: 구간은 [[시작 ms, 끝 ms]] 목록이나 \"all\"로 적으세요.")
    return value


def source_scope(rows):
    """같은 판이라도 화면과 소리의 구간은 합치지 않는다. 교체한 원본의 옛 판은 쓸 수 없다."""
    from .guard import merge
    result = {}
    for row in rows:
        if row["revision"] is None:
            continue
        given = result.setdefault(row["source"], {"picture": [], "sound": []})
        for kind in given:
            past, more = given[kind], ranges(row[kind], kind)
            given[kind] = "all" if "all" in (past, more) else merge(past + more)
    return result


def pilot_basis(task):
    """관찰과 비교본 양쪽에서 대조할 배정 근거. 완성한 두 편집의 컷 선택은 서로 달라도 된다."""
    return {"scope": source_scope(task["inputs"]),
            "revisions": {row["source"]: row["revision"] for row in task["inputs"]},
            "base": task["base"], "cuts": task["cuts"], "basis": task.get("basis")}


def meets(first, second):
    if not first or not second:
        return False
    return "all" in (first, second) or any(a < d and c < b for a, b in first for c, d in second)


def barred(limits, entry, given):
    """사용자가 쓰지 말라고 한 원본이나 구간이 배정에 들었는지."""
    return any(item["source"] == entry["id"] and meets(item["ranges"], given[kind])
               for item in limits["sources"] for kind in ("picture", "sound"))


def materials(run, record, rows):
    """맡길 원본 구간과 지금의 revision. 폴더 전체를 넘기지 않도록 원본마다 화면과 소리를 따로 적는다."""
    if not isinstance(rows, list):
        raise WorkshopError("sources는 목록이어야 합니다.")
    book, entries, result = library.load_book(run), [], []
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get("source"), str)
                or row.keys() - {"source", "version", "picture", "sound"}):
            raise WorkshopError("sources에는 source, version, picture, sound만 적으세요.")
        entry = library.find(book, row["source"], row.get("version"))
        given = {kind: ranges(row.get(kind), entry["id"]) for kind in ("picture", "sound")}
        if not any(given.values()):
            raise WorkshopError(f"{entry['id']}: 필요한 화면이나 소리 구간을 적으세요.")
        if barred(record["limits"], entry, given):
            raise WorkshopError(f"{entry['id']}: 사용자가 쓰지 말라고 한 구간입니다. 빼고 맡기세요.")
        name = library.label(entry)
        if any(item["source"] == name for item in result):
            raise WorkshopError(f"{entry['id']}: 같은 원본의 구간은 한 항목에 모으세요.")
        entries.append(entry)
        result.append({"source": name, **given, "revision": list(entry["revision"])})
    library.assert_current(run, entries)
    return result


def cut_media(book, versions, cut):
    """기준 판과 관찰할 편집을 똑같은 원본 구간으로 읽는다. 오버레이는 화면 전체가 필요하다."""
    def source(name):
        return library.find(book, name, versions[name])

    entry = source(cut["source"])
    spans = {"picture": span_of(entry, "video", cut.get("video")),
             "sound": span_of(entry, "audio", cut.get("audio"))}
    if not any(spans.values()):
        spans = {"picture": "all", "sound": "all"}
    yield entry, spans
    for name in laid(cut):
        yield source(name), {"picture": "all", "sound": []}


def grounds(run, record, base, names, inputs):
    """기준 판에서 이 요청이 기대는 컷과 원본. cuts를 적지 않았으면 판 전체다.

    만료와 제한을 볼 때만 쓰고, 맡길 자료인 inputs에는 더하지 않는다. 같은 원본의 새 버전을 sources로 함께
    맡겼으면 옛 버전이 바뀐 것은 이미 아는 일이므로 새 버전만 지켜본다.
    """
    rows, versions, edit = cuts_of(run, base)
    if not all(isinstance(item, str) and item in rows for item in names):
        raise WorkshopError("기준 판에 없는 컷이 있습니다.")
    book, found, entries = library.load_book(run), {}, []
    given = {item["source"].split("/")[0]: item["source"] for item in inputs}
    for cut in (cut for row in edit["sequences"] for cut in row["cuts"]):
        if names and cut["id"] not in names:
            continue
        for entry, spans in cut_media(book, versions, cut):
            if barred(record["limits"], entry, spans):
                raise WorkshopError(f"기준 판의 {cut['id']}: 사용자가 쓰지 말라고 한 원본이나 구간입니다. 쓸 수 "
                                    "있는 컷만 cuts에 적어 맡기세요.")
            name = library.label(entry)
            if name not in found:
                renewed = given.get(entry["id"], name) != name
                found[name] = {"source": name, "picture": [], "sound": [],
                               "revision": None if renewed else list(entry["revision"])}
                entries += [] if renewed else [entry]
            for kind, span in spans.items():
                past = found[name][kind]
                found[name][kind] = "all" if "all" in (past, span) else past + span
    if left := library.outdated(run, entries):
        raise WorkshopError(f"기준 판이 쓴 원본이 바뀌었거나 없습니다: "
                            f"{', '.join(name.split('/')[0] for name, _ in left)}. start로 다시 연 새 버전을 "
                            "sources에 함께 적거나, 이 원본을 쓰지 않는 컷만 cuts에 적으세요.")
    return ({item: rows[item] for item in names},
            {"edit": None if names else stable_digest(edit), "sources": list(found.values())})


def leading(record):
    """지금 감독의 모델. 따로 적기 전의 기록이면 그 세션이 마지막으로 맡은 감독 요청에서 읽는다."""
    if not record["director"]:
        return None
    return record.get("director_model") or next(
        (task["model"] for task in reversed(record["tasks"])
         if task["role"] == "director" and task["session"] == record["director"]), None)


def transport(limits, model, skip):
    """최초 관찰과 이후의 배정에 같은 전송 제한을 적용한다."""
    if limits["external"] is not True:
        raise WorkshopError(f"사용자가 외부 전송을 금지했습니다. {skip}")
    if not {model, model.split()[0]}.isdisjoint(limits["models"]):
        raise WorkshopError(f"사용자가 쓰지 말라고 한 모델입니다. {skip}")


def staffed(record, role, model, asked):
    """v7 역할 표와 사용자가 둔 제한. 표에 없는 모델은 사용자가 따로 요청한 말이 있어야 쓴다."""
    skip = ("가능한 로컬 준비까지만 하고 사용자에게 알리세요." if role == "director"
            else "이 역할은 생략하고 진행하세요.")
    transport(record["limits"], model, skip)
    lead = leading(record)
    if model not in ROLES[role] and not asked and not (role == "director" and model == lead):
        raise WorkshopError(f"{role}의 모델은 {', '.join(ROLES[role])}입니다. 자동으로 바꾸지 않습니다. 사용자가 "
                            "다른 모델을 요청했으면 그 말을 user_request에 적으세요.")
    if role == "audience" and not asked:
        if not record["director"] or (lead and lead.split()[0] == model.split()[0]):
            raise WorkshopError("Audience는 감독을 정한 뒤 감독과 다른 모델에게만 맡깁니다.")


def directed(record, place, model, worker, asked):
    """감독에게 맡길 폴더와 세션. 방향을 고르기 전에는 시안만, 고른 뒤에는 같은 모델과 세션만 쓴다."""
    chosen = record["director"]
    if place.startswith("revisions/") and not any(row["approval"] == 1 for row in record["approvals"]):
        raise WorkshopError("본편은 사용자가 시안을 고른 뒤에 맡깁니다.")
    if chosen:
        if not asked and (worker not in (None, chosen) or leading(record) not in (None, model)):
            raise WorkshopError("고른 감독의 세션이나 모델이 아닙니다. 사용자가 감독 교체를 요청했으면 그 말을 "
                                "user_request에 적으세요.")
        return worker if asked else chosen
    # 만료한 요청과 시안은 비교에 쓸 수 없으므로 세지 않는다. 그 자리는 새 시안으로 채울 수 있다.
    others = {task["output"] for task in record["tasks"] if task["role"] == "director"
              and task["output"] != place and not task["expired"]
              and (task["state"] in OPEN or (task["adopted"] and not record["edits"].get(
                  task["output"], {}).get("expired")))}
    if len(others) > 1 and not asked:
        raise WorkshopError("비교할 시안은 두 편까지입니다. 사용자가 더 요청했으면 그 말을 user_request에 "
                            "적으세요.")
    return worker


def appoint(record, session, model, why):
    """감독의 세션과 모델을 함께 적는다. 앞선 교체 요청과 다른 세션이 하던 본편은 뒤늦게 반영하지 않는다."""
    record["director"], record["director_model"] = session, model
    for task in waiting(record):
        task["takes_over"] = False
        if task["output"].startswith("revisions/") and task["session"] != session:
            task["expired"] = task["expired"] or why


def seat(record, task):
    """사용자가 요청한 감독 교체는 새 세션을 확인했을 때 한 번만 적는다."""
    if task["takes_over"] and task["session"] and not task["expired"]:
        appoint(record, task["session"], task["model"], "사용자의 요청으로 감독이 바뀌었습니다.")


def free(record, place, worker, base, cuts, mine=None):
    """끝나지 않은 요청이 맡은 폴더, 세션, 컷을 다시 맡기지 않는다. 만료했거나 상태를 몰라도 마찬가지다."""
    for task in waiting(record):
        if task is mine:
            continue
        if (task["output"].casefold() == place.casefold() or (worker and task["session"] == worker)
                or (base and task["base"] == base and not cuts.keys().isdisjoint(task["cuts"]))):
            raise WorkshopError(f"끝나지 않은 요청 {task['id']}이 같은 폴더, 세션이나 컷을 맡고 있습니다. 실제 "
                                "완료나 취소를 기록한 뒤 새 ID로 맡기세요.")


def assign(run, record, body):
    """요청 하나를 적는다. 같은 요청이 이미 있으면 다시 연결만 하고 send는 거짓이다."""
    shape(body, {"id", "role", "model", "instructions"},
          {"session", "dispatch", "output", "base", "cuts", "sources", "user_request"})
    name = safe_name(body["id"], "요청 ID")
    mark = stable_digest({key: value for key, value in body.items()
                          if key not in ("action", "id", "session", "dispatch")})
    for task in record["tasks"]:
        if task["id"].casefold() == name.casefold() and task["request"] != mark:
            raise WorkshopError("이미 쓴 요청 ID입니다. 바뀐 작업은 새 ID로 맡기세요.")
        if task["id"] == name or (task["state"] in OPEN and task["request"] == mark):
            if task["session"] and body.get("session") not in (None, task["session"]):
                raise WorkshopError(f"요청 {task['id']}을 맡은 세션이 아닙니다. 같은 요청으로 이어받지 않습니다.")
            return told(task) | {"send": False}
    if record["stage"] == "done":
        raise WorkshopError("완료한 작품입니다. 다시 만들려면 새 Run ID와 start --restart를 쓰세요.")
    siblings_idle(run, record["work"])
    role, model, worker = body["role"], body["model"], body.get("session")
    if role not in tuple(ROLES) or not worded(model) or any(
            body.get(key) is not None and not worded(body[key]) for key in ("session", "dispatch")):
        raise WorkshopError(f"role은 {', '.join(ROLES)} 가운데 하나이고 model, session, dispatch는 실제 "
                            "값이어야 합니다.")
    asked = words(body["user_request"], "user_request") if "user_request" in body else None
    staffed(record, role, model, asked)
    if role == "director":
        place = spot(body.get("output"), "pilot", "revisions")
        worker = directed(record, place, model, worker, asked)
        if os.path.lexists(run_dir(run) / "private/renders" / place):
            raise WorkshopError("이미 영상을 만든 판입니다. 고칠 내용은 새 폴더에 맡기세요.")
    else:
        place = spot(body.get("output", f"packets/{name}"), "packets")
    base = spot(body["base"], "pilot", "revisions") if "base" in body else None
    names, cuts, basis = body.get("cuts", []), {}, None
    if not isinstance(names, list) or (names and not base):
        raise WorkshopError("cuts는 base에 적은 판의 컷 id 목록입니다.")
    if base and base.casefold() == place.casefold():
        raise WorkshopError("기준 판과 결과 폴더가 같으면 늦게 온 결과를 가릴 수 없습니다. 새 폴더에 맡기거나 "
                            "base를 빼고 sources를 적으세요.")
    inputs = materials(run, record, body.get("sources", []))
    if not inputs and not base:
        raise WorkshopError("맡길 sources나 base가 필요합니다.")
    if base:
        cuts, basis = grounds(run, record, base, names, inputs)
    free(record, place, worker, base, cuts)
    folder(f"{BASE}/{run}/{place}")
    task = {"id": name, "role": role, "model": model, "session": worker,
            "dispatch": body.get("dispatch"), "output": place, "base": base, "cuts": cuts,
            "basis": basis, "inputs": inputs, "instructions": words(body["instructions"], "instructions"),
            "user_request": asked, "request": mark, "state": "assigned", "expired": None,
            "adopted": None, "outputs": [], "at": now(), "ended_at": None,
            "takes_over": bool(role == "director" and asked and record["director"]
                               and (worker, model) != (record["director"], leading(record)))}
    if task["takes_over"]:
        for past in waiting(record):
            past["takes_over"] = False
    if place.startswith("pilot/"):
        # 배정이 겹친 시안만 비교한다. 먼저 끝난 쪽도 상대 요청 ID로 찾을 수 있게 새 요청에만 적는다.
        task["pilot_peers"] = [past["id"] for past in waiting(record)
                               if past["output"].startswith("pilot/") and not past["expired"]]
    if place.startswith("revisions/"):
        retire(record, [row for row in record["approvals"] if row["approval"] != 1],
               "새 본편 편집을 시작했습니다.")
        for past in waiting(record):
            if past["output"].startswith("revisions/"):
                past["expired"] = "다음 편집에 자리를 넘긴 요청입니다."
                past["takes_over"] = False
        record["active_edit"] = name
    record["tasks"].append(task)
    seat(record, task)
    if role == "director":
        record["stage"] = "pilot" if place.startswith("pilot/") else "edit"
    return told(task) | {"send": True, "inputs": [
        {key: item[key] for key in ("source", "picture", "sound")} for item in inputs]}


def connect(record, task, body):
    """Orca가 알려 준 세션과 Dispatch는 한 번만 적는다. 다른 값이면 같은 요청으로 보지 않는다."""
    for key in ("session", "dispatch"):
        value = body.get(key)
        if value is None:
            continue
        if not worded(value) or task[key] not in (None, value):
            raise WorkshopError(f"이 요청에 적힌 {key}과 다릅니다. 같은 요청으로 이어받지 않습니다.")
        if key == "session" and task[key] is None:
            free(record, task["output"], value, None, {}, mine=task)
        task[key] = value
    seat(record, task)


def audio_route(task, tool):
    """Coordinator가 바로 이 세션에서 확인한 음성 입력 도구 이름. 도구를 실행하거나 청취를 증명하지 않는다."""
    role, model = task["role"], task["model"]
    if (not worded(tool) or not session.SESSION.fullmatch(tool) or not task["session"]
            or role not in ("director", "audience", "scout", "close_look")
            or model not in ROLES[role] or model.split()[0] == OPUS
            or task["output"].startswith("pilot/")):
        raise WorkshopError("이 요청과 세션에 확인된 소리 입력 도구가 없습니다. --audio 없이 관찰하세요.")


def update(run, record, body):
    """보낸 뒤 확인한 세션과 상태. 상태를 모르면 unknown으로 두며, 그동안 다시 맡기지 않는다."""
    shape(body, {"id"}, {"state", "session", "dispatch", "audio_tool"})
    task, state = pick(record, body["id"]), body.get("state", "running")
    if task["state"] not in OPEN:
        return told(task)
    if state not in OPEN:
        raise WorkshopError(f"update의 state는 {', '.join(OPEN)}입니다. 끝난 요청은 result나 cancel로 적으세요.")
    connect(record, task, body)
    if body.get("audio_tool") is not None:
        if state == "unknown" or task["expired"] or body.get("session") != task["session"]:
            raise WorkshopError("audio_tool은 진행 상태와 실제 session을 함께 확인한 요청에만 적습니다.")
        audio_route(task, body["audio_tool"])
        task["audio_tool"] = body["audio_tool"]
    elif state == "unknown" or "audio_tool" in body:
        task.pop("audio_tool", None)
    task["state"] = state
    return told(task)


def finish(task, state, adopted):
    task |= {"state": state, "adopted": adopted, "ended_at": now()}
    return told(task)


def result(run, record, body):
    """끝난 요청의 결과를 반영한다. 이미 닫았거나 만료한 요청의 결과는 상태만 적고 쓰지 않는다."""
    shape(body, {"id", "state"}, {"session", "dispatch", "outputs"})
    task, outputs = pick(record, body["id"]), body.get("outputs", [])
    if task["state"] not in OPEN:
        return told(task)
    if body["state"] not in ("completed", "failed") or not isinstance(outputs, list):
        raise WorkshopError("result의 state는 completed나 failed이고 outputs는 목록이어야 합니다.")
    connect(record, task, body)
    # ledger가 이 잠금 안에서 원본과 기준 컷을 방금 다시 견줬다.
    if body["state"] == "failed" or task["expired"]:
        return finish(task, body["state"], False)
    if not task["session"]:
        raise WorkshopError("결과를 낸 실제 세션을 적으세요.")
    home = f"{BASE}/{run}/{task['output']}"
    files = [regular(inside(f"{home}/{name}", home), "결과") for name in outputs]
    if task["role"] == "director":
        remember(run, record, task["output"], task)
    task["outputs"] = [path.relative_to(ROOT).as_posix() for path in files]
    return finish(task, "completed", True)


def cancel(run, record, body):
    """Orca에서 멈춘 것을 확인한 요청만 닫는다."""
    shape(body, {"id", "reason"})
    task, reason = pick(record, body["id"]), words(body["reason"], "reason")
    if task["state"] not in OPEN:
        return told(task)
    task["reason"] = reason
    return finish(task, "cancelled", False)


def limit(run, record, body):
    """사용자가 정한 제한 전체를 바꿔 적고, 이미 보낸 요청 가운데 어긋나는 것을 알린다."""
    shape(body, {"sources", "models", "external"})
    rows, book = [], library.load_book(run)
    if (not isinstance(body["sources"], list) or type(body["external"]) is not bool
            or not isinstance(body["models"], list) or not worded(*body["models"])):
        raise WorkshopError("limits에는 sources와 models 목록, external의 true나 false를 적으세요.")
    for item in body["sources"]:
        if (not isinstance(item, dict) or item.keys() - {"source", "ranges"}
                or not isinstance(item.get("source"), str)):
            raise WorkshopError("limits의 sources에는 source와 ranges만 적으세요.")
        library.find(book, item["source"])
        rows.append({"source": item["source"],
                     "ranges": ranges(item.get("ranges", "all"), item["source"]) or "all"})
    limits = {"sources": rows, "models": body["models"], "external": body["external"]}
    record["limits"], hit = limits, []
    for task in waiting(record):
        banned = not {task["model"], task["model"].split()[0]}.isdisjoint(limits["models"])
        if banned or not limits["external"] or any(
                barred(limits, {"id": item["source"].split("/")[0]}, item)
                for item in [*task["inputs"], *leaned(task)]):
            hit.append(task["id"])
    return {"limits": limits, "stop_and_cancel": hit}


# 사용자의 결정

def shown(record, place):
    """사용자에게 보여 준 그대로인 판만 결정에 묶고, 그 판을 만든 요청을 준다."""
    edit = record["edits"].get(place)
    if place not in record["renders"] or not edit:
        raise WorkshopError(f"{place}: 아직 만들어 보여 준 영상이 없습니다.")
    if edit.get("expired"):
        raise WorkshopError(f"{place}: {edit['expired']} 바뀐 자료로 다시 만들어 보여 주세요.")
    maker = next((task for task in reversed(record["tasks"]) if task["role"] == "director"
                  and task["output"] == place), None)
    if not maker or not maker["adopted"]:
        # 만료하거나 취소한 요청이 남긴 편집은 렌더링했더라도 결정에 쓰지 않는다.
        raise WorkshopError(f"{place}: 이 판을 마지막으로 맡은 감독의 결과가 반영되지 않았습니다. result를 먼저 "
                            "적거나 새로 맡기세요.")
    return maker


def direction(run, record, value, said):
    place = spot(value, "pilot")
    maker = shown(record, place)
    retire(record, record["approvals"], "사용자가 방향을 다시 골랐습니다.")
    record["active_edit"] = None
    for past in waiting(record):
        if past["output"].startswith("revisions/"):
            past["expired"] = "사용자가 방향을 다시 골랐습니다."
    appoint(record, maker["session"], maker["model"], "사용자가 방향을 다시 골랐습니다.")
    record["stage"] = "edit"
    return {"approval": 1, "pilot": place.partition("/")[2], "session": maker["session"], **said}


def require_active(record, maker):
    if maker["output"].startswith("revisions/") and (
            maker["id"] != record.get("active_edit") or maker["session"] != record["director"]
            or maker["model"] != leading(record)):
        raise WorkshopError("지금 고른 감독과 방향으로 맡긴 최신 편집이 아닙니다.")


def screening(run, record, value, said):
    place = spot(value, "revisions")
    maker = shown(record, place)
    require_active(record, maker)
    if not any(row["approval"] == 1 for row in record["approvals"]):
        raise WorkshopError("바뀐 자료로 다시 만든 시안의 방향부터 사용자에게 확인하세요.")
    home, rev = private_dir(run) / "renders" / place, place.partition("/")[2]
    row = {"approval": 2, "rev": rev, **said,
           "preview_sha256": file_digest(regular(home / "preview.mp4", "시사본")),
           "binding_sha256": file_digest(regular(home / "binding.json", "시사본 기록"))}
    retire(record, [past for past in record["approvals"] if past["approval"] != 1],
           "사용자가 새 시사본을 승인했습니다.")
    record["stage"] = "master"
    return row


def acceptance(run, record, value, said):
    rev, _, attempt = value.partition("/") if isinstance(value, str) else ("", "", "")
    rev, attempt = numbered(rev, "r"), numbered(attempt, "a")
    made = next((row for row in record["attempts"] if (row["rev"], row["attempt"]) == (rev, attempt)),
                None)
    if not made or made["status"] != "succeeded":
        raise WorkshopError("끝까지 만든 납품본이 아닙니다.")
    consent = next((row for row in reversed(record["approvals"]) if row["approval"] == 2), None)
    if not consent or consent["rev"] != rev:
        raise WorkshopError("이 납품본의 시사본 승인이 더는 유효하지 않습니다. 새 시사본부터 보여 주세요.")
    sealed = consent.get("binding_sha256")
    if made.get("binding_sha256") not in (None, sealed):
        raise WorkshopError("지금 승인한 시사본으로 만든 납품본이 아닙니다. 다음 attempt로 다시 출력하세요.")
    if [row for row in record["attempts"] if row["rev"] == rev and row["status"] == "succeeded"][-1] is not made:
        raise WorkshopError("더 나중에 만든 납품본이 있습니다. 가장 최근 납품본을 보여 주고 다시 확인하세요.")
    result = made["result"]
    path = f"output/film-flow/{run}/{rev}/{attempt}/master.mp4"
    movie = regular(inside(path, "output/film-flow"), "납품본")
    if result["file"] != path or result["master_sha256"] != file_digest(movie):
        raise WorkshopError("출력 뒤 납품본이 바뀌었습니다. 새 attempt로 출력하세요.")
    record["stage"] = "done"
    return {"approval": 3, "rev": rev, "attempt": attempt, "path": path,
            "master_sha256": result["master_sha256"],
            "binding_sha256": sealed, **said}


DECISIONS = {"direction": direction, "preview": screening, "final": acceptance}


def decide(run, record, body):
    """사용자가 채팅에서 한 결정. text에는 사용자의 말을 그대로 옮긴다. 말이 없으면 적지 않는다."""
    shape(body, {"decision", "output", "text"})
    if body["decision"] not in tuple(DECISIONS):
        raise WorkshopError(f"decision은 {', '.join(DECISIONS)} 가운데 하나입니다.")
    if record["stage"] == "done":
        raise WorkshopError("이미 납품본을 수락한 작품입니다.")
    said = {"text": words(body["text"], "text"), "at": now()}
    row = DECISIONS[body["decision"]](run, record, body["output"], said)
    record["approvals"].append(row)
    return {"decision": body["decision"], "stage": record["stage"], "director": record["director"]}


ACTIONS = {"assign": assign, "update": update, "result": result, "cancel": cancel, "limits": limit,
           "decide": decide}


def task(run, file=None):
    """작업 파일 하나를 처리한다. 파일을 빼면 바뀐 원본만 반영하고 지금 상태를 돌려준다."""
    run, body = safe_name(run, "RUN_ID"), None
    if file:
        # 작업자가 쓰는 폴더의 파일은 요청으로 받지 않는다.
        path = inside(file, f"{BASE}/{run}/tasks")
        body = parse_json(read_bytes(path, "작업 파일"), "작업 파일")
        if body.get("action") not in tuple(ACTIONS):
            raise WorkshopError(f"action은 {', '.join(ACTIONS)} 가운데 하나입니다.")
    outer = lock(folder(BASE), wait=True) if body and body["action"] == "assign" else contextlib.nullcontext()
    with outer, ledger(run) as record:
        return ACTIONS[body["action"]](run, record, body) if body else summary(record)


def note(run, file, name):
    """맡긴 요청의 글을 등록한다. 역할, 세션, 기준 컷은 배정 기록에서만 읽고 다시 묻지 않는다."""
    from . import adopt  # 이전 계약의 보호 모듈까지 읽으므로 쓸 때 불러온다.
    if not name:
        raise WorkshopError("--request에 글을 맡긴 요청 ID를 적으세요.")
    with ledger(run) as record:
        task = pick(record, name)
        if task["expired"] or task["state"] == "cancelled" or not task["session"]:
            raise WorkshopError("만료했거나 취소한 요청, 또는 담당 세션을 모르는 요청의 글은 쓰지 않습니다.")
    # adopt가 스스로 Run을 잠그고 원본과 컷의 revision을 다시 묶는다.
    return adopt.note(run, file, request=task["id"], role=task["role"], session=task["session"],
                      cuts=[f"{task['base'].partition('/')[2]}/{cut}" for cut in sorted(task["cuts"])])


# 렌더 결과

def deliver(run, rev, attempt, make):
    """승인한 시사본을 새 파일로 출력하고 실행 기록을 남긴다. 실패해도 앞선 파일과 편집은 그대로다."""
    run, rev, attempt = safe_name(run, "RUN_ID"), numbered(rev, "r"), numbered(attempt, "a")
    with ledger(run):
        pass  # 앞서 멈춘 출력이 있으면 여기서 실패로 닫힌다.
    with lock(private_dir(run, "deliver")):
        with lock(folder(BASE), wait=True), ledger(run) as record:
            siblings_idle(run, record["work"])
            if record["stage"] != "master":
                raise WorkshopError("지금 출력할 수 있는 시사본 승인이 없습니다.")
            consent = next((row for row in reversed(record["approvals"]) if row["approval"] == 2), None)
            if not consent or consent["rev"] != rev:
                raise WorkshopError("사용자가 승인한 시사본이 아닙니다. 시사본을 보여 주고 decide로 적으세요.")
            if any((row["rev"], row["attempt"]) == (rev, attempt) for row in record["attempts"]):
                raise WorkshopError("이미 쓴 attempt입니다. 다음 번호를 쓰세요.")
            record["attempts"].append({
                "rev": rev, "attempt": attempt, "path": f"output/film-flow/{run}/{rev}/{attempt}",
                "binding_sha256": consent.get("binding_sha256"), "status": "running", "at": now()})
        try:
            made = make()
        except BaseException as error:
            why = str(error) if isinstance(error, WorkshopError) else type(error).__name__
            with contextlib.suppress(WorkshopError, OSError):
                conclude(run, rev, attempt, status="failed", reason=why)
            raise
        conclude(run, rev, attempt, status="succeeded",
                 result=json.loads(json.dumps(made, default=str)))
    return made


def conclude(run, rev, attempt, **fields):
    with ledger(run, wait=True) as record:
        row = next(row for row in record["attempts"] if (row["rev"], row["attempt"]) == (rev, attempt))
        row |= {**fields, "ended_at": now()}
