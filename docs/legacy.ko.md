# 이전 계약으로 작업을 이어 가는 법

[English](legacy.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

미디어를 열기 전에 `run.json`을 확인하세요. 처음 쓴 Skill 버전과 owner, 작업공간을 유지합니다. 기존 작품을 옮기려고 버전이나 `mode`, `owner`를 고치지 마세요. 계약 1.0~1.3은 기존 Run을 이어 갈 때만 씁니다. 1.4.1로 시작하는 새 작품에는 `mode`가 없습니다.

![run.json의 버전과 계약 기록에 따라 재개 경로를 나누고 새 작품 전환 지점을 분기표로 보여 줍니다.](figures/legacy.ko.svg)

[크게 보기](figures/legacy.ko.svg) · [HTML 원본](figures/legacy.ko.html)

## 기록된 계약별 재개 기준

| 버전과 계약 | 모드 | 격리와 범위 | 실행 경로 |
| --- | --- | --- | --- |
| `1.4.0`(`v7`, `1.4`) | 없음 | `1.4.0`의 owner, 작업공간, 요청 상태 유지 | `run.json`을 고치지 않고 `1.4.0`으로 재개 |
| `1.3.0`(`v7`, `1.3`, engine `5`) | `protected` 또는 `personal` 유지 | `protected`는 강제 격리와 허용 기록 유지, `personal`은 승인된 허용 목록과 slot 안에서만 진행 | `1.3.0`, 편집 계약 `"1.3"`, 앞선 계약 Workshop 재개 규칙 적용 |
| `1.2.0`(`v7`, `1.2`, engine `5`) | `mode`와 Personal 생략 | 강제 격리, 허용 기록, `boundary.json`과 `edit.json`에 `"1.2"` 유지 | `1.2.0`과 기존 packet 절차로 재개 |
| `1.1.0`(`v7`, `1.1`, engine `4`) | `mode`와 Personal 생략 | 강제 격리, `boundary.json`과 `contract.json` 금지, `gfx`, `catalog`, `graphics`, `composites`, 오버레이, `id`/`style_ref` 생략 | `1.1.0`, 편집 계약 `"1.1"`, 등록된 투명 PNG와 MOV만 사용 |
| `1.0.0`(engine `"3"`) | `mode`와 `private/` 생략 | 기존 명령만 사용, `--faces hidden`과 추적 마스킹 없음, 1920x1080 `30000/1001`, 구버전 `music`만 지원 | 보호가 필요 없는 기존 Run만 `1.0.0`으로 재개 |
| 워크플로 `v3`~`v6` | 기존 규칙 유지 | 원래 실행 환경 필수 | 원래 환경에서만 재개 |

## 계약 1.0~1.3 공통 경계

`protected`를 `personal`로 바꾸지 않으며 철회, 중단, 승인 3으로 닫힌 허락은 되살리지 않습니다. `1.1`~`1.3`에서는 로컬 작업 허락이 전달을 포함하지 않으므로 Workshop이 별도 승인된 사본만 로컬 packet에 둡니다. 모델 세션은 해제된 사본만 열고 `input/`, `cache/`, `private/`, 원래 경로에 접근하지 않으며 허용 기록도 읽거나 쓰지 않습니다. 사용자 전용 명령, VM 이동, 직접 그린 결과물의 전체 재생 후 해제는 반드시 사용자가 직접 실행합니다. 모델이나 세션을 바꿀 때는 역할을 먼저 멈추고 이전 packet을 거둔 뒤 영향받은 결과물을 다시 만듭니다.

## 1.3.0 작품을 마칠 때와 새로 만들 때

`run.json`에 원래 owner와 함께 `1.3.0`, `v7`, `1.3`, engine `5`, `protected`가 기록되어 있다고 가정합니다. 해당 리비전을 끝내려면 운영자가 도구의 강제 격리와 사용자 허용 기록을 확인한 뒤 Workshop의 `1.3` 재개 전용 절차를 따릅니다. 반대로 사용자가 채팅에서 `1.4.1`로 새로 만들고 싶다고 요청하면 미결 작업과 출력을 먼저 확인하고 `1.3.0` Run은 그대로 둔 채 새 Run ID와 `--restart`로 시작합니다. 이때 원본 경로와 연출 메모만 이어 가고 이전 편집, 승인, 전달 허락은 가져오지 않습니다.

## 멈출 시점과 다음 단계

격리가 불확실하거나 `1.1`에 `boundary.json`이나 `contract.json` 같은 혼합 계약 파일이 보이거나 `sources.json`이 로컬 기록과 다르거나 허락과 철회 상태가 불분명하면 미디어를 열지 않고 멈춥니다. 노출이 발생하면 공유, 승인, 공개를 즉시 멈추고 이미 보낸 자료의 회수는 보장할 수 없다고 알린 뒤 철회 절차를 따릅니다. `sources.json`을 직접 고치거나 이미 쓴 `q` 번호를 다시 쓰지 마세요. 다음 단계로 `run.json`을 먼저 확인한 뒤 기록된 계약의 Workshop 재개 전용 절차로 이어 가거나 채팅에서 `--restart` 새 Run 여부를 확인합니다.

## 함께 읽기

[작업 재개와 재제작](https://github.com/soom-kang/film-flow/blob/main/docs/recovery.ko.md) · [작업공간과 기록](workspace.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)
