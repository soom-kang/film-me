"""공유 작업공간에서 사용자가 작품별로 승인한 범위와 수신 세션을 관리한다.

사용자만 로컬 처리를 시작하고 목록을 승인한다. 이 장부는 같은 계정의 파일 접근을
격리하지 않는다. 실제 작업자의 신원은 Coordinator가 Orca에서 먼저 확인한다.
"""

import os

from . import guard
from .core import (
    BOUNDARY, PERSONAL, SEAL, WorkshopError, already, confirm, declared, folder, is_personal, lock,
    making, now, only_user, owner, parse_json, private_dir, read_bytes, run_dir, run_record,
    safe_name, stable_digest, worded, write_json,
)
from .library import label, source_path

ASTRA = "gpt-6.3-astra"
OPUS = "claude-opus-5-6"
DIRECTORS = (f"{ASTRA} xhigh", f"{OPUS} xhigh")
MODELS = {
    "coordinator": DIRECTORS[:1], "candidate": DIRECTORS, "director": DIRECTORS,
    "audience": (f"{ASTRA} high", f"{OPUS} high"),
    "scout": ("gemini-helium medium",), "close_look": ("gemini-4-neon high",),
}
KINDS = {
    "audience": {"preview"},
    "candidate": {"view", "still", "pilot", "range"},
    "coordinator": {"proxy", "view", "still", "transcript", "note", "places", "neutral"},
    "director": {"proxy", "view", "still", "transcript", "note", "places", "range",
                 "pilot", "preview", "timeline"},
    "scout": {"proxy", "view", "still", "transcript"},
    "close_look": {"view", "still"},
}


def identified(value):
    """Orca가 실제 번호를 주지 않은 상태는 배정에 쓰지 않는다."""
    return (worded(value) and not any(c.isspace() for c in value)
            and value.casefold() not in {"unknown", "none", "null", "pending", "session_id",
                                         "dispatch_id", "sid", "did", "coordinator_session"})


def start(run):
    """이 경로만 계약 봉인 전에 열린다. 기존 봉인이나 다른 Run의 자료는 건드리지 않는다."""
    only_user()
    if declared(run).get("mode") != "personal":
        raise WorkshopError("계약 1.3의 새 Personal Run에서만 시작할 수 있습니다.")
    lead = owner(run)
    if not identified(lead):
        raise WorkshopError("owner에 실제 Orca Coordinator 세션 번호를 먼저 적으세요.")
    confirm(f"{run} / owner {lead}\n같은 계정의 도구가 원본, 다른 역할과 비공개 파일에 접근할 수 있고 "
            "외부 통신 격리가 보장되지 않습니다. 로컬 처리에 동의합니다. 모델로 자료를 보내는 범위는 "
            "따로 승인하며 이미 전달한 내용의 회수는 보장되지 않습니다.", run)
    with lock(run_dir(run)):
        if declared(run).get("mode") != "personal" or owner(run) != lead:
            raise WorkshopError("확인 중 모드나 owner가 바뀌었습니다.")
        home = private_dir(run)
        if any(os.path.lexists(home / name) for name in (SEAL, BOUNDARY, PERSONAL)) or any(
                p.name != "gazetteer.tsv" and not p.name.startswith(".") for p in home.iterdir()):
            raise WorkshopError("이미 시작했거나 기존 기록이 있습니다. 모드를 바꾸지 않습니다.")
        record = run_record(run)[1]
        if record.get("approvals") != [] or record.get("attempts") != []:
            raise WorkshopError("새 Run의 approvals와 attempts는 빈 목록이어야 합니다.")
        write_json(home / PERSONAL, {"run": run, "owner": lead, "workshop_contract": "1.3",
                                    "mode": "personal", "shared_workspace": "accepted", "at": now()},
                   new=True, mode=0o600)
        making(run)
    return {"mode": "personal", "state": "local_only"}


