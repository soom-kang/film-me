"""작품에서 채택한 그래픽을 다음 작품의 재료로 보관하고, 퇴역시키고, 철회한다.

작품에서 재료로 저절로 넘어가는 것은 없다. 사용자가 승인 2를 받은 판에서 그래픽 하나를 초안으로 꺼내
작품의 내용을 빼고, 버전과 사용 범위를 정해 자신의 터미널에서 따로 승인해야 한다. 원본, 보호본, 전사,
대사, 지명, 추적, 렌더 결과는 보관하지 않는다.

    workshop/materials/kept/versions/kept-<이름>/<버전>/
      template.json      감독에게 전달할 수 있는 설명, 크기, 길이, 고칠 값
      index.tsx          고쳐 쓸 소스. HyperFrames면 index.html
      origin.json        권리, 사용 범위, 유래, 바탕이 된 재료. 이 기기에만 둔다

세 파일의 해시를 published에 고정하므로 하나라도 바뀌면 그 버전을 쓰지 않는다. 고치면 새 버전이다.

초안은 꺼낸 Run, 판, 그래픽마다 따로 두고, 어느 승인과 동결본에서 나왔는지는 사용자가 고치는 폴더 밖의
origins에 한 번만 적는다. 보관할 때 그 기록이 지금의 승인 2, 동결본과 똑같아야 한다.

계약 1.4에서는 사용자가 채팅에서 보관을 요청했을 때만 쓴다. 터미널 확인을 받지 않으므로 origin의 consent는
비워 두며, 받지 않은 승인을 대신 적지 않는다.
"""

import difflib
import json
import os
import re
import secrets
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .catalog import (
    BOUND, COPIES, KEPT, KIT_RIGHTS, LISTS, REF, STATUS, TEMPLATE, Item, close, condition, finish, fix,
    kind_of, kit, published, require_kit, require_new, revoked_sources, scrub, shelved, standing, store,
    wording, wordings,
)
from .core import (
    WorkshopError, confirm, contract_fields, digest, file_digest, inside, lock, making, now, only_user,
    owner, parse_json, read_bytes, regular, run_dir, single, stable_digest, study, worded, write_json,
)
from .guard import PLACES, Guard, job_record
from .library import load_book
from .place import plain, private_names, reveals
from .render import agrees, edit_folder, filled

VERSIONS, DRAFTS, ORIGINS = f"{KEPT}/versions", f"{KEPT}/drafts", f"{KEPT}/origins"
NOTE, ORIGIN = "template.json", "origin.json"
SOURCES = {"remotion": "index.tsx", "hyperframes": "index.html"}
KEPT_REF = re.compile(r"kept-[a-z][a-z0-9-]{0,39}@[0-9a-z][0-9a-z._-]{0,31}")
# 사용자가 초안의 template.json에 적는 값
FIELDS = ("name", "use", "skip", "expect", "rights", "tags", "size", "frames", "props")
NAMING = ("--name은 영문 소문자로 시작하는 40자 안의 소문자, 숫자, -이고, --version은 32자 안의 소문자, 숫자, "
          "., _, -입니다.")


@dataclass(frozen=True)
class Proposal:
    """사용자에게 보일 보관 내용 전체. 확인한 뒤 잠금 안에서 다시 만든 것과 똑같아야 한다."""

    ref: str
    entry: str
    template: dict
    source: bytes
    origin: dict
    before: bytes


# 보관한 버전

def shape(ref, parts):
    """파일 세 개를 목록의 항목으로 읽는다. 유래와 권리 기록까지 내용의 해시에 들어간다."""
    name, _, version = ref.partition("@")
    template, origin = (parse_json(parts[file], "보관한 재료") for file in (NOTE, ORIGIN))
    try:
        entry = SOURCES[template["engine"]]
        # 두 버전을 함께 전달해도 서로 덮어쓰지 않게 버전마다 다른 폴더에 놓는다.
        place = f"kept/{name.removeprefix('kept-')}/{version}/{entry}"
        return Item(
            "kept", name, version, stable_digest({file: digest(data) for file, data in parts.items()}),
            template["engine"], template["name"], template["use"], tuple(template["skip"]),
            "사용자가 보관을 승인함" if origin.get("consent") else "요청을 받아 작품에서 보관함",
            tuple(template["tags"]),
            {"file": place, "use": TEMPLATE, "scope": origin["scope"], "made_with": origin["kit"],
             **{key: template[key] for key in ("expect", "size", "frames", "props")}},
            note={key: origin[key] for key in ("rights", "scope", "needs", "proof")},
            file=place, data=parts[entry], needs=tuple(row["ref"] for row in origin["needs"]),
            kit=tuple(origin["kit"]))
    except (KeyError, TypeError):
        raise WorkshopError(f"{ref}: 보관한 재료의 기록이 올바르지 않습니다.") from None


