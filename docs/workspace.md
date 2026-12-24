# 작업공간

[문서 목록](README.md)

작업공간은 원본, 다시 만들 수 있는 파일, 제작 기록, 납품 파일을 나누어 보관합니다.

![원본, 캐시, 작업 기록, 출력으로 나뉜 작업공간](figures/workspace.svg)

[도식 원본](figures/workspace.html)

## 폴더 구조

```text
input/                          # 촬영 원본
cache/filmvision/               # 이 기기에서 빌드한 추적 도구
work/film-flow/RUN_ID/
├── brief.md
├── sources.json                # 번호와 버전. 원본 경로는 없음
├── moments.md
├── run.json
├── packets/                    # 받는 사람별 해제본
├── receipts/
├── private/                    # 사용자와 로컬 Workshop 전용
│   ├── paths.json
│   ├── guard.json
│   ├── analysis/
│   ├── renders/
│   │   ├── pilot/CANDIDATE/    # Pilot의 결과와 동결본. 아래와 같은 파일
│   │   └── revisions/r01/
│   │       ├── preview.mp4
│   │       ├── edit.snapshot.json
│   │       ├── timeline.json
│   │       ├── frames.jsonl
│   │       ├── frozen/
│   │       └── binding.json
│   ├── neutral/PACKET/         # 이름을 가린 Pilot 사본
│   └── cache/                  # 관찰본, 부분 렌더
├── pilot/CANDIDATE/            # 맡은 세션의 편집 입력
│   ├── story.md
│   └── edit.json
└── revisions/r01/              # 맡은 세션의 편집 입력과 감상
    ├── story.md
    ├── edit.json
    └── audience.md
output/film-flow/RUN_ID/r01/a01/
└── master.mp4
```

`r01`은 편집본의 revision이고 `a01`은 출력 attempt입니다. 항구 장면의 여백을 늘리면 새 revision을 만듭니다. 같은 편집본의 출력만 다시 시도하면 새 attempt를 만듭니다.

## 권한과 자료 수명

| 위치 | 사용 원칙 | 보관 기준 |
| --- | --- | --- |
| `input/` | 읽기만 합니다 | 사용자가 원본과 백업을 관리합니다 |
| `work/film-flow/RUN_ID/` | 배정된 작성자가 기록합니다 | 재개와 판단 근거를 위해 보관합니다 |
| `pilot/`, `revisions/` | 맡은 세션이 편집 입력을 씁니다. Workshop은 읽기만 하고 결과를 두지 않습니다 | 판마다 보관합니다. 미리보기를 만든 뒤 `edit.json`을 고치지 않습니다 |
| `private/` | 사용자와 로컬 Workshop만 엽니다 | 결정, 철회, 노출 기록은 보관합니다. `private/cache/`만 다시 생성할 수 있습니다 |
| `private/renders/` | 로컬 Workshop이 한 판을 폴더째 놓고 Master를 만들 때 읽습니다 | 덮어쓰지 않습니다. `preview.mp4`와 `timeline.json`은 해제한 사본만 나가고 `frames.jsonl`과 `frozen/`은 전달하지 않습니다 |
| `packets/` | 받는 사람 한 명에게 해제한 사본만 둡니다 | 철회하면 격리 폴더로 옮깁니다 |
| `output/film-flow/RUN_ID/` | 새 경로에 출력하고 덮어쓰지 않습니다 | 납품 파일과 시도별 결과를 보관합니다 |

Coordinator를 포함한 모든 모델 세션은 `input/`, `cache/`, `private/`에 닿을 수 없어야 합니다. 도구로 강제할 수 없으면 자료에 접근하기 전에 중단합니다. 폴더 권한이나 지시문만으로는 격리가 되지 않습니다. 세부 쓰기 권한은 저장소의 [작업 지침](../AGENTS.md)을 따릅니다.

`sources.json`은 번호를 보여 주는 목록이고, 경로와 해시와 시간축의 기준은 `private/paths.json`입니다. 목록만 사라졌다면 다음 명령이 되살립니다. `private/paths.json`이 사라졌거나 둘의 내용이 다르면 등록과 제작을 멈추고 백업에서 되살립니다. 새 번호로 다시 등록해 맞추지 않습니다.

캐시는 Run끼리 공유하지 않습니다. 관찰본과 부분 렌더도 `private/cache/`에 있으므로, 비우면 등록된 파일을 다시 만들어야 합니다. `cache/filmvision/`을 비우고 다시 빌드하면 이미 동결한 판은 Master로 출력하지 못할 수 있습니다. 삭제는 사용자가 정합니다. v1.0.0으로 시작한 Run은 `cache/RUN_ID/`를 쓰고, 미리보기와 고정 기록도 원래대로 `pilot/`과 `revisions/` 안에 둡니다.

## 원본을 보호하는 방법

원본은 수정하거나 옮기지 않으며 이름도 바꾸지 않습니다. 프록시, Pilot, 미리보기, Master는 모두 다른 위치에 만듭니다.

승인된 원본이 사라지거나 바뀌면 출력을 보류하고 정확히 같은 판을 복구합니다. 복구할 수 없으면 다음 순서로 진행합니다.

1. 기존 기록을 보존하고 원본의 새 버전을 등록합니다.
2. 사람 가림과 사용자 확인, 방향 결정을 새 버전에 다시 합니다.
3. 보호본을 새로 만들어 해제합니다.
4. 관련 노트, 컷, 이음매를 고쳐 새 revision을 만듭니다.
5. 사용자가 새 판 전편을 확인하고 승인 2를 다시 결정합니다.

영상, 사진, 전사, 연출 자료는 Git에서 제외됩니다. 저장소를 복제해도 이 자료는 따라오지 않습니다.

## 중단된 Run 이어 가기

Run의 owner는 처음 만든 Coordinator 세션입니다. 재개할 때는 다음 순서로 확인합니다.

1. owner가 권한, 역할별 격리, Film Flow와 Workshop의 버전, 작업공간을 확인합니다. `run`과 버전 네 개는 바꾸지 않습니다. `director`, `attempts`, `approvals`만 진행에 맞춰 적습니다.
2. `run.json`을 실제 Orca Task/Dispatch와 대조합니다.
3. 마지막 상태와 중단 원인을 확인합니다.
4. 이전 작성자가 해제되었는지 확인합니다.
5. 완료된 결과를 검토하고 남은 단계부터 이어 갑니다.

owner가 불명확하거나 기존 작성자가 아직 활동할 가능성이 있으면 중단합니다.

Director 세션이 끊겼다면 새 세션, 작업 범위, 인수인계를 사용자가 승인할 때까지 멈춥니다. 승인하면 이전 packet과 허락을 먼저 거두고 새 세션의 packet, 허락, 해제를 처음부터 만듭니다. 같은 세션인지 확인할 수 없거나 상태가 `started_fresh`이면 자료를 보내지 않고 중단합니다.

출력 단계에서 멈췄다면 [승인과 납품](delivery.md)의 재시도 규칙을 따릅니다. 각 파일이 만들어지는 시점은 [제작 흐름](workflow.md)에서 볼 수 있습니다.
