# 촬영분을 열고 원본을 등록하는 법

[English](ingest.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.5.6

Workshop은 `input/`이나 이번 Run의 `assets/` 아래에서 지정한 경로만 엽니다. 원본은 로컬에서 읽기 전용으로 등록합니다. **1.5**에서는 읽지 못한 파일과 미지원·손상 파일도 복구하거나 사용자가 명시적으로 제외할 때까지 [조사 목록](../workshop/COVERAGE.ko.md#sources)에 남습니다.

등록이 끝나면 [촬영분 조사](observation.ko.md)에서 배정된 구간을 확인합니다. 원본 등록과 표본 발급만으로는 감독의 사용·제외 판단이 끝나지 않습니다.

[이전 1.4 원본 등록 그림](figures/ingest.ko.svg) · [HTML 원본](figures/ingest.ko.html)

## 경로 제한과 start 명령

사용자는 채팅에서 촬영 폴더나 파일을 지정합니다. 별도로 파일을 등록하거나 JSON을 고칠 필요는 없습니다. Orca에서 `gpt-6.3-astra xhigh` 세션이 확인되면 작품을 시작한 Coordinator 채팅만 저장소 루트에서 `.venv/bin/python -m workshop start`를 실행합니다.

```bash
.venv/bin/python -m workshop start --workflow v8 --run jeju input/jeju
.venv/bin/python -m workshop start --run jeju
.venv/bin/python -m workshop start --run jeju input/jeju/day3
.venv/bin/python -m workshop start --workflow v8 --run jeju2 --restart jeju
```

- 저장소 루트 기준 상대 경로로 `input/` 또는 이 Run의 `assets/` 안쪽만 지정합니다. 심볼릭 링크는 따라가지 않습니다.
- `start` 전에는 `work/film-flow/RUN_ID/` 안에 `brief.md`만 둘 수 있습니다. `tasks/`는 이후에 만들며 `run.json`과 계약 봉인은 직접 고치지 않습니다.
- 경로를 생략하면 작업을 다시 보내지 않고 재연결(`"resumed": true`)합니다. 경로를 덧붙이면 새 촬영분을 추가하거나 바뀐 파일을 반영합니다.
- 사용자가 같은 촬영분으로 새 작품을 요청하면 `--restart`와 새 ID를 씁니다. 이전 계약이 1.4 또는 1.5면 지정했던 경로와 기록된 `direction_notes`를 이어받을 수 있습니다. 먼저 허용 경로를 다시 확인합니다. 이전 편집, 승인, 전달 허락은 가져오지 않으며 이전 Run에 미결이거나 `unknown`인 요청·출력이 있으면 멈춥니다.

두 저장소가 일치하는 1.5 환경에서 새 Run을 시작할 때 `--workflow v8`을 씁니다. 1.4.0과 1.4.1의 기존 작품은 원래 버전, 작업공간, owner와 봉인을 유지합니다.

## 원본이 바뀌면 ID와 버전은 어떻게 되나요?

1.5는 파일 전체의 SHA-256을 확인한 뒤 ID(`S001`)와 판(`v1`)을 붙입니다. 파일 일부만 읽을 수 있으면 허용된 별도 파일을 요청합니다. 응답에는 트랙 시계·길이·방향을 표시하고 경로와 원본 해시는 로컬에 둡니다. 파일명, 크기와 수정 시각이 같아도 내용이 바뀌면 새 판으로 등록합니다. 일시적인 읽기 실패는 해당 원본만 보류하고, 복구 후 그 경로를 다시 엽니다.

1.4는 메타데이터로 변경을 확인하며 종전의 경로·제외 수 응답을 유지합니다. 이 계약에서는 위치·크기·수정 시각이 같으면 교체를 감지하지 못할 수 있습니다.

## `start` 응답에 따라 다음 작업 정하기

| 필드 | 의미 | Coordinator 처리 |
| --- | --- | --- |
| `inputs.sources` | 등록된 정상 원본 | Discover와 작업 배정에 사용합니다 |
| `inputs.changed` | 버전이 올라간 원본 (`v2`) | 의존 작업을 다시 확인합니다 |
| `inputs.ask` | 모호하거나 읽을 수 없는 입력의 별칭 | 해당 입력만 확인합니다 |
| `inputs.failures` | 미지원·손상 등 미결 항목의 별칭 | 복구하거나 대체합니다. 사용자가 제외할 때만 사유와 함께 기록합니다 |
| `inputs.available` | 쓸 수 있는 원본 수 | `0`이면 대체 촬영분을 요청합니다 |
| `notice` | 1회 모델 제공사 안내 | 답을 기다리지 않고 첫 응답에 한 번 전합니다 |

## 예시와 중단 조건

정상 클립 3개, 손상 파일 1개와 열리지 않는 폴더가 있으면 확정된 클립부터 배정할 수 있습니다. 나머지 두 항목은 미결 별칭으로 남습니다. 복구 후 owner가 [조사 집계](../workshop/COVERAGE.ko.md#report)를 확인합니다. 복구한 파일은 실제 트랙으로 한 번만 계산합니다.

쓸 수 있는 원본이 없거나 필수 장면이 빠지면 그 자료가 필요한 작업을 보류하고, 별개로 살펴본 근거는 보존합니다. Coordinator 미확인과 이전 Run 미결은 시작 전에 해결합니다. 작업 배정 전에 사용자 제한을 적용하고 Brief를 기록합니다.

## 함께 읽기

[관찰 결과 읽기](observation.ko.md) · [작업공간과 기록](workspace.ko.md) · [중단된 로컬 작업 복구](recovery.ko.md)
