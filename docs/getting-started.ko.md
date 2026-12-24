# 시작하기

[English](getting-started.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

새 Mac에서 Film Me v1.3.0을 준비하고 [첫 요청](#첫-요청-보내기)을 보내는 방법을 안내합니다. 한 작품의 작업과 기록을 **Run**이라고 부릅니다. 제작 조건(Brief)은 Run을 만들기 전에도 상의할 수 있습니다.

아래 그림은 Protected 기준입니다.

![설치, 격리 확인, 허용 기록, 보호본 재생의 순서](figures/setup.ko.svg)

[도식 크게 보기](figures/setup.ko.svg) · [HTML 원본](figures/setup.ko.html)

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
| 직접 선택한 `film-flow` 스킬 v1.3.0 | 역할, 단계, 승인 |
| Film Me를 프로젝트로 열 수 있는 Orca | 모델 세션 실행. `orca-cli`와 `orchestration` 스킬도 필요 |
| 선택한 역할에 필요한 모델 | [모델 조회표](models.ko.md#모델-조회표)에서 확인 |
| 모델 세션이 원본과 `private/`에 닿지 못하게 막는 실행 환경 | Protected로 제작할 때 |

**본편 편집 전 필수 사항**도 미리 준비하세요. 열람 권한이 있는 사람이 [참고작 10편의 같은 판을 연구한 기록](#본편-편집-전에-확인할-연구-기록)을 확인해야 합니다. 그중 어떤 카드를 장면에 쓸지는 감독이 정합니다.

### 필요할 때만 준비할 것

| 하려는 일 | 준비할 것 |
| --- | --- |
| 말소리를 글로 옮기기 | 로컬 MLX Whisper large v3 모델 |
| 촬영 위치에서 지명 후보 찾기 | 직접 준비해 Run의 `private/`에 두는 지명 표 `gazetteer.tsv` |
| TSX나 HTML로 새 그림 그리기 | [렌더 VM](#그래픽을-쓸-때만-준비할-것) |
| 개인 취향과 참고 카드 활용하기 | `style/DIRECTION.md`, `style/REFERENCE_PLAYBOOK.md`, `research/` |
| 직접 모은 편집 재료 쓰기 | `workshop/materials/` |
| 외부 스킬의 원문 읽기 | 해당 폴더의 사용 조건과 버전을 확인. [프로젝트 가이드](skills.ko.md#clone-범위)를 참고할 때는 생략 가능 |

`style/`에서 공개하는 자료는 순간 노트 양식입니다. [v1.2.0 태그](https://github.com/soom-kang/film-me/tree/v1.2.0/style)에는 `MOMENT.md`가 들어 있고, 이 문서에서는 한글과 영어로 볼 수 있습니다. 나머지 개인 자료가 없어도 제작 키트를 쓰거나 새 그림을 그릴 수 있습니다.

## 준비하는 순서

도구를 준비하고 Film Flow를 선택한 뒤 Python 환경을 만듭니다. 원본을 열기 전에 제작 조건과 권한, 모드를 합의합니다. [Protected](#격리와-재생을-확인하는-시점)는 Run을 만들기 전에 격리를 확인해야 합니다. [Personal](../workshop/README.ko.md#personal)은 신뢰하는 기기에서 본인 촬영분을 다룰 때만 직접 선택합니다.

## Film Flow 연결하기

1. [Film Flow v1.3.0](https://github.com/soom-kang/film-flow/releases/tag/v1.3.0)을 프로젝트 또는 전역에 설치합니다. 기존 Run의 스킬은 별도 보관합니다. Orca에서 실제 불러온 경로, `metadata.version` 값 `1.3.0`, 제목 `Film Flow v7`을 확인합니다. [Workshop 계약](../workshop/README.ko.md#보호-계약)은 `1.3`, 엔진은 `5`입니다.
2. Orca의 현재 채팅과 Film Me 프로젝트, Coordinator의 실제 설정 `gpt-6.3-astra xhigh`를 확인합니다. 값이 비었을 때만 Python 준비 뒤 권한 있는 호스트에서 `.venv/bin/python -m workshop session`으로 [현재 턴](../workshop/README.ko.md#세션-확인)을 대조합니다. 값이 충돌하거나 확인되지 않으면 중단합니다.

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

Orca에서 Film Me 프로젝트를 선택하고 Codex Astra 6.3 xhigh 세션을 엽니다. 새 Run은 이 Coordinator 세션에서만 시작합니다. 아래처럼 자료 범위와 원하는 느낌을 함께 적습니다.

```text
$film-flow
이번 새 Run에는 Film Flow v1.3.0을 써 줘.

input/harbor/의 영상과 사진으로 친구들과 보낸 하루를 만들어 줘.
항구에서 질문한 친구가 화면 밖으로 걸어 나가는 장면을 살려 줘.
감독은 아직 정하지 않았어. 같은 사건의 Pilot 두 편을 비교하고 싶어.
주인공은 내가 로컬에서 직접 고를게. 나머지 사람은 모두 가려 줘.
그래픽은 선택이야. 감독이 정해진 뒤 장면에 꼭 필요할 때만 써 줘.
외부 모델에 자료를 보내거나 비용이 생기면 먼저 물어봐 줘.
```

촬영분을 열기 전에 Coordinator와 제작 범위, 허용할 모델과 매체, 얼굴과 음성의 공개 범위, 납품 조건, 비용을 정합니다. 러닝타임을 정하지 않았다면 그대로 말해도 됩니다. 꼭 필요한 효과와 있으면 좋은 효과도 구분하세요. 필수 효과를 만들 수 없으면 사용자에게 묻고, 선택 효과는 감독이 바꾸거나 뺄 수 있습니다. 이 요청이 완성본이 되기까지의 과정은 [항구 이야기](workflow.ko.md#항구-이야기)에서 볼 수 있습니다.

기본은 **Protected**입니다. 강제 격리가 필요하면 이 모드만 씁니다. 새 Run에서 Personal을 선택하면 같은 계정의 다른 프로세스가 원본과 다른 세션의 파일에 닿을 수 있습니다. 목적지별 통신 격리나 완전한 블라인드를 보장할 수 없습니다. 자동 가림은 얼굴을 놓칠 수 있고 민감한 소리를 가려내지 못합니다. 이미 본 사본은 회수를 보장할 수 없습니다.

Personal을 원하면 “이번 새 Run은 Personal로 해 줘. 두 후보에게 같은 사건의 가린 화면과 허용한 소리만 줘.”를 덧붙입니다. 요청만으로 전송을 허락하지 않습니다. 자신의 터미널에서 [시작, 등록, 목록 승인](../workshop/README.ko.md#personal)을 합니다. Coordinator가 실제 수신자를 확인하고 연결해 전달합니다. 두 모드 모두 작품 승인은 세 번입니다.

## 격리와 재생을 확인하는 시점

아래 두 격리 확인은 Protected에만, 재생 확인은 두 모드 모두에 적용합니다.

| 시점 | 무엇을 확인하나요? | 조건을 충족하지 못하면 |
| --- | --- | --- |
| Run을 만들기 전 | 사용자와 운영자가 실제 파일 권한, 마운트, 통신 정책을 읽습니다. Coordinator를 포함한 각 세션에서 원본, 개인 폴더, 다른 역할의 자료가 차단돼야 합니다. 승인한 모델 연결만 허용하며 같은 감독 세션으로 돌아올 수 있어야 합니다. | Run을 만들지 않습니다. 사용자 동의나 폴더 구분만으로는 격리를 입증할 수 없습니다. |
| Run 생성 뒤 첫 Run 작업 전 | 사용자가 `work/film-flow/RUN_ID/private/boundary.json`에 확인한 설정의 식별자와 시각을 직접 적습니다. [작성 예시](workspace.ko.md#만드는-순서)의 `jeju`는 실제 Run ID로 바꿉니다. 모델은 이 파일을 읽거나 쓰지 않습니다. | 원본 등록을 보류합니다. 기록을 적는 것만으로 격리가 생기지는 않습니다. |
| Discover에서 첫 보호본을 볼 때 | 배정된 세션이 허락받은 영상과 소리를 실제로 보고 듣습니다. 원래 소리가 없는 자료는 따로 표시합니다. | 필수 화면이나 소리를 재생할 수 없으면 `시청하지 못함`으로 기록하고 그 결과에 의존하는 작업도 멈춥니다. |

현재 Orca에서 이 격리와 재생이 가능한지는 확인하지 못했습니다. 확인용 Run이나 별도 시험 Task는 만들지 않습니다. 역할이나 세션이 바뀌거나 후속 요청을 보낼 때도 [Protected 격리](workspace.ko.md#역할을-더하거나-바꿀-때) 또는 [Personal 허락](workspace.ko.md#personal-작업공간)을 다시 확인합니다.

## 본편 편집 전에 확인할 연구 기록

[지정 참고작 10편의 최초 연구](references.ko.md#최초-연구의-범위)는 개발 환경에서 마쳤습니다. 새 Mac에서는 열람 권한이 있는 담당자가 기존 `research/references/README.md` 등에서 같은 판을 조사했는지, 빠진 범위가 없는지 확인합니다. 이 기록과 카드 61장은 clone에 포함되지 않습니다.

같은 판의 연구가 끝났다면 다시 조사할 필요가 없습니다. 기록을 확인할 수 없거나 조사하지 않은 구간이 있으면 본편 편집(Edit)을 보류하고 해당 범위부터 확인합니다. 실제 장면에 카드를 쓸지는 감독이 정합니다. 개인 자료를 모델에 통째로 전달하지 않습니다.

## 직접 할 일

제작은 AI가 진행하지만 다음은 사용자가 자신의 터미널에서 합니다.

1. **Protected** · 역할마다 실제 격리를 확인하고 [실작 허용 기록](workspace.ko.md#실작-허용-기록)을 적습니다. 이 기록이 없으면 첫 명령부터 멈춥니다.
2. 원본을 로컬에서 재생해 주인공을 고르고 놓친 사람이나 민감한 말을 표시합니다. Personal은 목록 승인으로 추적한 가린 화면과 지정한 소리를 허용할 수 있습니다. 전체 시청 기록을 대신하지 않으며 명시한 보류는 유지됩니다.
3. **Protected** · packet마다 실제 세션과 격리를 확인하고 자료를 허락합니다. **Personal** · 터미널에서 역할, 모델, 구간을 검토합니다. 범위를 바꾸면 새 slot을 별도로 승인합니다.
4. 다른 세션에 넘길 노트와 이야기를 끝까지 읽고 등록합니다.
5. 그래픽을 쓰면 감독에게 줄 재료를 고르고, 묶음을 VM으로 옮겨 그린 뒤 결과를 보고 받아들입니다.
6. Pilot, 전체 시사본 `preview.mp4`, `master.mp4`를 보고 세 번 승인합니다. 시사본과 Master는 처음부터 끝까지 봅니다.

명령은 [등록과 첫 확인](../workshop/README.ko.md#등록과-첫-확인)부터 차례로 나옵니다. 직접 검토하는 구간이 길면 그만큼 시간이 필요합니다.

## 작업이 멈췄을 때

처음 Run을 시작한 소유자가 같은 Film Flow 버전과 같은 작업공간에서 재개합니다. 요청에는 `RUN_ID`를 실제 번호로 바꿔 적습니다. [재개 조건](workspace.ko.md)도 확인하세요.

```text
$film-flow

기존 RUN_ID 작업을 이어 줘.
run.json에서 마지막 상태와 중단 원인을 먼저 확인해 줘.
```

Workshop의 오류 문구는 [멈췄을 때](../workshop/README.ko.md#멈췄을-때)에서 뜻과 다음 할 일을 찾습니다. 모드는 바꾸지 않습니다. Personal은 먼저 `guard status`, 연결과 원본 버전을 확인하고 필요하면 [철회하거나 중단](../workshop/README.ko.md#personal)합니다. 닫힌 허락을 되살리지 않습니다. 출력에 실패했다면 [승인과 납품](delivery.ko.md)의 재시도 규칙을 확인하세요. 전체 과정은 [제작 흐름](workflow.ko.md)에 있습니다.
