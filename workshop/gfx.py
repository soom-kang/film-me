"""감독이 그린 그래픽을 격리 VM에 넘기고, 돌아온 무음 영상만 받아 한 판에 묶는다.

이 기기에서는 감독의 코드를 실행하지 않는다. export는 요청 하나의 소스와 키트를 고정해 묶음으로 만들고,
사용자가 네트워크와 촬영본이 없는 VM으로 직접 옮겨 그린다. accept는 돌아온 output.mov를 다시 인코딩하고
사용자가 눈으로 확인한 알파 영상만 남긴다. 소스에서 거절하는 것들은 잘못된 요청을 일찍 돌려보내려는
것이며 VM의 격리를 대신하지 않는다.

    private/graphics/j01/
      record.json                 고정한 정의, 묶음 파일의 해시, 그릴 때까지 받은 자료와 재료
      bundle/                     VM으로 옮길 읽기 전용 묶음
      return/                     VM에서 가져온 output.mov와 receipt.json을 두는 곳
      result/                     다시 인코딩한 asset.mov와 result.json

묶음은 파일의 바이트로 확인한다. manifest_digest는 이름순으로 한 줄씩 `해시  이름`을 이은 글의 해시이고
renderer/shared.mjs의 sealed와 같은 식이다. bundle_digest는 엔트리와 키트, input_digest는 거기에 job.json까지
더한 값이다. renderer는 VM에 둘 workshop/renderer 파일의 값이며 package-lock.json도 함께 센다.

VM의 worker가 알리는 rendered는 그리기를 마쳤다는 뜻일 뿐이다. ready는 accept를 마친 뒤 이 모듈만 답한다.

계약 1.4는 packet, 해제, 사용자 확인 없이 같은 묶음과 VM을 쓴다. 이름이 _direct로 끝나는 함수가 맡으며, 거둔
그래픽은 장부 대신 private/graphics/revoked.json에 적는다.
"""

import hashlib
import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from . import catalog
from .bridge import encoded
from .core import (
    CLEAN, DIRECT_CONTRACTS, WorkshopError, balanced, confirm, contract_fields, creative, digest,
    ffmpeg, ffmpeg_args, file_digest, inside, lock, now, numbered, only_user, open_regular,
    parse_json, private_dir,
    read_bytes, regular, require_role, run_dir, safe_name, scratch, single, stable_digest, tool,
    write_json,
)
from .guard import Guard, received
from .library import play
from .place import private_names, reveals

FPS = 30
MAX_FRAMES = 900
MAX_SIZE = 1920, 1080
NOTE_LIMIT, SOURCE_LIMIT, EDIT_LIMIT = 16 << 10, 256 << 10, 8 << 20
MOVIE_LIMIT, ASSET_LIMIT, BLOCK_LIMIT = 2 << 30, 4 << 30, 256 << 20
# VM에 설치해 두는 렌더러의 파일. 여기서는 해시만 읽고 실행하지 않는다. worker.mjs의 RUNTIME_FILE과 같다.
RENDERER = Path(__file__).resolve().parent / "renderer"
RENDERER_FILE = re.compile(r"package(?:-lock)?\.json|[a-z]+\.(?:mjs|tsx)")
# 묶음 안에서 쓰는 엔트리 이름. 감독이 지은 이름은 VM에 넘기지 않는다.
ENTRIES = {"remotion": "index.tsx", "hyperframes": "index.html"}
# 소스가 제작 키트를 쓰는지 알아보는 표시와, 그때 꼭 있어야 할 파일
KIT_USE = {"remotion": re.compile(r"""\bfrom\s*(['"])\./kit\1"""),
           "hyperframes": re.compile(r"\bkit-[a-z]|\bvar\(\s*--(?:ink|accent)\b")}
KIT_ROOT = {"remotion": "kit/index.ts", "hyperframes": "kit/film.css"}
NEEDED = {"id", "engine", "entry", "size", "frames"}
OPTIONAL = {"job_id", "materials", "props", "seed", "note"}
RETURNED = {"output.mov", "receipt.json"}
# 앞선 계약의 job에만 있는 근거와, 1.4에서 거둔 그래픽의 기록
LEDGERED = ("bond", "packet", "session", "releases", "prior", "deliveries")
DROPPED = "revoked.json"
NUMBER = re.compile(r"j(0[1-9]|[1-9][0-9]+)")
REFERENCE = re.compile(r"[0-9A-Za-z가-힣][0-9A-Za-z가-힣._@:-]{0,95}")
RUNTIME = re.compile(r"[0-9A-Za-z][0-9A-Za-z .,;:+@()/_-]{0,159}")

# 소스에서 바로 거절할 것
HIDDEN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
LINK = re.compile(r"""\bimport\b([\w$*{},\s]{1,800}?)\bfrom\s*(['"])(\./kit|react|remotion)\2""")
LOADERS = {"staticFile", "Img", "AnimatedImage", "Audio", "Video", "Html5Audio", "Html5Video",
           "OffthreadVideo", "IFrame"}
ADDRESS = re.compile(r"(?i)\b(?!http://www\.w3\.org/(?:2000/svg|1999/x))[a-z][a-z0-9+.-]{1,15}://|"
                     r"(?:['\"`]|url\()//[\w-]|\bdata:(?:image|font|text|application|audio|video)/|"
                     r"\bjavascript:")
OUTSIDE = re.compile(
    r"\b(?:require|eval|fetch|Function|importScripts|sendBeacon)\s*\(|"
    r"\b(?:XMLHttpRequest|WebSocket|EventSource|RTCPeerConnection|SharedWorker|localStorage|"
    r"sessionStorage|indexedDB|globalThis)\b|\bnew\s+Worker\b|\bprocess\s*[.\[]|"
    r"\bnew\s+Date\b|\bDate\s*[.(]|\bperformance\s*\.|\bMath\s*\.\s*random\b")
# HTML은 렌더러가 만든 화면 안에 놓이는 조각이라 문서 틀과 바깥을 가리키는 태그가 없다.
SHELL = re.compile(r"(?i)<\s*/?\s*(?:html|head|body|base|meta|link|iframe|frame|object|embed|portal|"
                   r"form|img|audio|video|source)\b|\bdata-composition-")
POINTERS = re.compile(r"""(?i)(?<![\w-])(?:src|srcset|href|poster|action|formaction)\s*=\s*"""
                      r"""(?:"([^"]*)"|'([^']*)'|([^\s>"']*))|url\(\s*['"]?([^'")\s]*)""")


def opened(run):
    if not creative(run):
        raise WorkshopError("새 그래픽은 v1.2 이후 Run에서만 씁니다.")


def alike(first, second):
    """JSON 값이 종류까지 같은지. 파이썬의 ==는 true와 1을 같게 보지만 그 props로 그린 그림은 다르다."""
    return stable_digest(first) == stable_digest(second)


# 감독이 적은 입력

def take(path, what, limit):
    """크기를 정해 두고 일반 파일 하나를 읽는다. 링크나 다른 이름으로도 이어진 파일은 받지 않는다."""
    with open_regular(path, what) as file:
        data = file.read(limit + 1)
        if len(data) > limit or os.fstat(file.fileno()).st_nlink != 1:
            raise WorkshopError(f"{what}: 크기 한도를 넘거나 다른 파일과 이어진 파일입니다.")
    return data


