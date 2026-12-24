# 구조

[English](architecture.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

감독을 고르기 전에 본편 편집을 멈추는 건 누구일까요? 감독이 고른 컷을 실제 영상으로 만드는 건 어떤 도구일까요? Orca와 Film Flow, Film Me, 사용자의 역할을 나눠 보면 답을 찾을 수 있습니다. 작품 한 편의 흐름이 먼저 궁금하다면 [항구 이야기](workflow.ko.md#항구-이야기)를, 특정 기능의 조건을 찾는다면 [기능 조회표](#기능-조회표)를 보세요.

![실행, 진행 권한, 로컬 도구, 사용자의 판단의 연결 관계](figures/architecture.ko.svg)

[도식 크게 보기](figures/architecture.ko.svg) · [HTML 원본](figures/architecture.ko.html)

## 네 영역의 책임

| 영역 | 맡는 일 | 항구 장면의 예 |
| --- | --- | --- |
| Orca | 에이전트 세션을 실행합니다 | 감독 세션을 엽니다 |
| Film Flow | 단계 순서와 진행 권한을 관리합니다 | 방향 승인 전에는 전체 편집을 멈춥니다 |
| Film Me | 등록, 프록시, 전사, 미리보기, 출력 도구를 제공합니다 | 질문이 들리는 구간을 찾고 미리보기를 만듭니다 |
| 사용자 | 방향, 편집본, 최종 파일을 승인합니다 | 친구가 떠난 뒤의 여백이 좋은지 판단합니다 |

감독이 TSX나 HTML로 그래픽을 그리는 작품에서는 네트워크와 촬영본이 없는 가상 머신(**렌더 VM**)을 하나 더 씁니다. 사용자가 그래픽 묶음과 결과를 직접 옮깁니다.

## Film Flow와 Film Me의 연결

Film Flow와 Film Me는 서로 다른 저장소입니다. Orca에서 Film Me 프로젝트를 열고 `$film-flow`로 요청하면 진행 담당자(Coordinator)가 선택한 스킬에 적힌 제작 절차를 따릅니다. 장면을 고르고 컷을 결정하는 감독(Director)은 별도 세션에서 일합니다. 같은 모델이 두 역할을 맡아도 세션은 나눕니다.

Film Me가 감독에게 제공하는 작업 환경을 **하네스**라고 부릅니다. 감독은 사용자가 건넨 재료를 골라 쓰거나, 고쳐 쓰거나, 직접 새로 그릴 수 있습니다. 컷은 `edit.json`에 적고 새 그림은 `gfx/`에 그립니다. Workshop이 편집 지시를 처리하고, 감독은 허락받은 결과를 보고 다시 편집합니다. [스킬 가이드](skills.ko.md#고른-사용법을-감독에게-전달하기)도 사용자가 건넨 범위에서만 찾습니다.

| 구성 | 있는 곳 | 원문 |
| --- | --- | --- |
| 제작 규칙, 역할, 승인 | 선택한 `film-flow` v1.3.0 | [SKILL.md](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/SKILL.md), [단계](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/references/stages.md), [인수인계](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/references/handoff.md) |
| Coordinator, Director, Audience 세션 | Orca의 별도 세션 | [모델과 역할](models.ko.md) |
| 등록, 보호, 편집, 출력 명령 | 이 저장소의 `workshop/` | [Workshop CLI](../workshop/README.ko.md), [명령 진입점](../workshop/__main__.py) |
| 저장소 안의 쓰기 권한 | 이 저장소의 `AGENTS.md` | [작업 지침](../AGENTS.md) |

작품 한 편의 작업과 기록을 **Run**이라고 합니다. 새 Run을 만들려면 스킬 `1.3.0`, workflow `v7`, Workshop 계약 `1.3`, 엔진 `5`와 고정된 모드가 모두 맞아야 합니다. 아래 격리와 인수인계 예시는 Protected 기준입니다. [Personal](../workshop/README.ko.md#personal)에서는 공유 위험을 수락하고 직접 입력을 지정한 뒤 역할별 목록을 승인합니다. Workshop은 `run.json`에 적힌 값을 [core.py](../workshop/core.py)의 계약과 맞춰 봅니다.

### 파일은 어디에 있나요?

| 위치 | 내용과 접근 범위 |
| --- | --- |
| `input/` | 촬영 원본. 사용자와 로컬 Workshop만 접근 |
| `work/film-flow/RUN_ID/` | 한 작품의 기록. 각 세션은 맡은 파일만 사용 |
| 그 안의 `packets/` | 사용자가 특정 세션 하나에 허락한 자료 묶음(packet) |
| 그 안의 `pilot/`, `revisions/` | 시안과 본편의 편집 입력. 각 작성자는 자기 폴더만 사용 |
| 그 안의 `private/` | 보호 결정, 구간본, 시사본과 동결 기록. 사용자와 Workshop 전용 |
| `output/film-flow/RUN_ID/r01/a01/master.mp4` | 본편 첫 판(`r01`)의 첫 출력(`a01`) 예시 |

사용자가 파일 하나를 특정 세션에 보여 주도록 허락 범위 안에서 지정하는 일을 **해제**라고 합니다. Workshop이 해제된 사본을 그 세션의 packet에 넣습니다. [폴더별 상세 구조](workspace.ko.md#폴더-구조)와 [자료를 전달하는 순서](../workshop/README.ko.md#허락-해제-전달)를 함께 참고하세요.

## 작업실을 구성하는 여섯 영역

![기반부터 제작 엔진까지 쌓인 여섯 구축 층](figures/layers.ko.svg)

[도식 크게 보기](figures/layers.ko.svg) · [HTML 원본](figures/layers.ko.html)

P1~P6는 프로젝트를 구축한 묶음에 붙인 이름입니다. [로컬 스킬](skills.ko.md)과 제작 키트에 적힌 P1·P2는 v1.2.0 기능의 개발 순서로, 이 표와 다릅니다. 작품 한 편을 만드는 단계는 [제작 흐름](workflow.ko.md)에서 따로 설명합니다.

| 구분 | 내용 |
| --- | --- |
| P1 | 프로젝트 기반 |
| P2 | 취향과 재생 |
| P3 | 로컬 스킬 |
| P4 | 최초 레퍼런스 연구 |
| P5 | 편집 재료 |
| P6 | 제작 엔진 |

## 장면 하나가 지나가는 길

항구 영상을 등록하면 Workshop이 번호와 버전을 `sources.json`에 남기고 화면 속 모든 사람을 가립니다. 사용자는 자신의 기기에서 원본을 확인하고 주인공을 고릅니다. [항구 이야기](workflow.ko.md#항구-이야기)에서는 감독을 아직 정하지 않아 Coordinator가 허락된 보호본에서 친구가 질문한 뒤 걸어 나가는 순간을 먼저 기록합니다. 이후 사용자가 고른 감독이 이 장면을 본편에 넣습니다.

Workshop은 미리보기를 만들 때 추적 결과, 방향, 지명, 피부 보정 위치, 편집 정보를 함께 고정합니다. 이를 **동결**이라고 합니다. 감독이 받은 보호본의 범위를 벗어나는 구간, 얼굴, 소리는 쓸 수 없습니다. 결과는 `private/`에 두고 감독도 해제된 사본으로 봅니다. 사용자가 편집본을 승인하면 Workshop이 동결한 정보와 원본으로 Master를 출력합니다. 이때 얼굴을 다시 찾지 않습니다. 그사이 허락을 철회했거나, 보호가 더 엄격해졌거나, 도구가 바뀌었다면 출력하지 않습니다.

## 승인 1 뒤의 인수인계

각 세션은 Workshop을 직접 실행하지 않습니다. 파일이나 값을 남기면 Coordinator가 요청을 전하고, Workshop은 번호와 상태를 돌려줍니다. 사용자가 Pilot을 고른 뒤 감독이 첫 구간본을 보기까지는 다음 순서로 진행합니다.

| 순서 | 맡는 쪽 | 받은 것 | 남기거나 건네는 것 |
| --- | --- | --- | --- |
| 1 | Coordinator | 사용자의 승인 문장 | `run.json`의 승인 1, 작품 내용을 뺀 짧은 후속 요청 |
| 2 | Coordinator | 감독의 질문과 Orca의 세션 기록 | Pilot을 만든 세션과 같은지 확인하고 `run.json`의 `director`에 기록 |
| 3 | 사용자 | 같은 세션이라는 확인과 실제 격리 설정 | 고친 실작 허용 기록, `r01`만 맡는 새 packet과 허락 |
| 4 | 로컬 Workshop | 해제할 자료의 번호 | `packets/`에 놓인 보호본 사본 |
| 5 | Director | 보호본과 사용자의 승인 문장 | `revisions/r01/`의 `story.md`와 `edit.json`, 볼 구간의 시작과 끝 |
| 6 | 로컬 Workshop | Coordinator가 그대로 전한 `range` 값 | `private/`에 만든 구간본과 결과 번호 |
| 7 | 로컬 Workshop | 허락 범위 안의 해제 요청 | 감독의 packet에 놓인 구간본 사본 |

Pilot의 권한은 본편으로 이어지지 않습니다. 세션이 바뀌었거나 확인할 수 없으면 2번에서 멈춥니다. 명령은 [본편 권한](../workshop/README.ko.md#승인-1-뒤에-본편-권한을-새로-줍니다)에 있습니다.

## 직접 그린 그래픽이 지나가는 길

```text
감독          gfx/lamp/index.tsx와 requests/q07.json 작성
  ↓ Coordinator가 요청 번호 q07 전달
사용자        gfx export로 소스와 키트를 고정 → 작업 번호 j01 발급 → 묶음을 VM으로 옮김
  ↓
렌더 VM       무음 투명 영상과 영수증 생성
  ↓ 사용자가 다시 옮김
사용자        gfx accept에서 j01의 영상을 보고 수락
  ↓ Coordinator가 번호와 상태 전달
감독          edit.json에 j01 배치 → range로 앞뒤 대화와 함께 확인
```

`q07`과 `j01`은 예시입니다. 감독이 요청 번호를 정하고 Workshop이 묶음을 만들 때 [별도의 작업 번호](../workshop/gfx.py)를 매깁니다.

Workshop은 감독의 코드를 이 기기에서 실행하지 않습니다. 돌아온 영상은 다시 인코딩해 투명 그림으로만 얹습니다. 자막과 지명은 그림에 맡기지 않고 Workshop이 확인한 대사와 공개 지명으로만 그립니다.

장면 합성은 **이미 가린 화면**에만 적용합니다. 사람의 윤곽과 따라갈 대상의 위치는 미리보기를 만들 때 한 번 구해 `private/`에 동결합니다. Master는 그래픽 코드를 다시 실행하거나 윤곽을 다시 찾지 않습니다.

## 기능 조회표

하고 싶은 일에서 출발해 필요한 도구와 한계를 찾는 표입니다. **렌더 VM은 새 그림을 그릴 때만 필요합니다.** Python CLI, VM 렌더, 장면 합성, 실제 영상 편집은 아직 실행하지 않았으므로 결과의 품질은 확인하지 못했습니다.

| 하고 싶은 일 | 쓰는 명령이나 필드 | 처리하는 도구 | 렌더 VM | 알아 둘 한계 |
| --- | --- | --- | --- | --- |
| 주인공 외의 사람 가리기 | `guard scan`, `guard review` | FilmVision | 필요 없음 | 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있어 사용자가 확인 |
| 말이 나오는 곳 찾기 | `transcribe` | MLX Whisper large v3 | 필요 없음 | 모델을 미리 준비해야 함. 전사는 시청을 대신하지 않음 |
| 돌아간 화면 바로 세우기 | `orient` | FilmVision | 필요 없음 | 화면에서 본 근거가 필요함 |
| 두 기기의 같은 순간 맞추기 | `clock` | Python | 필요 없음 | 같은 소리나 동작으로 확인해야 함 |
| 컷과 소리 다듬기 | `edit.json` | Python, FFmpeg | 필요 없음 | 촬영한 대화와 현장음만 사용 |
| HDR 영상의 색 변환 | HLG, PQ 입력 | FFmpeg | 필요 없음 | 원본에서 SDR Rec.709로 한 번만 변환 |
| 확대와 24·25·30 리듬 | `zoom`, `cadence`, `speed` | Python, FilmVision | 필요 없음 | 완성본은 언제나 30fps |
| 자막과 지명의 모양 바꾸기 | `captions`, `titles`, `style_ref` | FFmpeg | 필요 없음 | 대사의 시각과 공개 지명은 Workshop이 정한 규칙을 따름 |
| 약한 피부 보정 | `skin` | FilmVision | 필요 없음 | 사용자가 허락한 주인공의 얼굴에만 적용 |
| 준비한 투명 이미지나 영상 얹기 | `overlays`의 `source` | Python, FFmpeg | 필요 없음 | 투명 PNG나 알파 MOV를 먼저 등록하고, 그 안의 사람도 가림 |
| 손그림 같은 새 그림 만들기 | `gfx export`, `gfx accept` | Remotion이나 HyperFrames, FFmpeg | **필요** | 900프레임까지. HyperFrames는 VM에 따로 설치 |
| 사람 뒤에 글자 놓기, 대상 따라가기 | `behind_person`, `follow` | FilmVision, FFmpeg | 새 그림을 얹을 때만 | 한 번에 30초까지. 윤곽이나 대상을 놓치면 멈춤 |
| 움직이는 화면, 두 앵글 나란히 놓기 | `moving_frame`, `split` | Python, FFmpeg | 필요 없음 | 같은 순간으로 보이려면 시각을 먼저 맞춰야 함 |
| 그린 모양으로 장면 넘기기 | `matte_transition` | FFmpeg | **필요** | 받아들인 그래픽과 두 컷이 겹친 `dissolve`가 있어야 함 |
| 시사본과 Master 만들기 | `preview`, `master` | Python, FFmpeg, FilmVision | 필요 없음 | 승인 2 뒤 1920×1080, 30fps로 Master 출력 |

9:16 별도 납품, 화면 안정화, 외부 LUT, 목표 LUFS 정규화, 사물 뒤 가림, 배경 복원은 지원하지 않습니다. 필드의 값과 제한은 [Workshop CLI](../workshop/README.ko.md#editjson)에 있습니다.

구현을 더 살펴보려면 보호와 동결은 [protected.py](../workshop/protected.py), 장면 합성은 [compose.py](../workshop/compose.py), 글자 스타일은 [lettering.py](../workshop/lettering.py), 그래픽 전달은 [gfx.py](../workshop/gfx.py)부터 보세요.

## 로컬 엔진의 역할 분담

| 도구 | 맡는 일 |
| --- | --- |
| Python | 계약, 시간 계산, 허락과 철회, 캐시 |
| FFmpeg | 디코드, 색 변환, 합성, 소리, 인코딩 |
| FilmVision | 사람 추적, 가림, 피부, 방향과 확대, 합성에 쓸 사람 윤곽과 대상 추적. macOS의 Vision과 Core Image를 쓰는 작은 Swift 도구 |
| MLX Whisper | 한국어 전사 |
| 렌더 VM | TSX(Remotion)나 HTML(HyperFrames) 그래픽 한 조각. 이 기기와 분리된 오프라인 환경에서만 |

VM을 뺀 나머지는 모두 이 기기 안에서 동작합니다. FilmVision은 누구인지 판단하지 않으며 네트워크를 쓰지 않습니다.

## 지켜야 할 경계

- 원본, 추적 좌표, 위치 정보, 원래 파일 이름은 사용자와 로컬 Workshop만 다룹니다.
- Protected에서는 Coordinator를 포함한 모든 모델 세션은 자기에게 해제된 사본만 볼 수 있어야 합니다. 도구로 격리를 강제할 수 없으면 자료에 접근하기 전에 멈춥니다.
- v1.2.0 및 v1.3.0 Protected Run은 사용자가 [실작 허용 기록](workspace.ko.md#실작-허용-기록)을 적기 전에는 어떤 Workshop 명령도 시작하지 않습니다.
- 감독이 쓴 코드는 렌더 VM에서만 실행합니다. VM이 없다는 이유로 이 기기에서 대신 실행하지 않습니다.
- 외부 모델에 자료를 보내려면 모델별, 자료별로 명시적인 승인을 받습니다.
- 비용이 드는 작업과 작품 공개도 각각 승인을 받습니다.

자세한 권한은 [보호 계약](../workshop/README.ko.md#보호-계약)에 있습니다.

Orca에서 영상과 소리에 접근하는 경로는 아직 실제 작품으로 확인하지 못했습니다. 따로 시험 작업을 만들지 않습니다. 실제 작업에서 필요한 화면이나 소리를 확인할 수 없으면 해당 작업과 그 결과에 의존하는 작업을 멈춥니다.