def spans(entry, kind, selected):
    whole = guard.extent(entry, kind)
    if selected == []:
        return []
    if not whole:
        raise WorkshopError(f"{entry['id']}에 요청한 {kind} 스트림이 없습니다.")
    if selected == "all":
        return [whole]
    if not isinstance(selected, list) or any(
            not isinstance(span, list) or len(span) != 2 or any(type(n) is not int for n in span)
            or not whole[0] <= span[0] < span[1] <= whole[1] for span in selected):
        raise WorkshopError(f"{entry['id']}의 {kind} 구간은 {whole} 안의 [시작, 끝) ms 목록으로 적으세요.")
    return guard.merge(selected)


def selected_sources(book, sources, checked):
    if not isinstance(sources, list) or not sources:
        raise WorkshopError("sources에 원본 번호와 버전, 화면과 소리 구간을 지정하세요.")
    result = {}
    for item in sources:
        if (not isinstance(item, dict) or set(item) - {"source", "version", "picture", "sound"}
                or not worded(item.get("source"), item.get("version"))):
            raise WorkshopError("sources에는 source, version과 picture, sound만 씁니다.")
        entry = guard.pick_source(book, item["source"], item["version"])
        key = label(entry)
        if key in result:
            raise WorkshopError("같은 원본 판의 구간을 한 항목에 모아 주세요.")
        if key not in checked:
            source_path(book.run, entry, strict=True)
            checked.add(key)
        picture = spans(entry, "picture", item.get("picture", []))
        sound = spans(entry, "sound", item.get("sound", []))
        if not (picture or sound):
            raise WorkshopError("화면과 소리 중 한 가지 이상을 허락해야 합니다.")
        if picture:
            book.tracks(entry)
        result[key] = {"source": key, "sha256": entry["sha256"], "picture": picture, "sound": sound}
    return list(result.values())


def role_scope(book, row, checked):
    required = {"slot", "role", "model", "purpose", "kinds", "sources"}
    if (not isinstance(row, dict) or not required <= row.keys()
            or row.keys() - required - {"output", "faces", "preview"}
            or not worded(*(row[k] for k in ("slot", "role", "model", "purpose")))):
        raise WorkshopError("슬롯 형식이 잘못되었습니다. personal approve의 역할별 필드를 확인하세요.")
    slot, role, model = safe_name(row["slot"], "슬롯"), row["role"], row["model"]
    if model not in MODELS.get(role, ()):
        raise WorkshopError("역할과 모델, effort가 Film Flow의 배정과 다릅니다.")
    kinds, faces = row["kinds"], row.get("faces", "hidden")
    if (not isinstance(kinds, list) or not kinds or not worded(*kinds)
            or not set(kinds) <= KINDS[role] or faces not in ("hidden", "protagonist")):
        raise WorkshopError("이 역할에 허용되지 않는 결과물 종류나 가림 설정입니다.")
    outputs = []
    if role in ("candidate", "director"):
        if not worded(row.get("output")):
            raise WorkshopError("편집 슬롯에는 담당 출력 폴더 하나를 지정하세요.")
        output = guard.duty(row["output"])
        if output == "revisions" or (role == "candidate" and not output.startswith("pilot/")):
            raise WorkshopError("후보에게는 pilot 하나, 감독에게는 pilot 또는 revision 하나만 맡기세요.")
        outputs.append(output)
    elif "output" in row:
        raise WorkshopError("편집을 맡은 역할만 output을 지정합니다.")
    preview = row.get("preview")
    if "preview" in row:
        if role != "audience" or not worded(preview) or book.row(preview, "product")["kind"] != "preview":
            raise WorkshopError("preview는 관객에게 다시 보여 줄 전체 시사본 번호만 받습니다.")
    return {"slot": slot, "role": role, "model": model, "purpose": row["purpose"], "preview": preview,
            "kinds": sorted(set(kinds)), "faces": faces == "protagonist", "outputs": outputs,
            "scope": selected_sources(book, row["sources"], checked)}


