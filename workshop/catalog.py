"""감독이 고를 재료, 키트, 스킬 지침, 참고 카드의 로컬 목록. v1.2 이후 Run에서 연다.

사용자가 자신의 터미널에서 항목을 고르면 감독의 packet 하나에 그 항목만 놓는다. 자동으로 나가는 자료는
없고, 감독의 검색도 이미 받은 항목 안에서만 한다. 개인 재료와 참고 카드는 없어도 되는 로컬 자료다.
전달 기록은 Run의 private/catalog/ledger.json에 덧붙이기만 한다.

그래픽이 근거로 삼는 재료와 키트의 버전은 Run과 관계없이 한곳에 고정한다.

    workshop/materials/kept/
      published/<ID>@<버전>.json    처음 상세를 전달하거나 보관할 때의 내용과 소스 해시. 고치지 않는다
      status.json                   {"rows": [{"ref", "state": "retired"|"revoked", "at", "reason"}]}
      versions/<ID>/<버전>/         사용자가 보관을 승인한 템플릿. kept.py가 쓴다
      drafts/<이름>-<유래 번호>/    보관하기 전에 사용자가 고치는 초안
      origins/<초안>.json           초안을 꺼낸 Run, 판, 그래픽, 승인 2. 고치지 않는다

퇴역은 새로 쓰는 일만 막고, 철회는 이미 만든 판과 Master까지 막는다. 여러 Run이 함께 쓰는 이 폴더는
store()로 잠근다. Run 잠금과 함께 쓸 때는 언제나 Run을 먼저 잠그고 store()를 안쪽에서 짧게 잡는다.

계약 1.4에는 packet과 전달 기록이 없다. 목록을 바로 보고, 그래픽에 쓴 재료는 use가 그때의 내용만 고정한다.
권리나 출처를 확인하지 못한 재료와 철회한 재료는 1.4에서도 쓰지 않는다.
"""

import contextlib
import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from .core import (
    ROOT, WorkshopError, confirm, creative, digest, folder, inside, lock, now, only_user, parse_json,
    private_dir, read_bytes, require_role, run_dir, safe_name, scratch, single, stable_digest,
    worded, write_json,
)
from .guard import Guard

LOCAL = "workshop/materials"
MATERIALS, KEPT = f"{LOCAL}/materials.json", f"{LOCAL}/kept"
PUBLISHED, STATUS = f"{KEPT}/published", f"{KEPT}/status.json"
KIT, SKILLS, PLAYBOOK = "workshop/kit", "workshop/skill-index.json", "style/REFERENCE_PLAYBOOK.md"
KINDS = ("material", "kit", "kept", "skill", "card")
# 그래픽 job의 materials에 적을 수 있는 종류. 스킬 지침과 카드는 지식이라 재료로 묶지 않는다.
BOUND = ("material", "kit", "kept")
ENGINES = {"workshop": "로컬 Workshop에서 사용", "remotion": "격리된 렌더러의 준비 상태 확인 필요",
           "hyperframes": "격리된 렌더러의 준비 상태 확인 필요", "none": "지식만 제공"}
MOST_CARDS, MOST_BYTES = 3, 256 * 1024
USABLE = "사용 가능"
FREEDOM = ("필요한 것만 고르세요. 고쳐 쓰거나, 새로 그리거나, 쓰지 않아도 됩니다. 이 자료는 원본을 쓸 수 있는 "
           "범위를 늘리지 않습니다.")
CLOSED = "이 packet에서는 쓸 수 없는 요청입니다. 사용자가 받는 세션과 packet을 확인하세요."
UNUSABLE = "쓸 수 없는 재료 참조가 있습니다. 재료의 ID@버전을 확인하세요."
UNDECLARED = ("소스와 materials가 맞지 않습니다. 템플릿을 그대로 썼다면 그 ID@버전을 적고, 이미 적었다면 지금 "
              "쓸 수 있는 버전인지 사용자에게 확인하세요.")
# 거두는 일을 끝내지 못했을 때 알리는 단계의 이름
LISTS, COPIES = "재료 목록", "해제와 전달본"

REF = re.compile(r"([A-Za-z][0-9A-Za-z_-]{0,63})@([0-9A-Za-z][0-9A-Za-z._-]{0,31})")
CARD = re.compile(r"(?<![0-9A-Za-z])[A-Z]{1,2}[0-9]{1,3}-[0-9]{1,3}(?![0-9])")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
# 로컬 경로, 주소, 미디어 파일 이름, 이메일. 전달하는 글에서는 자리만 남긴다.
TRACE = re.compile(
    r"(?:[a-z][a-z0-9+.-]*://|~/|\.{1,2}/|(?<![\w/<)\]}`])/(?=[\w.])|(?<![0-9a-z])[a-z]:\\"
    r"|(?<![0-9a-z])(?:input|cache|private|work|output|research|style|archives|transcripts|workshop"
    r"|assets)/)[^\s\"'<>()\[\]|,]*"
    r"|[^\s\"'<>()\[\]|,/]+\.(?:mov|mp4|m4v|mkv|webm|wav|m4a|aac|flac|jpe?g|png|heic|dng|srt|vtt|ass)"
    r"(?![0-9a-z])"
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.IGNORECASE)
OMITTED = "[로컬 정보 생략]"