def load(ref):
    """보관한 버전 하나. 보관할 때와 같은지는 부르는 쪽이 고정한 해시와 맞춰 본다."""
    if not KEPT_REF.fullmatch(ref):
        raise WorkshopError("보관한 재료의 이름이 올바르지 않습니다.")
    home = f"{VERSIONS}/{ref.replace('@', '/')}"
    entry = next((file for file in SOURCES.values()
                  if os.path.lexists(inside(f"{home}/{file}", home))), None)
    if not entry:
        raise WorkshopError(f"{ref}: 보관한 소스가 없습니다.")
    return shape(ref, {file: read_bytes(inside(f"{home}/{file}", home), "보관한 재료")
                       for file in (NOTE, entry, ORIGIN)})


def items():
    base = inside(VERSIONS, KEPT)
    if not os.path.lexists(base):
        return []
    return [load(f"{home.parent.name}@{home.name}") for home in sorted(base.glob("*/*"))
            if not any(part.startswith(".") for part in home.parts[-2:])]


# 채택한 근거

def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for row in value.values() if isinstance(value, dict) else value:
            yield from strings(row)


def film_words(run, tables, entries, edit, props):
    """보관본에 남으면 안 되는 이 작품의 지명, 자막, 원본 파일 이름, 그때 넣은 글."""
    cuts = [cut for sequence in edit["sequences"] for cut in sequence["cuts"]]
    # 1.4의 타이틀에는 지명이 글로 적혀 있다. 짧은 영문은 소스의 흔한 낱말과 겹치므로 자막처럼 센다.
    titles = [line for cut in cuts for title in cut.get("titles", ())
              for line in title.get("text", "").splitlines()]
    places = {plain(text) for text in (*(row["label"] for table in tables for row in table.values()),
                                       *(line for line in titles if not line.isascii()))}
    said = [*(caption["text"] for cut in cuts for caption in cut.get("captions", ())), *titles]
    files = [PurePosixPath(entry["path"]).stem for entry in entries]
    typed = [text for text in strings(props) if re.search(r"\s|[^\x00-\x7f]", text.strip())]
    others = {plain(text) for text in (*said, *files, *typed)}
    return ({word for word in places | private_names(run) if len(word) > 1}
            | {word for word in others if len(word) > 3 and any(map(str.isalpha, word))})


def consented(run, wanted):
    """run.json에서 이 판과 맞고 문장과 시각이 있는 승인 2."""
    rows = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json").get("approvals")
    approval = next((row for row in (rows if isinstance(rows, list) else ()) if agrees(row, wanted)
                     and filled(row, "text") and filled(row, "at")), None)
    if not approval:
        raise WorkshopError("이 판과 맞는 승인 2 기록이 없습니다. 승인한 판에 쓴 그래픽만 보관합니다.")
    return approval


def onscreen(definition, shown, graphic):
    if (not definition or definition.get("engine") not in SOURCES
            or not any(row.get("graphic") == graphic for row in shown)):
        raise WorkshopError("이 판의 화면에 실제로 쓴 새 그래픽이 아닙니다. 그 판의 graphics에 있는 id를 "
                            "적으세요.")