def proposal(book):
    raw = parse_json(read_bytes(run_dir(book.run) / PERSONAL, "작품 허용 목록"), PERSONAL)
    if set(raw) != {"roles"} or not isinstance(raw["roles"], list) or not raw["roles"]:
        raise WorkshopError("Run 폴더의 personal.json에 비어 있지 않은 roles 목록이 필요합니다.")
    checked = set()
    roles = [role_scope(book, item, checked) for item in raw["roles"]]
    used = {row["slot"].casefold() for row in book.rows if row["type"] == "allow"}
    for role in roles:
        key = role["slot"].casefold()
        if key in used:
            raise WorkshopError("이미 쓴 슬롯입니다. status로 확인하고 새 허락만 새 이름으로 적으세요.")
        used.add(key)
    return {"run": book.run, "owner": owner(book.run), "analysis": book.study.version, "roles": roles}


def show_proposal(plan):
    """역할별 수신 범위를 원본 판마다 한 줄씩 표시한다. 로컬 경로는 쓰지 않는다."""
    def intervals(ranges):
        return ", ".join(f"[{a},{b})" for a, b in ranges) or "없음"

    print(f"{plan['run']} / owner {plan['owner']} / 분석 {plan['analysis']} / 단위 ms")
    for role in plan["roles"]:
        print(f"\n{role['slot']} · {role['role']} · {role['model']} · {role['purpose']}")
        print("종류", ", ".join(role["kinds"]), "· 얼굴", "주인공 예외 허용" if role["faces"] else "가림")
        if role["outputs"]:
            print("담당 폴더", role["outputs"][0])
        if role["role"] == "audience":
            print("시사본", role["preview"] or "Review 배정 시 감독에게 전달된 최신 전체 시사본 한 판")
        for item in role["scope"]:
            print(f"  {item['source']} ({item['sha256'][:12]})  화면 {intervals(item['picture'])}"
                  f"  소리 {intervals(item['sound'])}")


def approve(run):
    only_user()
    before = proposal(guard.Guard(run))
    signature = stable_digest(before)
    show_proposal(before)
    confirm(f"{run}의 이 목록에 한해 지정된 모델로 사본과 허락한 소리를 전달합니다. "
            "자동 가림은 얼굴, 문서와 민감한 대화를 놓칠 수 있습니다. 얼굴 예외와 추적 보류는 "
            "별도 확인이 필요합니다. 이미 받은 내용은 회수를 보장할 수 없습니다.", signature[:12])
    with lock(run_dir(run)):
        making(run)
        book = guard.Guard(run)
        if before != proposal(book):
            raise WorkshopError("확인 중 원본, 목록 또는 분석이 변경됐습니다. 새 목록을 확인하세요.")
        making(run)
        rows = book.add_many([("allow", dict(row, digest=signature, analysis=before["analysis"]))
                              for row in before["roles"]])
    return {"approved": {row["slot"]: row["id"] for row in rows}, "digest": signature}


def current_slot(book, slot):
    for row in book.kinds["allow"]:
        if row["slot"] == slot:
            return row
    raise WorkshopError("허락되지 않았거나 철회한 슬롯입니다. 새 범위는 사용자가 다시 승인해야 합니다.")


def appropriate(run, role, session):
    record = run_record(run)[1]
    if (role == "coordinator") != (session == record["owner"]):
        raise WorkshopError("Coordinator만 Run의 owner 세션을 사용합니다.")
    if role == "candidate" and record.get("director"):
        raise WorkshopError("감독이 정해져 후보 배정을 종료했습니다.")
    if role == "director" and session != record.get("director"):
        raise WorkshopError("이 Run에서 선택한 감독 세션이 아닙니다.")
    if role == "audience" and (not record.get("director") or record["director"] == session):
        raise WorkshopError("감독을 정한 뒤 새 관객 세션에만 전달하세요.")
    return record


def decision(row):
    return (isinstance(row.get("text"), str) and row["text"].strip()
            and already(row.get("at")))


