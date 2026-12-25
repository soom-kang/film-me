"""모델 세션이 배정 폴더에 적은 판단과 글을 확인하고 로컬 분석이나 결과물로 받아들인다.

계약 1.4에서는 사람 찾기, 전달본 정리, 사용자 확인 없이 적은 값만 발행한다. 글은 작업 요청 하나에 묶는다.
"""

import re

from . import orientation, place, sync
from .core import (
    ROOT, WorkshopError, confirm, digest, file_digest, inside, issue, lock, now, only_user,
    parse_json, private_dir, publish, read_bytes, ready, run_dir, safe_name, scratch, single,
    stable_digest, study, worded, write_json,
)
from .guard import (
    Guard, extent, holds_place, join_scope, overlap, pick_source, received, subtract, track_file,
)
from .library import assert_current, find, label, load_book, source_path
from .render import edit_folder
from .sight import reface

NOTES = ("moments.md", "story.md", "notes.md", "audience.md")
# 1.4에서 작업을 배정할 때 쓰는 지시문
BRIEF = "brief.md"


def read_note(run, file, name):
    base = f"work/film-flow/{safe_name(run, 'RUN_ID')}"
    # 1.4에는 packet이 없으므로 Run 폴더 바로 아래에 둔 것도 읽는다.
    path = inside(file, f"{base}/packets", f"{base}/pilot", f"{base}/revisions",
                  *([f"{base}/{name}"] if single(run) else []))
    if "frozen" in path.parts or path.name != name:
        raise WorkshopError(f"배정 폴더 안의 {name}만 읽습니다.")
    return parse_json(read_bytes(path, name), name)


def headings(book, rows):
    """적은 원본마다의 항목과 방향 구간. 같은 원본을 두 번 적으면 멈춘다."""
    entries, found = {}, {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"source", "version", "spans"}:
            raise WorkshopError("orientation.json의 원본마다 source, version, spans가 필요합니다.")
        entry = find(book, row["source"], row["version"])
        if label(entry) in entries:
            raise WorkshopError(f"{entry['id']}: 같은 원본을 두 번 적었습니다. 구간을 한곳에 모으세요.")
        entries[label(entry)] = entry
        found[label(entry)] = orientation.parse(entry, row["spans"])
    return entries, found


def turns(run, file):
    """방향을 발행한다. 방향이 달라진 구간은 모두 다시 찾아 보호를 합치고 전달본을 거둔다.

    아직 사람을 찾지 않은 원본은 방향만 적는다. guard scan이 이 방향으로 처음부터 찾는다. 1.4의 편집은
    발행한 방향을 읽지 않으므로, 적용되지 않을 기록을 남기지 않고 적을 자리를 알린다.
    """
    if single(run):
        raise WorkshopError("이 작품은 파일에 적힌 회전을 따릅니다. 바로잡을 컷에는 edit.json의 rotate_cw와 "
                            "tilt_deg를 적으세요.")
    data = read_note(run, file, orientation.FILE)
    if set(data) != {"sources"} or not isinstance(data["sources"], list) or not data["sources"]:
        raise WorkshopError("orientation.json에는 sources 목록만 둡니다.")
    with lock(run_dir(run)):
        guard = Guard(run)
        entries, found = headings({"sources": list(guard.entries.values())}, data["sources"])
        published = guard.turns | found
        changes = {}
        for entry in entries.values():
            tracks = guard.tracks(entry, needed=False)
            if tracks:
                doc = tracks.doc
                source_path(run, entry, strict=True)
                if reface(run, entry, guard.turns, published, doc):
                    changes[track_file(entry)] = doc
        turned = [entry["id"] for entry in entries.values() if track_file(entry) in changes]
        issue(run, {orientation.FILE: published, **changes})
        guard = Guard(run)
        moved = guard.sweep()
        left = orientation.open_sources(guard.turns, guard.entries.values(), run)
    return {"analysis": guard.study.version, "turned": turned, "withdrawn": moved,
            "undecided": left}


def grouped(body):
    return {name for group in body["groups"]
            for name in (group["base"], *(member["source"] for member in group["members"]))}


