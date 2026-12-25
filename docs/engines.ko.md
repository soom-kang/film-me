# 제작 엔진과 실행 환경

[English](engines.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

Film Me는 핵심 미디어 처리를 로컬 Apple Silicon macOS에서 실행하고 새 그래픽 코드는 선택적인 오프라인 렌더 VM에 격리합니다. 1.4.1은 실행 중 아무것도 내려받지 않으므로 필수 도구나 준비된 모델이 없으면 해당 의존 작업만 멈춥니다.

[Mac에서 쓰는 도구](#mac에서-쓰는-도구) · [오프라인 VM에서 쓰는 두 렌더러](#오프라인-vm에서-쓰는-두-렌더러) · [예시와 멈춤 기준](#예시와-멈춤-기준)

![필수 macOS Workshop과 FFmpeg 계층 위에 선택적인 FilmVision, mlx-whisper, 오프라인 VM 렌더러가 얹히는 구조를 보여 줍니다.](figures/engines.ko.svg)

[크게 보기](figures/engines.ko.svg) · [HTML 원본](figures/engines.ko.html)

## Mac에서 쓰는 도구

운영자가 `uv sync --offline --frozen`(`offline = true`, `python-downloads = "never"`)으로 고정된 로컬 패키지를 준비하고, 사용자가 채팅에서 요청한 내용에 따라 얼굴 가림, 지명 조회, 새 그래픽 같은 선택 도구의 실행 여부가 정해집니다. 버전 고정, 선택 가능 여부, 실제 Run 실행 사실은 서로 구별합니다. `.venv/bin/python -m workshop --help` 실행은 CLI 사용 가능 여부만 확인합니다.

| 도구 | 목적과 실행 환경 | 단계 | 입력과 출력 | 언제 필요한가 | 의존성과 구현 근거 |
|---|---|---|---|---|---|
| macOS, Python, `uv` | 로컬 오프라인 `.venv` 준비 | 전체 | 잠금 파일에서 `.venv` 생성 | 필수입니다. 환경이 맞지 않으면 준비가 멈춥니다 | Apple Silicon macOS, Python `>=3.12,<3.13`, `uv` (`pyproject.toml`, `uv.lock`) |
| Workshop CLI | 로컬 Run, 관찰, 합성, 출력 연결 | Brief~Master | 요청과 `edit.json`에서 표본, 시사본, `master.mp4` 생성 | 필수입니다. 모든 Run 명령이 멈춥니다 | `.venv/bin/python -m workshop` (`workshop/__main__.py`, `workshop/core.py`, `workshop/production.py`) |
| `ffprobe` | 로컬 트랙과 PTS 시각 조회 | Ingest, Discover, Edit, Polish, Master | 원본에서 메타데이터와 PTS 읽기 | 필수입니다. 스트림 조회와 시각 확인이 멈춥니다 | `ffmpeg-full` (`workshop/library.py`, `workshop/samples.py`) |
| FFmpeg | 로컬 추출, 변환, 합성, 출력 | Ingest, Discover, Pilot~Master | 원본과 `edit.json`에서 프레임, WAV, 시사본, `master.mp4` 생성 | 필수입니다. 추출, 합성, 렌더가 멈춥니다 | `ffmpeg-full`(`libass`, `zimg`, `libx264`) (`workshop/samples.py`, `workshop/compose.py`, `workshop/render.py`) |
| `ffplay` | 로컬 호스트 재생 확인 | Review | 로컬 영상을 화면으로 재생 | 설치 안내에 포함됩니다. 로컬 재생만으로 모델이 들었다고 판단할 수 없습니다 | `ffmpeg-full` (`workshop/library.py`) |
| FilmVision | 로컬 검출, 윤곽, 추적, 마스크, 요청 컷 가림, 계약 1.1~1.3 재개 시 추적 보호 | Edit, Polish, Master | 촬영분과 컷 규칙에서 마스크, 추적, 가림 결과 생성 | 요청 시에만 필요합니다. 저장된 바이너리 해시가 바뀌면 사용이 멈춥니다 | Swift 도구, Apple Vision, `cache/filmvision/` 오프라인 빌드 (`workshop/vision/`, `workshop/bridge.py`, `workshop/blur.py`, `workshop/protected.py`) |
| `mlx-whisper` | 로컬 한국어 발화 시점 전사 | Discover, Pilot, Edit | 추출 음성에서 전사 구간 생성 | 선택입니다. 캐시가 없으면 전사만 멈추며 무음으로 보지 않습니다 | `mlx-whisper==0.4.3`, Hub 캐시(`~/.cache/huggingface/hub` 또는 `HF_HUB_CACHE`)의 `mlx-community/whisper-large-v3-mlx`, `HF_HUB_OFFLINE=1` (`workshop/observe.py`, `workshop/samples.py`) |
| 지명 표 | 로컬 지명 조회 | Edit, Polish | 지명 질의에서 허용 지명 반환 | 선택입니다. 파일이 없으면 지명 조회만 건너뜁니다 | 사용자 제공 `private/gazetteer.tsv` |
| Remotion | 오프라인 VM TSX 그래픽 렌더 | Pilot, Edit, Polish | 허용 TSX 묶음에서 `output.mov`, `receipt.json` 생성 | 필요한 경우에 사용합니다. 글자 스타일과 로컬 합성은 VM 없이 동작합니다 | Node.js `>=20`, 브라우저, FFmpeg `prores_ks`, `@remotion/bundler`, `@remotion/cli`, `@remotion/renderer`, `remotion` `4.0.550`, `react`, `react-dom` `19.3.1` (`workshop/gfx.py`, `workshop/kit/`, `workshop/renderer/package.json`, `workshop/renderer/worker.mjs`) |
| HyperFrames | 오프라인 VM HTML·CSS·SVG 그래픽 렌더 | Edit, Polish | 허용 HTML 묶음에서 `output.mov`, `receipt.json` 생성 | 필요한 경우에 사용합니다. VM 없이 로컬 합성이 이어집니다 | Node.js `>=20`, 브라우저, FFmpeg `prores_ks` (`workshop/gfx.py`, `workshop/renderer/worker.mjs`) |

## 오프라인 VM에서 쓰는 두 렌더러

새 그래픽 코드는 허용된 묶음만 오프라인 VM으로 보내 실행하고 무음 투명 `output.mov`와 `receipt.json`을 돌려받습니다. Remotion은 고정된 `4.0.550` 패키지, React `19.3.1`, `workshop/kit/` 도구로 React TSX를 번들링합니다. HyperFrames는 React 번들링 없이 독립 HTML, CSS, SVG를 프레임별로 렌더합니다. 한 그래픽에 두 엔진을 섞지 않으며 호스트에서 VM 작업을 대신 실행하지 않습니다.

## 예시와 멈춤 기준

`S001` `[10000, 14000)`을 12 fps로 관찰할 때 `ffprobe`가 PTS를 읽고 FFmpeg가 프레임과 음량을 추출하며, 준비된 경우 `mlx-whisper`가 "이제 갈까?"를 전사합니다. 늦게 나온 웃음이 잘 읽히므로 FilmVision과 VM은 실행하지 않습니다. 필수 바이너리, FilmVision 해시, 모델, 필수 VM 그래픽이 실패하면 즉시 멈추며 요청된 효과를 임의로 빼지 않습니다. 다음으로 개인 정보 없이 영향 구간과 오류를 알리고 빠진 의존성을 복구한 뒤 영향받은 작업만 다시 확인합니다.

## 함께 읽기

[Workshop의 내부 구조](architecture.ko.md) · [오프라인 렌더러](../workshop/renderer/README.ko.md) · [프로젝트 Skill 27개](skills.ko.md)