# 영어 단서로도 한국어 설명을 찾는다.
ALIKE = {
    "talk": ("대화", "질문", "대사"), "reaction": ("반응", "표정", "웃음"),
    "pause": ("침묵", "기다", "뒤늦", "머무"), "quiet": ("조용", "여백", "고요"),
    "place": ("장소", "지명", "풍경"), "vertical": ("세로",), "light": ("빛", "노을"),
    "sound": ("현장음", "소리"), "caption": ("자막",), "mark": ("강조", "손그림", "화살표"),
    "motion": ("움직임", "완급"), "map": ("지도", "경로", "이동선"), "transition": ("전환", "이음"),
    "behind": ("인물 뒤", "앞뒤"), "split": ("분할", "나란히"),
}
MATERIAL_TAGS = {
    "M01": ("talk", "reaction"), "M02": ("reaction", "pause"), "M03": ("place", "quiet", "pause"),
    "M04": ("vertical", "frame"), "M05": ("light", "face"), "M06": ("sound", "transition"),
    "M07": ("mark",),
}
KIT_NOTES = {
    "index": ("키트가 내보내는 이름 전체", "쓸 도구를 이미 알 때", ()),
    "time": ("프레임, 완급, 시점 계산", "움직임이 없는 그림일 때", ("motion", "time")),
    "type": ("한국어 행, 강조, 여백 배치", "대사와 지명일 때. 그 글자는 Workshop이 그림", ("text",)),
    "frame": ("영상이 비치는 인셋과 테두리", "인물이나 자막이 지나치게 작아질 때", ("frame",)),
    "vertical": ("", "인물이나 자막이 지나치게 작아질 때", ("vertical", "frame")),
    "mark": ("손그림 강조선과 화살표", "작은 움직임이 이미 잘 보일 때. 기본은 생략", ("mark",)),
    "place": ("지명 곁의 점과 밑줄. 이름은 Workshop이 그림", "장소가 바뀌지 않았거나 공개를 확인하지 않은 때",
              ("place", "quiet")),
    "layout": ("화면을 나누는 상자와 세로 화면 자리", "한 화면에서 관계가 이미 보일 때",
               ("split", "vertical", "frame")),
    "motion": ("키프레임, 고정점, 와이프", "움직임이 표정보다 눈에 띌 때", ("motion", "transition")),
    "route": ("허가된 로컬 도식 위의 이동선", "이동 순서가 화면만으로 읽힐 때", ("map", "place")),
    "film": ("HTML 조각에 쓰는 CSS 움직임", "TSX로 그리는 그래픽일 때", ("motion",)),
}
KIT_FILES = {".ts": "remotion", ".tsx": "remotion", ".css": "hyperframes", ".html": "hyperframes"}
KIT_RIGHTS = "프로젝트 제작 자료"
# templates.json이 예시마다 적어 두는 값
EXAMPLE = {"file", "engine", "modules", "materials", "size", "frames", "use", "skip", "props"}
TEMPLATE = ("자기 편집 폴더의 gfx/그래픽ID/에 복사해 고칩니다. 고쳐 쓴 그래픽의 materials에 이 ref를 적고 "
            "받은 파일은 그대로 둡니다.")
MODULE = "읽어 보는 도구입니다. 그래픽 묶음에 함께 들어가므로 복사하지 않고 ./kit에서 가져옵니다."


@dataclass(frozen=True)
class Item:
    """목록의 한 항목. hint는 검색에만, note는 사용자의 화면에만 쓰고 전달하지 않는다.

    needs는 바탕이 된 재료, kit은 함께 그린 키트의 ID@버전이다. 하나라도 철회하면 이 항목도 쓸 수 없다.
    """

    kind: str
    id: str
    version: str
    digest: str
    engine: str
    name: str
    purpose: str
    skip: tuple
    rights: str
    tags: tuple = ()
    detail: dict = field(default_factory=dict)
    held: bool = False
    hint: str = ""
    note: dict = field(default_factory=dict)
    file: str = ""
    data: bytes = b""
    needs: tuple = ()
    kit: tuple = ()

    @property
    def ref(self):
        return f"{self.id}@{self.version}"

    def view(self, detail):
        return {"ref": self.ref, "kind": self.kind, "name": self.name, "purpose": self.purpose,
                "skip": list(self.skip), "tags": list(self.tags), "engine": self.engine,
                "engine_state": ENGINES[self.engine], "rights": self.rights,
                **({"detail": self.detail} if detail else {})}


# 글 정리

