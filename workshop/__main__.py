"""명령행 진입점: .venv/bin/python -m workshop

session은 Run 없이 읽는다. 새 작품은 start --workflow v8로 만든다. v1.4 이상은 direct가 맡으며 허락, 해제,
전달 명령이 없다. 그 아래는 이미 시작한 이전 Run을 이어 갈 때만 쓴다. v1.0 Run은 기존 동작과 출력을 그대로
쓰고, v1.1~v1.3 Run은 파일 경로 대신 결과물 번호를 돌려준다. gfx와 catalog은 v1.2부터 연다.

v1.2와 v1.3에서는 자료를 만들거나 열거나 넓히는 명령마다 실작 허용 기록을 다시 읽는다. 좁히고 거두고 상태를 보는
명령은 그 기록이 막힌 뒤에도 할 수 있다.
"""

import argparse
import contextlib
import json
import re
import sys
from pathlib import Path

from . import (
    adopt, catalog, coverage, deliveries, gfx, guard, library, personal, place, production, profiles,
    protected, render, session, sight,
)
from .core import (
    ROOT, V8_CONTRACTS, WorkshopError, begun, confirm, creative, inside, is_personal, making, modern, only_user,
    Busy, ExecutionError, WorkflowIssue, balanced, declared, single, worded,
)

MEDIA = ("picture", "sound")
# v1.2부터 여는 명령
CREATIVE = ("gfx", "catalog")
# 전달을 정리하지 않고 시작하는 명령. 앞은 원본 목록만 다루고, 뒤는 결정부터 기록한 뒤 스스로 정리한다.
PLAIN = ("ingest", "list", "pts")
SWEEPING = ("hold", "mute", "box", "circle", "lift", "revoke", "status", "withdraw", "retire")
# 마친 뒤 packet에 남은 재료 목록까지 치우는 명령. 퇴역은 이미 나간 결과물을 막지 않으므로 목록만 살핀다.
CLEARING = ("revoke", "status", "retire")
# 실작 허용이 막힌 뒤에도 할 수 있는 명령. lift는 보호를 푸는 결정일 때 guard에서 따로 확인한다.
SAFE = (*SWEEPING, "exposure")
# 여러 Run이 함께 쓰는 재료의 상태를 되돌릴 수 없게 바꾸는 명령과, 확정하기 전에 사용자에게 보일 범위
LASTING = {
    "retire": "퇴역시킵니다. 이 기기의 모든 Run에서 이 버전을 새로 전달하거나 새 그래픽에 쓰지 못합니다. 이미 만든 "
              "그래픽, 시사본, Master는 그대로 쓸 수 있습니다.",
    "revoke": "철회합니다. 이 기기의 모든 Run에서 이 버전과 이것을 바탕으로 한 재료를 쓰지 못하고, 이미 만든 "
              "그래픽, 시사본, Master까지 막힙니다. 이 Run의 전달본은 바로 거두고 다른 Run의 전달본은 그 Run의 "
              "다음 명령에서 거둡니다. 이미 받은 자료의 회수는 보장할 수 없습니다.",
}
# argparse의 문구 가운데 이 자리에는 Workshop이 정한 옵션 이름만 온다. 나머지에는 입력값이 섞인다.
MISSING = re.compile(r"the following arguments are required: (.+)|"
                     r"one of the arguments (.+) is required")
WRONG = re.compile(r"argument ([^:]+):")


class Parser(argparse.ArgumentParser):
    """잘못 적은 값을 되풀이하지 않는다. 값에는 경로나 가린 말이 들어 있을 수 있다."""

    def error(self, message):
        if found := MISSING.fullmatch(message):
            what = f"빠진 옵션이 있습니다. {found[1] or found[2]}."
        elif found := WRONG.match(message):
            what = f"{found[1]}의 값이나 쓰임이 잘못되었습니다."
        else:
            what = "모르는 옵션이나 남는 값이 있습니다."
        new = (sys.argv[1:2] and sys.argv[1] in ("coverage", "face-track", "snapshot", "survey")
               or any(a.split("=")[0] in ("--profile", "--workflow", "--height", "--analysis", "--overview",
                                           "--budget", "--cuts", "--metrics")
                      for a in sys.argv[1:]))
        if not new and "--run" in sys.argv and sys.argv[1:2] and sys.argv[1] in (
                "pilot", "preview", "neutral", "master", "task"):
            with contextlib.suppress(IndexError, OSError, WorkshopError):
                new = declared(sys.argv[sys.argv.index("--run") + 1])["workshop_contract"] in V8_CONTRACTS
        if new:
            self.print_usage(sys.stderr)
        self.exit(1 if new else 2, f"중단: {what} {self.prog} --help로 확인하세요.\n")