def drifts(body):
    return [{"source": member["source"].split("/")[0],
             "drift_ppm": round(float(sync.ratio_and_shift(member)[0] - 1) * 10**6, 1),
             "uncertainty_ms": member["uncertainty_ms"]}
            for group in body["groups"] for member in group["members"]]


def clock_direct(run, data):
    """1.4. 시각 관계만 발행한다. 음소거는 컷에 적으므로 옮겨 적을 결정이 없다."""
    with lock(run_dir(run)):
        book, past = load_book(run), study(run).read(sync.FILE, {"groups": []})
        body = sync.parse(data, book)
        used = grouped(body)
        assert_current(run, [entry for entry in book["sources"] if label(entry) in used])
        version = issue(run, {sync.FILE: body}).version
    return {"analysis": version, "members": drifts(body),
            "left_out": sorted(name.split("/")[0] for name in grouped(past) - used)}


def clock(run, file):
    """기기 사이의 시각 관계를 발행한다. 앞서 발행한 묶음은 모두 새 목록으로 바뀐다.

    새 관계에서 빠지는 음소거는 그 원본의 결정으로 먼저 옮겨 적는다. 사용자가 guard lift로 거둘
    때까지 남으므로, 묶음을 빼거나 고쳐도 지운 말이 다시 들리지 않는다.
    """
    data = read_note(run, file, sync.FILE)
    if single(run):
        return clock_direct(run, data)
    with lock(run_dir(run)):
        guard, after = Guard(run), Guard(run)
        body = sync.parse(data, {"sources": list(guard.entries.values())})
        after.clock, kept = body, []
        for entry in guard.entries.values():
            whole = extent(entry, "sound")
            if not whole:
                continue
            lost = subtract(overlap(guard.mutes(entry), [whole]), after.mutes(entry))
            kept += [(entry, begin, end) for begin, end in lost]
        rows = [{"decision": guard.add("mute", source=label(entry), in_ms=begin, out_ms=end,
                                       reason="clock을 바꾸면서 앞선 음소거를 이어받음")["id"],
                 "source": entry["id"], "ms": [begin, end]} for entry, begin, end in kept]
        gone = sorted(name.split("/")[0] for name in grouped(guard.clock) - grouped(body))
        issue(run, {sync.FILE: body})
        guard = Guard(run)
        moved = guard.sweep()
    return {"analysis": guard.study.version, "members": drifts(body), "left_out": gone,
            "kept_mutes": rows, "withdrawn": moved}


def same_moment(run, source_id, version, milliseconds):
    """한 원본의 순간이 함께 녹음한 다른 원본에서 몇 ms인지 알려 준다."""
    if single(run):
        entry = find(load_book(run), source_id, version)
        known = study(run).read(sync.FILE, {"groups": []})
    else:
        guard = Guard(run)
        entry, known = pick_source(guard, source_id, version), guard.clock
    rows = [{"source": other.split("/")[0], "version": other.split("/", 1)[1],
             "ms": round(float(milliseconds * rate + shift)), "uncertainty_ms": unsure}
            for other, rate, shift, unsure in sync.lines(known, label(entry))]
    return {"source": entry["id"], "ms": milliseconds, "same_moment": rows}


def places(run, file):
    """지명을 발행한다. 이름이나 공개 여부가 바뀐 지명을 화면에 쓴 전달본은 바로 거둔다.

    1.4의 타이틀은 번호가 아니라 글을 받으므로 titles에 text로 적을 이름을 준다.
    """
    data = read_note(run, file, place.FILE)
    with lock(run_dir(run)):
        found = place.parse(run, data)
        version, moved = issue(run, {place.FILE: found}).version, {}
        if not single(run):
            moved = {"withdrawn": Guard(run).sweep()}
    return {"analysis": version, **moved,
            "titles": [row["label"] if single(run) else name for name, row in found.items()
                       if row["public"] and row["state"] == "confirmed"]}