def settle(raw):
    """그래픽 정의에서 그림을 정하는 값만 남긴다. job_id와 note가 달라도 같은 그림으로 본다."""
    if not isinstance(raw, dict) or raw.get("engine") not in tuple(ENTRIES):
        raise WorkshopError("graphics: 새로 그리는 그래픽의 engine은 remotion이나 hyperframes입니다.")
    missing, extra = NEEDED - raw.keys(), raw.keys() - NEEDED - OPTIONAL
    if missing or extra:
        raise WorkshopError(f"graphics: 빠진 필드 {sorted(missing)}, 지원하지 않는 필드 {len(extra)}개")
    name, engine, size, frames = (raw[key] for key in ("id", "engine", "size", "frames"))
    seed, props, materials = raw.get("seed", 0), raw.get("props", {}), raw.get("materials", [])
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][0-9A-Za-z_-]{0,39}", name):
        raise WorkshopError("graphics: id는 영문자로 시작하는 40자 안의 영문, 숫자, _, -입니다.")
    kind = re.escape(PurePosixPath(ENTRIES[engine]).suffix)
    if (not isinstance(raw["entry"], str)
            or not re.fullmatch(rf"gfx/{name}/[0-9A-Za-z][0-9A-Za-z_-]{{0,63}}{kind}", raw["entry"])):
        raise WorkshopError(f"{name}: entry는 gfx/{name}/ 바로 아래의 {ENTRIES[engine]} 같은 파일 "
                            "하나입니다.")
    if (not isinstance(size, list) or len(size) != 2
            or not all(type(value) is int and value % 2 == 0 and 16 <= value <= most
                       for value, most in zip(size, MAX_SIZE))):
        raise WorkshopError(f"{name}: size는 [너비, 높이]이고 16부터 1920x1080까지의 짝수입니다.")
    if type(frames) is not int or not 1 <= frames <= MAX_FRAMES:
        raise WorkshopError(f"{name}: frames는 1~{MAX_FRAMES}입니다. 더 길면 그래픽을 나누세요.")
    if type(seed) is not int or not 0 <= seed < 2**31:
        raise WorkshopError(f"{name}: seed는 0 이상의 정수입니다.")
    try:
        weight = len(json.dumps(props, ensure_ascii=False, allow_nan=False).encode())
    except ValueError:
        weight = NOTE_LIMIT + 1
    if not isinstance(props, dict) or weight > NOTE_LIMIT:
        raise WorkshopError(f"{name}: props는 {NOTE_LIMIT >> 10}KB 안의 JSON 객체입니다.")
    if (not isinstance(materials, list) or len(materials) > 8
            or not all(isinstance(item, str) and REFERENCE.fullmatch(item) for item in materials)
            or len(set(materials)) != len(materials)):
        raise WorkshopError(f"{name}: materials는 겹치지 않는 재료 번호 8개까지의 목록입니다.")
    return {"id": name, "engine": engine, "entry": raw["entry"], "size": size, "frames": frames,
            "seed": seed, "props": props, "materials": materials}