def direction(book, record, session):
    """승인 1의 실제 Pilot 제작자부터 방향을 유지한 감독 교체만 따라간다."""
    choice = next((a for a in reversed(record["approvals"])
                   if type(a.get("approval")) is int and a["approval"] == 1), None)
    if not choice or not decision(choice) or not worded(choice.get("pilot")):
        raise WorkshopError("승인 1에 선택한 pilot 결과물 번호, 사용자 문장과 시각이 필요합니다.")
    pilot = book.row(choice["pilot"], "product")
    if pilot["kind"] != "pilot" or not pilot["bond"]:
        raise WorkshopError("승인 1의 결과물이 배정한 Pilot이 아닙니다.")
    maker = book.row(pilot["bond"], "packet")
    chosen = maker["session"]
    changes = []
    for change in record.get("transfers", []):
        if (not isinstance(change, dict) or change.get("role") != "director"
                or change.get("pilot") != pilot["id"]):
            continue
        if (change.get("from") != chosen or not worded(change.get("to")) or not decision(change)
                or change.get("direction") != "keep"):
            raise WorkshopError("감독 교체 기록을 확인하세요. 방향이 달라졌으면 새 Pilot과 승인 1이 필요합니다.")
        chosen = change["to"]
        changes.append(change)
    if session != chosen or (not changes and maker["id"] in book.lifted):
        raise WorkshopError("승인한 Pilot의 감독 세션과 다릅니다. 교체와 방향을 다시 확인하세요.")
    if changes and maker["id"] not in book.lifted:
        raise WorkshopError("교체 전에 선택한 Pilot의 기존 허락을 먼저 철회하세요.")
    return stable_digest([choice, changes])


def audience_preview(book, allowed, record):
    """검토에 올린 감독의 마지막 전달 완료 시사본 한 판을 고정한다."""
    directors = [row for row in book.kinds["packet"] if row["role"] == "director"
                 and row["session"] == record["director"]]
    if not directors or directors[-1]["model"].split()[0] == allowed["model"].split()[0]:
        raise WorkshopError("본편 감독과 다른 모델의 관객이 필요합니다.")
    delivered = {r["product"] for row in directors for r in guard.received(book, row["packet"])}
    preview = next((row for row in reversed(book.kinds["product"])
                    if row["kind"] == "preview" and row["id"] in delivered), None)
    if not preview or (allowed["preview"] and allowed["preview"] != preview["id"]):
        raise WorkshopError("감독이 받은 최신 전체 시사본을 확인하세요.")
    if not allowed["preview"] and any(row["type"] == "packet" and row["role"] == "audience"
                                      for row in book.rows):
        raise WorkshopError("다시 시청하려면 새 관객 슬롯에 정확한 preview 번호를 적고 승인받으세요.")
    return preview["id"]


def require_recipient(run, role, model, session, allow):
    record = appropriate(run, role, session)
    book = guard.Guard(run)
    for row in book.kinds["packet"]:
        if allow is not None and row["allow"] != allow:
            continue
        if (row["role"], row["model"], row["session"]) == (role, model, session):
            if role == "audience" and row["director"] != record.get("director"):
                raise WorkshopError("관객 배정 후 감독이 바뀌었습니다. 새 시사본과 허락을 확인하세요.")
            if row.get("direction") and row["direction"] != direction(book, record, session):
                raise WorkshopError("배정 이후 승인 1이 바뀌었습니다. 새 판을 승인받으세요.")
            return
    raise WorkshopError("역할, 모델과 세션이 유효한 Personal 배정에 없습니다.")