def legible(run, path):
    """다른 세션에 넘겨도 되는 글인지 보고 내용을 준다."""
    data = read_bytes(path, path.name)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise WorkshopError("UTF-8로 쓴 글만 등록합니다.") from None
    if not text.strip() or any(not letter.isprintable() and letter not in "\n\t" for letter in text):
        raise WorkshopError("글이 비었거나 화면에 보이지 않는 문자가 들어 있습니다.")
    if place.reveals(text, place.private_names(run)):
        raise WorkshopError("사적인 장소의 이름이 들어 있어 등록하지 않습니다. 글쓴이가 고쳐야 합니다.")
    return data, text


def read_text(run, file, bond):
    """이 packet의 대상이 쓴 글만 읽는다. 정해진 이름과 자리가 아니면 내용을 열지 않는다."""
    base = f"work/film-flow/{safe_name(run, 'RUN_ID')}"
    path = inside(file, base)
    where = path.relative_to(run_dir(run)).parent.as_posix()
    mine = (where == f"packets/{bond['packet']}" or holds_place(bond, where)
            or (where == "." and path.name == "moments.md"))
    if path.name not in NOTES or "frozen" in path.parts or not mine:
        raise WorkshopError(f"이 packet 폴더나 맡은 출력 폴더의 {', '.join(NOTES)}, 또는 Run 폴더의 "
                            "moments.md만 등록합니다.")
    return legible(run, path)


def cut_facts(run, refs):
    """컷 참조(r01/c7, A/c7)마다 지금의 편집 revision과 쓴 원본의 변경 단서."""
    book, edits, rows = load_book(run), {}, []
    for ref in dict.fromkeys(refs):
        rev, _, name = ref.partition("/")
        if rev not in edits:
            kind = "revisions" if re.fullmatch(r"r[0-9]+", rev) else "pilot"
            path = edit_folder(run, kind, rev) / "edit.json"
            edits[rev] = parse_json(read_bytes(path, "edit.json"), "edit.json")
        edit = edits[rev]
        try:
            cut = next((cut for sequence in edit["sequences"] for cut in sequence["cuts"]
                        if cut["id"] == name), None)
            if not cut:
                raise WorkshopError(f"{ref}: 그 판에 없는 컷입니다. r01/c7처럼 판과 컷의 ID를 적으세요.")
            used = [cut["source"], *(row["source"] for row in cut.get("overlays", ())
                                     if "source" in row)]
            entries = [find(book, key, edit["sources"][key]) for key in dict.fromkeys(used)]
            # 가림 같은 컷 효과를 컷 밖에 적었어도 그 컷의 편집으로 센다.
            effects = [row for row in edit.get("effects", ()) if row.get("cut") == name]
        except (AttributeError, KeyError, TypeError):
            raise WorkshopError(f"{ref}: edit.json에서 컷이나 원본을 읽을 수 없습니다.") from None
        assert_current(run, entries)
        rows.append({"cut": ref, "revision": stable_digest([cut, effects]),
                     "sources": {label(entry): entry["revision"] for entry in entries}})
    return rows