def adopted_direct(run, rev, graphic):
    """1.4. 승인한 시사본의 동결본에서 그래픽 하나를 찾는다. packet, 해제, 보호 장부는 없다.

    승인 2가 binding을, binding이 편집과 동결 목록을, 동결 목록이 job의 기록을 가리키는지 맞춰 본다.
    """
    from . import gfx, protected
    run, directory = run_dir(run).name, edit_folder(run, "revisions", rev)
    home = protected.stored(run, "revisions", directory)
    sealed, snapshot = (read_bytes(home / name, name) for name in ("binding.json", "edit.snapshot.json"))
    listed = read_bytes(home / "frozen" / "manifest.json", "동결 목록")
    preview = file_digest(regular(home / "preview.mp4", "시사본"))
    if not agrees(parse_json(sealed, "binding.json"), {
            "run": run, "rev": directory.name, "kind": "revisions", **contract_fields(run),
            "edit_sha256": digest(snapshot), "frozen_sha256": digest(listed), "preview_sha256": preview}):
        raise WorkshopError("동결본이 이 판의 기록과 다릅니다. 보관하지 않습니다.")
    approval = consented(run, {"approval": 2, "rev": directory.name, "preview_sha256": preview,
                               "binding_sha256": digest(sealed)})
    edit = parse_json(snapshot, "edit.snapshot.json")
    definition = next((row for row in edit.get("graphics", ()) if row.get("id") == graphic), None)
    onscreen(definition, [*(row for sequence in edit["sequences"] for cut in sequence["cuts"]
                            for row in cut.get("overlays", ())), *edit.get("composites", ())], graphic)
    job = gfx.resolve(run, directory.name, definition, None, frozen=home / "frozen")
    base, facts = job["path"].parents[1], job["binding"]
    files = parse_json(listed, "동결 목록").get("files") or {}
    if files.get(f"graphics/{job['id']}/record.json") != facts["record_sha256"]:
        raise WorkshopError("동결한 그래픽이 이 판의 작업 기록과 다릅니다. 보관하지 않습니다.")
    spec, places = facts["definition"], home / "frozen" / PLACES
    source = read_bytes(base / "bundle" / SOURCES[spec["engine"]], "그래픽 소스")
    if digest(source) != facts["source_sha256"]:
        raise WorkshopError("동결한 소스가 작업 기록과 다릅니다. 보관하지 않습니다.")
    tables = [study(run).read(PLACES, {})]
    if os.path.lexists(places):
        tables.append(parse_json(read_bytes(places, "동결한 지명"), "동결한 지명"))
    return {"definition": spec, "source": source, "kit": facts["kit_refs"],
            "words": film_words(run, tables, load_book(run)["sources"], edit, spec["props"]),
            "proof": {"run": run, "rev": directory.name, "graphic": graphic, "job_id": job["id"],
                      "source_sha256": facts["source_sha256"], "record_sha256": facts["record_sha256"],
                      "preview_sha256": preview, "binding_sha256": digest(sealed),
                      "approved_at": approval["at"],
                      "approval_sha256": stable_digest([approval["text"], approval["at"]])}}