def fold(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def wording(value, what):
    """전달할 수 있는 글. 링크는 이름만 남기고 경로, 주소, 보이지 않는 문자는 지운다."""
    if not isinstance(value, str) or not value.strip() or len(value) > 4000:
        raise WorkshopError(f"{what}: 비어 있지 않고 4000자를 넘지 않는 글이어야 합니다.")
    text = LINK.sub(r"\1", unicodedata.normalize("NFC", value))
    text = "".join(letter if letter.isprintable() or letter == "\n" else " " for letter in text)
    return TRACE.sub(OMITTED, text).strip()


def wordings(value, what):
    """글 하나나 글 목록. 적지 않았으면 빈 목록이다."""
    rows = [] if value is None else [value] if isinstance(value, str) else value
    if not isinstance(rows, list):
        raise WorkshopError(f"{what}: 글이나 글 목록이어야 합니다.")
    return [wording(row, what) for row in rows]


def scrub(value, what):
    """편집 입력 예시를 모양 그대로 두고 그 안의 글만 정리한다."""
    match value:
        case None | bool() | int() | float():
            return value
        case str():
            return wording(value, what) if value.strip() else ""
        case list():
            return [scrub(row, what) for row in value]
        case dict():
            return {wording(key, what): scrub(row, what) for key, row in value.items()}


def readable(data, what):
    if len(data) > MOST_BYTES:
        raise WorkshopError(f"{what} 파일이 너무 큽니다.")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise WorkshopError(f"{what} 파일이 UTF-8이 아닙니다.") from None


# 이 기기의 항목. 개인 자료가 없으면 빈 목록이다.

def distinct(items):
    """대소문자만 다른 이름도 같은 파일이 될 수 있으므로 함께 막는다."""
    if len({item.ref.casefold() for item in items}) != len(items):
        raise WorkshopError("목록에 같은 ID와 버전이 두 번 있습니다.")
    return items


def materials():
    """개인 편집 재료. 권리와 출처가 적히지 않은 재료는 보류한다."""
    path = inside(MATERIALS, LOCAL)
    if not os.path.lexists(path):
        return []
    data = parse_json(read_bytes(path, "재료 목록"), "재료 목록")
    if not isinstance(data.get("materials"), list):
        raise WorkshopError("재료 목록에 materials 목록이 없습니다.")
    found = []
    for number, row in enumerate(data["materials"], 1):
        where = f"재료 {number}"
        if not isinstance(row, dict):
            raise WorkshopError(f"{where}: 항목은 객체여야 합니다.")
        name, version = row.get("id"), row.get("version", data.get("version"))
        version = str(version) if type(version) is int else version
        ref = f"{name}@{version}"
        if (not isinstance(name, str) or not isinstance(version, str) or not REF.fullmatch(ref)
                or kind_of(ref) != "material"):
            raise WorkshopError(f"{where}: id나 version을 쓸 수 없습니다.")
        if not isinstance(row.get("paste", {}), dict):
            raise WorkshopError(f"{where}: paste는 객체여야 합니다.")
        grounds = {key: row.get(key, data.get(key)) for key in ("rights", "provenance")}
        known = all(isinstance(value, (str, list, dict)) and value for value in grounds.values())
        skip = [*(["기본은 생략"] if name == "M07" else []), *wordings(row.get("skip_when"), where)]
        # 목록 전체에 한 번만 적은 권리와 출처도 이 재료의 내용이다. 바뀌면 고정한 버전과 달라진다.
        found.append(Item(
            "material", name, version, stable_digest({**row, **grounds}), "workshop",
            wording(row.get("name"), where), wording(row.get("purpose"), where), tuple(skip),
            "기록 있음" if known else "확인 필요", MATERIAL_TAGS.get(name, ()),
            {"needs": wordings(row.get("needs"), where), "recipe": wordings(row.get("recipe"), where),
             "paste": scrub(row.get("paste", {}), where)},
            held=not known, note=scrub(grounds, where) if known else {}))
    return distinct(found)


def examples():
    """키트 예시마다 templates.json에 적은 용도, 크기, 길이, 고칠 값. 엔진은 파일 종류와 맞아야 한다."""
    rows = parse_json(read_bytes(inside(f"{KIT}/templates.json", KIT), "키트 예시"),
                      "키트 예시").get("templates")

    def fits(row):
        return (isinstance(row, dict) and EXAMPLE <= row.keys() and isinstance(row["file"], str)
                and KIT_FILES.get(PurePosixPath(row["file"]).suffix) == row["engine"]
                and isinstance(row["size"], list) and list(map(type, row["size"])) == [int, int]
                and type(row["frames"]) is int
                and all(isinstance(row[key], list) and all(isinstance(value, str) for value in row[key])
                        for key in ("modules", "materials", "props")))

    if not isinstance(rows, list) or not all(map(fits, rows)):
        raise WorkshopError("키트의 templates.json 형식이 잘못되었습니다.")
    return {row["file"]: row for row in rows}


def kit():
    """배포하는 제작 키트의 소스. 내용의 해시가 버전이므로 고치면 새 버전이 된다.

    templates의 예시는 templates.json의 값까지 버전에 넣고, 나머지 도구는 KIT_NOTES의 설명을 쓴다.
    """
    home = inside(KIT, KIT)
    if not home.is_dir():
        return []
    found, notes = [], examples()
    for path in sorted(home.rglob("*")):
        parts = path.relative_to(home).parts
        if (path.suffix not in KIT_FILES or path.is_dir()
                or any(part.startswith(".") or part == "node_modules" for part in parts)):
            continue
        data = read_bytes(inside(path.relative_to(ROOT).as_posix(), KIT), "키트")
        readable(data, "키트")
        content, name = digest(data), "-".join([*parts[:-1], path.stem])
        place = "/".join(("kit", *parts))
        purpose, skip, tags = KIT_NOTES.get(path.stem, ("", "기존 컷으로 충분할 때", ("graphic",)))
        detail, hint = {"file": place, "use": MODULE}, name
        if len(parts) > 1:
            row = notes.get("/".join(parts))
            if not row:
                raise WorkshopError("키트에 templates.json에 적지 않은 예시가 있습니다.")
            content, purpose, skip = stable_digest([content, row]), row["use"], row["skip"]
            modules = [PurePosixPath(module).stem for module in row["modules"]]
            if path.stem not in KIT_NOTES:
                tags = [tag for module in modules for tag in KIT_NOTES.get(module, ("", "", ()))[2]]
            tags = dict.fromkeys([*tags, *(tag for material in row["materials"]
                                           for tag in MATERIAL_TAGS.get(material, ()))])
            # 이어지는 재료의 번호는 검색에만 쓴다. 전달하지 않은 재료가 있다는 사실을 알리지 않는다.
            detail = {"file": place, "use": TEMPLATE, "size": row["size"], "frames": row["frames"],
                      "props": row["props"], "modules": [f"kit-{module}" for module in modules]}
            hint = " ".join([name, *row["materials"]])
        if not REF.fullmatch(f"kit-{name}@{content[:12]}"):
            raise WorkshopError("키트에 목록으로 만들 수 없는 파일 이름이 있습니다.")
        found.append(Item(
            "kit", f"kit-{name}", content[:12], content, KIT_FILES[path.suffix], path.stem,
            wording(purpose or "그래픽 소스에서 가져다 쓰는 도구", "키트"), (wording(skip, "키트"),), KIT_RIGHTS,
            tuple(tags), detail, hint=hint, file=place, data=data))
    return distinct(found)


def kept():
    """사용자가 보관을 승인한 템플릿. 다른 재료와 같은 허락과 전달을 거친다."""
    from . import kept as shelf  # kept가 이 모듈을 읽으므로 쓸 때 불러온다.
    return distinct(shelf.items())


def skills():
    """프로젝트가 직접 쓴 짧은 사용법. 설치된 스킬의 원문이나 스크립트는 싣지 않는다."""
    data = parse_json(read_bytes(inside(SKILLS, "workshop"), "스킬 색인"), "스킬 색인")
    found = []
    for row in data["skills"]:
        content = stable_digest(row)
        found.append(Item(
            "skill", f"skill-{row['name']}", content[:12], content, row["engine"], row["name"],
            row["purpose"], tuple(row["limits"]), "프로젝트가 쓴 사용법", tuple(row["tags"]),
            {"use": row["use"], "origin": row["origin"], "modified": row["modified"],
             "guide": row["guide"], "limits": row["limits"]}))
    return distinct(found)


def cards():
    """개인 참고 안내의 표에서 카드 번호와 장면 단서, 원리만 읽는다. 카드 본문은 열지 않는다."""
    path = inside(PLAYBOOK, "style")
    if not os.path.lexists(path):
        return []
    chapter, rows = "", {}
    for line in readable(read_bytes(path, "참고 안내"), "참고 안내").splitlines():
        if line.startswith("## "):
            chapter = line[3:].strip()
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.replace("\\|", "|").strip()
                 for cell in re.split(r"(?<!\\)\|", line.strip())[1:]]
        # 제목 줄과 구분 줄에는 카드 번호가 없다.
        names = CARD.findall(LINK.sub(r"\1", cells[1])) if len(cells) > 2 else []
        if not names or not cells[0] or not cells[2]:
            continue
        note = {"cue": wording(cells[0], "참고 안내"), "principle": wording(cells[2], "참고 안내")}
        if len(cells) > 3 and cells[3]:
            note["skip"] = wording(cells[3], "참고 안내")
        for name in dict.fromkeys(names):
            row = rows.setdefault(name, {"notes": [], "chapters": []})
            row["notes"].append(note)
            row["chapters"].append(chapter)
    found = []
    for name, row in rows.items():
        content = stable_digest(row["notes"])
        found.append(Item(
            "card", f"card-{name}", content[:12], content, "none", name, row["notes"][0]["cue"],
            tuple(note["skip"] for note in row["notes"] if "skip" in note),
            "개인 연구 자료. 다시 전달하지 않음", detail={"notes": row["notes"]},
            hint=" ".join([*row["chapters"], *(text for note in row["notes"]
                                               for text in note.values())])))
    return distinct(found)


