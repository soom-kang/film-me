# 첫 작품을 준비하는 법

**v1.10.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. 1.10 원본 정책과 기존 1.10 전달 보호 규칙을 적용한다.

[English](getting-started.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.10.0

Film Me 1.10.0은 허용된 Apple silicon Mac의 별도 작업공간에 준비합니다. 새 작품을 시작하기 전에 Film Flow Skill, Orca 진입 지침, Film Me 프로젝트 지침을 맞추세요. 기존 Run은 원래 설치본에서 이어 갑니다.

Film Me의 `.agents/skills/film-flow`는 인접한 `../film-flow/skills/film-flow` 소스를 가리킨다. 두 저장소를 같은 상위 폴더에 두고 프로젝트 Skill의 버전이 1.10.0인지 확인한다. 전역 1.5.7을 대신 사용하지 않는다.

verified에는 실제 오디오 수신 증명이 필요하다. local 선택 청취에서는 공용 표본을 살핀다. 모호한 대화는 해석 없이 동기 원본을 유지하거나 실제 청취를 요청한다. full 요청은 전량 청취를 유지한다.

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

제작 명령과 그래픽 키트는 `workshop/`에 있습니다. [Skill 색인](skills.ko.md)의 27개 항목 중 이 작업공간에서 실제로 열 수 있는 자료만 사용합니다. Workshop은 제작 중에 패키지나 모델을 내려받지 않습니다.

| 구분 | 준비 항목 |
| --- | --- |
| 기본 호스트 | Apple silicon macOS, Python 3.12.x, `uv`, `ffmpeg-full`, `ffplay` (`libass`, `zimg`, `libx264`), Swift 도구 |
| 워크플로 | Film Flow 1.10.0 (workflow `v8`, 계약 `1.10`, 엔진 `7`, `mode` 없음), Orca (`orca-cli`, `orchestration`) |
| 모델 | Coordinator `gpt-6.3-astra xhigh`, 독립된 두 Director (`gpt-6.3-astra xhigh`와 `claude-opus-5-6 xhigh`) |
| 소리 조사 시 전사 필수, 나머지는 선택 항목 | `mlx_whisper`와 `mlx-community/whisper-large-v3-mlx`, 오프라인 렌더 VM (새 TSX·HTML용), `private/gazetteer.tsv`, `style/`, `research/`, `workshop/materials/` |

자동 얼굴 추적에는 `opencv-python-headless==4.13.0.92`와 [승인된 YuNet 모델](../workshop/FACES.ko.md)을 씁니다. 별도로 준비한 ONNX 파일, 라이선스와 승인 기록은 `cache/models/`에 보관합니다. 자동 추적을 쓸 수 없으면 수동으로 위치를 정해 해당 구간을 확인합니다. 가림 합성은 FilmVision이 맡습니다. [효과음 모음](../workshop/EFFECTS.ko.md#브이로그-효과음-준비)은 Git에 포함되지 않습니다. 새 Mac에는 사용 조건을 확인한 `media/sfx/vlog/` 전체를 옮깁니다. Workshop이 작품별 사본을 준비합니다.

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

읽기 전용 촬영분을 `input/` 아래에 두고 Orca에서 진입 정책에 맞는 Codex 주 채팅으로 Film Me를 엽니다. 촬영분이 지정됐다면 `$film-flow`만 입력하세요. 폴더를 정하거나 제외할 범위가 있으면 그 내용만 덧붙이세요. [예고·독백·장면별 호흡](creative-direction.ko.md)과 기본 효과음은 매번 설명할 필요가 없습니다. [전달 전 검수](delivery.ko.md#story-checks)는 제작진이 진행합니다.

> `$film-flow input/jeju`에서 `input/jeju/private`는 빼고 이번에는 현장음만 써 주세요.

<a id="재개-전용--계약-1013"></a>

## 첫 응답과 중단 조건

Coordinator는 Orca에서 주 채팅의 모델과 추론 강도를 확인하고 계약 `1.10`로 Run을 연 뒤 `brief.md`를 저장합니다. 이어서 허용된 화면과 전사문이 제작 모델 제공사에 전달될 수 있다고 한 번 안내하며, 제외 요청을 관찰 전에 적용합니다. 사용자가 전송 전에 물어보라고 했다면 답을 기다립니다.

아래 조건에 걸리면 진행을 멈춥니다.

- Orca가 허용된 주 채팅을 확인하지 못하거나 Film Flow와 Film Me 버전이 `1.10.0`과 다릅니다. Brief를 보존하고 필요한 세션이나 버전을 알립니다.
- 감독 한 명이라도 쓸 수 없으면 로컬 준비를 계속하고 비교를 보류합니다. 임의로 모델을 바꾸지 않습니다.
- 사용자 제한으로 필수 장면·효과가 막히거나 쓸 원본이 하나도 없습니다. 열리지 않는 허용 파일은 복구하거나 사용자가 명시적으로 제외할 때까지 전편 조사에서 미결로 둡니다.

추가 비용, 공개 게시, 제작 외 전달, 지정 모델 변경은 각각 명시적 승인이 필요합니다. Ingest에서 쓸 수 있는 원본이 등록되면 Discover와 시안 검토로 이어집니다.

<a id="격리와-재생을-확인하는-시점"></a>
<a id="본편-편집-전에-확인할-연구-기록"></a>
<a id="직접-할-일"></a>

## 편집 전 참고 기록

이 절차는 계약 `1.0`~`1.3`으로 시작한 기존 Run의 **재개 전용**입니다. 해당 Run은 `run.json`을 고치지 않고 원래 버전과 규칙으로만 이어 갑니다. 새 `1.10.0` Run에는 편집 전 참고 기록이 필요 없으며, `style/`이나 `research/` 메모가 있더라도 지정되거나 선택된 감독에게만 전달합니다.

## 함께 읽기

[Film Flow 설치와 시작](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/setup.ko.md) · [촬영분 열기](ingest.ko.md) · [개인정보와 전송 제한](privacy.ko.md)

## 계약 1.10

Orca 신원과 청취 경로를 따로 확인한다. 로컬 검토에는 오디오 수신 증명이 필요 없으며 verified 전송은 현재 미지원이다. 새 작품에는 대응하는 1.10.0 소스를 쓴다. [연동 조건](../workshop/README.ko.md)
