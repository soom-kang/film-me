# Film Me v1.5.3 업데이트 노트

2026년 12월 28일 · [English](https://github.com/soom-kang/film-me/blob/v1.5.3/docs/updates-v1.5.3.md) · [Film Flow v1.5.3](https://github.com/soom-kang/film-flow/releases/tag/v1.5.3)

**촬영분 조사가 중단되면 어디서 이어 갈지 알려 줍니다.** 원본이 교체되면 새 배정이 필요한지 먼저 확인합니다. 같은 자료를 다시 살필 때는 중복 전사와 얼굴 가림 계산을 줄입니다.

## 중단 후 재개

| 상황 | Workshop 응답과 다음 작업 |
|---|---|
| 발급 중 일시적인 읽기 오류 | 권한과 입력이 같으면 `completed`와 첫 페이지의 `skipped`를 확인하고 같은 `cursor`와 실패한 `offset`으로 잇습니다. |
| 발급 후 페이지 확인 실패 | `phase:page_check`이면 복구 후 같은 조건에서 `page_offset`부터 다시 엽니다. 유효한 발급 기록과 파일을 보존합니다. |
| 발급·페이지 확인 중 원본 교체 | 원본 목록을 갱신하기 전에도 `source_changed`와 함께 `replan_required:true`를 반환합니다. 완료 경로는 숨기고 `completed_count`를 남깁니다. 기존 `cursor`를 버리고 원본 판, 배정과 제한을 확인합니다. |

## 원본 끝소리가 읽히지 않을 때

원본의 `shortfall_pts`와 이웃 구간을 대조하고, 허용 범위에서 시작 시각을 바꿔 소리만 한 번 더 요청합니다. `tail_ms`는 누락된 끝 구간의 시작 시각을 밀리초 단위로 내리고 끝 시각을 올려 보여 주는 참고값입니다. 기존 발급 기록과 Pilot의 표본 비교에는 영향을 주지 않습니다.

사용자가 제외할 끝소리를 명시하면 최초 본편 조사에서 조건에 따라 [같은 감독의 배정 범위를 좁힐 수 있습니다](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/BALANCED.ko.md#sound-tails). 늦게 시작하는 소리의 유효한 첫 요청은 유지합니다. 제외된 소리와 겹친 화면·소리 묶음과 이를 직접 또는 간접 참조한 화면은 현재 권한으로 새로 발급합니다.

## 다시 살필 때 줄어드는 작업

- 선택한 본편 감독은 `survey --compact --compare`로 화면과 소리를 따로 비교합니다. 이전 채택본과 정확히 일치하고 빠짐없이 조사한 전사는 `same_as`로 표시할 수 있습니다. 현재 `observation.json`에는 전문이 남습니다.
- 같은 배정의 `face-track`은 구도, 원본 프레임, 가림 조건과 확인 기록 등이 일치하는 컷의 결정을 재사용합니다. 수동 가림은 제안한 구간의 모든 프레임을 25 fps로 확인하고 실제 출력도 살핍니다.
- `coverage --compact`는 원본을 열지 않고 채택 기록의 미결 건수를 보여 줍니다. 기록이 모두 갖춰져도 `review`를 반환하고 차단 사유가 있으면 `blocked`를 반환합니다. 전편 인계 전에는 전체 `coverage`를 실행합니다.

## 설치와 측정 범위

새 작품에는 Film Me와 Film Flow 1.5.3, workflow v8, 계약 1.5, 엔진 7을 함께 씁니다. 기존 작품은 시작한 버전과 세션으로 재개합니다.

`task --metrics`의 얼굴 추적 기록에서 같은 배정 안에서 판정을 재사용한 컷 수는 `reused_face_cuts`, 이전 채택본에서 이어받은 컷 수는 `reused_cuts`로 구분합니다. 토큰은 제공사가 보고한 사용량을 기준으로 봅니다. 완성본 10분에 최대 2시간, 60분에 목표 4시간·상한 5시간은 대기와 재시도를 포함한 계획입니다. 이번 버전의 실제 절감률과 목표 달성 여부는 아직 측정하지 않았습니다.

[설치 안내](https://github.com/soom-kang/film-me/blob/v1.5.3/docs/getting-started.ko.md) · [조사 명세](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/COVERAGE.ko.md) · [가림 확인](https://github.com/soom-kang/film-me/blob/v1.5.3/workshop/FACES.ko.md)