def note_direct(run, file, request, role, session, cuts):
    """1.4. 글 하나를 요청 ID, 역할, 담당 세션, 필요한 컷에 묶는다. 허락이나 전달 기록은 만들지 않는다.

    같은 요청을 다시 부르면 앞선 기록을 그대로 주므로 다시 보내지 않고 이어서 기다릴 수 있다.
    """
    if not worded(request, role, session):
        raise WorkshopError("요청 ID, 역할, 담당 세션을 모두 실제 값으로 적어야 합니다.")
    request, base = safe_name(request, "요청 ID"), f"work/film-flow/{safe_name(run, 'RUN_ID')}"
    path = inside(file, base)
    where = path.relative_to(run_dir(run)).parts
    if (path.name not in (*NOTES, BRIEF)
            or not (len(where) == 1
                    or (len(where) == 3 and where[0] in ("packets", "pilot", "revisions")))):
        raise WorkshopError(f"Run 폴더나 요청의 결과 폴더 바로 아래의 {', '.join((*NOTES, BRIEF))}만 등록합니다.")
    with lock(run_dir(run)):
        data, _ = legible(run, path)
        content, home = digest(data), private_dir(run, "notes")
        row = {"request": request, "role": role, "session": session, "name": path.name,
               "note": content, "cuts": cut_facts(run, cuts)}
        # 요청 하나가 notes.md와 moments.md를 함께 낼 수 있으므로 글마다 따로 적는다.
        target, record = home / f"{content}.md", home / f"{request}-{path.stem}.json"
        if ready(record):
            past = parse_json(read_bytes(record, "요청 기록"), "요청 기록")
            if {key: value for key, value in past.items() if key != "at"} != row:
                raise WorkshopError(f"이 요청의 {path.name}은 이미 등록했습니다. 글, 담당 세션, 컷이나 원본이 "
                                    "바뀌었으면 앞선 요청이 끝나거나 취소된 뒤 새 ID로 배정하세요.")
        if not ready(target):
            with scratch(run) as room:
                (room / "note.md").write_bytes(data)
                (room / "note.md").chmod(0o400)
                publish(room / "note.md", target)
        if file_digest(target) != content:
            raise WorkshopError("보관한 글이 등록한 내용과 다릅니다.")
        if not ready(record):
            write_json(record, row | {"at": now()}, new=True, mode=0o400)
    return row | {"file": target.relative_to(ROOT).as_posix()}


def note(run, file, releases=(), packet=None, *, request=None, role=None, session=None, cuts=()):
    """사용자가 직접 읽고 확인한 글을 결과물로 등록한다. 1.4는 note_direct가 맡는다.

    근거에는 이 packet이 실제로 받았고 지금도 유효한 해제만 쓴다. 그 해제를 거두면 이 글과, 이 글을
    근거로 삼은 다른 글의 해제도 함께 닫힌다.
    """
    if single(run):
        if releases or packet:
            raise WorkshopError("이 작품에는 packet과 해제가 없습니다. 요청 ID, 역할, 담당 세션을 적으세요.")
        return note_direct(run, file, request, role, session, cuts or ())
    if not packet:
        raise WorkshopError("글을 쓴 세션의 packet을 적어야 합니다.")
    only_user()
    before = Guard(run)
    bond = before.bond(safe_name(packet, "packet 이름"))
    data, text = read_text(run, file, bond)
    content = digest(data)

    def grounds(guard):
        given = {row["id"]: row for row in received(guard, bond["packet"])}
        if not releases or set(releases) - given.keys():
            raise WorkshopError("이 packet이 실제로 받았고 지금도 유효한 해제만 근거로 쓸 수 있습니다.")
        return [given[name] for name in dict.fromkeys(releases)]

    grounds(before)
    print(f"{text}\n")
    confirm(f"{bond['role']} ({bond['model']}, 세션 {bond['session']})가 쓴 위의 글을 끝까지 읽었습니다. "
            "가린 사람, 지운 말, 사적인 장소, 받지 않은 자료의 내용이 없습니다.", content[:12])
    with lock(run_dir(run)):
        guard = Guard(run)
        if guard.bond(bond["packet"])["id"] != bond["id"] or read_text(run, file, bond)[0] != data:
            raise WorkshopError("확인하는 동안 글이나 packet이 바뀌었습니다. 처음부터 다시 하세요.")
        given = grounds(guard)
        target = private_dir(run, "notes") / f"{content}.md"
        if not ready(target):
            with scratch(run) as room:
                (room / "note.md").write_bytes(data)
                (room / "note.md").chmod(0o400)
                publish(room / "note.md", target)
        if file_digest(target) != content:
            raise WorkshopError("보관한 글이 확인한 내용과 다릅니다.")
        # 글에는 얼굴이 없으므로 얼굴 허락은 따로 묻지 않는다.
        scope = [{**item, "faces": False, "face_spans": []} for item in
                 join_scope(item for row in given for item in row["scope"])]
        product = guard.register("note", target, scope, [row["product"] for row in given], (),
                                 [row["id"] for row in given], bond["id"])
    return {"product": product["id"], "sha256": content, "releases": product["releases"]}