def screen(run, definition, data):
    """VM에 넘기기 전에 알 수 있는 잘못을 거절한다. 문구에 소스의 내용을 옮기지 않는다."""
    name, engine = definition["id"], definition["engine"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise WorkshopError(f"{name}: UTF-8로 쓴 소스만 받습니다.") from None
    whole = f"{text}\n{json.dumps(definition['props'], ensure_ascii=False)}"
    links = [found.groups() for found in LINK.finditer(text)] if engine == "remotion" else []
    if any(len(re.findall(word, text)) != len(links) for word in (r"\bimport\b", r"\bfrom\s*['\"]")):
        raise WorkshopError(f"{name}: TSX는 './kit', 'react', 'remotion'에서만 이름을 가져오고, HTML은 "
                            "아무것도 가져오지 않습니다. 주석에도 import라는 말을 쓰지 않습니다.")
    for clause, _, target in links:
        if target == "remotion" and ("*" in clause or LOADERS & set(re.findall(r"[\w$]+", clause))):
            raise WorkshopError(f"{name}: 파일, 이미지, 영상, 소리를 불러오는 Remotion 기능은 쓰지 않습니다.")
    if HIDDEN.search(whole) or ADDRESS.search(whole):
        raise WorkshopError(f"{name}: 소스와 props에 주소, 파일을 담은 data 값, 보이지 않는 제어 문자를 "
                            "넣지 않습니다.")
    if OUTSIDE.search(text):
        raise WorkshopError(f"{name}: 통신, 저장소, 실행 환경, 현재 시각, 난수를 쓰는 코드는 받지 않습니다. "
                            "frame과 seed로 움직임을 정하세요.")
    if engine == "hyperframes":
        aims = [next(value for value in found.groups() if value is not None)
                for found in POINTERS.finditer(text)]
        if SHELL.search(text) or not all(re.fullmatch(r"#[\w-]+", aim) for aim in aims):
            raise WorkshopError(f"{name}: HTML은 문서 틀이나 미디어 태그가 없는 조각이며, 같은 파일의 #id만 "
                                "가리킵니다.")
    if reveals(whole, private_names(run)):
        raise WorkshopError(f"{name}: 사적인 장소의 이름이 들어 있습니다. 글쓴이가 고쳐야 합니다.")


def kit_for(engine, data):
    """소스가 실제로 쓰는 제작 키트의 파일과 그 ID@버전. 쓰지 않으면 둘 다 비어 있다.

    감독이 적지 않아도 따라 들어가는 배포 파일이므로 전달 기록은 요구하지 않고 상태만 본다. 키트 없이 그린
    그래픽은 키트의 상태와 관계없이 만들 수 있다.
    """
    if not KIT_USE[engine].search(data.decode()):
        return {}, []
    items = [item for item in catalog.kit() if item.file.count("/") == 1 and item.engine == engine]
    files, refs = {item.file: item.data for item in items}, sorted(item.ref for item in items)
    if KIT_ROOT[engine] not in files:
        raise WorkshopError("제작 키트가 없습니다. workshop/kit을 확인하세요.")
    return files, refs


def manifest_digest(files):
    return digest("".join(f"{files[name]}  {name}\n" for name in sorted(files)).encode())


def renderer_digest():
    """VM의 렌더러가 이 기기에 있는 것과 같은 파일인지 견줄 값."""
    files = {path.name: digest(read_bytes(path, "렌더러")) for path in RENDERER.iterdir()
             if RENDERER_FILE.fullmatch(path.name)}
    if not {"package.json", "package-lock.json", "worker.mjs"} <= files.keys():
        raise WorkshopError("렌더러 파일이 모두 있지 않습니다. workshop/renderer의 package.json, "
                            "package-lock.json, worker.mjs를 확인하세요.")
    return manifest_digest(files)


def grounds(guard, bond):
    """이 세션이 지금까지 받은 자료. 지금 packet의 해제, 같은 세션의 앞선 packet, 거둔 전달의 수다.

    그림이 받은 자료와 무관하다는 감독의 말은 근거로 쓰지 않는다.
    """
    known = [row for row in guard.rows if row["type"] == "packet"
             and row["session"] == bond["session"]]
    live = {row["id"]: sorted(item["id"] for item in received(guard, row["packet"]))
            for row in known if row["id"] not in guard.lifted}
    names = {row["packet"] for row in known}
    given = sum(row["type"] == "delivery" and row["packet"] in names for row in guard.rows)
    gone = given - sum(map(len, live.values()))
    mine = live.pop(bond["id"])
    return mine, [{"bond": name, "releases": rows} for name, rows in sorted(live.items()) if rows], gone


def folder_of(run, kind, name):
    """그래픽을 요청하는 편집 폴더. 판의 이름만으로 폴더를 되찾으므로 후보에는 r01 같은 이름을 쓰지 않는다."""
    from .render import edit_folder  # 렌더가 편집을, 편집이 이 모듈을 먼저 읽으므로 쓸 때 불러온다.
    directory = edit_folder(run, kind, name)
    if kind == "pilot" and re.fullmatch(r"r[0-9]+", directory.name):
        raise WorkshopError("r01처럼 revision과 같은 이름의 후보에서는 그래픽을 만들지 않습니다.")
    return directory


def asked(directory, request_id):
    """요청 파일 하나에 적은 그래픽의 ID. 이 판의 요청이 아니면 받지 않는다."""
    request = parse_json(take(directory / "requests" / f"{request_id}.json", "요청", NOTE_LIMIT), "요청")
    graphic = request.get("graphic")
    if not isinstance(graphic, str) or request != {"request_id": request_id, "action": "gfx",
                                                   "rev": directory.name, "graphic": graphic}:
        raise WorkshopError("요청에는 request_id, action \"gfx\", rev, graphic만 이 판과 맞게 적습니다.")
    return graphic


def drafted(run, directory, body, graphic):
    """edit.json에 적은 정의 하나와 그 소스. VM에 넘길 수 없는 것은 여기서 거절한다."""
    edit = parse_json(body, "edit.json")
    listed = edit.get("graphics")
    found = [row for row in (listed if isinstance(listed, list) else ())
             if isinstance(row, dict) and row.get("id") == graphic]
    if edit.get("rev") != directory.name or len(found) != 1:
        raise WorkshopError("edit.json의 rev가 이 판과 다르거나, 요청한 그래픽이 graphics에 하나만 있지 "
                            "않습니다.")
    definition = settle(found[0])
    data = take(directory / definition["entry"], "그래픽 소스", SOURCE_LIMIT)
    screen(run, definition, data)
    return definition, data


def portrait(definition, data):
    """그림을 정하는 값의 해시. 이름, 엔트리, 적은 재료만 바꾼 것은 같은 그림이다."""
    return stable_digest([{key: definition[key] for key in ("engine", "size", "frames", "seed",
                                                            "props")}, digest(data)])


def gather(run, kind, name, request_id, packet):
    """요청문, 정의, 소스, 키트, 근거를 지금 상태로 한 번 읽는다. 아무것도 쓰지 않는다."""
    from .protected import owner, permit_graphics  # 보호 모듈도 이 모듈을 먼저 읽는다.

    directory, guard = folder_of(run, kind, name), Guard(run)
    bond = owner(guard, f"{kind}/{directory.name}", packet, True)
    require_role(run, bond["role"], bond["model"], bond["session"], allow=bond.get("allow"))
    request_id = numbered(request_id, "q")
    graphic = asked(directory, request_id)
    body = take(directory / "edit.json", "edit.json", EDIT_LIMIT)
    # 감독을 정하기 전의 Pilot과 다른 역할의 packet은 여기서 멈춘다.
    permit_graphics(run, body, bond)
    definition, data = drafted(run, directory, body, graphic)
    drawing = portrait(definition, data)
    if barred(guard, drawing):
        raise WorkshopError("거둔 그래픽과 같은 그림입니다. 그림을 정하는 값이나 소스를 고쳐 새로 요청하세요.")
    kit, kit_refs = kit_for(definition["engine"], data)
    contents = {ENTRIES[definition["engine"]]: data, **kit}
    sources = manifest_digest({name: digest(body) for name, body in contents.items()})
    ask = {"kind": kind, "rev": directory.name, "request_id": request_id, "definition": definition,
           "drawing": drawing, "bond": bond["id"], "packet": bond["packet"],
           "session": bond["session"], "kit_refs": kit_refs, "bundle_digest": sources,
           "contents": contents, "old": None, "same": None}
    if old := answered(run, ask):
        # 이미 만든 job의 상태만 묻는 것이다. 새 job의 조건은 보지 않고 answer가 지금의 권한을 본다.
        return ask | {"old": old["id"]}
    same = twin(run, definition, bond["id"], sources)
    if same:
        # 이미 그려서 확인한 것을 이어 쓰므로 그때의 전달을 물려받고, 그 뒤의 퇴역은 막지 않는다.
        deliveries, renderer = (same["binding"][key] for key in ("deliveries", "renderer"))
    else:
        # 보관한 재료의 소스를 그대로 옮기고 materials에 적지 않은 것은 여기서 멈춘다.
        catalog.require_source(data, definition["materials"])
        deliveries = [{"ref": ref, "delivery": catalog.require_given(run, bond["id"], ref)}
                      for ref in definition["materials"]]
        renderer = renderer_digest()
        if kit_refs:
            catalog.require_kit(kit_refs, new=True)
    releases, prior, gone = grounds(guard, bond)
    return ask | {"same": same, "releases": releases, "prior": prior, "withdrawn": gone,
                  "deliveries": deliveries, "renderer": renderer}


def pledge(ask):
    """확인하기 전과 잠근 뒤의 요청을 견줄 값. 파일은 해시로, 이어 쓸 그림은 그 기록으로 센다."""
    files = {name: digest(data) for name, data in ask["contents"].items()}
    return stable_digest({**ask, "contents": files, "same": ask["same"] and ask["same"]["binding"]})


# 보관한 job

def shelf(run):
    return private_dir(run, "graphics")


def records(run):
    names = [path.name for path in shelf(run).iterdir() if NUMBER.fullmatch(path.name)]
    return [pinned(shelf(run) / name)[0] for name in sorted(names, key=lambda name: int(name[1:]))]


def pinned(base):
    data = read_bytes(base / "record.json", "그래픽 기록")
    record = parse_json(data, "그래픽 기록")
    if record.get("id") != base.name:
        raise WorkshopError("그래픽 기록이 job 번호와 맞지 않습니다.")
    return record, digest(data)


def traces(base):
    """이 job의 그림과 결과를 알아볼 해시. 기록이 깨져 있어도 철회는 할 수 있게 읽히는 것만 준다."""
    found = []
    for name, keys in (("record.json", ("drawing",)),
                       ("result/result.json", ("sha256", "received_sha256"))):
        try:
            row = parse_json(read_bytes(base / name, "그래픽 기록"), "그래픽 기록")
        except WorkshopError:
            continue
        found += [row[key] for key in keys if isinstance(row.get(key), str)]
    return found


def marks_of(job):
    """들여온 job이나 장부에 남긴 job을 알아볼 해시. traces와 같은 값이다."""
    facts = job["binding"]
    return [job["sha256"], *(facts[key] for key in ("drawing", "received_sha256") if key in facts)]


def barred(guard, *hashes):
    """거둔 그래픽과 같은 그림이거나 결과의 내용이 같은지. 번호가 달라도 막는다.

    철회는 job 번호(j01)를 가리키고 장부의 graphic 기록은 번호(B0001)가 따로 있으므로 그 안의 job을
    본다. 판에 쓴 적이 없는 그림은 철회할 때 함께 적어 둔 해시로 찾는다.
    """
    gone = set()
    for row in guard.rows:
        if row["type"] == "revoke":
            gone.update(row.get("traces", ()))
        elif row["type"] == "graphic" and guard.lifted & {row["id"], row["job"]["id"]}:
            gone.update(marks_of(row["job"]))
    return not gone.isdisjoint(hashes)


def lawful(guard, facts):
    """job을 거두지 않았고, 그릴 때까지 받은 전달과 packet, 재료, 키트가 모두 지금도 유효한지 본다.

    facts는 record.json이나 장부에 남긴 binding이다. 적힌 해제만 하나씩 본다. packet 전체를 훑으면 이
    그림이 든 구간본의 해제가 다시 이 그림을 묻는다. 퇴역한 재료와 키트는 막지 않는다.
    """
    name = facts["id"]
    if name in guard.lifted:
        raise WorkshopError(f"{name}: 거둔 그래픽입니다. 고친 소스로 새로 요청하세요.")
    copies = guard.copies()
    for part in ({"bond": facts["bond"], "releases": facts["releases"]}, *facts["prior"]):
        guard.row(part["bond"], "packet")
        if part["bond"] in guard.lifted:
            raise WorkshopError(f"{name}: 그래픽을 그린 세션의 packet을 거뒀습니다. 새 요청이 필요합니다.")
        for item in part["releases"]:
            copy = copies.get(item)
            if (guard.standing(guard.row(item, "release")) or not copy or copy["bond"] != part["bond"]
                    or guard.loose(copy)):
                raise WorkshopError(f"{name}: 그릴 때까지 받은 {item}을 더 쓸 수 없습니다. 새 요청이 "
                                    "필요합니다.")
    if [row["ref"] for row in facts["deliveries"]] != facts["definition"]["materials"]:
        raise WorkshopError(f"{name}: 재료를 전달한 기록이 정의와 맞지 않습니다. 새 요청이 필요합니다.")
    for row in facts["deliveries"]:
        catalog.require_delivery(guard.run, facts["bond"], row["ref"], row["delivery"])
    if facts["kit_refs"]:
        catalog.require_kit(facts["kit_refs"])


def require_author(guard, facts):
    """그린 packet이 살아 있고, 그 역할, 모델, 세션이 실작 허용 기록과 run.json의 감독 그대로인지 본다.

    결과를 받아들이거나, ready라고 답하거나, 판에 다시 쓸 때마다 재료를 적었는지와 관계없이 지금 기록으로
    본다. 철회와 정리는 이 확인이 막힌 뒤에도 해야 하므로 lawful에는 넣지 않는다.
    """
    bond = catalog.recipient(guard, facts["packet"])
    if [bond["id"], bond["session"]] != [facts["bond"], facts["session"]]:
        raise WorkshopError(f"{facts['id']}: 그래픽을 그린 packet이 지금의 감독이 맡은 packet과 다릅니다. 새 "
                            "요청이 필요합니다.")


def intact(base, record):
    """내보낸 묶음의 파일이 적어 둔 바이트 그대로인지 본다."""
    if (any(digest(read_bytes(base / "bundle" / name, "그래픽 소스")) != value
            for name, value in record["files"].items())
            or manifest_digest(record["files"]) != record["input_digest"]):
        raise WorkshopError(f"{base.name}: 보관한 묶음이 내보낼 때와 다릅니다. 새로 요청하세요.")


def unpack(base):
    """job 폴더 하나를 적힌 해시와 맞춰 읽는다. private/graphics와 동결본의 모양이 같다."""
    record, sealed = pinned(base)
    if not os.path.lexists(base / "result"):
        raise WorkshopError(f"{base.name}: 아직 들여오지 않은 그래픽입니다. 사용자가 VM에서 그린 결과를 "
                            "gfx accept로 확인해야 합니다.")
    data = read_bytes(base / "result" / "result.json", "그래픽 결과")
    result, asset = parse_json(data, "그래픽 결과"), base / "result" / "asset.mov"
    intact(base, record)
    if (result["id"] != record["id"]
            or file_digest(regular(asset, "그래픽 결과")) != result["sha256"]):
        raise WorkshopError(f"{base.name}: 보관한 그래픽이 들여올 때와 다릅니다. 새로 요청하세요.")
    spec = record["definition"]
    direct = record.get("contract", {}).get("workshop_contract") in DIRECT_CONTRACTS
    facts = {key: record[key] for key in ("id", "run", "kind", "rev", "bond", "packet", "session",
                                          "releases", "prior", "deliveries", "kit_refs", "definition",
                                          "drawing", "renderer", "bundle_digest", "input_digest")
             if not (direct and key in LEDGERED)}
    facts |= {"source_sha256": record["files"][ENTRIES[spec["engine"]]], "runtime": result["runtime"],
              "received_sha256": result["received_sha256"], "asset_sha256": result["sha256"],
              "record_sha256": sealed, "result_sha256": digest(data)}
    job = {"id": record["id"], "frames": spec["frames"], "size": spec["size"], "path": asset,
           "sha256": result["sha256"], "materials": spec["materials"], "binding": facts}
    return job if direct else job | {"releases": record["releases"]}


# 편집과 동결이 쓰는 함수

def resolve(run, rev, definition, bond_id, frozen=None):
    """그래픽 정의를 이 판을 맡은 packet이 들여온 job으로 푼다. 다른 판이나 달라진 소스면 멈춘다.

    frozen이 있으면 파일은 그 동결본에서만 읽는다. 허락은 어느 쪽이든 지금의 기록으로 본다.
    """
    opened(run)
    run, wanted = safe_name(run, "RUN_ID"), settle(definition)
    name = definition.get("job_id")
    if not isinstance(name, str) or not name:
        raise WorkshopError(f"{wanted['id']}: job_id가 없습니다. gfx로 요청해 받은 번호를 적으세요.")
    if single(run):
        return resolve_direct(run, rev, wanted, name, frozen)
    job = unpack((Path(frozen) if frozen else private_dir(run)) / "graphics" / numbered(name, "j"))
    facts = job["binding"]
    if [facts["run"], facts["rev"], facts["bond"]] != [run, rev, bond_id]:
        raise WorkshopError(f"{name}: 다른 판이나 다른 packet이 만든 그래픽입니다. 이 판에서 새로 요청하세요.")
    if not alike(facts["definition"], wanted):
        raise WorkshopError(f"{name}: job을 만든 뒤 그래픽 정의가 바뀌었습니다. 새 번호로 요청하세요.")
    guard = Guard(run)
    current(run, job, guard)
    if not frozen:
        home = f"work/film-flow/{run}/{facts['kind']}/{rev}"
        source = inside(f"{home}/{wanted['entry']}", f"{home}/gfx")
        if digest(take(source, "그래픽 소스", SOURCE_LIMIT)) != facts["source_sha256"]:
            raise WorkshopError(f"{name}: job을 만든 뒤 소스가 바뀌었습니다. 새 번호로 요청하세요.")
        require_author(guard, facts)
    return job


def current(run, job, guard=None):
    """지금도 쓸 수 있는 job이면 None이고 아니면 멈춘다. 동결한 job에도 똑같이 쓴다.

    job에서는 번호, 해시, binding만 읽으므로 장부에 남긴 기록으로도 물을 수 있다. Guard.current가 자신을
    넘기면 그 판단을 이어 쓰므로 근거가 서로를 가리켜도 되풀이하지 않는다. 동결한 결정은 근거로 쓰지 않는다.
    """
    facts = job["binding"]
    if ([facts["run"], facts["id"], facts["asset_sha256"]]
            != [safe_name(run, "RUN_ID"), job["id"], job["sha256"]]):
        raise WorkshopError("다른 Run에서 만들었거나 기록이 서로 맞지 않는 그래픽입니다.")
    if single(run):
        if dropped(run, facts["id"], *marks_of(job)):
            raise WorkshopError(f"{facts['id']}: 거둔 그래픽과 내용이 같습니다. 고친 소스로 새로 요청하세요.")
        require_stock(facts)
        return
    guard = guard if guard and guard.live_ledger else Guard(run)
    if barred(guard, *marks_of(job)):
        raise WorkshopError(f"{facts['id']}: 거둔 그래픽과 내용이 같습니다. 고친 소스로 새로 요청하세요.")
    lawful(guard, facts)


def freeze(job, home):
    """고정한 소스와 결과를 동결 폴더의 graphics/번호에 둔다. 원래 job 폴더가 없어져도 남는다."""
    source, target = job["path"].parents[1], Path(home) / "graphics" / job["id"]
    record, _ = pinned(source)
    target.mkdir(mode=0o700, parents=True)
    for name in ("record.json", "result/result.json", "result/asset.mov",
                 *(f"bundle/{name}" for name in record["files"])):
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        os.link(regular(source / name, "그래픽"), target / name)
    if not alike(unpack(target)["binding"], job["binding"]):
        raise WorkshopError(f"{job['id']}: 동결하는 동안 그래픽이 바뀌었습니다. 다시 만드세요.")


# 1단계. VM으로 내보내기

def answered(run, ask):
    """같은 요청 번호로 이미 만든 job. 입력이 다르면 새 번호를 요구한다."""
    for record in records(run):
        if all(record[key] == ask[key] for key in ("kind", "rev", "request_id")):
            # 1.4의 요청에는 packet이 없으므로 양쪽 모두 빈 값이다.
            if any(not alike(record.get(key), ask.get(key)) for key in ("definition", "drawing", "bond")):
                raise WorkshopError("이미 쓴 요청 번호입니다. 정의나 소스나 담당이 바뀌었으면 새 번호로 "
                                    "요청하세요.")
            return record
    return None


def twin(run, definition, bond_id, sources):
    """같은 packet이 앞서 들여온, 정의와 묶음의 바이트가 같은 그림. 유효하면 VM을 다시 거치지 않는다.

    packet, 감독, 실작 허용 기록은 gather가 재료의 유무와 관계없이 이 앞에서 이미 봤다.
    """
    wanted = [definition, bond_id, sources]
    for record in records(run):
        if not alike([record["definition"], record["bond"], record["bundle_digest"]], wanted):
            continue
        try:
            job = unpack(shelf(run) / record["id"])
            current(run, job)
        except WorkshopError:
            continue
        return job
    return None


def export(run, kind, name, request_id, packet=None):
    """사용자가 요청 하나를 고정한다. 같은 요청을 다시 부르면 만들지 않고 지금 상태만 돌려준다."""
    opened(run)
    if single(run):
        return export_direct(run, kind, name, request_id, packet)
    ask = gather(run, kind, name, request_id, packet)
    if ask["old"]:
        return answer(Guard(run), shelf(run) / ask["old"])
    spec, same = ask["definition"], ask["same"]
    width, height = spec["size"]
    plan = (f"{same['id']}에서 이미 그려 확인한 같은 그림이므로 그 결과를 이어 씁니다." if same else
            "모델이 쓴 코드이므로 이 기기에서는 실행하지 않습니다. 네트워크, 촬영본, 이 기기의 폴더와 소켓에 "
            "닿지 않는 전용 VM으로 직접 옮기고, 비어 있는 출력 폴더 하나만 주어 그리겠습니다.")
    confirm(f"{ask['packet']} packet의 세션이 쓴 그래픽 {spec['id']}({spec['engine']}, {width}x{height}, "
            f"{spec['frames']}프레임)을 {ask['rev']}에 묶습니다.\n{plan}", ask["request_id"])
    with lock(run_dir(run), wait=True):
        latest = gather(run, kind, name, request_id, packet)
        if latest["old"]:
            return answer(Guard(run), shelf(run) / latest["old"])
        if pledge(latest) != pledge(ask):
            raise WorkshopError("확인하는 동안 요청, 소스, 키트나 받은 자료가 바뀌었습니다. 다시 하세요.")
        base = build(run, latest)
    if not same:
        where = f"이 Run의 private/graphics/{base.name}"
        print(f"{where}/bundle을 VM의 읽기 전용 입력으로 옮기세요. 끝나면 output.mov와 receipt.json만 "
              f"{where}/return에 두고 gfx accept를 실행하세요.")
    return answer(Guard(run), base)


def build(run, ask):
    """묶음과 기록을 임시 폴더에서 끝까지 만든 뒤 다음 번호로 한꺼번에 놓는다."""
    spec, contents, same = (ask[key] for key in ("definition", "contents", "same"))
    files = {name: digest(data) for name, data in contents.items()}
    number = max((int(row["id"][1:]) for row in records(run)), default=0) + 1
    base = shelf(run) / f"j{number:02d}"
    order = {"id": base.name, "engine": spec["engine"], "size": spec["size"],
             "frames": spec["frames"], "fps": 25 if balanced(run) else FPS,
             "seed": spec["seed"], "props": spec["props"],
             "renderer": ask["renderer"], "bundle_digest": ask["bundle_digest"]}
    with scratch(run) as room:
        fresh = room / base.name
        for name in ("bundle", "return"):
            (fresh / name).mkdir(parents=True)
        for name, data in contents.items():
            target = fresh / "bundle" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            target.chmod(0o400)
        write_json(fresh / "bundle" / "job.json", order, mode=0o400)
        files["job.json"] = file_digest(fresh / "bundle" / "job.json")
        write_json(fresh / "record.json", {
            "id": base.name, "run": safe_name(run, "RUN_ID"),
            **{key: value for key, value in ask.items() if key not in ("contents", "old", "same")},
            "contract": contract_fields(run), "files": files, "input_digest": manifest_digest(files),
            "at": now()}, mode=0o400)
        if same:
            (fresh / "result").mkdir()
            os.link(same["path"], fresh / "result" / "asset.mov")
            before = parse_json(read_bytes(same["path"].with_name("result.json"), "그래픽 결과"),
                                "그래픽 결과")
            write_json(fresh / "result" / "result.json",
                       before | {"id": base.name, "from": same["id"]}, mode=0o400)
        os.rename(fresh, base)
    bundle = base / "bundle"
    for place in [*(path for path in list(bundle.rglob("*")) if path.is_dir()), bundle]:
        place.chmod(0o500)
    return base


# 2단계. 결과 받아들이기

def receive(place, record, room):
    """사용자가 옮겨 둔 두 파일이 이 묶음의 결과인지 보고, 영상만 임시 폴더로 복사한다.

    input_digest는 VM의 렌더러가 실제로 읽은 job.json, 엔트리, 키트의 바이트에서 직접 센 값이다.
    """
    names = {item.name for item in place.iterdir() if not item.name.startswith(".")}
    if names != RETURNED:
        raise WorkshopError("return 폴더에는 output.mov와 receipt.json만 둡니다.")
    note = parse_json(take(place / "receipt.json", "receipt.json", NOTE_LIMIT), "receipt.json")
    wanted = {"id": record["id"], "engine": record["definition"]["engine"],
              **{key: record[key] for key in ("bundle_digest", "input_digest")}}
    if (note.keys() != {*wanted, "runtime", "sha256"}
            or any(note[key] != value for key, value in wanted.items())
            or not isinstance(note["runtime"], str) or not RUNTIME.fullmatch(note["runtime"])):
        raise WorkshopError("receipt.json이 이 묶음의 결과가 아닙니다. 다른 job의 결과인지 확인하세요.")
    seen, left = hashlib.sha256(), MOVIE_LIMIT
    with (open_regular(place / "output.mov", "output.mov") as file,
          open(room / "received.mov", "xb") as sink):
        while chunk := file.read(1 << 20):
            left -= len(chunk)
            if left < 0:
                raise WorkshopError("output.mov가 크기 한도를 넘습니다.")
            seen.update(chunk)
            sink.write(chunk)
    if seen.hexdigest() != note["sha256"]:
        raise WorkshopError("output.mov가 receipt.json에 적힌 파일과 다릅니다. 다시 옮기세요.")
    return {"runtime": note["runtime"], "received_sha256": note["sha256"]}


def decode(args, room, seconds):
    """믿을 수 없는 영상을 여는 도구만 여기서 실행한다. 환경 변수를 주지 않고 시간과 출력을 제한한다."""
    with (tempfile.TemporaryFile(dir=room) as said, tempfile.TemporaryFile(dir=room) as log):
        try:
            done = subprocess.run([str(arg) for arg in args], cwd=room, env={"PATH": os.defpath},
                                  stdin=subprocess.DEVNULL, stdout=said, stderr=log, timeout=seconds)
        except subprocess.TimeoutExpired:
            raise WorkshopError("받은 영상을 정한 시간 안에 읽지 못해 버렸습니다.") from None
        said.seek(0)
        log.seek(0)
        if done.returncode or log.read(1):
            raise WorkshopError("받은 영상이 손상되었거나 약속한 형식이 아니어서 버렸습니다.")
        return said.read(1 << 20)


def normalize(definition, room, fps=FPS):
    """무음 ProRes 4444 한 줄기만 받아 무손실 RGBA로 다시 인코딩한다. 받은 파일은 남기지 않는다."""
    (width, height), frames = definition["size"], definition["frames"]
    source = ["-protocol_whitelist", "file", "-f", "mov"]
    told = parse_json(decode([tool("ffprobe"), "-v", "error", "-max_alloc", BLOCK_LIMIT, *source,
                              "-show_streams", "-of", "json", "received.mov"], room, 60),
                      "받은 영상 정보")
    rows = told.get("streams") or []
    row = rows[0] if len(rows) == 1 else {}
    wanted = {"codec_type": "video", "codec_name": "prores", "width": width, "height": height,
              "r_frame_rate": f"{fps}/1", "avg_frame_rate": f"{fps}/1", "start_pts": 0,
              "nb_frames": str(frames), "color_space": "bt709"}
    if (any(row.get(key) != value for key, value in wanted.items())
            or row.get("codec_tag_string") not in ("ap4h", "ap4x")
            or not str(row.get("pix_fmt")).startswith("yuva444p")
            or row.get("sample_aspect_ratio", "1:1") not in ("1:1", "0:1")
            or row.get("color_range", "tv") != "tv"
            or any("rotation" in item for item in row.get("side_data_list", []))):
        raise WorkshopError(f"output.mov는 소리와 다른 줄기가 없는 {width}x{height}, {fps}fps, "
                            f"{frames}프레임의 알파 ProRes 4444(bt709)여야 합니다.")
    look = ("scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,"
            f"format=rgba64be,setsar=1,settb=1/{fps},setpts=N")
    decode(ffmpeg_args(
        "-max_alloc", BLOCK_LIMIT, "-progress", "made.progress", *source, "-i", "received.mov",
        "-map", "0:v:0", "-vf", look, "-fps_mode", "passthrough", "-enc_time_base", f"1:{fps}",
        "-c:v", "png", "-video_track_timescale", fps * 1000, "-fs", ASSET_LIMIT, *CLEAN, "-an",
        "result/asset.mov"), room, 60 + frames * 2)
    if encoded(room / "made.progress") != frames:
        raise WorkshopError("받은 영상의 화면 수가 다르거나 결과가 크기 한도를 넘어 버렸습니다.")


def show(definition, room):
    """투명한 곳에 숨은 글자도 보이도록 검은 바탕과 흰 바탕을 나란히 놓고, 짧으면 되풀이해 재생한다."""
    (width, height), frames = definition["size"], definition["frames"]
    turns = max(1, math.ceil(6 * FPS / frames))
    floors = "".join(f"color=c={shade}:s={width}x{height}:r={FPS},trim=end_frame={frames * turns}"
                     f"[{shade}];" for shade in ("black", "white"))
    graph = (f"{floors}[0:v]split=2[a][b];[black][a]overlay=format=rgb[x];[white][b]overlay=format=rgb"
             f"[y];[x][y]{'vstack' if width >= height else 'hstack'},"
             "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[out]")
    ffmpeg("-stream_loop", turns - 1, "-protocol_whitelist", "file", "-f", "mov", "-i",
           "result/asset.mov", "-filter_complex", graph, "-map", "[out]", "-frames:v", frames * turns,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", *CLEAN, "-an", "review.mp4",
           cwd=room)
    play(room / "review.mp4")


def accept(run, name, packet=None):
    """사용자가 VM의 결과를 직접 보고 확인한다. 확인하지 않으면 아무것도 등록하지 않는다.

    그린 packet과 감독과 실작 허용 기록은 보기 전에 한 번, 다 본 뒤 잠근 채로 놓기 직전에 다시 읽는다.
    """
    opened(run)
    if single(run):
        return accept_direct(run, name, packet)
    only_user()
    base = shelf(run) / numbered(name, "j")
    record, sealed = pinned(base)
    if packet and safe_name(packet, "packet 이름") != record["packet"]:
        raise WorkshopError("이 packet이 그린 그래픽이 아닙니다. gfx status로 번호를 확인하세요.")
    guard = Guard(run)
    if os.path.lexists(base / "result"):
        return answer(guard, base)
    lawful(guard, record)
    require_author(guard, record)
    intact(base, record)
    spec = record["definition"]
    with scratch(run) as room:
        made = room / "result"
        made.mkdir(mode=0o700)
        facts = receive(base / "return", record, room)
        normalize(spec, room)
        content = file_digest(made / "asset.mov")
        marks = record["drawing"], facts["received_sha256"], content
        if barred(Guard(run), *marks):
            raise WorkshopError("거둔 그래픽과 내용이 같습니다. 고친 소스로 새로 요청하세요.")
        show(spec, room)
        gone = (f"이 세션이 받았다가 거둔 자료 {record['withdrawn']}건의 내용도 없습니다. "
                if record["withdrawn"] else "")
        confirm(f"{record['id']}의 그림을 검은 바탕과 흰 바탕에서 처음부터 끝까지 봤습니다. 가린 사람, 지운 "
                "말, 사적인 장소, 받지 않은 자료의 내용이 없고, 확인하지 않은 대사나 지명이 그려져 있지 "
                f"않습니다. {gone}\n네트워크와 촬영본을 막은 VM에서 이 묶음만 그려 직접 옮긴 결과입니다.",
                record["id"])
        (made / "asset.mov").chmod(0o400)
        write_json(made / "result.json", {"id": record["id"], **facts, "sha256": content,
                                          "input_digest": record["input_digest"],
                                          "confirmed_at": now()}, mode=0o400)
        with lock(run_dir(run), wait=True):
            if os.path.lexists(base / "result") or pinned(base)[1] != sealed:
                raise WorkshopError("확인하는 동안 이 job이 바뀌었습니다. gfx status로 확인하세요.")
            intact(base, record)
            if file_digest(regular(made / "asset.mov", "그래픽 결과")) != content:
                raise WorkshopError("확인하는 동안 결과가 바뀌어 버렸습니다. 다시 하세요.")
            # 재료 상태, 감독, 실작 허용 기록은 Run 잠금 밖에서도 바뀐다. 큰 파일을 읽은 뒤 놓기 직전에 본다.
            guard = Guard(run)
            if barred(guard, *marks):
                raise WorkshopError("확인하는 동안 같은 그래픽을 거뒀습니다. 고친 소스로 새로 요청하세요.")
            lawful(guard, record)
            require_author(guard, record)
            os.rename(made, base / "result")
    return answer(Guard(run), base)


# 상태와 철회

def face(record):
    spec = record["definition"]
    return {"request_id": record["request_id"], "job_id": record["id"], "graphic": spec["id"],
            "rev": record["rev"], "frames": spec["frames"], "size": spec["size"]}


def answer(guard, base):
    """감독에게 돌려줘도 되는 번호와 상태만 준다. 경로, 세션, 원인의 자세한 글은 넣지 않는다."""
    record, _ = pinned(base)
    row = face(record)
    if record["id"] in guard.lifted or barred(guard, *traces(base)):
        return row | {"state": "failed", "code": "revoked"}
    try:
        lawful(guard, record)
        require_author(guard, record)
    except (OSError, WorkshopError):
        return row | {"state": "held", "code": "rights"}
    if not os.path.lexists(base / "result"):
        return row | {"state": "held", "code": "render"}
    try:
        unpack(base)
    except WorkshopError:
        return row | {"state": "unknown", "code": "record"}
    return row | {"state": "ready"}


def status(run, name=None):
    opened(run)
    with lock(run_dir(run)):
        guard = None if single(run) else Guard(run)
        if guard:
            guard.sweep()
        names = [numbered(name, "j")] if name else [row["id"] for row in records(run)]
        if not guard:
            return {"graphics": [answer_direct(run, shelf(run) / item) for item in names]}
        return {"graphics": [answer(guard, shelf(run) / item) for item in names]}


def revoke(run, name, reason):
    """그림을 거둔다. 그림이나 결과가 같은 다른 job도 함께 거두고, 맞지 않는 전달본을 격리한다.

    알아볼 해시를 철회 기록에 함께 적어, 판에 쓴 적이 없거나 job 폴더가 없어져도 다시 등록하지 못하게 한다.
    """
    opened(run)
    name = numbered(name, "j")
    if not reason.strip():
        raise WorkshopError("철회 이유를 적어야 합니다.")
    if single(run):
        return revoke_direct(run, name, reason)
    with lock(run_dir(run), wait=True):
        guard = Guard(run)
        known = {path.name: traces(path) for path in sorted(shelf(run).iterdir())
                 if NUMBER.fullmatch(path.name)}
        for row in guard.rows:
            if row["type"] == "graphic":
                known.setdefault(row["job"]["id"], []).extend(marks_of(row["job"]))
        if name not in known:
            raise WorkshopError("그런 그래픽이 없습니다.")
        before, chosen = set(guard.closed), set(known[name])
        added = [guard.add("revoke", ref=other, reason=reason, traces=sorted(set(marks)))["id"]
                 for other, marks in known.items() if other not in guard.lifted
                 and (other == name or not chosen.isdisjoint(marks))]
        moved = guard.sweep()
    return {"decisions": added, "withdrawn": moved,
            "unusable_releases": sorted(guard.closed - before)}


# 계약 1.4. 정의와 소스가 같은 그림은 Run 전체에서 이어 쓴다. 소스는 여기서도 VM 밖에서 실행하지 않는다.

def without_packet(packet):
    if packet:
        raise WorkshopError("이 작품에는 packet이 없습니다. --packet을 빼고 다시 하세요.")


def drops(run):
    path = shelf(run) / DROPPED
    if not os.path.lexists(path):
        return []
    rows = parse_json(read_bytes(path, "거둔 그래픽 기록"), "거둔 그래픽 기록").get("rows")
    if (not isinstance(rows, list) or not all(isinstance(row, dict) and isinstance(row.get("id"), str)
                                              and isinstance(row.get("traces"), list) for row in rows)):
        raise WorkshopError("거둔 그래픽 기록의 형식이 잘못되었습니다. 그래픽을 쓰지 않습니다.")
    return rows


def dropped(run, name, *hashes):
    """거둔 그래픽인지. 번호가 달라도 그림이나 결과의 내용이 같으면 막는다."""
    return any(row["id"] == name or not set(row["traces"]).isdisjoint(hashes) for row in drops(run))


def require_stock(facts):
    """그릴 때 쓴 재료와 키트를 철회하지 않았는지. 퇴역은 이미 만든 그림을 막지 않는다."""
    for ref in facts["definition"]["materials"]:
        catalog.require(ref)
    if facts["kit_refs"]:
        catalog.require_kit(facts["kit_refs"])


def overtaken(run, record):
    """요청한 뒤 그 판의 정의나 소스가 바뀌었는지. 늦게 온 결과를 새 편집에 섞지 않는다."""
    try:
        directory = folder_of(run, record["kind"], record["rev"])
        body = take(directory / "edit.json", "edit.json", EDIT_LIMIT)
        definition, data = drafted(run, directory, body, record["definition"]["id"])
    except (OSError, WorkshopError):
        return True
    return not alike([definition, portrait(definition, data)],
                     [record["definition"], record["drawing"]])


def answer_direct(run, base):
    """번호와 상태. 그릴 차례면 VM으로 옮길 묶음과 결과를 돌려놓을 자리의 상대 경로도 준다."""
    record, _ = pinned(base)
    row = face(record)
    if dropped(run, record["id"], *traces(base)):
        return row | {"state": "failed", "code": "revoked"}
    try:
        require_stock(record)
    except (OSError, WorkshopError):
        return row | {"state": "failed", "code": "materials"}
    if not os.path.lexists(base / "result"):
        if overtaken(run, record):
            return row | {"state": "failed", "code": "expired"}
        home = f"work/film-flow/{record['run']}/private/graphics/{record['id']}"
        return row | {"state": "held", "code": "render", "bundle": f"{home}/bundle",
                      "return": f"{home}/return"}
    try:
        unpack(base)
    except WorkshopError:
        return row | {"state": "unknown", "code": "record"}
    return row | {"state": "ready"}


def drawn_before(run, ask):
    """같은 그림을 이미 받았거나 그리는 중인 job. 판이 달라도 이어 쓰고 VM에 다시 보내지 않는다."""
    wanted = [ask["definition"], ask["bundle_digest"]]
    for record in reversed(records(run)):
        if not alike([record["definition"], record["bundle_digest"]], wanted):
            continue
        state = answer_direct(run, shelf(run) / record["id"])["state"]
        # 기다리는 동안 렌더러가 바뀌었으면 VM이 그 묶음을 받지 않으므로 새로 만든다.
        if state == "ready" or (state == "held" and record["renderer"] == renderer_digest()):
            return record
    return None


def export_direct(run, kind, name, request_id, packet):
    """요청 하나를 고정해 VM으로 옮길 묶음을 만든다. 대기 중이거나 끝난 같은 그림이 있으면 거기에 잇는다."""
    without_packet(packet)
    if kind == "pilot" and balanced(run):
        raise WorkshopError("Pilot은 VM 그래픽 요청을 받지 않습니다. 내장 효과를 쓰세요.")
    request_id = numbered(request_id, "q")
    with lock(run_dir(run), wait=True):
        directory = folder_of(run, kind, name)
        graphic = asked(directory, request_id)
        body = take(directory / "edit.json", "edit.json", EDIT_LIMIT)
        definition, data = drafted(run, directory, body, graphic)
        drawing = portrait(definition, data)
        if dropped(run, None, drawing):
            raise WorkshopError("거둔 그래픽과 같은 그림입니다. 그림을 정하는 값이나 소스를 고쳐 새로 요청하세요.")
        kit, kit_refs = kit_for(definition["engine"], data)
        contents = {ENTRIES[definition["engine"]]: data, **kit}
        ask = {"kind": kind, "rev": directory.name, "request_id": request_id, "definition": definition,
               "drawing": drawing, "kit_refs": kit_refs, "contents": contents, "same": None,
               "bundle_digest": manifest_digest({file: digest(part) for file, part in contents.items()})}
        if old := answered(run, ask) or drawn_before(run, ask):
            return answer_direct(run, shelf(run) / old["id"])
        catalog.use(data, definition["materials"])
        if kit_refs:
            catalog.require_kit(kit_refs, new=True)
        return answer_direct(run, build(run, ask | {"renderer": renderer_digest()}))


def require_open(run, base, record, *hashes):
    """결과를 받아도 되는 요청인지. 열기 전과 제자리에 놓기 직전에 똑같이 본다."""
    if dropped(run, record["id"], record["drawing"], *hashes):
        raise WorkshopError("거둔 그래픽과 내용이 같습니다. 고친 소스로 새로 요청하세요.")
    require_stock(record)
    if overtaken(run, record):
        raise WorkshopError(f"{record['id']}: 요청한 뒤 그래픽의 정의나 소스가 바뀌어 만료되었습니다. 새 번호로 "
                            "요청하세요.")
    intact(base, record)


def accept_direct(run, name, packet):
    """VM의 결과를 형식까지 확인하고 다시 인코딩해 받는다. 그림이 맞는지는 감독이 range나 시안에서 본다."""
    without_packet(packet)
    base = shelf(run) / numbered(name, "j")
    record, sealed = pinned(base)
    if os.path.lexists(base / "result"):
        return answer_direct(run, base)
    require_open(run, base, record)
    with scratch(run) as room:
        made = room / "result"
        made.mkdir(mode=0o700)
        facts = receive(base / "return", record, room)
        normalize(record["definition"], room, 25 if balanced(run) else FPS)
        content = file_digest(regular(made / "asset.mov", "그래픽 결과"))
        (made / "asset.mov").chmod(0o400)
        write_json(made / "result.json", {"id": record["id"], **facts, "sha256": content,
                                          "input_digest": record["input_digest"],
                                          "accepted_at": now()}, mode=0o400)
        with lock(run_dir(run), wait=True):
            if os.path.lexists(base / "result") or pinned(base)[1] != sealed:
                raise WorkshopError("받는 동안 이 job이 바뀌었습니다. gfx status로 확인하세요.")
            require_open(run, base, record, facts["received_sha256"], content)
            os.rename(made, base / "result")
    return answer_direct(run, base)


def resolve_direct(run, rev, wanted, name, frozen):
    """그래픽 정의를 이 Run에서 받은 job으로 푼다. 정의와 소스가 같으면 처음 요청한 판이 달라도 된다."""
    job = unpack((Path(frozen) if frozen else private_dir(run)) / "graphics" / numbered(name, "j"))
    facts = job["binding"]
    if facts["run"] != run or not alike(facts["definition"], wanted):
        raise WorkshopError(f"{name}: 이 작품에서 지금의 정의로 그린 그래픽이 아닙니다. 새 번호로 요청하세요.")
    current(run, job)
    if not frozen:
        kind = "revisions" if re.fullmatch(r"r[0-9]+", str(rev)) else "pilot"
        home = f"work/film-flow/{run}/{kind}/{safe_name(rev, '판 이름')}"
        source = inside(f"{home}/{wanted['entry']}", f"{home}/gfx")
        if digest(take(source, "그래픽 소스", SOURCE_LIMIT)) != facts["source_sha256"]:
            raise WorkshopError(f"{name}: 그린 뒤 소스가 바뀌었습니다. 새 번호로 요청하세요.")
    return job


def revoke_direct(run, name, reason):
    """그림을 거둔다. 그림이나 결과가 같은 다른 job도 함께 막는다. 쓴 판은 current가 그때그때 멈춘다."""
    with lock(run_dir(run), wait=True):
        known = {path.name: set(traces(path)) for path in shelf(run).iterdir()
                 if NUMBER.fullmatch(path.name)}
        if name not in known:
            raise WorkshopError("그런 그래픽이 없습니다.")
        rows = drops(run)
        before = {row["id"] for row in rows}
        rows += [{"id": other, "traces": sorted(marks), "reason": reason, "at": now()}
                 for other, marks in sorted(known.items())
                 if other not in before and (other == name or known[name] & marks)]
        write_json(shelf(run) / DROPPED, {"rows": rows}, mode=0o600)
    return {"revoked": [row["id"] for row in rows if row["id"] not in before],
            "next": "이 그래픽을 쓴 판은 새 그림으로 바꾸거나 빼고 다시 만듭니다."}
