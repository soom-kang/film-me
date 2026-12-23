# 작업공간

[문서 목록](README.md)

작업공간은 원본, 다시 만들 수 있는 파일, 제작 기록, 납품 파일을 나누어 보관합니다.

![원본, 캐시, 작업 기록, 출력으로 나뉜 작업공간](figures/workspace.svg)

[도식 원본](figures/workspace.html)

## 폴더 구조

```text
input/                          # 촬영 원본
cache/RUN_ID/                   # 다시 만들 수 있는 파일
work/film-flow/RUN_ID/
├── brief.md
├── sources.json
├── moments.md
├── run.json
├── packets/
├── receipts/
├── pilot/
└── revisions/r01/
    ├── story.md
    ├── edit.json
    ├── edit.snapshot.json
    ├── binding.json
    ├── preview.mp4
    ├── audience.md
    └── timeline.json
output/film-flow/RUN_ID/r01/a01/
└── master.mp4
```

`r01`은 편집본의 revision이고 `a01`은 출력 attempt입니다. 항구 장면의 여백을 늘리면 새 revision을 만듭니다. 같은 편집본의 출력만 다시 시도하면 새 attempt를 만듭니다.

## 권한과 자료 수명

| 위치 | 사용 원칙 | 보관 기준 |
| --- | --- | --- |
| `input/` | 읽기만 합니다 | 사용자가 원본과 백업을 관리합니다 |
| `cache/RUN_ID/` | 해당 Run에서만 씁니다 | 다시 생성할 수 있습니다 |
| `work/film-flow/RUN_ID/` | 배정된 작성자가 기록합니다 | 재개와 판단 근거를 위해 보관합니다 |
| `output/film-flow/RUN_ID/` | 새 경로에 출력하고 덮어쓰지 않습니다 | 납품 파일과 시도별 결과를 보관합니다 |

캐시는 Run끼리 공유하지 않습니다. 작업이 끝나면 필요에 따라 정리할 수 있습니다. `sources.json`은 외부로 전송하지 않습니다. 세부 쓰기 권한은 저장소의 [작업 지침](../AGENTS.md)를 따릅니다.

폴더 제한이나 블라인드 조건을 도구로 강제할 수 없으면 자료에 접근하기 전에 중단합니다.

## 원본을 보호하는 방법

원본은 수정하거나 옮기지 않으며 이름도 바꾸지 않습니다. 프록시, Pilot, 미리보기, Master는 모두 다른 위치에 만듭니다.

승인된 원본이 사라지거나 바뀌면 출력을 보류하고 정확히 같은 판을 복구합니다. 복구할 수 없으면 다음 순서로 진행합니다.

1. 기존 기록을 보존하고 원본의 새 버전을 등록합니다.
2. 프록시를 새로 만듭니다.
3. 관련 노트, 컷, 이음매를 고쳐 새 revision을 만듭니다.
4. 사용자가 새 판 전편을 확인하고 승인 2를 다시 결정합니다.

영상, 사진, 전사, 연출 자료는 Git에서 제외됩니다. 저장소를 복제해도 이 자료는 따라오지 않습니다.

## 중단된 Run 이어 가기

Run의 owner는 처음 만든 Coordinator 세션입니다. 재개할 때는 다음 순서로 확인합니다.

1. owner가 권한, Film Flow 버전, 작업공간을 확인합니다.
2. `run.json`을 실제 Orca Task/Dispatch와 대조합니다.
3. 마지막 상태와 중단 원인을 확인합니다.
4. 이전 작성자가 해제되었는지 확인합니다.
5. 완료된 결과를 검토하고 남은 단계부터 이어 갑니다.

owner가 불명확하거나 기존 작성자가 아직 활동할 가능성이 있으면 중단합니다.

Director 세션이 끊겼다면 새 세션, 작업 범위, 인수인계를 사용자가 승인할 때까지 멈춥니다. 같은 세션인지 확인할 수 없거나 상태가 `started_fresh`이면 자료를 보내지 않고 중단합니다.

출력 단계에서 멈췄다면 [승인과 납품](delivery.md)의 재시도 규칙을 따릅니다. 각 파일이 만들어지는 시점은 [제작 흐름](workflow.md)에서 볼 수 있습니다.
