# 첫 작품을 준비하는 법

[English](getting-started.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

Film Me v1.4.1에서 새 작품을 시작하려면 관리자가 Apple silicon Mac에서 오프라인 환경을 한 번 준비하고 Orca에 Film Flow v1.4.1을 연결해야 합니다. 준비가 끝나면 채팅 사용자는 `input/`에 촬영분을 두고 채팅으로 요청만 하면 됩니다.

[관리자가 준비할 도구](#관리자가-준비할-도구) · [Python 준비](#python-준비) · [촬영 폴더를 지정하고 작품 요청하기](#촬영-폴더를-지정하고-작품-요청하기) · [첫 응답과 중단 조건](#첫-응답과-중단-조건) · [편집 전 참고 기록](#편집-전-참고-기록)

![관리자가 Mac을 준비하고 사용자가 촬영분을 넣은 뒤 Orca에서 작품을 요청합니다.](figures/getting-started.ko.svg)

[크게 보기](figures/getting-started.ko.svg) · [HTML 원본](figures/getting-started.ko.html)

<a id="설치-조회표"></a>
<a id="clone에-들어-있는-것"></a>
<a id="꼭-준비할-것"></a>
<a id="필요할-때만-준비할-것"></a>
<a id="준비하는-순서"></a>
<a id="film-flow-연결하기"></a>
<a id="그래픽을-쓸-때만-준비할-것"></a>
<a id="원본-넣기"></a>

## 관리자가 준비할 도구

저장소 복제본에는 `workshop/`, `workshop/kit/`, `workshop/renderer/`, `workshop/skill-index.json`, `.agents/skills/`와 `.claude/skills/`의 안내 27개, `style/MOMENT.md`가 이미 들어 있습니다. Workshop은 실행 중 아무것도 내려받지 않으므로 나머지는 관리자가 미리 준비합니다.

| 구분 | 준비 항목 |
| --- | --- |
| 기본 호스트 | Apple silicon macOS, Python 3.12.x, `uv`, `ffmpeg-full`, `ffplay` (`libass`, `zimg`, `libx264`), Swift 도구 |
| 워크플로 | Film Flow v1.4.1 (workflow `v7`, 계약 `1.4`, 엔진 `6`, `mode` 없음), Orca (`orca-cli`, `orchestration`) |
| 모델 | Coordinator `gpt-6.3-astra xhigh`, Director 최소 한 개 (`gpt-6.3-astra xhigh` 또는 `claude-opus-5-6 xhigh`) |
| 선택 항목 | `mlx_whisper`와 `mlx-community/whisper-large-v3-mlx`, 오프라인 렌더 VM (새 TSX·HTML용), `private/gazetteer.tsv`, `style/`, `research/`, `workshop/materials/` |

처음 인물을 추적할 때 `workshop/vision/`이 오프라인으로 `cache/filmvision/`에 빌드되며 바이너리 해시가 바뀌면 사용이 중단됩니다. 선택 도구가 없으면 해당 기능만 멈춥니다.

<a id="환경-만들기"></a>

## Python 준비

Python 3.12.x를 먼저 설치하세요. [프로젝트 설정](../pyproject.toml)은 `offline = true`와 `python-downloads = "never"`를 사용합니다. [uv.lock](../uv.lock)이 지정한 패키지 파일은 uv 캐시에 준비합니다. 가급적 두 Mac의 Apple silicon 환경과 Python, uv 버전을 맞추세요.

캐시가 비어 있다면 패키지 다운로드를 허용한 별도 준비 기기에 빈 폴더를 만들고 `pyproject.toml`과 `uv.lock`만 복사하세요. 아래 명령은 프로젝트 설정을 건너뛰어 다운로드를 허용하므로 그 폴더에서만 실행합니다. 제작용 저장소에서는 실행하지 마세요. 새 Mac에서 직접 설치해 본 예시는 아닙니다.

```bash
uv sync --frozen --no-config --no-python-downloads --no-install-project --cache-dir "$HOME/film-me-uv-cache"
```

가상환경과 인증 정보는 빼고 전용 캐시만 내부 링크를 유지해 옮깁니다. 제작용 Mac에서 같은 경로를 쓴다면 `export UV_CACHE_DIR="$HOME/film-me-uv-cache"`로 지정하세요. 저장소 루트에서 다음 두 명령을 실행합니다. 패키지가 없으면 중단하고 준비 기기에서 보충합니다.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

`--help`는 CLI 실행 가능 여부만 확인합니다. 로컬 한국어 전사를 쓰려면 `~/.cache/huggingface/hub`(또는 설정된 Hub 캐시)에 `mlx-community/whisper-large-v3-mlx`를 미리 둡니다. 전사는 `HF_HUB_OFFLINE=1`로 실행되며 캐시 오류가 나면 멈춥니다.

<a id="첫-요청-보내기"></a>
<a id="이어-가거나-새로-만들기"></a>

## 촬영 폴더를 지정하고 작품 요청하기

명령 실행과 파일 등록은 Coordinator에게 맡기세요. 읽기 전용 촬영분을 `input/` 아래(예 `input/jeju`)에 두고, Orca에서 `gpt-6.3-astra xhigh` Coordinator로 Film Me 프로젝트를 연 뒤 연출과 제한 사항을 함께 요청합니다.

> `/film-flow` `input/jeju` 촬영분으로 자연스러운 대화와 반응이 사는 한국어 여행 브이로그를 만들어 주세요. `input/jeju/private` 폴더는 빼고, 시안은 두 편을 비교하고 싶어요. 부두 장면에서 지나가는 사람은 가려 주세요.

<a id="재개-전용--계약-1013"></a>

## 첫 응답과 중단 조건

Coordinator는 Orca에서 `gpt-6.3-astra xhigh` 세션을 확인하고 계약 `1.4`로 Run을 연 뒤 `brief.md`를 저장합니다. 이어서 편집에 필요한 장면과 소리가 제작 모델 제공사에 전달될 수 있다고 한 번 안내하며, 제외 요청을 관찰 전에 적용합니다. 사용자가 전송 전에 물어보라고 했다면 답을 기다립니다.

아래 조건에 걸리면 진행을 멈춥니다.

- Orca가 `gpt-6.3-astra xhigh`를 확인하지 못하거나 Film Flow와 Film Me 버전이 `v1.4.1`과 다릅니다. Brief를 보존하고 필요한 세션이나 버전을 알립니다.
- 쓸 수 있는 Director 모델이 없습니다. 로컬 준비까지만 마치고 멈추며 다른 모델로 자동 대체하지 않습니다. 비교 후보가 한 명만 남으면 혼자 진행해도 되는지 묻습니다.
- 경로가 모호하거나 읽을 수 없거나 쓸 원본이 0개이거나 사용자 제한으로 필수 장면·효과가 막힙니다.

추가 비용, 공개 게시, 제작 외 전달, 지정 모델 변경은 각각 명시적 승인이 필요합니다. Ingest에서 쓸 수 있는 원본이 등록되면 Discover와 시안 검토로 이어집니다.

<a id="격리와-재생을-확인하는-시점"></a>
<a id="본편-편집-전에-확인할-연구-기록"></a>
<a id="직접-할-일"></a>

## 편집 전 참고 기록

이 절차는 계약 `1.0`~`1.3`으로 시작한 기존 Run의 **재개 전용**입니다. 해당 Run은 `run.json`을 고치지 않고 원래 버전과 규칙으로만 이어 갑니다. 새 `1.4.1` Run에는 편집 전 참고 기록이 필요 없으며, `style/`이나 `research/` 메모가 있더라도 지정되거나 선택된 감독에게만 전달합니다.

## 함께 읽기

[Film Flow 설치와 시작](https://github.com/soom-kang/film-flow/blob/main/docs/setup.ko.md) · [촬영분 열기](ingest.ko.md) · [개인정보와 전송 제한](privacy.ko.md)