def adopted(run, rev, graphic):
    """승인 2를 받은 판의 동결본에서 화면에 쓴 그래픽과 그 근거. 지금 막힌 허락이 있으면 멈춘다.

    승인 2의 해시가 binding을, binding이 동결 목록과 결과물 기록을, 동결 목록이 job과 소스를 가리키는지
    차례로 맞춰 본다. binding의 이름은 protected.seal이 적은 그대로다. 다시 그릴 때만 쓰는 sources, output,
    quality, tools는 견주지 않으며, 원본 버전은 결과물의 scope를 확인할 때 함께 본다.
    """
    from . import gfx, protected
    making(run)
    if single(run):
        return adopted_direct(run, rev, graphic)
    run, directory = run_dir(run).name, edit_folder(run, "revisions", rev)
    guard, home = Guard(run), protected.stored(run, "revisions", directory)
    past, limits, frozen = protected.thaw(run, home)
    product = protected.finished(guard, home, "preview")
    preview, sealed = product["sha256"], read_bytes(home / "binding.json", "binding.json")
    snapshot = read_bytes(home / "edit.snapshot.json", "edit.snapshot.json")
    given = {key: product[key] for key in ("bond", "releases")}
    whole = {"run": run, "rev": directory.name, "kind": "revisions", **contract_fields(run), **given,
             "scope": product["scope"], "facts": product["facts"], "edit_sha256": digest(snapshot),
             "frozen_sha256": frozen, "preview_sha256": preview,
             "frames_sha256": file_digest(regular(home / "frames.jsonl", "프레임 표")),
             "timeline_sha256": file_digest(regular(home / "timeline.json", "timeline"))}
    if whole["workshop_contract"] == "1.3":
        whole["owner"] = owner(run)
    if not agrees(parse_json(sealed, "binding.json"), whole) or not agrees(limits, given):
        raise WorkshopError("동결본이 이 판의 기록과 다릅니다. 보관하지 않습니다.")
    approval = consented(run, {"approval": 2, "rev": directory.name, "preview_sha256": preview,
                               "binding_sha256": digest(sealed)})
    edit, drawing = parse_json(snapshot, "edit.snapshot.json"), past.study.read(protected.GRAPHICS)
    definition = next((row for row in edit.get("graphics", ()) if row.get("id") == graphic), None)
    onscreen(definition, [*drawing["placed"], *edit.get("composites", ())] if drawing else [], graphic)
    # 그린 packet, 받은 자료, 재료를 지금 기준으로 다시 확인하고 동결한 파일만 읽는다.
    job = gfx.resolve(run, directory.name, definition, limits["bond"], frozen=home / "frozen")
    entered = [guard.row(name, "graphic")["job"] for name in product.get("jobs", ())]
    if drawing["jobs"].get(graphic) != job_record(job) or job_record(job) not in entered:
        raise WorkshopError("동결한 그래픽이 이 판의 작업 기록과 다릅니다. 보관하지 않습니다.")
    base, facts = job["path"].parents[1], job["binding"]
    record, spec = gfx.pinned(base)[0], facts["definition"]
    source = read_bytes(base / "bundle" / SOURCES[spec["engine"]], "그래픽 소스")
    if digest(source) != facts["source_sha256"]:
        raise WorkshopError("동결한 소스가 작업 기록과 다릅니다. 보관하지 않습니다.")
    received = sum(len(part["releases"]) for part in (record, *record["prior"]))
    return {"definition": spec, "source": source, "kit": facts["kit_refs"],
            "words": film_words(run, [part.read(PLACES, {}) for part in (past.study, guard.study)],
                                guard.entries.values(), edit, spec["props"]),
            "proof": {"run": run, "rev": directory.name, "graphic": graphic, "job_id": job["id"],
                      "source_sha256": facts["source_sha256"], "record_sha256": facts["record_sha256"],
                      "preview_sha256": preview, "binding_sha256": digest(sealed),
                      "approved_at": approval["at"],
                      "approval_sha256": stable_digest([approval["text"], approval["at"]]),
                      "received": received, "withdrawn": record["withdrawn"]}}


def inherited(ref):
    """바탕이 된 재료의 고정한 내용과 지금의 권리 기록. 확인할 수 없으면 보관하지 않는다."""
    require_new(ref)
    item, pin = shelved(ref), published(ref)
    if item and item.digest == pin["digest"]:
        rights = item.note or item.rights
    elif kind_of(ref) == "kit":
        rights = KIT_RIGHTS
    else:
        raise WorkshopError("바탕이 된 재료의 권리를 지금 확인할 수 없어 보관하지 않습니다.")
    return {"ref": ref, "digest": pin["digest"], "rights": rights}


# 초안

def scoped(name, proof):
    """초안의 번호. Run, 판, 그래픽마다 다르며 여러 Run이 함께 쓰는 폴더에 Run의 이름을 드러내지 않는다."""
    return f"{name}-{stable_digest([proof[key] for key in ('run', 'rev', 'graphic')])[:12]}"


def anchored(place, proof):
    """초안을 꺼낼 때 고정한 유래가 있는지. 지금의 승인 2, job, 동결본과 하나라도 다르면 멈춘다."""
    path = inside(f"{ORIGINS}/{place}.json", ORIGINS)
    if not os.path.lexists(path):
        return False
    if parse_json(read_bytes(path, "초안의 유래"), "초안의 유래") != {"draft": place, "proof": proof}:
        raise WorkshopError("이 초안을 꺼낸 승인 2나 동결본이 지금과 다릅니다. 새 --name으로 초안을 다시 "
                            "꺼내세요.")
    return True