SHELVES = {"material": materials, "kit": kit, "kept": kept, "skill": skills, "card": cards}


def kind_of(ref):
    head = ref.partition("-")[0]
    return head if head in KINDS[1:] and "-" in ref.partition("@")[0] else "material"


def shelved(ref):
    """지금 이 기기의 목록에 그대로 있는 항목. 없으면 None이다."""
    return next((item for item in SHELVES[kind_of(ref)]() if item.ref == ref), None)


# 찾기

def score(words, view, hint=""):
    """찾는 말 가운데 몇 개가 이름, 용도, 단서에 있는지."""
    notes = [text for note in view.get("detail", {}).get("notes", []) for text in note.values()]
    body = fold(" ".join([view["ref"], view["name"], view["purpose"], *view["tags"], *notes, hint]))
    return sum(any(fold(term) in body for term in (word, *ALIKE.get(fold(word), ())))
               for word in words)


def narrow(rows, words, kind=None, engine=None):
    """(보기, 숨은 단서, 값)에서 고른다. 재료는 모든 말이 맞아야 하고 카드는 가까운 순서로 세 장까지다.

    카드에는 엔진이 없으므로 engine으로 거르지 않는다.
    """
    items, near = [], []
    for view, hint, value in rows:
        if kind and view["kind"] != kind:
            continue
        hits = score(words, view, hint)
        if view["kind"] == "card":
            if hits or not words:
                near.append((-hits, len(near), value))
        elif hits == len(words) and engine in (None, view["engine"]):
            items.append(value)
    return items, [value for *_, value in sorted(near, key=lambda row: row[:2])[:MOST_CARDS]]


# 고정한 버전

@contextlib.contextmanager
def store():
    """여러 Run이 함께 쓰는 보관 폴더의 쓰기를 직렬화한다. 이 안에서 Run을 잠그지 않는다."""
    home = inside(KEPT, KEPT)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with lock(home, wait=True):
        yield home


def published(ref):
    """이 ID@버전을 처음 내보낼 때의 기록. 없으면 None이다."""
    path = inside(f"{PUBLISHED}/{ref}.json", KEPT)
    if not os.path.lexists(path):
        return None
    row = parse_json(read_bytes(path, "고정한 재료"), "고정한 재료")
    if (row.keys() != {"ref", "kind", "digest", "source", "at"} or row["ref"] != ref
            or row["kind"] != kind_of(ref)):
        raise WorkshopError("고정한 재료의 기록이 올바르지 않습니다.")
    return row


def kept_pins():
    """보관한 템플릿을 고정한 기록 전부. 버전 폴더가 없어져도 소스의 해시는 여기 남는다."""
    base = inside(PUBLISHED, KEPT)
    names = sorted(os.listdir(base)) if os.path.lexists(base) else []
    pins = [published(name.removesuffix(".json")) for name in names if name.startswith("kept-")]
    return [pin for pin in pins if pin]


def revoked_sources(marks):
    """철회한 템플릿의 소스 해시. 이름이나 버전을 바꿔 같은 소스를 다시 쓰는 일을 막는다."""
    return {pin["source"] for pin in kept_pins() if marks.get(pin["ref"]) == "revoked"}


def standing():
    """퇴역하거나 철회한 재료. 철회는 되돌아오지 않는다."""
    path, marks = inside(STATUS, KEPT), {}
    if not os.path.lexists(path):
        return marks
    rows = parse_json(read_bytes(path, "재료 상태"), "재료 상태").get("rows")
    if not isinstance(rows, list) or not all(
            isinstance(row, dict) and isinstance(row.get("ref"), str)
            and row.get("state") in ("retired", "revoked") for row in rows):
        raise WorkshopError("재료 상태 기록의 형식이 잘못되었습니다. 아무것도 허락하지 않습니다.")
    for row in rows:
        if marks.get(row["ref"]) != "revoked":
            marks[row["ref"]] = row["state"]
    return marks


def condition(item, marks):
    """새로 전달할 수 있는 상태인지. 사용자의 화면에만 이유를 보인다."""
    if item.ref in marks:
        return {"retired": "퇴역", "revoked": "철회"}[marks[item.ref]]
    if item.held:
        return "권리나 출처 확인 필요"
    pin = published(item.ref) if item.kind in BOUND else None
    if item.kind == "kept" and not pin:
        return "보관 승인 기록 없음"
    if pin and pin["digest"] != item.digest:
        return "같은 버전의 내용이 바뀜. 새 버전 필요"
    try:
        if item.kind == "kept":
            require_roots(item, marks)
    except WorkshopError:
        return "바탕이 된 재료나 키트를 더 쓸 수 없거나, 같은 소스를 철회함"
    return USABLE


def fix(item):
    """이 버전의 내용을 고정한다. store() 안에서, condition이 같은 내용인지 본 뒤에 부른다."""
    if not published(item.ref):
        inside(PUBLISHED, KEPT).mkdir(parents=True, exist_ok=True)
        write_json(inside(f"{PUBLISHED}/{item.ref}.json", KEPT),
                   {"ref": item.ref, "kind": item.kind, "digest": item.digest,
                    "source": digest(item.data) if item.data else None, "at": now()},
                   new=True, mode=0o400)


