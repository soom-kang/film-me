# 촬영분을 열고 원본을 등록하는 법

[English](ingest.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

Ingest에서 Workshop은 `input/`이나 이번 Run의 `assets/` 아래에서 지정한 경로만 엽니다. 읽을 수 있는 원본에 ID와 버전을 붙이고, 손상됐거나 지원하지 않는 파일은 건너뜁니다. 원본은 변경하지 않습니다. 이 단계에서 모델은 촬영분을 보지 않습니다.

![후보 파일마다 ID·버전 등록, 경로 질문, 제외 수 보고 중 어느 분기로 갈리는지 보여 줍니다.](figures/ingest.ko.svg)

[크게 보기](figures/ingest.ko.svg) · [HTML 원본](figures/ingest.ko.html)

## 경로 제한과 start 명령

사용자는 채팅에서 촬영 폴더나 파일을 지정합니다. 별도로 파일을 등록하거나 JSON을 고칠 필요는 없습니다. Orca에서 `gpt-6.3-astra xhigh` 세션이 확인되면 작품을 시작한 Coordinator 채팅만 저장소 루트에서 `.venv/bin/python -m workshop start`를 실행합니다.

```bash
.venv/bin/python -m workshop start --run jeju input/jeju
.venv/bin/python -m workshop start --run jeju
.venv/bin/python -m workshop start --run jeju input/jeju/day3
.venv/bin/python -m workshop start --run jeju2 --restart jeju
```

- 저장소 루트 기준 상대 경로로 `input/` 또는 이 Run의 `assets/` 안쪽만 지정합니다. 심볼릭 링크는 따라가지 않습니다.
- `start` 전에는 `work/film-flow/RUN_ID/` 안에 `brief.md`만 둘 수 있습니다. `tasks/`는 이후에 만들며 `run.json`과 계약 봉인은 직접 고치지 않습니다.
- 경로를 생략하면 작업을 다시 보내지 않고 재연결(`"resumed": true`)합니다. 경로를 덧붙이면 새 촬영분을 추가하거나 바뀐 파일을 반영합니다.
- `--restart`는 새 Run ID로 `brief.md`만 복사합니다(경로 생략은 이전 Run이 계약 `1.4`일 때만 가능합니다). 이전 편집, 승인, 전달 허락은 가져오지 않으며, 이전 Run에 미결이거나 `unknown`인 요청·출력이 있으면 멈춥니다.

`1.4.0`으로 시작한 기존 Run은 계약 `1.4` 안에서 원래 버전을 유지하며 재개 시 원래 봉인을 확인합니다.

## 원본이 바뀌면 ID와 버전은 어떻게 되나요?

쓸 수 있는 파일마다 자동 ID(`S001`), 버전(`v1`)과 메타데이터(`path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, `turn_clear`)가 기록됩니다. 변경 감지는 디스크 위치, 파일 크기, 수정 시각을 기준으로 합니다. 파일이 바뀌면 같은 ID로 `inputs.changed`에 `v2`가 기록되고 `v1`은 더 이상 열리지 않습니다. 위치·크기·수정 시각이 모두 같게 교체된 파일은 감지되지 않으며, 재부팅이나 디스크 재마운트로 바뀌지 않은 파일이 변경으로 보일 수 있습니다. 변경 시에는 그 파일에 의존한 컷, 캐시, 출력과 이후 결정만 만료됩니다.

## `start` 응답에 따라 다음 작업 정하기

| 필드 | 의미 | Coordinator 처리 |
| --- | --- | --- |
| `inputs.sources` | 등록된 정상 원본 | Discover와 작업 배정에 사용합니다 |
| `inputs.changed` | 버전이 올라간 원본 (`v2`) | 의존 작업을 다시 확인합니다 |
| `inputs.ask` | 모호하거나 읽을 수 없는 경로 | 해당 경로만 사용자에게 묻습니다 |
| `inputs.excluded` | 미지원·손상 파일 | 제외하고 수량을 알립니다 |
| `inputs.available` | 쓸 수 있는 원본 수 | `0`이면 대체 촬영분을 요청합니다 |
| `notice` | 1회 모델 제공사 안내 | 답을 기다리지 않고 첫 응답에 한 번 전합니다 |

## 예시와 중단 조건

사용자가 정상 클립 3개와 손상 파일 1개가 든 `input/jeju`, 그리고 위치가 불명확한 `day2-extra` 편집을 요청했다고 가정합니다. `start`는 `inputs.sources`에 `S001`~`S003`(`v1`)을 등록하고 `inputs.excluded`에 1건을 세며 `inputs.ask`에 `day2-extra`를 담습니다. Coordinator는 `notice`를 한 번 전하고 제외된 파일 1건을 알린 뒤 `day2-extra` 경로만 묻습니다.

`inputs.ask` 답변이 필요하거나 `inputs.available`이 `0`이거나 필수 장면이 없거나, Coordinator 세션 미확인 또는 `--restart` 이전 작업 미결로 `start`가 거부되면 멈춥니다. 쓸 수 있는 원본이 등록되고 제한 사항이 `brief.md`에 남으면 Discover로 넘어갑니다.

## 함께 읽기

[관찰 결과 읽기](observation.ko.md) · [작업공간과 기록](workspace.ko.md) · [중단된 로컬 작업 복구](recovery.ko.md)