def used(name, text):
    return re.search(rf"(?<![\w$]){re.escape(name)}(?![\w$])", text)


def written(run, name, place, found):
    """사용자가 고친 초안. 작품의 내용이 남았거나 고칠 값이 소스와 맞지 않으면 받지 않는다."""
    from . import gfx
    spec, home = found["definition"], f"{DRAFTS}/{place}"
    entry = SOURCES[spec["engine"]]
    raw = parse_json(gfx.take(inside(f"{home}/{NOTE}", home), "초안의 template.json", gfx.NOTE_LIMIT),
                     "초안의 template.json")
    source = gfx.take(inside(f"{home}/{entry}", home), "초안의 소스", gfx.SOURCE_LIMIT)
    if raw.keys() != set(FIELDS):
        raise WorkshopError(f"template.json에는 {', '.join(FIELDS)}를 빠짐없이, 그것만 적습니다.")
    props = raw["props"]
    if (not isinstance(props, dict) or not props
            or not all(re.fullmatch(r"[A-Za-z_$][0-9A-Za-z_$]{0,39}", key) for key in props)
            or not all(isinstance(row, dict) and row.keys() == {"about", "default"}
                       and row["default"] is not None for row in props.values())):
        raise WorkshopError("template.json의 props에는 고칠 값을 하나 이상 {\"about\", \"default\"}로 적고, "
                            "기본값을 채웁니다.")
    defaults = {key: row["default"] for key, row in props.items()}
    drawn = gfx.settle({"id": name, "engine": spec["engine"], "entry": f"gfx/{name}/{entry}",
                        "size": raw["size"], "frames": raw["frames"], "props": defaults,
                        "materials": spec["materials"]})
    gfx.screen(run, drawn, source)
    text = source.decode("utf-8")
    if not text.isascii() or not all(value.isascii() for value in strings(defaults)):
        raise WorkshopError("소스나 기본값에 한글처럼 ASCII가 아닌 글자가 있습니다. 화면에 쓸 말은 props로 빼고 "
                            "주석과 기본값에서도 지우세요. 설명은 template.json에 적습니다.")
    if scrub(defaults, "기본값") != defaults:
        raise WorkshopError("기본값에 경로, 주소, 파일 이름, 이메일이나 앞뒤 공백이 있습니다.")
    wrong = sorted({key for key in props if not used(key, text)}
                   | {key for key in spec["props"] if key not in props and used(key, text)})
    if wrong or not used("props", text):
        raise WorkshopError("소스가 읽는 props와 template.json의 props가 다릅니다. "
                            f"맞출 이름은 {', '.join(wrong) or 'props'}입니다.")
    skip, tags = (wordings(raw[key], key) for key in ("skip", "tags"))
    if not skip or len(tags) > 8:
        raise WorkshopError("template.json의 skip은 하나 이상, tags는 8개까지 적습니다.")
    said = {key: wording(raw[key], key) for key in ("name", "use", "expect", "rights")}
    rights = said.pop("rights")
    template = {**said, "skip": skip, "tags": tags, "engine": spec["engine"], "size": drawn["size"],
                "frames": drawn["frames"],
                "props": {key: {"about": wording(row["about"], key), "default": row["default"]}
                          for key, row in props.items()}}
    whole = "\n".join([text, *strings(defaults), *strings(template), rights])
    if reveals(whole, found["words"]):
        raise WorkshopError("초안에 이 작품의 지명, 자막, 원본 파일 이름이나 그때 넣은 글이 남아 있습니다. "
                            "작품과 무관한 값으로 고친 뒤 다시 하세요.")
    return template, source, rights