def require_roots(item, marks):
    """보관한 템플릿의 바탕을 끝까지 따라간다. 함께 그린 키트, 바탕이 된 재료, 같은 소스의 철회를 본다."""
    require_kit(item.kit)
    for ref in item.needs:
        require(ref)
    if digest(item.data) in revoked_sources(marks):
        raise WorkshopError(UNUSABLE)


def require(material_ref):
    """그래픽이 근거로 적은 ID@버전을 지금도 쓸 수 있는지. 아니면 멈춘다.

    고정한 버전만 통과한다. 철회했거나, 내용이나 권리 기록이 바뀌었거나, 바탕이 된 재료나 키트를 철회했으면
    멈춘다. 퇴역은 이미 만든 것을 막지 않으므로 여기서 보지 않는다. 오류에 이름이나 다른 재료의 유무를
    싣지 않는다.
    """
    if (not isinstance(material_ref, str) or not REF.fullmatch(material_ref)
            or kind_of(material_ref) not in BOUND):
        raise WorkshopError(UNUSABLE)
    try:
        pin, marks = published(material_ref), standing()
        usable = marks.get(material_ref) != "revoked"
        if pin and usable and pin["kind"] == "material":
            # 더 새 버전이 나와도 앞서 고정한 버전은 남는다. 재료나 권리 기록이 사라지면 멈춘다.
            name = material_ref.partition("@")[0]
            rows = [item for item in materials() if item.id == name]
            same = [item for item in rows if item.ref == material_ref]
            usable = (any(not item.held for item in same or rows)
                      and all(item.digest == pin["digest"] for item in same))
        elif pin and usable and pin["kind"] == "kept":
            from . import kept as shelf
            item = shelf.load(material_ref)
            usable = item.digest == pin["digest"]
            if usable:
                require_roots(item, marks)
    except (OSError, WorkshopError):
        raise WorkshopError(UNUSABLE) from None
    if not pin or not usable:
        raise WorkshopError(UNUSABLE)


def require_new(material_ref):
    """require에 더해 퇴역한 버전도 막는다. 새 그래픽을 만들거나 새 재료로 보관할 때 쓴다."""
    require(material_ref)
    if material_ref in standing():
        raise WorkshopError(UNUSABLE)


def require_kit(refs, new=False):
    """묶음에 함께 들어간 키트를 철회하지 않았는지 본다. new면 퇴역한 키트도 막는다.

    이 키트는 소스와 해시가 묶음에 남으므로 전달이나 고정한 기록이 없어도 된다. refs는 gfx가 job에 적은
    kit_refs다.
    """
    marks = standing()
    for ref in refs:
        if (not isinstance(ref, str) or not REF.fullmatch(ref) or kind_of(ref) != "kit"
                or marks.get(ref) == "revoked" or (new and ref in marks)):
            raise WorkshopError("그래픽 묶음에 더 쓸 수 없는 제작 키트가 있습니다. 새 키트로 다시 요청하세요.")


def require_source(data, refs):
    """새 그래픽의 소스가 보관한 템플릿 그대로인데 materials에서 빠졌으면 멈춘다. refs는 적은 ID@버전이다.

    같은 소스의 버전을 하나라도 철회했으면 어느 이름으로 적어도 멈춘다. 전달을 받았는지는 require_given이 따로
    본다. 바이트가 같은 소스만 알아보므로 고쳐 쓴 소스의 재료는 감독이 적어야 한다.
    """
    try:
        content, marks = digest(data), standing()
        same = [pin["ref"] for pin in kept_pins() if pin["source"] == content]
        named = [ref for ref in same if ref in refs]
        if same and (not named or any(marks.get(ref) == "revoked" for ref in same)):
            raise WorkshopError(UNDECLARED)
        for ref in named:
            require(ref)
    except (OSError, WorkshopError):
        raise WorkshopError(UNDECLARED) from None


def use(data, refs):
    """1.4의 새 그래픽에 쓸 재료를 전달 기록 없이 목록에서 바로 확인하고 그때의 내용을 고정한다.

    고정은 같은 버전의 내용이 뒤에 바뀌었는지 알아보기 위한 것이며 승인이나 허락이 아니다. Run을 잠근 채
    부른다.
    """
    if not all(REF.fullmatch(ref) and kind_of(ref) in BOUND for ref in refs):
        raise WorkshopError(UNUSABLE)
    require_source(data, refs)
    if refs:
        with store():
            for item in pick(refs):
                fix(item)


def spoiled(ref, marks):
    """이미 전달한 것까지 거둬야 하는 재료인지. 보관한 템플릿은 바탕이 된 재료와 키트의 철회도 물려받는다."""
    if marks.get(ref) == "revoked":
        return True
    try:
        if kind_of(ref) == "kept":
            require(ref)
    except WorkshopError:
        return True
    return False


def delivered(run, bond_id, material_ref, wanted=None):
    """이 packet(K 번호)이 그 재료의 상세를 받은 유효한 전달 가운데 가장 최근 번호. 없으면 None이다."""
    guard, ledger, marks = Guard(run), Ledger(run), standing()
    return next((row["id"] for row in reversed(ledger.live())
                 if row["bond"] == bond_id and row["level"] == "detail" and material_ref in row["refs"]
                 and wanted in (None, row["id"]) and not ledger.trouble(row, guard, marks)), None)


def require_given(run, bond_id, material_ref):
    """새 그래픽을 만들 때. 이 packet이 상세를 실제로 받은 전달의 번호를 돌려준다.

    철회하거나 퇴역한 재료는 막는다. 돌려준 번호를 job에 적어 두고 그 뒤에는 require_delivery로 확인한다.
    """
    require_new(material_ref)
    if not (name := delivered(run, bond_id, material_ref)):
        raise WorkshopError(UNUSABLE)
    return name


def require_delivery(run, bond_id, material_ref, delivery_id):
    """이미 만든 그래픽을 들여오거나 다시 쓰거나 Master로 낼 때. 그때 받은 바로 그 전달을 다시 본다.

    철회한 재료와 거둔 전달은 막고, 만든 뒤에 퇴역한 재료는 막지 않는다.
    """
    require(material_ref)
    if (not isinstance(delivery_id, str)
            or delivered(run, bond_id, material_ref, delivery_id) != delivery_id):
        raise WorkshopError(UNUSABLE)