def parser():
    root = Parser(prog=".venv/bin/python -m workshop")
    commands = root.add_subparsers(dest="command", required=True)

    def command(name, text, source=False, span=False, player=False, home=commands, also=()):
        item = home.add_parser(name, help=text, aliases=also)
        item.add_argument("--run", required=True)
        if source:
            item.add_argument("--source", required=source == "must")
            item.add_argument("--version")
        if span:
            item.add_argument("--from-ms", type=int, required=span == "must")
            item.add_argument("--to-ms", type=int, required=span == "must")
        if player:
            item.add_argument("--play", action="store_true")
        return item

    def watching(item):
        # v1.0 Run은 가리지 않으므로 hidden이라고 적은 것도 받지 않아야 한다. 빼면 None이다.
        item.add_argument("--faces", choices=("hidden", "protagonist"),
                          help="v1.1. 예외로 정한 주인공 얼굴을 보일지. 빼면 모두 가림")
        item.add_argument("--silent", action="store_true", help="v1.1. 소리를 넣지 않음")
        scoped(item)

    def scoped(item):
        item.add_argument("--slot", help="Personal. 이 슬롯이 받을 수 있는 화면과 소리 구간으로 제한")

    def bound(item):
        item.add_argument("--packet", help="v1.1. 이 packet의 대상이 받은 범위로만 만듦. 빼도 폴더를 맡은 "
                                           "packet이 하나 있으면 그것을 씀")

    def edition(item):
        """고칠 판 하나. revision과 Pilot 후보 가운데 하나만 고르고 맡은 packet을 함께 적는다."""
        bound(item)
        choice = item.add_mutually_exclusive_group(required=True)
        choice.add_argument("--rev")
        choice.add_argument("--candidate")

    chat = commands.add_parser("session", help="Run 없이 현재 Orca Coordinator의 Codex 턴 확인")
    chat.add_argument("--inherit", action="store_true", help="시작 대화의 실제 모델·추론 강도 확인")
    item = command("start", "v1.10. 새 작품 열기 또는 기존 1.4 이상 재개")
    item.add_argument("--workflow", choices=["v8"], help="새 Run은 v8 필수. 재개는 생략")
    item.add_argument("--restart", metavar="OLD", help="같은 작품을 새로 만들 때 앞선 Run의 ID")
    item.add_argument("paths", nargs="*", metavar="PATH", help="사용자가 지정한 파일이나 폴더")
    item = command("task", "작업 배정, 결과, 사용자 결정 기록. 빼면 현재 상태")
    query = item.add_mutually_exclusive_group()
    query.add_argument("--file", help="Run 폴더의 tasks/ 안에 둔 JSON 파일")
    query.add_argument("--metrics", action="store_true", help="v8 경과 시간과 사용량")
    query.add_argument("--budget", action="store_true", help="v8 owner의 전달 시각과 남은 제작 시간")
    query.add_argument("--analysis", help="v8 owner의 활성 분석 근거 ID")
    item.add_argument("--cuts", nargs="+", help="--analysis에서 이 컷들의 트랙만 반환")
    item.add_argument("--pending", action="store_true", help="--analysis에서 미결 컷만 묶어 반환")
    item.add_argument("--compact", action="store_true", help="--metrics 합계 또는 --pending 사유별 컷 목록만 표시")
    item = command("coverage", "v8 owner의 전체 조사 현황")
    item.allow_abbrev = False
    item.add_argument("--compact", action="store_true", help="원본 재검사 없이 채택 기록의 미결 건수만 조회")
    for name in ("face-track", "snapshot"):
        item = command(name, "v8 활성 감독의 편집 스냅샷 및 선택 구간 가림 분석")
        item.allow_abbrev = False
        item.add_argument("--task", required=True)
        item.add_argument("--edit", action="store_true", required=True)
        item.add_argument("--profile", help="배정과 같아야 함. 생략 시 배정값")
    item = command("observe", "v1.4 이상. 배정된 구간의 화면 표본과 선택한 소리 자료 만들기", span="must")
    item.allow_abbrev = False
    item.add_argument("--task", help="현재 요청 ID. owner의 최초 원본 관찰만 생략")
    target = item.add_mutually_exclusive_group(required=True)
    target.add_argument("--source", help="배정된 원본 ID. 원본 ms")
    item.add_argument("--revisit", metavar="EVENT", help="1.9 이상 선택 추가 조사 사건 ID")
    item.add_argument("--reason", choices=("cut", "quote"), help="추가 조사 목적")
    target.add_argument("--edit", action="store_true", help="감독이 맡은 편집 구간. 편집 ms")
    target.add_argument("--preview", action="store_true", help="Audience가 맡은 전체 시사본. 편집 ms")
    item.add_argument("--fps", type=int, default=1, help="초당 1~24장. 기본 1, 한 번에 30초와 48장 이내")
    item.add_argument("--no-picture", action="store_true", help="--sound의 소리 자료만 만듦")
    item.add_argument("--sound", action="store_true", help="음량 추이 포함")
    item.add_argument("--transcribe", action="store_true", help="--sound 구간만 한국어로 전사")
    item.add_argument("--audio", action="store_true", help="--sound 구간의 WAV. 전달 도구를 확인한 세션만")
    item.add_argument("--overview", action="store_true", help="v8 표본 모음 한 장과 대사·음량 요약")
    item.add_argument("--seen", nargs="+", help="본편 감독이 이번 배정에서 이미 본 원본 근거 ID")
    item.add_argument("--changes", action="store_true", help="채택한 기준 판과 같은 원본 표본은 모음에서 참조")
    item = command("survey", "v8 배정의 지정 원본 또는 편집을 시간순으로 나눠 관찰", span=True)
    item.allow_abbrev = False
    item.add_argument("--task", required=True)
    target = item.add_mutually_exclusive_group(required=True)
    target.add_argument("--sources", nargs="+", help="명시한 원본 ID의 배정 구간만 순서대로 관찰")
    item.add_argument("--representative", action="store_true", help="1.9 이상 로컬 선택 조사에서 허용 원본별 대표 표본만 추출")
    target.add_argument("--assigned", action="store_true", help="이 배정의 명시된 원본만 배정 순서대로 관찰")
    target.add_argument("--edit", action="store_true", help="--from-ms와 --to-ms 사이의 편집")
    item.add_argument("--offset", type=int, default=0, help="다음 관찰 창의 번호. 맨 처음은 0")
    item.add_argument("--cursor", help="이전 페이지 또는 중단 시 받은 조사 조건 식별자")
    item.add_argument("--compact", action="store_true", help="공통 필드를 한 번만 표시한 관찰 목록")
    item.add_argument("--compare", action="store_true", help="본편 감독의 --compact에 지문을 표시하고 같은 전사만 축약")
    item.add_argument("--seen", nargs="+", help="본편 감독이 이번 배정에서 이미 본 원본 근거 ID")
    item.add_argument("--changes", action="store_true", help="채택한 기준 판과 같은 원본 표본은 모음에서 참조")
    item.add_argument("--fps", type=int, default=1, help="초당 1~24장")
    item.add_argument("--no-picture", action="store_true", help="--sound로 음량만 요청")
    item.add_argument("--sound", action="store_true", help="허용된 소리 구간의 음량 포함")
    item.add_argument("--transcribe", action="store_true", help="--sound 구간의 한국어 전사 포함")
    item.set_defaults(overview=True, preview=False, audio=False)
    home = commands.add_parser("personal", help="v1.3 재개 전용. 공유 환경에서 작품별 허락 관리")
    home = home.add_subparsers(dest="action", required=True)
    command("start", "새로 시작할 수 없음. 새 작품은 최상위 start를 씀", home=home)
    command("approve", "사용자. Run 폴더의 personal.json에 적힌 새 슬롯 목록 확인", home=home)
    item = command("bind", "승인 슬롯을 실제 Orca 수신 세션에 연결", home=home)
    item.add_argument("--slot", required=True)
    item.add_argument("--session", required=True)
    item.add_argument("--dispatch", help="Coordinator 외에는 실제 Dispatch 번호 필수")
    item.add_argument("--model", required=True, help="확인한 모델과 effort를 공백으로 연결")
    item = command("share", "현재 허락 안에서 결과물 하나를 해제하고 전달", home=home)
    item.add_argument("--slot", required=True)
    item.add_argument("--product", required=True)
    command("stop", "사용자. 새 제작과 전달 종료", home=home)
    item = command("ingest", "허용한 파일과 폴더를 등록")
    item.add_argument("--version", required=True)
    item.add_argument("--id")
    item.add_argument("paths", nargs="*", help="Personal은 사용자 직접 지정 필수. 그 밖의 v1.1 이상은 생략 시 input 전체")
    command("list", "등록한 버전, 현재 상태, 등록 실패")
    watching(command("proxy", "프록시 만들기", source="must"))
    watching(command("view", "원본 구간 보기", source="must", span="must", player=True))
    command("pts", "순간 메모의 ms를 PTS로 변환", source="must").add_argument(
        "--ms", type=int, required=True)
    scoped(command("transcribe", "오프라인 한국어 전사", source="must"))
    command("orient", "v1.1. 관찰자의 orientation.json 발행").add_argument("--file", required=True)
    command("place", "v1.1. 촬영 위치 후보를 읽거나 places.json 발행", source=True).add_argument(
        "--file")
    item = command("clock", "v1.1. clock.json 발행이나 같은 순간 찾기", source=True)
    item.add_argument("--file")
    item.add_argument("--ms", type=int)
    item = command("note", "v1.1. 사용자. 관찰 노트나 이야기를 읽고 결과물로 등록")
    item.add_argument("--file", required=True)
    item.add_argument("--packet", help="v1.1~v1.3 필수. 글을 쓴 세션의 packet")
    item.add_argument("--release", action="append", help="v1.1~v1.3 필수")
    item.add_argument("--request", help="v1.4 필수. 글을 맡긴 요청 ID")
    item = command("pilot", "Pilot 미리보기")
    item.add_argument("--profile", help="v8 pilot 또는 micro")
    item.add_argument("--candidate", required=True)
    bound(item)
    item = command("preview", "revision 전체 미리보기")
    item.add_argument("--profile", help="v8 balanced 또는 conform")
    item.add_argument("--height", type=int, help="balanced만 540 또는 360")
    item.add_argument("--fps", help="balanced만 25 또는 25/2")
    item.add_argument("--rev", required=True)
    bound(item)
    edits = [command("range", "편집 구간만 렌더링", span="must", player=True),
             command("cue", "v1.1. 발화의 원본 ms를 자막의 편집 ms로 계산", span="must")]
    for item in edits:
        edition(item)
    edits[0].add_argument("--full", action="store_true", help="v1.1. 1080p 크기로 만듦")
    edits[1].add_argument("--cut", required=True)
    item = command("neutral", "이름을 가린 Pilot 사본 두 개")
    item.add_argument("--packet", required=True)
    item.add_argument("candidates", nargs=2)
    item = command("master", "승인한 revision을 원본에서 출력. Coordinator 전용")
    item.add_argument("--rev", required=True)
    item.add_argument("--attempt", required=True)
    command("play", "v1.1. 사용자가 결과물을 이 기기에서 재생").add_argument("--product", required=True)
    guard_commands(commands, command)
    gfx_commands(commands, command, edition)
    catalog.add_commands(command)
    return root


