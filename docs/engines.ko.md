# 제작 엔진과 실행 환경

[English](engines.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.5.4

Film Me는 핵심 미디어 처리를 로컬 Apple Silicon macOS에서 실행하고 새 그래픽 코드는 선택적인 오프라인 렌더 VM에 격리합니다. 1.5.4는 실행 중 아무것도 내려받지 않으므로 필수 도구나 준비된 모델이 없으면 해당 의존 작업만 멈춥니다.

[Mac에서 쓰는 도구](#mac에서-쓰는-도구) · [오프라인 VM에서 쓰는 두 렌더러](#오프라인-vm에서-쓰는-두-렌더러) · [예시와 멈춤 기준](#예시와-멈춤-기준)

자동 가림은 OpenCV와 YuNet이 얼굴 위치를 찾고, FilmVision이 해당 레이어에 가림을 합성하는 순서로 진행합니다. 두 단계 모두 Mac에서 실행합니다.

## Mac에서 쓰는 도구

운영자가 `uv sync --offline --frozen`(`offline = true`, `python-downloads = "never"`)으로 고정된 로컬 패키지를 준비하고, 사용자가 채팅에서 요청한 내용에 따라 얼굴 가림, 지명 조회, 새 그래픽 같은 선택 도구의 실행 여부가 정해집니다. 버전 고정, 선택 가능 여부, 실제 Run 실행 사실은 서로 구별합니다. `.venv/bin/python -m workshop --help` 실행은 CLI 사용 가능 여부만 확인합니다.

| 도구 | 목적과 실행 환경 | 단계 | 입력과 출력 | 언제 필요한가 | 의존성과 구현 근거 |
|---|---|---|---|---|---|
| macOS, Python, `uv` | 로컬 오프라인 `.venv` 준비 | 전체 | 잠금 파일에서 `.venv` 생성 | 필수입니다. 환경이 맞지 않으면 준비가 멈춥니다 | Apple Silicon macOS, Python `>=3.12,<3.13`, `uv` (`pyproject.toml`, `uv.lock`) |
| Workshop CLI | 로컬 Run, 관찰, 합성, 출력 연결 | Brief~Master | 요청과 `edit.json`에서 표본, 시사본, `master.mp4` 생성 | 필수입니다. 모든 Run 명령이 멈춥니다 | `.venv/bin/python -m workshop` (`workshop/__main__.py`, `workshop/core.py`, `workshop/production.py`) |
| `ffprobe` | 로컬 트랙과 PTS 시각 조회 | Ingest, Discover, Edit, Polish, Master | 원본에서 메타데이터와 PTS 읽기 | 필수입니다. 스트림 조회와 시각 확인이 멈춥니다 | `ffmpeg-full` (`workshop/library.py`, `workshop/samples.py`) |
| FFmpeg | 로컬 추출, 변환, 합성, 출력 | Ingest, Discover, Pilot~Master | 원본과 `edit.json`에서 프레임, WAV, 시사본, `master.mp4` 생성 | 필수입니다. 추출, 합성, 렌더가 멈춥니다 | `ffmpeg-full`(`libass`, `zimg`, `libx264`) (`workshop/samples.py`, `workshop/compose.py`, `workshop/render.py`) |
| `ffplay` | 로컬 호스트 재생 확인 | Review | 로컬 재생과 [효과음 파형·주파수 대조](../workshop/EFFECTS.ko.md#sound-evidence) | 설치 안내에 포함됩니다. 로컬 재생만으로 모델이 들었다고 판단할 수 없습니다 | `ffmpeg-full` (`workshop/library.py`) |
| OpenCV와 YuNet | 얼굴과 특징점을 찾고 IoU와 EMA로 추적 | Pilot, Edit, Polish | 선택 구간에서 장면별 트랙과 위치 생성 | 자동 추적에 필요합니다. 모델을 쓸 수 없으면 수동 위치를 확인합니다 | `opencv-python-headless==4.13.0.92`, `face_detection_yunet_2023mar.onnx`, `workshop/face_tracks.py` |
| FilmVision | 원본 레이어에 가장자리가 부드러운 타원형 가림을 합성 | Pilot, Edit, Polish, Master | 마스크와 원본에서 가림 처리한 프레임 생성 | 가림이 필요할 때 씁니다. Master는 동결한 마스크를 재사용합니다 | Swift, Core Image, `cache/filmvision/`, `workshop/bridge.py`, `workshop/blur.py` |
| `mlx-whisper` | 로컬 한국어 발화 시점 전사 | Discover, Pilot, Edit | 추출 음성에서 전사 구간 생성 | 선택입니다. 캐시가 없으면 전사만 멈추며 무음으로 보지 않습니다 | `mlx-whisper==0.4.3`, Hub 캐시(`~/.cache/huggingface/hub` 또는 `HF_HUB_CACHE`)의 `mlx-community/whisper-large-v3-mlx`, `HF_HUB_OFFLINE=1` (`workshop/observe.py`, `workshop/samples.py`) |
| 지명 표 | 로컬 지명 조회 | Edit, Polish | 지명 질의에서 허용 지명 반환 | 선택입니다. 파일이 없으면 지명 조회만 건너뜁니다 | 사용자 제공 `private/gazetteer.tsv` |
| Remotion | 오프라인 VM TSX 그래픽 렌더 | Pilot, Edit, Polish | 허용 TSX 묶음에서 `output.mov`, `receipt.json` 생성 | 필요한 경우에 사용합니다. 글자 스타일과 로컬 합성은 VM 없이 동작합니다 | Node.js `>=20`, 브라우저, FFmpeg `prores_ks`, `@remotion/bundler`, `@remotion/cli`, `@remotion/renderer`, `remotion` `4.0.550`, `react`, `react-dom` `19.3.1` (`workshop/gfx.py`, `workshop/kit/`, `workshop/renderer/package.json`, `workshop/renderer/worker.mjs`) |
| HyperFrames | 오프라인 VM HTML·CSS·SVG 그래픽 렌더 | Edit, Polish | 허용 HTML 묶음에서 `output.mov`, `receipt.json` 생성 | 필요한 경우에 사용합니다. VM 없이 로컬 합성이 이어집니다 | Node.js `>=20`, 브라우저, FFmpeg `prores_ks` (`workshop/gfx.py`, `workshop/renderer/worker.mjs`) |

## 오프라인 VM에서 쓰는 두 렌더러

새 그래픽 코드는 허용된 묶음만 오프라인 VM으로 보내 실행하고 무음 투명 `output.mov`와 `receipt.json`을 돌려받습니다. Remotion은 고정된 `4.0.550` 패키지, React `19.3.1`, `workshop/kit/` 도구로 React TSX를 번들링합니다. HyperFrames는 React 번들링 없이 독립 HTML, CSS, SVG를 프레임별로 렌더합니다. 한 그래픽에 두 엔진을 섞지 않으며 호스트에서 VM 작업을 대신 실행하지 않습니다.

## 예시와 멈춤 기준

자동 추적에는 [승인한 모델과 라이선스](../workshop/FACES.ko.md)가 필요합니다. 제작 중에는 모델을 내려받지 않습니다. 가림을 확정할 수 없는 구간은 표시하고 해당 출력의 전달을 보류합니다. 필수 그래픽에는 25 fps를 지원하는 격리 VM이 필요합니다. 기본 자막, 위치 핀, 줌과 [허용된 효과음](../workshop/EFFECTS.ko.md)은 Mac에서 처리합니다.

## 함께 읽기

[Workshop의 내부 구조](architecture.ko.md) · [오프라인 렌더러](../workshop/renderer/README.ko.md) · [프로젝트 Skill 27개](skills.ko.md)