# 받는 사람과 전달

def director(run):
    """지정했거나 승인 1에서 고른 감독의 세션. 아직 없으면 빈 글이다."""
    record = parse_json(read_bytes(run_dir(run) / "run.json", "run.json"), "run.json")
    value = record.get("director")
    return value if isinstance(value, str) and value.strip() else ""


def recipient(guard, packet):
    """감독으로 정해진 바로 그 세션의 살아 있는 packet만 통과한다. 비교 후보와 Audience는 여기서 멈춘다."""
    bond, session = guard.bond(safe_name(packet, "packet 이름")), director(guard.run)
    if not session or bond["role"] != "director" or bond["session"] != session:
        raise WorkshopError(CLOSED)
    require_role(guard.run, bond["role"], bond["model"], bond["session"], allow=bond.get("allow"))
    return bond


class Ledger:
    """이 Run에서 전달한 목록의 기록. 파일보다 기록을 먼저 남기고, 끝내지 못한 전달은 다음에 거둔다."""

    def __init__(self, run):
        self.run = run_dir(run).name
        self.path, self.rows = private_dir(run, "catalog") / "ledger.json", []
        if os.path.lexists(self.path):
            self.rows = parse_json(read_bytes(self.path, "목록 기록"), "목록 기록").get("rows")
            if not isinstance(self.rows, list) or not all(isinstance(row, dict) for row in self.rows):
                raise WorkshopError("목록 기록의 형식이 잘못되었습니다. 아무것도 허락하지 않습니다.")

    def add(self, kind, **fields):
        row = {"type": kind, "at": now(), **fields}
        write_json(self.path, {"rows": [*self.rows, row]}, mode=0o600)
        self.rows.append(row)
        return row

    def live(self):
        gone = {row["delivery"] for row in self.rows if row["type"] == "withdraw"}
        return [row for row in self.rows if row["type"] == "give" and row["id"] not in gone]

    def home(self, row):
        base = f"work/film-flow/{self.run}/packets"
        return inside(f"{base}/{row['packet']}", base) / row["id"]

    def trouble(self, row, guard, marks):
        """이 전달을 더 쓸 수 없는 이유. 없으면 None이다."""
        if row["bond"] in guard.lifted:
            return "받는 사람을 거둔 packet입니다."
        if row["session"] != director(self.run):
            return "감독의 세션이 바뀌었습니다."
        if any(spoiled(ref, marks) for ref in row["refs"]):
            return "철회했거나 바탕을 더 쓸 수 없는 재료가 들어 있습니다."
        if not any(other["type"] == "placed" and other["delivery"] == row["id"] for other in self.rows):
            return "전달을 끝까지 마치지 못했습니다."
        try:
            home = self.home(row).relative_to(ROOT).as_posix()
            same = all(digest(read_bytes(inside(f"{home}/{name}", home), "전달본")) == content
                       for name, content in row["files"].items())
        except (OSError, WorkshopError):
            same = False
        return None if same else "전달본이 packet에 그대로 있지 않습니다."

    def withdraw(self, row, reason):
        """파일부터 치우고 기록한다. 중간에 끊겨도 다음 명령이 이어서 마친다."""
        home = self.home(row)
        if os.path.lexists(home):
            os.replace(home, private_dir(self.run, "quarantine") / row["id"])
        self.add("withdraw", delivery=row["id"], reason=reason)
        return row["id"]

    def sweep(self, guard, gone=None):
        """더 쓸 수 없는 전달을 거둔다. 하나씩 적으므로 중간에 막혀도 gone에는 실제로 거둔 번호가 남는다."""
        gone, marks = [] if gone is None else gone, standing()
        for row in self.live():
            if why := self.trouble(row, guard, marks):
                gone.append(self.withdraw(row, why))
        return gone


def close(run, chosen=None, reason=""):
    """목록 기록을 먼저 고치고, 새로 읽은 Guard로 그 재료에 기댄 해제와 전달본까지 닫는다.

    부르는 쪽이 이미 Run을 잠근 채 부르며 여기서 다시 잠그지 않는다. 한 단계가 막혀도 다음 단계를 이어서
    하고, 실제로 거둔 번호와 끝내지 못한 단계를 함께 돌려준다.
    """
    guard, gone, left = Guard(run), [], []
    try:
        if os.path.lexists(run_dir(run) / "private/catalog"):
            ledger = Ledger(run)
            if chosen:
                gone.append(ledger.withdraw(chosen, reason))
            ledger.sweep(guard, gone)
    except Exception:
        left.append(LISTS)
    fresh = guard
    try:
        fresh = Guard(run)
        fresh.sweep()
    except Exception:
        left.append(COPIES)
    gone += [row["delivery"] for row in fresh.rows[len(guard.rows):]
             if row["type"] == "withdraw" and row["delivery"]]
    return {"withdrawn": gone, "unusable_releases": sorted(fresh.closed - guard.closed),
            "unfinished": left}


def finish(result):
    """다 거뒀으면 그대로 돌려준다. 남은 것이 있으면 적힌 것부터 보이고 실패로 끝낸다."""
    if not (left := result.pop("unfinished")):
        return result
    print(json.dumps(result | {"unfinished": left}, ensure_ascii=False, indent=2))
    raise WorkshopError(f"위 결과까지는 적혔지만 {', '.join(left)} 정리를 끝내지 못했습니다. 받은 세션을 멈추고 "
                        "사용자가 기록을 확인하세요. 막힌 까닭을 없앤 뒤 같은 명령을 다시 하면 이어서 거둡니다.")


def pick(refs):
    """사용자가 고른 ID@버전. 하나라도 지금 전달할 수 없으면 전부 멈춘다."""
    refs = list(dict.fromkeys(refs))
    if not all(REF.fullmatch(ref) for ref in refs):
        raise WorkshopError("--item에는 catalog browse에 나온 ID@버전을 그대로 적으세요.")
    shelf = {item.ref: item for kind in {kind_of(ref) for ref in refs} for item in SHELVES[kind]()}
    marks, chosen = standing(), [shelf.get(ref) for ref in refs]
    if not all(item and condition(item, marks) == USABLE for item in chosen):
        raise WorkshopError("고른 항목 가운데 없거나 지금 전달할 수 없는 것이 있습니다. catalog browse에서 "
                            "ID@버전과 상태를 확인하세요.")
    if sum(item.kind == "card" for item in chosen) > MOST_CARDS:
        raise WorkshopError(f"참고 카드는 한 번에 {MOST_CARDS}장까지만 전달합니다.")
    return chosen