def gfx_commands(commands, command, edition):
    top = commands.add_parser("gfx", help="v1.2. 감독이 그린 그래픽을 격리된 VM에 넘기고 결과를 받아들임")
    home = top.add_subparsers(dest="action", required=True)
    item = command("export", "사용자. 요청 하나를 고정해 VM으로 옮길 묶음으로 만듦", home=home)
    edition(item)
    item.add_argument("--request", required=True, metavar="ID",
                      help="맡은 폴더의 requests에 적은 요청 번호. q07")
    item = command("accept", "사용자. VM에서 그린 결과를 직접 보고 받아들임", home=home, also=("import",))
    item.add_argument("--id", required=True, help="export가 알려 준 job 번호. j07")
    item.add_argument("--packet", help="그래픽을 그린 세션의 packet. 적으면 기록과 맞춰 봄")
    command("status", "그래픽의 현재 상태", home=home).add_argument("--id")
    item = command("revoke", "그래픽을 거두고 그것을 쓴 전달본을 격리", home=home)
    item.add_argument("--id", required=True)
    item.add_argument("--reason", required=True)


def guard_commands(commands, command):
    top = commands.add_parser("guard", help="v1.1. 사람 보호와 해제")
    home = top.add_subparsers(dest="action", required=True)

    def add(name, text, source="must", span=False, reason=False):
        item = command(name, text, source=source, span=span, home=home)
        if reason:
            item.add_argument("--reason", required=True)
        return item

    def media(item):
        item.add_argument("--media", action="append", choices=MEDIA)

    def receiver(item):
        for name in ("role", "model", "session", "purpose"):
            item.add_argument(f"--{name}", required=True)

    item = add("scan", "사람을 찾고 로컬 전사를 준비", source=True, span=True)
    item.add_argument("--again", action="store_true", help="앞선 기록에 보호를 더해 다시 찾음")
    item.add_argument("--no-speech", action="store_true")
    item.add_argument("--fine", action="store_true",
                      help="--source의 고른 구간을 줄이지 않은 원본 해상도로 다시 찾음")
    item = add("review", "사용자. 원본에 사람 번호를 얹어 재생", span=True)
    item.add_argument("--veiled", action="store_true", help="가린 결과로 재생")
    item.add_argument("--full", action="store_true", help="줄이지 않은 원본 크기로 재생")
    add("speech", "사용자. 가리지 않은 전사를 터미널에 표시")
    add("tracks", "사람 번호와 나타나는 시각")
    item = add("exempt", "사용자. 주인공의 얼굴을 가리지 않음", span=True)
    item.add_argument("--track", action="append", required=True)
    item.add_argument("--skin", action="store_true", help="피부 보정도 허락")
    media(add("clear", "사용자. 확인을 마친 구간의 보류를 풂", span=True))
    media(add("hold", "구간을 보류", span=True, reason=True))
    add("mute", "원본의 민감한 소리를 모든 쓰임에서 지움", span="must", reason=True)
    item = add("box", "문서나 화면 같은 영역을 검게 가림", span=True, reason=True)
    item.add_argument("--area", nargs=4, required=True, metavar=("X", "Y", "W", "H"))
    add("circle", "놓친 사람에게 원을 직접 놓음", reason=True).add_argument(
        "--key", action="append", required=True, metavar="MS,X,Y,R")
    add("lift", "앞선 결정 하나를 거둠", source=False, reason=True).add_argument(
        "--decision", required=True)
    item = add("packet", "사용자. 첫 전달 전에 packet을 받는 사람 한 명에게 묶음", source=False)
    item.add_argument("--name", required=True)
    receiver(item)
    item.add_argument("--boundary", required=True, help="실행 환경에서 이미 막아 둔 방법")
    item.add_argument("--output", action="append", metavar="FOLDER",
                      help="지금 맡길 출력 폴더. pilot/A나 revisions/r01")
    item = add("grant", "사용자. 받는 사람에게 줄 수 있는 범위를 정함", source=False, span=True)
    receiver(item)
    item.add_argument("--product", help="master 결과물의 번호. --kind master에만 쓰며 꼭 필요함")
    item.add_argument("--kind", action="append", choices=guard.KINDS, required=True)
    item.add_argument("--source", action="append", required=True, metavar="ID",
                      help="S001이나 S001@버전, 모두면 all")
    item.add_argument("--media", action="append", choices=MEDIA, required=True)
    item.add_argument("--faces", choices=("hidden", "protagonist"), default="hidden")
    item = add("release", "결과물 하나를 받는 사람 하나에게 해제", source=False)
    item.add_argument("--product", required=True)
    item.add_argument("--grant", action="append", required=True,
                      help="근거가 되는 허락. 여럿이면 모두 적음")
    item = add("deliver", "해제한 사본을 packet에 놓음", source=False)
    item.add_argument("--release", required=True)
    item.add_argument("--packet", required=True)
    add("revoke", "해제, 결과물, 허락, packet, 그래픽 기록을 철회하고 전달본을 격리", source=False,
        reason=True).add_argument("--id", required=True)
    item = add("exposure", "노출 기록에 확인한 범위를 덧붙임", source=False)
    item.add_argument("--id", required=True)
    item.add_argument("--checked", required=True)
    add("status", "원본마다 남은 확인과 해제 상태", source=False)


