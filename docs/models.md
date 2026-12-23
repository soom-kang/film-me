# 모델과 역할

[문서 목록](README.md)

모델은 맡을 일에 맞춰 배정합니다. 기준 문서는 전역 Film Flow v1.0.0, workflow v7의 `SKILL.md`입니다.

![Coordinator, Director, Scout, Audience의 역할과 필요할 때만 쓰는 기술 자문](figures/roles.svg)

[도식 원본](figures/roles.html)

## 역할별 배정

| 역할 | 모델과 effort | 맡는 일 |
| --- | --- | --- |
| Coordinator | Codex Astra 6.3 xhigh | 새 Run 시작, 진행 관리, Master 발행 |
| Director | Astra 6.3 xhigh 또는 Claude Opus 5.6 xhigh | Story부터 Polish까지 연출 |
| Scout | Gemini Helium medium | 대규모 촬영분의 필수 구간 관찰 |
| Close look | Gemini Neon high | 의미가 모호한 구간의 정밀 관찰 |
| Audience | 감독과 다른 계열의 high | 완성된 흐름을 처음 보는 관객으로 감상 |
| 기술 자문 | Sol 6.2 medium | 코덱과 렌더 장애 자문 |

요청한 모델과 effort를 Orca가 보고한 값과 따로 기록합니다. 일치하지 않으면 중단합니다. 감독을 비교하면 Astra와 Opus가 한 명씩 참여합니다.

Director는 Coordinator와 분리된 세션을 씁니다. 선정된 감독은 Polish까지 같은 세션을 유지합니다. 항구 장면에서 정한 웃음의 호흡을 마지막 조정까지 이어 가기 위해서입니다.

## 세션 수

| 구성 | 기본 세션 |
| --- | --- |
| 소규모, 감독 지정 | Coordinator, Director, Audience로 3개 |
| 대규모 | Scout 1개 추가 |
| 감독 후보 비교 | 비교 후보 1개 추가 |

대규모 촬영분으로 두 감독을 비교하면 기본 5개 세션을 씁니다. 정밀 관찰과 기술 자문은 필요할 때 별도로 추가합니다. 한 세션에서 모델을 여러 번 호출할 수 있으므로 비용을 계산할 때는 호출량도 따로 확인해야 합니다.

## Audience의 첫 감상

![Astra 감독은 Opus가, Opus 감독은 Astra가 독립 시청을 맡는 구성](figures/audience.svg)

[도식 원본](figures/audience.html)

Astra가 감독이면 Opus 5.6 high가, Opus가 감독이면 Astra 6.3 high가 Audience를 맡습니다. 새 격리 세션에 첫 안전한 전체 `preview.mp4`와 짧은 대상 관객 설명만 전달합니다. Audience는 되감지 않고 한 번 봅니다.

사용자가 같은 판을 끝까지 본 뒤 Audience의 감상을 공개합니다. 예를 들어 친구가 걸어 나간 이유를 Audience가 이해하지 못했다면, 사용자는 자신의 첫인상과 비교해 수정 여부를 정합니다. 수정본은 사용자가 전체를 다시 보며 Audience의 감상은 첫 판에만 해당합니다. 다른 판을 독립 시청하려면 추가 호출 승인이 필요합니다.

비교 후보와 Audience에게는 개인 취향, 카드, 스킬, 공유 폴더를 전달하지 않습니다. 도구로 격리를 강제할 수 없으면 접근 전에 멈춥니다.

## 사용량을 줄이는 근거

- 소규모 작품에서는 Scout를 생략합니다.
- 대규모 관찰은 Scout가 맡고, Close look은 Discover에서 관찰한 원본 총길이의 10% 이내로 제한합니다.
- 감독 후보는 같은 짧은 사건으로 비교합니다.
- Audience는 기본적으로 한 번만 참여합니다.
- Master에서는 새로운 모델 작업 없이 Workshop으로 출력합니다.

이 항목은 작업 범위를 줄이는 설계 근거입니다. 실제 작품의 절감액, 절감률, 소요 시간은 측정하지 않았습니다. 유료 사용 기본 한도는 0입니다. 사용자가 정한 총한도를 넘길 수 있거나 필요한 사용량을 측정할 수 없으면 다음 호출을 보류합니다. 모델과 자료별 전송 승인, 건별 비용 승인도 [제작 흐름](workflow.md)의 진행 조건과 함께 확인해야 합니다.
