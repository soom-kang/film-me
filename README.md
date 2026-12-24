![기차 창 너머로 석양이 비치는 바다와 해안 철길](docs/figures/cover.svg)

# Film Me

Film Me는 여행과 일상에서 직접 찍은 영상과 사진을 한국어 브이로그로 엮는 macOS용 작업실입니다. AI 감독이 장면을 고르고 편집하며, 사람은 중요한 갈림길에서 직접 보고 결정합니다. 기본 납품물은 대화와 현장음을 담은 `master.mp4` 한 편입니다.

## 현재 상태

**[Film Me v1.1.0](https://github.com/soom-kang/film-me/releases/tag/v1.1.0)**은 전역 스킬 **[Film Flow v1.1.0](https://github.com/soom-kang/film-flow/releases/tag/v1.1.0)**의 workflow v7을 따릅니다. 두 버전은 함께 써야 합니다. v1.0.0으로 시작한 Run은 [예전 방식](workshop/README.md#v100-run-이어-가기)으로 이어 갑니다. 실제 작품을 Run 하나로 끝까지 납품한 기록은 아직 없습니다.

v1.1.0에는 다음 기능이 있습니다.

- 사용자가 고른 주인공 외의 사람을 따라가며 둥글게 가립니다. 확인하기 전에는 모두 가리고 보류합니다.
- 모델에게는 원본 대신 사용자가 허락한 보호본만 파일별로 전달합니다.
- 영상과 사진의 방향을 화면 근거로 정하고 한 번만 적용합니다.
- 30fps 한 편 안에서 24·25·30의 리듬, 절반 속도, 확대, 지명, 약한 피부 보정을 장면에 맞게 고를 수 있습니다.
- 승인한 미리보기의 판단을 동결해 같은 내용으로 Master를 만듭니다.

[첫 작품 시작하기](docs/getting-started.md) · [문서 목록](docs/README.md) · [제작 9단계](docs/workflow.md) · [작업 권한](AGENTS.md)

## 구조

![Orca, Film Flow, Film Me, 사람의 역할이 이어지는 구조도](docs/figures/architecture.svg)

Orca는 에이전트를 실행하고, Film Flow는 다음 단계로 넘어갈 권한을 관리합니다. Film Me는 원본 등록부터 출력까지 필요한 로컬 도구를 제공합니다. 방향과 완성 여부는 사람이 판단합니다.

## 빠른 시작

macOS Apple Silicon에서 Python 3.12.x, uv, ffmpeg-full, ffplay, Swift 도구를 준비한 뒤 저장소 루트에서 실행합니다.

```bash
uv sync --offline --frozen
.venv/bin/python -m workshop --help
```

전역 `film-flow` 스킬과 로컬 패키지가 필요합니다. 음성 전사에는 미리 준비한 MLX Whisper large v3를 씁니다.

영상과 사진을 `input/`에 둔 뒤 Orca에서 이 프로젝트와 Astra 6.3 xhigh 세션을 선택합니다. [첫 요청 예시](docs/getting-started.md#첫-요청-보내기)를 참고해 `$film-flow`로 제작을 요청하세요.

## 예시로 보는 작업

가령 항구에서 친구가 질문을 던지고, 답을 듣기 전에 화면 밖으로 걸어 나갑니다. 감독은 이 순간을 `moments.md`에 기록합니다. 편집에서는 빈 화면과 파도 소리를 잠시 남겨 웃음이 생길 시간을 줍니다. 사용자는 Pilot에서 이 호흡이 마음에 드는지 확인합니다.

## 세 번의 승인

1. **방향 승인**에서는 Pilot을 보고 감독과 작품 방향을 정합니다.
2. **편집 승인**에서는 전체 미리보기를 소리와 함께 보고 편집본, 소스 버전, 출력 조건을 고정합니다.
3. **납품 승인**에서는 사용자가 완성된 바로 그 `master.mp4`를 처음부터 끝까지 보고 들은 뒤 수락합니다.

## 문서 바로가기

| 분류 | 문서 |
| --- | --- |
| Overview | [문서 목록](docs/README.md), [구조](docs/architecture.md), [시작하기](docs/getting-started.md) |
| Creative | [연출 방향](docs/creative-direction.md), [레퍼런스 연구](docs/references.md), [편집 재료](docs/materials.md) |
| Production | [제작 흐름](docs/workflow.md), [모델과 역할](docs/models.md), [승인과 납품](docs/delivery.md) |
| Engineering | [작업공간](docs/workspace.md), [로컬 스킬](docs/skills.md), [Workshop CLI](workshop/README.md) |

## 참고작을 활용하는 방법

[참고작 10편을 조사해 정리한 카드 61장](docs/references.md)에서 장면과 어울리는 아이디어만 골라 씁니다. 매번 참고작을 다시 보지 않아도 됩니다. 새 촬영분은 별도로 보고 듣고 [순간 노트](style/MOMENT.md)에 기록합니다.

자동 점수로 영상 품질을 판정하지 않습니다. 감독과 사용자가 직접 보고 들은 범위를 기준으로 판단합니다.

## 알려진 한계

- FilmVision의 Swift Release 빌드는 성공했습니다. Python CLI와 실제 영상 편집은 실행하지 않았습니다.
- 자동 추적은 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있습니다. 사용자의 로컬 확인이 필요합니다.
- Orca에서 모델이 영상과 소리에 실제로 접근할 수 있는지, 역할별 격리를 강제할 수 있는지 확인하지 못했습니다.
- 작품별 비용과 소요 시간은 측정하지 않았습니다.
- 영상, 사진, 전사, 연출 자료는 Git에서 제외됩니다. 저장소만 받으면 일부 로컬 자료가 보이지 않습니다.
- 외부 모델 전송, 건별 비용, 작품 공개는 각각 명시적인 승인이 필요합니다.
