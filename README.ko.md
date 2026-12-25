# Film Me

[English](README.md) · **한국어** · [문서 찾아보기](docs/README.ko.md) · [v1.4.1](https://github.com/soom-kang/film-me/releases/tag/v1.4.1)

**Film Me는 Mac에서 여행과 일상 촬영분을 한국어 브이로그로 만듭니다.** 원본은 그대로 두고 시안, 전체 시사본, 최종 파일 `master.mp4`를 로컬에 저장합니다.

처음이라면 [첫 작품 준비](docs/getting-started.ko.md)에서 Apple silicon Mac, Python 3.12와 오프라인 도구를 확인하세요. 준비가 끝나면 Orca 채팅에서 작품을 요청할 수 있습니다.

<a id="한-편이-만들어지는-과정"></a>
<a id="mac-준비하기"></a>

## 단독 사용과 Film Flow 연동

Film Me의 Workshop(계약 `1.4`, 엔진 `6`)은 Mac에서 원본을 읽고 `edit.json`대로 장면을 합성해 영상으로 출력합니다. `$film-flow`(workflow `v7`)와 함께 쓰면 사용자가 채팅에서 제작을 시작하고 시안 방향, 전체 시사본, 최종 마스터를 승인합니다. Orca가 `gpt-6.3-astra` `xhigh` 세션을 확인하면 Coordinator가 내부 Workshop 명령을 실행하고, 필요한 장면과 소리가 모델 제공사로 전송될 수 있다고 한 번 알린 뒤 사용자 제한을 먼저 적용합니다.

<a id="작품-요청하기"></a>

## 첫 작품 요청과 결과 파일

터미널 명령은 Coordinator에 맡기고 `input/example/`에 대한 채팅 요청을 보냅니다.

```text
$film-flow input/example/ 촬영분으로 2분 분량의 한국어 브이로그를 만들고 흔들린 클립은 제외해 주세요.
```

![Workshop이 원본에서 표본을 준비하고 감독의 편집안을 시사본과 최종 파일로 출력합니다.](docs/figures/overview.ko.svg)

[크게 보기](docs/figures/overview.ko.svg) · [HTML 원본](docs/figures/overview.ko.html)

감독을 한 명 지정하고 Run 이름이 `example`인 경우의 경로입니다. 두 후보를 비교할 때는 한 편을 고를 때까지 감독 이름을 가린 사본만 보여 줍니다.

- 시안 `work/film-flow/example/private/renders/pilot/A/preview.mp4`
- 전체 시사본 `work/film-flow/example/private/renders/revisions/r01/preview.mp4`
- 최종 마스터 `output/film-flow/example/r01/a01/master.mp4`

<a id="문서-바로가기"></a>
<a id="알려진-한계"></a>

## 제작을 멈추거나 마칠 때

Orca가 세션을 확인하지 못하거나 쓸 수 있는 촬영분이 없거나 사용자 제한이 작업을 막으면 Coordinator는 관찰 전에 멈추고 `brief.md`를 보존합니다. 채팅에서 `master.mp4`를 수락하면 제작이 끝납니다. 공개 게시는 별도로 요청해야 합니다.

<a id="얼굴-가림"></a>
<a id="감독이-고를-수-있는-것"></a>
<a id="이전-작품-이어-가기"></a>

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

[Film Flow의 역할](https://github.com/soom-kang/film-flow/blob/main/docs/architecture.ko.md) · [Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/main/docs/film-me.ko.md) · [첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/main/docs/workflow.ko.md) · [역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/main/docs/models.ko.md) · [영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/main/docs/observation.ko.md) · [제작을 운영하는 Skill](https://github.com/soom-kang/film-flow/blob/main/docs/skills.ko.md)
