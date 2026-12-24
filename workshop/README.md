# Workshop

[문서 목록](../docs/README.md) · [Film Me](../README.md)

## 개요

Workshop은 원본 등록, 인물 보호, 전사, 미리보기, Master 출력을 맡는 Film Me의 로컬 제작 엔진입니다. 감독이 `edit.json`에 장면의 순서와 길이를 적으면 Workshop이 이를 영상으로 만듭니다.

![원본과 편집 데이터에서 미리보기와 Master를 만드는 엔진 구조](../docs/figures/engine.svg)

[도식 원본](../docs/figures/engine.html)

이 문서는 명령, 편집 형식, 권한, 승인 기록, 오류 복구의 유일한 기준입니다. 다른 문서는 여기로 연결합니다. 전체 제작 순서는 [제작 흐름](../docs/workflow.md)에서, 폴더별 역할은 [작업공간](../docs/workspace.md)에서 확인합니다.

![원본 시각과 완성본 시각을 연결하는 타임라인](../docs/figures/timeline.svg)

[도식 원본](../docs/figures/timeline.html)

원본은 읽기만 하며 결과 파일은 덮어쓰지 않습니다. 미리보기와 Master는 모두 원본에서 만듭니다. 전사는 말을 찾는 보조 자료입니다.

## 보호 계약

Film Me는 보호 프로젝트입니다. 새 Run은 첫 Workshop 명령 전에 `run.json`을 아래처럼 만듭니다.

```json
{
  "run": "jeju",
  "skill_version": "1.1.0",
  "workflow": "v7",
  "workshop_contract": "1.1",
  "engine": "4",
  "owner": "Coordinator 세션",
  "director": "",
  "attempts": [],
  "approvals": []
}
```

끝까지 바꾸지 않는 값은 `run`과 버전 네 개(`skill_version`, `workflow`, `workshop_contract`, `engine`)입니다. `director`, `attempts`, `approvals`는 진행하면서 owner가 채웁니다. 감독은 지정했을 때나 승인 1에서 고른 뒤에 적습니다.

