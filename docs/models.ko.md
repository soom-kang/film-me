# 모델과 역할

[English](models.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

[항구 이야기](workflow.ko.md#항구-이야기)에서는 Astra 6.3이 진행을 맡고, Astra 6.3과 Claude Opus 5.6이 각각 시안을 만듭니다. 사용자가 Opus를 감독으로 고르면, 완성된 시사본은 새 Astra 세션이 첫 관객으로 봅니다. 같은 Astra라도 진행 담당자, 감독 후보, 관객은 서로 다른 세션입니다.

![Coordinator, Director, Scout, Audience의 역할과 필요할 때만 쓰는 기술 자문](figures/roles.ko.svg)

[도식 크게 보기](figures/roles.ko.svg) · [HTML 원본](figures/roles.ko.html)

## 모델 조회표

`--agent`는 Orca가 실행할 에이전트, `--model`은 모델 ID, `--effort`는 추론 강도입니다. 배정 기준은 [Film Flow v1.2.0의 역할 표](https://github.com/soom-kang/film-flow/blob/v1.2.0/skills/film-flow/SKILL.md#roles-and-models)입니다. 그래픽을 추가해도 역할, 세션 수, 승인 횟수는 늘지 않습니다.

| 역할 | 참여하는 때 | 맡는 일 | `--agent` | `--model` | `--effort` |
| --- | --- | --- | --- | --- | --- |
| Coordinator | 언제나. Brief부터 Master까지 | 새 Run 시작, 진행 관리, Master 발행 | `codex` | `gpt-6.3-astra` | `xhigh` |
| Astra 감독 | 감독으로 지정했거나 후보를 비교할 때 | Story부터 Polish까지 연출 | `codex` | `gpt-6.3-astra` | `xhigh` |
| Opus 감독 | 감독으로 지정했거나 후보를 비교할 때 | Story부터 Polish까지 연출 | `claude` | `claude-opus-5-6` | `xhigh` |
| Astra 감독 작품의 Audience | Review에서 한 번 | 완성된 흐름을 처음 보는 관객으로 감상 | `claude` | `claude-opus-5-6` | `high` |
| Opus 감독 작품의 Audience | Review에서 한 번 | 완성된 흐름을 처음 보는 관객으로 감상 | `codex` | `gpt-6.3-astra` | `high` |
| Scout | **선택.** 대규모 촬영분의 Discover | 필수 구간 관찰 | `antigravity` | `gemini-helium` | `medium` |
| Close look | **선택.** Scout가 판단을 보류한 구간 | 의미가 모호한 구간의 정밀 관찰 | `antigravity` | `gemini-4-neon` | `high` |
| 기술 자문 | **선택.** 코덱이나 렌더 오류로 막혔을 때 | 정리된 오류 문구를 읽고 해결 방법 제안. 편집과 코드 작성은 하지 않음 | `codex` | `gpt-6.2-sol` | `medium` |

Coordinator는 요청한 모델과 effort, Orca가 실제로 보고한 값을 따로 기록합니다. 서로 다르면 해당 역할을 멈추고 사용자에게 묻습니다. 감독을 비교할 때는 Astra와 Opus가 한 명씩 참여합니다. 선택되지 않은 후보의 작업은 시안으로 끝납니다. 추가 역할을 부르기 전에 자료 전송과 호출에 필요한 허락을 받습니다.

Director는 Coordinator와 분리된 세션을 씁니다. 선정된 감독은 Polish까지 같은 세션을 유지합니다. 항구 장면에서 정한 웃음의 호흡을 마지막 조정까지 이어 가기 위해서입니다.

## 역할별로 받는 자료

모든 역할은 격리된 세션에서 자기에게 해제된 사본만 봅니다. Coordinator도 원본이나 다른 역할의 사본을 열지 않습니다.

| 역할 | 해제할 수 있는 자료 |
| --- | --- |
| Coordinator | 감독 미정인 소규모 작품에서 관찰할 사건 하나, 진행에 필요한 기록 |
| Director | 맡은 범위의 보호 영상과 소리, 전사, 지명 요약, 자기 판의 부분 렌더와 전체 시사본. 지정했거나 승인 1에서 고른 뒤에는 사용자가 고른 재료, 키트, 스킬 지침, 참고 카드 |
| Scout, Close look | 배정된 구간의 보호 영상과 소리 |
| 비교 후보 | 두 후보에게 똑같은 사건 하나의 보호본과 소리, 중립 Brief, 공통 연출 안내 |
| Audience | 첫 번째 안전한 전체 `preview.mp4`, 짧은 대상 관객 설명 |
| 기술 자문 | 정리된 오류 문구. 미디어는 주지 않음 |

얼굴, 음성, 모델, 세션은 사용자가 따로 허락합니다. 첫 전달 전에는 packet 하나를 역할, 모델, 세션, 목적 하나에 묶고 격리가 걸려 있는지 확인합니다. 세션이나 모델이 바뀌면 허락이 이어지지 않으므로, 그 역할을 멈추고 이전 packet과 허락을 거둔 뒤 새로 시작합니다. 방법은 [허락, 해제, 전달](../workshop/README.ko.md#허락-해제-전달)에 있습니다.

## 세션 수

| 구성 | 기본 세션 |
| --- | --- |
| 소규모, 감독 지정 | Coordinator, Director, Audience로 3개 |
| 대규모 | Scout 1개 추가 |
| 감독 후보 비교 | 비교 후보 1개 추가 |

대규모 촬영분으로 두 감독을 비교하면 기본 5개 세션을 씁니다. 정밀 관찰과 기술 자문은 필요할 때 별도로 추가합니다. 한 세션에서 모델을 여러 번 호출할 수 있으므로 비용을 계산할 때는 호출량도 따로 확인해야 합니다.

## Audience의 첫 감상

![Astra 감독은 Opus가, Opus 감독은 Astra가 독립 시청을 맡는 구성](figures/audience.ko.svg)

[도식 크게 보기](figures/audience.ko.svg) · [HTML 원본](figures/audience.ko.html)

Astra가 감독이면 Opus 5.6 high가, Opus가 감독이면 Astra 6.3 high가 Audience를 맡습니다. 새 격리 세션에 첫 안전한 전체 `preview.mp4`와 짧은 대상 관객 설명만 전달합니다. Audience는 되감지 않고 한 번 봅니다.

사용자가 같은 판을 끝까지 본 뒤 Audience의 감상을 공개합니다. 예를 들어 친구가 걸어 나간 이유를 Audience가 이해하지 못했다면, 사용자는 자신의 첫인상과 비교해 수정 여부를 정합니다. 수정본은 사용자가 전체를 다시 보며 Audience의 감상은 첫 판에만 해당합니다. 다른 판을 독립 시청하려면 추가 호출 승인이 필요합니다.

Audience가 받는 파일은 사용자가 보는 파일과 해시가 같아야 합니다. Audience에게 허락할 수 없는 얼굴이나 소리가 들어 있으면 다른 판으로 대신하지 않고 Review를 보류합니다.

직접 그린 그림이 보이는 시사본은 사용자가 끝까지 본 뒤 자신의 터미널에서 해제해야 Audience에게 갑니다. 그림으로 그린 글자나 얼굴은 Workshop이 알아낼 수 없기 때문입니다.

비교 후보와 Audience에게는 개인 취향, 카드, 스킬, 재료 목록과 제작 키트, 공유 폴더, 해제 기록을 전달하지 않습니다. 어떤 역할이든 도구로 격리를 강제할 수 없으면 접근 전에 멈춥니다.

## 사용량을 줄이는 근거

- 소규모 작품에서는 Scout를 생략합니다.
- 대규모 관찰은 Scout가 맡고, Close look은 Discover에서 관찰한 원본 총길이의 10% 이내로 제한합니다.
- 감독 후보는 같은 짧은 사건으로 비교합니다.
- Audience는 기본적으로 한 번만 참여합니다.
- 그래픽 렌더, 합성, 추적은 로컬 도구가 하므로 모델을 부르지 않습니다. 감독이 소스를 쓰고 고치는 호출은 늘 수 있습니다.
- Master에서는 새로운 모델 작업 없이 Workshop으로 출력합니다.

이 항목은 작업 범위를 줄이는 설계 근거입니다. 실제 작품의 절감액, 절감률, 소요 시간은 측정하지 않았습니다. 유료 사용 기본 한도는 0입니다. 사용자가 정한 총한도를 넘길 수 있거나 필요한 사용량을 측정할 수 없으면 다음 호출을 보류합니다. 모델과 자료별 전송 승인, 건별 비용 승인도 [제작 흐름](workflow.ko.md)의 진행 조건과 함께 확인해야 합니다.