def chosen(args):
    return ("revisions", args.rev) if args.rev else ("pilot", args.candidate)


def guarded(args):
    run = args.run
    span = (getattr(args, "from_ms", None), getattr(args, "to_ms", None))
    where = (getattr(args, "source", None), getattr(args, "version", None))
    match args.action:
        case "scan" if args.fine:
            if not args.source or args.again or args.no_speech:
                raise WorkshopError("--fine은 --source와 구간에만 쓰고 --again, --no-speech와 섞지 "
                                    "않습니다.")
            return sight.inspect(run, *where, *span)
        case "scan":
            if span != (None, None):
                raise WorkshopError("구간을 고르려면 --source와 --fine을 함께 적으세요.")
            return sight.scan(run, *where, args.again, not args.no_speech)
        case "review":
            return sight.review(run, *where, *span, args.veiled, args.full)
        case "speech":
            return sight.speech(run, *where)
        case "tracks":
            return guard.listing(run, *where)
        case "exempt":
            return guard.exempt(run, *where, args.track, *span, args.skin)
        case "clear":
            return guard.clear(run, *where, *span, args.media)
        case "hold":
            return guard.hold(run, *where, *span, args.media, args.reason)
        case "mute":
            return guard.mute(run, *where, *span, args.reason)
        case "box":
            return guard.box(run, *where, *span, args.area, args.reason)
        case "circle":
            return guard.circle(run, *where, args.key, args.reason)
        case "lift":
            return guard.lift(run, args.decision, args.reason)
        case "packet":
            return guard.assign(run, args.name, args.role, args.model, args.session, args.purpose,
                                args.boundary, args.output)
        case "grant":
            return guard.grant(run, args.role, args.model, args.session, args.purpose, args.kind,
                               args.source, *span, args.media, args.faces == "protagonist",
                               args.product)
        case "release":
            return guard.release(run, args.product, args.grant)
        case "deliver":
            return guard.deliver(run, args.release, args.packet)
        case "revoke":
            return guard.revoke(run, args.id, args.reason)
        case "exposure":
            return guard.note_exposure(run, args.id, args.checked)
        case "status":
            return guard.status(run)


