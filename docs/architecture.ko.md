# Workshop은 영상을 어떻게 만드나요?

[English](architecture.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

Film Flow가 역할과 작업 순서를 정하면 Film Me의 Workshop이 Apple silicon Mac에서 원본을 읽고 버전을 기록합니다. 장면 합성과 영상 출력도 Workshop이 맡습니다. 새 그래픽 코드만 별도의 오프라인 VM에서 실행합니다.

![Workshop이 input에서 원본을 읽고 work에 작업을 기록한 뒤 output에 최종본을 저장합니다.](figures/architecture.ko.svg)

[크게 보기](figures/architecture.ko.svg) · [HTML 원본](figures/architecture.ko.html)

<a id="네-영역의-책임"></a>
<a id="film-flow와-film-me의-연결"></a>
<a id="작업실을-구성하는-여섯-영역"></a>
<a id="얼굴-가림"></a>
<a id="기능-조회표"></a>
<a id="로컬-엔진의-역할-분담"></a>

## 모듈과 로컬 도구

사용자는 Orca 채팅에서 작품을 요청하고 결과를 확인합니다. Coordinator가 저장소 루트에서 `.venv/bin/python -m workshop`으로 Run 단위 명령을 실행하고, 배정된 작업자는 자기 세션에서 허용된 관찰·렌더 명령만 실행합니다. 명령, 옵션과 `edit.json` 필드는 [Workshop 명세](../workshop/README.ko.md)에서 확인하세요.

| 계층 | 모듈과 도구 | 역할 |
| --- | --- | --- |
| CLI 핵심 | Python 3.12.x, `uv`, `pyproject.toml`, `uv.lock`, `__main__.py`, `core.py`, `production.py` | 계약 `1.4` 집행, 세션 검증, Run과 출력 조정 |
| 미디어 | `ffprobe`, `FFmpeg`, `ffplay` (`library.py`, `samples.py`, `compose.py`, `render.py`) | 트랙·시각 조회, 표본 추출, 시사본·마스터 합성 |
| 비전 | FilmVision (`vision/`, `bridge.py`, `blur.py`, `protected.py`) | 로컬 Swift·Apple Vision 추적, 마스크, 요청 컷 얼굴 가림 |
| 음성 전사 | `mlx-whisper==0.4.3`, `mlx-community/whisper-large-v3-mlx` (`observe.py`, `samples.py`) | 로컬 오프라인 한국어 발화 시점 전사 |
| 그래픽 | Remotion (TSX), HyperFrames (HTML), `gfx.py`, `kit/`, `renderer/` | 허용 묶음을 오프라인 VM에 전달하고 결과 자산 수신 |

로컬 `ffplay` 재생만으로 모델의 청취를 증명할 수 없습니다. FilmVision은 오프라인으로 `cache/filmvision/`에 빌드되며, 사용자가 요청한 컷 얼굴 가림은 이전 계약의 전면 보호 재개 경로와 구분됩니다. `.agents/skills/`와 `.claude/skills/`의 안내 27개는 새 에이전트나 권한, 승인 단계를 만들지 않습니다.

<a id="파일은-어디에-있나요"></a>
<a id="재개-전용--계약-1013"></a>
<a id="접근-경계"></a>

## 저장 위치와 Run 기록

```text
input/                    원본, 읽기 전용
cache/filmvision/         로컬 빌드 FilmVision 바이너리
work/film-flow/RUN_ID/    run.json, sources.json, brief.md, moments.md, tasks/, pilot/, revisions/, assets/, private/
output/film-flow/RUN_ID/  납품 파일 (기본 master.mp4 하나)
```

한 번에 한 명령만 같은 Run의 기록을 바꾸며, 최종 출력은 별도 잠금으로 직렬화됩니다. `pilot/`이나 `revisions/` 아래 배정 폴더에는 지정된 작성자 한 명만 쓸 수 있습니다. 계약 `1.4`는 요청 파일을 `tasks/`에 두며, 이전 계약의 `personal.json`, `boundary.json`, `paths.json`, `guard.json`과 전달 사본은 존재하지 않습니다. 선택 자료인 `style/`, `research/references/`, `workshop/materials/`는 Run 기록 밖에 남습니다.

<a id="직접-그린-그래픽"></a>
<a id="지켜야-할-경계"></a>
<a id="직접-그린-그래픽이-지나가는-길"></a>

## 오프라인 렌더 VM 경계

글자 스타일과 일반 영상 합성은 Mac 호스트에서 바로 처리합니다. 반면 `workshop/renderer/`의 새 TSX·HTML 그래픽 코드는 호스트에서 실행하지 않고 Node.js 20 이상, 브라우저, `renderer/worker.mjs`, FFmpeg `prores_ks`를 갖춘 오프라인 렌더 VM에서만 실행합니다. `gfx.py`는 허용된 묶음만 보내고 `output.mov`와 `receipt.json`을 돌려받습니다.

<a id="새-run-안에서-일어나는-일"></a>
<a id="시안부터-납품본까지-같은-편집"></a>
<a id="승인-1-뒤의-인수인계"></a>

## 처리 예시와 중단 조건

`input/jeju` 편집 요청이 들어오면 `start`가 `work/film-flow/jeju/`를 열고, Workshop이 `ffprobe`로 파일을 확인하고 `S001`로 등록합니다. 이어서 배정된 Director가 `observe`로 허용 구간을 확인해 `edit.json`을 작성하고, 새 TSX 그래픽은 오프라인 VM에서 `output.mov`와 `receipt.json`을 받아 온 뒤 로컬 FFmpeg가 `output/film-flow/jeju/r01/a01/master.mp4`를 만듭니다.

경계나 도구 조건이 깨지면 즉시 멈춥니다. VM 작업을 호스트에서 대신 실행하거나, 도구가 없다고 Brief의 필수 효과를 임의로 빼거나, 끝난 출력 파일을 덮어쓰지 않습니다. 원본이 바뀌면 그 파일에 의존한 컷, 캐시, 출력과 이후 결정만 만료시킵니다. 렌더가 실패하면 완료된 파일은 보존하고 실패한 작업부터 재개합니다. 다음으로 Ingest가 `input/` 원본을 등록하는 방식을 확인합니다.

## 함께 읽기

[Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/main/docs/film-me.ko.md) · [엔진과 실행 환경](engines.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)