def bundle(items, detail):
    """packet에 놓을 파일. 고르지 않은 항목이 있다는 사실은 적지 않는다."""
    views = [item.view(detail) for item in items]
    body = {"level": "detail" if detail else "summary",
            "items": [view for view in views if view["kind"] != "card"],
            "cards": [view for view in views if view["kind"] == "card"], "note": FREEDOM}
    text = json.dumps(body, ensure_ascii=False, indent=2) + "\n"
    files = [("catalog.json", text.encode()),
             *((item.file, item.data) for item in items if detail and item.file)]
    if len({name.casefold() for name, _ in files}) != len(files):
        raise WorkshopError("고른 항목의 파일 이름이 겹쳐 한쪽이 지워집니다. 나누어 전달하세요.")
    return dict(files)


# 명령

def browse(run, words, kind, engine, with_cards, detail):
    """이 기기의 목록을 본다. 참고 카드는 따로 청하고 찾는 말을 적었을 때만 읽는다.

    앞선 계약에서는 사용자만 본다. 1.4에서는 바로 보되 사용자에게만 보이는 권리와 출처의 원문은 뺀다.
    """
    direct = single(run)
    if not direct:
        only_user()
    if (with_cards or kind == "card") and not words:
        raise WorkshopError("참고 카드를 찾으려면 --word로 장면의 단서를 적으세요.")
    kinds = [name for name in KINDS if name == kind or (name == "card" and with_cards)
             or (name != "card" and not kind)]
    shelves, marks = {name: SHELVES[name]() for name in kinds}, standing()
    rows = [(item.view(True), item.hint, item) for name in kinds for item in shelves[name]]
    items, near = narrow(rows, words, engine=engine)

    def shown(item):
        note = {"local_note": item.note} if detail and item.note else {}
        if direct:
            note = source_of(item) if detail else {}
        return {**item.view(detail), "state": condition(item, marks), **note}

    return {"state": "ready" if items or near else "empty", "items": [shown(item) for item in items],
            "cards": [shown(item) for item in near],
            "absent": [name for name in kinds if not shelves[name]]}


def source_of(item):
    """고쳐 쓸 소스가 있는 상대 경로. 원래 파일은 두고 편집 폴더의 gfx/그래픽ID/에 복사해 고친다."""
    if not item.file:
        return {}
    if item.kind == "kept":
        return {"source": f"{KEPT}/versions/{item.id}/{item.version}/{PurePosixPath(item.file).name}"}
    return {"source": f"workshop/{item.file}"}


def show(refs, detail):
    """1.4. 고른 항목을 바로 돌려준다. 사본이나 전달 기록을 만들지 않는다."""
    views = [item.view(detail) | (source_of(item) if detail else {}) for item in pick(refs)]
    return {"state": "ready", "items": [view for view in views if view["kind"] != "card"],
            "cards": [view for view in views if view["kind"] == "card"], "note": FREEDOM}


def give(run, packet, refs, detail):
    """사용자가 고른 항목만 감독의 packet에 놓는다. 전달 허락과 전달을 한 번에 확인받는다."""
    only_user()
    bond, items = recipient(Guard(run), packet), pick(refs)
    files = bundle(items, detail)
    print(files["catalog.json"].decode())
    for name, data in files.items():
        if name != "catalog.json":
            print(f"소스 {name}, {len(data.splitlines())}줄, sha256 {digest(data)[:12]}")
    for item in items:
        if item.note:
            print(f"{item.id}의 권리와 출처(전달하지 않음): {json.dumps(item.note, ensure_ascii=False)}")
    confirm(f"{bond['role']} ({bond['model']}, 세션 {bond['session']})의 {bond['packet']} packet에 위 "
            f"{len(items)}개 항목만 전달합니다. 사람 이름, 대사, 사적인 장소가 없고 이 작품에 쓸 수 있는 "
            "자료임을 확인했습니다.", bond["packet"])
    with lock(run_dir(run)), store():
        guard, ledger = Guard(run), Ledger(run)
        ledger.sweep(guard)
        # 전달할 글뿐 아니라 사용자에게만 보인 권리와 출처, 바탕이 된 재료도 확인할 때와 같아야 한다.
        if recipient(guard, packet)["id"] != bond["id"] or pick(refs) != items:
            raise WorkshopError("확인하는 동안 받는 사람이나 자료나 권리 기록이 바뀌었습니다. 처음부터 다시 "
                                "하세요.")
        for item in items:
            if detail and item.kind in BOUND:
                fix(item)
        name = f"C{sum(row['type'] == 'give' for row in ledger.rows) + 1:04d}"
        folder(f"work/film-flow/{ledger.run}/packets/{bond['packet']}")
        with scratch(run) as room:
            made = room / "made"
            for place, data in files.items():
                (made / place).parent.mkdir(parents=True, exist_ok=True)
                (made / place).write_bytes(data)
                (made / place).chmod(0o444)
            home = ledger.home({"packet": bond["packet"], "id": name})
            if os.path.lexists(home):
                raise WorkshopError("packet에 같은 이름의 폴더가 이미 있습니다. 새 packet을 쓰세요.")
            row = ledger.add("give", id=name, packet=bond["packet"], bond=bond["id"],
                             session=bond["session"], level="detail" if detail else "summary",
                             refs=[item.ref for item in items],
                             files={place: digest(data) for place, data in files.items()})
            try:
                os.rename(made, home)
                ledger.add("placed", delivery=name)
            except BaseException:
                ledger.withdraw(row, "전달을 끝까지 마치지 못했습니다.")
                raise
    return {"state": "ready", "delivery": name, "packet": bond["packet"], "level": row["level"],
            "items": row["refs"]}