모든 명령이 바꾸지 않는 다섯 값부터 읽습니다. 하나라도 없거나 다르면 멈추고, 낮은 계약으로 바꾸어 진행하지 않습니다. `skill_version`이 `1.0.0`인 기존 Run은 [예전 방식](#v100-run-이어-가기)으로만 이어 갑니다.

### 누가 무엇을 열 수 있나

| 대상 | 열 수 있는 것 |
|---|---|
| 모든 모델 세션 (Coordinator 포함) | 자기 요청과 packet, 자기에게 해제된 사본, 자기가 맡은 편집 폴더(`story.md`, `edit.json` 같은 입력), 자기가 쓰는 Run 기록 |
| 사용자와 로컬 Workshop | 원본, `input/`, `cache/`, `private/` 전체(미리보기, 프레임 표, 동결본, `range`, 중립본 포함), 원래 파일 이름과 경로 |

`pilot/`과 `revisions/`는 모델 세션이 고칠 수 있는 폴더이므로 믿지 않습니다. Workshop은 거기에서 입력만 읽고 **결과는 하나도 쓰지 않습니다.** 만든 파일은 모두 `private/`에 두며, 그 가운데 해제하고 전달한 사본만 packet으로 나갑니다. 감독 자신이 만든 미리보기도 같습니다.

이 경계는 세션을 실행하는 환경이 강제해야 합니다. Workshop은 모델 세션이 직접 닿을 수 없는 곳에서 실행하고, 세션에는 번호와 상태와 정리된 오류만 돌려줍니다. 강제할 수 없는 역할이 있으면 미디어를 열기 전에 멈춥니다. 사용자의 허락이 격리를 대신하지 않습니다. `guard packet`도 이미 막아 둔 방법을 사용자가 확인해 적는 기록이며 격리를 만들지 않습니다.

### 명령을 실행하는 사람

| 실행 | 명령 |
|---|---|
| 사용자가 자신의 터미널에서 직접 | `guard review`, `guard speech`, `guard exempt`, `guard clear`, `guard packet`, `guard grant`, `note`, `play`, `--play` |
| 푸는 쪽일 때만 사용자 확인 | `guard lift` |
| 역할의 요청을 받은 로컬 Workshop | 나머지 전부. `master`는 Coordinator의 요청만 받음 |

사용자 명령은 터미널이 아니면 거절하고, 화면에 나온 값을 그대로 입력해야 확정합니다. 이 확인은 실수를 막는 장치입니다. 모델 세션을 막는 일은 위의 격리가 맡습니다.

## 준비

- Apple Silicon macOS, Python 3.12.x. 모든 명령은 프로젝트 루트에서 `.venv/bin/python -m workshop`으로 실행합니다.
- `ffmpeg-full`과 `ffplay` (libass, zimg, libx264 포함)
- Swift 도구. 첫 추적 때 `workshop/vision/`의 `FilmVision`을 이 기기에서 한 번 빌드해 `cache/filmvision/`에 둡니다. 외부 패키지와 네트워크를 쓰지 않습니다. 빌드한 파일의 해시를 함께 적어 쓸 때마다 맞춰 보고, 다르면 멈춥니다.
- 전사할 때는 `mlx_whisper`와 미리 받아 둔 `mlx-community/whisper-large-v3-mlx`
- 지명을 찾을 때만 사용자가 직접 놓은 `private/gazetteer.tsv`

Workshop은 아무것도 내려받지 않습니다. 필요한 도구나 모델이 없으면 다른 것으로 대신하지 않고 멈춥니다.

```text
input/                                  원본. 읽기만 합니다
cache/filmvision/                       이 기기에서 빌드한 도구
work/film-flow/RUN_ID/
  run.json  sources.json  brief.md  moments.md
  assets/                               따로 등록할 투명 PNG, MOV
  packets/PACKET/                       받는 사람 한 명의 해제본 (R0001.mp4)
  receipts/                             Coordinator만 보는 기록
  pilot/CANDIDATE/  revisions/r01/      맡은 세션의 편집 입력만
    story.md  edit.json
  private/                              사용자와 로컬 Workshop 전용
    paths.json                          원본의 번호, 경로, 해시, 시간축. 등록의 기준
    guard.json                          결정, packet, 허락, 해제, 전달, 철회, 노출 기록
    analysis/A0001/                     추적, 방향, 시각, 지명 분석
    renders/pilot/CANDIDATE/            Pilot 한 판의 결과와 동결본
    renders/revisions/r01/              revision 한 판의 결과와 동결본
      preview.mp4  edit.snapshot.json  timeline.json  frames.jsonl  frozen/  binding.json
    cache/                              관찰본, range, 화면과 소리 조각
    neutral/PACKET/                     이름을 가린 Pilot 사본
    notes/  quarantine/  tmp/
output/film-flow/RUN_ID/r01/a01/master.mp4
```

같은 Run의 기록은 한 번에 한 명령만 바꿉니다. Master는 별도 잠금으로 한 번에 하나만 만들며, 렌더 중에도 `guard revoke`로 허락을 거둘 수 있습니다. 캐시는 Run마다 나뉘며, 캐시에 파일이 있다는 사실은 볼 수 있다는 허락이 아닙니다.

## 제작 순서

아래에서 `workshop`은 `.venv/bin/python -m workshop`을 줄인 표기입니다. 성공하면 JSON을 출력하며, 결과물은 경로 대신 `P0001` 같은 번호로 알려 줍니다.

| 단계 | Workshop에서 하는 일 | 넘어가는 조건 |
|---|---|---|
| 1. Brief | 없음. 미디어를 열지 않음 | 범위, 주인공, 음성, 모델별 허락, 격리를 합의함 |
| 2. Ingest | `ingest`, `list`, `guard scan`, 사용자의 `guard review` | 등록 실패를 처리하고 사용자가 확인을 마침 |
| 3. Discover | `proxy`, `view`, `transcribe`, `place`, `orient`, `clock`, `note` | 맡은 해제본을 실제로 보고 들음 |
| 4. Story | `note`로 이야기 등록 | Pilot으로 만들 방향을 정함 |
| 5. Pilot | `pilot`, 비교할 때 `neutral` | 승인 1 |
| 6. Edit | `range`, `cue`, `preview` | 허용된 모든 영상과 사진의 방향이 정해지고 전체가 이어짐 |
| 7. Polish | 새 revision에서 `range`, `preview` | 감독이 전체 해제본을 보고 들음 |
| 8. Review | 해제하고 전달한 미리보기 | 승인 2 |
| 9. Master | `master`, 사용자의 `play` | 사용자가 그 파일을 끝까지 본 뒤 승인 3 |

### 등록과 첫 확인

```bash
workshop ingest --run jeju --version "card copy 1" input/day2
workshop list --run jeju
workshop guard scan --run jeju
workshop guard status --run jeju
```

- `ingest`에서 경로를 빼면 `input/` 전체를 등록합니다. 파일을 교체했다면 새 버전 이름을 쓰고, 경로까지 바뀌었다면 `--id S001`을 붙입니다.
- 하나라도 실패하면 명령은 실패로 끝납니다. 성공한 파일은 등록되고, 실패는 `F001` 같은 번호와 이유로 남습니다. 실제 경로는 `private/paths.json`에만 있습니다.
- 회전 정보가 서로 다르거나 비스듬하면 미확정 상태로 등록합니다.
- 스트림의 시작이나 끝 시각을 알 수 없으면 추정하지 않고 등록을 보류합니다.
- `sources.json`은 번호를 보여 주는 목록이고 기준은 `private/paths.json`입니다. 목록이 사라졌거나 일부만 남았으면 다음 명령이 기준 표에서 되살립니다. 둘의 내용이 다르거나, 목록은 있는데 기준 표가 없으면 멈춥니다. 번호를 S001부터 다시 매기지 않으므로 목록을 손으로 고치지 말고 owner가 백업에서 `paths.json`을 되살립니다. 둘 다 비어 있는 새 Run은 그대로 등록을 시작합니다.
- `guard scan`은 네 직각 방향으로 사람을 찾고 전사를 준비합니다. 처음에는 모든 사람을 가리고 모든 구간을 보류합니다. `--again`은 앞선 기록에 새 보호를 더하며 기존 보호를 줄이지 않습니다. `--no-speech`는 전사를 건너뜁니다.
- `guard scan --source S001 --from-ms 0 --to-ms 42000 --fine`은 고른 구간을 줄이지 않은 원본 해상도로 다시 찾습니다. 아무도 찾지 못한 구간에도 쓸 수 있습니다. 먼 얼굴이나 반사가 있을 만한 곳, 긴 변이 1920보다 큰 원본에서 전달할 구간은 **첫 해제 전에** 실행합니다. 전달한 뒤 정밀 추적으로 사람의 자리가 달라지면 그 전달본을 거두고, 그것을 받아 만든 Pilot, 미리보기, Master도 모두 막힙니다.

**추적 방식이 바뀌기 전에 시작한 v1.1 Run**에서 이전 기록에 `pairwise-v1`이 없으면 해당 화면과 기존 화면 결과물은 보류됩니다. `guard scan`을 다시 실행하면 옛 사람 번호와 정밀 추적 범위를 재사용하지 않고 새 번호로 처음부터 찾습니다. 수동 가림과 이력은 보존합니다. 사용자가 `guard review`로 화면을 다시 확인하고, 필요하면 새 번호로 예외를 정한 뒤 `guard clear`로 풉니다. 모델에 줄 사본은 새로 만들어 해제·전달하고, 기존 동결본에서 Master를 이어가려면 새 revision에서 미리보기를 만든 뒤 승인 2를 다시 받습니다.

이어서 사용자가 자신의 터미널에서 확인합니다.

```bash
workshop guard review --run jeju --source S001
workshop guard exempt --run jeju --source S001 --track T0003 --from-ms 0 --to-ms 42000
workshop guard mute --run jeju --source S001 --from-ms 51200 --to-ms 52400 --reason "주소를 말함"
workshop guard review --run jeju --source S001 --veiled
workshop guard clear --run jeju --source S001
```

`guard review`는 가리지 않은 원본에 사람 번호와 눈금, 원본 ms를 얹어 이 기기에서만 재생합니다. `--veiled`는 가린 결과를, `--full`은 줄이지 않은 원본 크기를 보여 줍니다. 초록 원은 지금 실제로 드러나는 사람, 노란 원은 가리는 사람, 빨간 원은 놓쳤거나 누구인지 가를 수 없는 사람입니다. 방향이 바뀌는 원본은 구간마다 나누어 재생하며, 좌표를 쓰는 `box`와 `circle`도 그 구간 안에서만 정합니다. 이 파일들은 결과물로 등록하지 않으므로 해제할 수 없습니다.

### 보호 결정

| 명령 | 하는 일 |
|---|---|
| `guard tracks --source S` | 사람 번호와 나타나는 시각 |
| `guard speech --source S` | 가리지 않은 전사를 사용자 터미널에 표시 |
| `guard exempt --source S --track T [구간] [--skin]` | 주인공 얼굴을 가리지 않음. `--skin`은 피부 보정도 허락 |
| `guard clear --source S [구간] [--media picture\|sound]` | 끝까지 확인한 구간의 보류를 풂 |
| `guard hold --source S [구간] [--media …] --reason 글` | 구간을 다시 보류 |
| `guard mute --source S 구간 --reason 글` | 원본의 소리를 모든 쓰임에서 지움 |
| `guard box --source S [구간] --area X Y W H --reason 글` | 문서나 화면 같은 영역을 검게 가림 |
| `guard circle --source S --key MS,X,Y,R --reason 글` | 놓친 사람 위에 원을 놓음. 점을 여러 개 주면 사이를 잇고, 하나면 1초 동안 유지하되 원본의 끝을 넘지 않음. `R`은 0보다 커야 함 |
| `guard lift --decision D0001 --reason 글` | 앞선 결정 하나를 거둠 |

`[구간]`은 `--from-ms`와 `--to-ms`이며 빼면 원본 전체입니다. 좌표는 검토 화면의 눈금에서 읽은 0~1 비율이고 `R`은 화면 폭에 대한 비율입니다. 점이 하나인 `circle`도 실제로 유지되는 구간 안에서 방향이 바뀌면 멈춥니다. 그때는 방향이 바뀌기 전과 뒤에 점을 두 개씩 따로 놓습니다.

- 결정은 `private/guard.json`에 덧붙이기만 합니다. 더 엄격한 결정은 바로 적용하고 맞지 않는 전달본을 격리합니다. 재탐색도 원본별로 새 판단을 발행한 직후에 관련 사본부터 거둔 다음 전사와 다음 원본 처리를 이어 갑니다.
- 같은 사람이 다시 나타나거나 두 사람이 스치면 새 번호가 붙고 다시 가려집니다. 닮았다는 이유로 예외를 잇지 않습니다.
- 다시 찾은 결과 한 번호 안에서 사람이 바뀐 것으로 보이면 **앞뒤 모두 새 번호**를 받습니다. 앞선 예외는 어느 쪽에도 이어지지 않으므로 사용자가 `guard review`로 보고 `guard exempt`를 다시 정합니다. 없어진 번호는 다시 쓰지 않습니다.
- 한 번에 따로 찾은 두 얼굴은 가까이 있어도 하나로 합치지 않고 둘 다 가립니다. 여러 방향에서 찾은 후보도 모든 쌍이 직접 일치할 때만 합칩니다. 잘린 조각 하나가 서로 다른 두 얼굴에 걸치면 전부 보류합니다.
- 놓친 프레임과 두 사람이 겹쳐 분명하지 않은 프레임에는 예외가 적용되지 않습니다. 화면 끝에서 놓친 사람도 원이 화면에 걸려 있는 동안은 나갔다고 보지 않습니다. 그 구간은 `status`의 `check_ms`에 이유와 함께 나오고, 사용자가 확인할 때까지 보류됩니다. 이미 확인한 구간은 같은 이유로 다시 보류하지 않지만, 새 사람이 나오거나 번호가 나뉜 곳은 다시 보류합니다.
- 다른 사람의 원이 주인공 얼굴에 닿으면 그동안 주인공도 가립니다.
- 얼굴 예외는 목소리, 문서, 같은 화면의 다른 사람에게 적용되지 않습니다.
- `mute`는 `clock.json`에서 같은 때로 확인한 다른 녹음에도 오차만큼 넓혀 적용합니다. 전사와 자막에서도 그 말을 뺍니다.
- Pilot, `range`, `preview`를 만들 때 쓴 구간을 원본 해상도로 다시 추적합니다. 새 사람이 나오면 그 구간은 다시 보류되므로 `guard review`와 `guard clear`가 한 번 더 필요할 수 있습니다.

### 관찰본 만들기

```bash
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 123000 --to-ms 131000 --faces protagonist
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 123000
```

보류한 화면은 검게, 보류하거나 지운 소리는 무음으로 채우며 남은 보류 구간을 함께 알려 줍니다. `--faces protagonist`를 붙여야 예외로 정한 얼굴이 보입니다. `--silent`는 소리를 뺍니다. 사진은 JPEG 한 장으로 만듭니다. 전사는 지운 말과 보류 구간의 단어를 앞뒤 150ms 여유를 두고 제외합니다.

### 허락, 해제, 전달

파일을 만드는 일과 보여 주는 일은 다릅니다. 모델이 파일을 받으려면 네 단계를 모두 거칩니다.

```bash
workshop guard packet --run jeju --name director1 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "Discover부터 Polish" --output pilot/A --output revisions \
  --boundary "실행 환경에서 이 세션이 닿을 폴더를 제한한 실제 방법"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "Discover부터 Polish" --kind proxy --kind view --kind transcript --kind note \
  --kind pilot --kind range --kind preview --kind timeline --source S001 --source S002 --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0001
workshop guard deliver --run jeju --release R0001 --packet director1
```

1. **받는 사람 지정**은 사용자가 packet 이름 하나를 역할, 모델, 세션, 목적 하나에 묶고, 격리가 실제로 걸려 있음을 확인하는 일입니다. `--output`에는 그 세션이 맡은 출력 폴더를 적습니다(`pilot/A`, `revisions`, `revisions/r01`). 첫 전달 전에 끝내야 하며 나중에 고치지 못합니다. 한 번 쓴 이름은 다시 쓰지 않습니다.
2. **허락**은 사용자가 역할, 실제 모델, 세션, 목적, 자료 종류, 원본, 구간, 얼굴 공개 여부를 정하는 일입니다. `--kind`에는 `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline`, `neutral`, `master`를 씁니다. `--source all`은 그때 등록된 원본 전체입니다.
3. **해제**는 허락 범위 안에서 파일 하나를 받는 사람 하나에 묶는 일입니다. 파일의 해시와 분석 버전도 함께 묶습니다. 허락 여러 개를 합쳐야 범위를 채우면 `--grant`를 모두 적습니다. 적지 않은 허락은 이름이 같아도 근거로 세지 않습니다. 파일에 쓰인 모든 원본이 허락에 있어야 하며, 화면과 소리가 없는 지명 요약도 같습니다.
4. **전달**은 해시를 다시 확인한 사본을 `packets/PACKET/R0001.확장자`에 놓는 일입니다. 해제의 역할, 모델, 세션, 목적이 packet과 모두 같아야 합니다. 해제 하나는 한 번만 전달합니다.

해제할 때와 전달할 때마다 현재의 철회, 보류, 결정, 사람의 자취, 방향, 지명을 다시 읽습니다. `frames.jsonl`과 `frozen/`은 결과물로 등록하지 않으므로 전달할 수 없습니다. Master는 사용자가 `play`로 볼 때는 해제가 필요 없지만, 모델에게 주려면 `guard grant --kind master --product P0052`처럼 그 파일 하나만 가리키는 허락을 따로 받습니다. 이 허락은 결과물 번호와 해시가 모두 같은 파일에만 통하므로, 내용이 같더라도 다른 attempt의 파일에는 새로 받습니다.

#### 받은 만큼만 편집에 쓸 수 있습니다

`pilot`, `preview`, `range`, `cue`는 그 폴더를 맡은 packet에 **지금 놓여 있는 전달본**만큼만 원본을 씁니다.

- 원본을 쓸 수 있게 하는 것은 `proxy`, `view`, `still` 전달본뿐입니다. `range`, `pilot`, `preview`, `neutral`, `timeline`, 전사, 노트를 받았다고 원본의 화면이나 소리를 더 쓸 수는 없습니다. 전사만 받은 구간의 소리를 넣으려면 그 구간의 `proxy`나 `view`를 소리와 함께 전달합니다.
- 화면과 소리는 따로 봅니다. `--silent`로 만든 전달본은 화면만, 소리만 있는 원본의 전달본은 소리만 열어 줍니다.
- 얼굴은 받은 그대로입니다. 가린 사본만 받았으면 주인공도 가린 채로 만들고 피부 보정을 쓸 수 없습니다. 주인공 얼굴을 보이려면 `--faces protagonist`로 만든 전달본이 그 구간을 덮어야 합니다. 전달한 뒤에 새로 정한 예외는 새 전달본을 받은 다음부터 적용됩니다.
- 같은 원본 시각의 화면을 여러 번 전달했다면 마지막에 전달한 유효 화면의 얼굴 예외와 원·네모 가림을 한 묶음으로 씁니다. 소리만 보낸 사본은 이 선택에 영향을 주지 않습니다. 현재 추가한 가림도 유지하고, 어느 사본에서도 들리지 않던 소리는 계속 지웁니다.
- 같은 원본 안에서도 얼굴이 드러난 시각에만 공개 허락을 요구합니다. 앞부분만 얼굴을 보여 주고 뒷부분은 가렸다면 앞 구간의 `protagonist` 허락과 뒤 구간의 `hidden` 허락을 함께 쓸 수 있습니다. 다른 컷에 완전히 가려진 층과 화면 전체를 검게 덮은 `mask` 구간은 얼굴 공개에서 뺍니다. `dissolve`는 양쪽 얼굴을 모두 고려합니다. 부분 마스크나 화면 가장자리에서 얼굴이 완전히 사라졌는지 불분명하면 공개 허락을 요구합니다.
- `range`의 수신자에게는 출력 프레임에 쓰인 원본 화면과 소리 구간의 허락을 요구합니다. 뒤의 가린 구간만 출력하면 앞의 얼굴 공개 허락은 필요 없습니다. 다만 앞에서 끝난 말의 자막이 남았다면 그 발화 구간도 포함합니다. 편집한 사람의 입력 권한과 철회 근거는 계속 전체 편집에 적용합니다.
- `--packet`을 빼도 담당 packet이 하나면 자동으로 적용합니다. 여럿이면 하나를 고르라고 멈춥니다. 감독을 지정했거나 packet을 한 번이라도 배정한 Run에서는 종류와 관계없이 담당자가 없는 편집 폴더를 쓸 수 없습니다. 비교 후보 역시 항상 배정이 필요합니다. 배정을 거뒀으면 새 packet에 필요한 자료를 다시 전달하세요.

드러나는 얼굴이 하나도 없는 Pilot과 미리보기는 얼굴 허락(`--faces protagonist`)이 없는 사람에게도 해제할 수 있습니다.

**모델이나 세션이 바뀌면** 다음 순서로 합니다. 앞선 허락은 이어지지 않습니다.

1. 바뀐 역할의 작업을 멈춥니다.
2. `guard revoke`로 그 packet `K`와 이전 허락 `G`를 거둡니다. 전달본도 함께 격리되고, 그 세션이 만든 Pilot, `range`, 미리보기도 더 쓸 수 없습니다.
3. 새 세션의 격리를 확인하고 새 이름으로 `guard packet`을 정합니다.
4. 새 허락, 해제, 전달을 차례로 합니다.
5. 이어서 쓸 편집은 새 세션이 새 번호의 판으로 다시 만듭니다.

따라서 감독의 packet과 허락은 **Master를 만들고 확인할 때까지 거두지 않습니다.** 먼저 끝내야 할 까닭이 있으면 새 미리보기와 승인 2부터 다시 받는다고 사용자에게 알립니다.

노트와 이야기는 사용자가 자신의 터미널에서 글 전체를 읽고, 표시된 해시 앞부분을 입력해 등록합니다.

```bash
workshop note --run jeju --packet director1 --file work/film-flow/jeju/moments.md --release R0001 --release R0002
```

- `moments.md`, `story.md`, `notes.md`, `audience.md`만 받습니다. 글을 쓴 세션의 packet 폴더나 그 packet이 맡은 출력 폴더에 있어야 하며, Run 폴더에서는 `moments.md`만 받습니다. JSON과 다른 이름의 파일은 등록하지 않습니다.
- `--release`에는 그 packet이 실제로 받았고 지금도 유효한 해제만 적습니다. 다른 세션의 해제를 빌려 쓸 수 없습니다.
- 사적인 장소로 정한 이름이 들어 있으면 멈춥니다.
- 확인한 내용의 사본을 `private/notes/`에 보관하고 그 사본만 전달합니다. 고친 글은 다시 등록합니다.
- 근거가 된 해제를 거두면 노트의 해제와, 그 노트를 근거로 쓴 다른 노트의 해제도 함께 닫힙니다.

### 철회와 노출

```bash
workshop guard revoke --run jeju --id R0001 --reason "대상이 바뀜"
workshop guard exposure --run jeju --id X0001 --checked "세션 종료와 사본 격리를 확인"
workshop guard status --run jeju
```

`--id`에는 해제 `R`, 결과물 `P`, 허락 `G`, 받는 사람 지정 `K`를 씁니다. 철회는 승인과 캐시보다 앞서며 그 파일로 만든 결과까지 막습니다. Pilot, `range`, 미리보기, `timeline`에는 만드는 데 실제로 쓴 전달본의 해제와 packet이 함께 적힙니다. 그 가운데 하나라도 거두면 이 결과물과, 거기에서 나온 중립본과 Master의 해제까지 모두 막힙니다. 거둔 결과물과 내용이 같은 다른 결과물도 함께 막힙니다.

보류, 방향, 지명, 추적이 바뀌어 저절로 거둔 해제도 똑같이 **영구히 닫힙니다.** 결정을 되돌리거나 새로 허락해도 되살아나지 않으므로 새로 해제합니다. 전달하다 중단된 해제는 `ingest`, `list`, `pts`를 뺀 다음 명령이 시작하면서 닫고, 놓인 사본은 격리합니다. `guard status`도 이 정리를 마친 상태를 보여 줍니다. 전달본은 `private/quarantine/`으로 옮기고, 이미 전달한 파일은 해시, 구간, 역할, 모델, 전달 시각과 함께 노출 `X`로 기록합니다. 결과에 `withdrawn`이 있으면 사용자에게 바로 알립니다. **이미 보낸 자료의 회수는 보장할 수 없습니다.** 삭제나 외부 요청은 사용자가 지시할 때만 합니다.

같은 경로에 다른 내용의 파일을 놓아도 기존 전달이 유지되지 않습니다. 상태 조회, 파생물 사용과 Master 확정 시에 전달본의 해시가 달라졌으면 해당 자료를 쓸 수 없습니다. `guard status`에서 격리 결과를 확인하세요.

영향을 받은 가장 이른 단계로 돌아갑니다. Discover라면 보호본과 노트를 새로 만들고, Pilot이라면 같은 조건의 새 Pilot과 승인 1을, 본편이라면 새 revision과 승인 2를 받습니다.

## 방향, 시각, 지명

관찰자는 자기 배정 폴더에 아래 이름의 파일을 쓰고, Workshop이 확인한 뒤 분석의 새 버전으로 발행합니다. `packets/`, `pilot/`, `revisions/` 안의 파일만 읽습니다.

### `orientation.json`

```json
{
  "sources": [
    { "source": "S001", "version": "card copy 1", "spans": [
      { "in_pts": 0, "out_pts": 73800, "rotate_cw": 90, "tilt_deg": 0, "intent": "upright",
        "evidence": "간판 글자와 서 있는 사람이 바로 보임", "state": "fixed" },
      { "in_pts": 73800, "out_pts": 98400, "rotate_cw": 0, "tilt_deg": -1.5, "intent": "upright",
        "evidence": "수평선이 오른쪽으로 내려감", "state": "fixed" }] },
    { "source": "S002", "version": "card copy 1", "spans": [
      { "rotate_cw": 0, "tilt_deg": 0, "intent": "keep",
        "evidence": "의도한 세로 구도", "state": "fixed" }] }
  ]
}
```

```bash
workshop orient --run jeju --file work/film-flow/jeju/packets/director1/orientation.json
```

- `rotate_cw`는 저장된 픽셀에서 바른 화면까지 시계 방향으로 돌릴 전체 각도이며 0, 90, 180, 270 중 하나입니다. 파일에 적힌 회전에 더하는 값이 아닙니다.
- `tilt_deg`는 시계 방향이 양수인 -15~15도 보정입니다. `intent`가 `keep`이면 0이어야 합니다.
- 영상은 첫 PTS부터 끝 PTS까지 빈틈없이 적습니다. 사진은 PTS 없이 한 구간만 적습니다.
- `state`는 확정이면 `fixed`, 단서가 부족하면 `held`, 쓰지 않기로 했으면 `omitted`입니다. `evidence`에는 화면에서 본 단서나 제외한 이유를 적습니다.
- 지금까지 보여 준 방향과 달라진 구간은 모두 사람을 다시 찾아 보호를 합치고, 그 구간을 쓴 전달본을 거둡니다. 구간의 경계나 확정 상태가 바뀐 경우도 같습니다. 결과의 `undecided`는 아직 남은 원본입니다. 새 사람이 나오면 사용자 확인이 다시 필요합니다.

방향이 정해지지 않은 자료도 관찰본으로는 볼 수 있지만 편집에는 쓸 수 없습니다. 본편의 `range`와 `preview`는 고르지 않은 자료까지 모든 영상과 사진의 방향이 정해져야 시작합니다. 회전, 기울기, 구도, 확대는 마지막에 한 번의 변환으로 적용합니다.

### `clock.json`

```json
{
  "groups": [
    { "base": { "source": "S001", "version": "card copy 1" },
      "members": [
        { "source": "S007", "version": "osmo 1", "uncertainty_ms": 40,
          "evidence": "두 녹음에 들리는 문 닫히는 소리와 박수",
          "anchors": [{ "source_ms": 1200, "base_ms": 3600 },
                      { "source_ms": 3601200, "base_ms": 3603960 }] }] }
  ]
}
```

`workshop clock --run jeju --file …`로 발행하고, `workshop clock --run jeju --source S001 --ms 3600`으로 다른 녹음의 같은 순간을 찾습니다. 기준점이 하나면 드리프트를 알 수 없으므로 오차를 0보다 크게 적습니다. 기준점은 `source_ms`와 `base_ms`가 모두 차례로 커져야 하고, 가운데 기준점이 벗어난 만큼은 `uncertainty_ms` 안이어야 합니다. 드리프트가 1000ppm을 넘으면 같은 사건으로 묶지 않습니다. 원본 PTS는 바뀌지 않습니다.

**`--file`은 앞서 발행한 묶음을 모두 새 목록으로 바꿉니다.** 계속 쓸 묶음도 빠짐없이 적습니다. 빠진 원본은 결과의 `left_out`에 나옵니다. 묶음을 빼거나 고쳐서 음소거가 사라질 구간은 그 원본의 `mute` 결정으로 옮겨 적고 `kept_mutes`로 알려 줍니다. 필요 없는 것은 사용자가 확인한 뒤 `guard lift`로 거둡니다.

### `places.json`

```json
{
  "places": [
    { "place_id": "L01", "label": "협재해수욕장", "level": "place", "state": "confirmed",
      "public": true, "evidence": ["S003 12400ms의 안내판", "S003 15100ms의 대화"] }
  ]
}
```

`workshop place --run jeju`는 파일의 위치와 촬영 시각을 기기 안에서 읽고 **좌표를 뺀** 후보 요약을 만듭니다. 사용자가 놓은 지명 표가 없으면 `역지오코딩 미수행`이라고 적습니다. 표는 탭으로 나누며 첫 줄은 `name region lat lon kind radius_m`입니다. `kind`가 `home`, `lodging`, `hospital`, `work`, `school`, `private`인 곳이 가까우면 이름 후보와 촬영 시각을 모두 숨기고 `withheld`로만 적습니다. 그런 이름은 띄어쓰기나 대소문자가 달라도 공개 지명과 노트에 쓸 수 없습니다.

`places.json`은 `--file`로 발행합니다. 좌표만으로 가게 이름을 정하지 않고 간판, 대화, 랜드마크로 확인한 것만 `confirmed`로 적습니다. `confirmed`이면서 `public`이 `true`인 이름만 화면에 쓸 수 있습니다. 이 파일도 앞선 목록을 모두 바꿉니다. 화면에 쓴 지명의 이름을 바꾸거나, 보류하거나, 비공개로 돌리거나, 지우면 그 지명이 들어간 전달본을 거두고 Master도 막습니다.

## 시간

원본 ms는 **첫 표시 프레임을 0으로** 셉니다. 소리가 화면보다 먼저 시작했다면 그 부분은 음수입니다. 소리만 있는 원본은 첫 소리가 0입니다.

```text
원본 ms = 파일 ms + offset_ms
```

- `proxy`와 `view`가 돌려주는 `offset_ms`로 되돌립니다. 가변 프레임 간격은 관찰본에서도 그대로 둡니다.
- 전사의 문장과 단어 시각은 이미 원본 ms입니다. 다시 더하지 않습니다.
- `pts`는 영상과 소리의 PTS를 따로 줍니다. 그 순간에 스트림이 없으면 `null`입니다. 끝까지 쓸 때는 `sources.json`의 `end_pts`를 그대로 `out_pts`에 넣습니다.
- 사진에는 시간축이 없습니다.

### 피드백 시각에서 원본으로 돌아가기

`timeline.json`의 `items`는 컷별 배치입니다. 화면에 실제로 보인 컷은 `video`의 `layers`와 `overlays`에서, 소리는 `audio`에서 찾습니다. 여기의 영상 PTS는 속도를 반영해 원본 시간축에 옮긴 범위입니다.

실제로 보인 프레임은 `frames.jsonl`이 기준입니다. 출력 프레임마다 쓴 원본 PTS, 방향, 구도, 확대, 가린 사람 수를 한 줄씩 적습니다. `pixels`가 1보다 크면 원본보다 크게 늘린 화면입니다. 이 파일은 로컬에서만 봅니다.

## edit.json

컷은 원본 PTS와 `time_base`를 씁니다. `place_ms`, 자막, 지명, 오버레이, 보호 구간은 편집 타임라인의 절대 ms입니다. 모든 구간은 시작을 포함하고 끝을 뺍니다.

```json
{
  "contract": "1.1",
  "rev": "r01",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "card copy 1", "S002": "card copy 1" },
  "sequences": [
    {
      "id": "Q01",
      "change": "졸린 도착이 함께 웃는 순간이 된다",
      "cuts": [
        {
          "id": "Q01-C01",
          "source": "S001",
          "video": {
            "in_pts": 73800, "out_pts": 78600, "time_base": "1/600", "place_ms": 0,
            "fade_in_ms": 500, "speed": "1/1", "cadence": 30,
            "zoom": [
              { "at_ms": 3000, "scale": 1, "cx": 0.5, "cy": 0.5 },
              { "at_ms": 3800, "scale": 1.35, "cx": 0.55, "cy": 0.45, "ease": "smooth" }
            ]
          },
          "audio": { "in_pts": 5904000, "out_pts": 6336000, "time_base": "1/48000", "place_ms": 0, "gain_db": -2, "fade_out_ms": 300 },
          "transition": "cut",
          "captions": [
            { "text": "우리 여기 왜 왔지", "in_ms": 1500, "out_ms": 3300,
              "audio_cut_id": "Q01-C01", "speech_in_ms": 124500, "speech_out_ms": 126000 }
          ],
          "titles": [{ "place_id": "L01", "in_ms": 600, "out_ms": 3600 }],
          "color": "none",
          "protection": []
        },
        {
          "id": "Q01-C02",
          "source": "S002",
          "video": { "duration_ms": 3000, "place_ms": 7500 },
          "transition": "dissolve",
          "captions": [],
          "color": "none",
          "protection": [],
          "fit": "cover"
        }
      ]
    }
  ],
  "music": []
}
```

S001은 영상, S002는 사진이며 S001의 첫 PTS는 0인 예시입니다. `rev`는 폴더 이름과 같아야 하므로 Pilot A의 `rev`는 `"A"`입니다. `contract`와 `output`은 위 값만 받고 `music`은 빈 목록이어야 합니다.

| 필드 | 쓸 수 있는 값 |
|---|---|
| `video`, `audio` | 하나를 빼면 소리만, 또는 화면만 쓰는 컷. 사진은 `duration_ms` 사용 |
| `video.speed` | `"1/1"`(기본), `"1/2"`. 소리에는 적용하지 않음 |
| `video.cadence` | 1초에 고르는 화면 수. 24, 25, 30(기본) |
| `video.zoom` | `at_ms`, `scale`(1~8), `cx`, `cy`, `ease`(`smooth` 기본, `linear`, `cut`) |
| `video.skin` | `track_id`, `strength`(0~1). 빼면 꺼짐 |
| `transition` | `cut`, `dissolve`. dissolve 길이는 앞 컷과 화면이 겹친 길이 |
| `color` | `none`, `dawn-match`, `warm`, `cool`, `soft`, 또는 `preset`, `temperature`, `brightness`, `contrast`, `saturation`, `gamma`를 담은 객체 |
| `crop` | 바로 세운 화면에서 0~1 비율의 `x`, `y`, `w`, `h` |
| `fit` | `contain`(기본, 검은 여백), `cover`(가득 채움) |
| 소리 | `gain_db`(-60~12), `fade_in_ms`, `fade_out_ms`, `low_boom: "mild"` |
| `captions` | `text`, `in_ms`, `out_ms`, `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `position`(`bottom` 기본, `top`) |
| `titles` | `place_id`, `in_ms`, `out_ms`. 왼쪽 위에 표시. 장소가 바뀔 때만 띄우며 A, B, A처럼 돌아오면 다시 쓸 수 있음 |

메모는 `note`에 적습니다. 그 밖의 모르는 필드는 오류로 멈춥니다. 화면이 겹치면 나중에 시작한 컷이 위에 놓이고, 겹친 소리는 모두 섞습니다. 소리가 튀는 곳에는 10~30ms 페이드를 직접 넣습니다.

### 속도와 리듬

파일은 언제나 30fps입니다. `cadence`는 그 안에서 화면이 바뀌는 횟수이고 `speed`는 원본을 재생하는 속도입니다. 출력 프레임마다 목표 시각보다 늦지 않은 마지막 원본 프레임을 실제 PTS에서 고릅니다. 평균 fps로 계산하지 않습니다.

- 24는 다섯 장에 한 번, 25는 여섯 장에 한 번 같은 화면을 반복합니다. 움직임이 고르지 않으므로 대화와 팬에는 30을 씁니다.
- `"1/2"`는 60fps 원본에 어울립니다. 30fps 원본에서는 같은 화면이 반복됩니다. 슬로모션 컷의 소리는 1배속으로 따로 배치합니다.
- 컷 시작에서 0.1초 안에 원본 프레임이 없으면 멈춥니다. `in_pts`를 고칩니다.

### 확대

`at_ms`는 컷의 출력 시작부터 세고, `cx`와 `cy`는 `crop`과 `fit`으로 정한 기본 구도에서의 중심입니다. `ease`는 그 키로 들어가는 움직임입니다. 확대를 쓰면 가장 큰 `scale`이 1.3 이상이어야 하고, 창이 화면을 벗어나면 멈춥니다. 1080p 원본은 `range --full`로 1080p 크기에서 선명도를 보고 무르면 확대를 뺍니다.

### 자막

자막은 화면이 아니라 들리는 소리에 묶습니다. J컷과 L컷에서는 말이 실린 소리 컷의 ID를 `audio_cut_id`에 적습니다. `cue`가 원본 ms를 편집 ms로 바꾸고 말끝 뒤에 0.3초를 남깁니다.

```bash
workshop cue --run jeju --rev r01 --cut Q01-C01 --from-ms 124500 --to-ms 126000
```

자막마다 다음 조건을 지키지 않으면 멈춥니다.

- 말이 시작된 뒤 **첫 출력 프레임**에 나옵니다. 더 일찍도, 더 늦게도 나오지 않습니다.
- 말이 끝날 때까지 남아 있고, 끝난 뒤 0.2~0.5초 안에 내립니다. 같은 자리의 다음 자막이 0.2초 안에 나오거나 편집이 끝날 때만 더 일찍 내립니다.
- 같은 자리의 앞 자막과 겹치지 않고 두 줄을 넘지 않습니다.
- 지운 소리와 그 앞뒤 150ms에 걸친 말, `[확인 필요]`로 표시한 말을 담지 않습니다.

발화 구간은 들리는 소리 안에 있어야 합니다. `cue`가 `muted`를 `true`로 돌려주면 그 말은 자막으로 쓰지 않습니다. 줄 나눔과 위치는 [remotion-captions](../.agents/skills/remotion-captions/SKILL.md)를 따릅니다.

### 보호와 오버레이

`protection`의 `mask`는 완성 화면 기준 비율이며 자막까지 합친 맨 위를 검은 면으로 덮습니다. 움직이지 않으므로 필요한 범위를 모두 덮게 적습니다. `mute`는 그 컷의 소리만 지웁니다. 원본의 모든 쓰임에서 지울 말은 `guard mute`로 정합니다. 편집 파일로 사람 보호를 풀거나 줄일 수는 없습니다.

보호 구간이 컷을 벗어나거나 `mask` 구간의 일부에서라도 그 컷이 보이지 않으면 멈춥니다. 보이는 구간으로 나누어 적습니다.

오버레이는 `assets/`에 둔 투명 PNG나 알파 MOV(ProRes 4444)를 원본처럼 등록한 뒤 씁니다. `overlays`에 `source`, `in_ms`, `out_ms`, `x`, `y`, `w`를 적습니다. `x`, `y`는 왼쪽 위, `w`는 화면 폭에 대한 비율입니다. MOV의 소리는 쓰지 않고 짧으면 마지막 프레임을 유지합니다. 오버레이 속 사람도 똑같이 가리므로 `guard scan`과 사용자 확인이 필요합니다. SVG는 배치 기준으로만 쓰고 렌더링하지 않습니다.

```bash
workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

### 피부와 색

`skin`은 사용자가 `guard exempt --skin`으로 허락한 사람과 구간에만 씁니다. 감독을 정하기 전의 Pilot에는 쓸 수 없습니다. 얼굴 피부만 약하게 고르고 눈, 눈썹, 입, 머리카락, 큰 윤곽은 제외합니다. 겹치거나 옆을 보거나 추적이 불확실하면 0.3초에 걸쳐 꺼집니다. 얼굴 윤곽과 세기는 미리보기를 만들 때 프레임마다 한 번 정해 동결하고, Master는 얼굴을 다시 찾지 않고 그 값을 그대로 씁니다.

색은 `none`에서 시작합니다. HLG와 PQ는 원본에서 SDR Rec.709로 한 번만 바꿉니다. 전역 색은 피부 보정과 따로 적용합니다.

처리 순서는 디코드와 색 변환, 사람 가림, 피부, 방향과 구도와 확대, 전역 색, 컷 합성, 오버레이, 자막과 지명, 검은 `mask`입니다. 피부 보정은 이미 가린 화면만 받으므로 가린 사람을 되살릴 수 없습니다. 조금이라도 비치는 픽셀은 보정하지 않고 투명도도 바꾸지 않습니다.

## Pilot과 가린 비교

감독을 이미 정했다면 [권한 예시](#허락-해제-전달)처럼 `pilot/A`와 `revisions`를 함께 배정하고 필요한 자료를 전달합니다. `workshop pilot --run jeju --candidate A --packet director1`으로 Pilot 하나를 만들어 승인 1을 받습니다. 아래 비교 예시와는 별개의 진행 방식입니다.

비교한다면 같은 사건을 다룬 두 후보를 60~90초로 만들고, 촬영분이 짧으면 둘 다 똑같이 줄입니다. 감독이 정해지기 전에는 `run.json`의 `director`를 비워 둡니다.

후보에게는 중립 Brief, 공통 사건의 해제본, 공통 `directing.md`, 필요한 명령 설명, 자기 출력 폴더만 줍니다. 두 후보의 해제본은 같은 원본, 구간, 가림, 방향이어야 합니다. 한쪽에 줄 수 없으면 둘 다 멈춥니다.

후보의 `edit.json`은 믿을 수 없는 입력입니다. Coordinator는 고치지 않은 파일을 `pilot/A/`, `pilot/B/`에 넣고, `sources`, 화면과 소리, 사진, 단어, 지명, 오버레이가 packet 범위 안인지 직접 읽습니다. 감독이 정해지기 전에는 그 폴더를 맡은 packet이 있어야 `pilot`, `range`, `cue`가 시작합니다. Workshop은 [받은 만큼만](#받은-만큼만-편집에-쓸-수-있습니다) 규칙으로 구간, 얼굴, 소리를 확인하고, 벗어나면 멈추며 접근을 넓히지 않습니다. 감독이 정해진 뒤에도 똑같이 확인합니다.

두 후보에게 가린 사본만 주었다면 두 Pilot 모두 주인공까지 가려진 채로 나옵니다. 그대로 비교하고 해제할 수 있습니다. 후보는 자기 `preview.mp4`를 폴더에서 열 수 없으므로, 스스로 볼 Pilot과 `range`도 `--kind pilot`, `--kind range` 허락으로 해제해 전달합니다.

```bash
workshop guard packet --run jeju --name cand1 --role candidate --model "Astra 6.3 xhigh" \
  --session SESSION_A --purpose "Pilot 비교" --output pilot/A --boundary "후보 세션을 막은 실제 방법"
workshop guard packet --run jeju --name cand2 --role candidate --model "Opus 5.6 xhigh" \
  --session SESSION_B --purpose "Pilot 비교" --output pilot/B --boundary "후보 세션을 막은 실제 방법"
workshop range --run jeju --candidate A --packet cand1 --from-ms 0 --to-ms 12000
workshop pilot --run jeju --candidate A --packet cand1
workshop pilot --run jeju --candidate B --packet cand2
workshop neutral --run jeju --packet blind1 A B
workshop play --run jeju --product P0031
```

`neutral`은 서로 다른 두 세션이 각자의 packet으로 만든 Pilot만 받아, 순서를 섞고 메타데이터를 지운 `pilot-a.mp4`, `pilot-b.mp4`의 결과물 번호를 돌려줍니다. 두 파일은 `private/neutral/PACKET/`에만 있습니다. 사용자는 `play`로 봅니다. 대응표는 `receipts/neutral-map-PACKET.json`에 있으며 선택 전에는 Coordinator만 보관합니다.

Audience에게는 첫 번째 안전한 전체 `preview.mp4`의 해제본과 짧은 대상 관객 설명만 줍니다. 해제본은 사용자가 보는 파일과 해시가 같습니다. Audience에게 허락한 얼굴이나 소리 범위가 그 파일보다 좁으면 다른 판으로 대신하지 않고 Review를 보류합니다.

## 승인과 출력

본편은 일부를 `range`로 살핀 뒤 전체 `preview`를 만듭니다.

```bash
workshop range --run jeju --rev r01 --from-ms 12000 --to-ms 24000
workshop range --run jeju --rev r01 --from-ms 12000 --to-ms 24000 --full
workshop preview --run jeju --rev r01
```

`range`에는 `--rev`나 `--candidate` 가운데 하나와 편집 ms로 적은 `--from-ms`, `--to-ms`가 모두 필요합니다. 끝이 편집보다 길면 편집 끝까지만 만듭니다. `--full`은 1080p 크기로 만들고, `--play`는 사용자의 터미널에서 바로 재생합니다. `preview`에는 `--rev`가 필요하며 늘 전체를 만듭니다. 둘 다 결과물 번호를 돌려줄 뿐이므로 모델에게 보이려면 해제와 전달을 거칩니다.

`preview`와 `pilot`은 만들 때의 편집과 판단을 함께 동결합니다. 한 판은 `private/renders/revisions/r01/`이나 `private/renders/pilot/A/`에 폴더째 한 번에 놓입니다. 편집 폴더에 같은 이름의 결과 파일이 있으면 시작하지 않습니다. 다시 만들려면 다음 번호를 씁니다.

| 파일 | 내용 |
|---|---|
| `preview.mp4` | 1280x720 미리보기 |
| `edit.snapshot.json` | 렌더링한 편집 그대로 |
| `timeline.json` | 컷 배치, 보이는 층, 소리의 위치 |
| `frames.jsonl` | 출력 프레임마다 실제로 쓴 원본 프레임과 구도. 로컬 전용 |
| `frozen/` | 추적, 방향, 시각, 지명, 보호 결정, 피부 보정 자리, 만든 packet이 받은 범위(`limits.json`)의 사본. 위치 좌표와 허락 기록은 없음. 로컬 전용 |
| `binding.json` | 위 파일의 해시, 원본 버전, 보호 상태, 근거가 된 해제와 packet, 화면에 쓴 지명, 출력 조건, 도구의 버전과 실행 파일 해시 |

모두 `private/`에 있으므로 모델 세션은 어느 파일도 직접 열지 못합니다. `preview.mp4`와 `timeline.json`만 결과물로 등록되어 해제하고 전달할 수 있습니다. 승인 2에 적을 두 해시는 명령의 출력값을 씁니다.

사용자는 `workshop play --product P…`로 전체를 보고 듣습니다. 승인한 뒤 Coordinator가 `preview`의 출력값을 승인 2에 옮기고, 출력 직전에 실행 기록을 적습니다.

```json
{
  "approvals": [
    { "approval": 2, "rev": "r01", "binding_sha256": "출력된 값", "preview_sha256": "출력된 값",
      "text": "사용자가 쓴 승인 문장 그대로", "at": "2026-01-10T14:20:00+09:00" }
  ],
  "attempts": [
    { "rev": "r01", "attempt": "a01", "status": "running", "path": "output/film-flow/jeju/r01/a01" }
  ]
}
```

```bash
workshop master --run jeju --rev r01 --attempt a01
workshop play --run jeju --product P0052
```

- `path`는 파일이 아니라 attempt 폴더이며 끝에 `/`를 붙이지 않습니다. `running` 상태는 Run 전체에서 하나만 둡니다.
- `master`는 시작할 때와 결과를 확정하기 직전에 원본, 편집, 동결본, 프레임 표, 도구, 승인 2, 실행 기록, 현재의 철회와 보류, 미리보기의 근거가 된 전달과 packet을 새로 읽습니다. 하나라도 다르면 확정하지 않습니다.
- 출력은 `private/renders/`의 동결본으로 만듭니다. `revisions/r01/edit.json`은 승인 뒤에 바뀌지 않았는지 볼 때만 읽습니다.
- 렌더 도중 근거를 철회하면 이미 시작한 인코딩은 끝까지 진행할 수 있으나 해당 Master를 발행하지 않습니다. 확정과 등록은 같은 잠금 안에서 처리합니다. 확정 이후의 철회는 이미 만든 파일의 전달과 재사용을 막습니다. 실패한 attempt 폴더는 다시 쓰지 않습니다.
- 동결한 뒤 보호가 더 엄격해졌거나, 쓰인 구간의 사람 자취나 방향이 달라졌거나, 화면에 쓴 지명이 바뀌었으면 새 revision과 승인 2가 필요합니다.
- `cache/filmvision/`을 비우거나 다시 빌드하면 실행 파일의 해시가 달라질 수 있습니다. 승인 2와 Master 사이에는 비우지 않습니다.
- **승인 3은 사용자가 바로 그 `master.mp4`를 처음부터 끝까지 보고 들었다고 확인한 뒤에만 적습니다.** 미리보기, 다른 attempt, 일부만 본 시청은 대신하지 못합니다.
- `master`는 `run.json`을 고치지 않습니다. Coordinator가 끝난 상태와 실패 이유를 적습니다. 같은 조건의 재시도는 원인을 고치고 이전 작성자가 멈춘 뒤 새 번호로 한 번만 합니다. 추가 재시도는 사용자에게 묻습니다.

출력은 1920x1080, 30fps, H.264 8비트 SDR Rec.709, AAC 48kHz입니다. 원본의 메타데이터와 챕터는 복사하지 않습니다.

## 멈췄을 때

오류는 `중단:`으로 시작하고 종료 코드 1을 돌려줍니다. 명령이나 옵션을 잘못 적었으면 2입니다. 이때도 잘못된 옵션의 이름만 알리고 입력한 값은 되풀이하지 않습니다. 원본 경로, 파일 이름, 좌표, 가린 말은 출력하지 않습니다.

| 메시지에 있는 말 | 뜻과 다음 할 일 |
|---|---|
| 계약 값이 없거나 다릅니다 | `run.json`이 위 계약과 다릅니다. 기존 Run을 고쳐 맞추지 말고 owner가 확인합니다 |
| 다른 Workshop 작업이 이 Run에 쓰고 있습니다 | 앞 명령이 끝난 뒤 다시 실행합니다 |
| 먼저 guard scan으로 | 그 원본의 추적이 없습니다. `guard scan`을 실행합니다 |
| 보류 상태입니다 | 사용자가 `guard review`로 보고 `guard clear`하거나 구간을 바꿉니다 |
| 방향이 확정되지 않았습니다, 남은 원본은 | `orientation.json`을 발행합니다 |
| 허락 범위를 벗어납니다, 허락한 원본이 아닙니다 | 구간을 줄이거나 사용자가 새 허락을 정합니다 |
| 받는 사람을 정하지 않았거나 거둔 packet | 사용자가 `guard packet`으로 새 이름을 정합니다 |
| 거둔 해제입니다 | 되살릴 수 없습니다. 결과물이 유효하면 새로 해제하고, 아니면 다시 만듭니다 |
| 바뀌어 다시 만들어야 합니다 | 사람의 자취, 보호, 방향, 지명 가운데 하나가 달라졌습니다. 같은 명령이나 새 revision으로 다시 만듭니다 |
| 이 packet으로 받은 범위를 벗어난, 폴더를 맡지 않았습니다 | 후보의 편집을 고치거나 접근을 넓히지 말고 멈춥니다. 맡은 사람이 정말 그 구간을 써야 하면 사용자의 허락으로 `proxy`나 `view`를 해제해 전달합니다 |
| 폴더를 맡은 packet이 여럿입니다 | `--packet`으로 이 편집을 만든 packet을 적습니다 |
| 폴더를 맡은 packet을 거뒀습니다, 폴더를 맡은 packet이 없습니다 | 사용자가 `guard packet --output`으로 맡을 사람을 정하고 자료를 전달한 뒤 다시 만듭니다 |
| 이 결과물을 만든 packet을 거뒀습니다, 근거가 된 해제를 더 쓸 수 없습니다 | 되살릴 수 없습니다. 지금 유효한 전달본으로 새 판을 만들고 그 단계의 승인을 다시 받습니다 |
| 피부 보정을 허락하지 않았거나 | 사용자가 `guard exempt --skin`으로 정한 뒤 그 얼굴이 보이는 전달본을 다시 주거나, `skin`을 뺍니다 |
| 로컬 원본 기록이 없습니다, 로컬 원본 기록과 다릅니다 | `sources.json`을 고치지 말고 owner가 `private/paths.json`을 되살립니다 |
| 고른 원본 프레임과 달라, 원본 시각이 작업 기록과 | 디코드가 어긋나 결과를 버렸습니다. 원본이 그대로인지 `list`로 보고 한 번만 다시 시도합니다 |
| 빌드한 것과 다릅니다 | `cache/filmvision/`의 실행 파일이 바뀌었습니다. 비우고 다시 빌드하며, 동결한 판은 새 revision이 필요합니다 |
| 약속한 화면 수를 쓰지 못해, 약속한 길이까지 쓰지 못해 | ffmpeg가 끝까지 쓰지 않아 결과를 버렸습니다. 디스크 공간을 보고 한 번만 다시 시도합니다 |
| 이미 결과를 만든 판입니다 | 앞선 결과를 그대로 두고 새 번호를 씁니다 |
| 편집 폴더에 결과와 같은 이름의 파일이 | 편집 폴더에 놓인 파일은 결과로 쓰지 않습니다. 누가 놓았는지 확인하고 새 번호를 씁니다 |
| 동결한 값과 다른 것이 있습니다 | 편집, 원본, macOS, ffmpeg, FilmVision 중 하나가 바뀌었습니다. 새 revision과 승인 2로 돌아갑니다 |
| 원본 내용이 등록한 버전과 다릅니다 | 같은 파일을 복구하거나 새 버전으로 등록합니다 |
| FilmVision을 빌드하지 못했습니다 | Swift 도구와 macOS 버전을 확인합니다. 보호 없이 진행하지 않습니다 |
| 실행 실패 | 도구가 멈췄습니다. 적힌 이유를 해결하고 한 번만 다시 시도합니다 |
| 사용자가 자신의 터미널에서 | 모델 세션이 할 수 없는 일입니다. 사용자에게 넘깁니다 |

경고 없이 끝났더라도 화면과 소리의 품질은 사람이 보고 판단합니다.

## v1.0.0 Run 이어 가기

`run.json`의 `skill_version`이 `1.0.0`이고 새 계약 값과 `private/`가 없는 Run만 해당합니다. 엔진 `"3"`의 동작과 출력을 그대로 씁니다. 두 계약의 기록이 섞이면 멈춥니다. 사람을 따라가며 가리는 기능이 없으므로 새 보호가 필요한 작품을 이 방식으로 만들지 않습니다.

| 항목 | v1.0.0에서의 동작 |
|---|---|
| 명령 | `ingest`, `list`, `proxy`, `view`, `pts`, `transcribe`, `pilot`, `preview`, `range`, `neutral`, `master`. `ingest`에는 경로가 필요하며 새 옵션은 거절. 가림이 없으므로 `--faces hidden`도 받지 않음 |
| 결과 | 프로젝트 안의 파일 경로를 출력. 캐시는 `cache/RUN_ID/`, 미리보기와 고정한 파일은 `pilot/CANDIDATE/`와 `revisions/r01/` 안 |
| 등록 | 회전 정보가 충돌하면 보류. 회전을 적용한 크기와 원본의 상대 경로를 `sources.json`에 기록 |
| `edit.json` | `contract` 없음. `output`을 빼면 1920x1080, `30000/1001`. `music` 사용 가능. `speed`, `cadence`, `zoom`, `skin`, `titles`, 자막의 발화 필드는 거절 |
| `neutral` | `packets/PACKET/`에 두 파일을 만듦 |
| 승인 2 | `approval`, `rev`, `engine`, `edit_sha256`, `preview_sha256`, `sources`(출력된 객체 전체), `text`, `at` |
| 실행 기록 | `rev`, `attempt`, `status`, `edit_sha256`, `path` |

## 외부 경계

- 네트워크를 쓰지 않으며 URL, 재생 목록, 심볼릭 링크, 허용한 폴더 밖의 경로를 받지 않습니다.
- 로컬 작업 허락은 전송 허락이 아닙니다. 모델에 자료를 보내는 일은 자료와 모델마다, 유료 호출과 공개는 건마다 따로 허락받습니다.
- 공유와 업로드는 Workshop이 하지 않습니다.

## 한계

- Vision은 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있습니다. 추적은 누락이 없다고 보장하지 않으며, 그래서 사용자가 확인하기 전에는 모두 보류합니다.
- 터미널 확인은 사용자와 모델을 구분하는 보안 장치가 아닙니다. 격리는 실행 환경이 맡습니다. Workshop은 `guard packet`에 적은 경계가 실제로 걸려 있는지 알아낼 수 없습니다.
- 사람이 겹치거나 추적이 끊기는 장면이 많으면 번호가 자주 나뉘어 사용자가 정할 일이 늘어납니다. 보호를 앞세운 결과입니다.
- 피부 보정은 얼굴에만 적용하며 팔과 목은 다루지 않습니다.
- 지명 자료는 들어 있지 않습니다. 출처와 사용 조건은 사용자가 정합니다.
- 입력은 MOV, MP4, M4V, M4A, MKV, WebM, WAV, FLAC, JPEG, PNG입니다. MP3와 HEIC는 WAV와 JPEG로 바꿔 등록합니다. 바꾸면 위치 정보가 빠질 수 있습니다.
- 원본마다 첫 영상과 첫 소리 스트림만 씁니다. 정사각 픽셀이 아닌 영상은 등록하지 않습니다.
- ffmpeg나 ffprobe가 오류를 한 줄이라도 알리면 결과를 쓰지 않습니다. 일부가 손상된 원본도 여기에 걸릴 수 있습니다.
- 긴 편집은 `private/cache/`에 시간당 1GB가 넘는 PCM을 남길 수 있습니다. 관찰본과 `range`도 캐시에 있으므로, 비우면 등록된 결과물을 다시 만들어야 합니다.
- 근거가 된 전달본 하나를 거두면 그 구간과 관계없는 결과물도 함께 막힐 수 있습니다. 긴 변이 1920보다 큰 원본은 첫 해제 전에 `guard scan --fine`을 끝내야 이런 일이 줄어듭니다.
- 화면이나 소리 조각의 끝은 ffmpeg가 끝내며 알린 화면 수와 길이로만 맞춰 봅니다. 화면의 내용은 확인하지 않습니다.
- FilmVision의 Swift Release 빌드는 성공했습니다. Python CLI와 실영상 편집은 실행하지 않아 처리 시간, 추적 성능, Core Image가 그린 화면의 위아래 방향은 확인하지 못했습니다. 첫 원본에서 `guard review --veiled`로 원의 위치부터 봅니다.
