![기차 창 너머로 보이는 석양과 항구의 등대, Film Me](docs/film-me.png)

# Film Me

[English](README.md) · **한국어** · [문서 목록](docs/README.ko.md)

**Film Me는 [Film Flow](https://github.com/soom-kang/film-flow)와 함께 쓰는 macOS용 영상 제작 하네스입니다.** 여행과 일상에서 직접 찍은 영상과 사진을 한국어 브이로그로 엮습니다. Film Flow가 제작 절차와 역할을 정하고, 별도 세션의 AI 감독이 장면을 골라 편집하면 Film Me의 로컬 도구인 Workshop이 영상으로 만듭니다.

사용자는 시안으로 방향을 고르고, 전체 편집본을 승인한 뒤, 마지막으로 납품 파일을 직접 보고 듣습니다. 기본 납품물은 촬영 당시의 대화와 현장음을 담은 `master.mp4` 한 편(1920×1080, 30fps)입니다.

## 먼저 둘러보기

**[항구 이야기](docs/workflow.ko.md#항구-이야기)**에서 첫 요청부터 납품까지 한 편을 따라가 보세요. 친구가 화면 밖으로 걸어 나간 뒤, 빈 부두를 얼마나 오래 보여 주면 좋을까요? 두 감독이 만든 시안을 비교하고 마음에 드는 호흡을 본편에 살리는 과정을 담았습니다.

| 찾는 정보 | 바로 가기 |
| --- | --- |
| `film-flow`와 `film-me`의 연결 | [구조와 역할 분담](docs/architecture.ko.md#film-flow와-film-me의-연결) |
| 역할별 모델과 참여 시점 | [모델 조회표](docs/models.ko.md#모델-조회표) |
| 기능별 도구와 한계 | [기능 조회표](docs/architecture.ko.md#기능-조회표) |
| 필수 설치와 선택 설치 | [설치 조회표](docs/getting-started.ko.md#설치-조회표) |
| 다른 Mac에서 쓸 수 있는 스킬 | [clone 범위](docs/skills.ko.md#clone-범위) · [27개 스킬 목록](docs/skills.ko.md#27개-목록) |

**Film Me v1.3.0에는 프로젝트 가이드 27개와 각 스킬의 폴더 27개가 들어 있습니다.** 카탈로그는 사용자가 선택한 가이드만 감독에게 전달합니다.

외부 스킬을 따로 설치하지 않아도 사용자가 [필요한 가이드를 감독에게 전달](docs/skills.ko.md#고른-사용법을-감독에게-전달하기)할 수 있습니다. 실제 제작에는 Orca, 해당 Run의 `film-flow`, 로컬 도구와 모드별 접근 확인이 필요합니다.

## Film Flow와 함께 만드는 한 편

![Orca에서 Film Flow가 역할을 나누고, Film Me의 Workshop이 편집 요청을 받아 허용된 사본을 돌려주는 구조](docs/figures/architecture.ko.svg)

[도식 크게 보기](docs/figures/architecture.ko.svg) · [HTML 원본](docs/figures/architecture.ko.html)

Orca에서 `$film-flow`를 부르면 진행 담당자(Coordinator)가 Film Flow의 규칙에 따라 역할을 나누고 승인을 기록합니다. 감독(Director)은 장면의 순서와 길이를 `edit.json`에 적습니다. Film Me의 로컬 제작 도구인 Workshop이 이 파일을 읽어 미리보기와 최종 영상을 만듭니다. 사용자는 작품의 방향, 편집본, 납품 파일을 차례로 승인합니다.

| 단계 | AI와 Workshop이 하는 일 | 사용자가 결정할 일 |
| --- | --- | --- |
| Brief → Ingest → Discover | 조건을 합의하고 원본을 보호한 뒤 허락받은 장면을 보고 듣습니다. | 누가 어떤 화면과 소리를 볼 수 있는지 정합니다. |
| Story → Pilot | 지정한 감독이 시안 한 편을 만들거나 두 후보가 같은 사건을 다르게 편집합니다. | **승인 1** · 감독과 방향 |
| Edit → Polish → Review | 같은 감독이 본편을 다듬고 새 관객 세션이 첫 안전한 시사본을 한 번 봅니다. | **승인 2** · 전체 시사본과 출력 조건 |
| Master | Coordinator의 요청으로 Workshop이 승인된 판을 출력합니다. | **승인 3** · 보고 들은 그 파일 |

## 빠른 시작

Apple Silicon Mac에서 Python 3.12.x, uv, ffmpeg-full, ffplay, Swift 도구를 준비합니다. 새 Mac이라면 [스킬 선택과 오프라인 패키지 준비](docs/getting-started.ko.md#film-flow-연결하기)를 먼저 읽어 보세요. 아래 명령은 저장소 루트에서 실행합니다.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

음성 전사에는 미리 준비한 MLX Whisper large v3를 씁니다. 감독이 그래픽을 직접 그리는 작품에만 [오프라인 렌더 VM](docs/getting-started.ko.md#그래픽을-쓸-때만-준비할-것)이 더 필요합니다.

새 작품은 Film Me와 [Film Flow v1.3.0](https://github.com/soom-kang/film-flow/releases/tag/v1.3.0), workflow v7, Workshop 계약 `1.3`, 엔진 `5`를 함께 씁니다. Orca가 불러온 프로젝트 또는 전역 스킬이 v1.3.0인지 확인하세요. 기존 Run은 처음 사용한 버전으로 이어갑니다.

도움말은 CLI가 열리는지만 알려 줍니다. 원본은 `input/`에 두고 열기 전에 Film Me 프로젝트의 Astra 6.3 xhigh Coordinator와 [첫 요청과 모드](docs/getting-started.ko.md#첫-요청-보내기)를 정하세요.

- 기본은 **Protected**입니다. 모든 역할의 격리를 확인할 수 없으면 Run을 만들지 않고 Brief에서 멈춥니다. 원본 등록 전에 [실작 허용 기록](docs/workspace.ko.md#실작-허용-기록)을 적습니다.
- **Personal**은 신뢰하는 Mac에서 본인 촬영분을 다룰 때 직접 선택합니다. 다른 프로세스가 비공개 파일에 닿을 수 있고 통신 격리와 완전한 블라인드를 보장할 수 없습니다. [직접 터미널에서 시작하고 지정한 원본을 등록](workshop/README.ko.md#personal)한 뒤 이 작품의 수신자, 모델, 화면과 소리 범위를 승인합니다. 허락을 철회하거나 Run을 중단해 이후 전달을 막습니다.

## 문서 바로가기

| 분류 | 문서 |
| --- | --- |
| Overview | [문서 목록](docs/README.ko.md), [구조](docs/architecture.ko.md), [시작하기](docs/getting-started.ko.md) |
| Creative | [연출 방향](docs/creative-direction.ko.md), [레퍼런스 연구](docs/references.ko.md), [편집 재료](docs/materials.ko.md) |
| Production | [제작 흐름](docs/workflow.ko.md), [모델과 역할](docs/models.ko.md), [승인과 납품](docs/delivery.ko.md) |
| Engineering | [작업공간](docs/workspace.ko.md), [로컬 스킬](docs/skills.ko.md), [Workshop CLI](workshop/README.ko.md), [렌더 VM](workshop/renderer/README.ko.md) |

## 참고작을 활용하는 방법

[참고작 10편의 최초 연구](docs/references.ko.md)로 카드 61장을 정리했습니다. 같은 판의 연구가 끝났다면 매번 다시 볼 필요는 없습니다. [연구 기록 확인](docs/getting-started.ko.md#본편-편집-전에-확인할-연구-기록)은 본편 편집에 필요하고, 카드 사용은 감독이 선택합니다. 새 촬영분은 따로 보고 들은 뒤 [순간 노트](style/MOMENT.ko.md)에 기록합니다.

자동 점수로 영상 품질을 판정하지 않습니다. 감독과 사용자가 직접 보고 들은 범위를 기준으로 판단합니다.

## 현재 상태

계약 1.0~1.2의 Run은 [원래 계약](workshop/README.ko.md#앞선-계약의-run-이어-가기)으로 이어 갑니다. 실제 작품을 Run 하나로 끝까지 납품한 기록은 아직 없습니다.

v1.2.0에서 더한 기능은 다음과 같습니다.

- 감독이 장면에 필요한 그래픽을 TSX나 HTML로 직접 그립니다. 코드는 네트워크와 촬영본이 없는 별도 VM에서만 실행하고, 돌아온 무음 투명 영상을 사용자가 보고 받아들입니다.
- 자막과 지명의 글자 모양과 작은 움직임을 고릅니다. 문구와 시각은 그대로 Workshop이 정합니다.
- 사람 뒤에 놓기, 움직이는 화면, 나란한 두 앵글, 그린 모양으로 넘기기, 대상 따라가기를 편집에 적습니다.
- 사용자가 고른 재료, 제작 키트, 스킬 지침, 참고 카드만 감독에게 건넵니다. 승인 2를 받은 판의 그래픽은 사용자가 별도로 승인하면 [다음 작품의 템플릿](docs/materials.ko.md#다음-작품을-위해-보관하기)으로 보관할 수 있습니다.
- 첫 Workshop 작업 전에 사용자가 [실작 허용 기록](docs/workspace.ko.md#실작-허용-기록)을 적어야 시작합니다.

v1.1.0의 기능은 그대로 이어집니다.

- 사용자가 고른 주인공 외의 사람을 따라가며 둥글게 가립니다. 확인하기 전에는 모두 가리고 보류합니다.
- 모델에게는 원본 대신 사용자가 허락한 보호본만 파일별로 전달합니다.
- 영상과 사진의 방향을 화면 근거로 정하고 한 번만 적용합니다.
- 30fps 한 편 안에서 24·25·30의 리듬, 절반 속도, 확대, 지명, 약한 피부 보정을 장면에 맞게 고를 수 있습니다.
- 전체 시사본을 만들 때 편집과 판단을 동결하고, 승인 뒤 같은 내용으로 Master를 만듭니다.

[첫 작품 시작하기](docs/getting-started.ko.md) · [문서 목록](docs/README.ko.md) · [제작 9단계](docs/workflow.ko.md) · [작업 권한](AGENTS.md)

## 알려진 한계

- 이 버전의 CLI, 그래픽 렌더, 장면 합성을 실제 작품에서 확인하지 못했습니다. 투명 경계, 한글 글꼴, 머리카락과 손의 앞뒤 관계도 실제 화면으로 확인하지 못했습니다.
- Remotion 4.0.550과 React 19.3.1은 의존성만 설치했습니다. 렌더용 브라우저와 VM은 준비하지 않았고 이 기기에서 그래픽 코드를 실행하지 않습니다. HyperFrames는 의존성에 넣지 않았습니다.
- 자동 추적은 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있습니다. 사용자의 로컬 확인이 필요합니다.
- Orca에서 역할별 접근 격리와 실제 시청 가능 여부는 아직 확인하지 못했습니다. Protected의 **격리**는 작업을 시작하기 전에 확인합니다. **재생**은 제작 중 처음 허락받은 사본으로 확인하며, 필요한 화면이나 소리를 재생할 수 없으면 해당 작업을 멈춥니다.
- 작품별 비용과 소요 시간은 측정하지 않았습니다.
- 영상, 사진, 전사, 연출 자료는 Git에서 제외됩니다. 저장소만 받으면 일부 로컬 자료가 보이지 않습니다.
- 외부 모델 전송, 건별 비용, 작품 공개는 각각 명시적인 승인이 필요합니다.
