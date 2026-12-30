# Film Me 문서 찾아보기

[English](README.md) · **한국어** · [Film Me](../README.ko.md) · 1.5.7 · [v1.5.7 업데이트 노트](updates-v1.5.7.ko.md)

새 작품은 [연출 지침](creative-direction.ko.md)과 [전달 전 검수표](delivery.ko.md#story-checks)를 따릅니다. [Film Flow v1.5.7](https://github.com/soom-kang/film-flow/releases/tag/v1.5.7)을 함께 설치하세요.

<a id="바로-찾기"></a>
<a id="overview"></a>
<a id="creative"></a>
<a id="production"></a>
<a id="engineering"></a>
<a id="관심별-안내"></a>

[제작 단계](workflow.ko.md)에서 두 시안과 첫 전편, 승인용 묶음의 차이를 확인하세요. Film Me 1.5.7은 Film Flow 1.5.7, workflow v8, Workshop 계약 1.5, 엔진 7에 맞췄습니다.

| 필요한 정보 | Workshop 1.5 명세 |
|---|---|
| 시안·전편·세부 구간 출력, 승인, 소요 시간 | [Balanced Preview](../workshop/BALANCED.ko.md) |
| 촬영분별 관찰 범위, 소리와 사용·제외 근거 | [촬영분 조사](../workshop/COVERAGE.ko.md) |
| 움직이는 제목·부제·발화 자막, 고정 핀, 줌, 전환과 효과음 | [글자 동작과 편집 효과](../workshop/EFFECTS.ko.md#kinetic-type) |
| YuNet, 인물별 가림과 수동 보완 | [얼굴 추적](../workshop/FACES.ko.md) |
| 개발과 문서 관리 | [프로젝트 작업 규칙](../AGENTS.md) |

Mac을 준비하고 촬영분을 편집하거나 기존 작업을 이어 가는 방법을 22개 주제로 나눴습니다. 역할과 결정은 Film Flow에서, 실행 명령과 파일 형식은 Workshop 명세에서 확인하세요.

![첫 작품 준비, 역할 이해, 모델 확인, 작업 재개에 맞는 첫 문서를 찾습니다.](figures/guide.ko.svg)

[크게 보기](figures/guide.ko.svg) · [HTML 원본](figures/guide.ko.html)

그림은 네 가지 읽기 경로의 첫 문서를 안내합니다. 한 가지 작업만 확인하려면 아래 표에서 해당 주제로 바로 이동하세요.

## 빠른 찾기

| 목적 | 도착점 |
| --- | --- |
| 채팅에서 시안 방향과 승인용 묶음을 결정하고 납품본을 수락할 때 | [승인과 수정](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/production.ko.md) → [납품과 수락](delivery.ko.md) |
| `observe --source`, `--sound`, `edit.json`을 확인할 때 | [Workshop CLI와 edit.json](../workshop/README.ko.md) |
| 아홉 단계, 역할, 모델을 확인할 때 | [첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/workflow.ko.md) → [역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/models.ko.md) |
| 기존 작업을 이어 갈 때 | [작업공간과 기록](workspace.ko.md) → [계약별 재개 기준](legacy.ko.md) |

## 진행 전 확인

처음 요청한다면 [첫 작품 준비](getting-started.ko.md)부터 읽으세요. Workshop 명령은 Coordinator가 실행합니다. 기존 작품은 `run.json`을 수정하지 않고 기록된 owner, 버전, 작업공간 그대로 이어 갑니다. 계약 1.5는 [중단된 로컬 작업 복구](recovery.ko.md)를, 1.4는 [v7 Workshop 명세](../workshop/README.ko.md#v14-제작)를, 그보다 오래된 계약이라면 [이전 계약으로 재개하기](legacy.ko.md)를 확인하세요.

## 주제별 안내

### 사용 안내

**한 편 만들기**

[첫 작품 준비](getting-started.ko.md) → [첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/workflow.ko.md) → [시안과 감독 선택](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/directing.ko.md) → [승인과 수정](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/production.ko.md) → [납품과 수락](delivery.ko.md)

- **[첫 작품 준비](getting-started.ko.md)** — 관리자가 준비할 도구와 사용자의 첫 요청을 구분합니다.
- **[촬영분 열기](ingest.ko.md)** — 어떤 원본이 등록됐고 무엇이 바뀌거나 빠졌나요?
- **[납품과 수락](delivery.ko.md)** — [전달 전 다섯 가지 검수](delivery.ko.md#story-checks)와 문제가 생긴 구간을 다시 확인하는 방법을 봅니다.
- **[편집 재료](materials.ko.md)** — 일곱 가지 편집 기법 중 무엇을 쓰고 언제 장면을 그대로 둘까요?
- **[장면 메모 양식](../style/MOMENT.ko.md)** — 계기와 뒤늦은 반응, 장소와 소리, 근거와 공백을 원본 시각으로 남깁니다.

### 개념

**연출에서 파일까지**

[Film Flow의 역할](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/architecture.ko.md) → [Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/film-me.ko.md) → [Workshop의 내부 구조](architecture.ko.md) → [제작 단계별 파일](workflow.ko.md)

- **[제작 단계별 파일](workflow.ko.md)** — 원본 목록부터 편집안과 최종본까지 단계별로 남는 파일을 확인합니다.
- **[Workshop의 내부 구조](architecture.ko.md)** — 원본을 읽고 기록을 남기고 영상을 만드는 모듈을 찾습니다.
- **[연출을 편집에 반영하기](creative-direction.ko.md)** — [짧은 예고](creative-direction.ko.md#opening), 반전과 여운, [풍경 위 독백](creative-direction.ko.md#diary)을 설계합니다.
- **[참고작 활용](references.ko.md)** — 촬영분을 보고 생긴 질문에 참고 카드를 활용하는 법을 살펴봅니다.

### 기술 참조

**관찰 근거 찾기**

[역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/models.ko.md) → [영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/observation.ko.md) → [세션별로 열 수 있는 자료](models.ko.md) → [관찰 결과 읽기](observation.ko.md) → [Workshop CLI와 edit.json](../workshop/README.ko.md)

- **[관찰 결과 읽기](observation.ko.md)** — 원본, 편집본, 시사본의 시각과 표본, 확인하지 못한 구간을 읽습니다.
- **[편집과 시간 좌표](editing.ko.md)** — 원본 시각을 편집 시각으로 바꾸고 자막을 대사에 맞춥니다.
- **[얼굴 가림](face-blur.ko.md)** — 한 컷에서 요청한 얼굴을 가리고 추적이 놓친 부분을 보완합니다.
- **[그래픽과 장면 합성](graphics.ko.md)** — 글자, 그림, 가림 영역을 어떤 순서로 합성하나요?
- **[오프라인 렌더러](../workshop/renderer/README.ko.md)** — 오프라인 VM에 그림을 요청하고 결과 파일을 확인합니다.
- **[프로젝트 Skill 27개](skills.ko.md)** — 프로젝트 Skill 27개의 출처와 역할, 쓸 때와 생략할 때를 찾습니다.
- **[엔진과 실행 환경](engines.ko.md)** — 각 엔진은 무슨 일을 어디서 하며, 없으면 어떤 작업이 멈추나요?
- **[Workshop CLI와 edit.json](../workshop/README.ko.md)** — 기록된 계약에 맞는 명령, 필드, 기본값과 오류 메시지를 찾습니다.
- **[세션별로 열 수 있는 자료](models.ko.md)** — 파일을 만들었다는 기록과 모델이 직접 보고 들은 범위를 구분합니다.

### 운영

**작업 이어 가기**

[계약별 재개 기준](legacy.ko.md) → [작업공간과 기록](workspace.ko.md) → [중단된 로컬 작업 복구](recovery.ko.md)

- **[작업공간과 기록](workspace.ko.md)** — 원본, 작업 파일, 캐시와 재개에 필요한 기록은 어디에 있나요?
- **[개인정보와 전송 제한](privacy.ko.md)** — 제작 전에 어떤 자료를 모델 제공사로 보낼 수 있는지 정합니다.
- **[중단된 로컬 작업 복구](recovery.ko.md)** — 작업이 멈췄을 때 무엇을 보존하고 어디서 다시 시작하나요?
- **[이전 계약으로 재개하기](legacy.ko.md)** — 계약 1.0~1.3의 재개 조건과 처음 사용한 Skill 버전을 확인합니다.
