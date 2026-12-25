# 작업공간

[English](workspace.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

작업공간은 원본, 다시 만들 수 있는 파일, 제작 기록, 납품 파일을 나누어 보관합니다. 사용자는 채팅만 씁니다. 이 폴더는 Workshop과 배정된 세션이 관리합니다.

| 위치 | 내용과 보관 기준 |
| --- | --- |
| `input/` | 읽기 전용 원본. 원본과 백업은 사용자가 관리 |
| `cache/` | Workshop이 다시 만들 수 있는 파일 |
| `work/film-flow/RUN_ID/` | 작품 한 편의 계약, 요청, 이야기, 편집. 재개를 위해 보관 |
| `output/film-flow/RUN_ID/` | 납품 파일. 출력할 때마다 새 경로를 사용 |
| `workshop/kit/`, `workshop/renderer/` | 배포하는 제작 키트와 오프라인 VM에 두는 파일 |
| `workshop/materials/` | 이 기기에만 있는 재료. Git 제외 |

영상, 사진, 전사, 연출 자료는 Git에서 제외됩니다. 저장소를 복제해도 이 자료는 따라오지 않습니다.

## 새 작품에서는

- **입력.** Workshop은 사용자가 지정한 파일과 폴더만 읽고 밖으로 이어지는 링크를 따라가지 않습니다. 등록 단계는 없습니다. 파일 목록은 편집을 준비하면서 만듭니다.
- **배정.** Coordinator가 작품마다 현재 단계, 담당 세션, 요청, 상태, 편집 버전, 사용 컷, 출력을 기록합니다. 맡은 편집은 한 번에 한 명만 씁니다.
- **늦게 온 결과.** 요청마다 사용한 원본과 편집의 버전을 남깁니다. 지금과 다르면 결과를 반영하지 않습니다. 상태가 불확실한 요청은 보류하고 두 번 보내지 않습니다.
- **끝난 작업.** 시안, 시사본, 편집, 납품 파일을 덮어쓰지 않습니다. 렌더에 실패하면 실패한 부분부터 재개합니다.

새 Run에는 모드, 실작 허용 기록, 허락 기록이 없습니다. `packets/` 폴더에는 해제한 사본이 아니라 배정받은 작업자의 메모를 둡니다. [새 Run 안에서 일어나는 일](architecture.ko.md#새-run-안에서-일어나는-일)을 참고하세요.

## 원본을 다루는 방법

원본은 수정하거나 옮기지 않으며 이름도 바꾸지 않습니다. 편집에 쓴 파일이 바뀐 것을 발견하면 그 파일을 쓴 컷의 프레임 시각, 효과, 캐시, 출력, 이후의 결정만 만료시킵니다. 새 내용에 이전 가림 위치를 쓰지 않습니다. 영향을 받은 시안이나 시사본부터 다시 보여 주고 무관한 장면은 유지합니다.

파일 정보를 비교해 판단하므로 같은 정보를 유지한 채 바꿔치기한 파일은 알아채지 못할 수 있습니다.

## 중단된 Run 이어 가기

| 이렇게 말하면 | 이렇게 진행합니다 |
| --- | --- |
| “이어서 해 줘” | 처음의 owner, 작업공간, 버전, 계약으로 계속합니다 |
| “같은 촬영분으로 새로 만들어 줘” | 이전 요청이 완료되거나 취소됐다면 새 ID로 새 Run을 만듭니다 |

새 Run은 원본 경로와 연출 메모만 가져옵니다. 이전의 결정, 전달 허락, 동결한 편집, 작업 상태는 원래 Run에 남습니다. 같은 작품에 끝나지 않은 요청이 있으면 먼저 다시 연결합니다. 같은 폴더를 쓰는 다른 작품은 따로 진행할 수 있습니다.

`run.json`의 버전을 고쳐도 작품이 새 방식으로 바뀌지 않습니다. 계약이 손상됐거나 알 수 없으면 이유를 알리고 멈춥니다. 계약 1.0보다 오래된 Run은 처음의 환경에서만 이어 갑니다.

## 재개 전용 · 계약 1.0~1.3

**이 아래의 내용은 모두 v1.4.0 이전에 시작한 Run에만 적용합니다.** 계약 1.0~1.2에는 `mode`가 없습니다. 1.3 Run은 기록된 Protected 또는 Personal 모드를 유지합니다. 새 작품에는 이 기록들을 만들지 않습니다.

![원본, 캐시, 작업 기록, 출력으로 나뉜 작업공간](figures/workspace.ko.svg)

[도식 크게 보기](figures/workspace.ko.svg) · [HTML 원본](figures/workspace.ko.html)

## 폴더 구조

*계약 1.0~1.3.*

```text
input/                          # 촬영 원본
cache/filmvision/               # 이 기기에서 빌드한 추적 도구
work/film-flow/RUN_ID/
├── brief.md
├── sources.json                # 번호와 버전. 원본 경로는 없음
├── moments.md
├── run.json
├── personal.json               # Personal의 허용 제안만
├── packets/                    # 받는 사람별 해제본. 1.2 이상 감독에게는 재료 목록 C0001/도
├── receipts/
├── private/                    # 사용자와 로컬 Workshop 전용
│   ├── boundary.json           # 계약 1.2와 1.3 Protected만
│   ├── personal.json           # Personal 시작 기록만
│   ├── contract.json           # 1.2 이상. Workshop이 남기는 계약 표시
│   ├── paths.json
│   ├── guard.json
│   ├── analysis/
│   ├── graphics/j01/           # 1.2 이상. 그래픽 한 건의 기록, VM 묶음, 돌아온 결과
│   ├── catalog/ledger.json     # 1.2 이상. 재료 목록을 전달한 기록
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
│   ├── edit.json
│   ├── gfx/lamp/index.tsx      # 1.2 이상. 정해진 감독이 쓰는 그래픽 소스
│   └── requests/q01.json       # 1.2 이상. 그래픽 요청. 번호를 다시 쓰지 않음
└── revisions/r01/              # 맡은 세션의 편집 입력과 감상
    ├── story.md
    ├── edit.json
    ├── gfx/
    ├── requests/
    └── audience.md
output/film-flow/RUN_ID/r01/a01/
└── master.mp4
workshop/kit/                   # 배포하는 제작 키트와 수정할 예시
workshop/renderer/              # 렌더 VM에 두는 렌더러
workshop/materials/             # 이 기기에만 있는 재료. Git 제외
└── kept/                       # 고정한 버전, 보관한 템플릿과 초안, 퇴역·철회 상태
```

`r01`은 편집본의 revision이고 `a01`은 출력 attempt입니다. 항구 장면의 여백을 늘리면 새 revision을 만듭니다. 같은 편집본의 출력만 다시 시도하면 새 attempt를 만듭니다.

## Personal 작업공간

*이미 `mode`가 `personal`로 기록된 계약 1.3 Run에만 해당합니다.* 같은 계정의 다른 프로세스가 비공개 파일이나 다른 역할의 작업에 닿을 수 있습니다. 통신 분리와 완전한 블라인드를 보장할 수 없습니다. 모드는 바꿀 수 없습니다.

사용자가 터미널에서 [시작, 등록, 목록 승인](../workshop/README.ko.md#personal)을 합니다. Workshop은 동의를 `private/personal.json`에 기록합니다. Coordinator는 `work/film-flow/RUN_ID/personal.json`에 경로를 뺀 제안만 씁니다. 두 파일을 서로 복사하거나 `boundary.json`을 만들지 않습니다. Coordinator는 승인된 로컬 작업만 호출하고 확인한 Orca 세션을 허용한 slot에 연결합니다. slot은 packet 이름입니다. 승인 1 뒤 고른 세션은 해당 판의 새 감독 slot에 연결합니다. Pilot 권한을 넓히지 않습니다.

재개하거나 역할을 바꾸기 전에 `guard status`로 상태를 봅니다. 버전, owner, 동의, 실제 세션과 모델, 목적, slot, 철회를 다시 확인합니다. 교체 전에 이전 허락을 거둡니다. 승인 3이나 `personal stop` 뒤에는 제작과 전달을 끝냅니다. 상태 조회와 철회는 가능합니다. 기존 기록과 납품물은 보존합니다. 이미 전송된 사본은 남을 수 있습니다.

## 실작 허용 기록

*계약 1.2와 1.3 Protected Run에만 해당합니다.* 역할마다 실제 격리를 확인하고 사용자가 `private/boundary.json`에 허락과 격리 설정을 적어야 Run 작업을 할 수 있습니다. 재개하기 전에 둘 다 다시 확인합니다. 빠지거나 허용되지 않은 항목이 있으면 `ingest`를 포함한 모든 Run 명령이 시작하지 않습니다. v1.0.0과 v1.1.0 Run에는 이 기록이 필요하지 않습니다.

이 기록은 이미 걸어 둔 격리를 사용자가 확인했다는 뜻입니다. 격리를 만들거나 대신하지 않으며, Workshop은 적힌 내용이 사실인지 알아낼 수 없습니다. **현재 Orca가 역할별 격리를 강제할 수 있는지는 확인되지 않았습니다.** `--worktree current`나 사용자의 동의만으로는 `allowed`라고 적지 않습니다.

### 만드는 순서

1. `run.json`에는 이미 [보호 계약](../workshop/README.ko.md#보호-계약)의 값이 있습니다. 계약 1.3 Protected는 `skill_version` `1.3.0`, `workflow` `v7`, `workshop_contract` `1.3`, `engine` `5`, `mode` `protected`입니다. 계약 1.2는 `1.2.0`, `1.2`이고 `mode`가 없습니다. 이 값을 바꾸지 않습니다.
2. 사용자와 운영자가 역할마다 실제 마운트, 권한, 통신 정책, 세션 재개 방식을 읽고 확인합니다.
3. 사용자가 자신의 터미널에서 폴더를 만들고 아래 형식으로 파일을 적습니다. 모델 세션은 이 파일을 쓰거나 읽지 않습니다.

```bash
mkdir -m 700 work/film-flow/jeju/private
# 편집기로 work/film-flow/jeju/private/boundary.json을 적은 뒤
chmod 600 work/film-flow/jeju/private/boundary.json
```

```json
{
  "run": "jeju",
  "workshop_contract": "1.3",
  "checks": {
    "permission": { "state": "allowed", "basis": "DECISION-01", "at": "2026-12-24T10:00:00+09:00" },
    "workshop":   { "state": "allowed", "basis": "HOST-POLICY-01", "at": "2026-12-24T10:05:00+09:00" },
    "tools":      { "state": "allowed", "basis": "BRIEF-TOOLS-01", "at": "2026-12-24T10:06:00+09:00" }
  },
  "roles": [
    {
      "role": "coordinator", "model": "실제 모델과 effort", "session": "SESSION_ID",
      "checks": {
        "files":      { "state": "allowed", "basis": "VM-A-MOUNT-01", "at": "2026-12-24T10:10:00+09:00" },
        "network":    { "state": "allowed", "basis": "VM-A-NET-01", "at": "2026-12-24T10:12:00+09:00" },
        "continuity": { "state": "allowed", "basis": "VM-A-RESUME-01", "at": "2026-12-24T10:15:00+09:00" }
      }
    }
  ]
}
```

값은 모두 예시입니다. 실제로 확인한 내용으로 바꿔 적습니다.

| 항목 | `allowed`로 적을 수 있는 때 |
| --- | --- |
| `checks.permission` | 원본 처리 범위, 역할별 실제 모델과 세션, 화면과 소리와 사본의 목적과 범위를 사용자가 명시적으로 허락했습니다 |
| `checks.workshop` | 로컬 Workshop과 사용할 렌더러에서 외부 송신, 호스트 제어 소켓, 우회할 수 있는 공유 서비스를 막았습니다 |
| `checks.tools` | Brief의 필수 기능에 필요한 엔진과 사용권이 준비됐습니다. 선택 기능만 없으면 사용 불가로 표시해 감독에게 알립니다. 필수 기능은 임의로 빼거나 바꾸지 않고 멈춥니다 |
| `roles[].checks.files` | 허용된 입력은 읽기 전용이고 배정된 출력만 쓸 수 있습니다. `input/`, `cache/`, `private/`, 다른 역할의 자료, 호스트 홈, 자동으로 읽는 개인 지침에 닿지 않습니다 |
| `roles[].checks.network` | 승인한 모델 서비스 외의 통신이 정책으로 막혀 있고, 작업 도구는 외부로 보낼 수 없습니다 |
| `roles[].checks.continuity` | 같은 경계 안에서 요청한 모델과 effort로 시작하고 같은 세션을 재개할 수 있습니다 |

- 키는 위에 있는 것을 빠짐없이, 그것만 적습니다. `roles`에는 세션마다 한 줄만 적습니다.
- `coordinator`는 정확히 한 줄이며, 그 `session`은 `run.json`의 `owner`와 같아야 합니다.
- `state`는 `allowed`만 통과합니다. `denied`, `undecided`, `unknown`은 모두 중단입니다.
- `basis`에는 근거가 된 설정이나 결정의 식별자를 128자 안으로 적습니다. 실제 경로, 계정, 개인정보, 비밀값은 적지 않습니다.
- `at`은 확인한 시각이며 시간대를 붙입니다. 앞으로 올 시각은 받지 않습니다.
- 파일의 소유자는 Workshop을 실행하는 사용자여야 하고, 다른 사용자에게 열려 있으면 멈춥니다.

### 역할을 더하거나 바꿀 때

아직 준비되지 않은 역할은 적지 않습니다. Director, 후보, Audience처럼 새 역할이 필요해지면 격리를 확인하고 줄을 더한 다음 `guard packet`을 정합니다. packet의 역할, 모델, 세션은 이 기록과 같아야 하며, 사용자가 `guard packet`을 확정하기 전에 직접 대조합니다. 모델이나 세션이 바뀌면 먼저 그 역할을 멈추고 이전 packet과 허락을 거둔 뒤 줄을 고칩니다. 후속 요청을 보내기 전에도 경계가 그대로인지 다시 보고 `at`을 고칩니다. `coordinator`의 세션은 바꾸지 않습니다. 원래 owner로 이어 갈 수 없으면 멈추고 사용자에게 묻습니다.

승인 1에서 비교 후보를 감독으로 고르면 줄을 더하지 않고 **그 세션의 한 줄을 바꿉니다.**

1. 같은 세션인지 확인하고, 감독이 받을 자료와 폴더에 맞춰 격리를 다시 확인합니다.
2. 그 줄의 `role`을 `candidate`에서 `director`로 바꾸고 `checks`의 근거와 `at`을 새로 적습니다. `model`과 `session`은 그대로입니다.
3. `run.json`의 `director`에 그 세션을 적고, [본편의 새 packet](../workshop/README.ko.md#승인-1-뒤에-본편-권한을-새로-줍니다)과 허락, 해제, 전달을 차례로 만듭니다.

후보 packet의 권한은 본편으로 넓어지지 않습니다. 줄을 바꾼 뒤에는 그 packet으로 새 작업을 시작할 수 없습니다. 고르지 않은 후보의 줄로 본편을 맡기지 않습니다.

### 멈추는 조건

| 언제 | 멈추는 일 |
| --- | --- |
| Run을 처음 열 때 기록이 없거나 하나라도 `allowed`가 아님 | 모든 Run 명령 |
| 시작한 뒤 기록이 사라지거나 한 항목이라도 `allowed`가 아니게 됨 | 아래에 적은 좁히기와 확인을 뺀 모든 명령. 등록, 관찰, 허락, 해제, 전달, 그래픽, 재료 목록, 미리보기, Master가 모두 해당 |
| `run.json`의 `owner`가 비었거나, `coordinator`의 세션이나 `contract.json`에 봉인한 첫 owner와 다름 | 시작 전이면 모든 Run 명령. 시작한 뒤에는 아래에 적은 좁히기와 확인을 뺀 모든 명령 |
| `run.json`의 계약이 `contract.json`과 다르거나, 봉인한 모드나 버전이 바뀜 | 모든 Run 명령 |
| 1.1로 시작한 `private/`에 1.2 계약을 적음 | 모든 Run 명령. 새 Run을 만듭니다 |

경계가 깨졌거나 확인할 수 없게 되면 사용자가 해당 항목을 `unknown`이나 `denied`로 바꾸고 그 역할을 멈춥니다. 이때도 다음 명령은 쓸 수 있으므로 먼저 전달본을 거둡니다.

- `guard hold`, `guard mute`, `guard box`, `guard circle`, `guard revoke`, `guard exposure`, `guard status`
- `guard lift`는 보호를 더하는 쪽일 때만. 보호를 푸는 결정이면 기록을 다시 봅니다.
- `gfx status`, `gfx revoke`, `catalog withdraw`
- `catalog retire`, `catalog revoke`는 사용자가 자신의 터미널에서 `ID@버전`을 그대로 입력할 때만. 모든 Run에 적용되고 되돌릴 수 없습니다.

나머지 명령은 시작할 때마다 이 기록을 다시 읽습니다. 이미 만든 파일은 지우지 않습니다. 기록을 다시 읽어도 적힌 내용이 사실인지는 알 수 없으므로, 새 역할에 자료를 주기 전에는 사용자가 실제 격리부터 봅니다.

`contract.json`은 Workshop이 처음 한 번 적으며 계약 값과 첫 owner를 봉인합니다. 고치거나 지워서 계약이나 owner를 맞추지 않습니다.

### 요청을 전달하는 방법

Protected에서 세션은 Workshop을 직접 실행하지 않고 번호로 요청합니다. Coordinator는 배정할 때 허용한 동작만 번호로 중계하고, 번호와 상태와 정리된 오류만 돌려줍니다. [승인 2에 필요한 두 해시](../workshop/README.ko.md#승인과-출력)는 사용자가 별도로 전합니다. 자동 전달기는 제공하지 않습니다.

그래픽 요청은 감독이 자기 편집 폴더의 `requests/q07.json`에 한 번 적습니다. Coordinator는 판과 번호만 사용자에게 알리고, 사용자가 `gfx export`와 `gfx accept`를 자신의 터미널에서 실행합니다. 감독에게는 `ready`, `held`, `failed`, `unknown` 상태와 `j01` 같은 작업 번호만 돌아갑니다. 형식은 [Workshop의 그래픽](../workshop/README.ko.md#그래픽)에 있습니다.

### 렌더 VM의 경계

감독의 코드는 네트워크 장치가 없는 일회용 VM에서만 실행합니다. 다음을 지킵니다.

- 옮기는 것은 `private/graphics/j01/bundle`뿐입니다. 사용자가 직접 옮기며, 촬영본, 보호본, 전사, `edit.json`, 이 기기의 홈과 소켓은 연결하지 않습니다. 공유 폴더를 쓴다면 묶음은 읽기 전용으로, 빈 출력 폴더 하나만 쓰기로 연결합니다.
- 가져오는 것은 `output.mov`와 `receipt.json` 두 개뿐입니다.
- 렌더러는 VM 표식이 없거나 네트워크가 연결돼 있거나 관리자 계정이면 멈춥니다. 이 확인은 실수를 막을 뿐 격리를 대신하지 않습니다.
- VM이 없다는 이유로 감독이 만든 코드를 이 기기에서 실행하지 않습니다. 선택 효과라면 그래픽 없이 편집할 수 있습니다. 필수 효과라면 멈추고 사용자에게 알립니다.

준비와 실행 방법은 [렌더 VM](../workshop/renderer/README.ko.md)에 있습니다.

## 권한과 자료 수명

*계약 1.0~1.3.*

| 위치 | 사용 원칙 | 보관 기준 |
| --- | --- | --- |
| `input/` | 읽기만 합니다 | 사용자가 원본과 백업을 관리합니다 |
| `work/film-flow/RUN_ID/` | 배정된 작성자가 기록합니다 | 재개와 판단 근거를 위해 보관합니다 |
| `pilot/`, `revisions/` | 맡은 세션이 편집 입력을 씁니다. Workshop은 읽기만 하고 결과를 두지 않습니다 | 판마다 보관합니다. 미리보기를 만든 뒤 `edit.json`을 고치지 않습니다 |
| `private/` | 사용자와 로컬 Workshop만 엽니다 | 결정, 철회, 노출 기록은 보관합니다. `private/cache/`만 다시 생성할 수 있습니다 |
| `private/renders/` | 로컬 Workshop이 한 판을 폴더째 놓고 Master를 만들 때 읽습니다 | 덮어쓰지 않습니다. `preview.mp4`와 `timeline.json`은 해제한 사본만 나가고 `frames.jsonl`과 `frozen/`은 전달하지 않습니다 |
| `private/graphics/` | 사용자가 VM으로 옮길 묶음과 받아들인 결과를 둡니다. 모델 세션에는 열지 않습니다 | 고친 그림은 새 번호로 남깁니다. 동결한 판은 필요한 파일을 따로 보관합니다 |
| `packets/` | 받는 사람 한 명에게 해제한 사본과 고른 재료만 둡니다 | 철회하면 격리 폴더로 옮깁니다 |
| `workshop/materials/kept/` | 여러 Run이 함께 쓰는 고정 버전과 템플릿입니다. 사용자만 고칩니다 | 보관한 버전은 고치지 않고 새 버전을 만듭니다. 퇴역과 철회는 되돌리지 않습니다 |
| `output/film-flow/RUN_ID/` | 새 경로에 출력하고 덮어쓰지 않습니다 | 납품 파일과 시도별 결과를 보관합니다 |

Coordinator를 포함한 모든 모델 세션은 `input/`, `cache/`, `private/`를 열지 않습니다. Protected는 도구로 강제할 수 없으면 자료에 접근하기 전에 중단합니다. Personal에서는 각 세션이 이 규칙을 지켜야 합니다. 폴더 권한이나 지시문만으로는 격리가 되지 않습니다. 세부 쓰기 권한은 저장소의 [작업 지침](../AGENTS.md)을 따릅니다.

`sources.json`은 번호를 보여 주는 목록이고, 경로와 해시와 시간축의 기준은 `private/paths.json`입니다. 목록만 사라졌다면 다음 명령이 되살립니다. `private/paths.json`이 사라졌거나 둘의 내용이 다르면 등록과 제작을 멈추고 백업에서 되살립니다. 새 번호로 다시 등록해 맞추지 않습니다.

캐시는 Run끼리 공유하지 않습니다. 동결한 판은 그래픽, 합성 자료, 글꼴의 사본을 `frozen/`에 따로 두므로 캐시를 비워도 그 파일은 남습니다. 관찰본과 부분 렌더도 `private/cache/`에 있으므로, 비우면 등록된 파일을 다시 만들어야 합니다. `cache/filmvision/`을 비우고 다시 빌드하면 이미 동결한 판은 Master로 출력하지 못할 수 있습니다. 삭제는 사용자가 정합니다. v1.0.0으로 시작한 Run은 `cache/RUN_ID/`를 쓰고, 미리보기와 고정 기록도 원래대로 `pilot/`과 `revisions/` 안에 둡니다.

## 원본을 보호하는 방법

*계약 1.0~1.3.* 승인된 원본이 사라지거나 바뀌면 출력을 보류하고 정확히 같은 판을 복구합니다. 복구할 수 없으면 다음 순서로 진행합니다.

1. 기존 기록을 보존하고 원본의 새 버전을 등록합니다.
2. 사람 가림과 사용자 확인, 방향 결정을 새 버전에 다시 합니다.
3. 보호본을 새로 만들어 해제합니다.
4. 관련 노트, 컷, 이음매를 고쳐 새 revision을 만듭니다.
5. 사용자가 새 판 전편을 확인하고 승인 2를 다시 결정합니다.

## 이전 Run을 재개하는 순서

*계약 1.0~1.3.* Run의 owner는 처음 만든 Coordinator 세션입니다. 재개할 때는 다음 순서로 확인합니다.

1. owner가 권한, 실제 설정, 버전, 작업공간을 확인합니다. `run`, 버전 네 개, `owner`, 계약 1.3에 필수인 `mode`는 바꾸지 않습니다. 계약 1.0~1.2는 원래대로 유지합니다. Protected는 격리와 [실작 허용 기록](#실작-허용-기록)을 다시 살피고 Personal은 [별도 절차](#personal-작업공간)를 따릅니다.
2. `run.json`을 실제 Orca Task/Dispatch와 대조합니다.
3. 마지막 상태와 중단 원인을 확인합니다.
4. 이전 작성자가 해제되었는지 확인합니다.
5. 완료된 결과를 검토하고 남은 단계부터 이어 갑니다.

owner가 불명확하거나 기존 작성자가 아직 활동할 가능성이 있으면 중단합니다.

Director 세션이 끊겼다면 새 세션, 작업 범위, 인수인계를 사용자가 승인할 때까지 멈춥니다. 승인하면 이전 packet과 허락을 먼저 거두고 새 세션의 packet, 허락, 해제를 처음부터 만듭니다. 같은 세션인지 확인할 수 없거나 상태가 `started_fresh`이면 자료를 보내지 않고 중단합니다.

출력 단계에서 멈췄다면 [승인과 납품](delivery.ko.md)의 재시도 규칙을 따릅니다. 각 파일이 만들어지는 시점은 [제작 흐름](workflow.ko.md)에서 볼 수 있습니다.
