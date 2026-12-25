# 구조

[English](architecture.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

방향을 고르기 전에 본편 편집을 멈추는 건 누구일까요? 감독이 고른 컷을 실제 영상으로 만드는 건 어떤 도구일까요? Orca와 Film Flow, Film Me, 사용자의 역할을 나눠 보면 답을 찾을 수 있습니다. 작품 한 편의 흐름이 먼저 궁금하다면 [항구 이야기](workflow.ko.md#항구-이야기)를, 특정 기능의 조건을 찾는다면 [기능 조회표](#기능-조회표)를 보세요.

## 네 영역의 책임

| 영역 | 맡는 일 | 항구 장면의 예 |
| --- | --- | --- |
| Orca | 에이전트 세션을 실행합니다 | 감독 세션을 엽니다 |
| Film Flow | 단계 순서를 정하고 작업을 배정합니다 | 방향을 고르기 전에는 본편 편집을 시작하지 않습니다 |
| Film Me | 촬영분 읽기, 전사, 미리보기, 출력을 로컬에서 처리합니다 | 질문이 들리는 구간을 찾고 미리보기를 만듭니다 |
| 사용자 | 채팅에서 요청하고 시안, 전체 시사본, 납품본을 결정합니다 | 친구가 떠난 뒤의 여백이 좋은지 판단합니다 |

감독이 TSX나 HTML로 새 그림을 그리는 작품에서는 네트워크와 촬영본이 없는 가상 머신(**렌더 VM**)을 하나 더 씁니다.

## Film Flow와 Film Me의 연결

Film Flow와 Film Me는 서로 다른 저장소입니다. Orca에서 Film Me 프로젝트를 열고 `$film-flow`로 요청하면 진행 담당자(Coordinator)가 선택한 스킬에 적힌 제작 절차를 따릅니다. 장면을 고르고 컷을 결정하는 감독(Director)은 별도 세션에서 일합니다. 같은 모델이 두 역할을 맡아도 세션은 나눕니다.

Film Me가 감독에게 제공하는 작업 환경을 **하네스**라고 부릅니다. 감독은 재료를 골라 쓰거나, 고쳐 쓰거나, 직접 새로 그리거나, 쓰지 않을 수 있습니다. 컷은 `edit.json`에 적고 새 그림은 `gfx/`에 그립니다. Workshop이 편집 지시를 처리하면 감독이 편집한 구간의 표본을 보고 다시 편집합니다.

| 구성 | 있는 곳 | 원문 |
| --- | --- | --- |
| 역할, 단계, 결정 | 선택한 `film-flow` v1.4.1 | [SKILL.md](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/SKILL.md) · [단계](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/references/stages.md) · [인수인계](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/references/handoff.md) |
| Coordinator, Director, 선택 역할의 세션 | Orca의 별도 세션 | [모델과 역할](models.ko.md) |
| 입력, 편집, 효과, 출력 | 이 저장소의 `workshop/` | [Workshop CLI](../workshop/README.ko.md) · [명령 진입점](../workshop/__main__.py) |
| 저장소 안의 쓰기 권한 | 이 저장소의 `AGENTS.md` | [작업 지침](../AGENTS.md) |

작품 한 편의 작업과 기록을 **Run**이라고 합니다. 새 Run은 스킬 `1.4.1`, workflow `v7`, Workshop 계약 `1.4`, 엔진 `6`을 쓰며 모드가 없습니다. 기존 Run은 처음의 계약을 유지합니다.

### 새 Run 안에서 일어나는 일

사용자는 채팅만 씁니다. Coordinator는 Workshop의 내부 명령 두 개로 작품을 열고 작업을 배정합니다.

```bash
.venv/bin/python -m workshop start --run ID [--restart OLD] PATH...
.venv/bin/python -m workshop task --run ID --file FILE
```

1. `start`는 작품을 열고 사용자가 지정한 경로만 읽습니다. 계약, owner, 작업공간, 작품을 한 번 기록합니다. 파일 위치, 길이, 트랙, 프레임 시각은 편집에 필요할 때 얻습니다. `--restart OLD`는 이전 작업이 완료되거나 취소된 작품을 새 ID로 다시 만들 때 씁니다.
2. `task`는 역할과 세션, 지시, 허용된 화면과 소리 구간을 기록합니다. 작업자는 [`observe`](../workshop/README.ko.md#observe)로 배정된 원본, 감독이 편집 중인 구간이나 관객이 맡은 시사본 한 판을 살핍니다. 폴더 전체를 한꺼번에 보내지 않습니다.
3. 요청마다 사용한 원본과 편집의 버전을 남깁니다. 둘 중 하나가 바뀌면 늦게 온 결과를 편집에 반영하지 않습니다. 대기 중이거나 진행 중인 요청은 다시 연결하고 두 번 보내지 않습니다.

명령과 형식은 [Workshop 안내](../workshop/README.ko.md)에 있습니다.

### 파일은 어디에 있나요?

| 위치 | 내용 |
| --- | --- |
| `input/` | 읽기 전용 원본 |
| `work/film-flow/RUN_ID/` | 작품의 기록, 편집, 요청 |
| `cache/` | 다시 만들 수 있는 파일 |
| `output/film-flow/RUN_ID/` | 납품 파일. 이전 파일을 덮어쓰지 않음 |

## 작업실을 구성하는 여섯 영역

![기반부터 제작 엔진까지 쌓인 여섯 구축 층](figures/layers.ko.svg)

[도식 크게 보기](figures/layers.ko.svg) · [HTML 원본](figures/layers.ko.html)

P1~P6는 프로젝트를 구축한 묶음에 붙인 이름입니다. [로컬 스킬](skills.ko.md)과 제작 키트에 적힌 P1·P2는 v1.2.0 기능의 개발 순서로, 이 표와 다릅니다. 작품 한 편을 만드는 순서는 [제작 흐름](workflow.ko.md)에서 설명합니다.

| 구분 | 내용 |
| --- | --- |
| P1 | 프로젝트 기반 |
| P2 | 취향과 재생 |
| P3 | 로컬 스킬 |
| P4 | 최초 레퍼런스 연구 |
| P5 | 편집 재료 |
| P6 | 제작 엔진 |

## 시안부터 납품본까지 같은 편집

시안, 구간본, 전체 시사본, 납품본은 같은 편집 자료를 씁니다. Workshop은 시사본을 만들 때 원본 버전, 선택 구간과 프레임 시각, 효과, 소리, 자막, 그래픽을 함께 고정합니다. 이를 **동결**이라고 합니다. 시사본을 승인하면 동결한 편집으로 납품본을 출력합니다.

프레임 시각은 원본의 시간축을 따릅니다. 프레임률이 변하는 영상도 평균값으로 바꾸지 않습니다. 사진은 편집에 적은 시간만큼 보여 줍니다.

원본이 바뀐 것을 발견하면 그 파일을 쓴 컷의 프레임 시각, 효과, 캐시, 이후의 결정만 만료시킵니다. 영향을 받은 시안이나 시사본부터 다시 보여 줍니다. 파일 정보로 판단하므로 같은 정보를 유지한 채 바꿔치기한 파일은 알아채지 못할 수 있습니다.

## 얼굴 가림

기본은 효과 없음입니다. 요청한 가림은 `edit.json`에서 그 컷의 `effects` 목록에 항목 하나로 저장합니다.

```json
{"type":"face_blur","target":"left_person","start_ms":0,"end_ms":1800}
```

- 속도를 조정한 뒤 컷에서 처음 보이는 프레임이 0ms입니다. 시작은 포함하고 끝은 포함하지 않습니다. 원본 10초에서 시작하는 정속 컷이라면 원본 10초 이상 11.8초 미만을 가립니다.
- 위치는 회전한 뒤, 크롭하기 전의 화면을 기준으로 합니다. 크롭하거나 확대해도 가림이 사람을 따라갑니다.
- 요청한 구간에서만 추적합니다. 추적이 불안하면 감독이 다른 컷이나 구도를 씁니다. 꼭 필요한 컷을 살릴 수 없을 때만 사용자에게 묻습니다.

가림은 완성된 영상에 넣는 효과입니다. 작업 중 모델이 보는 자료를 익명으로 만들지 않습니다.

## 직접 그린 그래픽

감독이 `gfx/`에 소스를 쓰고 렌더를 요청합니다. 코드는 VM에서만 실행합니다. VM이 소리 없는 투명 영상을 돌려주면 Workshop이 컷 위에 얹습니다. 자막과 지명은 Workshop이 확인한 대사와 공개 지명으로 그립니다. VM을 쓸 수 없으면 선택 그림은 생략하고, 필수 효과를 만들 수 없을 때는 사용자에게 알립니다.

## 기능 조회표

하고 싶은 일에서 출발해 필요한 도구와 한계를 찾는 표입니다. **렌더 VM은 새 그림을 그릴 때만 필요합니다.** Python CLI, VM 렌더, 장면 합성, 실제 영상 편집은 실제 작품에서 아직 확인하지 못했습니다.

| 하고 싶은 일 | 쓰는 필드나 작업 | 처리하는 도구 | 렌더 VM | 알아 둘 한계 |
| --- | --- | --- | --- | --- |
| 요청한 얼굴 가리기 | `effects`의 `face_blur` | FilmVision | 필요 없음 | 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있음 |
| 짧은 구간 살피기 | `observe` | FFmpeg | 필요 없음 | 한 번에 최대 30초와 48장. 표본 사이의 짧은 동작을 놓칠 수 있음 |
| 허용 구간에서 말이 나오는 곳 찾기 | `observe --sound --transcribe` | MLX Whisper large v3 | 필요 없음 | 로컬 모델이 필요함. 전사만으로 목소리의 질을 판단할 수 없음 |
| 돌아간 화면 바로 세우기 | 회전 정보나 지정한 회전 | Workshop | 필요 없음 | 사용하는 컷에 적용 |
| 두 기기의 같은 순간 맞추기 | `clock` | Python | 필요 없음 | 같은 소리나 동작으로 확인해야 함 |
| 컷과 소리 다듬기 | `edit.json` | Python, FFmpeg | 필요 없음 | 촬영한 대화와 현장음만 사용 |
| HDR 영상의 색 변환 | HLG, PQ 입력 | FFmpeg | 필요 없음 | 원본에서 SDR Rec.709로 한 번만 변환 |
| 확대와 24·25·30 리듬 | `zoom`, `cadence`, `speed` | Python, FilmVision | 필요 없음 | 완성본은 언제나 30fps |
| 자막과 지명의 모양 바꾸기 | `captions`, `titles`, `style_ref` | FFmpeg | 필요 없음 | 자막 시각은 녹음된 말에 맞춤. 지명은 두 줄, 80자까지 |
| 준비한 투명 이미지나 영상 얹기 | `overlays`의 `source` | Python, FFmpeg | 필요 없음 | 투명 PNG나 알파 MOV |
| 손그림 같은 새 그림 만들기 | `gfx/`의 소스 | Remotion이나 HyperFrames, FFmpeg | **필요** | 900프레임까지. HyperFrames는 VM에 따로 설치 |
| 사람 뒤에 글자 놓기, 대상 따라가기 | `behind_person`, `follow` | FilmVision, FFmpeg | 새 그림을 얹을 때만 | 한 번에 30초까지. 윤곽이나 대상을 놓치면 멈춤 |
| 움직이는 화면, 두 앵글 나란히 놓기 | `moving_frame`, `split` | Python, FFmpeg | 필요 없음 | 같은 순간으로 보이려면 시각을 먼저 맞춰야 함 |
| 그린 모양으로 장면 넘기기 | `matte_transition` | FFmpeg | **필요** | 완성된 그래픽과 두 컷이 겹친 `dissolve`가 있어야 함 |
| 시사본과 납품본 만들기 | `preview`, `master` | Python, FFmpeg, FilmVision | 필요 없음 | 시사본 승인 뒤 1920×1080, 30fps로 출력 |

피부 보정(`skin`)은 앞선 계약에만 있으며 1.4에서는 받지 않습니다. 9:16 별도 납품, 화면 안정화, 외부 LUT, 목표 LUFS 정규화, 사물 뒤 가림, 배경 복원은 지원하지 않습니다. 필드의 값과 제한은 [Workshop CLI](../workshop/README.ko.md#editjson)에 있습니다. 구현은 장면 합성의 [compose.py](../workshop/compose.py), 글자 스타일의 [lettering.py](../workshop/lettering.py), 그래픽의 [gfx.py](../workshop/gfx.py)부터 보세요.

## 로컬 엔진의 역할 분담

| 도구 | 맡는 일 |
| --- | --- |
| Python | 계약, 시간 계산, 요청, 캐시 |
| FFmpeg | 디코드, 색 변환, 합성, 소리, 인코딩 |
| FilmVision | 사람 추적, 가림, 확대, 합성에 쓸 윤곽과 대상 추적. macOS의 Vision과 Core Image를 쓰는 작은 Swift 도구 |
| MLX Whisper | 한국어 전사 |
| 렌더 VM | TSX(Remotion)나 HTML(HyperFrames) 그래픽. 이 기기와 분리된 오프라인 환경에서만 |

VM을 뺀 나머지는 모두 이 기기 안에서 동작합니다. FilmVision은 누구인지 판단하지 않으며 네트워크를 쓰지 않습니다.

## 지켜야 할 경계

- 원본은 읽기만 합니다. 사용자가 지정한 경로 안에서만 찾고 밖으로 이어지는 링크를 따라가지 않습니다.
- 배정한 작업에 필요한 장면과 소리가 그 모델의 제공사에 전달될 수 있습니다. 첫 응답에서 한 번 알립니다. 사용자가 제한한 폴더, 장면, 모델, 외부 전송은 배정 전에 반영합니다.
- 추가 비용, 공개 게시, 제작 외부로의 전달, 지정 모델 변경은 각각 사용자의 명시적인 결정이 필요합니다.
- 감독이 쓴 코드는 이 기기에서 실행하지 않습니다.

Orca에서 화면과 소리에 접근할 수 있는지는 아직 확인하지 못했습니다. 작업자가 필요한 구간을 보거나 듣지 못하면 그 공백을 알립니다.

## 재개 전용 · 계약 1.0~1.3

아래 내용은 v1.4.0 이전에 시작한 Run에만 적용합니다. 처음의 스킬, owner, 작업공간, 계약, 기록된 모드를 유지합니다. 이전 스킬은 [v1.3.0 태그](https://github.com/soom-kang/film-flow/tree/v1.3.0/skills/film-flow)에 있습니다.

![실행, 진행 권한, 로컬 도구, 사용자의 판단의 연결 관계](figures/architecture.ko.svg)

[도식 크게 보기](figures/architecture.ko.svg) · [HTML 원본](figures/architecture.ko.html)

계약 1.3 Run은 엔진 `5`와 고정된 Protected 또는 Personal 모드를 씁니다. Workshop은 `run.json`의 값을 [core.py](../workshop/core.py)의 계약과 맞춰 봅니다. `packets/`에는 사용자가 특정 세션 하나에 허락한 사본을, `private/`에는 사용자와 Workshop만 쓰는 보호 결정, 구간본, 시사본, 동결 기록을 둡니다. 허락 범위 안에서 파일 하나를 특정 세션에 지정하는 일을 **해제**라고 합니다. [작업공간](workspace.ko.md#재개-전용--계약-1013)과 [전달 순서](../workshop/README.ko.md#허락-해제-전달)를 참고하세요.

### 승인 1 뒤의 인수인계

각 세션은 Workshop을 직접 실행하지 않습니다. 파일이나 값을 남기면 Coordinator가 요청을 전하고, Workshop은 번호와 상태를 돌려줍니다.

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

### 직접 그린 그래픽이 지나가는 길

1. 감독이 `gfx/lamp/index.tsx`와 `requests/q07.json`을 씁니다. Coordinator가 `q07`을 전합니다.
2. 사용자가 `gfx export`로 소스와 키트를 고정합니다. Workshop이 [별도의 작업 번호](../workshop/gfx.py)를 매깁니다. 여기서는 `j01`입니다. 사용자가 묶음을 VM으로 옮깁니다.
3. VM이 무음 투명 영상과 영수증을 만듭니다. 사용자가 둘을 다시 옮깁니다.
4. 사용자가 `gfx accept`에서 `j01`의 영상을 보고 수락합니다. Coordinator가 번호와 상태를 전합니다.
5. 감독이 `edit.json`에 `j01`을 배치하고 `range`로 앞뒤 대화와 함께 봅니다.

장면 합성은 이미 가린 화면에만 적용합니다. 사람의 윤곽과 대상의 위치는 미리보기를 만들 때 한 번 구해 `private/`에 동결합니다. Master는 그래픽 코드를 다시 실행하거나 윤곽을 다시 찾지 않습니다. 허락을 철회했거나, 보호가 더 엄격해졌거나, 도구가 바뀌었다면 출력하지 않습니다.

### 접근 경계

- 원본, 추적 좌표, 위치 정보, 원래 파일 이름은 사용자와 로컬 Workshop만 다룹니다.
- Protected에서는 Coordinator를 포함한 모든 모델 세션이 자기에게 해제된 사본만 볼 수 있어야 합니다. 도구로 격리를 강제할 수 없으면 자료에 접근하기 전에 멈춥니다.
- v1.2.0과 v1.3.0 Protected Run은 유효한 [실작 허용 기록](workspace.ko.md#실작-허용-기록)이 있어야 Workshop 명령을 쓸 수 있습니다.
- 외부 모델에 자료를 보내려면 모델별, 자료별로 명시적인 승인을 받습니다.

`guard scan`, `guard review`, `orient`는 이 계약들에서 쓰는 명령입니다. 자세한 권한은 [보호 계약](../workshop/README.ko.md#보호-계약)에 있습니다.