def draft(run, rev, graphic, name):
    """동결한 소스를 사용자가 고칠 초안으로 꺼낸다. 작품에서 넣은 값은 옮기지 않고 이름만 적어 둔다.

    유래부터 고정하고 초안을 한꺼번에 놓는다. 중간에 끊기거나 사용자가 초안을 지웠으면 같은 승인에서만 다시
    꺼낼 수 있다.
    """
    if not single(run):
        only_user()
    if not KEPT_REF.fullmatch(f"kept-{name}@1"):
        raise WorkshopError(NAMING)
    found = adopted(run, rev, graphic)
    spec, place = found["definition"], scoped(name, found["proof"])
    blank = {"name": "", "use": "", "skip": [""], "expect": "", "rights": "", "tags": [],
             "size": spec["size"], "frames": spec["frames"],
             "props": {key: {"about": "", "default": None} for key in spec["props"]}}
    with store():
        home, pins = inside(f"{DRAFTS}/{place}", DRAFTS), inside(ORIGINS, KEPT)
        if os.path.lexists(home):
            raise WorkshopError("같은 이름의 초안이 있습니다. 그 초안을 고치거나 새 이름을 쓰세요.")
        if not anchored(place, found["proof"]):
            pins.mkdir(mode=0o700, exist_ok=True)
            write_json(pins / f"{place}.json", {"draft": place, "proof": found["proof"]}, new=True,
                       mode=0o400)
        home.parent.mkdir(mode=0o700, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=home.parent, prefix=".") as room:
            fresh = Path(room) / "made"
            fresh.mkdir(mode=0o700)
            (fresh / SOURCES[spec["engine"]]).write_bytes(found["source"])
            write_json(fresh / NOTE, blank, new=True, mode=0o600)
            os.rename(fresh, home)
    return {"state": "draft", "draft": place, "fill": list(FIELDS), "props": sorted(spec["props"]),
            "next": f"{DRAFTS}/{place}에서 작품의 내용을 빼고 template.json을 채운 뒤 catalog keep을 "
                    "실행합니다. 아직 보관하지 않았습니다."}


# 보관

def gather(run, rev, graphic, name, version, scope):
    """보관할 내용을 지금 상태로 한 번 읽는다. 아무것도 쓰지 않는다."""
    ref = f"kept-{name}@{version}"
    if not KEPT_REF.fullmatch(ref):
        raise WorkshopError(NAMING)
    found = adopted(run, rev, graphic)
    place = scoped(name, found["proof"])
    if not anchored(place, found["proof"]):
        raise WorkshopError("이 Run의 이 판과 그래픽에서 꺼낸 초안이 없습니다. 다른 판의 초안은 쓰지 않습니다. "
                            "catalog draft부터 하세요.")
    require_kit(found["kit"], new=True)
    needs = [inherited(need) for need in found["definition"]["materials"]]
    template, source, rights = written(run, name, place, found)
    if any(reveals(text, found["words"]) for text in (scope, name, name.replace("-", " "), version)):
        raise WorkshopError("--scope, --name, --version에 이 작품의 지명이나 말이 들어 있습니다. 감독에게 "
                            "전달되는 글입니다.")
    return Proposal(ref, SOURCES[template["engine"]], template, source,
                    {"rights": rights, "scope": scope, "needs": needs, "kit": found["kit"],
                     "proof": found["proof"], "changed": source != found["source"]}, found["source"])


def packed(made, consent=None):
    def encoded(value):
        return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()

    return {NOTE: encoded(made.template), made.entry: made.source,
            ORIGIN: encoded(made.origin | {"consent": consent})}


def settled(made):
    """이미 보관한 같은 버전이면 그 상태를 준다. 버전이 겹치거나 철회한 소스면 멈춘다."""
    def face(item):
        # 놓는 자리에는 버전이 들어가므로 내용을 견줄 때는 뺀다.
        detail = {key: value for key, value in item.detail.items() if key != "file"}
        return (item.engine, item.name, item.purpose, item.skip, item.tags, detail, item.data,
                item.note["rights"])

    marks, fresh = standing(), shape(made.ref, packed(made))
    if digest(made.source) in revoked_sources(marks):
        raise WorkshopError("철회한 재료와 같은 소스입니다. 다시 보관하지 않습니다.")
    if any(item.data == made.source for item in kit()):
        raise WorkshopError("제작 키트의 예시와 같은 소스입니다. 보관하지 않고 키트의 예시를 그대로 쓰면 됩니다.")
    for item in [item for item in items() if published(item.ref)]:
        same = face(item) == face(fresh)
        if item.ref == made.ref and same:
            return {"item": item.ref, "state": condition(item, marks), "sha256": item.digest,
                    "already": True}
        if item.ref == made.ref:
            raise WorkshopError("이미 다른 내용으로 보관한 버전입니다. 새 --version을 적으세요.")
        if item.id == fresh.id and same:
            raise WorkshopError(f"같은 내용이 {item.ref}로 있습니다. 새 버전을 만들지 않습니다.")
    if published(made.ref):
        raise WorkshopError("이미 쓴 버전입니다. 보관한 파일이 없어졌어도 다시 쓰지 않습니다. 새 --version을 "
                            "적으세요.")
    return None


