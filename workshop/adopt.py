"""모델 세션이 배정 폴더에 적은 판단과 글을 확인하고 로컬 분석이나 결과물로 받아들인다."""

from . import orientation, place, sync
from .core import (
    WorkshopError, confirm, digest, file_digest, inside, issue, lock, only_user, parse_json,
    private_dir, publish, read_bytes, ready, run_dir, safe_name, scratch,
)
from .guard import (
    Guard, extent, holds_place, join_scope, overlap, pick_source, received, subtract, track_file,
)
from .library import label, source_path
from .sight import reface

NOTES = ("moments.md", "story.md", "notes.md", "audience.md")


def read_note(run, file, name):
    base = f"work/film-flow/{safe_name(run, 'RUN_ID')}"
    path = inside(file, f"{base}/packets", f"{base}/pilot", f"{base}/revisions")
    if "frozen" in path.parts or path.name != name:
        raise WorkshopError(f"배정 폴더 안의 {name}만 읽습니다.")
    return parse_json(read_bytes(path, name), name)


def turns(run, file):
    """방향을 발행한다. 방향이 달라진 구간은 모두 다시 찾아 보호를 합치고 전달본을 거둔다.

    아직 사람을 찾지 않은 원본은 방향만 적는다. guard scan이 이 방향으로 처음부터 찾는다.
    """
    data = read_note(run, file, orientation.FILE)
    if set(data) != {"sources"} or not isinstance(data["sources"], list) or not data["sources"]:
        raise WorkshopError("orientation.json에는 sources 목록만 둡니다.")
    with lock(run_dir(run)):
        guard = Guard(run)
        published, entries = dict(guard.turns), {}
        for row in data["sources"]:
            if not isinstance(row, dict) or set(row) != {"source", "version", "spans"}:
                raise WorkshopError("orientation.json의 원본마다 source, version, spans가 필요합니다.")
            entry = pick_source(guard, row["source"], row["version"])
            if label(entry) in entries:
                raise WorkshopError(f"{entry['id']}: 같은 원본을 두 번 적었습니다. 구간을 한곳에 모으세요.")
            entries[label(entry)] = entry
            published[label(entry)] = orientation.parse(entry, row["spans"])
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


def clock(run, file):
    """기기 사이의 시각 관계를 발행한다. 앞서 발행한 묶음은 모두 새 목록으로 바뀐다.

    새 관계에서 빠지는 음소거는 그 원본의 결정으로 먼저 옮겨 적는다. 사용자가 guard lift로 거둘
    때까지 남으므로, 묶음을 빼거나 고쳐도 지운 말이 다시 들리지 않는다.
    """
    data = read_note(run, file, sync.FILE)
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
    drift = [{"source": member["source"].split("/")[0],
              "drift_ppm": round(float(sync.ratio_and_shift(member)[0] - 1) * 10**6, 1),
              "uncertainty_ms": member["uncertainty_ms"]}
             for group in body["groups"] for member in group["members"]]
    return {"analysis": guard.study.version, "members": drift, "left_out": gone,
            "kept_mutes": rows, "withdrawn": moved}


def same_moment(run, source_id, version, milliseconds):
    """한 원본의 순간이 함께 녹음한 다른 원본에서 몇 ms인지 알려 준다."""
    guard = Guard(run)
    entry = pick_source(guard, source_id, version)
    rows = [{"source": other.split("/")[0], "version": other.split("/", 1)[1],
             "ms": round(float(milliseconds * rate + shift)), "uncertainty_ms": unsure}
            for other, rate, shift, unsure in sync.lines(guard.clock, label(entry))]
    return {"source": entry["id"], "ms": milliseconds, "same_moment": rows}


def places(run, file):
    """지명을 발행한다. 이름이나 공개 여부가 바뀐 지명을 화면에 쓴 전달본은 바로 거둔다."""
    data = read_note(run, file, place.FILE)
    with lock(run_dir(run)):
        found = place.parse(run, data)
        issue(run, {place.FILE: found})
        guard = Guard(run)
        moved = guard.sweep()
    return {"analysis": guard.study.version, "withdrawn": moved,
            "titles": [name for name, row in found.items()
                       if row["public"] and row["state"] == "confirmed"]}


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


def note(run, file, releases, packet):
    """사용자가 직접 읽고 확인한 글을 결과물로 등록한다.

    근거에는 이 packet이 실제로 받았고 지금도 유효한 해제만 쓴다. 그 해제를 거두면 이 글과, 이 글을
    근거로 삼은 다른 글의 해제도 함께 닫힌다.
    """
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