def drawn(args):
    run = args.run
    match args.action:
        case "export":
            return gfx.export(run, *chosen(args), args.request, args.packet)
        case "accept" | "import":
            return gfx.accept(run, args.id, args.packet)
        case "status":
            return gfx.status(run, args.id)
        case "revoke":
            return gfx.revoke(run, args.id, args.reason)


def shelved(args):
    """재료 명령. 퇴역과 철회는 사용자가 자신의 터미널에서 정확한 ID@버전을 입력해야 넘긴다.

    실작 허용이 막힌 뒤에도 할 수 있다. 한 Run 안에서 거두는 guard revoke와 gfx revoke는 묻지 않는다.
    """
    if effect := LASTING.get(args.action):
        only_user()
        if not catalog.REF.fullmatch(args.item) or not worded(args.reason):
            raise WorkshopError("--item에는 ID@버전을, --reason에는 128자 안의 이유를 적어야 합니다.")
        confirm(f"{args.item} 버전을 {effect}\n되돌릴 수 없습니다. 이유는 '{args.reason}'입니다.", args.item)
    return catalog.dispatch(args)


def cleared(run, result):
    """거둔 packet에 남은 재료 목록까지 치운다. 여기서 막혀도 이미 적은 철회, 퇴역과 상태부터 알린다."""
    try:
        gone = catalog.recover(run)
    except Exception:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise WorkshopError("위 결과는 그대로 적혔지만 packet에 남은 재료 목록을 치우지 못했습니다. 그 세션을 "
                            "멈추고 owner가 목록 기록을 확인하세요.") from None
    return result | ({"catalog_withdrawn": gone} if gone else {})


