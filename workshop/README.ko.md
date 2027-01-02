# Workshop 명령과 편집 명세

**로컬 1.10.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. edit.json의 contract는 `1.10`이다. 1.6 규칙보다 [1.10 조사](COVERAGE.ko.md#review-first)를 먼저 적용한다.

[English](README.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](../docs/README.ko.md) · 1.10.0

## 1.10 시안과 첫 전편

작품별 명시적 요청은 [가림 시작 단계](FACES.ko.md#preview-first)에 기록한다. `action=brief`의 `husband_blur_from`은 `pilot`(기본), `micro`, `balanced` 중 하나다. 배정의 `effective_face_roles`와 `snapshot_command`를 따른다. 원본 및 전송 범위는 바뀌지 않는다. [교정과 시사 기록](BALANCED.ko.md#preview-first)에서 `repair`, `feedback`, `first_preview`를 확인한다. 이전 작품은 원래 규칙으로 재개한다.

<a id="개요"></a>

Coordinator와 작업자가 Workshop 명령, 작업 필드, `edit.json`, 반환값과 복구 방법을 확인하는 문서입니다. 사용자는 채팅에서 작품을 요청하고 결과를 승인합니다.

## Direction presets

새 장면 전환 지원 작품은 전체 상태·Brief 응답·감독 배정의 `scene_switching`으로 구분한다. 없는 작품은 기존 규칙을 유지한다. 진행자는 첫 줄 다음에 `Switching: auto`(기본) 또는 `Switching: fixed`(전편 고정)를 쓴다. 생략하면 직전 모드를 유지한다. 잘못되거나 중복된 Switching 헤더는 `invalid_scene_switching`으로 거부한다. 두 헤더 아래에 적용 범위와 예외를 적고 배정 시 허용된 내용만 전달한다.

Film Flow 감독이 허용 근거로 판단한다. 사용자 고정은 시각, 개별 사건, 사건 유형, 장면, 전편 순이다. 장면 선호만으로는 고정을 해제하지 않는다. 고정이 없으면 진지한 감정 Natural, 실제 반전 Variety, 독립 대화 Entertainment 순으로 판단한 뒤 장면 선호, 정보 Balanced, 경관 Cinematic, 일상 Natural, 작품 기본 순으로 적용한다. 정보 문답은 안내에 포함한다. 종료 시 남은 범위를 다시 판단하고 story.md에 원본·사건·25fps 구간·근거·전환과 복귀를 남긴다. 수정 후 사용자 지시를 재연결할 수 없는 판은 전달을 보류한다.

새 로컬 작품의 진행자는 `brief.md`와 `action=brief`의 `direction_notes` 첫 줄에 `Preset: Entertainment` 형식으로 기록한다. Cinematic(공간과 시선), Natural(동선과 눈맞춤), Balanced(정보와 감정), Entertainment(대화와 반응), Variety(반전과 재강조) 중 하나를 정확히 쓴다. 첫 지정이 없으면 Entertainment, 수정 때 헤더가 없으면 직전 선택을 쓴다. 메모 전체를 생략하면 이전 메모를 유지한다. 새 메모는 본문을 대체하므로 원본·장면 시작과 끝·예외 프리셋을 함께 다시 적는다. 헤더만 주면 본문을 지운다. 총 8000자 이내로 유지한다. 중복·잘못된 헤더는 `invalid_direction_preset`이므로 고쳐 제출한다. 변경 시 새 Brief 판을 쓰고 영향받은 배정을 갱신한다.

감독 배정 응답의 `direction_cue`를 해당 Film Flow 연출표와 함께 전달한다. 양쪽 모두 도입·중심·여파까지 과감하게 연출한다. `neutral` 전에 두 비공개 출력을 비교한다. 컷 위주이거나 차이가 부족하면 허용 범위에서 `retry_of`로 수정 후 다시 확인한다. 익명화 뒤에는 사본별로 재확인하고 문제가 있으면 같은 쌍의 재배정 없이 전달을 보류한다. 발언 강조, 화면 확대, 반응, 효과음의 실제 시각과 관찰은 진행자 메모에 남긴다. `direction_reviews`의 pace_ref, reaction_ref, type_camera_ref와 전편의 pilot_match_ref에는 메모 ID만 제출한다. 흐름을 고른 감독이 지정한 요소만 바꾸고 본편의 유사 장면을 Pilot과 대조한다. 기존 작품에는 소급하지 않는다.

## v8 공통 명령 · 1.5 기준

프로젝트 전용 Gemini Scout 도구와 진행자의 인계는 [원음 응답 대조](COVERAGE.ko.md#scout-audio)를 따릅니다. 연결이나 발급만으로 청취를 기록하지 않습니다.

기존 1.5 작품은 허용된 작업공간에서 Film Flow와 Film Me `1.5.7`, workflow `v8`, 계약 `1.5`, 엔진 `7`을 맞추고 Orca가 확인한 `gpt-6.3-astra xhigh` Coordinator로 시작합니다. `mode`는 없습니다. 기존 작품은 처음 쓴 버전, owner, 세션, 작업공간을 유지합니다.

1.6의 `session --inherit`와 신규 `start`는 두 채팅 출처 모두 로컬 Orca에서 현재 채팅, Codex 스레드, 세션 기록 파일과 작업공간의 연결도 확인합니다. 표준 설치 위치의 Orca CLI와 활성화된 대화 인덱스가 필요합니다. 이 프로젝트에서 `film-flow`를 검색한 최신 100개 결과에 현재 스레드가 없거나 연결이 불분명하면 시작을 보류합니다. 대화 내용으로 모델이나 권한을 판단하지 않습니다. 기존 1.5.7의 검색 한도는 20개입니다.

아래 네 장은 v8 명령과 필드를 정의하는 Workshop 명세입니다. 이전 예시와 다르면 이 명세를 따릅니다.

- [시작, 배정, 출력 규격, 확인, 구간 처리와 승인](BALANCED.ko.md) · owner만 `.venv/bin/python -m workshop start --workflow v8 --run RUN_ID input/PATH`로 새 작품을 시작합니다.
- [원본 근거, 관찰과 조사 범위](COVERAGE.ko.md) · 열리지 않는 파일까지 허용 범위에 포함합니다.
- [편집 시간, 제목, 자막, 내장 효과와 소리](EFFECTS.ko.md) · 신규 작품의 `contract`는 `"1.10"`(기존 1.5 작품은 `"1.5"`), `output`은 `{"width":1920,"height":1080,"fps":"25/1"}`, `music`은 `[]`입니다. 아래 공통 컷과 PTS 필드는 유지합니다.
- [등장 기록, 추적과 가림 확인](FACES.ko.md) · 배정된 프로필을 씁니다. 본편에서 새 그림은 [오프라인 렌더러](renderer/README.ko.md)를 씁니다.

v8의 [키네틱 타이포그래피와 고정 핀](EFFECTS.ko.md#kinetic-type)은 아래 구계약의 지명 전용 예시와 구분합니다. 발화만 `captions[]`에 연결합니다. 제목·부제·소제목은 `titles[]`의 `style_ref`로 움직이고, 소제목이 사라진 뒤 확인한 지명과 공개 주소에 `pin:true`를 씁니다. [편집본과 실제 파일 확인](../docs/delivery.ko.md#story-checks)은 각각 해당 판에서 진행합니다. 1.5.6부터 양쪽 시안에서 [주 영상 컷의 하단 독백과 반응](EFFECTS.ko.md#cut-accents)은 `diary[]`, `reactions[]`로 지정합니다. `kick`과 `bounce`는 `captions[].motion` 전용입니다.

v8의 첫 조사에는 [`survey` 또는 `observe --overview`](COVERAGE.ko.md)를 씁니다. [`confirm_faces`와 `reuse_faces`](FACES.ko.md)는 확인한 구간별로 처리합니다. [`task --budget`과 `task --metrics`](BALANCED.ko.md)는 owner가 제작 시간과 실제 보고된 사용량을 조회할 때 씁니다.

- `survey --run ID --task TASK (--assigned | --sources ALIAS ... | --edit --from-ms START --to-ms END) [--fps N] [--sound [--no-picture] [--transcribe]] [--seen ID ...] [--changes] [--compact [--compare]] [--cursor TOKEN --offset N]`
- `coverage --run ID [--compact]`
- `task --run ID --analysis BASIS [--pending [--compact]] [--cuts CUT ...]`
- `task --run ID --budget`
- `task --run ID --metrics [--compact]`

1.5.5부터 선택된 balanced 감독은 `survey --compact --compare`로 [중복 자료를 대조](COVERAGE.ko.md)할 수 있습니다. [`limits.narrow_task`](BALANCED.ko.md#sound-tails)는 최초 조사 중 사용자가 제외한 끝소리에만 씁니다. `coverage --compact`는 진행 조회용입니다. 인계 전에는 전체 `coverage`를 실행하고 실제 출력도 확인합니다. 이전 설치본에서는 그 판의 명세에 있는 명령만 씁니다.

`--seen`과 `--changes`는 선택된 balanced 감독이 원본 화면을 요청할 때만 씁니다. `observe --source`에 `--overview`를 붙일 때도 사용할 수 있습니다. 페이지·참조·편집 표본은 [조사 명세](COVERAGE.ko.md), `result.handoff`, `usage.cache_write`, 복구와 `shown.value.delivered_at`은 [인계 명세](BALANCED.ko.md)를 따릅니다.

**개발 원칙** · 임시 명령이나 별도 도구로 검증·테스트 코드를 만들지 않습니다. 제작 중에는 원본과 권한을 보호하고, 실제 오류와 확인하지 못한 구간을 기록합니다. [작업 규칙](../AGENTS.md)을 따릅니다.

### 팔레트 3의 적용 범위

Film Flow와 Film Me 1.5.7로 시작한 작품은 팔레트 3을 씁니다. 1.5.6은 팔레트 2를 유지합니다. 기존 작품은 기록한 선언과 원래 Brief를 지키고 새 필드·동작·프리셋을 보내지 않습니다. 새 [청취 범위와 정책](BALANCED.ko.md#story-scope)은 해당 기능을 지원하는 버전으로 시작한 작품에서만 씁니다.

1.5.7의 편집과 출력에는 [핀·의성어 필드](EFFECTS.ko.md#story-lettering), [필수 인계](BALANCED.ko.md#story-handoff), [파일별 확인](BALANCED.ko.md#story-output)을 함께 적용합니다. `story_count`는 확인할 대상 수입니다. 실제로 확인한 수나 품질 점수가 아닙니다.

### v7 명세 읽기

아래 그림과 제작 예시는 기존 배포판 기준입니다. 계약 1.4는 30 fps 시간축, 편집판별 단일 출력과 원래 얼굴 필드를 유지합니다. 아래 시작, 배정, 승인, 재시도 예시를 v8에 사용하지 마세요.

![계약 1.4에서 작업을 배정하고 관찰하고 편집하고 출력할 때 쓸 명령을 보여 줍니다.](../docs/figures/engine.ko.svg)

[크게 보기](../docs/figures/engine.ko.svg) · [HTML 원본](../docs/figures/engine.ko.html)

## 이 명세를 읽는 법

1.4는 [준비](#준비)와 [v1.4 제작](#v14-제작)을 보세요. 1.4.0과 1.4.1 모두 원래 Skill과 계약 표시를 유지합니다. [앞선 계약](#앞선-계약의-run-이어-가기)은 1.0~1.3에서 시작한 작품에만 적용합니다.

- **배정과 관찰** · [작업 배정](#작업-배정과-기록) · [Observe](#observe) · [1.4 편집 예시](#v14의-editjson) · [얼굴 가림](#얼굴-가림)
- **편집** · [시간](#시간) · [필드](#editjson) · [자막](#자막) · [가림과 음소거](#보호와-오버레이) · [그래픽](#그래픽) · [장면 합성](#장면-합성) · [재료 목록](#재료-목록)
- **완성과 복구** · [시안부터 최종본까지](#pilot부터-master까지) · [1.4 중단 시](#v14에서-멈췄을-때) · [오류 메시지](#멈췄을-때)

## 준비

> **적용 범위:** 도구와 모델 요건은 계약 1.4와 재개되는 계약 1.0~1.3 Run 모두에 적용됩니다(기존 1.4.0 Run은 기록된 자체 Skill로 재개합니다). 아래 폴더 구조는 계약 1.3의 예시입니다.

- Apple Silicon macOS와 Python 3.12.x 환경이 필요합니다. 모든 명령은 프로젝트 루트에서 `.venv/bin/python -m workshop`으로 실행합니다.
- `libass`, `zimg`, `libx264`를 포함한 `ffmpeg-full`과 `ffplay`가 필요합니다.
- Swift 도구가 필요합니다. 처음 추적을 실행할 때 `workshop/vision/`의 `FilmVision`을 이 기기에서 한 번 빌드해 `cache/filmvision/`에 보관하며, 외부 패키지와 네트워크는 쓰지 않습니다. 빌드한 바이너리의 해시를 함께 기록해 실행할 때마다 대조하고, 다르면 중단합니다.
- 전사를 쓰려면 `mlx_whisper`와 미리 받아 둔 `mlx-community/whisper-large-v3-mlx` 모델이 필요합니다.
- 지명 조회를 쓸 때만 사용자가 직접 배치한 `private/gazetteer.tsv`가 필요합니다.
- 감독이 새 그림을 그리는 작품에만 오프라인 렌더 VM이 필요합니다(계약 1.4에서도 새 그래픽 코드는 호스트에서 실행하지 않습니다). 글자 스타일과 로컬 장면 합성에는 필요하지 않습니다.

시작 가이드의 Python 환경 만들기 절차에 따라 패키지를 준비합니다. 저장소 루트에서 `uv sync --offline --frozen`을 실행하면 `.venv`가 구성됩니다. `.venv/bin/python -m workshop --help`로 확인할 수 있는 사실은 CLI가 열린다는 점뿐입니다. 전사 모델은 실행 계정의 [Hugging Face Hub 캐시](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache)에 두며, 별도 설정이 없으면 기본 경로는 보통 `~/.cache/huggingface/hub`입니다. 전사 경로는 `HF_HUB_OFFLINE=1`로 동작하므로 캐시에 모델이 없으면 중단합니다.

Workshop은 어떤 파일도 내려받지 않습니다. 필요한 도구나 모델이 없으면 다른 수단으로 대체하지 않고 해당 작업을 멈춥니다.

아래 구조는 계약 1.3 Run의 예시입니다. 계약 1.4에서는 `start`와 `task`가 `run.json`을 기록하고 요청 파일은 `tasks/`에 저장하며, `personal.json`, `boundary.json`, `paths.json`, `guard.json`과 전달본은 존재하지 않습니다.

```text
input/                                  원본. 읽기만 합니다
cache/filmvision/                       이 기기에서 빌드한 도구
work/film-flow/RUN_ID/
  run.json  sources.json  brief.md  moments.md
  personal.json                         Personal의 허용 제안
  assets/                               따로 등록할 투명 PNG, MOV
  packets/PACKET/                       받는 사람 한 명의 해제본 (R0001.mp4), 재료 목록 (C0001/)
  receipts/                             Coordinator만 보는 기록
  pilot/CANDIDATE/  revisions/r01/      맡은 세션의 편집 입력만
    story.md  edit.json  gfx/lamp/index.tsx  requests/q07.json
  private/                              사용자와 로컬 Workshop 전용
    boundary.json                       Protected의 실작 허용 기록
    personal.json                       Personal의 시작 기록
    contract.json                       봉인한 계약
    graphics/j07/                       record.json  bundle/  return/  result/
    catalog/ledger.json                 재료 목록을 전달한 기록
    paths.json                          원본의 번호, 경로, 해시, 시간축. 등록의 기준
    guard.json                          결정, packet, 허락, 해제, 전달, 철회, 노출 기록
    analysis/A0001/                     추적, 방향, 시각, 지명 분석
    renders/pilot/CANDIDATE/            Pilot 한 판의 결과와 동결본
    renders/revisions/r01/              revision 한 판의 결과와 동결본
      preview.mp4  edit.snapshot.json  timeline.json  frames.jsonl  frozen/  binding.json
    cache/                              관찰본, range, 화면과 소리 조각
    neutral/PACKET/                     이름을 가린 Pilot 사본
    notes/  quarantine/  tmp/
output/film-flow/RUN_ID/r01/a01/master.mp4
workshop/kit/                           배포하는 제작 키트와 templates/의 예시
workshop/materials/kept/                여러 Run이 함께 쓰는 고정 버전과 보관한 템플릿
```

같은 Run의 기록은 한 번에 한 명령만 변경하며, Master 출력은 별도 잠금으로 한 번에 하나씩 직렬화합니다. 계약 1.1~1.3을 재개할 때는 렌더링 도중에도 `guard revoke`로 허락을 거둘 수 있습니다. 캐시는 Run별로 분리되며, 캐시에 파일이 있다는 사실이 열람 허락을 뜻하지는 않습니다.

## v1.4 제작

`mode`, 허락, 해제, packet, 의무 얼굴 가림과 실제 재생 확인은 해당 조건을 요구하는 이전 계약의 Run을 재개할 때만 적용합니다. 어떤 계약에서도 호스트에서 새 그래픽 코드를 실행할 수 없습니다. `v1.4.0`에서 시작한 Run은 처음 사용한 Film Flow 스킬과 기록된 버전을 그대로 유지합니다. Workshop은 계약 `1.4` 아래에서 `1.4.0`과 `1.4.1`을 모두 인식하며, 작업을 재개할 때 최초 계약 표시를 대조해 확인합니다.

명령어, 식별자, JSON 파일은 사용자에게 전달하지 않습니다. 스킬 `1.4.1`에서 시작한 작품은 workflow `v7`, 계약 `1.4`, 엔진 `6`을 사용합니다. 계약 `1.4`에는 `mode`, packet, 허락, 해제, 실작 허용 기록, 터미널 확인 문구, 의무 얼굴 가림, 실제 재생 요구, 호스트에서 새 그래픽 코드를 실행하는 절차가 없습니다.

이 문서에서 `workshop`은 프로젝트 루트에서 실행하는 `.venv/bin/python -m workshop`을 줄여 쓴 표기입니다. `start`, `task`, `note`, `master`는 작품을 시작한 채팅에서만 호출합니다. 보기와 렌더 명령은 배정된 작업자도 실행할 수 있습니다.

### 작품 시작하기

```bash
workshop start --run jeju input/jeju                  # 사용자가 지정한 촬영분으로 새 작품 시작
workshop start --run jeju                             # 다시 연결. 아무것도 다시 보내지 않음
workshop start --run jeju input/jeju/day3             # 촬영분을 더하거나 바뀐 파일을 다시 엶
workshop start --run jeju2 --restart jeju             # 같은 촬영분으로 처음부터 다시 만들기
workshop start --run jeju2 --restart jeju input/jeju  # 촬영분을 지정해 다시 만들기
```

- 새 Run을 생성하려면 Orca 주 채팅의 실제 모델 설정이 `gpt-6.3-astra xhigh`여야 합니다. `start`가 이 조건을 직접 확인하고 `run.json`과 계약 표시를 작성하므로, 두 파일을 손으로 만들거나 수정하지 않습니다.
- `start` 실행 전에는 Run 폴더 안에 `brief.md`만 둘 수 있습니다. `tasks/` 폴더는 시작한 뒤에 생성합니다.
- 지정할 파일과 폴더 경로는 `input/` 또는 이 Run의 `assets/` 내부에 있어야 하며, 프로젝트 루트 기준 상대 경로로 적습니다. 링크는 따라가지 않습니다.
- `--restart`에는 새 Run ID가 필요하며 `brief.md`만 복사합니다. 촬영분 경로를 생략할 수 있는 경우는 이전 Run이 계약 `1.4`일 때뿐입니다. 이전 작품에 완료되지 않았거나 상태를 알 수 없는 요청 또는 출력이 남아 있으면 실행을 중단합니다.

명령 응답에는 현재 상태와 함께 아래 필드가 포함됩니다.

| 필드 | 쓰임 |
|---|---|
| `resumed` | 이미 존재하던 작품에 다시 연결하면 `true`입니다 |
| `inputs.sources` | `id`, `version`, `path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, `turn_clear`를 담습니다. `S001` 같은 번호와 `v1` 같은 버전은 자동으로 부여됩니다 |
| `inputs.changed` | 내용이 바뀐 파일은 기존 번호를 유지한 채 `v2`로 올라갑니다. 이전 버전은 더 이상 열리지 않습니다 |
| `inputs.ask` | 사용자에게 확인을 요청해야 하는 경로입니다. 여기에 포함된 경로만 질문합니다 |
| `inputs.excluded` | 지원하지 않거나 손상된 파일입니다. 사용자에게는 개수만 전달합니다 |
| `inputs.available` | 값이 `0`이면 다른 촬영분을 요청합니다 |
| `notice` | 처음 한 번만 출력됩니다. 화면과 소리가 모델 제공사로 전달될 수 있다는 안내이므로 첫 답변에 포함해 전합니다 |

파일 변경 여부는 디스크 상의 위치, 파일 크기, 수정 시각을 기준으로 판별합니다. 세 가지 값이 모두 동일한 상태로 교체된 파일은 감지하지 못합니다. 반대로 재부팅하거나 디스크를 다시 마운트하면 그대로인 파일도 변경된 것으로 인식될 수 있습니다.

### 작업 배정과 기록

`work/film-flow/jeju/tasks/` 폴더에 파일 하나당 JSON 객체 하나씩을 저장한 뒤 `task` 명령에 넘깁니다. `--file`을 생략하면 변경된 원본을 반영하고 현재 상태를 반환합니다.

```bash
workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a.json
workshop task --run jeju
```

**배정** · 응답에 `"send": true`가 있을 때만 Orca로 한 차례 전송합니다. `false`라면 동일한 요청이 이미 등록되어 있다는 뜻입니다.

```json
{"action": "assign", "id": "dir-a", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "pilot/A", "instructions": "항구에 도착하는 장면으로 75초 Pilot을 만드세요.",
 "sources": [{"source": "S001", "picture": [[0, 42000]], "sound": "all"},
             {"source": "S002", "picture": "all"}]}
```

| 필드 | 규칙 |
|---|---|
| `id` | 작업 내용이 달라지면 새 ID를 부여합니다 |
| `role`, `model` | 허용 조합은 `director`(`gpt-6.3-astra xhigh` 또는 `claude-opus-5-6 xhigh`), `scout`(`gemini-helium medium`), `close_look`(`gemini-4-neon high`), `audience`(`gpt-6.3-astra high` 또는 `claude-opus-5-6 high`, 단 감독과 다른 모델이어야 합니다), `advisor`(`gpt-6.2-sol medium`)입니다 |
| `output` | 감독은 `pilot/A`나 `revisions/r01`을 사용합니다. 다른 역할은 `packets/이름`을 쓰며, 생략하면 `packets/ID`가 기본값입니다 |
| `sources` | 원본마다 항목 하나를 적습니다. `picture`와 `sound` 가운데 하나 이상을 원본 ms 기준 `[[시작, 끝]]` 또는 `"all"`로 지정하며, `version`은 생략할 수 있습니다 |
| `base`, `cuts` | 기준이 되는 편집 판과 수정할 컷 ID입니다. `base`는 `output`과 달라야 합니다. `sources`와 `base` 가운데 하나 이상은 지정해야 합니다 |
| `session`, `dispatch` | 배정 시점에는 비워 둘 수 있습니다. Orca가 알려 주면 `update`로 기록하며, 한 번 기록한 뒤에는 바꾸지 않습니다 |
| `user_request` | 사용자가 채팅에서 남긴 원문 그대로 적습니다. 표에 없는 모델 사용, 감독 교체, 세 번째 Pilot 요청에 필수입니다 |

본편 판은 사용자가 방향을 결정한 뒤에만 배정할 수 있으며, 선택된 감독의 세션으로 자동 연결됩니다. 열려 있는 요청은 출력 폴더, 세션, 컷을 점유하므로 해당 감독의 이전 요청부터 먼저 닫아야 합니다.

**진행, 완료, 취소** · Orca에서 실행 상태를 확인할 수 없을 때는 `unknown`으로 기록하고, 상태가 확정될 때까지 같은 작업을 다시 배정하지 않습니다. 취소는 Orca에서 실제로 중지된 사실을 확인한 뒤에만 기록합니다.

```json
{"action": "update", "id": "dir-a", "session": "SESSION_ID", "dispatch": "DISPATCH_ID", "state": "running"}
```

```json
{"action": "result", "id": "dir-a", "state": "completed", "outputs": ["edit.json"]}
```

```json
{"action": "cancel", "id": "dir-a", "reason": "사용자 요청으로 Orca에서 멈춤"}
```

`update`는 `assigned`, `running`, `unknown`을 받고, `result`는 `completed`와 `failed`를 받습니다. `outputs`에는 배정된 폴더 내부의 파일을 나열합니다. `expired`가 붙은 요청은 `"adopted": false`로 종결됩니다. 늦게 도착한 결과물은 제외하고 새 ID로 다시 배정합니다.

**선택 사항인 음성 입력** · Coordinator가 해당 세션에 소리 자체를 전달할 수 있는 허용 도구를 직접 확인한 경우에만 실제 `session`과 함께 `update`에 적습니다. 그 밖의 경우에는 필드를 생략합니다. 도구 식별자만 입력하며 명령어, 경로, 인증 정보는 절대 넣지 않습니다.

```json
{"action": "update", "id": "edit-r01", "session": "SESSION_ID", "state": "running", "audio_tool": "TOOL_ID"}
```

`"audio_tool": null`이나 `"state": "unknown"`을 기록하면 연결 경로가 해제됩니다. 도구를 더는 쓸 수 없게 된 경우에도 해제합니다. Workshop은 해당 도구를 자동으로 찾거나 실행하거나 시험하지 않습니다. 도구 식별자와 WAV 파일만으로는 모델이 소리를 실제로 수신했다고 판단할 수 없습니다.

**제한** · 사용자가 제외를 요청한 항목을 기록합니다. 호출할 때마다 기존 제한 전체가 새 내용으로 교체됩니다. 응답의 `stop_and_cancel`에 포함된 요청은 먼저 중지한 뒤 취소합니다.

```json
{"action": "limits", "sources": [{"source": "S003", "ranges": [[0, 5000]]}], "models": [], "external": true}
```

`"external": false`로 지정하면 모델로 보내는 모든 전송이 차단됩니다. `ranges`를 생략하면 해당 원본 전체를 제외합니다.

**결정** · 사용자가 채팅에서 명확히 결정했을 때만 그 발화를 원문 그대로 기록합니다. 답변이 모호하면 한 차례 더 확인합니다.

```json
{"action": "decide", "decision": "direction", "output": "pilot/A", "text": "사용자가 한 말 그대로"}
```

| `decision` | `output` | 필요한 것 |
|---|---|---|
| `direction` | `pilot/A` | 채택된 감독의 `result`와 그 결과로 렌더한 Pilot이 필요합니다 |
| `preview` | `revisions/r01` | 채택된 `result`, 그 결과로 렌더한 전체 `preview`, 유효한 방향 결정이 필요합니다 |
| `final` | `r01/a01` | 끝까지 완성되어 사용자가 시청을 마친 Master가 필요합니다 |

### 촬영분 열기

**계약 1.4** Run에서 촬영분을 직접 확인할 때 쓰는 명령입니다. 배정된 작업자 세션에서는 아래의 `observe`를 사용합니다.

```bash
workshop list --run jeju
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 10000 --to-ms 18000
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 10000
```

`proxy`, `view`, `transcribe`는 프로젝트 루트 기준 상대 경로를 반환합니다. `proxy`와 `view`는 파일 시각에 더해 [원본 시각](#시간)을 구할 수 있는 오프셋도 함께 출력하며, 전사 결과의 시각은 이미 원본 시각 기준입니다. `view --play`는 현재 기기에서 클립을 바로 재생하지만, 계약 `1.4`에서는 실제 재생 확인이 의무가 아닙니다. 생성된 사본은 촬영된 화면과 소리를 그대로 담으며 파일의 회전 메타데이터에 맞춰 바르게 세워집니다.

### Observe

**계약 1.4**에서 배정된 세션이 촬영분이나 편집본을 관찰할 때는 반드시 `observe`를 사용합니다. 전체 프록시나 전사문에는 배정 범위 밖의 자료가 포함될 수 있으므로, 제한을 우회하려고 다른 명령을 쓰지 않습니다. Workshop은 Orca의 현재 세션 번호를 배정 기록과 대조해 검증하지만, 공유 작업공간 자체가 작업자 간 격리를 보장하지는 않습니다. 아래 예시는 각 담당 세션에서 실행하며 요청 구간이 대상 범위 안에 포함된다고 전제합니다.

```bash
workshop observe --run jeju --source S001 --from-ms 0 --to-ms 20000
workshop observe --run jeju --task dir-a --source S001 --from-ms 1000 --to-ms 5000 --fps 6 --sound --transcribe
workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 2000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

한 번의 요청에는 대상 하나만 선택합니다. 구간 시각은 정수 밀리초로 입력하며 시작 시각은 포함하고 끝 시각은 제외합니다. 한 번에 최대 30초까지 조회할 수 있으며, 더 긴 구간은 맞닿은 구간으로 나누어 이어서 요청합니다. 화면 표본의 기본값은 1 fps입니다. 1에서 24 사이의 정수를 고르되 `ceil(길이_ms × fps / 1000)`이 48장을 넘지 않게 맞춥니다. 예를 들어 12 fps로 5초 구간을 관찰할 때는 4초 지점에서 둘로 나눕니다.

| 대상 | 담당과 범위 |
| --- | --- |
| `--source ID` | Scout, Close look, 감독이 `sources`로 배정받은 원본 버전만 조회합니다. **화면과 소리의 허용 구간은 각각 따로** 원본 시각으로 확인합니다. 사진은 `"picture": "all"`로 배정하고 시작 시각을 0ms로 요청합니다. |
| `--edit` | 감독이 배정된 출력 폴더에서 작업 중인 `edit.json`을 대상으로 삼습니다. 편집 전체의 컷, 소리, 오버레이는 배정된 원본이나 `base`에서 위임된 컷이 참조하는 미디어 범위를 벗어나지 않아야 합니다. `base`만으로는 원본 파일에 직접 접근할 수 없습니다. 임시 `range`의 실제 첫 프레임 시각을 오프셋으로 적용해 요청한 표본만 편집 시각으로 돌려줍니다. |
| `--preview` | 새 Audience 세션이 최신 전체 시사본만 관찰합니다. r01이라면 `cuts`와 `sources`를 생략하고 `"base": "revisions/r01"`로 배정합니다. 채택된 편집, 렌더된 시사본, 저장된 해시가 여전히 일치해야 합니다. 이 시사본 하나를 편집 시각 순으로 연속 구간으로 한 차례 읽습니다. 관객에게는 추출된 표본과 짧은 대상 시청자 설명만 전달합니다. |

`--task` 생략은 최초 owner가 감독을 배정하기 전 `prepare` 단계에서 원본을 처음 검토할 때만 허용됩니다. 그 전에 생성된 요청이 있다면 모두 종료된 Scout 또는 Close look 작업이어야 합니다. 작업자는 만료되지 않은 `assigned`나 `running` 요청에 실제 `session`이 기록된 뒤 관찰을 시작합니다.

**시안 비교** · 두 감독 가운데 어느 쪽도 관찰을 시작하기 전에 양쪽 모두에게 배정을 마칩니다. 같은 사건, 동일한 원본 버전, 동일한 화면과 소리 구간, 동일한 기준 편집과 컷, 동일한 표본 지시와 간접 소리 자료를 제공합니다. Workshop은 새 Pilot을 배정할 때 아직 열려 있고 만료되지 않은 다른 Pilot과 자동으로 연결합니다. 한쪽의 결과를 먼저 채택하거나 렌더하더라도 비교 조건은 유지됩니다. 상대 Pilot의 상태가 `unknown`이면 관찰이 보류됩니다. 앞선 Pilot 요청이 모두 종료된 뒤에 새로 배정하는 Pilot은 다른 자료를 쓸 수 있으며, 시안 수와 비용 제한은 그대로 적용됩니다.

초기 1.4에서 양쪽 배정 모두에 이 연결 기록이 없다면 Workshop이 보수적으로 두 배정을 함께 대조합니다. 실제로는 별개 요청인데 이 검사로 막히면, Orca에서 중지 여부를 직접 확인한 뒤 해당 요청을 닫고 승인된 작업을 새 ID로 다시 배정합니다. 이전 결과물은 그대로 보존합니다. `neutral`은 선택한 두 Pilot의 배정을 다시 검증하며 원본 버전, 구간, 기준 편집과 컷이 모두 같을 때만 재비교를 허용합니다.

- `--sound`는 음량 추이를 추가합니다. 소리만 필요하면 `--no-picture --sound`를 지정합니다. `--transcribe`와 `--audio`는 각각 `--sound`가 함께 필요하며 요청한 구간에만 적용됩니다.
- `--transcribe`는 로컬 MLX Whisper를 사용해 한국어 음성을 전사합니다. `--audio`는 [소리 입력 도구를 기록한](#작업-배정과-기록) Astra 본편 감독, Audience, Scout, Close look에게만 짧은 스테레오 WAV를 첨부합니다. 최초 owner, 모든 Pilot, Opus는 음량 추이와 선택적 전사 결과만 사용합니다. 도구가 소리 자체를 전달하지 못하면 `--audio`를 빼고 그 한계를 기록합니다.
- 응답 JSON의 `path`는 `observations/` 아래에 호출마다 새로 만들어지는 폴더 경로입니다. 작업자는 배정 폴더 기준, 최초 owner는 Run 루트 기준으로 반환되며, 그 안에 명시된 파일만 엽니다. `observation.json`에는 `path`를 제외한 동일한 내용이 담기며 `clock`(`source` 또는 `edit`), `from_ms`, `to_ms`, 요청 `fps`(화면을 요청하지 않으면 null)를 기록합니다. `observe` 실행은 배정, 렌더 완료, 결정 기록을 변경하지 않습니다.

| 응답 | 읽는 법 |
| --- | --- |
| `picture.frames` | PNG 파일명 `file`과 실제 프레임 시각 `at_ms`를 담습니다. 사진의 경우 `at_ms`는 null입니다. 매 1/fps초 구간마다 가장 먼저 들어온 프레임 최대 한 장만 남깁니다. 이미지를 시간순으로 열어 확인하며 표본 사이의 빈 구간은 미확인으로 둡니다. |
| `sound.levels` | 오디오가 있는 구간을 100ms 단위로 나누어 `in_ms`, `out_ms`, `rms_dbfs`를 기록합니다. 음량이 null이면 그 구간의 모든 표본값이 0이었다는 뜻입니다. WAV를 생성했으면 `sound.file`에 파일명이 적힙니다. |
| `sound.transcript.segments` | 시각 정보가 붙은 `text`와 `words`를 제공합니다. `ok` 상태의 전사가 비어 있더라도 무음으로 단정하지 않습니다. `unavailable`은 전사할 소리가 없음을 뜻하고, `failed`는 전사 실패를 뜻합니다. 나머지 자료를 함께 검토하고 판별하지 못한 부분을 명시합니다. |
| `picture.status`, `sound.status` | 성공 시 `ok`, 미요청 시 `not_requested`, 해당 스트림이 없을 때 `no_stream`, 구간에 표본이 없을 때 `no_frames` 또는 `no_samples`를 반환합니다. 전사를 생략한 경우에도 `not_requested`로 표시됩니다. |

Workshop은 관찰 묶음을 게시하기 직전에 배정 상태, 사용자 제한, 입력 파일을 다시 확인합니다. 추출에 실패하거나 입력이 바뀌면 새 묶음을 만들지 않습니다. 도구 오류가 나면 원인을 해결한 뒤 같은 배정이 유효한 동안 한 번만 재시도합니다. 요청이 바뀌었거나 상태를 알 수 없다면 작업을 멈추고 Coordinator가 상태를 정리합니다. 새 원본 버전이나 변경된 편집에는 현재 상태에 맞는 배정이 필요합니다. 이전 묶음은 보존하되 판단에는 현재 입력으로 만든 묶음만 사용합니다. 실제로 모델에 전달된 표본, 직접 청취한 소리 범위, 남아 있는 불확실성을 보고하며 근거가 부족한 필수 결정은 보류합니다.

### v1.4의 edit.json

**계약 1.4**에서 감독은 배정된 폴더에 `edit.json`을 작성합니다. `rev`는 폴더 이름과 같아야 하므로 `pilot/A`라면 `"A"`를 적습니다. 아래 예시는 `S001`의 영상과 음성 스트림이 모두 PTS 0에서 시작하는 경우를 가정합니다.

```json
{
  "contract": "1.4",
  "rev": "A",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "v1", "S002": "v1" },
  "sequences": [
    { "id": "Q01", "change": "졸린 도착이 함께 웃는 순간이 된다", "cuts": [
      { "id": "Q01-C01", "source": "S001",
        "video": { "in_pts": 6000, "out_pts": 10800, "time_base": "1/600", "place_ms": 0 },
        "audio": { "in_pts": 480000, "out_pts": 864000, "time_base": "1/48000", "place_ms": 0 },
        "titles": [{ "text": "협재 해변", "in_ms": 600, "out_ms": 3600 }],
        "captions": [{ "text": "우리 여기 왜 왔지", "in_ms": 2500, "out_ms": 4300,
                       "audio_cut_id": "Q01-C01", "speech_in_ms": 12500, "speech_out_ms": 14000 }],
        "effects": [{ "type": "face_blur", "target": "left_person", "start_ms": 0, "end_ms": 1800 }] },
      { "id": "Q01-C02", "source": "S002", "transition": "dissolve", "fit": "cover",
        "video": { "duration_ms": 3000, "place_ms": 7500 } } ] }
  ],
  "music": []
}
```

속도, 확대, 자막, 오버레이, 색 설정은 뒤에 나오는 [필드 표](#editjson)를 따르되 계약 `1.4`에서는 아래 항목이 다릅니다.

- 컷에는 `id`, `source`와 함께 `video` 또는 `audio` 가운데 하나 이상만 있으면 됩니다. 나머지 필드는 모두 생략할 수 있습니다.
- `titles`는 `place_id` 대신 `text`를 최대 두 줄, 80자 이내로 적습니다. 시간이 서로 겹치는 타이틀은 허용되지 않습니다.
- `rotate_cw`(0, 90, 180, 270)와 `tilt_deg`(-15~15)는 컷에 직접 적습니다. `rotate_cw`는 저장된 픽셀에서 바른 화면까지 시계 방향으로 돌릴 전체 각도이며, 생략하면 파일 자체의 회전 정보를 따릅니다.
- `effects`는 개별 컷 내부에 적습니다. 계약 `1.4`에서는 피부 보정을 쓰지 않으므로 `video.skin`과 최상위 `effects`는 거부됩니다.
- `protection`의 `mask`와 `mute`는 그대로 유지됩니다. `mute`는 해당 컷에만 적용되므로 같은 발화가 들어간 모든 컷마다 각각 적어야 합니다.
- `assets/` 안의 투명 PNG나 MOV는 `start`로 연 뒤 부여받은 ID를 `overlays`에 지정합니다. 계약 `1.4`에서는 호스트에서 새 그래픽 코드를 실행하지 않습니다.

### 얼굴 가림

계약 `1.4`에는 의무 얼굴 가림이 없으므로 인물은 촬영된 그대로 표시됩니다. 사용자가 가려 달라고 요청한 인물과 구간에만 `face_blur`를 적용합니다.

| 필드 | 규칙 |
|---|---|
| `start_ms`, `end_ms` | 속도 변경까지 반영한 컷의 첫 표시 프레임을 0으로 두고 셉니다. 끝 시각은 제외되며 컷 길이를 넘길 수 없습니다 |
| `target` | 구간의 첫 프레임에서 식별해 따라갈 인물입니다. `only_person`은 얼굴이 정확히 하나일 때만 쓰고, `left_person`, `right_person`, `center_person`은 둘 이상일 때만 씁니다. 그 외의 짧은 이름에는 `box`나 `keys`를 함께 적어야 합니다 |
| `box` | 구간 첫 프레임에서 해당 얼굴 하나만 감싸는 `[x, y, 폭, 높이]` 영역입니다. 이후 프레임은 Workshop이 자동으로 추적합니다 |
| `keys` | `[{"at_ms": 0, "box": [0.1, 0.2, 0.15, 0.25]}, …]`처럼 추적 없이 가릴 위치를 직접 지정합니다. 시각 기준은 `start_ms`와 같습니다. 키가 하나면 구간 전체에 유지되며, 여럿이면 시각이 차례로 커져야 하고 구간의 첫 프레임과 마지막 프레임까지 덮어야 합니다 |

좌표 값은 회전을 적용한 뒤, 기울기와 크롭과 확대를 적용하기 전 화면 기준의 비율입니다. `box`와 `keys`는 함께 적지 않습니다. 위 예시의 컷은 원본 10초에서 정속으로 시작하므로 `[0, 1800)`은 원본 기준 10초 이상 11.8초 미만에 해당합니다.

한 사람으로 특정할 수 없거나 도중에 추적을 놓치면 Workshop은 짐작하지 않고 중단합니다. 먼저 `box`를 추가해 봅니다. 그래도 누구를 가릴지 분명하지 않으면 사용자에게 위치나 옷차림을 한 번만 묻습니다. 추적이 흔들리면 구간을 줄이거나, 컷이나 구도를 바꾸거나, `keys`로 직접 지정합니다. 컷의 원본, 구간, 속도를 바꿀 때는 효과도 다시 작성합니다. 렌더 명령의 응답은 `effects` 항목에 각 가림 효과의 편집 시각을 알려 주므로 최종 구도에서 해당 지점을 확인합니다. **얼굴 가림은 완성된 영상에서만 얼굴을 숨길 뿐, 촬영분을 다루는 모델이 보는 자료를 익명화하지는 않습니다.**

### Pilot부터 Master까지

> **적용 범위: 계약 1.4.** 이 절차는 `mode`, 허락, 해제, 필수 얼굴 가림 확인, 실제 재생 요구사항, 호스트에서의 새 그래픽 코드 실행이 없는 계약 1.4 Run에 적용됩니다. 기존 1.4.0 Run은 기록된 자체 Skill로 재개하며, 이전 절차는 계약 1.0~1.3에만 해당합니다.

`pilot`, `preview`, `neutral`은 감독의 채택된 `result`를 먼저 반영한 뒤에만 실행할 수 있습니다. 편집하는 동안 감독은 `cue`와 [`observe --edit`](#observe)를 사용합니다.

1. **Pilot:** `pilot/A`를 배정합니다. 두 안을 비교할 때는 동일한 `sources`로 `pilot/B`도 함께 배정합니다. 편집을 진행하며 구간을 점검합니다.

   ```bash
   workshop cue --run jeju --candidate A --cut Q01-C01 --from-ms 12500 --to-ms 14000
   workshop observe --run jeju --task dir-a --edit --from-ms 0 --to-ms 8000 --fps 6 --sound
   ```

   `edit.json` 작성을 마치면 감독별로 `result`를 기록합니다. 이어서 Pilot 전체를 렌더하고, 두 편을 비교할 때는 중립 비교본도 함께 생성합니다.

   ```bash
   workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a-result.json
   workshop pilot --run jeju --candidate A
   workshop neutral --run jeju --packet compare1 A B
   ```

   Workshop은 렌더링 시작 전과 결과 파일을 배치하고 기록하기 직전에 요청, 편집, 원본을 다시 검증합니다. 요청이 교체되었거나 셋 중 하나라도 달라졌다면 파일을 배치하지 않습니다. `result`를 기록한 뒤 컷을 수정하려면 같은 폴더를 새 ID로 다시 배정하고 그 `result`를 기록합니다.

   `cue`는 대사 한 줄에 해당하는 자막 시각을 산출합니다. `neutral`은 비교 용도로만 쓰며, 여기서 `--packet`은 비교 쌍에 붙이는 새 이름일 뿐입니다. 사용자에게는 응답의 `files`에 제시된 두 사본만 보여 줍니다. 각 사본이 어느 Pilot인지 담은 `receipts/neutral-map-compare1.json`은 사용자가 선택을 마칠 때까지 공개하지 않습니다.
2. **방향 결정:** Pilot을 보여 준 뒤 `direction`을 기록합니다. `output`에는 `pilot/A`처럼 원래 후보 폴더를 기재합니다. 여기서 선택된 감독이 작품 끝까지 맡습니다.
3. **본편:** `revisions/r01`을 배정합니다. 감독은 연속된 구간을 차례로 확인하고 누락된 부분을 알립니다. Coordinator가 `result`를 기록한 다음 전체 영상을 생성합니다.

   ```bash
   workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 8000 --sound
   workshop task --run jeju --file work/film-flow/jeju/tasks/edit-r01-result.json
   workshop preview --run jeju --rev r01
   ```

4. **시사본 결정:** 전체 시사본을 보여 준 뒤 `preview`를 기록합니다. Workshop이 승인을 해당 파일에 직접 연결하므로 해시를 따로 옮겨 적지 않습니다.
5. **Master:** 승인된 판을 최종 출력합니다.

   ```bash
   workshop master --run jeju --rev r01 --attempt a01
   ```

6. **최종 결정:** 사용자가 이 Master 파일을 끝까지 시청한 뒤 `final`을 기록합니다. 계약 1.4에는 Workshop이 강제하는 실제 재생 검증 명령이 없습니다.

| 파일 | 위치 |
| --- | --- |
| Pilot | `work/film-flow/jeju/private/renders/pilot/A/preview.mp4` |
| 전체 시사본 | `work/film-flow/jeju/private/renders/revisions/r01/preview.mp4` |
| Master | `output/film-flow/jeju/r01/a01/master.mp4` |

생성된 파일 경로는 `range`, `pilot`, `preview`에서는 `path`로, `master`에서는 `file`로 반환합니다. 로컬에서 1080p 구간본을 생성하려면 `workshop range --run jeju --rev r01 --from-ms 0 --to-ms 8000 --full`을 실행합니다. `range --play`는 결과를 이 기기에서 바로 재생합니다.

한 번 영상을 생성한 판은 변경할 수 없습니다. 이후 수정 사항은 다음 판에 반영하고 시사본과 결정을 새로 받습니다.

```json
{"action": "assign", "id": "edit-r02", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "revisions/r02", "base": "revisions/r01",
 "sources": [{"source": "S001", "picture": [[18000, 19000]]}],
 "instructions": "Q01-C01에서 웃는 모습이 보이는 화면을 1초 더 길게 두세요."}
```

이 예시는 허용된 전체 편집을 기준으로 유지하면서 화면 1초만 추가로 배정합니다. `cuts`로 특정 컷만 한정해 배정하는 경우에도 전체 편집이 참조하는 나머지 자료는 `sources`로 별도 지정해야 합니다.

`master`는 실패 여부와 사유를 포함해 시도 내역을 자동으로 기록합니다. 각 시도 번호는 한 번만 사용할 수 있으므로 원인을 해결한 뒤 `a02`로 다시 실행합니다. 원본이 변경되면 그 원본을 사용한 판과 결정만 다시 열립니다.

같은 작품을 다시 시작한 Run들 사이에서는 미완료 작업을 겹쳐 배정할 수 없습니다. 새 본편 판을 배정하면 이전 시사본 승인은 만료됩니다. 방향을 다시 선택한 뒤에는 새로 배정한 본편만 승인 대상이 됩니다. 최종 수락은 마지막으로 출력에 성공한 파일에 연결되므로, 그 파일이 없거나 변경되었다면 새 attempt로 다시 출력합니다.

### 그림, 재료, 메모

```bash
workshop gfx export --run jeju --rev r01 --request q07
workshop gfx accept --run jeju --id j07
workshop catalog --run jeju browse --word quiet --detail
workshop catalog --run jeju give --item ID@VERSION --detail
workshop clock --run jeju --file work/film-flow/jeju/packets/scout-1/clock.json
workshop note --run jeju --request scout-1 --file work/film-flow/jeju/packets/scout-1/moments.md
```

- **그림:** `--packet` 없이 [새 그림 그리기](#새-그림-그리기) 절차를 따릅니다. 계약 1.4에서는 새 그래픽 코드를 호스트에서 실행하지 않습니다. 응답에 나온 `bundle`을 오프라인 VM으로 옮겨 렌더링하고, `output.mov`와 `receipt.json`을 안내된 `return` 폴더에 넣은 뒤 `accept`를 실행합니다. 정의와 소스가 같으면 Pilot과 본편 어디서든 동일한 `job_id`를 유지하며, 입력이 바뀌면 새 `q` 번호로 요청합니다.
- **재료:** `browse`, `find`, `give`가 카탈로그 항목을 직접 반환합니다. `--detail`을 붙이면 표시되는 `source` 경로의 파일을 `gfx/그래픽ID/`로 복사해 수정하고, 해당 `ref`를 `materials`에 적습니다.
- **템플릿 보관:** 시사본 승인 이후 사용자가 채팅에서 요청한 경우에만 `catalog draft`와 `catalog keep`을 실행합니다. `catalog retire`와 `catalog revoke`는 이 기기의 모든 작품에 영향을 주므로 사용자가 자신의 터미널에서 직접 실행해야 합니다.
- **시각 맞추기:** [`clock.json`](#clockjson)은 따로 녹화한 자료들의 시간축을 맞출 때만 필요하며, 같은 순간을 함께 보여 주는 `split`이 대표적인 예입니다.
- **메모:** `--request`에는 그 글을 맡긴 요청 ID를 지정하며, 해당 요청의 담당 세션이 이미 기록되어 있어야 합니다. Run 폴더 바로 아래나 `packets/`, `pilot/`, `revisions/` 폴더 바로 아래에 둔 `moments.md`, `story.md`, `notes.md`, `audience.md`, `brief.md`만 허용합니다. 내용을 수정했다면 새 요청 ID로 등록합니다.

### v1.4에서 멈췄을 때

| 메시지에 있는 말 | 다음 할 일 |
| --- | --- |
| 끝나지 않은 요청 | 실제 완료나 취소 상태를 먼저 기록한 뒤 새 ID로 배정합니다 |
| 원본이 바뀌었거나 없습니다 | 해당 경로로 `start`를 실행합니다. `edit.json`에 새 버전을 반영하고 그 원본을 쓴 결과를 다시 만듭니다 |
| 누구인지 정할 수 없습니다, 하나로 정할 수 없습니다 | 해당 얼굴 하나만 감싸는 `box`를 지정합니다. 여전히 분명하지 않으면 위치나 옷차림을 한 번만 묻습니다 |
| 놓쳤거나 다른 사람과 가를 수 없습니다 | 가림 구간을 줄이거나 `keys`를 추가하고, 필요하면 다른 컷이나 구도로 바꿉니다 |
| 사용자가 쓰지 말라고 한 | 해당 원본, 구간, 모델을 제외합니다. 기록된 제한을 우회하지 않습니다 |
| 이미 영상을 만든 판입니다, 이미 결과를 만든 판입니다 | 다음 Pilot 또는 본편 폴더를 사용합니다 |
| 결과가 반영되지 않았습니다 | `pilot`, `preview`, `neutral` 실행이나 결정 기록보다 먼저 감독의 `result`를 반영합니다. 마지막 요청이 만료, 실패, 취소로 끝났다면 해당 폴더를 새 ID로 다시 배정합니다 |
| 결과를 반영한 뒤 편집이 바뀌었습니다, 반영한 결과가 바뀌어 | 해당 폴더를 새 ID로 다시 배정해 `result`를 기록한 뒤 렌더합니다. 이미 영상을 만든 판이면 다음 폴더를 사용합니다 |
| 이미 쓴 attempt입니다 | 다음 시도 번호를 사용합니다 |
| v1.4 Run에는 없는 명령입니다, 없는 옵션입니다 | `ingest`, `personal`, `guard`, `play`, `--faces`, `--silent`, `--slot`은 계약 1.0~1.3에만 있습니다 |

<a id="v14에서도-쓰는-뒤쪽-설명"></a>

### v1.4에도 적용하는 공통 규칙

| 절 | v1.4에서 |
| --- | --- |
| [준비](#준비) | 도구와 모델 요건은 동일하게 적용됩니다. 폴더 구조는 계약 1.3의 예시입니다 |
| [시간](#시간) | 그대로 적용됩니다 |
| [edit.json](#editjson) | 속도, 확대, 자막, 오버레이, 색 설정은 위에서 밝힌 차이를 빼고 적용됩니다. 피부 보정은 적용하지 않습니다 |
| [그래픽](#그래픽), [장면 합성](#장면-합성) | 형식과 한계는 동일하게 적용됩니다. packet, 전달, 사용자 터미널 절차는 건너뜁니다 |
| [재료 목록](#재료-목록) | 재료의 종류와 키트 예시는 동일하게 적용됩니다 |
| **재개 전용**이라고 적은 곳 | 계약 1.4에는 적용하지 않습니다 |

## 공통 명세의 적용 범위

1.4에서는 위에서 지정한 시간, 필드와 그래픽 형식을 사용합니다. 이전 계약의 방향 기록, 보호 승인과 전달 절차는 기존 작업을 이어 갈 때만 적용합니다.

## 방향, 시각, 지명

> 파일 형식은 여러 계약에서 공통으로 사용합니다. 새 계약 1.4에서는 컷에 회전을 바로 적고 편집 파일에 타이틀의 `text`를 직접 입력하므로 `orientation.json`과 `places.json`이 필요하지 않습니다. 계약 1.4 Run에서는 `--file` 없는 `place`와 `guard` 명령을 지원하지 않습니다. 아래의 재탐색, 전달본 회수, `guard` 절차와 의무 인물 해제 규칙은 계약 1.0~1.3을 이어서 작업할 때만 적용하는 **재개 전용**입니다. 1.4.0 Run은 기록된 자체 Skill로 재개합니다.

계약 1.0~1.3(**재개 전용**)에서는 관찰자가 배정받은 폴더에 아래 파일을 작성합니다. Workshop은 `packets/`, `pilot/`, `revisions/` 아래의 파일만 읽어 검증한 뒤 새 분석 버전으로 발행합니다.

### `orientation.json`

> 적용 범위: 계약 1.4에서는 컷에 회전을 직접 지정하므로 이 파일이 필요하지 않습니다. 아래의 재탐색, 보호 병합, 전달본 회수, 사용자 재확인 절차는 계약 1.0~1.3의 **재개 전용**입니다.

```json
{
  "sources": [
    { "source": "S001", "version": "card copy 1", "spans": [
      { "in_pts": 0, "out_pts": 73800, "rotate_cw": 90, "tilt_deg": 0, "intent": "upright",
        "evidence": "간판 글자와 서 있는 사람이 바로 보임", "state": "fixed" },
      { "in_pts": 73800, "out_pts": 98400, "rotate_cw": 0, "tilt_deg": -1.5, "intent": "upright",
        "evidence": "수평선이 오른쪽으로 내려감", "state": "fixed" }] },
    { "source": "S002", "version": "card copy 1", "spans": [
      { "rotate_cw": 0, "tilt_deg": 0, "intent": "keep",
        "evidence": "의도한 세로 구도", "state": "fixed" }] }
  ]
}
```

```bash
workshop orient --run jeju --file work/film-flow/jeju/packets/director1/orientation.json
```

- `rotate_cw`는 저장된 픽셀을 바른 방향으로 돌리는 전체 시계 방향 각도이며 `0`, `90`, `180`, `270` 중 하나를 넣습니다. 파일 메타데이터의 회전값에 덧붙이는 값이 아닙니다.
- `tilt_deg`는 시계 방향을 양수로 두는 `-15`~`15`도 범위의 기울기 보정값입니다. `intent`가 `keep`일 때는 반드시 `0`이어야 합니다.
- 영상은 첫 PTS부터 끝 PTS까지 빈 구간 없이 연속으로 작성합니다. 사진은 PTS 항목 없이 구간 하나만 적습니다.
- `state`에는 확정 시 `fixed`, 근거가 부족할 때 `held`, 제외하기로 한 경우 `omitted`를 적습니다. `evidence`에는 화면에서 확인한 단서나 제외 사유를 기록합니다.
- **재개 전용**(계약 1.0~1.3): 이전에 제시한 방향이나 구간 경계, 확정 상태가 바뀐 구간은 사람을 다시 탐색해 보호 정보를 합치고 해당 구간이 담긴 전달본을 회수합니다. 출력의 `undecided`에는 방향이 정해지지 않은 원본이 표시되며, 새 인물이 감지되면 사용자 확인을 다시 거쳐야 합니다.

계약 1.0~1.3(**재개 전용**)에서 방향이 확정되지 않은 자료는 관찰본으로 볼 수 있지만 편집에는 넣을 수 없습니다. 본편의 `range`와 `preview`는 사용하지 않을 영상과 사진까지 모든 원본의 방향이 결정된 뒤에야 실행됩니다. 모든 계약에서 회전, 기울기, 구도, 확대는 최종 단계에서 단일 변환으로 한 번에 적용합니다.

### `clock.json`

> 적용 범위: `clock.json` 형식과 `workshop clock` 명령은 계약 1.1~1.4에서 사용합니다. v1.0.0에는 `clock` 명령이 없습니다. 음소거 이관(`kept_mutes`)과 `guard lift`는 계약 1.0~1.3의 **재개 전용**입니다.

```json
{
  "groups": [
    { "base": { "source": "S001", "version": "card copy 1" },
      "members": [
        { "source": "S007", "version": "osmo 1", "uncertainty_ms": 40,
          "evidence": "두 녹음에 들리는 문 닫히는 소리와 박수",
          "anchors": [{ "source_ms": 1200, "base_ms": 3600 },
                      { "source_ms": 3601200, "base_ms": 3603960 }] }] }
  ]
}
```

동기화 묶음은 `workshop clock --run jeju --file …`로 발행합니다. 다른 녹음에서 같은 순간을 찾으려면 `workshop clock --run jeju --source S001 --ms 3600`을 실행합니다. 기준점이 하나뿐이면 드리프트를 계산할 수 없으므로 `uncertainty_ms`를 `0`보다 크게 적어야 합니다. 모든 기준점에서 `source_ms`와 `base_ms`는 각각 차례대로 커져야 하며, 중간 기준점의 편차는 `uncertainty_ms` 범위를 넘을 수 없습니다. 드리프트가 `1000`ppm을 초과하면 같은 묶음으로 결합하지 않습니다. 원본의 PTS 값은 바뀌지 않습니다.

**`--file`로 발행하면 기존 묶음 전체가 새 목록으로 교체됩니다.** 유지할 묶음도 빠짐없이 함께 적어야 합니다. 새 목록에서 빠진 원본은 결과의 `left_out`에 표시됩니다. **재개 전용**(계약 1.0~1.3): 묶음을 수정하거나 삭제해 음소거가 풀릴 수 있는 구간은 해당 원본의 `mute` 결정으로 옮겨 적고 `kept_mutes`로 알립니다. 필요 없는 결정은 사용자가 검토한 뒤 `guard lift`로 해제할 수 있습니다.

### `places.json`

> 적용 범위: 계약 1.4에서는 편집 파일에 타이틀의 `text`를 직접 적으므로 이 파일이 필요하지 않으며, `--file` 없는 `place` 조회도 사용할 수 없습니다. 아래의 후보 요약 생성, 전달본 회수, Master 차단 절차는 계약 1.0~1.3의 **재개 전용**입니다.

```json
{
  "places": [
    { "place_id": "L01", "label": "협재해수욕장", "level": "place", "state": "confirmed",
      "public": true, "evidence": ["S003 12400ms의 안내판", "S003 15100ms의 대화"] }
  ]
}
```

`workshop place --run jeju`는 기기 내부에서 위치 메타데이터와 촬영 시각을 읽어 **좌표를 뺀** 지명 후보 요약을 만듭니다. 사용자가 준비한 지명 표가 없으면 `역지오코딩 미수행`으로 기록합니다. 지명 표는 탭으로 구분하며 첫 줄 헤더는 `name region lat lon kind radius_m`입니다. `kind`가 `home`, `lodging`, `hospital`, `work`, `school`, `private`인 지점과 가까우면 지명 후보와 촬영 시각을 모두 감추고 `withheld`만 적습니다. 이러한 이름은 띄어쓰기나 대소문자를 바꾸더라도 공개 지명과 노트에 넣을 수 없습니다.

`places.json`은 `--file` 옵션으로 발행합니다. 좌표만으로 상호를 확정하지 않으며, 간판·대화·랜드마크로 확인된 항목만 `confirmed`로 표시합니다. `state`가 `confirmed`이고 `public`이 `true`인 이름만 화면에 띄울 수 있습니다. 이 명령 역시 이전 목록 전체를 새 내용으로 바꿉니다. **재개 전용**(계약 1.0~1.3): 화면에 노출된 지명의 이름을 바꾸거나 보류·비공개 전환·삭제하면 해당 지명이 포함된 전달본을 회수하고 Master 생성을 막습니다.

## 시간

> 적용 범위: 계약 1.4와 앞선 계약(1.0~1.3) 모두에 그대로 적용됩니다.

원본 ms는 **첫 번째 표시 프레임을 0으로** 기준 삼아 셉니다. 화면보다 앞서 시작된 오디오는 음수로 표시하며, 소리만 들어 있는 원본은 첫 소리의 시작을 0으로 둡니다.

```text
원본 ms = 파일 ms + offset_ms
```

- `proxy`와 `view`가 반환하는 `offset_ms`를 더해 파일 시각을 원본 ms로 환산합니다. 가변 프레임 간격은 관찰본에서도 변경하지 않고 유지합니다.
- 전사의 문장과 단어 시각은 이미 원본 ms 기준이므로 `offset_ms`를 거듭 더하지 않습니다.
- `pts`는 영상과 오디오의 PTS를 각각 반환하며, 해당 시점에 스트림이 없으면 `null`을 돌려줍니다. 원본의 끝까지 쓰려면 `sources.json`에 적힌 `end_pts` 값을 그대로 `out_pts`에 넣습니다.
- 사진에는 시간축이 없습니다.

### 피드백 시각에서 원본으로 돌아가기

`timeline.json`의 `items`에는 컷별 배치가 들어 있습니다. 실제 화면에 나타난 영상 컷은 `video` 아래의 `layers`와 `overlays`에서, 소리는 `audio`에서 확인합니다. 여기의 영상 PTS는 재생 속도를 반영해 원본 시간축으로 되돌린 구간입니다. 장면 합성에 들어간 영상 층에는 `shown_pts`도 기록됩니다. 이는 해당 구간에서 실제로 보인 첫 프레임과 마지막 프레임의 원본 PTS이며, 끝 지점을 제외하는 일반 `pts`와 달리 양쪽 끝 프레임이 모두 실제로 표시된 프레임입니다.

실제로 출력된 프레임의 기준은 로컬에서만 열람하는 `frames.jsonl`입니다. 출력 프레임마다 한 줄씩 사용한 원본 PTS, 방향, 구도, 확대, 가린 사람 수를 기록합니다. `pixels`가 `1`보다 크면 원본보다 크게 늘린 화면임을 뜻합니다.

## edit.json

> 적용 범위: 아래 예시는 계약 1.3 파일입니다. 새 계약 1.4 작품은 변경 사항을 함께 정리한 [1.4 예시](#v14의-editjson)에서 시작합니다. 계약 1.4에서는 속도, 확대, 자막, 오버레이, 색이 해당 차이를 반영해 적용되며, 이 절의 명령에서 `--packet`을 뺍니다. `guard`, `ingest`, 의무 인물 보호 절차, `skin`은 계약 1.0~1.3에만 있는 **재개 전용**입니다. 계약 1.4에는 모드, 권한 부여, 릴리스, 실제 재생 요건, 호스트의 새 그래픽 코드가 없으며, 1.4.0 Run은 기록된 자체 Skill로 재개합니다.

컷의 원본 구간은 원본 PTS와 `time_base`로 지정합니다. `place_ms`, 자막, 지명, 오버레이, 보호 구간은 편집 타임라인의 절대 ms를 사용합니다. 발화 참조(`speech_in_ms`, `speech_out_ms`)는 원본 ms 기준입니다. 모든 구간은 시작 지점을 포함하고 끝 지점을 제외합니다.

```json
{
  "contract": "1.3",
  "rev": "r01",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "card copy 1", "S002": "card copy 1" },
  "sequences": [
    {
      "id": "Q01",
      "change": "졸린 도착이 함께 웃는 순간이 된다",
      "cuts": [
        {
          "id": "Q01-C01",
          "source": "S001",
          "video": {
            "in_pts": 73800, "out_pts": 78600, "time_base": "1/600", "place_ms": 0,
            "fade_in_ms": 500, "speed": "1/1", "cadence": 30,
            "zoom": [
              { "at_ms": 3000, "scale": 1, "cx": 0.5, "cy": 0.5 },
              { "at_ms": 3800, "scale": 1.35, "cx": 0.55, "cy": 0.45, "ease": "smooth" }
            ]
          },
          "audio": { "in_pts": 5904000, "out_pts": 6336000, "time_base": "1/48000", "place_ms": 0, "gain_db": -2, "fade_out_ms": 300 },
          "transition": "cut",
          "captions": [
            { "text": "우리 여기 왜 왔지", "in_ms": 1500, "out_ms": 3300,
              "audio_cut_id": "Q01-C01", "speech_in_ms": 124500, "speech_out_ms": 126000 }
          ],
          "titles": [{ "place_id": "L01", "in_ms": 600, "out_ms": 3600 }],
          "color": "none",
          "protection": []
        },
        {
          "id": "Q01-C02",
          "source": "S002",
          "video": { "duration_ms": 3000, "place_ms": 7500 },
          "transition": "dissolve",
          "captions": [],
          "color": "none",
          "protection": [],
          "fit": "cover"
        }
      ]
    }
  ],
  "music": []
}
```

이 예시에서 `S001`은 첫 PTS가 `0`인 영상이고 `S002`는 사진입니다. `rev` 값은 해당 폴더 이름과 일치해야 하므로 계약 1.0~1.3의 Pilot A에서는 `rev`를 `"A"`로 적습니다. `contract`와 `output`은 계약에서 정한 위 값만 허용하며 `music`은 빈 배열로 둡니다.

| 필드 | 쓸 수 있는 값 |
|---|---|
| `video`, `audio` | 한쪽을 생략하면 소리 전용 컷이나 화면 전용 컷이 됩니다. 사진은 `duration_ms`를 사용합니다 |
| `video.speed` | `"1/1"`(기본값) 또는 `"1/2"`이며 화면에만 적용합니다 |
| `video.cadence` | 초당 선택하는 화면 수로 `24`, `25`, `30`(기본값) 중 하나를 지정합니다 |
| `video.zoom` | `at_ms`, `scale`(`1`~`8`), `cx`, `cy`, `ease`(`smooth` 기본값, `linear`, `cut`)로 구성합니다 |
| `video.skin` | **재개 전용**(계약 1.0~1.3)입니다. `track_id`와 `strength`(`0`~`1`)를 지정하며 생략하면 꺼집니다 |
| `transition` | `cut` 또는 `dissolve`를 지정합니다. `dissolve` 길이는 앞 컷과 화면이 겹치는 길이로 정해집니다 |
| `color` | `none`, `dawn-match`, `warm`, `cool`, `soft` 중 하나이거나 `preset`, `temperature`, `brightness`, `contrast`, `saturation`, `gamma`를 담은 객체입니다 |
| `crop` | 바르게 세운 화면에서 `0`~`1` 비율로 적는 `x`, `y`, `w`, `h`입니다 |
| `fit` | `contain`(기본값, 검은 여백 유지) 또는 `cover`(화면을 가득 채움)입니다 |
| 소리 | `gain_db`(`-60`~`12`), `fade_in_ms`, `fade_out_ms`, `low_boom: "mild"`를 지원합니다 |
| `captions` | `text`, `in_ms`, `out_ms`, `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `position`(`bottom` 기본값, `top`), `id`, `style_ref`를 사용합니다 |
| `titles` | `place_id`(계약 1.4에서는 `text` 직접 입력), `in_ms`, `out_ms`, `id`, `style_ref`를 사용합니다. 화면 왼쪽 위에 장소가 바뀔 때만 띄우며 A에서 B로 이동했다가 A로 돌아오면 다시 표시할 수 있습니다 |
| `overlays` | 등록한 소재는 `source`, 직접 그린 그림은 `graphic` 중 하나를 넣습니다. [보호와 오버레이](#보호와-오버레이), [그래픽](#그래픽)을 참고합니다 |
| 최상위 `graphics`, `composites` | 선택 항목입니다. [그래픽](#그래픽)과 [장면 합성](#장면-합성)을 참고합니다 |

작업 메모는 `note`에 적습니다. 정의되지 않은 필드가 포함되면 오류로 처리가 중단됩니다. 화면이 겹칠 때는 나중에 시작한 컷이 위층에 올라오며, 겹친 오디오는 모두 함께 섞입니다. 소리가 튀는 지점에는 `10`~`30`ms 페이드를 직접 넣습니다.

### 속도와 리듬

> 적용 범위: 계약 1.4와 앞선 계약(1.0~1.3) 모두에 적용됩니다.

출력 파일은 항상 `30`fps로 유지됩니다. `cadence`는 1초에 화면이 교체되는 횟수이고, `speed`는 원본의 재생 속도입니다. 각 출력 프레임은 평균 fps로 추정하지 않고 실제 PTS에서 목표 시각 이하의 가장 마지막 원본 프레임을 고릅니다.

- `24`는 다섯 프레임마다 한 번, `25`는 여섯 프레임마다 한 번 같은 화면을 반복합니다. 움직임이 고르지 않으므로 대화나 팬 장면에는 `30`을 사용합니다.
- `"1/2"`는 60fps 원본에 적합하며, 30fps 원본에서는 같은 프레임이 반복됩니다. 슬로모션 컷의 소리는 1배속으로 따로 배치합니다.
- 컷 시작 시점부터 `0.1`초 안에 원본 프레임이 없으면 오류가 발생합니다. `in_pts`를 수정해 해결합니다.

### 확대

> 적용 범위: 계약 1.4와 앞선 계약(1.0~1.3) 모두에 적용됩니다.

`at_ms`는 해당 컷의 출력 시작 지점부터 계산하며, `cx`와 `cy`는 `crop`과 `fit`으로 정해진 기본 구도 안에서의 중심 비율입니다. `ease`는 그 키프레임으로 진입하는 움직임을 뜻합니다. 확대를 적용할 때는 최대 `scale`이 `1.3` 이상이어야 하며, 확대 영역이 화면 밖으로 벗어나면 오류가 발생합니다. 1080p 원본은 `range --full`로 1080p 실제 크기에서 선명도를 확인한 뒤 화질이 무르면 확대를 제거합니다.

### 자막

> 적용 범위: 계약 1.4와 앞선 계약(1.0~1.3) 모두에 적용됩니다. 계약 1.4에서는 `workshop cue`에서 `--packet`을 제외합니다.

자막은 영상 컷이 아니라 실제로 들리는 소리에 맞춥니다. J컷과 L컷에서는 발화가 담긴 소리 컷의 ID를 `audio_cut_id`에 입력합니다. `cue` 명령은 원본 ms를 편집 ms로 환산하고 발화가 끝난 뒤 `0.3`초의 여유를 붙입니다.

```bash
workshop cue --run jeju --rev r01 --packet director2 --cut Q01-C01 --from-ms 124500 --to-ms 126000
```

각 자막이 아래 기준을 하나라도 어기면 검증이 중단됩니다.

- 발화가 시작된 뒤 **첫 출력 프레임**에 표시합니다. 더 이르거나 늦은 시점은 허용하지 않습니다.
- 발화가 끝날 때까지 유지하고 종료 후 `0.2`~`0.5`초 사이에 내립니다. 같은 위치의 다음 자막이 `0.2`초 이내에 이어지거나 편집이 끝나는 경우에만 더 빨리 내릴 수 있습니다.
- 같은 위치의 이전 자막과 겹치지 않도록 배치하며 최대 두 줄을 넘지 않습니다.
- 음소거된 구간 및 그 앞뒤 `150`ms에 걸친 발화와 `[확인 필요]`로 표시된 문장은 자막에 넣지 않습니다.

발화 구간은 들리는 소리 범위 안에 들어 있어야 합니다. `cue`가 `muted`를 `true`로 돌려주면 해당 문장은 자막으로 쓰지 않습니다. 편집 파일에 아직 승인되지 않은 그래픽이 있더라도 `cue` 명령은 정상적으로 실행됩니다. 줄바꿈과 위치 기준은 `remotion-captions` Skill을 따르며, 서체와 스타일 조정은 [글자 스타일](#글자-스타일)을 참고합니다.

### 보호와 오버레이

계약 1.4에서는 컷 안에 `protection` 배열을 둡니다. 아래 예시는 편집본의 `[2000, 6000)` ms 동안 화면과 소리가 모두 있는 컷에 넣는 필드입니다. 검은 사각형의 좌표와 크기는 최종 화면에 대한 비율입니다. `mask`의 시각 두 개를 모두 생략하면 화면 컷 전체를 가립니다. 구간을 한정하려면 둘 다 적습니다. `mute`에는 소리 컷과 두 시각이 모두 필요합니다.

```json
{
  "protection": [
    { "type": "mask", "x": 0.1, "y": 0.2, "w": 0.3, "h": 0.2, "in_ms": 2200, "out_ms": 4200 },
    { "type": "mute", "in_ms": 2500, "out_ms": 3100 }
  ]
}
```

> 적용 범위: 편집 파일의 `mask`, 컷 단위 `mute`, 오버레이 배치 형식은 모든 계약에서 사용합니다. `guard mute`, `guard scan`, `workshop ingest`, 의무 인물 보호와 오버레이 인물 확인은 계약 1.0~1.3의 **재개 전용**입니다.

`protection`의 `mask`는 최종 출력 화면 기준 상대 좌표로 지정하는 고정된 검은 사각형이며, 자막까지 합쳐진 최상단을 덮습니다. 위치가 움직이지 않으므로 가려야 할 영역 전체를 넉넉히 포함해야 합니다. 편집 파일의 `mute`는 해당 컷의 소리만 지웁니다. 계약 1.0~1.3(**재개 전용**)에서는 원본의 모든 쓰임에서 발화를 지울 때 `guard mute`를 사용하며, 편집 파일로 사람 보호를 해제하거나 약화할 수 없습니다.

보호 구간은 반드시 컷의 범위 안에 있어야 합니다. `mask` 구간 중 일부라도 해당 컷이 화면에 보이지 않으면 처리가 중단되므로, 실제로 보이는 구간별로 나누어 작성합니다.

오버레이에는 `assets/` 폴더에 둔 투명 PNG 또는 알파 채널 포함 MOV(`ProRes 4444`)를 사용합니다. `overlays`에 `source`, `in_ms`, `out_ms`, `x`, `y`, `w`를 적으며, `x`와 `y`는 왼쪽 위 모서리 좌표이고 `w`는 전체 화면 폭 대비 비율입니다. MOV의 오디오는 무시하며 길이가 짧으면 마지막 프레임을 유지합니다. SVG는 배치 참고용으로만 쓰고 렌더링하지 않습니다. 계약 1.0~1.3(**재개 전용**)에서는 오버레이 소재도 일반 원본처럼 `workshop ingest`로 등록하며, 오버레이 안에 사람이 있으면 일반 원본과 똑같이 가리므로 `guard scan`과 사용자 확인을 거쳐야 합니다.

```bash
workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

### 피부와 색

> 적용 범위: `skin`은 계약 1.0~1.3의 **재개 전용**이며 계약 1.4에서는 사용하지 않습니다. 색 보정은 모든 계약에 적용됩니다.

계약 1.0~1.3(**재개 전용**)에서 `skin`은 사용자가 `guard exempt --skin`으로 허용한 인물 트랙과 구간에만 사용할 수 있으며, 감독을 고르기 전의 비교용 Pilot에서는 쓸 수 없습니다. 얼굴 피부만 약하게 정돈하고 눈, 눈썹, 입, 머리카락, 큰 윤곽은 건드리지 않습니다. 얼굴이 겹치거나 옆모습이 되거나 추적이 불안정해지면 `0.3`초에 걸쳐 서서히 꺼집니다. 얼굴 윤곽과 세기는 미리보기를 생성할 때 프레임마다 한 번 정해 동결하며, Master는 얼굴을 다시 탐색하지 않고 동결된 값을 그대로 사용합니다.

전역 색 보정은 `none`에서 시작합니다. HLG와 PQ 소스는 원본에서 SDR Rec.709로 한 번만 변환합니다. 전역 색 보정은 피부 보정과 별개로 동작합니다.

처리 순서는 디코드와 색 변환, 사람 가림(계약 1.0~1.3), 피부 보정(계약 1.0~1.3), 방향·구도·확대, 전역 색, 컷 합성(장면 합성 포함), 등록한 오버레이, 직접 그린 그림, 자막과 지명, 검은 `mask` 차례입니다. 피부 보정과 장면 합성은 이미 가림 처리가 끝난 프레임만 전달받으므로 가려진 인물을 되살릴 수 없습니다. 조금이라도 투명한 픽셀은 피부 보정 대상에서 제외하며 알파 값도 바꾸지 않습니다.

## 그래픽

> 정의, 소스 규칙, 크기와 한계, 작업 상태, 호스트에서의 새 그래픽 코드 실행 금지 원칙은 계약 1.4에도 적용합니다. packet, 전달, 사용자 터미널 및 확인 절차, packet 변경에 따른 재렌더는 계약 1.0~1.3의 **재개 전용** 절차입니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다. [그림, 재료, 메모](#그림-재료-메모)를 함께 참고합니다.

일반 컷과 기본 자막만으로 충분하다면 그래픽을 쓰지 않고 이 절을 건너뜁니다. 계약 1.2와 1.3(**재개 전용**)에서는 `run.json`의 `director`에 기록된 세션만 자기 `director` packet으로 배정받은 판에서 그래픽을 쓸 수 있으며, 비교 후보의 Pilot에 그래픽 필드가 포함되면 작업이 멈춥니다.

### 글자 스타일

계약 1.4와 이전 계약 모두에 적용합니다. 자막과 지명의 서식만 로컬에서 바꾸는 기능으로 별도 VM 렌더가 필요하지 않습니다. 최상위 `graphics`에 `engine`이 `type`인 스타일을 선언한 뒤 자막이나 지명에서 `style_ref`로 참조합니다. `style_ref`를 생략하면 기본 글자 모양을 사용합니다.

```json
{
  "graphics": [
    { "id": "quiet", "engine": "type", "preset": "aside", "font": "local-ko-01", "motion": "rise-small" }
  ],
  "captions": [
    { "id": "cap01", "text": "어, 불 켜졌다", "audio_cut_id": "Q01-C01", "speech_in_ms": 1200,
      "speech_out_ms": 2100, "in_ms": 1200, "out_ms": 2400, "style_ref": "quiet" }
  ]
}
```

위 코드는 설명을 위해 관련 필드만 모아 둔 예시입니다. 실제 편집 파일에서는 `graphics`를 최상위에 두고 `captions`를 각 컷 안에 작성합니다.

| 필드 | 값 |
|---|---|
| `preset` | 필수 항목. `plain`(기본 자막 크기), `aside`(작고 가벼운 스타일), `place`(넓은 자간의 지명용) |
| `font` | `local-ko-01`(Apple SD Gothic Neo). 다른 글꼴로 대체 불가 |
| `motion` | `none`, `rise-small`, `soft`, 또는 `at_ms`, `dx`, `dy`(±60), `opacity`(0.6~1), `scale`(0.9~1.1), `ease`를 담은 키 목록 |
| 바꿔 적는 값 | `font_size`(28~84), `outline`(1~6), `spacing`(-2~12), `margin_y`(60~240), `bold`, `color`(`"#FFFFFF"`), `align`(`left`, `center`, `right`) |

스타일 정의에는 실제 문구를 넣지 않습니다. 대사는 `captions`에서 가져옵니다. 계약 1.4에서는 지명을 `titles[].text`에 직접 씁니다. 이 스타일을 지원하는 이전 계약에서는 확인된 `place_id`를 사용합니다. 시각 규칙은 그대로 유지합니다. 참조한 스타일을 찾을 수 없거나 적용할 수 없으면 문구를 빠뜨리지 않고 조립을 즉시 멈춥니다.

### 새 그림 그리기

형식, 소스 규칙, 크기, 프레임 수, 배치 한계, 호스트 코드 실행 금지, 작업 상태는 계약 1.4에도 적용합니다. packet 지정, 전달 확인, 사용자 터미널 실행 및 확인 절차, packet 변경에 따른 재렌더는 계약 1.0~1.3의 **재개 전용**입니다.

감독은 호스트에서 배정받은 편집 폴더에 정의, 소스, 요청 파일을 작성합니다. 소스 실행은 오프라인 렌더 VM에서만 허용합니다. 여러 그림을 한꺼번에 요청할 수 있으며 요청 번호마다 개별 응답을 받습니다.

1. 전달받은 키트 예시나 템플릿을 복사해 고치거나 빈 파일에서 시작해 `gfx/lamp/index.tsx`에 소스를 작성합니다. 허용되는 소스의 범위는 렌더 VM 문서의 받는 소스 규칙을 따릅니다.
2. `edit.json` 최상위 `graphics`에 `job_id`를 비운 채 그래픽 정의를 적습니다.
3. `requests/q07.json`을 작성합니다. `rev`에는 해당 폴더 이름을 넣으므로 Pilot A라면 `"A"`로 지정합니다.

```json
{ "request_id": "q07", "action": "gfx", "rev": "r01", "graphic": "lamp" }
```

4. (**재개 전용**, 사용자 터미널 및 packet 절차) 사용자가 묶음을 내보내 VM에서 렌더링한 뒤 결과물을 검토하고 수락합니다. 아래 예시는 `gfx export`가 작업 번호 `j07`을 발급한 상황입니다. 감독이 작성한 `q07`과는 별개이므로 실제로 발급된 작업 번호를 사용합니다.

```bash
workshop gfx export --run jeju --rev r01 --packet director2 --request q07
# 오프라인 VM에서 렌더한 뒤 결과 파일과 영수증을 가져옵니다.
workshop gfx accept --run jeju --packet director2 --id j07
workshop gfx status --run jeju --id j07
```

5. 수락이 끝나면 감독이 반환된 작업 번호를 정의의 `job_id`에 채우고 컷 안의 `overlays`에 배치한 뒤 `range`로 확인합니다.

```json
{
  "graphics": [
    { "id": "lamp", "engine": "remotion", "entry": "gfx/lamp/index.tsx", "size": [360, 180],
      "frames": 75, "seed": 7, "props": { "blinks": [18, 40] },
      "materials": ["kit-templates-lamp@0123456789ab"], "job_id": "j07" }
  ],
  "overlays": [{ "graphic": "lamp", "in_ms": 1000, "out_ms": 3500, "x": 0.06, "y": 0.12, "w": 0.1875 }]
}
```

`overlays`는 각 컷 내부에 배치합니다. `materials`의 버전 문자열은 예시이므로 실제로 전달받은 `ref` 값을 그대로 적습니다.

| 항목 | 규칙 |
|---|---|
| `engine`, `entry` | `remotion`은 `.tsx`, `hyperframes`는 `.html` 사용. `gfx/그래픽ID/` 바로 아래 단일 파일로 배치 |
| `size`, `frames` | 가로와 세로 모두 16부터 1920x1080까지의 짝수 픽셀, 30fps 기준 1~900프레임 |
| `materials` | 상세 내용까지 전달받은 재료의 `ID@버전`을 최대 8개까지 지정. 재개 전용 전달 규칙에서는 받지 않은 재료를 적으면 멈춤 |
| 시각 | 시작과 끝을 모두 올림해 프레임으로 환산. 1000~3500ms는 30~105프레임이므로 `frames`가 75여야 함. 1프레임짜리 그림만 배치 구간 전체 동안 유지 |
| 자리 | `x`, `y`는 왼쪽 위 기준 좌표, `w`는 전체 화면 폭에 대한 비율. 해당 컷이 보이는 구간 안에만 배치 |

- 호스트 기기에서는 감독의 새 그래픽 코드를 실행하지 않습니다(계약 1.4 포함 모든 계약에 적용합니다). 반환된 영상은 크기, 프레임 수, 투명 채널, 무음 조건이 모두 맞을 때만 재인코딩해 받아들입니다. 계약 1.0~1.3(**재개 전용**)에서는 사용자가 검은 바탕과 흰 바탕 위에서 끝까지 시청한 뒤 수락을 확정합니다.
- **계약 1.4**에서는 같은 Run의 시안과 다른 revision에서 유효한 수락 결과의 `job_id`를 이어 쓸 수 있습니다. 정의(`job_id`와 `note` 제외)와 소스 내용이 같아야 하며 현재 편집 폴더에도 같은 소스가 있어야 합니다. 정의나 소스가 바뀌면 새 `q` 번호로 요청합니다. 같은 번호와 같은 입력으로 다시 요청하면 현재 상태를 반환합니다.
- **계약 1.2~1.3의 packet 절차**에서는 판이나 packet이 달라져도 새 요청이 필요합니다. 같은 packet의 동일한 그림은 수락한 결과를 재사용할 수 있습니다. packet이 달라지면 VM에서 다시 렌더합니다.
- `gfx accept`는 별칭 명령인 `gfx import`로도 실행할 수 있습니다.

| `state` | 뜻 |
|---|---|
| `ready` | 수락이 끝나 편집에 쓸 수 있는 상태. 작품 승인이나 공유 허락과는 별개 |
| `held` | 아직 렌더링이 끝나지 않았거나(`render`) 근거 자료나 재료를 더 쓸 수 없는 상태(`rights`) |
| `failed` | 철회한 그림이거나 철회본과 같은 그림(`revoked`)으로 사용 중단 대상. 계약 1.4에서는 차단된 재료(`materials`)와 렌더링 도중 바뀐 입력(`expired`)도 해당하며 새 요청이 필요함 |
| `unknown` | 보관 기록과 실제 파일이 불일치하는 상태(`record`). 다시 발행하지 말고 원인을 확인 |

계약 1.0~1.3(**재개 전용**)에서는 감독 세션이 그 시점까지 받은 모든 전달본과 재료가 그림의 근거에 포함됩니다. 감독이 원본과 무관하다고 표시해도 제외되지 않으므로 관련 없어 보이는 구간을 철회하더라도 그림을 다시 만들어야 할 수 있습니다. `gfx revoke --run jeju --id j07 --reason 이유`로 철회하면 같은 그림뿐 아니라 그 그림이 들어간 전달본, 판, Master까지 모두 막힙니다.

## 장면 합성

> 형식과 한계는 계약 1.4에도 적용합니다. 동시 장면을 보여 주는 `split`에는 `clock.json`이나 같은 원본에서 나온 두 컷이 필요합니다. packet, 전달, 사용자 터미널 절차, `guard box`, 의무 얼굴 허락은 계약 1.0~1.3의 **재개 전용**입니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다.

장면 합성은 최상위 `composites`에 적습니다. 별도 CLI 명령을 호출하지 않아도 `range`, `pilot`, `preview`, `master` 실행 시 함께 처리합니다. 좌표 상자는 1920x1080 캔버스 기준의 정수 `[x, y, 폭, 높이]`이며 시각은 편집 ms 단위를 사용합니다. 모든 항목에는 `id`, `kind`, `in_ms`, `out_ms`를 반드시 적습니다.

```json
{
  "composites": [
    { "id": "c1", "kind": "behind_person", "clip": "Q01-C01", "title_id": "t01",
      "in_ms": 1000, "out_ms": 3500, "space": "screen", "box": [100, 120, 560, 120] },
    { "id": "c2", "kind": "split", "clips": ["Q02-C01", "Q02-C02"], "in_ms": 5000, "out_ms": 7000,
      "boxes": [[0, 0, 960, 1080], [960, 0, 960, 1080]], "audio_cut_id": "Q02-C01" }
  ]
}
```

위 예시의 `t01`은 동일한 시각 구간에 배치된 `titles` 항목의 `id`이며, `caption_id` 역시 같은 방식으로 자막의 `id`를 가리킵니다. 합성에 연결한 지명과 자막은 기본 위치에 중복해서 그리지 않습니다.

| `kind` | 더 적는 필드 | 지켜야 할 것 |
|---|---|---|
| `behind_person` | `clip`, `space`, `box`, 그리고 `title_id`, `caption_id`, `graphic` 가운데 하나 | `space`는 완성 화면에 고정하는 `screen`이나 컷 화면을 따라가는 `picture`. `picture`의 `box`는 방향과 구도를 맞춘 뒤 확대 적용 전 화면에서 측정하며, 구간 안에 원본 방향이나 기울기가 바뀌면 멈춤. 최대 30초 |
| `follow` | `clip`, `target`, `box`, 위 셋 가운데 하나, 선택 `ease_ms`(0~1000) | `target`은 첫 프레임에서 대상을 감싸는 0~1 비율의 상자. 초기 간격을 유지하며 추적하며 최대 30초 |
| `moving_frame` | `clip`, `keys`(`at_ms`, `box`, `ease`), 선택 `border`(`width` 1~40, `color`) | 첫 `at_ms`는 0이고 상자는 16:9 비율. 상자 바깥은 검은 바탕 |
| `split` | `clips` 두 개, 겹치지 않는 `boxes` 두 개, `audio_cut_id`, 선택 `simultaneous` | 지정한 기준 소리 하나만 연속 재생하고 나머지 칸은 화면만 표시. 넘치는 영역은 가운데를 남겨 자름 |
| `matte_transition` | 순서대로 적은 `clips`(앞, 뒤), `graphic` | 기존 `dissolve` 겹침 구간과 정확히 일치해야 함. 16:9 그래픽의 불투명한 영역부터 다음 컷이 드러남 |

- 지정한 컷이 합성 구간 전체를 덮어야 하며, 지정 외의 다른 컷이나 dissolve가 구간 안에 보이면 멈춥니다. 짧은 컷을 억지로 늘리거나 대사와 소리의 시각을 옮기지 않습니다.
- `split`은 기본적으로 두 화면이 같은 순간이라고 간주합니다. `clock.json`의 오차를 포함해 100ms 이내로 맞아야 하며 사진에는 동시성을 인정하지 않습니다. 서로 다른 시각이라면 `"simultaneous": false`를 적고 같은 순간처럼 꾸미지 않습니다.
- `split`, `moving_frame`, `matte_transition`은 같은 구간에서 다른 합성과 함께 쓸 수 없습니다. `behind_person`과 `follow`는 종류마다 하나씩 겹칠 수 있습니다.
- 지명이나 자막을 합성에 넣을 때는 해당 항목의 시각과 합성 구간이 정확히 같아야 합니다. 글자가 상자를 넘치거나 배치가 화면 바깥으로 나가면 멈춥니다.
- `graphic`에는 앞서 수락된 그림만 사용하며 길이가 합성 구간과 일치해야 합니다. 정지 그림은 `behind_person`과 `follow`에만 허용합니다.
- 화면 일부만 가리는 `mask`가 적용된 구간에는 `moving_frame`과 `split`을 쓰지 못합니다. 화면을 이동하면 가림 면이 대상을 놓칠 수 있기 때문입니다. 계약 1.0~1.3(**재개 전용**)에서는 사용자가 `guard box`로 원본에 가림을 지정하거나, 선택 효과라면 해당 합성을 제외합니다.
- 사람 윤곽이나 추적 대상을 놓치면 추측해 채우지 않고 해당 시각을 알리며 멈춥니다. 윤곽은 보호 가림을 대신하지 못합니다.
- 선택 효과에 문제가 생기면 감독이 구간을 줄이거나 고정 배치로 바꾸거나 효과를 뺍니다. **Brief의 필수 효과는 임의로 제외하거나 변경하지 않습니다.** 해당 구간의 작업을 멈추고 구간과 원인을 보고한 뒤 사용자의 결정을 기다립니다.

계약 1.0~1.3(**재개 전용**)에서는 두 컷이 함께 보일 때 양쪽 모두의 화면과 얼굴 허락이 필요합니다. 계약 1.4에는 모드, 허락, 해제, 의무 얼굴 승인이 없습니다. 윤곽과 추적 데이터는 `private/`에만 보관하고 세션에 돌려주지 않습니다. `timeline.json`에는 합성의 `id`, 종류, 프레임, 사용한 그림의 번호, 층의 `shown_pts`만 남깁니다.

## 재료 목록

> 재료의 종류와 키트 예시는 계약 1.4에도 적용합니다. 계약 1.4에서는 `--packet`을 쓰지 않으며 `browse`, `find`, `give`가 항목을 바로 돌려줍니다. 전달 단계가 없으므로 `withdraw`는 사용할 수 없습니다. 아래의 전달 규칙은 계약 1.0~1.3의 **재개 전용**입니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다.

`catalog` 명령은 로컬 기기의 재료(M01~M07), 제작 키트, 보관한 템플릿, 스킬 지침, 참고 카드를 조회하고 선택하는 데 사용합니다. 계약 1.0~1.3(**재개 전용**)에서는 사용자가 고른 항목만 감독의 packet에 전달합니다. `--run`은 반드시 `catalog` 바로 뒤에 적습니다.

```bash
workshop catalog --run jeju browse --word place --word quiet
workshop catalog --run jeju browse --word 침묵 --cards
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
workshop catalog --run jeju find --packet director2 --word quiet
```

| 명령 | 하는 일 |
|---|---|
| `browse` | 목록과 상태 조회(재개 전용 전달 절차에서는 사용자 실행). `--kind`(`material`, `kit`, `kept`, `skill`, `card`), `--engine`, `--detail` 지원. 카드는 `--word`가 필수이며 최대 세 장 반환 |
| `give` | 계약 1.4에서는 `--packet` 없이 항목을 바로 반환하며, 재개 전용 계약에서는 사용자가 고른 항목을 전달. `--detail`을 붙여야 수정 가능한 소스를 받고 `materials`에 기재 가능 |
| `find` | 계약 1.4에서는 `--packet` 없이 항목을 직접 검색. 재개 전용 계약에서는 이미 전달한 항목 안에서만 검색하며 새 전달을 만들지 않음 |
| `withdraw` | **재개 전용**(계약 1.4 사용 불가). `--delivery C0001 --reason 이유`로 전달 하나를 철회 |
| `draft`, `keep` | 사용자가 승인 2를 마친 판의 그림을 템플릿으로 추출해 보관 |
| `retire`, `revoke` | `ID@버전` 하나의 새 사용을 막거나(`retire`) 이미 만든 판과 Master까지 차단(`revoke`). 로컬 기기의 모든 Run에 영구 적용되므로 영향 범위를 읽고 `ID@버전`을 직접 그대로 입력해 확정 |

계약 1.0~1.3(**재개 전용**)에서는 감독 packet에만 전달하며 비교 후보, Audience, 감독 외 packet에는 전달하지 않습니다. 목록 전달은 원본 미디어를 쓸 수 있는 권한 범위를 넓히지 않습니다. 기기에 개인 재료나 참고 카드가 없으면 `absent` 상태로 표시되며, 제작 키트와 새로 그리기는 그대로 사용할 수 있습니다.

키트 예시는 `workshop/kit/templates/` 아래에 있습니다. Remotion용은 `type`, `frame`, `vertical`, `mark`, `time`, `place`, `lamp`, `route`, `split`, `matte`이며 HyperFrames용은 `ripple`입니다. 크기, 길이, 수정 가능한 값, 건너뛸 기준은 `kit/templates.json`에서 확인합니다.

### 다음 작품에 보관하기

만든 그림은 기본적으로 해당 작품에만 묶여 있습니다. 다른 작품에서 다시 쓰려면 승인 2 이후 사용자가 `catalog draft`로 초안을 꺼내 작품 고유의 문구와 수치를 제거한 뒤, `catalog keep`으로 버전과 사용 범위를 지정해 별도로 승인합니다. 원본 영상, 대사, 지명, 추적 정보는 보관 대상에서 제외하며, 다음 작품에서는 새로 렌더링해 사용합니다(재개 전용 계약에서는 새로 전달합니다). 세부 절차와 중단 조건은 편집 재료 문서의 다음 작품을 위해 보관하기 기준을 따릅니다.

## 이전 작업과 호환성

기록된 계약에 따라 이어 갑니다. 도구의 공통 요구 사항은 1.4에도 적용합니다. 새 작품에는 예전 허락 절차를 적용하지 않습니다.

## 보호 계약

> **계약 1.1~1.3 재개 전용** · 원래 버전, `mode`와 `owner`를 유지합니다. 계약 1.4는 [v1.4 제작](#v14-제작), 새 작품은 [계약 1.5](BALANCED.ko.md)를 따릅니다.

계약 1.3 Run의 `run.json`에는 다음과 같은 Workshop 필드가 기록됩니다. `mode`에는 `protected` 또는 시작 시 사용자가 공유 위험을 수락하고 선택한 [`personal`](#personal)이 들어갑니다. 모드가 누락되었거나 알 수 없는 값이 들어 있거나 서로 다른 모드의 기록이 섞여 있으면 즉시 중단합니다.

```json
{
  "run": "jeju",
  "skill_version": "1.3.0",
  "workflow": "v7",
  "workshop_contract": "1.3",
  "mode": "protected",
  "engine": "5",
  "owner": "Coordinator 세션",
  "director": "",
  "attempts": [],
  "approvals": []
}
```

`run`, 네 개의 버전 필드(`skill_version`, `workflow`, `workshop_contract`, `engine`), `mode`, `owner`는 끝까지 변경하지 않습니다. `owner`에는 해당 Run을 시작한 Coordinator의 실제 세션 ID를 넣습니다. Workshop은 모드별 기록을 검증한 뒤 최초 `owner`, 계약, 모드를 `private/contract.json`에 봉인합니다. 진행 과정에서 `director`, `attempts`, `approvals`는 `owner`가 갱신합니다. 감독은 지명 시점이나 승인 1에서 선택한 뒤에 실제 세션 ID로 기록하며, 그래픽, 글자 스타일, 장면 합성, 재료 전달은 이 세션에만 허용됩니다.

모든 Run 명령은 먼저 `run`과 네 개의 버전 필드를 확인합니다. 하나라도 없거나 일치하지 않으면 멈추며, 계약을 높이거나 낮추어 진행하지 않습니다. 이전 버전으로 시작한 Run은 [원래 계약](#앞선-계약의-run-이어-가기)대로만 이어 갑니다.

### 세션 확인

> **적용 범위:** 계약 1.4에서는 `start`가 이 확인을 수행합니다. 아래 절차는 계약 1.3 Run을 재개할 때만 적용됩니다.

계약 1.3 Run을 재개할 때는 Orca의 현재 채팅, 프로젝트, 실제 Coordinator 설정 `gpt-6.3-astra xhigh`를 확인합니다. 값이 비어 있을 때만 해당 세션의 권한이 있는 호스트에서 `.venv/bin/python -m workshop session`을 실행합니다. 이 명령은 인자나 Run을 받지 않으며 현재 Codex 스레드의 열린 턴 메타데이터만 조회합니다. Orca 세션 ID와 Codex 스레드 ID를 구분하고 출처, 프로젝트, 턴, 모델, effort를 대조합니다. 값이 충돌하거나 확인되지 않으면 중단합니다. 실행 인자나 이전 턴으로 값을 추정해 채우지 않으며, 모델에 홈 디렉터리 접근 권한을 주거나 이 결과를 다른 역할 증명에 사용하지 않습니다.

### 실작 허용 기록부터 적습니다

> **재개 전용, Protected 및 계약 1.2 Run.** 계약 1.4에는 적용하지 않습니다.

Protected와 계약 1.2 Run은 역할별 실제 격리를 확인하고 사용자가 직접 `private/boundary.json`을 작성해야 작업을 시작할 수 있습니다. 기록 형식, 작성 가능 시점, 중단 조건은 작업공간 문서의 실작 허용 기록 안내를 따릅니다. 거절, 미결정, 확인 불가 상태에서는 모두 작업을 멈춥니다. 보호 추가, 철회, 상태 확인 등 일부 명령을 제외한 모든 명령은 실행 시 이 파일을 다시 읽습니다. 기록을 작성한다고 격리가 생기지는 않으며, Orca가 역할별 격리를 강제할 수 있는지도 아직 확인되지 않았습니다.

작업공간 문서의 기록 작성 예시를 기준으로 실제 세션마다 한 줄씩 작성합니다. Coordinator 세션은 `owner`와 일치해야 합니다. Run 수준에는 `permission`, `workshop`, `tools`를, 역할별로는 `files`, `network`, `continuity`를 기재하며 각 항목에 상태(`state`), 근거(`basis`), 확인 시각(`at`)을 채웁니다. 읽기 전용 입력, 배정 폴더에만 쓰기, 비공개 파일 차단, 허가된 모델 연결, 동일 세션 재개 여부를 실제 설정에서 확인합니다. 모든 항목이 `allowed`여야 통과하며, 사용자 소유 파일의 권한은 `600`으로 둡니다.

### 누가 무엇을 열 수 있나

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에는 적용하지 않습니다.

| 대상 | 열 수 있는 것 |
| --- | --- |
| 모든 모델 세션 (Coordinator 포함) | 자기 요청과 packet, 자기에게 해제된 사본, 배정받은 편집 입력(`story.md`, `edit.json`, 감독의 `gfx/`와 `requests/` 등), 자신이 관리하는 Run 기록 |
| 사용자와 로컬 Workshop | 원본, `input/`, `cache/`, `private/` 전체(미리보기, 프레임 표, 동결본, `range`, 중립본, 그래픽 결과 포함), `workshop/materials/`, 원래 파일 이름과 경로 |
| 렌더 VM | 그래픽 묶음 하나(소스, 사용 키트, 크기와 길이, `props`)와 빈 출력 폴더 하나 |

`pilot/`과 `revisions/`는 모델 세션이 수정할 수 있으므로 신뢰하지 않습니다. Workshop은 이 폴더들에서 입력만 읽으며 **결과는 하나도 쓰지 않습니다.** 생성한 결과물은 전부 `private/`에 저장하고, 그중 해제와 전달을 마친 사본만 packet으로 내보냅니다. 감독 본인이 만든 미리보기에도 똑같이 적용됩니다.

Protected에서는 세션 실행 환경이 이 경계를 강제해야 합니다. Workshop은 모델 세션이 직접 닿지 못하는 위치에서 실행하며, 일반 요청에는 번호, 상태, 정리된 오류만 돌려줍니다. [승인에 필요한 정보](#승인과-출력)는 사용자가 별도로 전달합니다. 경계를 강제할 수 없는 역할이 있으면 미디어를 열기 전에 중단합니다. 사용자의 허락이 격리를 대신하지 않으며, `guard packet` 역시 이미 적용된 차단 방식을 사용자가 확인해 기록하는 절차일 뿐 격리를 만들지 않습니다.

### 명령을 실행하는 사람

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에는 적용하지 않습니다.

| 실행 | 명령 |
| --- | --- |
| 사용자가 자신의 터미널에서 직접 | Personal의 `ingest`, `personal approve`, `personal stop`과 공통 `guard review`, `guard speech`, `guard exempt`, `guard clear`, `guard packet`, `guard grant`, `note`, `play`, `--play`, `gfx export`, `gfx accept`, `catalog browse`, `catalog give`, `catalog draft`, `catalog keep`, `catalog retire`, `catalog revoke` |
| 보호를 푸는 쪽일 때만 사용자 확인 | `guard lift` |
| 직접 그린 그림을 작성 세션 밖에 전달할 때만 사용자 확인 | Protected의 `guard release`, Personal의 `personal share` |
| 역할의 요청을 받은 로컬 Workshop | 나머지 전체(`master`는 Coordinator 요청만 받습니다) |

확인 문구는 사용자만 자기 터미널에서 입력합니다. Personal에서는 Coordinator가 [승인 범위의 로컬 명령](#personal)만 호출할 수 있으며, 응답은 번호, 상태, 정리된 오류로 제한됩니다. 계약 1.3에서 수동 `guard packet`, `grant`, `release`, `deliver` 절차는 Protected에서만 사용합니다.

## 제작 순서

> **재개 전용, 계약 1.1~1.3.** [철회와 노출](#철회와-노출)까지의 하위 절도 기존 계약 재개에 해당합니다(단, 관찰본 만들기 절의 기본 명령은 계약 1.4에서도 사용합니다). Skill 1.4.0으로 시작한 작품은 그 버전으로 이어 갑니다. 새 계약 1.4 작품은 [Pilot부터 Master까지](#pilot부터-master까지)를 따릅니다. 계약 1.4에는 모드, 허락·해제, 강제 얼굴 확인, 실제 재생 요건, 호스트의 새 그래픽 코드가 없으며, `ingest`, `personal`, `guard`, `play`, `--faces`, `--silent`, `--slot`은 앞선 계약 1.0~1.3에만 존재합니다.

아래 명령에서 `workshop`은 `.venv/bin/python -m workshop`의 줄임 표기입니다. 실행 시 실제 경로로 풀어 입력하십시오. 명령이 성공하면 JSON을 반환하며, 결과물은 파일 경로 대신 `P0001` 같은 번호로 표시합니다.

| 단계 | Workshop에서 하는 일 | 넘어가는 조건 |
|---|---|---|
| 1. Brief | 없음. 미디어를 열지 않음 | 범위, 주인공, 음성, 모델별 허락, 모드, 필수·선택 효과를 합의하고 모드별 시작 조건을 확인함 |
| 2. Ingest | `ingest`, `list`, `guard scan`, 직접 검토 또는 Personal 목록 승인 | 등록 실패를 해결하고 사용자가 범위를 확인함 |
| 3. Discover | `proxy`, `view`, `transcribe`, `place`, `orient`, `clock`, `note` | 맡은 해제본을 실제로 시청하고 청취함 |
| 4. Story | `note`로 이야기 등록 | Pilot 방향을 확정함 |
| 5. Pilot | `pilot`, 비교 시 `neutral`. 지정 감독은 `catalog`, `gfx` 포함 | 승인 1 완료 |
| 6. Edit | `range`, `cue`, `preview`, 필요 시 `catalog`, `gfx` | 허용된 모든 영상과 사진의 방향을 확정하고 전체 구성을 연결함 |
| 7. Polish | 새 revision에서 `range`, `gfx`, `preview` 실행 | 감독이 전체 해제본을 시청하고 청취함 |
| 8. Review | 해제 및 전달을 마친 미리보기 | 승인 2 완료 |
| 9. Master | `master` 및 사용자의 `play` | 사용자가 해당 파일을 끝까지 본 뒤 승인 3 완료 |

### Personal

> **재개 전용, `mode`가 `personal`로 기록된 계약 1.3 Run.** 계약 1.4에는 모드가 없습니다. `personal start`는 닫혀 있어 항상 중단되므로 나머지 명령으로 이어 갑니다.

직접 촬영한 자료를 신뢰할 수 있는 기기에서 작업할 때 쓰는 모드입니다. 같은 계정의 다른 프로세스가 원본, 비공개 파일, 다른 역할의 작업물에 접근할 수 있습니다. 전송 목적지 제한, 완전한 블라인드 검토, 이미 보낸 자료의 회수는 보장하지 못합니다. 진행 중 모드는 바꿀 수 없습니다.

**사용자**는 자신의 터미널에서 Run, 소유자, 공유 접근 위험을 확인한 뒤 허락한 경로만 직접 적어 등록합니다. 시작 시 남긴 동의는 `private/personal.json`에 유지됩니다. `boundary.json`은 만들지 않습니다. 등록만으로는 모델 전송이 허용되지 않습니다.

```bash
workshop ingest --run jeju --version v1 input/day1
```

**Coordinator**는 `workshop guard scan --run jeju --no-speech`를 실행해 전사 없이 추적합니다. [등록과 첫 확인](#등록과-첫-확인)의 실패 처리와 정밀 추적 규칙도 그대로 따릅니다. 실제 번호와 버전으로 `work/film-flow/jeju/personal.json`에 제안을 작성합니다. 아래 예시는 후보 한 명의 범위만 나타냅니다.

```json
{"roles":[{"slot":"one","role":"candidate","model":"gpt-6.3-astra xhigh",
 "purpose":"pilot","output":"pilot/A","kinds":["view","pilot"],
 "sources":[{"source":"S001","version":"v1","picture":[[0,12000]],"sound":[[3000,5000]]}]}]}
```

- 처음 제안할 때 필요한 역할을 한데 묶습니다. 이후 제안에는 새 slot만 추가합니다. 한 번 사용한 이름은 철회 후에도 다시 쓰지 않습니다. `slot`이 packet 이름이 됩니다. `model`에는 Film Flow 모델 ID와 명명된 effort 사이에 공백 하나를 넣습니다.
- `role`에 맞는 `kinds`는 아래 표에서 선택합니다. `output`은 후보와 감독만 폴더 하나씩 지정합니다. 후보는 `pilot/A` 같은 Pilot 폴더 하나를, 감독은 Pilot 하나 또는 `revisions/r01` 같은 판 폴더 하나를 맡습니다.
- `sources`는 원본 판마다 항목 하나씩 적습니다. `picture`와 `sound`는 생략하거나 `[]`이면 허용 없음, `"all"`이면 해당 판 스트림 전체, 구간 목록이면 시작 포함·끝 제외 정수 ms입니다. 최소 한 스트림은 허용해야 합니다. `faces`의 기본값은 `hidden`입니다. `protagonist`를 적더라도 사용자가 터미널에서 `guard exempt`로 따로 정한 예외만 열립니다.

| `role` | `kinds` |
| --- | --- |
| `coordinator` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `neutral` |
| `scout` | `proxy`, `view`, `still`, `transcript` |
| `close_look` | `view`, `still` |
| `candidate` | `view`, `still`, `pilot`, `range` |
| `director` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline` |
| `audience` | `preview` |

**사용자**는 자신의 터미널에서 `workshop personal approve --run jeju`를 실행해 실제 모델 전송 목록을 검토합니다. Workshop은 원본 버전과 해시를 고정합니다. 검토 도중 내용이 달라지면 다시 확인해야 합니다. 승인 시 정상적으로 추적해 가린 화면과 지정한 소리만 열립니다. 미추적·불확실한 화면, 보류, 수동 가림, 음소거는 그대로 유지됩니다. 자동 탐지는 얼굴, 문서, 민감한 발언을 놓칠 수 있습니다. 목록 승인을 전체 시청으로 기록하지 않습니다. 직접 검토할 때는 `guard review`와 `guard clear`를 사용합니다. 메모, 재료, 그림, 템플릿 보관도 별도의 사용자 확인이 필요합니다.

**Coordinator**는 중립적인 대기 요청으로 작업을 시작합니다. 실제 Orca 세션, Dispatch, 적용 모델과 effort를 대조한 뒤 slot 하나에 세션 하나만 연결합니다. Workshop은 전달된 값의 일관성만 검사합니다. Coordinator 본인은 `--dispatch` 없이 owner 세션에 연결합니다. 담당 감독은 `run.json`에 적힌 `director` 세션과 일치해야 합니다. 승인 1 뒤에는 같은 세션에 본편용 감독 slot을 새로 연결합니다. 아래 예시는 후보에게 무음 12초를 제공하는 흐름입니다. 실제 ID로 바꾸어 실행하십시오. 소리가 필요하면 3000~5000ms 구간만 따로 요청합니다.

```bash
workshop personal bind --run jeju --slot one --session SID --dispatch DID --model 'gpt-6.3-astra xhigh'
workshop view --run jeju --source S001 --version v1 --from-ms 0 --to-ms 12000 --slot one --silent
workshop personal share --run jeju --slot one --product P0001
```

Personal 모드에서 역할별 범위가 다르면 `proxy`, `view`, `transcribe`에 `--slot`을 지정합니다. 위 예시에서 `--silent`만 제외하면 12초 구간 가운데 허락된 3~5초의 소리만 포함합니다. `--slot`을 생략하면 로컬에서 열 수 있는 전체 범위로 생성되며, 역할 허락을 넘는 파일은 전달 단계에서 거절됩니다.

**감독 선택과 교체** · 승인 1은 `approvals`에 정수 `approval` 1, 선택한 원본 Pilot 결과물 번호 `pilot`, 사용자의 `text`, 시간대가 포함된 `at`으로 기록합니다. 중립 사본으로 비교했다면 대응표에서 원래 번호를 찾아 적습니다. 본편 작업은 해당 Pilot을 만든 세션에 그대로 맡깁니다. 다른 세션으로 교체할 때는 기존 허락을 먼저 철회하고 새 허락을 받아야 합니다. `transfers`에는 `role`에 `director`, `pilot`에 해당 번호, `from`과 `to`에 교체 전후 세션을 기록하고 교체를 승인한 `text`, `at`, 방향 결정 `direction`을 남깁니다. `keep`이면 새 판에서 승인 2를 다시 받습니다. `restart`이면 새 Pilot으로 승인 1부터 다시 진행합니다. 기존 승인과 교체 기록은 삭제하거나 덮어쓰지 않습니다.

**관객** · 감독이 전체를 시청하고 Review 단계로 올릴 때 새 세션에 배정합니다. 이때 감독에게 전달된 최신 전체 시사본 한 판이 고정됩니다. 다시 시청시키려면 별도 호출 승인, 새 세션, 해당 `preview` 결과물 번호를 명시한 새 관객 slot 승인이 필요합니다.

확인이 끝난 전달본만 사용합니다. 파생 결과물은 해당 slot의 종류와 모든 기여 원본의 판, 해시, 구간, 화면·소리, 얼굴 허락 조건을 충족해야 합니다. Audience에는 처음 확보한 안전한 전체 시사본 한 판만 전달합니다. 새 그림이 포함되어 확인이 필요하면 사용자가 끝까지 시청한 뒤 터미널에서 동일한 `personal share`를 실행합니다. Master는 자동으로 전달하지 않습니다. Personal에서는 `guard packet`, `guard grant`, `guard release`, `guard deliver`를 거부합니다.

**재개와 철회** · 상태 조회에서 실제 승인 ID를 확인합니다. 두 번째 명령은 사용자가 해당 허락을 철회할 때만 실행하고, 마지막 명령은 작품 전체를 종료할 때만 실행합니다.

```bash
workshop guard status --run jeju
workshop guard revoke --run jeju --id A0001 --reason withdrawn
workshop personal stop --run jeju
```

`slots`에 적힌 `approval`이 철회 대상 ID입니다. `placed`로 표시된 전달 `L`은 `active`와 해당 전달의 `reusable`이 모두 참이고 현재 Orca 배정이 일치할 때만 재사용합니다. 종료 후에는 원본 해시를 다시 계산하지 않습니다. 해제 `R`만 확인된 상태라면 동일한 `share` 명령으로 이어 갑니다. 복사 `V`만 남은 경우 상태 조회 시 격리합니다. 불확실한 상태, 노출, 해시 변경, 철회는 재시도하지 말고 ID와 사유를 보고합니다. 수신자를 교체하기 전에 기존 허락을 철회하고, 범위 변경은 새 slot으로 승인받습니다. 철회한 허락과 그 파생물은 복구하지 않습니다. 중단하거나 승인 3을 마치면 제작과 전달을 닫고 상태 조회와 철회 기능만 유지하며 기존 납품물은 보존합니다.

### 등록과 첫 확인

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에서는 [`start`](#작품-시작하기)로 촬영분을 열며 `ingest`와 `guard` 명령은 사용하지 않습니다.

```bash
workshop ingest --run jeju --version "card copy 1" input/day2
workshop list --run jeju
workshop guard scan --run jeju
workshop guard status --run jeju
```

- Protected 모드에서 경로를 생략하면 `input/` 전체를 등록합니다. 파일이 바뀌었다면 새 버전 이름을 붙이고, 경로까지 변경되었다면 `--id S001`을 함께 지정합니다.
- 항목 하나라도 실패하면 명령 전체가 실패로 종료됩니다. 성공한 파일은 등록 상태를 유지하며, 실패 항목에는 `F001` 같은 번호와 사유가 기록됩니다. 실제 파일 경로는 `private/paths.json`에만 저장됩니다.
- 회전 메타데이터가 서로 충돌하거나 비스듬하면 방향 미확정 상태로 등록합니다. 스트림 시작·종료 시각을 알 수 없으면 임의로 추정하지 않고 등록을 보류합니다.
- `sources.json`은 번호 목록이며 기준 데이터는 `private/paths.json`입니다. 목록이 누락되거나 일부만 남으면 다음 명령 실행 시 기준 표에서 복구합니다. 두 파일의 내용이 어긋나거나 목록은 있는데 기준 표가 없으면 실행을 중단합니다. S001부터 다시 매기지 않으므로 목록을 직접 수정하지 말고 owner가 백업에서 `paths.json`을 복구해야 합니다. 두 파일이 모두 비어 있는 새 Run은 정상적으로 등록을 시작합니다.
- `guard scan`은 네 직각 방향에서 사람을 탐지하고 전사를 준비합니다. 초기 상태에서는 모든 사람을 가리고 전체 구간을 보류합니다. `--again`은 기존 보호를 줄이지 않으면서 새 보호를 덧붙입니다. `--no-speech`는 전사를 생략합니다.
- `guard scan --source S001 --from-ms 0 --to-ms 42000 --fine`은 선택한 구간을 축소 없이 원본 해상도로 재탐색합니다. 이전 탐색에서 사람이 나오지 않은 구간에도 적용할 수 있습니다. 먼 얼굴이나 반사가 예상되는 구간, 긴 변이 1920을 넘는 원본에서 전달할 구간은 **첫 해제 전에** 실행합니다. 전달 후 정밀 추적에서 위치가 달라지면 해당 전달본을 회수하고, 이를 바탕으로 만든 Pilot, 미리보기, Master까지 모두 차단합니다.

**`pairwise-v1` 도입 이전에 시작한 v1.1 Run**에서는 기존 기록에 `pairwise-v1`이 없을 경우 해당 화면과 기존 화면 결과물이 보류됩니다. `guard scan`을 다시 실행하면 예전 사람 번호와 정밀 추적 범위를 버리고 새 번호로 처음부터 탐지합니다. 수동 가림과 이력은 유지됩니다. 사용자는 `guard review`로 화면을 다시 확인하고 필요한 예외를 새 번호에 지정한 뒤 `guard clear`로 보류를 해제합니다. 모델용 사본을 새로 만들어 해제·전달해야 하며, 기존 동결본에서 Master로 진행하려면 새 revision에서 미리보기를 다시 만들고 승인 2를 재취득합니다.

아래 예시는 사용자가 터미널에서 개별 결정을 내리는 과정입니다. 실제 사람 번호와 구간을 확인한 뒤 예외와 음소거를 하나씩 적용합니다. 구간을 생략한 `guard clear`는 원본 전체를 보고 들었을 때만 실행하십시오.

```bash
workshop guard review --run jeju --source S001
workshop guard exempt --run jeju --source S001 --track T0003 --from-ms 0 --to-ms 42000
workshop guard mute --run jeju --source S001 --from-ms 51200 --to-ms 52400 --reason "주소를 말함"
workshop guard review --run jeju --source S001 --veiled
workshop guard clear --run jeju --source S001
```

`guard review`는 가리지 않은 원본에 사람 번호, 눈금, 원본 ms를 겹쳐 이 기기에서만 재생합니다. `--veiled`는 가림 처리된 화면을, `--full`은 축소하지 않은 원본 해상도를 표시합니다. 초록 원은 현재 드러나는 사람, 노란 원은 가려진 사람, 빨간 원은 놓쳤거나 구분이 어려운 사람을 뜻합니다. 방향이 전환되는 원본은 구간별로 나누어 재생하며, 좌표를 쓰는 `box`와 `circle`도 해당 구간 내부에만 지정합니다. 이 검토용 파일은 결과물로 등록되지 않으므로 해제할 수 없습니다.

### 보호 결정

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에서는 [얼굴 가림](#얼굴-가림)이나 컷의 `protection`을 사용합니다.

| 명령 | 하는 일 |
|---|---|
| `guard tracks --source S` | 사람 번호와 등장 시각 조회 |
| `guard speech --source S` | 가리지 않은 전사를 사용자 터미널에 출력 |
| `guard exempt --source S --track T [구간] [--skin]` | 주인공 얼굴 노출 허용. `--skin`은 피부 보정까지 허용 |
| `guard clear --source S [구간] [--media picture\|sound]` | 끝까지 검토한 구간의 보류 해제 |
| `guard hold --source S [구간] [--media …] --reason 글` | 구간을 다시 보류 상태로 전환 |
| `guard mute --source S 구간 --reason 글` | 모든 쓰임에서 해당 원본 구간의 소리 제거 |
| `guard box --source S [구간] --area X Y W H --reason 글` | 문서나 화면 같은 특정 영역을 검게 가림 |
| `guard circle --source S --key MS,X,Y,R --reason 글` | 놓친 사람 위치에 원 배치. 점이 여럿이면 사이를 보간하고 하나면 1초간 유지하되 원본 끝을 넘지 않음. `R`은 0 초과 필수 |
| `guard lift --decision D0001 --reason 글` | 앞선 결정 하나를 철회 |

`[구간]`에는 `--from-ms`와 `--to-ms`를 쓰며, 생략하면 원본 전체가 대상이 됩니다. 좌표는 검토 화면 눈금 기준 0~1 비율이고 `R`은 화면 너비 대비 비율입니다. 점이 하나인 `circle`이라도 유지 구간 안에서 방향이 바뀌면 멈추므로 방향 전환 전후에 점을 두 개씩 따로 찍어야 합니다.

- 모든 결정은 `private/guard.json`에 추가만 합니다. 더 엄격한 결정은 즉시 반영되며 기준에 맞지 않는 전달본을 격리합니다. 재탐색 시에도 원본별로 새 판단을 기록한 직후 관련 사본부터 회수한 다음 전사와 다음 원본 처리를 진행합니다.
- 같은 인물이 다시 등장하거나 두 사람이 교차하면 새 번호가 부여되고 다시 가려집니다. 닮았다는 이유로 기존 예외를 이어 주지 않습니다.
- 재탐색에서 한 번호 안에 인물이 바뀐 정황이 보이면 **앞뒤 구간 모두 새 번호**가 부여됩니다. 기존 예외는 어느 쪽에도 승계되지 않으므로 사용자가 `guard review`로 확인한 뒤 `guard exempt`를 다시 설정해야 합니다. 사라진 번호는 재사용하지 않습니다.
- 동시에 따로 탐지된 두 얼굴은 거리가 가까워도 합치지 않고 모두 가립니다. 여러 방향에서 찾은 후보도 모든 쌍이 직접 일치할 때만 병합합니다. 잘린 조각 하나가 서로 다른 두 얼굴에 걸쳐 있으면 전체를 보류합니다.
- 놓친 프레임과 인물이 겹쳐 불명확한 프레임에는 예외가 적용되지 않습니다. 화면 가장자리에서 놓친 인물도 원이 화면에 걸쳐 있으면 나간 것으로 보지 않습니다. 해당 구간은 `status`의 `check_ms`에 사유와 함께 표시되며 사용자가 확인할 때까지 보류됩니다. 확인을 마친 구간은 같은 사유로 다시 보류되지 않으나, 새 인물이 나타나거나 번호가 갈라지면 다시 보류됩니다.
- 다른 사람의 원이 주인공 얼굴에 닿으면 그 구간 동안 주인공도 함께 가립니다.
- 얼굴 예외는 목소리, 문서, 같은 화면의 다른 사람에게 적용되지 않습니다.
- `mute`는 `clock.json`에서 동시각으로 확인된 다른 녹음에도 오차 범위만큼 넓혀 적용되며, 전사와 자막에서도 해당 발화를 제거합니다.
- Pilot, `range`, `preview` 생성 시 사용된 구간을 원본 해상도로 다시 추적합니다. 새 인물이 발견되면 해당 구간이 다시 보류되어 `guard review`와 `guard clear`를 한 번 더 거쳐야 할 수 있습니다.

### 관찰본 만들기

> **계약 1.4와 재개하는 계약 1.1~1.3에 함께 적용합니다.** `proxy`, `view`, `transcribe`, `pts` 기본 명령과 사진의 JPEG 단일 출력은 계약 1.4에서도 그대로 동작합니다. 계약 1.4에는 `--faces`와 `--silent` 옵션이 없으며(앞선 계약 1.0~1.3 전용입니다), 보류, 음소거, 해제, 강제 얼굴 확인도 적용하지 않습니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다.

```bash
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 123000 --to-ms 131000 --faces protagonist
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 123000
```

사진 원본은 JPEG 한 장으로 생성됩니다. **재개 전용(계약 1.1~1.3):** 보류 구간 화면은 검게 처리하고 보류되거나 지운 소리는 무음으로 채우며 남은 보류 구간을 함께 보고합니다. `--faces protagonist`를 붙여야 예외 처리한 얼굴이 보이고, `--silent`를 붙이면 소리를 뺍니다. 전사에서는 지운 말과 보류 구간의 단어를 앞뒤 150ms 여유를 두고 제외합니다.

### 허락, 해제, 전달

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에서는 [`task`](#작업-배정과-기록)로 작업을 배정하며, `guard` 명령과 모드, 허락·해제 절차를 사용하지 않습니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다.

아래 명령과 승인 1 뒤의 갱신 절차는 Protected 모드 기준입니다. [Personal](#personal)에서는 `bind`와 `share`를 사용합니다. 모델이 파일을 받으려면 네 단계를 모두 통과해야 합니다.

```bash
workshop guard packet --run jeju --name director1 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "Discover부터 Pilot" --output pilot/A \
  --boundary "실행 환경에서 이 세션이 닿을 폴더를 제한한 실제 방법"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "Discover부터 Pilot" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind pilot --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0001
workshop guard deliver --run jeju --release R0001 --packet director1
```

이 구성은 지정된 감독에게 Pilot 단계까지만 권한을 부여합니다. `S002`는 사진이므로 해제를 위해 `--kind still`이 필요합니다. 감독이 이미 정해졌더라도 이 packet에 `revisions`를 함께 배정하지 않습니다. 본편 권한은 [승인 1 뒤에](#승인-1-뒤에-본편-권한을-새로-줍니다) 새로 발급합니다.

1. **받는 사람 지정**은 사용자가 고유한 packet 이름 하나를 역할, 모델, 세션, 목적 하나에 묶고 실제 격리 적용을 확인하는 절차입니다. `--output`에는 지금 맡길 출력 폴더(`pilot/A`나 `revisions/r01`) 하나만 적고 앞으로 만들 판은 미리 맡기지 않습니다. 첫 전달 전에 마쳐야 하며 이후 수정할 수 없고, 한 번 쓴 이름은 재사용하지 않습니다.
2. **허락**은 사용자가 역할, 실제 모델, 세션, 목적, 자료 종류, 원본, 구간, 얼굴 공개 범위를 정하는 절차입니다. `--kind`에는 `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline`, `neutral`, `master`를 지정합니다. `--source all`은 실행 시점에 등록된 원본 전체를 가리킵니다.
3. **해제**는 허락 범위 안에서 파일 하나와 그 해시, 분석 버전을 수신자 한 명에게 묶는 절차입니다. 여러 허락을 합쳐 범위를 채울 때는 해당 `--grant`를 모두 명시해야 하며, 적지 않은 허락은 이름이 같아도 근거로 인정하지 않습니다. 화면과 소리가 없는 지명 요약을 포함해 파일에 기여한 모든 원본이 허락에 들어 있어야 합니다.
4. **전달**은 해시를 다시 검증한 사본을 `packets/PACKET/R0001.확장자` 경로에 배치하는 절차입니다. 해제의 역할, 모델, 세션, 목적이 packet과 완전히 일치해야 하며, 해제 하나당 전달은 한 번만 허용됩니다.

계약 1.2와 1.3 Protected 모드의 `guard packet`은 판별 담당자가 섞이지 않도록 `--output` 입력을 엄격히 제한합니다.

| 적은 값 | 결과 |
|---|---|
| `--output pilot/A` | 허용 |
| `--output revisions/r01` | `--role director`이고 `--session`이 `run.json`의 `director`와 일치할 때만 허용 |
| `--output pilot/A --output revisions/r01`, `--output revisions/r01 --output revisions/r02` | 거절. packet 하나에 폴더 하나만 가능 |
| `--output revisions` | 거절. 앞으로 만들 판까지 포괄 배정됨 |
| 거두지 않은 packet이 이미 맡은 폴더 | 거절. 수신자가 같아도 불가 |
| 적지 않음 | 허용. Audience처럼 편집 폴더를 쓰지 않는 packet |

- 같은 판에 자료를 더 주려면 packet을 새로 만들지 말고 처음과 같은 목적으로 허락, 해제, 전달을 추가합니다.
- 이 명령은 승인 1 여부를 검사하지 않습니다. 감독을 미리 지정한 Run에서도 `revisions/r01` 배정은 사용자의 승인 1 이후에만 진행합니다.

해제와 전달을 실행할 때마다 최신 철회, 보류, 결정, 사람 추적, 방향, 지명 정보를 다시 불러옵니다. `frames.jsonl`과 `frozen/`은 결과물로 등록되지 않아 전달할 수 없습니다. Master는 사용자가 `play`로 확인할 때 해제가 필요 없으나, 모델에게 전달하려면 `guard grant --kind master --product P0052`처럼 해당 파일 하나를 지정하는 별도 허락을 받아야 합니다. 이 허락은 결과물 번호와 해시가 모두 일치하는 파일에만 유효하므로 내용이 같아도 다른 attempt의 파일에는 새로 허락받아야 합니다.

#### 승인 1 뒤에 본편 권한을 새로 줍니다

같은 감독 세션이 본편을 이어 받더라도 Pilot 권한이 자동으로 확장되지 않습니다. 세션 동일성과 격리 상태를 다시 확인한 뒤 `revisions/r01`만 담당하는 새 packet을 만들어 허락, 해제, 전달을 처음부터 진행합니다.

```bash
workshop guard packet --run jeju --name director2 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "r01 본편" --output revisions/r01 \
  --boundary "승인 1 뒤에 다시 확인한 실제 방법"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "r01 본편" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind preview --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0002
workshop guard deliver --run jeju --release R0002 --packet director2
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
```

- packet과 허락의 역할, 모델, 세션, 목적은 완전히 같아야 합니다. 하나라도 다르면 전달이 거부됩니다.
- 이미 생성된 `P0001`은 재생성하지 않고 새 허락으로 해제합니다. 해제 하나는 한 번만 전달할 수 있으므로 새 해제 번호가 필요합니다.
- 이전 packet으로 받은 원본 구간과 재료 상세는 승계되지 않습니다. 본편에 필요한 항목은 모두 다시 전달하며, Pilot 그래픽도 새 요청으로 VM에서 다시 렌더링합니다.
- 비교 후보가 선정되었다면 packet 생성 전에 실작 허용 기록의 해당 줄을 `director`로 바꾸고 `run.json`의 `director`에 세션을 기록합니다.
- `r02`가 필요해지면 그때 `revisions/r02`만 맡는 packet을 같은 방식으로 만듭니다. 폴더 하나에 두 packet을 배정하지 않습니다.
- 같은 세션의 이전 packet은 철회하지 않습니다. 그때 받은 자료가 새 그래픽의 근거에 포함될 수 있어 철회하면 본편 그래픽까지 막힐 수 있습니다.

#### 받은 만큼만 편집에 쓸 수 있습니다

`pilot`, `preview`, `range`, `cue`는 해당 폴더를 맡은 packet에 **현재 놓여 있는 전달본** 범위 안에서만 원본을 사용합니다.

- 원본 사용 권한을 여는 전달본은 `proxy`, `view`, `still`뿐입니다. `range`, `pilot`, `preview`, `neutral`, `timeline`, 전사, 노트 전달만으로는 원본 화면이나 소리를 추가로 쓸 수 없습니다. 전사만 받은 구간의 소리를 쓰려면 소리가 포함된 `proxy`나 `view`를 전달해야 합니다.
- 화면과 소리는 별도로 판정합니다. `--silent`로 만든 전달본은 화면만, 소리만 담긴 원본의 전달본은 소리만 허용합니다.
- 얼굴 공개 여부는 받은 사본을 그대로 따릅니다. 가린 사본만 받았다면 주인공도 가린 상태로 출력되며 피부 보정을 적용할 수 없습니다. 주인공 얼굴을 드러내려면 `--faces protagonist` 사본이 해당 구간을 덮어야 합니다. 전달 이후 추가한 예외는 새 전달본을 받은 뒤부터 반영됩니다.
- 같은 원본 시각의 화면을 여러 차례 전달했다면 가장 최근에 전달한 유효 화면의 얼굴 예외와 원·네모 가림을 한 묶음으로 적용합니다. 소리만 전달한 사본은 이 판단에 영향을 주지 않습니다. 이후 추가한 가림도 유지하며, 어느 사본에도 없던 소리는 계속 제거합니다.
- 같은 원본에서도 얼굴이 실제로 노출되는 시각에만 공개 허락을 요구합니다. 앞구간만 얼굴을 드러내고 뒷구간을 가렸다면 앞구간의 `protagonist` 허락과 뒷구간의 `hidden` 허락을 조합해 쓸 수 있습니다. 다른 컷에 완전히 덮인 층과 화면 전체를 검게 가린 `mask` 구간은 얼굴 노출에서 제외합니다. `dissolve`는 양쪽 얼굴을 모두 확인합니다. 부분 마스크나 화면 가장자리에서 얼굴이 완전히 가려졌는지 불분명하면 공개 허락을 요구합니다.
- `range` 수신자에게는 출력 프레임에 실제 쓰인 원본 화면·소리 구간과 함께, 앞선 발화의 자막이 이어져 남아 있는 경우 그 발화 구간의 허락까지 요구합니다. 편집자의 입력 권한과 철회 의존성은 전체 편집에 계속 적용됩니다.
- `--packet`을 생략해도 담당 packet이 하나뿐이면 자동 선택됩니다. v1.1 Run처럼 여럿이면 하나를 고르도록 중단합니다. 감독을 지정했거나 packet을 한 번이라도 배정한 Run에서는 종류와 무관하게 담당자 없는 편집 폴더를 쓸 수 없으며, 비교 후보도 항상 배정이 필요합니다. 배정을 철회했다면 새 packet에 필요한 자료를 다시 전달하십시오.

노출되는 얼굴이 전혀 없는 Pilot과 미리보기는 얼굴 허락(`--faces protagonist`)이 없는 수신자에게도 해제할 수 있습니다.

**직접 그린 그림이 포함된 결과물**에는 명령 출력에 `user_check`가 붙습니다. 제작 세션 외부(예: Audience)로 보내려면 사용자가 `play`로 끝까지 시청한 뒤 자신의 터미널에서 `guard release`(Personal에서는 동일한 `personal share`)를 실행해 그림 안에 개인정보, 미승인 인용, 미확인 대사나 지명이 없음을 직접 확인해야 합니다. Workshop은 그림 속 문자를 판독할 수 없기 때문입니다. 이 확인은 번호와 해시가 일치하는 파일 하나에만 적용되며 허락을 대신하지 않습니다.

**Protected 모드에서 모델이나 세션이 변경되면** 다음 절차대로 처리합니다. 기존 허락은 이어지지 않습니다.

1. 변경된 역할의 작업을 중단합니다.
2. `guard revoke`로 기존 packet `K`와 허락 `G`를 철회합니다. 전달본이 격리되고 그 세션이 만든 Pilot, `range`, 미리보기도 더 이상 사용할 수 없습니다.
3. 새 세션의 격리를 확인한 뒤 새 이름으로 `guard packet`을 등록합니다.
4. 새 허락, 해제, 전달을 순서대로 진행합니다.
5. 이어 갈 편집은 새 세션이 새 판 번호에서 다시 제작합니다.

따라서 감독의 packet과 허락은 **Master를 만들고 검증을 마칠 때까지 유지합니다.** 불가피하게 먼저 종료해야 한다면 새 미리보기와 승인 2부터 다시 진행해야 함을 사용자에게 알립니다.

노트와 이야기는 사용자가 자신의 터미널에서 전문을 읽고 화면에 표시된 해시 앞부분을 입력해 등록합니다.

```bash
workshop note --run jeju --packet director1 --file work/film-flow/jeju/moments.md --release R0001
```

- `moments.md`, `story.md`, `notes.md`, `audience.md`만 허용합니다. 작성 세션의 packet 폴더나 해당 packet이 맡은 출력 폴더에 있어야 하며, Run 루트에서는 `moments.md`만 받습니다. JSON이나 다른 파일명은 등록하지 않습니다.
- `--release`에는 해당 packet이 실제로 전달받았고 현재 유효한 해제 번호만 적습니다. 다른 세션의 해제는 빌려 쓸 수 없습니다.
- 사적인 장소로 지정된 지명이 포함되면 중단합니다.
- 확인을 마친 사본을 `private/notes/`에 저장하고 그 사본만 전달합니다. 수정한 문서는 다시 등록해야 합니다.
- 근거 해제를 철회하면 해당 노트의 해제와 그 노트를 근거로 삼은 다른 노트의 해제까지 연쇄적으로 닫힙니다.

### 철회와 노출

> **재개 전용, 계약 1.1~1.3.**

```bash
workshop guard revoke --run jeju --id R0001 --reason "대상이 바뀜"
workshop guard exposure --run jeju --id X0001 --checked "세션 종료와 사본 격리를 확인"
workshop guard status --run jeju
```

`--id`에는 해제 `R`, 결과물 `P`, 허락 `G`, 받는 사람 지정 `K`, 편집 그래픽 기록 `B`, 그림 확인 `U`를 넣습니다. 그래픽 작업 번호 `j07`은 `gfx revoke`로, 재료 `ID@버전`은 `catalog revoke`로 철회합니다. 철회는 승인과 캐시보다 우선하며 해당 파일로 만든 파생물까지 차단합니다. Pilot, `range`, 미리보기, `timeline`에는 실제 사용된 전달본의 해제와 packet 정보가 기록됩니다. 그중 하나라도 철회되면 해당 결과물과 거기서 파생된 중립본, Master 해제, 내용이 동일한 다른 결과물까지 모두 막힙니다.

보류, 방향, 지명, 추적 변경으로 자동 회수된 해제도 똑같이 **영구히 닫힙니다.** 결정을 되돌리거나 새로 허락해도 복원되지 않으므로 해제를 새로 진행해야 합니다. 전달 중 중단된 해제는 `ingest`, `list`, `pts`를 제외한 다음 명령이 시작될 때 닫히며 배치된 사본은 격리됩니다. `guard status`도 이 정리를 마친 상태를 표시합니다. 격리 사본은 `private/quarantine/`으로 이동하며, 이미 전달된 파일은 해시, 구간, 역할, 모델, 전달 시각과 함께 노출 `X`로 기록됩니다. 결과에 `withdrawn`이 나타나면 사용자에게 즉시 알립니다. **이미 전송된 자료의 회수는 보장할 수 없습니다.** 삭제나 외부 요청은 사용자의 지시가 있을 때만 진행합니다.

같은 경로의 파일 내용을 덮어쓰더라도 기존 전달은 유지되지 않습니다. 상태 조회, 파생물 사용, Master 확정 단계에서 전달본 해시가 달라진 사실이 확인되면 해당 자료를 쓸 수 없습니다. 격리 결과는 `guard status`로 확인하세요.

영향을 받은 가장 앞선 단계로 되돌아가 복구합니다. Discover 단계라면 보호본과 노트를 다시 만들고, Pilot 단계라면 같은 조건으로 새 Pilot을 제작해 승인 1을 받으며, 본편 단계라면 새 revision을 만들고 승인 2를 다시 받습니다.

## Pilot과 가린 비교

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에는 모드, 허락, 해제, packet, `guard`, `personal`, `play` 명령이 없으며 Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다. 새 계약 1.4 작품은 [Pilot부터 Master까지](#pilot부터-master까지)를 따릅니다.

Protected 모드에서 감독이 이미 정해졌다면 [권한 예시](#허락-해제-전달)와 같이 `pilot/A`만 배정하고 필요한 자료를 전달한 뒤 `workshop pilot --run jeju --candidate A --packet director1`으로 Pilot을 만듭니다. 승인 1을 받으면 같은 세션에 [본편 권한](#승인-1-뒤에-본편-권한을-새로-줍니다)을 새로 부여합니다. 이 흐름은 아래의 가린 비교 절차와 별개로 진행합니다.

비교를 진행할 때는 두 후보가 같은 사건으로 60~90초 분량의 Pilot을 만들며, 촬영분이 짧다면 둘 다 동일한 길이로 줄입니다. 감독 선정 전에는 `run.json`의 `director`를 비워 둡니다. 비교 단계에서는 그래픽, 글자 스타일, 장면 합성, 피부 보정, 재료 목록을 쓰지 않고 두 후보 모두 동일한 기본 기능만 사용합니다.

각 후보에게는 중립 Brief, 공통 사건의 해제본, 공통 `directing.md`, 필요한 명령 안내, 자기 출력 폴더만 제공합니다. 두 후보의 해제본은 원본, 구간, 가림, 방향이 모두 같아야 하며 한쪽에 제공할 수 없으면 둘 다 보류합니다.

후보가 제출한 `edit.json`은 신뢰할 수 없는 입력으로 다룹니다. Coordinator는 원본 그대로 `pilot/A/`와 `pilot/B/`에 배치한 뒤 `sources`, 화면과 소리, 사진, 단어, 지명, 오버레이가 packet 범위를 벗어나지 않는지 직접 확인합니다. 감독 선정 전에는 해당 폴더를 맡은 packet이 있어야 `pilot`, `range`, `cue`를 실행할 수 있습니다. Workshop은 선정 전후 모두 [받은 만큼만](#받은-만큼만-편집에-쓸-수-있습니다) 규칙에 따라 구간, 얼굴, 소리를 검사하며, 범위를 넘으면 접근을 넓히지 않고 작업을 멈춥니다.

두 후보에게 전체 가림 사본만 제공했다면 두 Pilot 모두 주인공까지 가려진 상태로 생성되며 그 상태 그대로 비교하고 해제할 수 있습니다. 후보는 비공개 `preview.mp4`를 폴더에서 직접 열 수 없으므로 스스로 확인할 Pilot과 `range` 역시 `--kind pilot`, `--kind range` 허락으로 해제해 전달합니다.

아래 명령 예시는 Protected 모드의 비교 절차입니다. Personal 모드에서는 [slot 연결과 전달](#personal)을 사용합니다. 두 후보 packet을 만든 뒤 `range`를 요청하기 전에 각각 [허락과 해제, 전달](#허락-해제-전달)을 마칩니다. 예시의 결과물 번호는 실제로 반환된 값으로 바꿔 적습니다.

```bash
workshop guard packet --run jeju --name cand1 --role candidate --model "Astra 6.3 xhigh" \
  --session SESSION_A --purpose "Pilot 비교" --output pilot/A --boundary "후보 세션을 막은 실제 방법"
workshop guard packet --run jeju --name cand2 --role candidate --model "Opus 5.6 xhigh" \
  --session SESSION_B --purpose "Pilot 비교" --output pilot/B --boundary "후보 세션을 막은 실제 방법"
workshop range --run jeju --candidate A --packet cand1 --from-ms 0 --to-ms 12000
workshop pilot --run jeju --candidate A --packet cand1
workshop pilot --run jeju --candidate B --packet cand2
workshop neutral --run jeju --packet blind1 A B
workshop play --run jeju --product P0031
```

`neutral`은 서로 다른 두 세션이 각자의 packet으로 생성한 Pilot만 받아 순서를 섞고 메타데이터를 제거한 `pilot-a.mp4`, `pilot-b.mp4`의 결과물 번호를 반환합니다. 두 파일은 `private/neutral/PACKET/`에만 저장하며 사용자는 `play`로 시청합니다. 대응표 `receipts/neutral-map-PACKET.json`은 선택이 끝나기 전까지 Coordinator만 보관합니다.

Audience에게는 첫 번째 안전한 전체 `preview.mp4`의 해제본과 짧은 대상 관객 설명만 전달합니다. 해제본의 해시는 사용자가 시청한 파일과 일치해야 합니다. Personal 모드에서는 후보와 Audience가 별도 세션을 쓰지만 강제 격리된 블라인드 비교로 보고하지 않습니다. Audience에게 허락된 얼굴이나 소리 범위가 그 파일보다 좁다면 다른 판으로 대체하지 않고 Review를 보류합니다.

## 승인과 출력

> **재개 전용, 계약 1.1~1.3.** 계약 1.4에서는 `task`와 `master`가 승인과 실행 기록을 자동으로 적으므로 손으로 추가하지 않으며, 모드, 허락, 해제, 실제 재생(`play`) 요구도 없습니다. Skill 1.4.0으로 시작한 작품은 그 버전으로 재개합니다. 이 절 마지막의 Master 출력 형식은 계약 1.4에도 동일하게 적용합니다.

본편은 먼저 `range`로 일부 구간을 점검한 뒤 전체 `preview`를 만듭니다.

```bash
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000 --full
workshop preview --run jeju --rev r01 --packet director2
```

`range`에는 `--rev`나 `--candidate` 중 하나와 편집 ms 기준의 `--from-ms`, `--to-ms`를 함께 넘깁니다. 위 예시는 앞서 다룬 10.5초 편집본에서 처음 8초를 확인하는 명령입니다. 끝 시각이 편집 길이보다 길면 편집 끝까지만 자릅니다. 시작점이 편집 범위를 벗어나거나 남는 프레임이 없으면 `편집 안에 있는 구간이 아닙니다.` 오류를 표시하므로 편집 안의 비어 있지 않은 구간을 다시 고릅니다. `--full`은 1080p 해상도로 렌더링하고 `--play`는 사용자 터미널에서 바로 재생합니다. `preview`는 `--rev`가 필수이며 항상 전체 작품을 렌더링합니다. 두 명령 모두 결과물 번호만 돌려주므로 모델 세션에 보여 주려면 해제와 전달을 거쳐야 합니다.

`preview`와 `pilot`을 실행하면 그 시점의 편집과 판단 자료가 `private/renders/revisions/r01/`이나 `private/renders/pilot/A/` 폴더에 한꺼번에 동결됩니다. 편집 폴더에 같은 이름의 결과 파일이 이미 있으면 실행을 멈추므로 다시 만들 때는 다음 번호를 사용합니다.

| 파일 | 내용 |
|---|---|
| `preview.mp4` | 1280x720 시청용 사본 |
| `edit.snapshot.json` | 렌더링 당시의 편집 파일 사본 |
| `timeline.json` | 컷 배치, 보이는 층, 소리 위치 기록 |
| `frames.jsonl` | 출력 프레임마다 실제 참조한 원본 프레임과 구도. 로컬 전용 |
| `frozen/` | 추적, 방향, 시각, 지명, 보호 결정, 피부 보정 영역, packet 허용 범위(`limits.json`)의 사본. 그래픽 소스와 결과(`graphics/`), 합성 자료(`scene/`), 글꼴(`fonts/`), 배치와 스타일(`graphics.json`) 포함. Personal 모드에서는 목록 승인 번호와 원본 구간만 포함. 촬영 좌표와 수신자 정보 제외. 로컬 전용 |
| `binding.json` | 위 파일의 해시, 원본 버전, 보호 상태, 근거 해제와 packet, 화면 표시 지명, 출력 조건, 도구 버전과 실행 파일 해시 |

모든 파일은 `private/` 안에 보관하므로 모델 세션이 직접 열지 않습니다. `preview.mp4`와 `timeline.json`만 결과물로 등록해 해제와 전달 대상으로 다룹니다. 사용자는 로컬 `preview` 출력 JSON에서 `rev`, `product`, `binding_sha256`, `preview_sha256`을 확인하고, 시청한 결과물 번호를 대조한 뒤 승인 시 판 번호와 두 해시를 그대로 Coordinator에게 알립니다. 비공개 파일과 전체 로그는 전달하지 않습니다. 시청한 판과 해시의 일치가 불분명하거나 경계상 전달할 수 없다면 승인을 보류합니다. Coordinator는 이를 찾기 위해 `private/`를 직접 열지 않습니다.

사용자는 `workshop play --run jeju --product P…`로 전체 영상을 보고 듣습니다. 승인이 끝나면 Coordinator가 `preview` 출력값을 `run.json`의 승인 2에 옮겨 적고 출력 직전에 실행 기록을 추가합니다.

```json
{
  "approvals": [
    { "approval": 2, "rev": "r01", "binding_sha256": "출력된 값", "preview_sha256": "출력된 값",
      "text": "사용자가 쓴 승인 문장 그대로", "at": "2026-01-10T14:20:00+09:00" }
  ],
  "attempts": [
    { "rev": "r01", "attempt": "a01", "status": "running", "path": "output/film-flow/jeju/r01/a01" }
  ]
}
```

```bash
workshop master --run jeju --rev r01 --attempt a01
workshop play --run jeju --product P0052
```

### 승인마다 남길 기록

선택한 Film Flow 스킬의 `references/handoff.md`에 따라 모든 승인에서 사용자의 원문 문장과 시각을 `run.json`에 그대로 보존합니다. 아래 표는 승인마다 식별해야 할 항목이며, 위 예시의 Workshop 두 해시는 승인 2에만 기록합니다.

| 승인 | 기록할 내용 |
| --- | --- |
| 1 | 선택한 Pilot, 연출 방향, 선정한 감독. 선택 전에는 중립 이름만 사용 |
| 2 | 판 번호, 동결 기록과 시사본의 해시, 합의한 출력 조건 |
| 3 | Run, 판, 시도 번호, `master.mp4`까지 포함한 정확한 경로, 사용자가 그 파일 전체를 보고 들었다는 확인 |

출력을 시작하기 전에 시도 항목을 `running`으로 적고 완료 후 같은 항목을 `succeeded`나 실패 이유를 담은 `failed`로 갱신합니다. 상태가 `unknown`이라면 멈추고 실제 결과부터 확인합니다. 이전의 승인 기록과 시도 기록은 모두 유지합니다.

- `path`에는 파일 경로가 아니라 끝에 `/`를 뺀 attempt 폴더 경로를 적습니다. Run 전체에서 `running` 상태는 하나만 허용합니다.
- `master`는 시작 시점과 확정 직전에 원본, 편집, 동결본, 프레임 표, 도구, 승인 2, 실행 기록, 현재 철회와 보류, 미리보기 근거가 된 전달과 packet을 다시 읽습니다. 하나라도 달라졌으면 확정하지 않습니다.
- 그래픽 코드를 다시 실행하거나 사람 윤곽과 추적 대상을 새로 계산하지 않습니다. 다만 그래픽 근거, 재료와 키트 철회 여부, 감독 세션, 현재 모드의 허용 기록은 최신 상태로 다시 검증합니다.
- 실제 인코딩은 `private/renders/`의 동결본으로 수행하며, `revisions/r01/edit.json`은 승인 이후 변경 여부를 확인할 때만 읽습니다.
- 인코딩 도중 근거가 철회되면 진행 중인 인코딩은 끝까지 돌 수 있지만 해당 Master 발행은 차단합니다. 확정과 등록은 동일한 잠금 안에서 처리합니다. 확정 이후의 철회는 이미 생성된 파일의 전달과 재사용을 막습니다. 실패한 attempt 폴더는 다시 쓰지 않습니다.
- 동결 이후 보호 수준이 강화되었거나 사용 구간의 인물 자취나 방향이 달라졌거나 화면 표시 지명이 변경되었다면 새 revision과 승인 2를 다시 받아야 합니다.
- `cache/filmvision/`을 비우거나 다시 빌드하면 실행 파일 해시가 바뀔 수 있으므로 승인 2와 Master 생성 사이에는 건드리지 않습니다.
- **승인 3은 사용자가 바로 그 `master.mp4`를 처음부터 끝까지 보고 들었다고 확인한 뒤에만 기록합니다.** 미리보기, 다른 attempt, 일부 구간 시청으로는 대신할 수 없습니다.
- `master`는 `run.json`을 수정하지 않으며 최종 상태와 실패 원인은 Coordinator가 기록합니다. 원인을 해결하고 이전 작성자가 멈춘 것을 확인한 뒤 동일 입력에 한해 새 시도 번호로 한 번만 재시도할 수 있으며, 추가 재시도는 사용자에게 먼저 묻습니다.

계약 1.4와 이전 계약 모두에 적용합니다. Master 출력 형식은 1920x1080, 30fps, H.264 8비트 SDR Rec.709, AAC 48kHz이며 원본의 메타데이터와 챕터는 복사하지 않습니다.

## 멈췄을 때

실행 오류는 `중단:`으로 시작하며 종료 코드 `1`을 돌려줍니다. 명령이나 옵션 형식이 잘못되면 종료 코드 `2`를 반환하며, 이때도 문제가 된 옵션 이름만 알리고 입력 값은 되풀이하지 않습니다. 원본 경로, 파일 이름, 좌표, 가린 발화는 출력하지 않습니다.

계약 1.4 작품을 재개할 때는 [v1.4에서 멈췄을 때](#v14에서-멈췄을-때)부터 확인합니다. 계약 `1.4`에는 제작 모드, 허락, 해제, 의무 얼굴 가림 검토, 실제 `play` 재생 요구, 피부 보정, 호스트에서의 새 그래픽 코드 실행이 없으며 packet, 전달, 실작 허용 기록, 사용자 터미널 절차도 쓰지 않습니다. 따라서 아래에서 `guard`, `personal`, `play`, `ingest`, `--faces`, `--silent`, `--slot`, packet, 해제, 실작 허용 기록, 피부 보정, 사용자 터미널을 다루는 조치는 모두 **재개 전용**(계약 `1.0`~`1.3`)입니다.

표의 수동 packet 지정과 해제 명령은 Protected 모드(**재개 전용**) 기준입니다. Personal 모드(**재개 전용**)에서는 [새 slot 승인, 연결, 전달](#personal) 절차를 따릅니다. 첫 열은 터미널 출력과 대조할 수 있도록 실제 진단 문구를 그대로 유지했습니다. 효과를 빼거나 바꾸라는 안내 문구는 선택 효과에만 해당합니다. Brief의 필수 효과라면 해당 구간에서 멈추고 사용자의 결정을 받습니다.

| 메시지에 있는 말 | 뜻과 다음 할 일 |
|---|---|
| 제작 모드가 없거나 다릅니다, 이미 시작했거나 기존 기록이 있습니다 | 작업을 멈추고 원래 Run과 owner를 찾습니다(**재개 전용** 계약 `1.3` Run이라면 `mode`도 함께 확인합니다). 기존 파일을 덮어쓰거나 시작 절차를 반복하지 않습니다. |
| 열린 턴이 없습니다, Coordinator 설정이 다릅니다 | **재개 전용(계약 1.2~1.3):** [세션 확인](#세션-확인) 절차를 따릅니다. 실제 채팅과 모델을 확인하기 전에는 Run을 만들지 않습니다. |
| 이미 쓴 슬롯입니다, 허락되지 않았거나 철회한 슬롯입니다 | **재개 전용(Personal, 계약 1.3):** `guard status`로 현재 허락 상태를 살핍니다. 새 범위는 [Personal](#personal)의 새 slot으로 승인받습니다. |
| 확인 중 원본, 목록 또는 분석이 변경됐습니다 | **재개 전용(계약 1.1~1.3):** 바뀐 목록을 다시 확인하기 전에는 자료를 전달하지 않습니다. |
| 출력 폴더 하나만 적습니다, 이미 맡고 있는 출력 폴더, director 역할로만 맡깁니다 | **재개 전용(계약 1.1~1.3):** [`--output`의 제한](#허락-해제-전달)에 해당합니다. 출력 폴더를 하나로 좁히거나 이미 담당 중인 packet을 이어 씁니다. 제한을 피하려고 `run.json`의 `director`를 바꾸지 않습니다. |
| 계약 값이 없거나 다릅니다, 계약 표시가 run.json과 다릅니다, 기록이 섞인 Run | `run.json`이 처음 시작한 계약과 맞지 않습니다. 기존 Run이나 `contract.json`을 고쳐 맞추지 말고 owner가 확인합니다. |
| 실작 허용 기록이 없습니다, allowed가 아닙니다, 이 역할, 모델, 세션이 없습니다 | **재개 전용(계약 1.2~1.3):** 사용자가 실제 격리 상태를 확인한 뒤 실작 허용 기록을 작성합니다. 확인하지 못하면 시작하지 않습니다. |
| owner에, owner와 다릅니다, 이 Run을 시작한 세션과 다릅니다, coordinator를 정확히 한 줄 | **재개 전용(계약 1.2~1.3):** `run.json`의 `owner`, 실작 허용 기록의 `coordinator`, 처음 봉인한 세션이 모두 같아야 합니다. 값을 고쳐 맞추지 말고 사용자가 원래 세션을 확인합니다. 철회와 상태 확인은 계속 쓸 수 있습니다. |
| 사용자가 정한 감독의 세션만 쓸 수 있습니다 | **재개 전용(계약 1.2~1.3):** `run.json`의 `director`와 해당 판을 맡은 `director` packet의 세션이 같아야 합니다. 비교 후보에서는 그래픽을 뺍니다. |
| job_id가 없습니다, 아직 들여오지 않은 그래픽입니다 | 요청을 보내고 `gfx accept`까지 마친 뒤 해당 번호를 적습니다. |
| 이미 쓴 요청 번호입니다, 소스가 바뀌었습니다, 정의가 바뀌었습니다 | 입력이나 정의를 수정했다면 새 `q` 번호로 요청합니다. |
| 거둔 그래픽과 같은 그림입니다 | **재개 전용(계약 1.2~1.3):** 이름만 바꿔 다시 넣지 않습니다. 소스나 값을 실제로 고치거나 해당 그래픽을 뺍니다. |
| 쓸 수 없는 재료 참조, 더 쓸 수 없는 제작 키트 | 키트 퇴역 여부를 확인합니다(**재개 전용** Run에서는 상세 전달과 철회 여부도 함께 확인합니다). 쓸 수 있는 다른 재료를 받거나 새로 그립니다. |
| receipt.json이 이 묶음의 결과가 아닙니다, 약속한 형식이 아니어서 | 다른 job의 결과이거나 옮기는 과정에서 바뀌었습니다. 같은 묶음을 깨끗한 VM에서 다시 그립니다. |
| 두 칸의 공통 시각을 확인할 수 없습니다 | `clock.json`에서 시각을 맞추거나, 실제로 같은 순간이 아니라면 `simultaneous`를 `false`로 적습니다. |
| 윤곽을 놓쳤습니다, 대상을 놓쳤습니다, 배치가 화면 밖으로 나갑니다 | 구간을 줄이거나 고정 배치로 바꾸며, 선택 효과라면 뺍니다. |
| 직접 그린 그림이 보이는 결과물입니다 | **재개 전용(계약 1.2~1.3):** 사용자가 `play`로 본 뒤 자신의 터미널에서 `guard release` 또는 Personal 모드의 동일한 `personal share`를 실행합니다. |
| 다른 Workshop 작업이 이 Run에 쓰고 있습니다 | 앞선 Workshop 작업이 끝난 뒤 다시 실행합니다. |
| 먼저 guard scan으로 | **재개 전용(계약 1.1~1.3):** 해당 원본의 추적이 없습니다. 먼저 `guard scan`을 실행합니다. |
| 보류 상태입니다 | **재개 전용(계약 1.1~1.3):** 사용자가 `guard review`로 검토한 뒤 `guard clear`로 풀거나 다른 구간을 고릅니다. |
| 방향이 확정되지 않았습니다, 남은 원본은 | `orientation.json`을 발행해 남은 원본의 방향을 확정합니다. |
| 허락 범위를 벗어납니다, 허락한 원본이 아닙니다 | **재개 전용(계약 1.1~1.3):** 허용 범위 안으로 구간을 줄이거나 사용자가 새 허락을 정합니다. |
| 받는 사람을 정하지 않았거나 거둔 packet | **재개 전용(계약 1.1~1.3):** 사용자가 `guard packet`으로 새 이름을 지정합니다. |
| 거둔 해제입니다 | **재개 전용(계약 1.1~1.3):** 철회된 해제는 되살릴 수 없습니다. 결과물이 유효하면 새로 해제하고, 아니면 다시 만듭니다. |
| 바뀌어 다시 만들어야 합니다 | 사람 추적, 방향, 지명 또는 보호 설정(**재개 전용**) 가운데 하나가 달라졌습니다. 같은 명령으로 다시 만들거나 새 revision을 엽니다. |
| 이 packet으로 받은 범위를 벗어난, 폴더를 맡지 않았습니다 | **재개 전용(계약 1.1~1.3):** 후보의 편집을 고치거나 접근 범위를 넓히지 말고 멈춥니다. 담당자가 해당 구간을 꼭 써야 한다면 사용자 허락으로 필요한 `proxy`나 `view`를 해제해 전달합니다. |
| 폴더를 맡은 packet이 여럿입니다 | **재개 전용(계약 1.1~1.3):** `--packet`으로 이 편집을 만든 packet을 명시합니다. |
| 폴더를 맡은 packet을 거뒀습니다, 폴더를 맡은 packet이 없습니다 | **재개 전용(계약 1.1~1.3):** 사용자가 `guard packet --output`으로 담당을 정하고 자료를 다시 전달한 뒤 새로 만듭니다. |
| 이 결과물을 만든 packet을 거뒀습니다, 근거가 된 해제를 더 쓸 수 없습니다 | **재개 전용(계약 1.1~1.3):** 이전 근거는 되살릴 수 없습니다. 지금 유효한 전달본으로 새 판을 만들고 해당 단계의 승인을 다시 받습니다. |
| 피부 보정을 허락하지 않았거나 | **재개 전용(계약 1.1~1.3):** 사용자가 `guard exempt --skin`으로 허락한 뒤 해당 얼굴이 보이는 전달본을 다시 주거나 `skin`을 뺍니다. 계약 `1.4`에서는 피부 보정을 쓰지 않습니다. |
| 로컬 원본 기록이 없습니다, 로컬 원본 기록과 다릅니다 | **계약 1.1~1.3 재개 전용.** `sources.json`은 그대로 두고 owner가 `private/paths.json`을 확인하거나 백업에서 복구합니다. 계약 1.4는 `sources.json`을 직접 씁니다. 기록이 다르면 멈추고 owner와 Run, 계약, 원본 기록을 대조합니다. 1.4에 `private/paths.json`을 만들거나 원본 번호를 바꾸지 마세요. |
| 고른 원본 프레임과 달라, 원본 시각이 작업 기록과 | 디코드 시각이 어긋나 결과를 버렸습니다. `list`로 원본이 그대로인지 확인한 뒤 한 번만 다시 시도합니다. |
| 빌드한 것과 다릅니다 | `cache/filmvision/`의 실행 파일이 달라졌습니다. 캐시를 비우고 다시 빌드하며, 이미 동결한 판은 새 revision으로 진행합니다. |
| 약속한 화면 수를 쓰지 못해, 약속한 길이까지 쓰지 못해 | `ffmpeg`가 끝까지 쓰지 못해 결과를 버렸습니다. 디스크 여유 공간을 확인한 뒤 한 번만 다시 시도합니다. |
| 이미 결과를 만든 판입니다 | 기존 결과물은 그대로 두고 새 번호를 씁니다. |
| 편집 폴더에 결과와 같은 이름의 파일이 | 편집 폴더에 미리 있던 파일은 결과로 채택하지 않습니다. 출처를 확인한 뒤 새 번호를 씁니다. |
| 동결한 값과 다른 것이 있습니다, 동결한 글꼴, 동결한 장면 합성이 | 동결 이후 편집, 원본, 글꼴, macOS, ffmpeg, FilmVision 또는 장면 합성이 바뀌었습니다. 새 revision으로 돌아가 승인 2를 다시 받습니다. |
| 원본 내용이 등록한 버전과 다릅니다 | 등록한 버전과 같은 파일을 복구하거나 바뀐 파일을 새 버전으로 등록합니다. |
| FilmVision을 빌드하지 못했습니다 | Swift 도구와 macOS 버전을 점검합니다. 보호 없이 진행하지 않습니다. |
| 실행 실패 | 하위 도구 실행이 실패했습니다. 보고된 원인을 해결한 뒤 한 번만 다시 시도합니다. |
| 사용자가 자신의 터미널에서 | **재개 전용(계약 1.1~1.3):** 모델 세션이 실행할 수 없는 작업이므로 사용자에게 넘깁니다. |

오류나 경고 없이 끝났더라도 화면과 소리의 품질은 사람이 직접 보고 판단합니다.

## 앞선 계약의 Run 이어 가기

아래 절차는 계약 `1.0`~`1.3`을 이어 갈 때만 씁니다. 기존 버전과 owner를 유지하고 `1.0`~`1.2`에는 `mode`와 Personal 기록을 추가하지 않습니다. 같은 촬영분으로 다시 만들 때는 [계약별 재개와 새 작업](../docs/legacy.ko.md)을 따릅니다.

### v1.3.0 Run 이어 가기

스킬 `1.3.0`, workflow `v7`, 계약 `1.3`, 엔진 `5`와 기록된 `mode`를 그대로 유지합니다. `edit.json`의 `contract`는 `"1.3"`으로 둡니다. 허락, 승인, 출력은 **재개 전용**으로 표시된 절을 따릅니다.

### v1.2.0 Run 이어 가기

스킬 `1.2.0`, workflow `v7`, 계약 `1.2`, 엔진 `5`를 그대로 유지합니다. 기존 격리, 사용자 경계 기록, packet 절차를 따릅니다. `boundary.json`의 `workshop_contract`와 `edit.json`의 `contract`는 모두 `"1.2"`로 적습니다.

### v1.1.0 Run 이어 가기

`skill_version` `1.1.0`, `workflow` `v7`, `workshop_contract` `1.1`, `engine` `4`로 구성된 Run입니다. 보호, 해제, 승인, 출력은 이 문서의 **재개 전용** 절차를 따르며 아래 세 가지만 다릅니다.

- `edit.json`의 `contract`는 `"1.1"`입니다.
- `gfx`, `catalog`, `graphics`, `composites`, `overlays`의 `graphic`, 자막과 지명의 `id` 및 `style_ref`는 거절합니다. 등록된 투명 PNG와 MOV는 그대로 쓸 수 있습니다.
- `boundary.json`과 `contract.json`을 만들지 않습니다. 이 파일이 있으면 계약이 섞인 것으로 판단해 중단합니다. 역할별 격리는 똑같이 지켜야 합니다.

### v1.0.0 Run 이어 가기

`run.json`의 `skill_version`이 `1.0.0`이고 새 계약 필드와 `private/`가 없는 Run에만 적용합니다. 엔진 `"3"`의 동작과 출력을 그대로 유지하며, 두 계약의 기록이 섞이면 중단합니다. 사람을 따라가며 가리는 기능이 없으므로 보호가 필요한 새 작품에는 쓰지 않습니다.

| 항목 | v1.0.0에서의 동작 |
|---|---|
| 명령 | `ingest`, `list`, `proxy`, `view`, `pts`, `transcribe`, `pilot`, `preview`, `range`, `neutral`, `master`만 지원합니다. `ingest`에는 경로가 필요하며, 가림 기능이 없어 `--faces hidden`을 포함한 새 옵션은 모두 거절합니다. |
| 결과 | 프로젝트 안의 파일 경로를 출력합니다. 캐시는 `cache/RUN_ID/`에 두고, 미리보기와 고정 파일은 `pilot/CANDIDATE/`와 `revisions/r01/` 안에 저장합니다. |
| 등록 | 회전 정보가 충돌하면 보류합니다. 회전을 반영한 크기와 원본의 상대 경로를 `sources.json`에 기록합니다. |
| `edit.json` | `contract` 필드가 없습니다. `output`을 생략하면 1920x1080, `30000/1001`을 기본값으로 쓰며, `music`을 사용할 수 있습니다. `speed`, `cadence`, `zoom`, `skin`, `titles`와 자막의 발화 필드는 거절합니다. |
| `neutral` | `packets/PACKET/` 안에 파일 두 개를 생성합니다. |
| 승인 2 | `approval`, `rev`, `engine`, `edit_sha256`, `preview_sha256`, 출력된 객체 전체인 `sources`, `text`, `at`을 기록합니다. |
| 실행 기록 | `rev`, `attempt`, `status`, `edit_sha256`, `path`를 기록합니다. |

## 외부 경계

- 오프라인으로만 동작하며 네트워크를 쓰지 않습니다. URL, 재생 목록, 심볼릭 링크, 허용 폴더 밖의 경로는 모두 거절합니다.
- Workshop은 결과물을 직접 업로드하거나 게시하지 않습니다.
- **계약 1.4:** 사용자의 제작 요청은 지정한 촬영분과 [배정 표](#작업-배정과-기록)의 역할 범위에 적용되며 기록된 `limits`를 넘지 않습니다. 추가 비용과 공개 여부는 따로 결정받습니다.
- **계약 1.1~1.3(재개 전용):** 로컬 작업 허락은 외부 전송 허락이 아닙니다. 모델에 자료를 넘길 때는 자료와 모델 조합마다 따로 허락받아야 하며, Workshop은 승인된 로컬 packet에만 사본을 놓습니다.

## 한계

- Vision은 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있으며 추적도 누락이 없다고 보장하지 않습니다. 계약 `1.4`에서는 요청한 가림을 최종 구도에서 직접 확인합니다. 계약 `1.1`~`1.3`(**재개 전용**)에서는 사용자가 확인하기 전까지 모두 보류합니다.
- **재개 전용(계약 1.1~1.3):** 터미널 확인은 사용자와 모델을 구분하는 보안 장치가 아닙니다. 격리는 실행 환경이 담당하며, Workshop은 `guard packet`에 적은 경계가 실제로 적용됐는지 검증할 수 없습니다.
- 사람이 겹치거나 추적이 끊기는 장면이 많으면 번호가 자주 나뉘어 사용자가 판단할 일이 늘어납니다. 보호를 우선한 결과입니다.
- **재개 전용(계약 1.1~1.3):** 피부 보정은 얼굴에만 적용되며 팔과 목은 다루지 않습니다. 계약 `1.4`에서는 피부 보정을 쓰지 않습니다.
- 지명 자료는 포함돼 있지 않으므로 출처와 사용 조건은 사용자가 직접 정하고 확인합니다.
- 지원 입력 형식은 MOV, MP4, M4V, M4A, MKV, WebM, WAV, FLAC, JPEG, PNG입니다. MP3는 WAV로, HEIC는 JPEG로 바꾼 뒤 등록하며, 변환 과정에서 위치 정보가 빠질 수 있습니다.
- 원본마다 첫 영상 스트림과 첫 소리 스트림만 사용합니다. 정사각 픽셀이 아닌 영상은 등록을 거절합니다.
- `ffmpeg`나 `ffprobe`가 오류 줄을 한 줄이라도 출력하면 결과를 쓰지 않습니다. 일부만 손상된 원본도 이 기준에 걸릴 수 있습니다.
- 긴 편집에서는 `private/cache/`에 시간당 1GB를 넘는 PCM이 남을 수 있습니다. 관찰본과 `range`도 캐시에 함께 있으므로 캐시를 비우면 등록된 결과물을 다시 만들어야 합니다.
- **재개 전용(계약 1.1~1.3):** 근거가 된 전달본 하나를 거두면 해당 구간과 무관한 결과물까지 막힐 수 있습니다. 긴 변이 1920보다 큰 원본은 첫 해제 전에 `guard scan --fine`을 끝내야 이런 일을 줄일 수 있습니다.
- 화면이나 소리 조각의 끝 검증은 `ffmpeg`가 종료하며 보고한 화면 수와 길이만 대조합니다. 실제 화면 내용은 검사하지 않으므로 사람이 확인합니다.
- 이 버전의 CLI, VM 렌더, 장면 합성은 실제 작품으로 검증하지 못했습니다. 처리 시간, 추적 성능, Core Image가 그린 화면의 위아래 방향도 미확인 상태입니다. 계약 `1.1`~`1.3`(**재개 전용**)에서는 첫 원본에서 `guard review --veiled`로 원의 위치부터 확인합니다. 사람 윤곽과 대상 추적을 더한 FilmVision은 실제 기기에서 Swift 릴리스 빌드까지만 성공했고 실행하지 않아 동작과 품질을 확인하지 못했습니다.
- 투명 경계의 색, 한글 글꼴, 머리카락과 손의 윤곽, 군중 속 추적은 실제 화면으로 확인하지 못했습니다. 구간본에서 사람이 직접 확인합니다.
- 그래픽 코드 사전 검사는 잘못된 요청을 일찍 걸러낼 뿐 격리 수단이 아닙니다. 계약 `1.4`에서는 호스트에서 새 그래픽 코드를 실행하지 않습니다. 격리는 VM이 맡으며, 그래픽에 숨긴 글자나 닮은꼴은 사용자가 직접 봐야 알아낼 수 있습니다. 영수증에도 서명이 없습니다.
- 9:16 별도 납품, 화면 안정화, 외부 LUT, 목표 LUFS 정규화, 사물 뒤 가림, 배경 복원은 지원하지 않습니다.

## 함께 읽기

[관찰 결과 읽기](../docs/observation.ko.md) · [편집과 시간 좌표](../docs/editing.ko.md) · [오프라인 렌더러](renderer/README.ko.md) · [중단된 로컬 작업 복구](../docs/recovery.ko.md) · [이전 계약으로 재개하기](../docs/legacy.ko.md)

## 계약 1.6

배포본 1.5.7은 기존 규칙을 따른다. 계약 1.6은 엔진 7과 팔레트 4를 쓰며 신규 작품에 적용한다. session --inherit는 주 채팅의 실제 설정과 지원 여부를 읽는다. Orca 호스트 연결과 양쪽 소스 버전·Orca 진입 규칙 일치 전까지 새 계약을 시작하지 않는다. 기존 Run의 계약이나 소유자를 바꾸지 않는다.

신규 전용 task 작업은 [청취 계획](COVERAGE.ko.md)과 [출력 절차](BALANCED.ko.md)를 따른다. restrict는 stop에 중지할 배정 ID 목록, reason에 근거를 받는다. 빈 목록은 외부 전송 전체를 막는다. 같은 owner의 신원과 열린 턴이 확인되면 설정 변경 중에도 중지할 수 있다. 실제 종료 확인 뒤 cancel한다.

usage_delta에는 task(owner 또는 실제 배정 ID)와 items를 적는다. 각 항목은 provider, at, response_id, input, output, cache_read다. 누적 보고는 response_id와 세 수치 대신 start와 세 수치를 담은 before, after를 쓴다. 동일 세션의 응답은 한 번만 센다. complete_until과 active_intervals는 각각 보고 종료 시각과 실제 활동 시각 쌍의 전체 목록이다. result에도 usage_delta 배열과 두 필드를 함께 실을 수 있다. 시각에는 시간대를 포함한다. owner의 remaining_s는 analysis, edit, masks, render, review, repair의 잔여 초다. task --budget과 --metrics의 preview에서 대기·청취 예상과 역할별 소계를 확인한다. 미보고 역할이 있으면 총량은 unknown이다.

팔레트 4는 계약 1.6, 1.7, 1.8, 1.9, 1.10에서 사용한다. captions[].phrases, captions[].avoid, graphics[].preset, video.camera, video.retime은 [EFFECTS](EFFECTS.ko.md#팔레트-4), Beat 및 delivery_ready 추가 필드는 [BALANCED](BALANCED.ko.md#팔레트-4)를 따른다. Brief 요구와 방향 선택 요소에도 retime을 쓸 수 있다.

listen_status의 선택 정수 page는 0부터 시작한다. pending만 최대 12개로 제한하고 전체 개수, 상태와 사건별 판정을 유지한다. 필요한 경우에만 next_page가 null일 때까지 이어간다. 근거나 basis가 바뀌면 다시 시작한다. 생략하면 전체를 돌려준다.

usage_delta 또는 result에 선택 필드 phase_intervals를 쓸 수 있다. 배정 안의 시간대를 포함한 [phase, start, end] 목록이다. ingest, discovery, listening, model_wait, approval_wait, dispatch_wait, editing, rendering, review, repair를 쓴다. usage_delta로 시간만 보고할 때는 items를 비운다. 관찰한 구간만 기록하고 중복은 합친다. 토큰 보고 완료를 대신하지 않는다. preview.phases와 preview.since_choice_phases에서 기록된 렌더와 quota_wait를 포함한 observed_s, 합집합 union_s, 출처가 없는 unattributed_s를 확인한다. 범주 간 시간이 겹치며 미집계 시간을 유휴 시간으로 단정하지 않는다.

### 1.6 Orca 연결 및 검토 방식

session --inherit는 local_analysis, verified_source, verified_output을 구분한다. 미지원 verified 요청은 Brief에서 audio_route_unavailable로 중단한다. supported는 대응 배포본의 시작 설정도 필요하다. 현재 Codex 주 채팅의 열린 최상위 턴과 작업공간을 확인하고 관찰 시 같은 Run, Dispatch, 프로젝트, 모델과 추론 강도에 연결된 실제 작업자 세션을 요구한다. 신원이 불명확하면 중단한다. 검증된 오디오 연결은 아직 없다.

Brief의 source_mode와 output_mode는 각각 local(기본) 또는 verified로 고정한다. local은 허용된 관찰을 활용하고 WAV나 PCM을 전송하지 않는다. 사람의 실제 재생 확인 또는 허용된 출력의 직접 청취 기록과 도구 수신 증명을 구분한다. verified는 별도 권한과 호스트 응답 대조가 필요하다. 자동 전환하지 않는다. 두 모드 모두 팔레트 4, 익명 비교, 세 번의 결정, 파일별 확인과 사용자의 최종 전편 시청·청취 확인을 유지한다. [원본 검토](COVERAGE.ko.md#계약-16)와 [출력 검수](BALANCED.ko.md#계약-16)를 따른다.