def bind(run, slot, session, model, dispatch):
    if not identified(session) or not worded(model):
        raise WorkshopError("실제 세션, 모델과 effort를 먼저 확인하세요.")
    with lock(run_dir(run)):
        making(run)
        book = guard.Guard(run)
        allowed = current_slot(book, slot)
        role, outputs = allowed["role"], allowed["outputs"]
        valid_dispatch = dispatch is None if role == "coordinator" else identified(dispatch)
        if allowed["model"] != model or not valid_dispatch:
            raise WorkshopError("승인된 모델과 effort, 실제 Dispatch를 확인하세요.")
        record = appropriate(run, role, session)
        revision = bool(outputs and outputs[0].startswith("revisions/"))
        for item in allowed["scope"]:
            source_path(run, book.entry(item["source"]), strict=True)
        after = book.rows[book.rows.index(allowed) + 1:]
        recent = {row["ref"] for row in after if row["type"] == "revoke"}
        for row in book.rows:
            if row["type"] != "packet":
                continue
            if row["packet"] == slot:
                if row["session"] != session or row["dispatch"] != dispatch:
                    raise WorkshopError("이미 연결한 슬롯입니다. 세션 변경은 새 허락이 필요합니다.")
                book.bond(slot)
                return assignment(book, allowed, row)
            if dispatch and row["dispatch"] == dispatch and row["session"] != session:
                raise WorkshopError("이 Dispatch는 다른 세션에 연결되어 있습니다.")
            if row["session"] == session and role == "audience":
                raise WorkshopError("관객은 한 번도 배정하지 않은 세션이어야 합니다.")
            if row["session"] == session and (row["model"] != model or (
                    row["role"] != role and not (row["role"] == "candidate" and revision))):
                raise WorkshopError("한 세션에서 다른 모델이나 역할을 겸할 수 없습니다.")
            replacing = (role == row["role"] and role != "audience" and session != row["session"]
                         and (role != "candidate" or model == row["model"]))
            if revision and row["role"] == "candidate" and row["session"] != session:
                replacing = any(isinstance(change, dict) and change.get("role") == "director"
                                and change.get("from") == row["session"]
                                for change in record.get("transfers", []))
            if replacing:
                linked = {r["id"] for r in book.rows if r.get("allow") == row["allow"]}
                if row["id"] not in book.lifted or recent & (linked | {row["allow"]}):
                    raise WorkshopError("교체하려면 이전 세션의 슬롯을 먼저 철회한 뒤 새 허락을 받으세요.")
            if row["id"] in book.lifted:
                continue
            if role == "director" and not revision and row["role"] == "candidate":
                raise WorkshopError("후보 비교 중 지명 감독을 추가할 수 없습니다.")
            if any(guard.holds_place(row, path) for path in outputs):
                raise WorkshopError("이미 배정한 출력 폴더입니다. 새 판을 지정하세요.")
        extra = {}
        if revision:
            extra["direction"] = direction(book, record, session)
        if role == "audience":
            extra["preview"] = audience_preview(book, allowed, record)
            extra["director"] = record["director"]
        making(run)
        folder(f"work/film-flow/{run}/packets/{slot}")
        who = {"role": role, "model": model, "session": session, "purpose": allowed["purpose"],
               "allow": allowed["id"]}
        packet, _ = book.add_many([
            ("packet", dict(who, packet=slot, outputs=outputs, boundary="personal",
                            dispatch=dispatch, **extra)),
            ("grant", dict(who, kinds=allowed["kinds"], scope=allowed["scope"], faces=allowed["faces"])),
        ])
        return assignment(book, allowed, packet)


def assignment(book, allowed, packet):
    grant = next(row for row in book.kinds["grant"] if row["allow"] == allowed["id"])
    return {"slot": allowed["slot"], "approval": allowed["id"], "packet": packet["id"],
            "grant": grant["id"]}


def share(run, slot, product):
    book = guard.Guard(run)
    allowed = current_slot(book, slot)
    if book.row(product, "product")["kind"] not in allowed["kinds"]:
        raise WorkshopError("이 슬롯에 허락한 결과물 종류가 아닙니다. Master는 자동 전달하지 않습니다.")
    row = assignment(book, allowed, book.bond(slot))
    result = guard.release(run, product, [row["grant"]], slot=slot)
    return row | result | guard.deliver(run, result["release"], slot, personal=True)


def stop(run):
    confirm("Personal 제작과 새 전달을 종료합니다. 같은 Run에서는 다시 시작할 수 없습니다.", run)
    with lock(run_dir(run), wait=True):
        write_json(private_dir(run) / "stopped.json", {"run": run, "at": now()}, new=True, mode=0o600)
    return {"state": "stopped"}


def dispatch(args):
    if not is_personal(args.run):
        raise WorkshopError("Personal 전용 작업입니다. 기존 작품의 모드를 바꾸지 마세요.")
    match args.action:
        case "approve":
            return approve(args.run)
        case "bind":
            return bind(args.run, args.slot, args.session, args.model, args.dispatch)
        case "share":
            return share(args.run, args.slot, args.product)
        case "stop":
            return stop(args.run)