def show(made):
    """보관할 설명, 권리, 유래, 소스 전체와 작품에 쓴 소스에서 바뀐 곳을 사용자에게 보인다."""
    shown = {"item": made.ref, **made.template, **made.origin}
    print(json.dumps(shown, ensure_ascii=False, indent=2))
    now_lines, old_lines = (data.decode("utf-8").splitlines() for data in (made.source, made.before))
    print(f"\n보관할 소스 {made.entry}")
    for number, line in enumerate(now_lines, 1):
        print(f"{number:4}  {line}")
    if made.origin["changed"]:
        print("\n작품에 쓴 소스에서 바뀐 곳")
        print("\n".join(difflib.unified_diff(old_lines, now_lines, "작품", "보관", lineterm="")))


def write(made, consent):
    """새 버전을 한꺼번에 놓고 해시를 고정한다. store() 안에서만 부른다."""
    target = inside(f"{VERSIONS}/{made.ref.replace('@', '/')}", VERSIONS)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.path.lexists(target):
        # 승인 기록을 고정하기 전에 끊긴 자리다. 지우지 않고 목록에서만 뺀다.
        os.rename(target, target.with_name(f".{target.name}-{secrets.token_hex(4)}"))
    parts = packed(made, consent)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".") as room:
        fresh = Path(room) / "made"
        fresh.mkdir(mode=0o700)
        for name, data in parts.items():
            (fresh / name).write_bytes(data)
            (fresh / name).chmod(0o400)
        os.rename(fresh, target)
    target.chmod(0o500)
    item = load(made.ref)
    if item.digest != shape(made.ref, parts).digest:
        raise WorkshopError("보관한 파일이 확인한 내용과 달라 등록하지 않았습니다. 다시 하세요.")
    fix(item)
    return item


def keep(run, rev, graphic, name, version, scope):
    """사용자가 버전과 사용 범위를 정해 보관을 따로 승인한다. 작품의 승인이나 전달 허락을 대신하지 않는다."""
    direct = single(run)
    if not direct:
        only_user()
    if not worded(scope):
        raise WorkshopError("--scope에는 다시 써도 되는 범위를 128자 안으로 적으세요.")
    asked = run, rev, graphic, name, version, wording(scope, "--scope")
    if direct:
        return keep_direct(run, asked)
    made = gather(*asked)
    if done := settled(made):
        return done
    show(made)
    proof = made.origin["proof"]
    text = (f"{made.ref}를 이 기기의 재료로 보관합니다. 다시 써도 되는 범위는 '{made.origin['scope']}'입니다. "
            "이 결정은 작품의 승인 1, 2, 3과 전달 허락과 별개이며 다른 작품에 저절로 넘기지 않습니다.\n"
            "위의 설명, 기본값, 소스를 끝까지 읽었습니다. 사람 이름, 대사, 실제 장소, 촬영분의 윤곽이나 추적 "
            "위치를 옮긴 수치, 허락받지 않은 그림이나 글이 없습니다. 이 그림을 그린 세션이 받은 자료 "
            f"{proof['received']}건과 받았다가 거둔 자료 {proof['withdrawn']}건이 없어도 같은 그림이 "
            "그려집니다. 적힌 권리와 바탕이 된 재료의 권리로 이 범위에서 다시 쓸 수 있습니다.")
    confirm(text, made.ref)
    with lock(run_dir(run), wait=True), store():
        # 확인하는 동안 철회, 권리 기록, 초안, 승인, 동결본 가운데 하나라도 바뀌었으면 처음부터 다시 한다.
        if gather(*asked) != made:
            raise WorkshopError("확인하는 동안 초안이나 근거나 권리 기록이 바뀌었습니다. 처음부터 다시 하세요.")
        if done := settled(made):
            return done
        item = write(made, {"text": text, "at": now()})
    return {"item": item.ref, "state": "kept", "sha256": item.digest,
            "next": "새 작품에서 쓰려면 그 Run의 감독에게 catalog give --detail로 따로 전달합니다."}


