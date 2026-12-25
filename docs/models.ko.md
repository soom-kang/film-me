# 모델과 역할

[English](models.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

[항구 이야기](workflow.ko.md#항구-이야기)에서는 Astra 6.3이 진행을 맡고, Astra 6.3과 Claude Opus 5.6이 각각 시안을 만듭니다. 사용자가 마음에 드는 편을 고르면 그 감독이 끝까지 맡습니다. 세션과 모델, 작업 배정은 진행 담당자(Coordinator)가 관리합니다. 사용자가 세션을 찾거나 설정을 확인하지 않습니다.

![Coordinator, Director, Scout, Audience의 역할과 필요할 때만 쓰는 기술 자문](figures/roles.ko.svg)

[도식 크게 보기](figures/roles.ko.svg) · [HTML 원본](figures/roles.ko.html)

## 모델 조회표

`--agent`는 Orca가 실행할 에이전트, `--model`은 모델 ID, `--effort`는 추론 강도입니다. 배정 기준은 [Film Flow의 역할 표](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/SKILL.md#roles-and-models)입니다.

| 역할 | 참여하는 때 | 맡는 일 | `--agent` | `--model` | `--effort` |
| --- | --- | --- | --- | --- | --- |
| Coordinator | 요청부터 납품까지 | 새 Run 시작, 진행 관리, 출력 요청 | `codex` | `gpt-6.3-astra` | `xhigh` |
| Astra 감독 | 감독으로 지정했거나 후보를 비교할 때 | 이야기부터 마무리까지 연출 | `codex` | `gpt-6.3-astra` | `xhigh` |
| Opus 감독 | 감독으로 지정했거나 후보를 비교할 때 | 이야기부터 마무리까지 연출 | `claude` | `claude-opus-5-6` | `xhigh` |
| Astra 감독 작품의 Audience | **선택** | 처음 보는 관객으로 감상 | `claude` | `claude-opus-5-6` | `high` |
| Opus 감독 작품의 Audience | **선택** | 처음 보는 관객으로 감상 | `codex` | `gpt-6.3-astra` | `high` |
| Scout | **선택.** 대량 촬영분 | 감독을 위해 촬영분 관찰 | `antigravity` | `gemini-helium` | `medium` |
| Close look | **선택.** Scout가 판단을 보류한 구간 | 의미가 모호한 구간의 정밀 관찰 | `antigravity` | `gemini-4-neon` | `high` |
| 기술 자문 | **선택.** 코덱이나 렌더 오류로 막혔을 때 | 정리된 오류 문구를 읽고 해결 방법 제안. 편집과 코드 작성은 하지 않음 | `codex` | `gpt-6.2-sol` | `medium` |

## 모델을 쓸 수 없을 때

| 쓸 수 없는 역할 | 진행 방법 |
| --- | --- |
| Scout, Close look, Audience | 생략하고 계속합니다 |
| 감독을 지정하지 않았고 후보 중 한 명 | 로컬 준비를 마친 뒤 가능한 감독 한 명으로 진행할지 묻습니다 |
| 한 후보. 사용자가 이미 다른 감독을 지정함 | 묻지 않고 계속합니다 |
| 꼭 필요한 감독 | 가능한 로컬 준비까지 하고 제약을 설명합니다 |
| 두 후보 모두 | 그 단계에서 멈춥니다. 다른 모델로 자동 대체하지 않습니다 |

지정한 모델을 바꾸거나 비용을 더 쓰는 일은 언제나 사용자가 결정합니다.

## 역할별로 쓰는 자료

| 역할 | 자료 |
| --- | --- |
| Coordinator | 사용자의 요청, 진행 기록, 작업 배정에 필요한 정보 |
| Director | 맡은 컷의 영상, 소리, 대사와 자기 편집의 구간본, 시사본 |
| 비교 후보 | 두 후보에게 같은 사건, 소리, 연출 지시. 상대의 결과는 보지 않음 |
| Scout, Close look | 배정된 구간의 영상과 소리 |
| Audience | 전체 시사본과 짧은 대상 관객 설명 |
| 기술 자문 | 민감한 내용을 지운 오류 문구 |

자료는 폴더가 아니라 컷 단위로 전달합니다. 배정한 작업에 필요한 장면과 소리가 해당 모델의 제공사에 전달될 수 있으며 첫 응답에서 한 번 알립니다. 요청할 때 폴더, 장면, 모델 또는 외부 전송을 제외하면 작업을 배정하기 전에 반영합니다.

## 세션 수

감독을 지정하면 Coordinator와 Director 두 세션을 씁니다. 비교할 때는 후보 한 명이 더 필요합니다. Scout, Close look, Audience, 기술 자문은 쓸 때마다 한 세션씩 늘어납니다. 선택되지 않은 후보의 작업은 시안으로 끝납니다. 선택된 감독은 같은 세션을 유지해 웃음의 호흡을 마지막 컷까지 이어 갑니다.

## Audience의 감상

새 Audience 세션이 전체 시사본을 보고 첫인상을 적을 수 있습니다. 친구가 걸어 나간 이유를 Audience가 이해하지 못했다면, 사용자의 첫인상과 비교해 수정 여부를 정하세요. 감상은 선택적인 연출 참고입니다. 점수나 검사가 아니며 승인 조건도 아닙니다.

## 사용량을 줄이는 근거

소량 촬영분에서는 Scout를 생략합니다. 두 후보는 같은 짧은 사건으로 작업합니다. 렌더, 합성, 추적은 로컬 도구가 하므로 모델을 부르지 않습니다. 감독이 그래픽 소스를 쓰고 고치는 호출은 늘 수 있습니다. 납품본은 Workshop만으로 출력합니다. 실제 작품의 절감액과 소요 시간은 측정하지 않았습니다.

## 재개 전용 · 계약 1.0~1.3

아래 규칙은 v1.4.0 이전에 시작한 Run을 [처음의 스킬](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/SKILL.md#roles-and-models)로 이어 갈 때 씁니다.

![Astra 감독은 Opus가, Opus 감독은 Astra가 독립 시청을 맡는 구성](figures/audience.ko.svg)

[도식 크게 보기](figures/audience.ko.svg) · [HTML 원본](figures/audience.ko.html)

- 요청한 모델과 effort, Orca가 보고한 값을 따로 기록합니다. 서로 다르면 해당 역할을 멈추고 사용자에게 묻습니다.
- 모든 역할은 자기에게 해제된 사본만 봅니다. Coordinator도 원본이나 다른 역할의 사본을 열지 않습니다. packet 하나를 역할, 모델, 세션, 목적 하나에 묶습니다. 세션이나 모델이 바뀌면 그 역할을 멈추고 이전 packet과 허락을 거둔 뒤 새로 시작합니다. 방법은 [허락, 해제, 전달](../workshop/README.ko.md#허락-해제-전달)에 있습니다.
- 이 Run에서는 Audience가 필수입니다. 첫 안전한 전체 `preview.mp4`를 되감지 않고 한 번 봅니다. 사용자가 같은 판을 끝까지 본 뒤 감상을 공개합니다. 두 파일의 해시가 같아야 합니다. Audience에게 허락할 수 없는 얼굴이나 소리가 있으면 Review를 보류합니다. 직접 그린 그림이 보이면 사용자가 끝까지 본 뒤 자신의 터미널에서 해제합니다.
- 추가 호출과 전송마다 허락을 받습니다. Close look은 Discover에서 관찰한 원본 총길이의 10% 이내로 제한합니다. 유료 사용 기본 한도는 0입니다. 총한도를 넘길 수 있거나 사용량을 측정할 수 없으면 다음 호출을 보류합니다.
- 비교 후보와 Audience에게는 개인 취향, 카드, 스킬, 재료 목록과 제작 키트, 공유 폴더, 해제 기록을 전달하지 않습니다. Protected에서는 도구로 격리를 강제할 수 없으면 접근 전에 멈춥니다.
