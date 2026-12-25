# 시작하기

[English](getting-started.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

Film Me v1.4.0을 한 번 준비하면 이후의 작품은 채팅에서 만듭니다. 도구가 준비돼 있다면 [첫 요청](#첫-요청-보내기)으로 넘어가세요. 한 작품의 작업과 기록을 **Run**이라고 부릅니다.

## 설치 조회표

저장소에는 코드와 문서가 들어 있습니다. 전역 스킬, 모델, 개인 자료는 clone이나 `uv sync`로 복원되지 않습니다.

### clone에 들어 있는 것

| 항목 | 위치 |
| --- | --- |
| Workshop 명령과 FilmVision의 Swift 소스 | `workshop/` |
| 그래픽 제작 키트와 VM용 렌더러 소스 | `workshop/kit/`, `workshop/renderer/` |
| 스킬 27개의 프로젝트 사용법 | `workshop/skill-index.json` |
| 스킬 27개의 `SKILL.md`와 연결 링크 | `.agents/skills/`, `.claude/skills/` |
| 순간 노트 양식 | `style/MOMENT.md` |

### 꼭 준비할 것

| 항목 | 쓰는 곳 |
| --- | --- |
| Apple Silicon을 쓰는 macOS | 모든 작업 |
| Python 3.12.x, uv, [잠금 파일에 맞는 로컬 패키지](#환경-만들기) | Workshop 명령 |
| ffmpeg-full과 ffplay | 미리보기, 출력, 재생 |
| Swift 도구 | 이 기기에서 FilmVision 빌드 |
| 직접 선택한 `film-flow` 스킬 v1.4.0 | 역할, 단계, 결정 |
| Film Me를 프로젝트로 열 수 있는 Orca | 모델 세션 실행. `orca-cli`와 `orchestration` 스킬도 필요 |
| Coordinator용 Astra 6.3 xhigh와 감독 모델 하나 이상 | [모델 조회표](models.ko.md#모델-조회표)에서 확인 |

### 필요할 때만 준비할 것

| 하려는 일 | 준비할 것 |
| --- | --- |
| 말소리를 글로 옮기기 | 로컬 MLX Whisper large v3 모델 |
| TSX나 HTML로 새 그림 그리기 | [렌더 VM](#그래픽을-쓸-때만-준비할-것) |
| 개인 취향과 참고 카드 활용하기 | `style/DIRECTION.md`, `style/REFERENCE_PLAYBOOK.md`, `research/` |
| 직접 모은 편집 재료 쓰기 | `workshop/materials/` |
| 외부 스킬의 원문 읽기 | 해당 폴더의 사용 조건과 버전을 확인. [프로젝트 가이드](skills.ko.md#clone-범위)를 참고할 때는 생략 가능 |

`style/`에서 공개하는 자료는 순간 노트 양식입니다. [v1.2.0 태그](https://github.com/soom-kang/film-me/tree/v1.2.0/style)에는 `MOMENT.md`가 들어 있고, 이 문서에서는 한글과 영어로 볼 수 있습니다. 나머지 개인 자료가 없어도 제작 키트를 쓰거나 새 그림을 그릴 수 있습니다.

## 준비하는 순서

도구를 준비하고 Film Flow를 선택한 뒤 Python 환경을 만듭니다. 선택 도구는 작품에 필요할 때 더합니다. 준비가 끝나면 작품을 만들 때 터미널을 쓰지 않습니다.

## Film Flow 연결하기

1. [Film Flow](https://github.com/soom-kang/film-flow) v1.4.0을 프로젝트 또는 전역에 설치합니다. Film Me와 Film Flow가 모두 v1.4.0이어야 합니다. workflow는 v7, 계약은 `1.4`, 엔진은 `6`입니다. 기존 Run에서 쓰는 이전 버전은 별도로 보관합니다.
2. Orca에서 Film Me 프로젝트를 `gpt-6.3-astra xhigh` Coordinator로 엽니다. Coordinator가 Orca에서 제공하는 세션 정보를 확인합니다. 모델이나 effort를 알 수 없으면 제작 조건을 보존하고 어떤 세션이 필요한지 알려 줍니다. 사용자가 세션 번호를 찾거나 입력하지 않습니다.

## 환경 만들기

[프로젝트 설정](../pyproject.toml)은 `offline = true`, `python-downloads = "never"`입니다. Python 3.12.x를 먼저 설치하세요. [uv.lock](../uv.lock)은 필요한 패키지와 버전을 기록한 파일입니다. 패키지 자체는 들어 있지 않습니다.

**새 Mac의 uv 캐시가 비어 있다면** 설치 전에 패키지를 따로 준비해야 합니다. 이 저장소에는 빈 캐시를 자동으로 채우는 절차가 없습니다. 다음은 전용 캐시를 이용하는 방법입니다.

1. 촬영본과 개인 자료가 없는 설치 환경에서 이 버전의 `uv.lock`에 맞는 패키지를 전용 uv 캐시에 준비합니다. 대상 Mac과 같은 Apple Silicon 환경, Python 3.12.x, 같은 uv 버전을 권장합니다.
2. 준비된 캐시를 새 Mac에 두고 [`UV_CACHE_DIR`](https://docs.astral.sh/uv/reference/environment/#uv_cache_dir)에 그 경로를 지정합니다. 저장소의 `cache/`는 영상 편집 도구가 쓰는 별도 폴더입니다.

캐시를 처음 준비한다면 패키지 다운로드가 허용된 별도 설치용 Mac에 Python 3.12.x를 설치하고, 빈 폴더에 이 버전의 `pyproject.toml`과 `uv.lock`만 복사합니다. 그 폴더에서 새 전용 캐시를 만듭니다. 아래는 [uv 설정](https://docs.astral.sh/uv/concepts/configuration-files/)과 [sync 옵션](https://docs.astral.sh/uv/reference/cli/#uv-sync)을 따른 예시입니다. 새 Mac에서 직접 실행해 보지는 않았습니다.

```bash
uv sync --frozen --no-config --no-python-downloads --no-install-project --cache-dir "$HOME/film-me-uv-cache"
```

`--no-config`는 오프라인 모드를 포함한 기존 설정을 건너뜁니다. 다운로드를 허가받은 별도 설치 폴더에서만 쓰세요. uv가 끝나면 가상 환경은 두고 캐시 전체를 링크까지 보존해 옮깁니다. 대상 Mac에서도 같은 이름으로 두었다면 작업할 터미널에서 `export UV_CACHE_DIR="$HOME/film-me-uv-cache"`를 실행합니다. 빠진 패키지는 설치용 환경에서 다시 준비하세요.

이제 오프라인 Mac에서 Film Me 저장소 루트로 이동해 실행합니다.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

첫 명령은 잠금 파일에 맞춰 로컬 패키지를 설치합니다. 누락된 패키지가 있으면 설치가 중단됩니다. 두 번째 명령에서 도움말이 보이면 [Workshop CLI](../workshop/README.ko.md)를 부를 수 있습니다. 음성 전사를 쓸 때는 모델 파일 `mlx-community/whisper-large-v3-mlx`도 별도로 준비합니다. Workshop을 실행할 계정의 [Hugging Face Hub 캐시](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache)에 둡니다. `HF_HUB_CACHE`의 기본값은 `$HF_HOME/hub`이며 보통 `~/.cache/huggingface/hub`입니다. 캐시를 옮길 때는 필요한 모델 자료와 내부 링크만 가져오고 인증 정보는 제외하세요. 전사는 오프라인으로 처리합니다.

### 그래픽을 쓸 때만 준비할 것

자막 모양을 고르거나 기존 화면을 합성하는 데에는 준비물이 더 필요하지 않습니다. 감독이 TSX나 HTML로 새 그림을 그리는 작품에만 [렌더 VM](../workshop/renderer/README.ko.md)을 준비합니다.

- 네트워크 장치를 뺀 일회용 VM. 이 기기의 폴더, 소켓, 촬영본을 연결하지 않습니다.
- VM 안의 Node.js 20 이상, 렌더용 브라우저, `prores_ks`가 있는 ffmpeg, 한국어 글꼴
- `workshop/renderer`의 파일과 의존성. Remotion 4.0.550과 React 19.3.1로 고정했습니다.

저장소에 의존성을 설치해 두었더라도 이 기기에서는 그래픽을 그리지 않습니다. 렌더용 브라우저와 VM은 아직 준비하지 않았습니다. HTML 그래픽에 쓰는 HyperFrames는 의존성에 없으므로 사용권과 버전을 확인한 뒤 VM에 따로 둡니다.

## 원본 넣기

촬영 원본을 `input/` 아래에 둡니다. 작품별로 폴더를 나누면 요청할 때 범위를 분명하게 적을 수 있습니다.

```text
input/
└── harbor/
    ├── harbor-01.mov
    ├── harbor-02.mov
    └── harbor-photo.jpg
```

제작 과정에서는 원본을 읽기만 합니다. 별도 백업은 직접 준비하세요.

## 첫 요청 보내기

Orca에서 Film Me 프로젝트를 선택하고 Codex Astra 6.3 xhigh 세션을 엽니다. 새 Run은 이 Coordinator 세션에서만 시작합니다. 폴더와 원하는 연출을 적습니다.

```text
$film-flow input/harbor/로 첫 편을 만들어 줘.
질문한 친구가 화면 밖으로 걸어 나가는 장면을 살려 줘.
내 얼굴만 가리고 현장음을 살려 줘.
```

이 정도면 시작할 수 있습니다. 감독을 정하지 않았고 두 후보를 모두 쓸 수 있다면 첫 응답은 다음과 같습니다.

> 지정한 폴더에서 두 감독이 같은 장면으로 시안을 만듭니다. 요청하신 얼굴 가림과 현장음을 반영하겠습니다. 편집에 필요한 장면과 소리가 제작 모델 제공사에 전달될 수 있습니다. 시안 두 편이 준비되면 보여 드리겠습니다.

이 안내에 답하지 않아도 작업을 시작합니다. 더 정하고 싶은 것이 있을 때만 덧붙이세요.

| 정하고 싶은 것 | 이렇게 덧붙입니다 |
| --- | --- |
| 감독 | “이번에는 Opus가 감독해 줘.” 시안을 두 편 대신 한 편 만듭니다 |
| 모델이 볼 자료 | “`harbor-02.mov`는 빼 줘.” “외부 모델에는 아무것도 보내지 마” |
| 가림 | “빨간 재킷을 입은 사람이 지나갈 때 얼굴을 가려 줘” |
| 필수 효과와 선택 효과 | “이동 경로 그림은 꼭 넣어 줘. 다른 그래픽은 없어도 돼” |
| 길이 | “5분 정도로 만들어 줘.” 말하지 않으면 이야기에 맞춰 정합니다 |

제한은 작업을 배정하기 전에 반영합니다. 그 때문에 할 수 없는 작업이 있으면 해당 제약만 설명합니다. 경로가 모호하거나 읽을 수 없을 때, 꼭 필요한 장면이 없을 때, 폴더에 쓸 수 있는 자료가 없을 때도 묻습니다. 지원하지 않거나 손상된 파일은 빼고 몇 개인지 알려 줍니다.

추가 비용, 공개 게시, 제작 외부로의 전달, 지정 모델 변경은 언제나 사용자가 결정합니다. 이 요청이 완성본이 되기까지의 과정은 [항구 이야기](workflow.ko.md#항구-이야기)에서 볼 수 있습니다.

## 이어 가거나 새로 만들기

```text
$film-flow 항구 영상을 이어서 해 줘.
```

Coordinator가 작품의 원래 버전과 계약으로 남은 작업을 다시 연결합니다. 진행 중인 요청을 두 번 보내지 않습니다.

```text
$film-flow 같은 촬영분으로 새로 만들어 줘.
```

이전 요청이 완료되거나 취소됐다면 새 작품으로 시작합니다. 원본 경로와 연출 메모만 가져옵니다. 이전의 결정, 동결한 편집, 허락은 원래 Run에 남습니다. [재개 조건](workspace.ko.md#중단된-run-이어-가기)도 참고하세요.

## 재개 전용 · 계약 1.0~1.3

아래 내용은 v1.4.0 이전에 시작한 Run에만 해당합니다. 처음의 owner, 작업공간, Film Flow 버전, 기록된 모드를 유지합니다. 새 작품에는 필요하지 않습니다.

![설치, 격리 확인, 허용 기록, 보호본 재생의 순서](figures/setup.ko.svg)

[도식 크게 보기](figures/setup.ko.svg) · [HTML 원본](figures/setup.ko.html)

### 격리와 재생을 확인하는 시점

아래 두 격리 확인은 Protected에만, 재생 확인은 계약 1.3의 두 모드 모두에 적용합니다.

| 시점 | 무엇을 확인하나요? | 조건을 충족하지 못하면 |
| --- | --- | --- |
| 세션이 작업을 이어 가기 전 | 사용자와 운영자가 실제 파일 권한, 마운트, 통신 정책을 읽습니다. Coordinator를 포함한 각 세션에서 원본, 개인 폴더, 다른 역할의 자료가 차단돼야 합니다. 승인한 모델 연결만 허용하며 같은 감독 세션으로 돌아올 수 있어야 합니다. | 작업을 보류합니다. 사용자 동의나 폴더 구분만으로는 격리를 입증할 수 없습니다. |
| Run 명령을 쓰기 전 | `work/film-flow/RUN_ID/private/boundary.json`에 적은 설정의 식별자와 시각을 유효하게 유지합니다. [작성 예시](workspace.ko.md#만드는-순서)를 참고합니다. 모델은 이 파일을 읽거나 쓰지 않습니다. | 해당 작업을 보류합니다. 기록을 적는 것만으로 격리가 생기지는 않습니다. |
| 세션이 해제된 사본을 처음 열 때 | 배정된 세션이 허락받은 영상과 소리를 실제로 보고 듣습니다. 원래 소리가 없는 자료는 따로 표시합니다. | 필수 화면이나 소리를 재생할 수 없으면 `시청하지 못함`으로 기록하고 그 결과에 의존하는 작업도 멈춥니다. |

역할이나 세션이 바뀌거나 후속 요청을 보낼 때도 [Protected 격리](workspace.ko.md#역할을-더하거나-바꿀-때) 또는 [Personal 허락](workspace.ko.md#personal-작업공간)을 다시 확인합니다. Personal은 먼저 `guard status`, 연결과 원본 버전을 확인하고 필요하면 [철회하거나 중단](../workshop/README.ko.md#personal)합니다. 닫힌 허락을 되살리지 않습니다.

### 본편 편집 전에 확인할 연구 기록

이 계약들에서는 열람 권한이 있는 담당자가 [지정 참고작 10편의 최초 연구](references.ko.md#최초-연구의-범위)를 확인할 때까지 본편 편집을 보류합니다. 기존 `research/references/README.md` 등에서 같은 판을 조사했는지, 빠진 범위가 없는지 봅니다. 이 기록과 카드 61장은 clone에 포함되지 않습니다.

같은 판의 연구가 끝났다면 다시 조사할 필요가 없습니다. 기록을 확인할 수 없거나 조사하지 않은 구간이 있으면 해당 범위부터 확인합니다. 실제 장면에 카드를 쓸지는 감독이 정합니다. 개인 자료를 모델에 통째로 전달하지 않습니다.

### 직접 할 일

다음은 사용자가 자신의 터미널에서 합니다.

1. **Protected** · 역할마다 실제 격리를 확인하고 [실작 허용 기록](workspace.ko.md#실작-허용-기록)을 유지합니다.
2. 원본을 로컬에서 재생해 주인공을 고르고 놓친 사람이나 민감한 말을 표시합니다. Personal은 목록 승인으로 추적한 가린 화면과 지정한 소리를 허용할 수 있습니다. 전체 시청 기록을 대신하지 않으며 명시한 보류는 유지됩니다.
3. **Protected** · packet마다 실제 세션과 격리를 확인하고 자료를 허락합니다. **Personal** · 터미널에서 역할, 모델, 구간을 검토합니다. 범위를 바꾸면 새 slot을 별도로 승인합니다.
4. 다른 세션에 넘길 노트와 이야기를 끝까지 읽고 등록합니다.
5. 그래픽을 쓰면 감독에게 줄 재료를 고르고, 묶음을 VM으로 옮겨 그린 뒤 결과를 보고 받아들입니다. 촬영 위치에서 지명 후보를 찾으려면 Run의 `private/`에 `gazetteer.tsv`를 둡니다.
6. Pilot, 전체 시사본 `preview.mp4`, `master.mp4`를 보고 세 번 승인합니다. 시사본과 Master는 처음부터 끝까지 봅니다.

명령은 [등록과 첫 확인](../workshop/README.ko.md#등록과-첫-확인)과 [멈췄을 때](../workshop/README.ko.md#멈췄을-때)에 있습니다. 출력에 실패했다면 [재시도 규칙](delivery.ko.md#출력-기록과-재시도)을 확인하세요.