def current(args):
    """v1.1 이후 Run의 명령. 번호와 상태를 돌려준다.

    앞선 전달부터 정리하고, 넓히거나 만드는 명령이면 실작 허용 기록을 읽은 뒤 시작한다.
    """
    run, action = args.run, getattr(args, "action", None)
    if args.command in CREATIVE and not creative(run):
        raise WorkshopError("이 명령은 v1.2 이후 Run에서만 씁니다.")
    if args.command == "personal" and action == "stop":
        return personal.dispatch(args)
    if args.command not in PLAIN and action not in SWEEPING:
        guard.recover(run)
        if action not in SAFE:
            catalog.recover(run)
    if action not in SAFE:
        making(run)
    result = perform(args)
    return cleared(run, result) if action in CLEARING else result


def perform(args):
    run = args.run
    match args.command:
        case "personal":
            return personal.dispatch(args)
        case "guard":
            return guarded(args)
        case "gfx":
            return drawn(args)
        case "catalog":
            return shelved(args)
        case "ingest":
            if is_personal(run):
                only_user()
                if not args.paths:
                    raise WorkshopError("Personal은 사용자가 등록할 파일 또는 폴더를 지정해야 합니다.")
            return library.ingest(run, args.version, args.paths or ["input"], args.id)
        case "list":
            return library.listing(run)
        case "proxy" | "view":
            span = (args.from_ms, args.to_ms) if args.command == "view" else (None, None)
            return sight.observe(run, args.command, args.source, args.version, *span,
                                 args.faces == "protagonist", not args.silent, slot=args.slot)
        case "pts":
            return library.to_pts(run, args.source, args.version, args.ms)
        case "transcribe":
            return sight.transcript(run, args.source, args.version, slot=args.slot)
        case "orient":
            return adopt.turns(run, args.file)
        case "place":
            return (adopt.places(run, args.file) if args.file
                    else place.scan(run, args.source, args.version))
        case "clock":
            if args.file:
                return adopt.clock(run, args.file)
            if not args.source or args.ms is None:
                raise WorkshopError("--file이나 --source와 --ms가 필요합니다.")
            return adopt.same_moment(run, args.source, args.version, args.ms)
        case "note":
            if not args.packet or not args.release or args.request:
                raise WorkshopError("이 Run의 note에는 --packet과 --release를 적고 --request는 쓰지 않습니다.")
            return adopt.note(run, args.file, args.release, args.packet)
        case "pilot":
            return protected.preview(run, "pilot", args.candidate, args.packet)
        case "preview":
            return protected.preview(run, "revisions", args.rev, args.packet)
        case "range":
            return protected.render_range(run, *chosen(args), args.from_ms, args.to_ms, args.full,
                                          args.packet)
        case "cue":
            return protected.caption_time(run, *chosen(args), args.cut,
                                          (args.from_ms, args.to_ms), args.packet)
        case "neutral":
            return protected.neutral(run, args.packet, args.candidates)
        case "master":
            return protected.master(run, args.rev, args.attempt)
        case "play":
            return sight.show(run, args.product)


