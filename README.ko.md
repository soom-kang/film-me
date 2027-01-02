# Film Me

[English](README.md) · **한국어** · [문서 찾아보기](docs/README.ko.md) · [변경 기록](CHANGELOG.md) · [v1.10.0 업데이트 노트](docs/updates-v1.10.0.ko.md) · [v1.10.0 릴리즈](https://github.com/soom-kang/film-me/releases/tag/v1.10.0)

**Film Me는 Mac에서 여행과 일상 촬영분을 한국어 브이로그로 만듭니다.** 원본은 그대로 두고 시안, 전체 시사본, 최종 파일 `master.mp4`를 로컬에 저장합니다.

**새 작품의 [연출 프리셋](workshop/README.ko.md#direction-presets)은 Entertainment가 기본입니다.** 장면과 사건에 따라 다섯 프리셋을 자동 조합합니다. “해변은 Cinematic”은 방문 전체를 고정하고 “해변은 Cinematic 위주”는 실수나 장난에서 전환을 허용합니다. 끝나면 현재 유효한 장면으로 돌아갑니다. 두 감독 모두 첫 시안부터 연출을 과감하게 적용합니다. 장면별로 다르게 요청하거나 A/B 시각을 짚어 줄일 요소를 알려 주세요. 연출 Balanced와 전편 출력 규격 `balanced`는 별개입니다.

**첫 전편을 먼저 봅니다.** 두 감독의 시안은 연출과 편집 리듬을 비교하는 용도입니다. “남편 얼굴은 전편 프리뷰부터 가려 주세요”라고 명시하면 비공개 A/B와 감독 선택 전 조합본에는 남편 얼굴이 그대로 보입니다. 첫 전편과 본편 발췌부터는 가림을 확인합니다. 짧은 자막 겹침이나 줌 취향은 첫 시청 뒤 의견을 모아 반영합니다.

## 1.10.0으로 새 작품 시작하기

[준비 안내](docs/getting-started.ko.md)에 따라 같은 상위 폴더에 `film-flow`와 `film-me` 1.10.0을 둡니다. Film Me의 `.agents/skills/film-flow` 링크가 옆 저장소의 Skill을 가리킵니다. 새 작품은 workflow v8, Workshop 계약 1.10, 엔진 7, 팔레트 4를 사용합니다. [기존 작품](docs/recovery.ko.md)은 원래 버전과 담당 세션에서 이어 갑니다.

- **연출**은 대화의 핵심 어절에 움직이는 자막을 넣고 표정 변화에 맞춰 과감하게 확대합니다. 풍경에는 여백을 둡니다. BGM과 마지막 컷 정리는 사용자가 단일 1080p25 `master.mp4`에서 진행합니다. 자막과 효과는 합성되어 있습니다.
- **조사**는 원본 `local + selective`에서 같은 사건의 표본을 두 감독이 공유합니다. 전편 전사를 기다리지 않고 시안을 만들고, 선택 후 나머지 파일을 살핍니다. 확인한 대사만 발언 자막으로 씁니다. 예능 자막과 상상 속마음은 따로 표시하고 비속어 없는 한국 밈을 활용합니다. 수정 때마다 전체 프리뷰와 변경 시각을 받습니다. `full`과 `verified` 요청은 그대로 유지합니다.
- **검수**는 파일별로 진행합니다. 기술 검수만 마친 파일은 미청취 상태를 알립니다. 최신 Master를 처음부터 끝까지 보고 들은 뒤 수락합니다.

<a id="한-편이-만들어지는-과정"></a>
<a id="mac-준비하기"></a>

## 단독 사용과 Film Flow 연동

Workshop은 원본을 읽고 `edit.json`에 따라 로컬에서 합성합니다. Orca에서는 익명 시안 선택, 720p 전편과 1080p 세부 구간 승인, 최종 파일 수락을 채팅으로 진행합니다.

실제 Orca 주 채팅과 프로젝트가 일치해야 합니다. 허용한 화면과 전사문이 모델 제공사에 전달될 수 있으므로 첫 요청에 제한을 적어 주세요. 로컬 모드에서는 원음 WAV나 PCM을 전송하지 않습니다.

완성본 10분은 최대 2시간, 60분은 4시간 목표·5시간 상한으로 계획합니다. [제작 시간](workshop/BALANCED.ko.md)은 최초 요청부터 Master 전달까지 대기와 재시도를 포함합니다. 실제 소요 시간은 촬영량과 기기, 모델 가용성에 따라 달라집니다.

배정된 원본은 [시간순 표본 모음](workshop/COVERAGE.ko.md)으로 살핍니다. 같은 감독이 자료를 다시 볼 때는 일치하는 전사를 짧게 표시하고 조건이 같은 컷의 가림 결과를 재사용합니다. [조사가 중단되면](docs/recovery.ko.md) 오류에 따라 이어 볼 위치와 다시 배정할 범위를 구분합니다. `task --metrics --compact`에서 보고된 모델 사용량과 로컬 표본 수를 따로 볼 수 있습니다.

<a id="작품-요청하기"></a>

## 첫 작품 요청과 결과 파일

촬영분을 지정했다면 아래 한 줄로 시작합니다. 아직 지정하지 않았다면 `$film-flow input/example/`처럼 폴더를 덧붙이세요. 이번에 달라지는 조건이나 제한만 함께 적으면 됩니다.

```text
$film-flow
```

두 감독은 같은 사건을 편집하며 강조 자막, 키네틱 타이포그래피, [로컬 효과음](workshop/EFFECTS.ko.md#브이로그-효과음-준비), 줌과 연결 컷을 활용합니다. 도착을 알리는 소제목이 움직이고 사라지면 핀과 지명이 고정됩니다. 대화와 현장음을 살리고 배경음악은 추가하지 않습니다. “이번엔 현장음만”이라고 하면 효과음도 뺍니다.

전편은 [20~30초 안팎의 예고](docs/creative-direction.ko.md#opening)로 시작합니다. 별도 컷에서 [메인 타이틀이 올라오고 필요한 부제가 뒤따릅니다](docs/creative-direction.ko.md#kinetic-type). 웃음의 이유는 본편에서 풀어냅니다. 대사 뒤의 표정과 침묵을 살리고, 이동과 풍경 위에는 [일기처럼 쓴 독백](docs/creative-direction.ko.md#diary)으로 다음 이야기를 잇습니다. 길이는 이야기가 정합니다. [전달 전 검수](docs/delivery.ko.md#story-checks)는 실제 파일에서 놓친 반응과 풍경을 볼 여유까지 확인합니다.

예를 들어 A의 호흡을 살리고 B의 자막을 조금 작게 해 달라고 할 수 있습니다. 선택한 감독이 같은 방향으로 본편을 완성합니다. 첫 `balanced` 전편에서 의견을 받고 `conform` 묶음에서 승인을 받습니다. 편집 시간축은 모두 25 fps입니다.

- `pilot-a.mp4`와 `pilot-b.mp4`에서 같은 순간을 비교합니다.
- `work/film-flow/example/private/renders/revisions/r01/PROFILE/RENDER_ID/preview.mp4`에서 전편을 확인합니다.
- `output/film-flow/example/r01/a01/master.mp4`를 채팅에서 수락합니다.

[첫 전편](workshop/BALANCED.ko.md)은 기본 540p25입니다. 시간이 부족하면 360p나 12.5 fps로 볼 수 있습니다. 편집 시간축과 대화 길이는 유지합니다. [가림](workshop/FACES.ko.md)은 선택한 구간에서 로컬로 처리하며, [효과음](workshop/EFFECTS.ko.md)은 사용 권한을 확인한 WAV만 씁니다.

<a id="문서-바로가기"></a>
<a id="알려진-한계"></a>

## 제작을 멈추거나 마칠 때

허용된 파일이 열리지 않으면 복구하거나 사용자가 명시적으로 제외할 때까지 전편 검토를 보류합니다. 사용 권리나 필수 가림이 미결이거나 감독이 없으면 해당 작업을 보류합니다. 공개 게시는 별도로 요청해야 합니다.

<a id="얼굴-가림"></a>
<a id="감독이-고를-수-있는-것"></a>
<a id="이전-작품-이어-가기"></a>

## 작업 규칙

검증·테스트용 코드는 만들거나 복원하지 않습니다. 임시 명령, 자동 채점, CI와 위임한 작업에도 [같은 규칙](AGENTS.md)을 적용합니다. 편집의 흐름과 음질은 실제로 보고 들은 범위에서 판단합니다. 원본 보호와 권한 제한을 지키고, 제작 중 오류가 나면 해당 구간을 알립니다.

## 주제별 안내

### 사용 안내

[첫 작품 준비](docs/getting-started.ko.md) · [촬영분 열기](docs/ingest.ko.md) · [납품과 수락](docs/delivery.ko.md) · [편집 재료](docs/materials.ko.md) · [장면 메모 양식](style/MOMENT.ko.md)

### 개념

[제작 단계별 파일](docs/workflow.ko.md) · [Workshop의 내부 구조](docs/architecture.ko.md) · [연출을 편집에 반영하기](docs/creative-direction.ko.md) · [참고작 활용](docs/references.ko.md)

### 기술 참조

[관찰 결과 읽기](docs/observation.ko.md) · [편집과 시간 좌표](docs/editing.ko.md) · [얼굴 가림](docs/face-blur.ko.md) · [그래픽과 장면 합성](docs/graphics.ko.md) · [오프라인 렌더러](workshop/renderer/README.ko.md) · [프로젝트 Skill 27개](docs/skills.ko.md) · [엔진과 실행 환경](docs/engines.ko.md) · [Workshop CLI와 edit.json](workshop/README.ko.md) · [세션별로 열 수 있는 자료](docs/models.ko.md)

### 운영

[작업공간과 기록](docs/workspace.ko.md) · [개인정보와 전송 제한](docs/privacy.ko.md) · [중단된 로컬 작업 복구](docs/recovery.ko.md) · [이전 계약으로 재개하기](docs/legacy.ko.md)

## Film Flow

[Film Flow의 역할](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/architecture.ko.md) · [Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/film-me.ko.md) · [첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/workflow.ko.md) · [역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/models.ko.md) · [영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/observation.ko.md) · [제작을 운영하는 Skill](https://github.com/soom-kang/film-flow/blob/v1.10.0/docs/skills.ko.md)