def keep_direct(run, asked):
    """1.4. 사용자가 채팅에서 요청한 보관을 한 번에 마친다. 작품의 말, 지명, 권리 검사는 앞선 계약과 같다."""
    with lock(run_dir(run), wait=True), store():
        made = gather(*asked)
        if done := settled(made):
            return done
        item = write(made, None)
    return {"item": item.ref, "state": "kept", "sha256": item.digest, "scope": made.origin["scope"],
            "rights": made.origin["rights"], "changed": made.origin["changed"],
            "next": "새 작품에서는 catalog browse --kind kept --detail로 찾아 ID@버전을 materials에 적습니다."}


# 퇴역과 철회

def known(run, ref):
    """고정했거나, 지금 목록에 있거나, 이 Run의 그래픽이나 보관한 템플릿을 그린 버전인지. 잘못 적은 번호를 막는다."""
    from . import gfx
    return bool(published(ref) or shelved(ref)
                or any(ref in row["kit_refs"] for row in gfx.records(run))
                or any(ref in item.kit for item in items()))


def mark(run, ref, state, reason):
    """버전 하나를 퇴역시키거나 철회한다. 좁히는 일이므로 바로 처리하고 되돌리지 않는다.

    상태부터 기록해 다른 Run의 확인도 바로 막은 뒤, 이 Run을 잠가 이미 전달한 것을 거둔다. 그 사이에
    확정 중이던 Master가 있었다면 끝난 뒤에 돌아오며, 그 결과물의 해제와 전달은 막힌다. 거두다 막혀도 적은
    상태는 남으므로, 거둔 것과 남은 단계를 알리고 실패로 끝낸다. 같은 명령을 다시 하면 이어서 거둔다.
    """
    if not worded(reason):
        raise WorkshopError("--reason에는 128자 안의 이유를 적어야 합니다.")
    if not REF.fullmatch(ref) or kind_of(ref) not in BOUND:
        raise WorkshopError("--item에는 재료, 키트, 보관한 템플릿의 ID@버전을 적으세요.")
    with store():
        marks, path = standing(), inside(STATUS, KEPT)
        if ref not in marks and not known(run, ref):
            raise WorkshopError("그런 재료가 없습니다. catalog browse에서 ID@버전을 확인하세요.")
        if marks.get(ref) not in ("revoked", state):
            rows = (parse_json(read_bytes(path, "재료 상태"), "재료 상태")["rows"]
                    if os.path.lexists(path) else [])
            write_json(path, {"rows": [*rows, {"ref": ref, "state": state, "at": now(),
                                               "reason": reason}]}, mode=0o600)
        result = {"item": ref, "state": standing()[ref]}
    if state != "revoked":
        return result
    if single(run):
        # 1.4에는 거둘 전달본이 없다. 이 버전을 쓴 그래픽과 판은 gfx.current가 다음에 쓸 때 막는다.
        return result | {"notice": "이 버전을 쓴 재료, 그래픽, 시사본, Master가 이 기기의 모든 Run에서 막힙니다. "
                                   "이미 내보낸 파일의 회수는 보장할 수 없습니다."}
    try:
        with lock(run_dir(run), wait=True):
            result |= close(run)
    except Exception:
        result["unfinished"] = [LISTS, COPIES]
    return finish(result | {
        "notice": "다른 Run에서도 이 버전과 이 버전을 바탕으로 한 템플릿의 새 사용, 시사, Master가 막힙니다. 그 "
                  "Run의 전달본은 다음 명령에서 거둡니다. 이미 받은 자료의 회수는 보장할 수 없습니다."})
