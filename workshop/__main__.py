"""명령행 진입점: .venv/bin/python -m workshop"""

import argparse
import json
import sys

from . import library, render
from .core import ROOT, WorkshopError


def parser():
    root = argparse.ArgumentParser(prog=".venv/bin/python -m workshop")
    commands = root.add_subparsers(dest="command", required=True)

    def command(name, text, source=False, span=False, player=False):
        item = commands.add_parser(name, help=text)
        item.add_argument("--run", required=True)
        if source:
            item.add_argument("--source", required=True)
            item.add_argument("--version")
        if span:
            item.add_argument("--from-ms", type=int, required=True)
            item.add_argument("--to-ms", type=int, required=True)
        if player:
            item.add_argument("--play", action="store_true")
        return item

    item = command("ingest", "허용한 파일과 폴더를 등록")
    item.add_argument("--version", required=True)
    item.add_argument("--id")
    item.add_argument("paths", nargs="+")
    command("list", "등록한 버전, 현재 상태, 등록 실패")
    command("proxy", "프록시 만들기", source=True)
    command("view", "원본 구간 보기", source=True, span=True, player=True)
    command("pts", "순간 메모의 ms를 PTS로 변환", source=True).add_argument(
        "--ms", type=int, required=True)
    command("transcribe", "오프라인 한국어 전사", source=True)
    command("pilot", "Pilot 미리보기").add_argument("--candidate", required=True)
    command("preview", "revision 전체 미리보기").add_argument("--rev", required=True)
    group = command("range", "편집 구간만 렌더링", span=True, player=True)
    choice = group.add_mutually_exclusive_group(required=True)
    choice.add_argument("--rev")
    choice.add_argument("--candidate")
    item = command("neutral", "이름을 가린 Pilot 사본 두 개")
    item.add_argument("--packet", required=True)
    item.add_argument("candidates", nargs=2)
    item = command("master", "승인한 revision을 원본에서 출력. Coordinator 전용")
    item.add_argument("--rev", required=True)
    item.add_argument("--attempt", required=True)
    return root


def dispatch(args):
    run = args.run
    match args.command:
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
            kind = "revisions" if args.rev else "pilot"
            name = args.rev or args.candidate
            return render.render_range(run, kind, name, args.from_ms, args.to_ms)
        case "neutral":
            return render.neutral(run, args.packet, args.candidates)
        case "master":
            return render.master(run, args.rev, args.attempt)


def main():
    args = parser().parse_args()
    try:
        result = dispatch(args)
        if isinstance(result, dict):
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif result:
            print(result.relative_to(ROOT))
            if getattr(args, "play", False):
                library.play(result)
    except WorkshopError as error:
        print(f"중단: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"중단: 파일 작업 실패 ({error.strerror})", file=sys.stderr)
        return 1
    except Exception as error:
        # 추적 기록에는 로컬 경로가 들어가므로 종류만 알린다.
        print(f"중단: 입력 구조나 내부 처리 오류 ({type(error).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