def direct(args):
    """v1.4 Run의 명령. 허락, 해제, 전달, 사용자 터미널 확인을 거치지 않고 원본과 편집에 바로 닿는다."""
    run, command = args.run, args.command
    if balanced(run):
        if command == "survey":
            from . import survey
            return survey.collect(args)
        if command in ("pilot", "preview"):
            return profiles.preview(args)
        if command in ("snapshot", "face-track"):
            return profiles.snapshot(args)
        if command == "coverage":
            if args.compact:
                return coverage.progress(run)
            with production.ledger(run, wait=True) as record:
                return coverage.report(run, record)
        if command == "neutral":
            return deliveries.neutral(run, args.packet, args.candidates)
        if command == "range":
            raise WorkflowIssue("blocked", "use_scoped_extract")
    if any(getattr(args, name, None) for name in ("faces", "silent", "slot")) or (
            command not in ("neutral", "catalog") and getattr(args, "packet", None)):
        raise WorkshopError("v1.4 Run에는 없는 옵션입니다. 가림과 소리는 편집의 효과로 정합니다.")
    match command:
        case "observe":
            from . import observe
            return observe.collect(args)
        case "list":
            return library.listing(run)
        case "proxy":
            return library.proxy(run, args.source, args.version)
        case "view":
            return library.view(run, args.source, args.version, args.from_ms, args.to_ms)
        case "transcribe":
            return library.transcribe(run, args.source, args.version)
        case "pts":
            return library.to_pts(run, args.source, args.version, args.ms)
        case "pilot":
            return protected.preview(run, "pilot", args.candidate)
        case "preview":
            return protected.preview(run, "revisions", args.rev)
        case "range":
            return protected.render_range(run, *chosen(args), args.from_ms, args.to_ms, args.full)
        case "cue":
            return protected.caption_time(run, *chosen(args), args.cut, (args.from_ms, args.to_ms))
        case "neutral":
            return protected.neutral(run, args.packet, args.candidates)
        case "master":
            return production.deliver(run, args.rev, args.attempt,
                                      lambda: protected.master(run, args.rev, args.attempt))
        case "gfx":
            return drawn(args)
        case "catalog":
            return shelved(args)
        case "note" if not args.release:
            return production.note(run, args.file, args.request)
        case "orient":
            return adopt.turns(run, args.file)
        case "place" if args.file:
            return adopt.places(run, args.file)
        case "clock" if args.file:
            return adopt.clock(run, args.file)
        case "clock" if args.source and args.ms is not None:
            return adopt.same_moment(run, args.source, args.version, args.ms)
        case _:
            raise WorkshopError("v1.4 Run에는 없는 명령입니다. 촬영분은 start, 배정과 결정은 task로 하고 허락, 해제, "
                                "전달 명령은 쓰지 않습니다.")


def play(result):
    """v1.4의 --play. 경로 자체나 결과의 path에 적힌 프로젝트 안 상대 경로를 받는다."""
    if not isinstance(result, Path):
        place = result.get("path") if isinstance(result, dict) else None
        if not isinstance(place, str):
            raise WorkshopError("결과는 만들었지만 재생할 파일의 자리를 알 수 없습니다.")
        result = inside(place, "work/film-flow")
    library.play(result)


def legacy(args):
    """v1.0.0으로 확인된 Run의 명령. 새 옵션은 받지 않는다."""
    run = args.run
    if (any(getattr(args, name, None) for name in ("faces", "silent", "full"))
            or (args.command != "neutral" and getattr(args, "packet", None))):
        raise WorkshopError("v1.0.0 Run에는 없는 옵션입니다. 이 Run의 파일은 사람을 가리지 않습니다.")
    match args.command:
        case "ingest" if not args.paths:
            raise WorkshopError("등록할 파일이나 폴더를 적어야 합니다.")
        case "ingest":
            return library.ingest(run, args.version, args.paths, args.id)
        case "list":
            return library.listing(run)
        case "proxy":
            return library.proxy(run, args.source, args.version)
        case "view":
            return library.view(run, args.source, args.version, args.from_ms, args.to_ms)
        case "pts":
            return library.to_pts(run, args.source, args.version, args.ms)
        case "transcribe":
            return library.transcribe(run, args.source, args.version)
        case "pilot":
            return render.preview(run, "pilot", args.candidate)
        case "preview":
            return render.preview(run, "revisions", args.rev)
        case "range":
            return render.render_range(run, *chosen(args), args.from_ms, args.to_ms)
        case "neutral":
            return render.neutral(run, args.packet, args.candidates)
        case "master":
            return render.master(run, args.rev, args.attempt)
        case _:
            only = "v1.2" if args.command in CREATIVE else "v1.1"
            raise WorkshopError(f"이 명령은 {only} 이후 Run에서만 씁니다.")


STATUS = {"ready": 0, "review": 2, "blocked": 3, "failed": 4, "unknown": 5}


def report(result):
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return STATUS[result["status"]]


def analysis(run, basis, cuts=None, *, pending=False, compact=False):
    from . import face_tracks, profiles, workflow
    with production.ledger(run) as record:
        for task in production.waiting(record):
            if record["snapshots"].get(task.get("snapshot"), {}).get("basis") == basis:
                workflow.live(record, task)
                if pending:
                    return profiles.pending_review(run, record, task, basis, cuts, compact=compact)
                return {"basis": basis, "tracks": face_tracks.describe(run, task, basis, cuts)}
    raise WorkflowIssue("blocked", "inactive_analysis")


