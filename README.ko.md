# Film Me

[English](README.md) · **한국어** · [문서 찾아보기](docs/README.ko.md) · 1.5.7 · [v1.5.7 업데이트 노트](docs/updates-v1.5.7.ko.md)

**Film Me는 Mac에서 여행과 일상 촬영분을 한국어 브이로그로 만듭니다.** 원본은 그대로 두고 시안, 전체 시사본, 최종 파일 `master.mp4`를 로컬에 저장합니다.

Film Me 1.5.7은 Film Flow `1.5.7`, workflow `v8`, Workshop 계약 `1.5`, 엔진 `7`과 함께 씁니다. 기존 작품은 원래 버전, owner, 세션과 작업공간에서 이어 갑니다.

[Film Flow v1.5.7](https://github.com/soom-kang/film-flow/releases/tag/v1.5.7)을 설치하면 새 작품에서 **팔레트 3**을 씁니다. 파일 순서가 뒤섞여도 대화와 이동 경로를 따라 이야기를 구성합니다. 주요 장소가 바뀌면 확인한 장소명과 공개 주소를 좌상단에 표시하고, 놀라는 순간에는 [의성어·줌·그래픽](workshop/EFFECTS.ko.md#story-lettering)을 함께 쓸 수 있습니다.

**편집 전에 [원음을 직접 듣습니다](workshop/BALANCED.ko.md#story-scope).** 시안만 요청하면 두 감독이 다룰 사건 전체를, 처음부터 전편을 요청하면 허용된 원음 전체를 듣습니다. 전편으로 확대할 때는 빠진 구간을 먼저 듣습니다. 청취 권한이 없거나 진행자가 실제 오디오 응답을 확인할 수 없으면 편집을 보류합니다. 설치만으로 원음 전송을 허용하지 않습니다.

<a id="한-편이-만들어지는-과정"></a>
<a id="mac-준비하기"></a>

## 단독 사용과 Film Flow 연동

Workshop은 로컬에서 원본을 읽고 `edit.json`대로 합성합니다. Orca에서 `$film-flow`를 호출하면 확인된 `gpt-6.3-astra xhigh` Coordinator가 장면과 소리가 제작 모델 제공사에 전달될 수 있음을 알리고 관찰 전에 사용자 제한을 적용합니다. 사용자는 같은 사건으로 만든 익명 시안 두 편에서 방향을 고르고, 720p 전편과 1080p 세부 구간을 함께 승인한 뒤 실제 최종 파일을 수락합니다.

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

[Film Flow의 역할](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/architecture.ko.md) · [Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/film-me.ko.md) · [첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/workflow.ko.md) · [역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/models.ko.md) · [영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/observation.ko.md) · [제작을 운영하는 Skill](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/skills.ko.md)