def find(run, packet, words, kind, engine):
    """감독의 검색 요청. 이 packet이 이미 받은 항목의 번호만 돌려주고 새로 전달하지 않는다."""
    with lock(run_dir(run)):
        guard, ledger = Guard(run), Ledger(run)
        ledger.sweep(guard)
        bond, rows, marks = recipient(guard, packet), {}, standing()
        for row in ledger.live():
            if row["bond"] != bond["id"]:
                continue
            body = parse_json(read_bytes(ledger.home(row) / "catalog.json", "전달본"), "전달본")
            for view in [*body["items"], *body["cards"]]:
                if view["ref"] in marks or spoiled(view["ref"], marks):
                    continue  # 퇴역했거나 바탕을 철회한 버전은 새로 고를 수 없으므로 찾기에서도 뺀다.
                if view["ref"] not in rows or row["level"] == "detail":
                    rows[view["ref"]] = view, "", {"ref": view["ref"], "level": row["level"],
                                                   "delivery": row["id"]}
    items, near = narrow(rows.values(), words, kind, engine)
    return {"state": "ready" if items or near else "empty", "items": items, "cards": near}


def withdraw(run, delivery, reason):
    """전달한 목록과, 그 재료로 그린 그림이 든 해제와 전달본을 거둔다. 좁히는 일이므로 바로 처리한다.

    이미 거둔 전달이면 끝내지 못한 정리만 이어서 한다.
    """
    if not worded(reason):
        raise WorkshopError("--reason에는 128자 안의 이유를 적어야 합니다.")
    with lock(run_dir(run), wait=True):
        ledger = Ledger(run)
        if not any(row["type"] == "give" and row["id"] == delivery for row in ledger.rows):
            raise WorkshopError("그런 전달이 없습니다.")
        chosen = next((row for row in ledger.live() if row["id"] == delivery), None)
        result = close(run, chosen, reason)
    return finish(result | {"notice": "이미 받은 자료의 회수는 보장할 수 없습니다. 사용자에게 바로 알리세요."})


def recover(run):
    """거둔 packet이나 바뀐 감독에게 남은 목록을 치운다. 전달한 적이 없으면 아무것도 만들지 않는다."""
    if not creative(run) or not os.path.lexists(run_dir(run) / "private/catalog"):
        return []
    with lock(run_dir(run), wait=True):
        return Ledger(run).sweep(Guard(run))


def add_commands(command):
    top = command("catalog", "v1.2. 감독이 고를 재료, 키트, 보관한 템플릿, 스킬 지침, 참고 카드")
    home = top.add_subparsers(dest="action", required=True)

    def add(name, text, packet=False, search=False):
        item = home.add_parser(name, help=text)
        if packet:
            # 1.4에는 packet이 없으므로 앞선 계약에서 빠졌는지는 dispatch가 본다.
            item.add_argument("--packet", help="v1.2와 v1.3에서 필수. v1.4에서는 쓰지 않음")
        if search:
            item.add_argument("--word", action="append", default=[], help="찾는 말. 여럿이면 좁혀짐")
            item.add_argument("--kind", choices=KINDS)
            item.add_argument("--engine", choices=tuple(ENGINES))
        return item

    item = add("browse", "사용자. 이 기기의 목록과 상태를 봄", search=True)
    item.add_argument("--cards", action="store_true", help="관련 참고 카드도 세 장까지 찾음")
    item.add_argument("--detail", action="store_true")
    item = add("give", "사용자. 고른 항목만 감독의 packet에 전달", packet=True)
    item.add_argument("--item", action="append", required=True, metavar="ID@VERSION")
    item.add_argument("--detail", action="store_true", help="수정할 예시와 소스까지 전달. 빼면 요약만")
    add("find", "감독이 이미 받은 항목에서 찾음", packet=True, search=True)
    item = add("withdraw", "전달한 목록을 거둠")
    item.add_argument("--delivery", required=True)
    item.add_argument("--reason", required=True)
    for name, text in (("draft", "사용자. 승인 2를 받은 판에 쓴 그래픽을 보관할 초안으로 꺼냄"),
                       ("keep", "사용자. 고친 초안을 새 버전으로 보관. 작품 승인이나 전달 허락과 별개")):
        item = add(name, text)
        item.add_argument("--rev", required=True)
        item.add_argument("--graphic", required=True, help="그 판의 graphics에 있는 id")
        item.add_argument("--name", required=True, help="초안과 재료의 이름. ID는 kept-이름이 됨")
    item.add_argument("--version", required=True, help="보관할 버전. 이미 쓴 버전은 고치지 않음")
    item.add_argument("--scope", required=True, help="다시 써도 되는 범위. 전달할 때마다 보여 줌")
    for name, text in (("retire", "새로 쓰는 일만 막음. 이미 만든 판은 그대로 둠"),
                       ("revoke", "이 버전을 쓴 재료, 판, Master까지 막음. 되돌리지 않음")):
        item = add(name, text)
        item.add_argument("--item", required=True, metavar="ID@VERSION")
        item.add_argument("--reason", required=True)


def dispatch(args):
    if not creative(args.run):
        raise WorkshopError("v1.2 이후 Run에서만 쓰는 명령입니다.")
    from . import kept as shelf
    direct = single(args.run)
    if args.action in ("give", "find") and direct == bool(args.packet):
        raise WorkshopError("이 작품에는 packet이 없습니다. --packet을 빼고 다시 하세요." if direct else
                            "--packet에 받는 세션의 packet을 적어야 합니다.")
    match args.action:
        case "give" if direct:
            return show(args.item, args.detail)
        case "find" if direct:
            return browse(args.run, args.word, args.kind, args.engine, args.kind == "card", True)
        case "withdraw" if direct:
            raise WorkshopError("이 작품에는 재료를 전달한 기록이 없어 거둘 것이 없습니다. 그래픽은 gfx revoke로 "
                                "거둡니다.")
        case "browse":
            return browse(args.run, args.word, args.kind, args.engine, args.cards, args.detail)
        case "give":
            return give(args.run, args.packet, args.item, args.detail)
        case "find":
            return find(args.run, args.packet, args.word, args.kind, args.engine)
        case "withdraw":
            return withdraw(args.run, args.delivery, args.reason)
        case "draft":
            return shelf.draft(args.run, args.rev, args.graphic, args.name)
        case "keep":
            return shelf.keep(args.run, args.rev, args.graphic, args.name, args.version, args.scope)
        case "retire":
            return shelf.mark(args.run, args.item, "retired", args.reason)
        case "revoke":
            return shelf.mark(args.run, args.item, "revoked", args.reason)