def main():
    args = parser().parse_args()
    if args.command == "observe" and (args.seen or args.changes) and not args.overview:
        parser().error("--seen and --changes require --overview")
    if args.command == "task" and (args.cuts or args.pending) and not args.analysis:
        parser().error("--cuts and --pending require --analysis")
    if args.command == "task" and args.compact and not (args.metrics or args.pending):
        parser().error("task --compact requires --metrics or --analysis with --pending")
    new = args.command in ("snapshot", "coverage", "face-track", "survey") or bool(
        getattr(args, "overview", False) or
        getattr(args, "analysis", None) or getattr(args, "metrics", False) or getattr(args, "budget", False))
    try:
        alone = False
        if args.command in ("preview", "pilot", "neutral", "master") or new:
            selected = declared(args.run)["workshop_contract"] in V8_CONTRACTS
            if not selected and (new or getattr(args, "profile", None) is not None or
                                 getattr(args, "height", None) is not None or
                                 getattr(args, "fps", None) is not None):
                raise WorkflowIssue("blocked", "contract_mismatch")
            new = selected
        if new:
            with contextlib.redirect_stdout(sys.stderr):
                if args.command == "task":
                    if args.budget:
                        result = production.budget(args.run)
                    elif args.metrics:
                        result = production.metrics(args.run, compact=args.compact)
                    else:
                        result = analysis(args.run, args.analysis, args.cuts, pending=args.pending,
                                          compact=args.compact)
                else:
                    result = direct(args)
            return report({"status": "ready", **result})
        if args.command == "session":
            result = session.current(inherit=args.inherit)
            if args.inherit:
                result.update(session.capabilities(result))
                result["supported"] = result["local_analysis"] and production.START_CONTRACT == production.PREVIEW_FIRST
        elif args.command == "start":
            result = production.start(args.run, args.paths, args.restart, args.workflow)
        elif args.command == "task":
            with contextlib.redirect_stdout(sys.stderr):
                result = production.task(args.run, args.file)
            if result.get("status") in STATUS:
                return report(result)
        elif args.command == "personal" and args.action == "start":
            raise WorkshopError("Personal로는 새 작품을 시작하지 않습니다. 새 Run ID로 start를 실행하세요. 이미 "
                                "시작한 Personal Run은 나머지 명령으로 이어 갑니다.")
        elif alone := single(args.run):
            result = direct(args)
        elif args.command == "observe":
            raise WorkshopError("observe는 계약 1.4 이상에서만 씁니다. 기존 Run은 원래 계약으로 이어 가세요.")
        else:
            # 계약 표시를 남기는 modern보다 먼저, 이미 시작한 이전 Run인지 본다.
            begun(args.run)
            fresh = modern(args.run)
            if getattr(args, "slot", None) is not None and not is_personal(args.run):
                raise WorkshopError("--slot은 Personal에서만 사용합니다.")
            if args.command == "personal" and not is_personal(args.run):
                raise WorkshopError("계약 1.3의 Personal Run에서만 사용할 수 있습니다.")
            if fresh and getattr(args, "play", False):
                only_user()
            result = current(args) if fresh else legacy(args)
        if isinstance(result, dict):
            print(json.dumps(result, ensure_ascii=False, indent=2))
            if getattr(args, "play", False) and not alone:
                sight.show(args.run, result["product"])
        elif result:
            print(result.relative_to(ROOT))
            if getattr(args, "play", False) and not alone:
                library.play(result)
        if alone and getattr(args, "play", False):
            play(result)
    except WorkflowIssue as error:
        if error.reason == "source_changed" and error.fields.get("changed"):
            production.expire_changed(args.run, error.fields["changed"])
        return report({"status": error.status, "reason": error.reason, **error.fields})
    except WorkshopError as error:
        if new:
            if isinstance(error, Busy):
                return report({"status": "unknown", "reason": "request_in_progress"})
            if isinstance(error, ExecutionError):
                return report({"status": "failed", "reason": "local_execution", "retryable": False,
                               "message": str(error)})
            return report({"status": "blocked", "reason": "operation_blocked", "message": str(error)})
        print(f"중단: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        if new:
            return report({"status": "failed", "reason": "local_io", "errno": error.errno,
                           "retryable": error.errno in (4, 11, 35, 60)})
        print(f"중단: 파일 작업 실패 ({error.strerror})", file=sys.stderr)
        return 1
    except Exception as error:
        if new:
            return report({"status": "failed", "reason": type(error).__name__, "retryable": False})
        # 추적 기록에는 로컬 경로가 들어가므로 종류만 알린다.
        print(f"중단: 입력 구조나 내부 처리 오류 ({type(error).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
