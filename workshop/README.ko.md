# Workshop

[English](README.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](../docs/README.ko.md)

## 개요

Workshop은 원본 열기, 전사, 요청한 효과, 장면 합성, 미리보기, Master 출력을 맡는 Film Me의 로컬 제작 엔진입니다. 감독이 `edit.json`에 장면의 순서와 길이를 적으면 Workshop이 이를 영상으로 만듭니다. 이 문서는 v1.4.1을 기준으로 합니다. 새 작품은 모두 [v1.4 제작](#v14-제작)을 따릅니다. **재개 전용**이라고 적은 곳은 [앞선 계약](#앞선-계약의-run-이어-가기)으로 시작한 Run을 위해 남겨 둔 설명입니다.

![원본과 편집 데이터에서 미리보기와 Master를 만드는 엔진 구조](../docs/figures/engine.ko.svg)

[도식 크게 보기](../docs/figures/engine.ko.svg) · [HTML 원본](../docs/figures/engine.ko.html)

이 문서는 명령, 편집 형식, 기록, 오류 복구의 유일한 기준입니다. 다른 문서는 여기로 연결합니다. 전체 제작 순서는 [제작 흐름](../docs/workflow.ko.md)에서, 폴더별 역할은 [작업공간](../docs/workspace.ko.md)에서 확인합니다.

![원본 시각과 완성본 시각을 연결하는 타임라인](../docs/figures/timeline.ko.svg)

[도식 크게 보기](../docs/figures/timeline.ko.svg) · [HTML 원본](../docs/figures/timeline.ko.html)

원본은 읽기만 하며 결과 파일은 덮어쓰지 않습니다. 미리보기와 Master는 모두 원본에서 만듭니다. 전사는 말을 찾는 보조 자료입니다.

## v1.4 제작

v1.4.0으로 시작한 Run은 처음 사용한 Film Flow 스킬과 기록된 버전을 유지합니다. Workshop은 계약 1.4에서 1.4.0과 1.4.1을 모두 읽고 재개할 때 최초 계약 표시와 대조합니다.

**Coordinator와 배정받은 작업자를 위한 설명입니다.** 사용자는 채팅에서 요청하고, 보고, 결정합니다. 명령, 번호, JSON 작성을 사용자에게 넘기지 않습니다. 새 작품은 스킬 `1.4.1`, workflow `v7`, 계약 `1.4`, 엔진 `6`을 쓰며 `mode`가 없습니다. packet, 허락, 해제, 실작 허용 기록, 터미널 확인 문구도 없습니다.

`workshop`은 프로젝트 루트에서 실행하는 `.venv/bin/python -m workshop`을 줄인 표기입니다. `start`, `task`, `note`, `master`는 작품을 시작한 채팅에서만 실행합니다. 보기와 렌더 명령은 배정받은 작업자도 실행할 수 있습니다.

### 작품 시작하기

```bash
workshop start --run jeju input/jeju                  # 사용자가 지정한 촬영분으로 새 작품 시작
workshop start --run jeju                             # 다시 연결. 아무것도 다시 보내지 않음
workshop start --run jeju input/jeju/day3             # 촬영분을 더하거나 바뀐 파일을 다시 엶
workshop start --run jeju2 --restart jeju             # 같은 촬영분으로 처음부터 다시 만들기
workshop start --run jeju2 --restart jeju input/jeju  # 촬영분을 지정해 다시 만들기
```

- 새 Run은 Orca 주 채팅의 실제 설정이 `gpt-6.3-astra xhigh`일 때만 만들어집니다. `start`가 직접 확인하고 `run.json`과 계약 표시를 적습니다. 두 파일을 손으로 만들거나 고치지 않습니다.
- `start` 전에는 Run 폴더에 `brief.md`만 둘 수 있습니다. `tasks/`는 시작한 뒤에 만듭니다.
- 경로는 `input/`이나 이 Run의 `assets/` 안에 있는 파일이나 폴더를 프로젝트 루트 기준으로 적습니다. 링크는 따라가지 않습니다.
- `--restart`에는 새 Run ID가 필요하며 `brief.md`만 복사합니다. 앞선 Run이 1.4일 때만 경로를 뺄 수 있습니다. 앞선 작품에 끝나지 않았거나 상태를 모르는 요청이나 출력이 있으면 멈춥니다.

답에는 현재 상태와 함께 다음 필드가 들어 있습니다.

| 필드 | 쓰임 |
|---|---|
| `resumed` | 이미 있던 작품이면 `true` |
| `inputs.sources` | `id`, `version`, `path`, `kind`, `video_ms`, `audio_ms`, `rotate_cw`, `turn_clear`. `S001` 같은 번호와 `v1` 같은 버전은 자동으로 붙음 |
| `inputs.changed` | 바뀐 파일은 같은 번호의 `v2`가 됨. 이전 버전은 더 열리지 않음 |
| `inputs.ask` | 사용자에게 물어볼 경로. 이 경로만 물음 |
| `inputs.excluded` | 지원하지 않거나 손상된 파일. 수량만 알림 |
| `inputs.available` | `0`이면 다른 촬영분을 요청 |
| `notice` | 한 번만 나옴. 장면과 소리가 모델 제공사에 전달될 수 있다는 안내이므로 첫 답변에 옮김 |

파일이 바뀌었는지는 디스크에서의 위치, 크기, 수정 시각으로 봅니다. 이 값이 모두 같게 바꿔치기한 파일은 알아낼 수 없습니다. 재부팅하거나 디스크를 다시 연결하면 그대로인 파일도 바뀐 것으로 보일 수 있습니다.

### 작업 배정과 기록

`work/film-flow/jeju/tasks/`에 파일 하나마다 JSON 객체 하나를 적고 `task`에 넘깁니다. `--file`을 빼면 바뀐 원본을 반영하고 현재 상태를 돌려줍니다.

```bash
workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a.json
workshop task --run jeju
```

**배정** · 답이 `"send": true`일 때만 Orca로 한 번 보냅니다. `false`면 같은 요청이 이미 있다는 뜻입니다.

```json
{"action": "assign", "id": "dir-a", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "pilot/A", "instructions": "항구에 도착하는 장면으로 75초 Pilot을 만드세요.",
 "sources": [{"source": "S001", "picture": [[0, 42000]], "sound": "all"},
             {"source": "S002", "picture": "all"}]}
```

| 필드 | 규칙 |
|---|---|
| `id` | 내용이 바뀐 작업에는 새 ID를 씀 |
| `role`, `model` | `director`(`gpt-6.3-astra xhigh`나 `claude-opus-5-6 xhigh`), `scout`(`gemini-helium medium`), `close_look`(`gemini-4-neon high`), `audience`(`gpt-6.3-astra high`나 `claude-opus-5-6 high`, 감독과 다른 모델), `advisor`(`gpt-6.2-sol medium`) |
| `output` | 감독은 `pilot/A`나 `revisions/r01`. 나머지는 `packets/이름`이며 빼면 `packets/ID` |
| `sources` | 원본마다 한 항목. `picture`와 `sound` 가운데 하나 이상을 원본 ms의 `[[시작, 끝]]`이나 `"all"`로 적음. `version`은 생략 가능 |
| `base`, `cuts` | 바탕이 되는 판과 고칠 컷 ID. `base`는 `output`과 달라야 함. `sources`와 `base` 가운데 하나는 필요 |
| `session`, `dispatch` | 배정할 때는 생략 가능. Orca가 알려 주면 `update`로 적고, 적은 뒤에는 바꾸지 않음 |
| `user_request` | 사용자가 한 말 그대로. 표에 없는 모델, 감독 교체, 세 번째 Pilot에 필요 |

본편 판은 사용자가 방향을 고른 뒤에만 맡길 수 있으며 고른 감독의 세션으로 자동 배정됩니다. 끝나지 않은 요청은 폴더, 세션, 컷을 잡고 있으므로 그 감독의 앞선 요청부터 닫습니다.

**진행, 완료, 취소** · Orca에서 상태를 확인할 수 없으면 `unknown`으로 적고, 확인될 때까지 다시 맡기지 않습니다. 취소는 Orca에서 멈춘 것을 확인한 뒤에만 적습니다.

```json
{"action": "update", "id": "dir-a", "session": "SESSION_ID", "dispatch": "DISPATCH_ID", "state": "running"}
```

```json
{"action": "result", "id": "dir-a", "state": "completed", "outputs": ["edit.json"]}
```

```json
{"action": "cancel", "id": "dir-a", "reason": "사용자 요청으로 Orca에서 멈춤"}
```

`update`의 상태는 `assigned`, `running`, `unknown`이고 `result`는 `completed`, `failed`입니다. `outputs`에는 맡은 폴더 안의 파일을 적습니다. `expired`가 붙은 요청은 `"adopted": false`로 닫힙니다. 늦게 온 결과를 쓰지 말고 새 ID로 다시 맡깁니다.

**선택 사항인 음성 입력** · Coordinator가 해당 세션에서 소리 자체를 모델에 전달할 수 있는 허용 도구를 확인한 경우에만 `update`에 실제 `session`과 함께 적습니다. 그 밖에는 생략합니다. 도구 식별자만 적고 명령, 경로, 인증 정보는 넣지 않습니다.

```json
{"action": "update", "id": "edit-r01", "session": "SESSION_ID", "state": "running", "audio_tool": "TOOL_ID"}
```

`"audio_tool": null`이나 `"state": "unknown"`을 적으면 연결 기록이 해제됩니다. 도구를 더는 쓸 수 없을 때도 해제하세요. Workshop은 도구를 자동으로 찾거나 실행하거나 시험하지 않습니다. 도구 이름과 WAV 파일만으로 모델이 소리를 받았다고 판단할 수 없습니다.

**제한** · 사용자가 쓰지 말라고 한 것을 적습니다. 부를 때마다 전체를 새로 적습니다. 답의 `stop_and_cancel`에 나온 요청은 멈춘 뒤 취소합니다.

```json
{"action": "limits", "sources": [{"source": "S003", "ranges": [[0, 5000]]}], "models": [], "external": true}
```

`"external": false`면 모델로 보내는 일을 모두 막습니다. `ranges`를 빼면 그 원본 전체를 제외합니다.

**결정** · 사용자가 채팅에서 결정했을 때만 그 말을 그대로 적습니다. 답이 분명하지 않으면 한 번 더 묻습니다.

```json
{"action": "decide", "decision": "direction", "output": "pilot/A", "text": "사용자가 한 말 그대로"}
```

| `decision` | `output` | 필요한 것 |
|---|---|---|
| `direction` | `pilot/A` | 반영된 감독의 `result`와 그 결과로 만든 Pilot |
| `preview` | `revisions/r01` | 반영된 `result`, 그 결과로 만든 전체 `preview`, 유효한 방향 결정 |
| `final` | `r01/a01` | 끝까지 만들었고 사용자가 시청한 Master |

### 촬영분 열기

```bash
workshop list --run jeju
workshop proxy --run jeju --source S001
workshop view --run jeju --source S001 --from-ms 10000 --to-ms 18000
workshop transcribe --run jeju --source S001
workshop pts --run jeju --source S001 --ms 10000
```

`proxy`, `view`, `transcribe`는 프로젝트 기준의 파일 경로를 출력합니다. `proxy`와 `view`는 파일 시각에 더해 [원본 시각](#시간)을 구하는 값도 알려 줍니다. 전사의 시각은 이미 원본 기준입니다. `view --play`는 이 기기에서 바로 재생합니다. 화면과 소리는 촬영된 그대로이며 파일에 적힌 회전을 적용합니다.

### Observe

**계약 1.4**에서 배정받은 구간을 관찰할 때는 `observe`를 씁니다. 전체 프록시나 전사문에는 요청 범위 밖의 자료가 담길 수 있습니다. 다른 명령으로 제한을 피하지 않습니다. Workshop은 Orca가 알려 준 현재 세션 번호를 배정과 대조합니다. 공유 작업공간에서 작업자 사이의 격리를 보장하지는 않습니다. 다음 예시는 요청한 구간이 대상 안에 있다고 가정하며 각 담당 세션에서 실행합니다.

```bash
workshop observe --run jeju --source S001 --from-ms 0 --to-ms 20000
workshop observe --run jeju --task dir-a --source S001 --from-ms 1000 --to-ms 5000 --fps 6 --sound --transcribe
workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 2000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

대상은 하나만 고르고 정수 ms로 시작을 포함하고 끝은 제외합니다. 한 번에 최대 30초까지 요청하고 긴 구간은 이어서 나눕니다. 화면은 기본 1 fps입니다. 1~24 사이의 정수를 고르고 `ceil(길이_ms × fps / 1000)`이 48장 이하여야 합니다. 예를 들어 12 fps로 5초를 관찰할 때는 4초에서 나눕니다.

| 대상 | 담당과 범위 |
| --- | --- |
| `--source ID` | Scout, Close look, 감독이 `sources`로 받은 원본 판만 씁니다. **화면과 소리의 구간은 각각** 원본 시각으로 확인합니다. 사진은 `"picture": "all"`로 배정하고 0ms부터 요청합니다. |
| `--edit` | 감독이 자기 배정 폴더에서 편집 중인 `edit.json`을 씁니다. 편집 전체의 컷, 소리, 오버레이가 배정 원본이나 `base`에서 맡긴 컷이 쓴 범위에 들어야 합니다. `base`만으로 원본을 직접 열 수 없습니다. 임시 `range`의 실제 첫 프레임 시각을 더해 요청한 표본만 편집 시각으로 돌려줍니다. |
| `--preview` | 새 Audience 세션이 최신 전체 시사본만 씁니다. r01이라면 `"base": "revisions/r01"`로 배정하고 `cuts`와 `sources`는 뺍니다. 채택된 편집, 시사본과 기록한 해시가 일치해야 합니다. 같은 판을 편집 시각 순으로 한 번 읽습니다. 관객에게는 해당 표본과 짧은 대상 시청자 설명만 줍니다. |

`--task`는 원래 owner가 감독 배정 전 `prepare`에서 원본을 처음 살필 때만 생략합니다. 앞선 요청이 있다면 모두 종료된 Scout나 Close look이어야 합니다. 작업자는 만료되지 않은 `assigned` 또는 `running` 요청에 실제 `session`이 기록된 뒤 시작합니다.

**시안 비교** · 두 감독 모두에게 같은 사건, 원본 판, 화면과 소리 구간, 기준 편집과 컷을 배정한 뒤 관찰합니다. 표본 지시와 간접 소리 자료도 똑같이 줍니다. Workshop은 시안을 새로 맡길 때 아직 열려 있고 만료되지 않은 다른 시안과 연결합니다. 한쪽 결과를 먼저 채택하거나 렌더해도 비교 조건은 유지합니다. 상대 상태를 모르면 관찰을 보류합니다. 앞선 요청이 모두 끝난 뒤 맡기는 시안은 다른 자료를 쓸 수 있습니다. 시안 수와 비용 제한은 그대로입니다.

초기 1.4에서 양쪽 모두 연결 기록이 없으면 같은 비교일 수 있어 두 배정을 대조합니다. 별개 요청인데 이 때문에 막히면 Orca에서 실제 중지를 확인하고 해당 요청을 닫은 뒤 허용된 작업을 새 ID로 맡깁니다. 앞선 결과는 보존합니다. `neutral`은 고른 두 시안의 배정을 다시 대조하며 원본 판, 구간, 기준 편집과 컷이 같을 때만 재비교할 수 있습니다.

- `--sound`는 음량 추이를 더합니다. 소리만 필요하면 `--no-picture --sound`를 씁니다. `--transcribe`와 `--audio`에는 각각 `--sound`가 필요하며 해당 구간에만 적용됩니다.
- `--transcribe`는 로컬 MLX Whisper로 한국어를 전사합니다. `--audio`는 [소리 입력 도구를 기록한](#작업-배정과-기록) Astra 본편 감독과 Audience, Scout, Close look에게만 짧은 스테레오 WAV를 더합니다. 최초 owner, 모든 Pilot과 Opus는 음량과 선택 전사를 씁니다. 도구가 소리 자체를 전달할 수 없으면 `--audio`를 빼고 그 한계를 남깁니다.
- 응답 JSON의 `path`는 `observations/` 아래 매번 새로 만든 폴더입니다. 배정 폴더 기준이고 최초 owner는 Run 루트 기준입니다. 그 안에 명시된 파일만 엽니다. `observation.json`에는 `path`를 제외한 같은 내용이 있습니다. `clock`은 `source` 또는 `edit`이고 `from_ms`, `to_ms`, 요청 `fps`도 기록합니다. 화면을 요청하지 않으면 `fps`는 null입니다. 배정, 렌더 완료, 결정 기록은 바뀌지 않습니다.

| 응답 | 읽는 법 |
| --- | --- |
| `picture.frames` | PNG 이름인 `file`과 실제 시각 `at_ms`가 있습니다. 사진 시각은 null입니다. 1/fps초마다 그 안에 들어온 첫 프레임만 남깁니다. 이미지를 시간순으로 열고 표본 사이의 모습은 미확인으로 둡니다. |
| `sound.levels` | 소리가 있는 부분의 100ms마다 `in_ms`, `out_ms`, `rms_dbfs`를 적습니다. 음량이 null이면 해당 구간의 표본값이 모두 0입니다. WAV를 만들었으면 `sound.file`에 이름이 있습니다. |
| `sound.transcript.segments` | 시각을 붙인 `text`와 `words`입니다. `ok`인 전사가 비어도 무음으로 여기지 않습니다. `unavailable`은 전사할 소리가 없다는 뜻이고 `failed`는 전사 실패입니다. 나머지 자료를 읽고 판단하지 못한 부분을 밝힙니다. |
| `picture.status`, `sound.status` | `ok`는 성공, `not_requested`는 미요청, `no_stream`은 해당 줄기 없음, `no_frames`와 `no_samples`는 구간에 표본이 없다는 뜻입니다. 전사도 생략하면 `not_requested`입니다. |

자료를 함께 놓기 직전에 배정, 사용자 제한과 입력을 다시 확인합니다. 추출에 실패하거나 입력이 바뀌면 새 묶음을 놓지 않습니다. 도구 오류는 원인을 고친 뒤 배정이 유효할 때 한 번만 재시도합니다. 요청이 바뀌었거나 상태를 모르면 멈추고 Coordinator가 확인합니다. 원본 판이나 편집이 바뀌면 현재 배정을 확인합니다. 앞선 묶음은 보존하고 이번 입력으로 만든 자료만 씁니다. 실제로 받은 표본, 소리를 직접 들은 범위와 남은 불확실성을 밝힙니다. 근거가 부족한 필수 결정은 보류합니다.

### v1.4의 edit.json

감독은 맡은 폴더에 `edit.json`을 씁니다. `rev`는 폴더 이름과 같으므로 `pilot/A`이면 `"A"`입니다. 아래는 `S001`의 화면과 소리가 모두 PTS 0에서 시작하는 예시입니다.

```json
{
  "contract": "1.4",
  "rev": "A",
  "output": { "width": 1920, "height": 1080, "fps": "30/1" },
  "sources": { "S001": "v1", "S002": "v1" },
  "sequences": [
    { "id": "Q01", "change": "졸린 도착이 함께 웃는 순간이 된다", "cuts": [
      { "id": "Q01-C01", "source": "S001",
        "video": { "in_pts": 6000, "out_pts": 10800, "time_base": "1/600", "place_ms": 0 },
        "audio": { "in_pts": 480000, "out_pts": 864000, "time_base": "1/48000", "place_ms": 0 },
        "titles": [{ "text": "협재 해변", "in_ms": 600, "out_ms": 3600 }],
        "captions": [{ "text": "우리 여기 왜 왔지", "in_ms": 2500, "out_ms": 4300,
                       "audio_cut_id": "Q01-C01", "speech_in_ms": 12500, "speech_out_ms": 14000 }],
        "effects": [{ "type": "face_blur", "target": "left_person", "start_ms": 0, "end_ms": 1800 }] },
      { "id": "Q01-C02", "source": "S002", "transition": "dissolve", "fit": "cover",
        "video": { "duration_ms": 3000, "place_ms": 7500 } } ] }
  ],
  "music": []
}
```

뒤에 나오는 [필드 표](#editjson)를 그대로 쓰되 다음이 다릅니다.

- 컷에는 `id`, `source`와 `video`나 `audio`만 있으면 됩니다. 나머지는 생략할 수 있습니다.
- `titles`에는 `place_id` 대신 `text`를 두 줄, 80자 안으로 적습니다. 타이틀끼리 겹칠 수 없습니다.
- `rotate_cw`(0, 90, 180, 270)와 `tilt_deg`(-15~15)는 컷에 적습니다. `rotate_cw`는 저장된 픽셀에서 바른 화면까지 시계 방향으로 돌릴 전체 각도입니다. 빼면 파일에 적힌 회전을 따릅니다.
- `effects`는 컷 안에 적습니다. `video.skin`과 최상위 `effects`는 받지 않습니다.
- `protection`의 `mask`와 `mute`는 그대로 씁니다. `mute`는 그 컷에만 적용되므로 같은 말을 쓴 컷마다 적습니다.
- `assets/`의 투명 PNG나 MOV는 `start`로 연 뒤 받은 번호를 `overlays`에 적습니다.

### 얼굴 가림

기본은 촬영된 그대로입니다. 사용자가 가려 달라고 한 사람과 구간에만 적용합니다.

| 필드 | 규칙 |
|---|---|
| `start_ms`, `end_ms` | 속도까지 적용한 컷의 첫 표시 프레임을 0으로 셈. 끝은 빼며 컷의 길이를 넘을 수 없음 |
| `target` | 구간의 첫 화면에서 골라 따라갈 사람. `only_person`은 얼굴이 하나일 때만, `left_person`, `right_person`, `center_person`은 둘 이상일 때만 씀. 그 밖의 짧은 이름에는 `box`나 `keys`가 필요 |
| `box` | 구간의 첫 화면에서 그 얼굴 하나만 담은 `[x, y, 폭, 높이]`. 그 뒤로는 Workshop이 따라감 |
| `keys` | `[{"at_ms": 0, "box": [0.1, 0.2, 0.15, 0.25]}, …]`. 추적하지 않고 가릴 자리를 직접 적음. 시각은 `start_ms`와 같은 기준. 하나면 구간 내내 유지하고, 여럿이면 차례로 커지며 구간의 첫 화면과 마지막 화면까지 덮어야 함 |

좌표는 회전한 뒤, 기울기와 크롭과 확대를 적용하기 전 화면의 비율입니다. `box`와 `keys`는 함께 쓰지 않습니다. 위 예시의 컷은 원본 10초에서 정속으로 시작하므로 `[0, 1800)`은 원본 10초 이상 11.8초 미만입니다.

한 사람으로 정할 수 없거나 도중에 놓치면 Workshop은 짐작하지 않고 멈춥니다. 먼저 `box`를 적습니다. 그래도 누구를 가릴지 분명하지 않으면 위치나 옷차림을 한 번만 묻습니다. 추적이 불안하면 구간을 줄이거나, 컷이나 구도를 바꾸거나, `keys`를 적습니다. 컷의 원본, 구간, 속도를 바꾸면 효과도 다시 적습니다. 렌더 명령의 답은 `effects`에 가림마다 편집 시각을 알려 주므로 최종 구도에서 그곳을 확인합니다. **가림은 완성된 영상에서만 얼굴을 숨깁니다. 작업하는 모델이 보는 자료를 익명으로 만들지는 않습니다.**

### Pilot부터 Master까지

`pilot`, `preview`, `neutral`은 감독의 `result`가 반영된 뒤에만 쓸 수 있습니다. 편집 중에 감독은 `cue`와 [`observe --edit`](#observe)를 씁니다.

1. **Pilot** · `pilot/A`를 맡깁니다. 비교하려면 같은 `sources`로 `pilot/B`도 맡깁니다. 편집하는 동안 구간을 살핍니다.

   ```bash
   workshop cue --run jeju --candidate A --cut Q01-C01 --from-ms 12500 --to-ms 14000
   workshop observe --run jeju --task dir-a --edit --from-ms 0 --to-ms 8000 --fps 6 --sound
   ```

   `edit.json`을 마치면 감독마다 `result`를 적습니다. 그다음 전체 Pilot을 만들고, 두 편이면 비교본도 만듭니다.

   ```bash
   workshop task --run jeju --file work/film-flow/jeju/tasks/dir-a-result.json
   workshop pilot --run jeju --candidate A
   workshop neutral --run jeju --packet compare1 A B
   ```

   Workshop은 만들기 전과, 파일을 놓고 기록하기 직전에 요청, 편집, 원본을 확인합니다. 새 요청으로 바뀌었거나 하나라도 달라졌으면 파일을 놓지 않습니다. `result` 뒤에 컷을 고치려면 같은 폴더를 새 ID로 맡기고 그 `result`를 적습니다.

   `cue`는 말 한마디의 자막 시각을 계산합니다. `neutral`은 비교할 때만 쓰며, 여기서 `--packet`은 비교 묶음에 붙이는 새 이름일 뿐입니다. 사용자에게는 답의 `files`에 나온 두 사본만 보여 줍니다. 어느 사본이 어느 Pilot인지는 `receipts/neutral-map-compare1.json`에 있으며, 사용자가 고를 때까지 알리지 않습니다.
2. **방향 결정** · Pilot을 보여 준 뒤 `direction`을 적습니다. `output`에는 `pilot/A`처럼 원래 폴더를 적습니다. 고른 감독이 끝까지 맡습니다.
3. **본편** · `revisions/r01`을 맡깁니다. 감독이 구간을 이어서 살피고 놓친 부분을 알립니다. Coordinator가 `result`를 적은 뒤 전체를 만듭니다.

   ```bash
   workshop observe --run jeju --task edit-r01 --edit --from-ms 0 --to-ms 8000 --sound
   workshop task --run jeju --file work/film-flow/jeju/tasks/edit-r01-result.json
   workshop preview --run jeju --rev r01
   ```

4. **시사본 결정** · 전체 시사본을 보여 준 뒤 `preview`를 적습니다. Workshop이 승인을 그 파일에 묶으므로 해시를 옮겨 적지 않습니다.
5. **Master** · 승인한 판을 출력합니다.

   ```bash
   workshop master --run jeju --rev r01 --attempt a01
   ```

6. **최종 결정** · 사용자가 이 파일을 끝까지 본 뒤 `final`을 적습니다.

| 파일 | 자리 |
|---|---|
| Pilot | `work/film-flow/jeju/private/renders/pilot/A/preview.mp4` |
| 전체 시사본 | `work/film-flow/jeju/private/renders/revisions/r01/preview.mp4` |
| Master | `output/film-flow/jeju/r01/a01/master.mp4` |

`range`, `pilot`, `preview`는 만든 파일을 `path`로, `master`는 `file`로 알려 줍니다. 로컬에서 1080p 구간본을 만들 때는 `workshop range --run jeju --rev r01 --from-ms 0 --to-ms 8000 --full`을 씁니다. `range --play`는 결과를 이 기기에서 바로 재생합니다.

영상을 만든 판은 고치지 않습니다. 이후의 수정은 다음 판에 담고 시사본과 결정을 새로 받습니다.

```json
{"action": "assign", "id": "edit-r02", "role": "director", "model": "gpt-6.3-astra xhigh",
 "output": "revisions/r02", "base": "revisions/r01",
 "sources": [{"source": "S001", "picture": [[18000, 19000]]}],
 "instructions": "Q01-C01에서 웃는 모습이 보이는 화면을 1초 더 길게 두세요."}
```

이 예시는 허용된 편집 전체를 기준으로 삼고 화면 1초만 더 맡깁니다. `cuts`에 특정 컷만 지정한다면 전체 편집에 쓰는 나머지 자료는 `sources`로 따로 배정해야 합니다.

`master`는 실행 기록과 실패 이유를 스스로 적습니다. 시도 번호는 한 번만 쓸 수 있으므로 원인을 고친 뒤 `a02`로 다시 합니다. 원본이 바뀌면 그 원본을 쓴 판과 결정만 다시 엽니다.

같은 작품을 다시 시작한 Run 사이에는 미완료 작업을 중복 배정할 수 없습니다. 새 본편 편집을 맡기면 이전 시사본 승인이 만료됩니다. 방향을 다시 고르면 새로 맡긴 본편만 승인할 수 있습니다. 최종 수락은 마지막으로 출력에 성공한 파일과 연결됩니다. 파일이 없거나 바뀌었다면 새 attempt로 출력합니다.

### 그림, 재료, 메모

```bash
workshop gfx export --run jeju --rev r01 --request q07
workshop gfx accept --run jeju --id j07
workshop catalog --run jeju browse --word quiet --detail
workshop catalog --run jeju give --item ID@VERSION --detail
workshop clock --run jeju --file work/film-flow/jeju/packets/scout-1/clock.json
workshop note --run jeju --request scout-1 --file work/film-flow/jeju/packets/scout-1/moments.md
```

- **그림** · [새 그림 그리기](#새-그림-그리기)를 `--packet` 없이 따릅니다. 답에 나온 `bundle`을 오프라인 VM으로 옮겨 그리고, `return` 폴더에 `output.mov`와 `receipt.json`을 둔 뒤 `accept`를 실행합니다. 정의와 소스가 같으면 Pilot과 본편 어디서든 같은 `job_id`를 씁니다. 바뀌면 새 `q` 번호로 요청합니다.
- **재료** · `browse`, `find`, `give`가 항목을 바로 돌려줍니다. `--detail`을 붙이면 나오는 `source` 경로의 파일을 `gfx/그래픽ID/`에 복사해 고치고, `ref`를 `materials`에 적습니다.
- **템플릿 보관** · 시사본을 승인한 뒤 사용자가 채팅에서 요청했을 때만 `catalog draft`와 `catalog keep`을 실행합니다. `catalog retire`와 `catalog revoke`는 이 기기의 모든 작품에 적용되므로 지금도 사용자가 자신의 터미널에서 실행합니다.
- **시각 맞추기** · [`clock.json`](#clockjson)은 따로 녹화한 자료의 시각을 맞출 때만 필요합니다. 같은 순간을 보여 주는 `split`이 그 예입니다.
- **메모** · `--request`에는 그 글을 맡긴 요청 ID를 적습니다. 요청에 담당 세션이 적혀 있어야 합니다. Run 폴더나 `packets/`, `pilot/`, `revisions/`의 폴더 바로 아래에 있는 `moments.md`, `story.md`, `notes.md`, `audience.md`, `brief.md`만 받습니다. 고친 글은 새 요청으로 등록합니다.

### v1.4에서 멈췄을 때

| 메시지에 있는 말 | 다음 할 일 |
|---|---|
| 끝나지 않은 요청 | 실제 완료나 취소를 기록한 뒤 새 ID로 맡깁니다 |
| 원본이 바뀌었거나 없습니다 | 그 경로로 `start`를 실행합니다. `edit.json`에 새 버전을 적고 그 원본을 쓴 결과를 다시 만듭니다 |
| 누구인지 정할 수 없습니다, 하나로 정할 수 없습니다 | 그 얼굴 하나만 담은 `box`를 적습니다. 그래도 분명하지 않으면 위치나 옷차림을 한 번 묻습니다 |
| 놓쳤거나 다른 사람과 가를 수 없습니다 | 가림 구간을 줄이거나, `keys`를 적거나, 다른 컷이나 구도를 씁니다 |
| 사용자가 쓰지 말라고 한 | 그 원본, 구간, 모델을 뺍니다. 기록한 제한을 우회하지 않습니다 |
| 이미 영상을 만든 판입니다, 이미 결과를 만든 판입니다 | 다음 Pilot이나 본편 폴더를 씁니다 |
| 결과가 반영되지 않았습니다 | `pilot`, `preview`, `neutral`이나 결정보다 먼저 감독의 `result`를 적습니다. 마지막 요청이 만료, 실패, 취소로 끝났으면 그 폴더를 새 ID로 맡깁니다 |
| 결과를 반영한 뒤 편집이 바뀌었습니다, 반영한 결과가 바뀌어 | 그 폴더를 새 ID로 맡기고 `result`를 적은 뒤 만듭니다. 이미 영상을 만든 판이면 다음 폴더를 씁니다 |
| 이미 쓴 attempt입니다 | 다음 시도 번호를 씁니다 |
| v1.4 Run에는 없는 명령입니다, 없는 옵션입니다 | `ingest`, `personal`, `guard`, `play`, `--faces`, `--silent`, `--slot`은 앞선 계약에만 있습니다 |

### v1.4에서도 쓰는 뒤쪽 설명

| 절 | v1.4에서 |
|---|---|
| [준비](#준비) | 도구와 모델은 같음. 폴더 구조는 계약 1.3의 예시 |
| [시간](#시간) | 그대로 적용 |
| [edit.json](#editjson) | 속도, 확대, 자막, 오버레이, 색은 위의 차이를 빼고 적용. 피부 보정은 쓰지 않음 |
| [그래픽](#그래픽), [장면 합성](#장면-합성) | 형식과 한계는 같음. packet, 전달, 사용자 터미널 절차는 건너뜀 |
| [재료 목록](#재료-목록) | 재료의 종류와 키트 예시는 같음 |
| **재개 전용**이라고 적은 곳 | 적용하지 않음 |

## 보호 계약

> **재개 전용, 계약 1.1~1.3.** 이 계약으로는 새 Run을 만들 수 없습니다. 기록된 버전, 모드, owner를 그대로 둡니다. 새 작품은 [v1.4 제작](#v14-제작)을 따릅니다.

계약 1.3의 `run.json`에 있는 Workshop 필드입니다. `mode`는 `protected`이거나, 시작할 때 사용자가 공유 위험을 수락하고 고른 [`personal`](#personal)입니다. 모드 누락, 알 수 없는 값, 다른 모드의 기록이 섞이면 중단합니다.

```json
{
  "run": "jeju",
  "skill_version": "1.3.0",
  "workflow": "v7",
  "workshop_contract": "1.3",
  "mode": "protected",
  "engine": "5",
  "owner": "Coordinator 세션",
  "director": "",
  "attempts": [],
  "approvals": []
}
```

끝까지 바꾸지 않는 값은 `run`과 버전 네 개(`skill_version`, `workflow`, `workshop_contract`, `engine`), `mode`, `owner`입니다. `owner`에는 이 Run을 만든 Coordinator의 실제 세션 ID를 적습니다. Workshop은 모드별 기록을 확인하고 최초 owner와 계약, 모드를 `private/contract.json`에 봉인합니다. `director`, `attempts`, `approvals`는 진행하면서 owner가 채웁니다. 감독은 지정했을 때나 승인 1에서 고른 뒤에 실제 세션 ID로 적습니다. 그래픽, 글자 스타일, 장면 합성, 재료 전달은 이 세션에만 열립니다.

Run 명령은 `run`과 버전 네 개부터 읽습니다. 하나라도 없거나 다르면 멈추고, 계약을 낮추거나 올려 진행하지 않습니다. 앞선 버전으로 시작한 Run은 [원래 계약](#앞선-계약의-run-이어-가기)으로만 이어 갑니다.

### 세션 확인

1.4에서는 `start`가 이 확인을 맡습니다. 1.3 Run을 이어 갈 때는 Orca의 현재 채팅, 프로젝트, 실제 Coordinator 설정 `gpt-6.3-astra xhigh`를 확인합니다. 값이 비었을 때만 해당 세션의 권한 있는 호스트에서 `.venv/bin/python -m workshop session`을 실행합니다. 인자나 Run 없이 현재 Codex 스레드의 열린 턴만 조회합니다. Orca 세션과 Codex 스레드 ID를 구분하고 출처, 프로젝트, 턴, 모델과 effort를 대조합니다. 충돌하거나 확인할 수 없으면 멈춥니다. 요청값이나 이전 턴으로 채우지 않습니다. 모델에 홈 접근 권한을 주거나 다른 역할을 이 결과로 증명하지 않습니다.

### 실작 허용 기록부터 적습니다

Protected와 계약 1.2의 Run은 역할마다 실제 격리를 확인하고 사용자가 `private/boundary.json`을 직접 적어야 작업할 수 있습니다. 형식, 적을 수 있는 때, 멈추는 조건은 [작업공간](../docs/workspace.ko.md#실작-허용-기록)에 있습니다. 거절, 미결정, 확인 불가는 모두 중단입니다. 보호를 더하거나 거두거나 상태를 보는 명령을 뺀 모든 명령이 시작할 때마다 이 기록을 다시 읽습니다. 기록은 격리를 만들지 않으며, Orca가 역할별 격리를 강제할 수 있는지는 아직 확인하지 못했습니다.

[기록 예시](../docs/workspace.ko.md#만드는-순서)를 기준으로 실제 세션마다 한 줄씩 적습니다. Coordinator는 owner와 같아야 합니다. Run에는 `permission`, `workshop`, `tools`를, 역할마다 `files`, `network`, `continuity`를 기록합니다. 각 항목에는 상태(`state`), 근거(`basis`), 확인 시각(`at`)이 필요합니다. 입력 읽기 전용, 맡은 폴더에만 쓰기, 비공개 자료 차단, 허가된 모델 연결, 같은 세션의 재개 여부를 실제 설정에서 확인합니다. 모든 항목이 `allowed`여야 합니다. 사용자가 소유한 파일의 권한은 600으로 둡니다.

### 누가 무엇을 열 수 있나

| 대상 | 열 수 있는 것 |
|---|---|
| 모든 모델 세션 (Coordinator 포함) | 자기 요청과 packet, 자기에게 해제된 사본, 자기가 맡은 편집 폴더(`story.md`, `edit.json`, 감독의 `gfx/`와 `requests/` 같은 입력), 자기가 쓰는 Run 기록 |
| 사용자와 로컬 Workshop | 원본, `input/`, `cache/`, `private/` 전체(미리보기, 프레임 표, 동결본, `range`, 중립본, 그래픽 결과 포함), `workshop/materials/`, 원래 파일 이름과 경로 |
| 렌더 VM | 그래픽 묶음 하나(소스, 쓴 키트, 크기와 길이, `props`)와 빈 출력 폴더 하나 |

`pilot/`과 `revisions/`는 모델 세션이 고칠 수 있는 폴더이므로 믿지 않습니다. Workshop은 거기에서 입력만 읽고 **결과는 하나도 쓰지 않습니다.** 만든 파일은 모두 `private/`에 두며, 그 가운데 해제하고 전달한 사본만 packet으로 나갑니다. 감독 자신이 만든 미리보기도 같습니다.

Protected에서는 세션을 실행하는 환경이 이 경계를 강제해야 합니다. Workshop은 모델 세션이 직접 닿을 수 없는 곳에서 실행하고, 일반 요청에는 번호와 상태, 정리된 오류만 돌려줍니다. [승인에 필요한 정보](#승인과-출력)는 사용자가 별도로 전합니다. 강제할 수 없는 역할이 있으면 미디어를 열기 전에 멈춥니다. 사용자의 허락이 격리를 대신하지 않습니다. `guard packet`도 이미 막아 둔 방법을 사용자가 확인해 적는 기록이며 격리를 만들지 않습니다.

### 명령을 실행하는 사람

| 실행 | 명령 |
|---|---|
| 사용자가 자신의 터미널에서 직접 | Personal의 `ingest`, `personal approve`, `personal stop`과 공통 `guard review`, `guard speech`, `guard exempt`, `guard clear`, `guard packet`, `guard grant`, `note`, `play`, `--play`, `gfx export`, `gfx accept`, `catalog browse`, `catalog give`, `catalog draft`, `catalog keep`, `catalog retire`, `catalog revoke` |
| 푸는 쪽일 때만 사용자 확인 | `guard lift` |
| 직접 그린 그림을 만든 세션 밖에 줄 때만 사용자 확인 | Protected의 `guard release`, Personal의 `personal share` |
| 역할의 요청을 받은 로컬 Workshop | 나머지 전부. `master`는 Coordinator의 요청만 받음 |

확인 문구는 사용자만 자기 터미널에서 입력합니다. Personal에서 Coordinator는 아래 [승인 범위의 로컬 명령](#personal)만 호출합니다. 응답은 번호, 상태와 정리된 오류로 제한합니다. 계약 1.3에서 수동 `guard packet`, `grant`, `release`, `deliver` 절차는 Protected 전용입니다.

## 준비

- Apple Silicon macOS, Python 3.12.x. 모든 명령은 프로젝트 루트에서 `.venv/bin/python -m workshop`으로 실행합니다.
- `ffmpeg-full`과 `ffplay` (libass, zimg, libx264 포함)
- Swift 도구. 첫 추적 때 `workshop/vision/`의 `FilmVision`을 이 기기에서 한 번 빌드해 `cache/filmvision/`에 둡니다. 외부 패키지와 네트워크를 쓰지 않습니다. 빌드한 파일의 해시를 함께 적어 쓸 때마다 맞춰 보고, 다르면 멈춥니다.
- 전사할 때는 `mlx_whisper`와 미리 받아 둔 `mlx-community/whisper-large-v3-mlx`
- 지명을 찾을 때만 사용자가 직접 놓은 `private/gazetteer.tsv`
- 감독이 새 그림을 그리는 작품에만 [렌더 VM](renderer/README.ko.md). 글자 스타일과 장면 합성에는 필요 없습니다.

[Python 환경 만들기](../docs/getting-started.ko.md#환경-만들기)에 따라 패키지를 준비하세요. 저장소 루트에서 `uv sync --offline --frozen`으로 `.venv`를 만듭니다. `.venv/bin/python -m workshop --help`로 알 수 있는 것은 CLI가 열린다는 사실뿐입니다. 전사 모델은 실행 계정의 [Hub 캐시](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhubcache)에 둡니다. 기본 경로는 보통 `~/.cache/huggingface/hub`입니다. 전사할 때는 `HF_HUB_OFFLINE=1`로 동작하며, 모델이 없으면 멈춥니다.

Workshop은 아무것도 내려받지 않습니다. 필요한 도구나 모델이 없으면 다른 것으로 대신하지 않고 멈춥니다.

아래는 계약 1.3 Run의 구조입니다. 1.4에서는 `start`와 `task`가 `run.json`을 적고 요청 파일은 `tasks/`에 둡니다. `personal.json`, `boundary.json`, `paths.json`, `guard.json`과 전달본은 없습니다.

```text
input/                                  원본. 읽기만 합니다
cache/filmvision/                       이 기기에서 빌드한 도구
work/film-flow/RUN_ID/
  run.json  sources.json  brief.md  moments.md
  personal.json                         Personal의 허용 제안
  assets/                               따로 등록할 투명 PNG, MOV
  packets/PACKET/                       받는 사람 한 명의 해제본 (R0001.mp4), 재료 목록 (C0001/)
  receipts/                             Coordinator만 보는 기록
  pilot/CANDIDATE/  revisions/r01/      맡은 세션의 편집 입력만
    story.md  edit.json  gfx/lamp/index.tsx  requests/q07.json
  private/                              사용자와 로컬 Workshop 전용
    boundary.json                       Protected의 실작 허용 기록
    personal.json                       Personal의 시작 기록
    contract.json                       봉인한 계약
    graphics/j07/                       record.json  bundle/  return/  result/
    catalog/ledger.json                 재료 목록을 전달한 기록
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
workshop/kit/                           배포하는 제작 키트와 templates/의 예시
workshop/materials/kept/                여러 Run이 함께 쓰는 고정 버전과 보관한 템플릿
```

같은 Run의 기록은 한 번에 한 명령만 바꿉니다. Master는 별도 잠금으로 한 번에 하나만 만들며, 렌더 중에도 `guard revoke`로 허락을 거둘 수 있습니다. 캐시는 Run마다 나뉘며, 캐시에 파일이 있다는 사실은 볼 수 있다는 허락이 아닙니다.

## 제작 순서

> **재개 전용, 계약 1.1~1.3.** [철회와 노출](#철회와-노출)까지의 하위 절도 모두 같습니다. 새 작품은 [Pilot부터 Master까지](#pilot부터-master까지)를 따릅니다.

아래에서 `workshop`은 `.venv/bin/python -m workshop`을 줄인 표기입니다. 성공하면 JSON을 출력하며, 결과물은 경로 대신 `P0001` 같은 번호로 알려 줍니다.

| 단계 | Workshop에서 하는 일 | 넘어가는 조건 |
|---|---|---|
| 1. Brief | 없음. 미디어를 열지 않음 | 범위, 주인공, 음성, 모델별 허락, 모드, 필수·선택 효과를 합의하고 모드별 시작 조건을 확인함 |
| 2. Ingest | `ingest`, `list`, `guard scan`, 직접 검토 또는 Personal 목록 승인 | 등록 실패를 처리하고 사용자가 확인을 마침 |
| 3. Discover | `proxy`, `view`, `transcribe`, `place`, `orient`, `clock`, `note` | 맡은 해제본을 실제로 보고 들음 |
| 4. Story | `note`로 이야기 등록 | Pilot으로 만들 방향을 정함 |
| 5. Pilot | `pilot`, 비교할 때 `neutral`. 지정한 감독은 `catalog`, `gfx`도 | 승인 1 |
| 6. Edit | `range`, `cue`, `preview`, 필요할 때 `catalog`, `gfx` | 허용된 모든 영상과 사진의 방향이 정해지고 전체가 이어짐 |
| 7. Polish | 새 revision에서 `range`, `gfx`, `preview` | 감독이 전체 해제본을 보고 들음 |
| 8. Review | 해제하고 전달한 미리보기 | 승인 2 |
| 9. Master | `master`, 사용자의 `play` | 사용자가 그 파일을 끝까지 본 뒤 승인 3 |

### Personal

> **재개 전용, `mode`가 `personal`로 기록된 계약 1.3 Run.** `personal start`는 닫혀 있어 항상 멈춥니다. 나머지 명령으로 이어 갑니다.

본인이 촬영한 자료를 신뢰하는 기기에서 다루는 모드입니다. 같은 계정의 다른 프로세스가 원본, 비공개 파일과 다른 역할의 작업에 닿을 수 있습니다. 통신 목적지 제한, 완전한 블라인드, 이미 보낸 자료 회수는 보장할 수 없습니다. 모드는 바꾸지 않습니다.

**사용자**가 자신의 터미널에서 Run과 owner, 공유 위험을 확인하고 허락한 경로만 명시해 등록합니다. 시작할 때의 동의는 `private/personal.json`에 남아 있습니다. `boundary.json`을 만들지 않습니다. 등록만으로 모델 전송이 허용되지는 않습니다.

```bash
workshop ingest --run jeju --version v1 input/day1
```

**Coordinator**는 `workshop guard scan --run jeju --no-speech`로 전사 없이 추적합니다. [등록과 첫 확인](#등록과-첫-확인)의 실패·정밀 추적 규칙도 적용합니다. 실제 번호와 버전으로 `work/film-flow/jeju/personal.json`에 제안을 씁니다. 아래는 후보 한 명의 범위만 보입니다.

```json
{"roles":[{"slot":"one","role":"candidate","model":"gpt-6.3-astra xhigh",
 "purpose":"pilot","output":"pilot/A","kinds":["view","pilot"],
 "sources":[{"source":"S001","version":"v1","picture":[[0,12000]],"sound":[[3000,5000]]}]}]}
```

- 첫 제안에 필요한 역할을 모읍니다. 이후에는 새 slot만 제안합니다. 이미 쓴 이름은 철회 뒤에도 다시 쓰지 않습니다. `slot`이 packet 이름입니다. `model`에는 Film Flow의 모델 ID와 명명된 effort 사이에 공백을 둡니다.
- `role`별 `kinds`는 아래 표에서 고릅니다. `output`은 후보와 감독만 한 폴더씩 지정합니다. 후보는 `pilot/A`처럼 Pilot 하나, 감독은 Pilot 하나 또는 `revisions/r01` 같은 한 판을 맡습니다.
- `sources`는 원본 판마다 한 항목입니다. `picture`와 `sound`는 각각 생략하거나 `[]`면 허용 없음, `"all"`이면 그 판의 해당 스트림 전체, 구간 목록이면 시작 포함·끝 제외 정수 ms입니다. 한 스트림 이상을 허용합니다. `faces` 기본은 `hidden`입니다. `protagonist`도 사용자가 터미널에서 별도로 `guard exempt`로 정한 예외만 허용합니다.

| `role` | `kinds` |
| --- | --- |
| `coordinator` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `neutral` |
| `scout` | `proxy`, `view`, `still`, `transcript` |
| `close_look` | `view`, `still` |
| `candidate` | `view`, `still`, `pilot`, `range` |
| `director` | `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline` |
| `audience` | `preview` |

**사용자**는 터미널에서 `workshop personal approve --run jeju`로 실제 모델 전송 목록을 검토합니다. Workshop은 원본 버전과 해시를 고정합니다. 검토 중 바뀌면 다시 확인합니다. 승인하면 정상적으로 추적해 가린 화면과 지정한 소리만 열립니다. 미추적·불확실한 화면, 보류, 수동 가림과 음소거는 유지합니다. 자동 처리는 얼굴, 문서와 민감한 말을 놓칠 수 있습니다. 전체 시청으로 기록하지 않습니다. 직접 검토는 `guard review`와 `guard clear`로 합니다. 메모, 재료, 그림, 템플릿 보관도 별도 사용자 확인이 필요합니다.

**Coordinator**는 중립적인 대기 요청으로 시작합니다. 실제 Orca 세션, Dispatch와 적용된 모델·effort를 대조한 뒤 한 slot에 한 세션만 연결합니다. Workshop은 입력한 값의 일관성만 확인합니다. Coordinator 자신은 owner 세션으로 `--dispatch` 없이 연결합니다. 담당 감독은 `run.json`의 `director` 세션이어야 합니다. 승인 1 뒤 그 세션에 본편용 별도 감독 slot을 연결합니다. 다음은 후보에게 12초를 무음으로 주는 예입니다. 실제 ID로 바꾸세요. 소리를 포함하면 3000~5000ms 구간만 따로 요청합니다.

```bash
workshop personal bind --run jeju --slot one --session SID --dispatch DID --model 'gpt-6.3-astra xhigh'
workshop view --run jeju --source S001 --version v1 --from-ms 0 --to-ms 12000 --slot one --silent
workshop personal share --run jeju --slot one --product P0001
```

Personal에서 역할마다 범위가 다르면 `proxy`, `view`, `transcribe`에 `--slot`을 붙입니다. 위 예시에서 `--silent`만 빼면 같은 12초 구간 중 허용한 3~5초의 소리만 담습니다. `--slot`을 빼면 로컬에서 열 수 있는 전체 범위로 만들며 해당 역할의 허락을 벗어난 파일은 전달이 거절됩니다.

**감독 선택과 교체** · 승인 1은 `approvals`에 정수 `approval` 1, 선택한 원래 Pilot 결과물 번호 `pilot`, 사용자의 `text`와 시간대가 있는 `at`으로 적습니다. 중립 사본을 비교했다면 대응표에서 선택한 원래 번호를 찾습니다. 본편은 해당 Pilot 제작자와 같은 세션에 배정합니다. 다른 세션으로 교체할 때는 기존 허락을 먼저 철회하고 새 허락을 받습니다. `transfers`에는 `role`을 `director`로, `pilot`을 해당 번호로, `from`과 `to`를 전후 세션으로 적고 교체를 허락한 `text`, `at`과 방향 결정 `direction`을 남깁니다. `keep`이면 새 판에서 승인 2를 다시 받습니다. `restart`이면 새 Pilot에서 승인 1부터 받습니다. 승인과 교체 기록을 지우거나 덮어쓰지 않습니다.

**관객** · 감독이 전체를 보고 Review에 올릴 때 새 세션에 배정합니다. 이때 감독에게 전달한 최신 전체 시사본 한 판이 고정됩니다. 다시 시청시키려면 별도 호출 승인과 새 세션, 해당 `preview` 결과물 번호를 포함한 새 관객 slot 승인이 필요합니다.

확인한 전달만 사용합니다. 파생물은 해당 slot의 종류와 모든 기여 원본의 판, 해시, 구간, 화면·소리와 얼굴 허락을 만족해야 합니다. Audience에는 첫 안전한 전체 시사본 한 판만 줍니다. 새 그림이 보여 확인이 필요하면 사용자가 끝까지 본 뒤 터미널에서 같은 `personal share`를 실행합니다. Master는 자동 전달하지 않습니다. Personal에서는 `guard packet`, `guard grant`, `guard release`, `guard deliver`를 쓰지 않습니다.

**재개와 철회** · 상태에서 실제 승인 ID를 확인합니다. 두 번째 명령은 사용자가 해당 허락을 철회할 때만, 마지막은 작품 전체를 끝낼 때만 씁니다.

```bash
workshop guard status --run jeju
workshop guard revoke --run jeju --id A0001 --reason withdrawn
workshop personal stop --run jeju
```

`slots`의 `approval`이 철회할 번호입니다. `active`와 해당 전달의 `reusable`이 모두 참이고 현재 Orca 배정이 일치할 때만 `placed`에 표시한 전달 `L`을 재사용합니다. 종료하면 원본 해시를 다시 읽지 않습니다. 해제 `R`만 확인되면 같은 `share`로 이어 갑니다. 복사 `V`만 남으면 상태 조회에서 격리합니다. 불확실한 상태, 노출, 해시 변경, 철회는 재시도하지 말고 번호와 이유를 보고합니다. 수신자 교체 전 기존 허락을 철회하고, 범위 변경은 새 slot으로 승인받습니다. 철회한 허락과 그 파생물은 되살리지 않습니다. 중단이나 승인 3 뒤에는 제작과 전달을 닫고 상태 조회와 철회를 유지합니다. 기존 납품물은 보존합니다.

### 등록과 첫 확인

> **재개 전용, 계약 1.1~1.3.** 1.4에서는 [`start`](#작품-시작하기)로 촬영분을 엽니다.

```bash
workshop ingest --run jeju --version "card copy 1" input/day2
workshop list --run jeju
workshop guard scan --run jeju
workshop guard status --run jeju
```

- Protected에서 `ingest` 경로를 빼면 `input/` 전체를 등록합니다. 파일을 교체했다면 새 버전 이름을 쓰고, 경로까지 바뀌었다면 `--id S001`을 붙입니다.
- 하나라도 실패하면 명령은 실패로 끝납니다. 성공한 파일은 등록되고, 실패는 `F001` 같은 번호와 이유로 남습니다. 실제 경로는 `private/paths.json`에만 있습니다.
- 회전 정보가 서로 다르거나 비스듬하면 미확정 상태로 등록합니다.
- 스트림의 시작이나 끝 시각을 알 수 없으면 추정하지 않고 등록을 보류합니다.
- `sources.json`은 번호를 보여 주는 목록이고 기준은 `private/paths.json`입니다. 목록이 사라졌거나 일부만 남았으면 다음 명령이 기준 표에서 되살립니다. 둘의 내용이 다르거나, 목록은 있는데 기준 표가 없으면 멈춥니다. 번호를 S001부터 다시 매기지 않으므로 목록을 손으로 고치지 말고 owner가 백업에서 `paths.json`을 되살립니다. 둘 다 비어 있는 새 Run은 그대로 등록을 시작합니다.
- `guard scan`은 네 직각 방향으로 사람을 찾고 전사를 준비합니다. 처음에는 모든 사람을 가리고 모든 구간을 보류합니다. `--again`은 앞선 기록에 새 보호를 더하며 기존 보호를 줄이지 않습니다. `--no-speech`는 전사를 건너뜁니다.
- `guard scan --source S001 --from-ms 0 --to-ms 42000 --fine`은 고른 구간을 줄이지 않은 원본 해상도로 다시 찾습니다. 아무도 찾지 못한 구간에도 쓸 수 있습니다. 먼 얼굴이나 반사가 있을 만한 곳, 긴 변이 1920보다 큰 원본에서 전달할 구간은 **첫 해제 전에** 실행합니다. 전달한 뒤 정밀 추적으로 사람의 자리가 달라지면 그 전달본을 거두고, 그것을 받아 만든 Pilot, 미리보기, Master도 모두 막힙니다.

**추적 방식이 바뀌기 전에 시작한 v1.1 Run**에서 이전 기록에 `pairwise-v1`이 없으면 해당 화면과 기존 화면 결과물은 보류됩니다. `guard scan`을 다시 실행하면 옛 사람 번호와 정밀 추적 범위를 재사용하지 않고 새 번호로 처음부터 찾습니다. 수동 가림과 이력은 보존합니다. 사용자가 `guard review`로 화면을 다시 확인하고, 필요하면 새 번호로 예외를 정한 뒤 `guard clear`로 풉니다. 모델에 줄 사본은 새로 만들어 해제·전달하고, 기존 동결본에서 Master를 이어가려면 새 revision에서 미리보기를 만든 뒤 승인 2를 다시 받습니다.

이어서 사용자가 자신의 터미널에서 확인합니다. 아래 예외와 음소거는 실제 사람 번호와 구간을 확인하고 하나씩 결정합니다. 원본 전체를 보고 들었을 때만 구간을 생략한 `guard clear`를 실행하세요.

```bash
workshop guard review --run jeju --source S001
workshop guard exempt --run jeju --source S001 --track T0003 --from-ms 0 --to-ms 42000
workshop guard mute --run jeju --source S001 --from-ms 51200 --to-ms 52400 --reason "주소를 말함"
workshop guard review --run jeju --source S001 --veiled
workshop guard clear --run jeju --source S001
```

`guard review`는 가리지 않은 원본에 사람 번호와 눈금, 원본 ms를 얹어 이 기기에서만 재생합니다. `--veiled`는 가린 결과를, `--full`은 줄이지 않은 원본 크기를 보여 줍니다. 초록 원은 지금 실제로 드러나는 사람, 노란 원은 가리는 사람, 빨간 원은 놓쳤거나 누구인지 가를 수 없는 사람입니다. 방향이 바뀌는 원본은 구간마다 나누어 재생하며, 좌표를 쓰는 `box`와 `circle`도 그 구간 안에서만 정합니다. 이 파일들은 결과물로 등록하지 않으므로 해제할 수 없습니다.

### 보호 결정

> **재개 전용, 계약 1.1~1.3.** 1.4에서는 [얼굴 가림](#얼굴-가림)이나 컷의 `protection`을 씁니다.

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

> **재개 전용, 계약 1.1~1.3.** 1.4에서는 [`task`](#작업-배정과-기록)로 작업을 맡깁니다.

다음 명령과 승인 1 뒤의 갱신 예시는 Protected용입니다. [Personal](#personal)은 `bind`와 `share`를 씁니다. 모델이 파일을 받으려면 네 단계를 모두 거칩니다.

```bash
workshop guard packet --run jeju --name director1 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "Discover부터 Pilot" --output pilot/A \
  --boundary "실행 환경에서 이 세션이 닿을 폴더를 제한한 실제 방법"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "Discover부터 Pilot" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind pilot --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0001
workshop guard deliver --run jeju --release R0001 --packet director1
```

지정한 감독의 Pilot까지 필요한 권한입니다. `S002`는 사진이라 `--kind still`이 있어야 해제할 수 있습니다. 감독을 이미 정했어도 이 packet에 `revisions`를 함께 맡기지 않습니다. 본편 권한은 [승인 1 뒤에](#승인-1-뒤에-본편-권한을-새로-줍니다) 새로 줍니다.

1. **받는 사람 지정**은 사용자가 packet 이름 하나를 역할, 모델, 세션, 목적 하나에 묶고, 격리가 실제로 걸려 있음을 확인하는 일입니다. `--output`에는 지금 맡길 출력 폴더만 적습니다(`pilot/A`나 `revisions/r01`). 앞으로 만들 판은 미리 맡기지 않습니다. 첫 전달 전에 끝내야 하며 나중에 고치지 못합니다. 한 번 쓴 이름은 다시 쓰지 않습니다.
2. **허락**은 사용자가 역할, 실제 모델, 세션, 목적, 자료 종류, 원본, 구간, 얼굴 공개 여부를 정하는 일입니다. `--kind`에는 `proxy`, `view`, `still`, `transcript`, `note`, `places`, `range`, `pilot`, `preview`, `timeline`, `neutral`, `master`를 씁니다. `--source all`은 그때 등록된 원본 전체입니다.
3. **해제**는 허락 범위 안에서 파일 하나를 받는 사람 하나에 묶는 일입니다. 파일의 해시와 분석 버전도 함께 묶습니다. 허락 여러 개를 합쳐야 범위를 채우면 `--grant`를 모두 적습니다. 적지 않은 허락은 이름이 같아도 근거로 세지 않습니다. 파일에 쓰인 모든 원본이 허락에 있어야 하며, 화면과 소리가 없는 지명 요약도 같습니다.
4. **전달**은 해시를 다시 확인한 사본을 `packets/PACKET/R0001.확장자`에 놓는 일입니다. 해제의 역할, 모델, 세션, 목적이 packet과 모두 같아야 합니다. 해제 하나는 한 번만 전달합니다.

계약 1.2와 1.3 Protected의 `guard packet`은 누가 어느 판을 쓰는지 모호해지지 않도록 `--output`을 좁게만 받습니다.

| 적은 값 | 결과 |
|---|---|
| `--output pilot/A` | 받음 |
| `--output revisions/r01` | `--role director`이고 `--session`이 `run.json`의 `director`와 같을 때만 받음 |
| `--output pilot/A --output revisions/r01`, `--output revisions/r01 --output revisions/r02` | 거절. packet 하나에 폴더 하나 |
| `--output revisions` | 거절. 앞으로 만들 판까지 모두 맡기게 됨 |
| 거두지 않은 packet이 이미 맡은 폴더 | 거절. 받는 사람이 같아도 마찬가지 |
| 적지 않음 | 받음. Audience처럼 편집 폴더를 쓰지 않는 packet |

- 같은 판에 자료가 더 필요하면 packet을 새로 만들지 않고, 처음과 같은 목적으로 허락, 해제, 전달을 더합니다.
- 이 명령은 승인 1을 확인하지 않습니다. 감독을 미리 지정한 Run에서도 `revisions/r01`은 사용자가 승인 1을 한 뒤에만 맡깁니다.

해제할 때와 전달할 때마다 현재의 철회, 보류, 결정, 사람의 자취, 방향, 지명을 다시 읽습니다. `frames.jsonl`과 `frozen/`은 결과물로 등록하지 않으므로 전달할 수 없습니다. Master는 사용자가 `play`로 볼 때는 해제가 필요 없지만, 모델에게 주려면 `guard grant --kind master --product P0052`처럼 그 파일 하나만 가리키는 허락을 따로 받습니다. 이 허락은 결과물 번호와 해시가 모두 같은 파일에만 통하므로, 내용이 같더라도 다른 attempt의 파일에는 새로 받습니다.

#### 승인 1 뒤에 본편 권한을 새로 줍니다

같은 감독 세션이 이어 가더라도 Pilot의 권한은 본편으로 넓어지지 않습니다. 세션이 그대로인지와 격리를 다시 확인한 뒤, `revisions/r01`만 맡는 새 packet에 허락, 해제, 전달을 처음부터 합니다.

```bash
workshop guard packet --run jeju --name director2 --role director --model "Opus 5.6 xhigh" \
  --session SESSION_ID --purpose "r01 본편" --output revisions/r01 \
  --boundary "승인 1 뒤에 다시 확인한 실제 방법"
workshop guard grant --run jeju --role director --model "Opus 5.6 xhigh" --session SESSION_ID \
  --purpose "r01 본편" --kind proxy --kind view --kind still --kind transcript --kind note \
  --kind range --kind preview --kind timeline --source S001 --source S002 \
  --media picture --media sound --faces protagonist
workshop guard release --run jeju --product P0001 --grant G0002
workshop guard deliver --run jeju --release R0002 --packet director2
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
```

- 역할, 모델, 세션, 목적은 packet과 허락에 똑같이 적습니다. 하나라도 다르면 전달하지 않습니다.
- 이미 만든 `P0001`은 다시 만들지 않고 새 허락으로 해제합니다. 해제 하나는 한 번만 전달하므로 새 번호가 필요합니다.
- 앞 packet에서 받은 원본 구간과 재료의 상세는 이어지지 않습니다. 본편에 쓸 것은 모두 다시 전달합니다. Pilot의 그림도 새 요청으로 VM에서 다시 그립니다.
- 비교 후보를 골랐으면 packet을 만들기 전에 [실작 허용 기록의 그 줄](../docs/workspace.ko.md#역할을-더하거나-바꿀-때)을 `director`로 바꾸고 `run.json`의 `director`를 적습니다.
- `r02`가 필요해지면 그때 `revisions/r02`만 맡는 packet을 같은 방법으로 정합니다. 한 폴더를 두 packet에 맡기지 않습니다.
- 같은 세션의 앞선 packet은 거두지 않습니다. 그때까지 받은 자료가 새 그림의 근거에도 들어가므로, 거두면 본편의 그림까지 막힐 수 있습니다.

#### 받은 만큼만 편집에 쓸 수 있습니다

`pilot`, `preview`, `range`, `cue`는 그 폴더를 맡은 packet에 **지금 놓여 있는 전달본**만큼만 원본을 씁니다.

- 원본을 쓸 수 있게 하는 것은 `proxy`, `view`, `still` 전달본뿐입니다. `range`, `pilot`, `preview`, `neutral`, `timeline`, 전사, 노트를 받았다고 원본의 화면이나 소리를 더 쓸 수는 없습니다. 전사만 받은 구간의 소리를 넣으려면 그 구간의 `proxy`나 `view`를 소리와 함께 전달합니다.
- 화면과 소리는 따로 봅니다. `--silent`로 만든 전달본은 화면만, 소리만 있는 원본의 전달본은 소리만 열어 줍니다.
- 얼굴은 받은 그대로입니다. 가린 사본만 받았으면 주인공도 가린 채로 만들고 피부 보정을 쓸 수 없습니다. 주인공 얼굴을 보이려면 `--faces protagonist`로 만든 전달본이 그 구간을 덮어야 합니다. 전달한 뒤에 새로 정한 예외는 새 전달본을 받은 다음부터 적용됩니다.
- 같은 원본 시각의 화면을 여러 번 전달했다면 마지막에 전달한 유효 화면의 얼굴 예외와 원·네모 가림을 한 묶음으로 씁니다. 소리만 보낸 사본은 이 선택에 영향을 주지 않습니다. 현재 추가한 가림도 유지하고, 어느 사본에서도 들리지 않던 소리는 계속 지웁니다.
- 같은 원본 안에서도 얼굴이 드러난 시각에만 공개 허락을 요구합니다. 앞부분만 얼굴을 보여 주고 뒷부분은 가렸다면 앞 구간의 `protagonist` 허락과 뒤 구간의 `hidden` 허락을 함께 쓸 수 있습니다. 다른 컷에 완전히 가려진 층과 화면 전체를 검게 덮은 `mask` 구간은 얼굴 공개에서 뺍니다. `dissolve`는 양쪽 얼굴을 모두 고려합니다. 부분 마스크나 화면 가장자리에서 얼굴이 완전히 사라졌는지 불분명하면 공개 허락을 요구합니다.
- `range`의 수신자에게는 출력 프레임에 쓰인 원본 화면과 소리 구간의 허락을 요구합니다. 뒤의 가린 구간만 출력하면 앞의 얼굴 공개 허락은 필요 없습니다. 다만 앞에서 끝난 말의 자막이 남았다면 그 발화 구간도 포함합니다. 편집한 사람의 입력 권한과 철회 근거는 계속 전체 편집에 적용합니다.
- `--packet`을 빼도 담당 packet이 하나면 자동으로 적용합니다. v1.1 Run처럼 여럿이면 하나를 고르라고 멈춥니다. 감독을 지정했거나 packet을 한 번이라도 배정한 Run에서는 종류와 관계없이 담당자가 없는 편집 폴더를 쓸 수 없습니다. 비교 후보 역시 항상 배정이 필요합니다. 배정을 거뒀으면 새 packet에 필요한 자료를 다시 전달하세요.

드러나는 얼굴이 하나도 없는 Pilot과 미리보기는 얼굴 허락(`--faces protagonist`)이 없는 사람에게도 해제할 수 있습니다.

**직접 그린 그림이 보이는 결과물**은 명령의 출력에 `user_check`가 붙습니다. 그 그림을 만든 세션 밖(예: Audience)에 주려면 사용자가 `play`로 끝까지 본 뒤 자신의 터미널에서 `guard release`(Personal은 같은 `personal share`)를 실행하고, 그림 안에 개인정보, 허락받지 않은 인용, 확인하지 않은 대사와 지명이 없음을 확인합니다. 그림으로 그린 글자는 Workshop이 알아낼 수 없기 때문입니다. 확인은 번호와 해시가 같은 파일 하나에만 통하며 허락을 대신하지 않습니다.

**Protected에서 모델이나 세션이 바뀌면** 다음 순서로 합니다. 앞선 허락은 이어지지 않습니다.

1. 바뀐 역할의 작업을 멈춥니다.
2. `guard revoke`로 그 packet `K`와 이전 허락 `G`를 거둡니다. 전달본도 함께 격리되고, 그 세션이 만든 Pilot, `range`, 미리보기도 더 쓸 수 없습니다.
3. 새 세션의 격리를 확인하고 새 이름으로 `guard packet`을 정합니다.
4. 새 허락, 해제, 전달을 차례로 합니다.
5. 이어서 쓸 편집은 새 세션이 새 번호의 판으로 다시 만듭니다.

따라서 감독의 packet과 허락은 **Master를 만들고 확인할 때까지 거두지 않습니다.** 먼저 끝내야 할 까닭이 있으면 새 미리보기와 승인 2부터 다시 받는다고 사용자에게 알립니다.

노트와 이야기는 사용자가 자신의 터미널에서 글 전체를 읽고, 표시된 해시 앞부분을 입력해 등록합니다.

```bash
workshop note --run jeju --packet director1 --file work/film-flow/jeju/moments.md --release R0001
```

- `moments.md`, `story.md`, `notes.md`, `audience.md`만 받습니다. 글을 쓴 세션의 packet 폴더나 그 packet이 맡은 출력 폴더에 있어야 하며, Run 폴더에서는 `moments.md`만 받습니다. JSON과 다른 이름의 파일은 등록하지 않습니다.
- `--release`에는 그 packet이 실제로 받았고 지금도 유효한 해제만 적습니다. 다른 세션의 해제를 빌려 쓸 수 없습니다.
- 사적인 장소로 정한 이름이 들어 있으면 멈춥니다.
- 확인한 내용의 사본을 `private/notes/`에 보관하고 그 사본만 전달합니다. 고친 글은 다시 등록합니다.
- 근거가 된 해제를 거두면 노트의 해제와, 그 노트를 근거로 쓴 다른 노트의 해제도 함께 닫힙니다.

### 철회와 노출

> **재개 전용, 계약 1.1~1.3.**

```bash
workshop guard revoke --run jeju --id R0001 --reason "대상이 바뀜"
workshop guard exposure --run jeju --id X0001 --checked "세션 종료와 사본 격리를 확인"
workshop guard status --run jeju
```

`--id`에는 해제 `R`, 결과물 `P`, 허락 `G`, 받는 사람 지정 `K`, 편집에 쓴 그래픽 기록 `B`, 그림 확인 `U`를 씁니다. 그래픽 번호 `j07`은 `gfx revoke`로, 재료 `ID@버전`은 `catalog revoke`로 거둡니다. 철회는 승인과 캐시보다 앞서며 그 파일로 만든 결과까지 막습니다. Pilot, `range`, 미리보기, `timeline`에는 만드는 데 실제로 쓴 전달본의 해제와 packet이 함께 적힙니다. 그 가운데 하나라도 거두면 이 결과물과, 거기에서 나온 중립본과 Master의 해제까지 모두 막힙니다. 거둔 결과물과 내용이 같은 다른 결과물도 함께 막힙니다.

보류, 방향, 지명, 추적이 바뀌어 저절로 거둔 해제도 똑같이 **영구히 닫힙니다.** 결정을 되돌리거나 새로 허락해도 되살아나지 않으므로 새로 해제합니다. 전달하다 중단된 해제는 `ingest`, `list`, `pts`를 뺀 다음 명령이 시작하면서 닫고, 놓인 사본은 격리합니다. `guard status`도 이 정리를 마친 상태를 보여 줍니다. 전달본은 `private/quarantine/`으로 옮기고, 이미 전달한 파일은 해시, 구간, 역할, 모델, 전달 시각과 함께 노출 `X`로 기록합니다. 결과에 `withdrawn`이 있으면 사용자에게 바로 알립니다. **이미 보낸 자료의 회수는 보장할 수 없습니다.** 삭제나 외부 요청은 사용자가 지시할 때만 합니다.

같은 경로에 다른 내용의 파일을 놓아도 기존 전달이 유지되지 않습니다. 상태 조회, 파생물 사용과 Master 확정 시에 전달본의 해시가 달라졌으면 해당 자료를 쓸 수 없습니다. `guard status`에서 격리 결과를 확인하세요.

영향을 받은 가장 이른 단계로 돌아갑니다. Discover라면 보호본과 노트를 새로 만들고, Pilot이라면 같은 조건의 새 Pilot과 승인 1을, 본편이라면 새 revision과 승인 2를 받습니다.

## 방향, 시각, 지명

> 파일 형식은 함께 씁니다. 1.4에서는 회전을 컷에, 타이틀의 `text`를 편집에 바로 적으므로 `orientation.json`과 `places.json`이 없어도 됩니다. `--file` 없는 `place`는 쓸 수 없습니다. 아래의 재탐색, 전달본 회수, `guard` 절차는 **재개 전용**입니다.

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

`timeline.json`의 `items`는 컷별 배치입니다. 화면에 실제로 보인 컷은 `video`의 `layers`와 `overlays`에서, 소리는 `audio`에서 찾습니다. 여기의 영상 PTS는 속도를 반영해 원본 시간축에 옮긴 범위입니다. 합성에 든 영상 층에는 `shown_pts`도 있습니다. 그 구간에서 실제로 보인 첫 프레임과 마지막 프레임의 원본 PTS이며, 끝을 빼는 `pts`와 달리 둘 다 보인 프레임입니다.

실제로 보인 프레임은 `frames.jsonl`이 기준입니다. 출력 프레임마다 쓴 원본 PTS, 방향, 구도, 확대, 가린 사람 수를 한 줄씩 적습니다. `pixels`가 1보다 크면 원본보다 크게 늘린 화면입니다. 이 파일은 로컬에서만 봅니다.

## edit.json

> 아래 예시는 계약 1.3의 파일입니다. 새 작품은 차이를 함께 적은 [1.4 예시](#v14의-editjson)에서 시작합니다. 이 절의 명령에서는 `--packet`을 뺍니다. `guard` 절차와 `skin`은 **재개 전용**입니다.

컷은 원본 PTS와 `time_base`를 씁니다. `place_ms`, 자막, 지명, 오버레이, 보호 구간은 편집 타임라인의 절대 ms입니다. 모든 구간은 시작을 포함하고 끝을 뺍니다.

```json
{
  "contract": "1.3",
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
| `captions` | `text`, `in_ms`, `out_ms`, `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `position`(`bottom` 기본, `top`), `id`, `style_ref` |
| `titles` | `place_id`, `in_ms`, `out_ms`, `id`, `style_ref`. 왼쪽 위에 표시. 장소가 바뀔 때만 띄우며 A, B, A처럼 돌아오면 다시 쓸 수 있음 |
| `overlays` | 등록한 소재는 `source`, 직접 그린 그림은 `graphic` 가운데 하나. [보호와 오버레이](#보호와-오버레이), [그래픽](#그래픽) |
| 최상위 `graphics`, `composites` | 없어도 됨. [그래픽](#그래픽)과 [장면 합성](#장면-합성) |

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
workshop cue --run jeju --rev r01 --packet director2 --cut Q01-C01 --from-ms 124500 --to-ms 126000
```

자막마다 다음 조건을 지키지 않으면 멈춥니다.

- 말이 시작된 뒤 **첫 출력 프레임**에 나옵니다. 더 일찍도, 더 늦게도 나오지 않습니다.
- 말이 끝날 때까지 남아 있고, 끝난 뒤 0.2~0.5초 안에 내립니다. 같은 자리의 다음 자막이 0.2초 안에 나오거나 편집이 끝날 때만 더 일찍 내립니다.
- 같은 자리의 앞 자막과 겹치지 않고 두 줄을 넘지 않습니다.
- 지운 소리와 그 앞뒤 150ms에 걸친 말, `[확인 필요]`로 표시한 말을 담지 않습니다.

발화 구간은 들리는 소리 안에 있어야 합니다. `cue`가 `muted`를 `true`로 돌려주면 그 말은 자막으로 쓰지 않습니다. `cue`는 아직 받아들이지 않은 그래픽이 편집에 있어도 쓸 수 있습니다. 줄 나눔과 위치는 [remotion-captions](../.agents/skills/remotion-captions/SKILL.md)를 따릅니다. 글자 모양을 바꾸려면 [글자 스타일](#글자-스타일)을 씁니다.

### 보호와 오버레이

`protection`의 `mask`는 완성 화면 기준 비율이며 자막까지 합친 맨 위를 검은 면으로 덮습니다. 움직이지 않으므로 필요한 범위를 모두 덮게 적습니다. `mute`는 그 컷의 소리만 지웁니다. 원본의 모든 쓰임에서 지울 말은 `guard mute`로 정합니다. 편집 파일로 사람 보호를 풀거나 줄일 수는 없습니다.

보호 구간이 컷을 벗어나거나 `mask` 구간의 일부에서라도 그 컷이 보이지 않으면 멈춥니다. 보이는 구간으로 나누어 적습니다.

오버레이는 `assets/`에 둔 투명 PNG나 알파 MOV(ProRes 4444)를 원본처럼 등록한 뒤 씁니다. `overlays`에 `source`, `in_ms`, `out_ms`, `x`, `y`, `w`를 적습니다. `x`, `y`는 왼쪽 위, `w`는 화면 폭에 대한 비율입니다. MOV의 소리는 쓰지 않고 짧으면 마지막 프레임을 유지합니다. 오버레이 속 사람도 똑같이 가리므로 `guard scan`과 사용자 확인이 필요합니다. SVG는 배치 기준으로만 쓰고 렌더링하지 않습니다.

```bash
workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

### 피부와 색

> `skin`은 **재개 전용**입니다. 색은 모든 계약에 적용합니다.

`skin`은 사용자가 `guard exempt --skin`으로 허락한 사람과 구간에만 씁니다. 감독을 정하기 전의 Pilot에는 쓸 수 없습니다. 얼굴 피부만 약하게 고르고 눈, 눈썹, 입, 머리카락, 큰 윤곽은 제외합니다. 겹치거나 옆을 보거나 추적이 불확실하면 0.3초에 걸쳐 꺼집니다. 얼굴 윤곽과 세기는 미리보기를 만들 때 프레임마다 한 번 정해 동결하고, Master는 얼굴을 다시 찾지 않고 그 값을 그대로 씁니다.

색은 `none`에서 시작합니다. HLG와 PQ는 원본에서 SDR Rec.709로 한 번만 바꿉니다. 전역 색은 피부 보정과 따로 적용합니다.

처리 순서는 디코드와 색 변환, 사람 가림, 피부, 방향과 구도와 확대, 전역 색, 컷 합성(장면 합성 포함), 등록한 오버레이, 직접 그린 그림, 자막과 지명, 검은 `mask`입니다. 피부 보정과 장면 합성은 이미 가린 화면만 받으므로 가린 사람을 되살릴 수 없습니다. 조금이라도 비치는 픽셀은 보정하지 않고 투명도도 바꾸지 않습니다.

## 그래픽

> 정의, 소스 규칙, 크기, 작업 상태는 1.4에도 적용합니다. packet, 전달, 사용자 확인, packet이 바뀔 때의 재렌더는 **재개 전용**입니다. [그림, 재료, 메모](#그림-재료-메모)를 함께 봅니다.

장면에 필요할 때만 씁니다. 기존 컷과 기본 자막으로 충분하면 이 절을 건너뜁니다. 계약 1.2와 1.3에서는 `run.json`의 `director`에 적힌 세션이 자기 `director` packet으로 맡은 판에서만 쓸 수 있고, 비교 후보의 Pilot에서는 멈춥니다.

### 글자 스타일

자막과 지명의 모양만 바꿉니다. VM이 필요 없습니다. `graphics`에 `engine`이 `type`인 스타일을 적고 자막이나 지명에서 `style_ref`로 가리킵니다. `style_ref`를 빼면 기본 모양으로 돌아갑니다.

```json
{
  "graphics": [
    { "id": "quiet", "engine": "type", "preset": "aside", "font": "local-ko-01", "motion": "rise-small" }
  ],
  "captions": [
    { "id": "cap01", "text": "어, 불 켜졌다", "audio_cut_id": "Q01-C01", "speech_in_ms": 1200,
      "speech_out_ms": 2100, "in_ms": 1200, "out_ms": 2400, "style_ref": "quiet" }
  ]
}
```

관련 필드만 모은 예입니다. `graphics`는 편집의 최상위에, `captions`는 컷 안에 있습니다.

| 필드 | 값 |
|---|---|
| `preset` | `plain`(기본 자막 크기), `aside`(조금 작고 가벼움), `place`(지명, 넓은 자간). 꼭 적음 |
| `font` | `local-ko-01`(Apple SD Gothic Neo). 다른 글꼴로 바꿔 그리지 않음 |
| `motion` | `none`, `rise-small`, `soft`, 또는 `at_ms`와 `dx`, `dy`(±60), `opacity`(0.6~1), `scale`(0.9~1.1), `ease`를 담은 키 목록 |
| 바꿔 적는 값 | `font_size`(28~84), `outline`(1~6), `spacing`(-2~12), `margin_y`(60~240), `bold`, `color`(`"#FFFFFF"`), `align`(`left`, `center`, `right`) |

문구는 여기에 적지 않습니다. 대사는 `captions`, 지명은 확인한 `place_id`에서만 나오고 시각 규칙도 그대로입니다. 스타일을 쓸 수 없으면 문구를 빼지 않고 조립을 멈춥니다.

### 새 그림 그리기

감독은 맡은 편집 폴더에 정의, 소스, 요청을 씁니다. 여러 그림을 한 번에 요청해도 되며 번호마다 따로 답을 받습니다.

1. `gfx/lamp/index.tsx`에 소스를 씁니다. 전달받은 키트 예시나 템플릿을 복사해 고치거나 빈 파일에서 시작합니다. 받을 수 있는 소스의 범위는 [렌더 VM](renderer/README.ko.md#받는-소스)에 있습니다.
2. `edit.json`의 `graphics`에 `job_id` 없이 정의를 적습니다.
3. `requests/q07.json`을 적습니다. `rev`에는 폴더 이름을 적으므로 Pilot A이면 `"A"`입니다.

```json
{ "request_id": "q07", "action": "gfx", "rev": "r01", "graphic": "lamp" }
```

4. 사용자가 묶음을 만들고 VM에서 그린 뒤 결과를 보고 받아들입니다. 이 예시에서는 `gfx export`가 작업 번호 `j07`을 발급했다고 가정합니다. 감독이 쓴 `q07`과 별개이므로 실제 발급된 번호를 사용하세요.

```bash
workshop gfx export --run jeju --rev r01 --packet director2 --request q07
# private/graphics/j07/bundle 을 VM으로 옮겨 그리고,
# output.mov 와 receipt.json 을 private/graphics/j07/return 에 둔다
workshop gfx accept --run jeju --packet director2 --id j07
workshop gfx status --run jeju --id j07
```

5. 감독은 받은 번호를 정의의 `job_id`에 채우고 `overlays`에 놓은 뒤 `range`로 봅니다.

```json
{
  "graphics": [
    { "id": "lamp", "engine": "remotion", "entry": "gfx/lamp/index.tsx", "size": [360, 180],
      "frames": 75, "seed": 7, "props": { "blinks": [18, 40] },
      "materials": ["kit-templates-lamp@0123456789ab"], "job_id": "j07" }
  ],
  "overlays": [{ "graphic": "lamp", "in_ms": 1000, "out_ms": 3500, "x": 0.06, "y": 0.12, "w": 0.1875 }]
}
```

`overlays`는 컷 안에 있습니다. `materials`의 버전은 예시이며 전달받은 `ref`를 그대로 적습니다.

| 항목 | 규칙 |
|---|---|
| `engine`, `entry` | `remotion`은 `.tsx`, `hyperframes`는 `.html`. `gfx/그래픽ID/` 바로 아래의 파일 하나 |
| `size`, `frames` | 16부터 1920x1080까지의 짝수, 1~900프레임(30fps) |
| `materials` | 상세까지 전달받은 재료의 `ID@버전` 8개까지. 받지 않은 재료를 적으면 멈춤 |
| 시각 | 양 끝을 올림해 프레임으로 바꿈. 1000~3500ms는 30~105프레임이므로 `frames`가 75여야 함. 한 프레임짜리 그림만 놓은 길이만큼 유지 |
| 자리 | `x`, `y`는 왼쪽 위, `w`는 화면 폭에 대한 비율. 그 컷이 보이는 구간 안에만 놓음 |

- 이 기기에서는 감독의 코드를 실행하지 않습니다. 돌아온 영상은 크기, 프레임 수, 투명도, 무음 여부가 맞을 때만 다시 인코딩해 받고, 사용자가 검은 바탕과 흰 바탕에서 끝까지 본 뒤 확인합니다.
- 정의(`job_id`와 `note` 제외), 소스, 판, packet 가운데 하나라도 바뀌면 그 번호를 쓸 수 없습니다. 새 `q` 번호로 요청합니다. 같은 입력으로 같은 요청을 다시 부르면 지금 상태만 알려 줍니다.
- 새 revision에서도 새 요청이 필요합니다. 같은 packet의 같은 그림이면 앞서 확인한 결과를 이어 쓰므로 VM을 다시 거치지 않습니다. packet이 바뀌었으면 VM에서 다시 그립니다.
- `gfx accept`는 `gfx import`로도 부를 수 있습니다.

| `state` | 뜻 |
|---|---|
| `ready` | 받아들임. 편집에 쓸 수 있음. 승인이나 전달 허락은 아님 |
| `held` | 아직 그리지 않았거나(`render`) 근거가 된 자료나 재료를 더 쓸 수 없음(`rights`) |
| `failed` | 거둔 그림이거나 그것과 같은 그림(`revoked`). 1.4에서는 막힌 재료(`materials`)와 그리는 동안 바뀐 입력(`expired`)도 해당하며 새로 요청함 |
| `unknown` | 보관한 기록과 파일이 맞지 않음(`record`). 다시 발행하지 말고 확인 |

그림의 근거에는 감독 세션이 그때까지 받은 전달과 재료가 모두 들어갑니다. 감독이 원본과 무관하다고 적어도 빼지 않으므로, 관계없는 구간을 거둬도 그림을 다시 만들어야 할 수 있습니다. `gfx revoke --run jeju --id j07 --reason 이유`로 거두면 같은 그림과 그것이 든 전달본, 판, Master까지 막힙니다.

## 장면 합성

> 1.4에도 적용합니다. 같은 순간을 보여 주는 `split`에는 `clock.json`이나 같은 원본의 두 컷이 필요합니다. `guard box`와 얼굴 허락은 **재개 전용**입니다.

최상위 `composites`에 적습니다. 별도 명령은 없고 `range`, `pilot`, `preview`, `master`가 함께 처리합니다. 좌표 상자는 1920x1080 기준의 정수 `[x, y, 폭, 높이]`이고, 시각은 편집 ms입니다. 모든 항목에 `id`, `kind`, `in_ms`, `out_ms`를 적습니다.

```json
{
  "composites": [
    { "id": "c1", "kind": "behind_person", "clip": "Q01-C01", "title_id": "t01",
      "in_ms": 1000, "out_ms": 3500, "space": "screen", "box": [100, 120, 560, 120] },
    { "id": "c2", "kind": "split", "clips": ["Q02-C01", "Q02-C02"], "in_ms": 5000, "out_ms": 7000,
      "boxes": [[0, 0, 960, 1080], [960, 0, 960, 1080]], "audio_cut_id": "Q02-C01" }
  ]
}
```

`t01`은 같은 시각에 놓은 `titles` 항목의 `id`입니다. `caption_id`에는 같은 방법으로 자막의 `id`를 적습니다. 합성에 쓴 지명과 자막은 원래 자리에 다시 그리지 않습니다.

| `kind` | 더 적는 필드 | 지켜야 할 것 |
|---|---|---|
| `behind_person` | `clip`, `space`, `box`, 그리고 `title_id`, `caption_id`, `graphic` 가운데 하나 | `space`는 완성 화면에 고정하는 `screen`이나 컷의 그림을 따라가는 `picture`. `picture`의 `box`는 방향과 구도를 잡은 뒤 확대하기 전 화면에서 재며, 구간 안에서 원본의 방향이나 기울기가 바뀌면 멈춤. 한 번에 30초까지 |
| `follow` | `clip`, `target`, `box`, 위 셋 가운데 하나, 선택 `ease_ms`(0~1000) | `target`은 첫 화면에서 대상을 담은 0~1 비율의 상자. 첫 간격을 지키며 따라감. 30초까지 |
| `moving_frame` | `clip`, `keys`(`at_ms`, `box`, `ease`), 선택 `border`(`width` 1~40, `color`) | 첫 `at_ms`는 0, 상자는 16:9. 상자 밖은 검은 바탕 |
| `split` | `clips` 두 개, 겹치지 않는 `boxes` 두 개, `audio_cut_id`, 선택 `simultaneous` | 기준 소리 하나만 이어지고 다른 칸은 화면만. 넘치는 쪽은 가운데를 남겨 자름 |
| `matte_transition` | `clips`(앞, 뒤), `graphic` | 이미 있는 `dissolve`의 겹침과 구간이 정확히 같아야 함. 그림은 16:9이고 불투명한 곳부터 다음 컷이 나옴 |

- 컷은 합성 구간 전체를 덮어야 하고, 적은 컷 말고 다른 컷이나 dissolve가 보이면 멈춥니다. 짧은 컷을 늘리거나 대사와 소리의 시각을 바꾸지 않습니다.
- `split`은 기본으로 두 칸이 같은 순간이라고 봅니다. `clock.json`의 오차까지 더해 100ms 안에서 맞아야 하며 사진에는 쓸 수 없습니다. 같은 순간이 아니면 `"simultaneous": false`로 적고, 같은 때처럼 보이게 꾸미지 않습니다.
- `split`, `moving_frame`, `matte_transition`은 같은 구간에 다른 합성과 함께 쓰지 않습니다. `behind_person`과 `follow`는 종류마다 하나씩 겹칠 수 있습니다.
- 지명이나 자막을 쓰면 그 항목의 시각과 합성의 시각이 같아야 합니다. 글자가 상자보다 크거나 배치가 화면 밖으로 나가면 멈춥니다.
- `graphic`은 위에서 받아들인 그림이며 길이가 구간과 같아야 합니다. `behind_person`과 `follow`에만 정지 그림을 쓸 수 있습니다.
- `moving_frame`과 `split`은 일부만 덮는 `mask`가 있는 구간에 쓸 수 없습니다. 화면을 옮기면 검은 면이 대상을 놓치기 때문입니다. 사용자가 `guard box`로 원본에 가림을 정하거나, 선택 효과이면 합성을 뺍니다.
- 사람의 윤곽이나 대상을 놓치면 짐작해 채우지 않고 시각을 알리며 멈춥니다. 윤곽은 가림을 대신하지 않습니다.
- 선택 효과이면 감독이 구간을 줄이거나 고정 배치로 바꾸거나 뺍니다. **Brief의 필수 효과는 임의로 빼거나 바꾸지 않습니다.** 그 구간의 작업을 멈추고 구간과 이유를 알린 뒤 사용자의 결정을 기다립니다.

두 컷이 함께 보이면 양쪽 모두의 화면과 얼굴 허락이 필요합니다. 윤곽과 추적 결과는 `private/`에만 두고 세션에 돌려주지 않습니다. `timeline.json`에는 합성의 `id`, 종류, 프레임, 쓴 그림의 번호와 층의 `shown_pts`만 적습니다.

## 재료 목록

> 1.4에서는 `--packet`을 뺍니다. `browse`, `find`, `give`가 항목을 바로 돌려주며, 전달하는 것이 없으므로 `withdraw`는 쓸 수 없습니다. 아래의 전달 규칙은 **재개 전용**입니다.

`catalog`는 이 기기의 재료(M01~M07), 제작 키트, 보관한 템플릿, 스킬 지침, 참고 카드를 찾아 사용자가 고른 것만 감독의 packet에 놓습니다. `--run`은 `catalog` 바로 뒤에 적습니다.

```bash
workshop catalog --run jeju browse --word place --word quiet
workshop catalog --run jeju browse --word 침묵 --cards
workshop catalog --run jeju give --packet director2 --item ID@VERSION --detail
workshop catalog --run jeju find --packet director2 --word quiet
```

| 명령 | 하는 일 |
|---|---|
| `browse` | 사용자. 목록과 상태. `--kind`(`material`, `kit`, `kept`, `skill`, `card`), `--engine`, `--detail`. 카드는 `--word`가 있어야 찾으며 세 장까지 |
| `give` | 사용자. 고른 항목만 전달. `--detail`을 붙여야 고칠 소스가 가고, 그래야 `materials`에 적을 수 있음 |
| `find` | 이미 전달한 항목 안에서만 찾음. 새로 전달하지 않음 |
| `withdraw` | 전달 하나를 거둠. `--delivery C0001 --reason 이유` |
| `draft`, `keep` | 사용자. 승인 2를 받은 판의 그림을 템플릿으로 보관 |
| `retire`, `revoke` | 사용자. `ID@버전` 하나의 새 사용만 막거나, 이미 만든 판과 Master까지 막음. 이 기기의 모든 Run에 적용되고 되돌릴 수 없으므로, 범위를 읽고 `ID@버전`을 그대로 입력해야 확정됨 |

비교 후보, Audience, 감독이 아닌 packet에는 전달하지 않습니다. 이 기기에 개인 재료나 카드가 없으면 `absent`로 알리며, 키트와 새로 그리기는 그대로 쓸 수 있습니다. 전달은 원본을 쓸 수 있는 범위를 늘리지 않습니다.

키트 예시는 `workshop/kit/templates/`에 있습니다. Remotion용은 `type`, `frame`, `vertical`, `mark`, `time`, `place`, `lamp`, `route`, `split`, `matte`이고, HyperFrames용은 `ripple`입니다. 크기, 길이, 고칠 값, 쓰지 않을 때는 [templates.json](kit/templates.json)에 있습니다.

### 다음 작품에 보관하기

그림은 기본적으로 그 작품에서만 씁니다. 다시 쓰려면 승인 2 뒤에 사용자가 `catalog draft`로 초안을 꺼내 작품의 말과 수치를 빼고, `catalog keep`으로 버전과 사용 범위를 정해 따로 승인합니다. 원본, 대사, 지명, 추적은 보관하지 않으며 다음 작품에서도 새로 전달하고 새로 그립니다. 단계와 멈추는 조건은 [편집 재료](../docs/materials.ko.md#다음-작품을-위해-보관하기)에 있습니다.

## Pilot과 가린 비교

> **재개 전용, 계약 1.1~1.3.** 새 작품은 [Pilot부터 Master까지](#pilot부터-master까지)를 따릅니다.

Protected에서 감독을 이미 정했다면 [권한 예시](#허락-해제-전달)처럼 `pilot/A`만 배정하고 필요한 자료를 전달합니다. `workshop pilot --run jeju --candidate A --packet director1`으로 Pilot 하나를 만들어 승인 1을 받은 뒤, 같은 세션에 [본편 권한](#승인-1-뒤에-본편-권한을-새로-줍니다)을 새로 줍니다. 아래 비교 예시와는 별개의 진행 방식입니다.

비교한다면 같은 사건을 다룬 두 후보를 60~90초로 만들고, 촬영분이 짧으면 둘 다 똑같이 줄입니다. 감독이 정해지기 전에는 `run.json`의 `director`를 비워 둡니다. 이때는 그래픽, 글자 스타일, 장면 합성, 피부 보정, 재료 목록을 쓰지 않고 두 후보가 같은 기본 기능으로 만듭니다.

후보에게는 중립 Brief, 공통 사건의 해제본, 공통 `directing.md`, 필요한 명령 설명, 자기 출력 폴더만 줍니다. 두 후보의 해제본은 같은 원본, 구간, 가림, 방향이어야 합니다. 한쪽에 줄 수 없으면 둘 다 멈춥니다.

후보의 `edit.json`은 믿을 수 없는 입력입니다. Coordinator는 고치지 않은 파일을 `pilot/A/`, `pilot/B/`에 넣고, `sources`, 화면과 소리, 사진, 단어, 지명, 오버레이가 packet 범위 안인지 직접 읽습니다. 감독이 정해지기 전에는 그 폴더를 맡은 packet이 있어야 `pilot`, `range`, `cue`가 시작합니다. Workshop은 [받은 만큼만](#받은-만큼만-편집에-쓸-수-있습니다) 규칙으로 구간, 얼굴, 소리를 확인하고, 벗어나면 멈추며 접근을 넓히지 않습니다. 감독이 정해진 뒤에도 똑같이 확인합니다.

두 후보에게 가린 사본만 주었다면 두 Pilot 모두 주인공까지 가려진 채로 나옵니다. 그대로 비교하고 해제할 수 있습니다. 후보는 자기 `preview.mp4`를 폴더에서 열 수 없으므로, 스스로 볼 Pilot과 `range`도 `--kind pilot`, `--kind range` 허락으로 해제해 전달합니다.

아래는 Protected의 비교 절차입니다. Personal은 [slot 연결과 전달](#personal)을 사용합니다. 두 packet을 만든 뒤 `range`를 요청하기 전에 [허락과 해제, 전달](#허락-해제-전달)을 각각 마치세요. 예시의 번호는 실제로 받은 값으로 바꿉니다.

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

Audience에게는 첫 번째 안전한 전체 `preview.mp4`의 해제본과 짧은 대상 관객 설명만 줍니다. 해제본은 사용자가 보는 파일과 해시가 같습니다. Personal에서 후보와 Audience는 별도 세션을 쓰지만 강제 격리된 블라인드로 보고하지 않습니다. Audience에게 허락한 얼굴이나 소리 범위가 그 파일보다 좁으면 다른 판으로 대신하지 않고 Review를 보류합니다.

## 승인과 출력

> **재개 전용, 계약 1.1~1.3.** 1.4에서는 `task`와 `master`가 승인과 실행 기록을 적으므로 손으로 더하지 않습니다. 이 절 끝의 출력 형식은 같습니다.

본편은 일부를 `range`로 살핀 뒤 전체 `preview`를 만듭니다.

```bash
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000
workshop range --run jeju --rev r01 --packet director2 --from-ms 0 --to-ms 8000 --full
workshop preview --run jeju --rev r01 --packet director2
```

`range`에는 `--rev`나 `--candidate` 가운데 하나와 편집 ms로 적은 `--from-ms`, `--to-ms`가 모두 필요합니다. 위의 10.5초짜리 편집 예시에서 처음 8초를 보는 명령입니다. 끝이 편집보다 길면 편집 끝까지만 만듭니다. 시작점이 편집 범위를 벗어나거나 남는 프레임이 없으면 `편집 안에 있는 구간이 아닙니다.`라고 알립니다. 편집 안에서 구간을 다시 고르세요. `--full`은 1080p 크기로 만들고, `--play`는 사용자의 터미널에서 바로 재생합니다. `preview`에는 `--rev`가 필요하며 늘 전체를 만듭니다. 둘 다 결과물 번호를 돌려줄 뿐이므로 모델에게 보이려면 해제와 전달을 거칩니다.

`preview`와 `pilot`은 만들 때의 편집과 판단을 함께 동결합니다. 한 판은 `private/renders/revisions/r01/`이나 `private/renders/pilot/A/`에 폴더째 한 번에 놓입니다. 편집 폴더에 같은 이름의 결과 파일이 있으면 시작하지 않습니다. 다시 만들려면 다음 번호를 씁니다.

| 파일 | 내용 |
|---|---|
| `preview.mp4` | 1280x720 미리보기 |
| `edit.snapshot.json` | 렌더링한 편집 그대로 |
| `timeline.json` | 컷 배치, 보이는 층, 소리의 위치 |
| `frames.jsonl` | 출력 프레임마다 실제로 쓴 원본 프레임과 구도. 로컬 전용 |
| `frozen/` | 추적, 방향, 시각, 지명, 보호 결정, 피부 보정 자리, 만든 packet이 받은 범위(`limits.json`)의 사본. 그래픽의 소스와 결과(`graphics/`), 합성 자료(`scene/`), 글꼴(`fonts/`), 배치와 스타일(`graphics.json`)도 포함. Personal은 판단에 쓴 목록 승인 번호와 원본 구간만 포함. 촬영 좌표와 수신자 정보는 제외. 로컬 전용 |
| `binding.json` | 위 파일의 해시, 원본 버전, 보호 상태, 근거가 된 해제와 packet, 화면에 쓴 지명, 출력 조건, 도구의 버전과 실행 파일 해시 |

모두 `private/`에 있으므로 모델 세션은 어느 파일도 직접 열지 않습니다. `preview.mp4`와 `timeline.json`만 결과물로 등록되어 해제하고 전달할 수 있습니다. 사용자가 로컬 `preview` 명령의 JSON에서 `rev`, `product`, `binding_sha256`, `preview_sha256`을 확인합니다. 시청한 결과물 번호를 대조한 뒤 승인할 때 판 번호와 두 해시를 그대로 Coordinator에게 알려 줍니다. 비공개 파일과 전체 로그는 전달하지 않습니다. 시청한 판과 해시가 일치하는지 불분명하거나 권한상 전달할 수 없으면 승인을 보류합니다. Coordinator가 `private/`를 직접 열어 찾지 않습니다.

사용자는 `workshop play --run jeju --product P…`로 전체를 보고 듣습니다. 승인한 뒤 Coordinator가 `preview`의 출력값을 승인 2에 옮기고, 출력 직전에 실행 기록을 적습니다.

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

### 승인마다 남길 기록

선택한 Film Flow의 `references/handoff.md`에 따라 `run.json`에 사용자의 승인 문장과 시각을 그대로 남깁니다. 아래는 승인마다 필요한 정보입니다. 위 예시에서 Workshop의 두 해시를 쓰는 것은 승인 2입니다.

| 승인 | 무엇을 기록하나요? |
| --- | --- |
| 1 | 고른 Pilot, 방향, 선정한 감독. 선택 전에는 중립 이름만 사용 |
| 2 | 판 번호, 동결 기록과 시사본의 해시, 합의한 출력 조건 |
| 3 | Run, 판, 시도 번호, `master.mp4`까지 적은 경로, 사용자가 그 파일 전체를 보고 들었다는 확인 |

출력을 시작하기 전에 `running`으로 적고 끝나면 같은 항목을 `succeeded`나 `failed`로 바꿉니다. 실패했다면 이유를 적습니다. `unknown`이면 멈추고 실제 결과부터 확인합니다. 이전 승인과 시도 기록은 모두 보존합니다.

- `path`는 파일이 아니라 attempt 폴더이며 끝에 `/`를 붙이지 않습니다. `running` 상태는 Run 전체에서 하나만 둡니다.
- `master`는 시작할 때와 결과를 확정하기 직전에 원본, 편집, 동결본, 프레임 표, 도구, 승인 2, 실행 기록, 현재의 철회와 보류, 미리보기의 근거가 된 전달과 packet을 새로 읽습니다. 하나라도 다르면 확정하지 않습니다.
- 그래픽 코드를 다시 실행하거나 사람 윤곽과 대상을 다시 찾지 않습니다. 다만 그래픽의 근거, 재료와 키트의 철회, 감독의 세션, 모드별 허용 기록은 지금 상태로 다시 확인합니다.
- 출력은 `private/renders/`의 동결본으로 만듭니다. `revisions/r01/edit.json`은 승인 뒤에 바뀌지 않았는지 볼 때만 읽습니다.
- 렌더 도중 근거를 철회하면 이미 시작한 인코딩은 끝까지 진행할 수 있으나 해당 Master를 발행하지 않습니다. 확정과 등록은 같은 잠금 안에서 처리합니다. 확정 이후의 철회는 이미 만든 파일의 전달과 재사용을 막습니다. 실패한 attempt 폴더는 다시 쓰지 않습니다.
- 동결한 뒤 보호가 더 엄격해졌거나, 쓰인 구간의 사람 자취나 방향이 달라졌거나, 화면에 쓴 지명이 바뀌었으면 새 revision과 승인 2가 필요합니다.
- `cache/filmvision/`을 비우거나 다시 빌드하면 실행 파일의 해시가 달라질 수 있습니다. 승인 2와 Master 사이에는 비우지 않습니다.
- **승인 3은 사용자가 바로 그 `master.mp4`를 처음부터 끝까지 보고 들었다고 확인한 뒤에만 적습니다.** 미리보기, 다른 attempt, 일부만 본 시청은 대신하지 못합니다.
- `master`는 `run.json`을 고치지 않습니다. Coordinator가 끝난 상태와 실패 이유를 적습니다. 같은 조건의 재시도는 원인을 고치고 이전 작성자가 멈춘 뒤 새 번호로 한 번만 합니다. 추가 재시도는 사용자에게 묻습니다.

출력은 1920x1080, 30fps, H.264 8비트 SDR Rec.709, AAC 48kHz입니다. 원본의 메타데이터와 챕터는 복사하지 않습니다.

## 멈췄을 때

오류는 `중단:`으로 시작하고 종료 코드 1을 돌려줍니다. 명령이나 옵션을 잘못 적었으면 2입니다. 이때도 잘못된 옵션의 이름만 알리고 입력한 값은 되풀이하지 않습니다. 원본 경로, 파일 이름, 좌표, 가린 말은 출력하지 않습니다.

새 작품은 [v1.4에서 멈췄을 때](#v14에서-멈췄을-때)부터 봅니다. 아래에서 `guard`, `personal`, packet, 해제, 실작 허용 기록, 사용자 터미널을 말하는 조치는 **재개 전용**입니다.

표의 수동 packet 지정과 해제 명령은 Protected용입니다. Personal에서는 [새 slot 승인, 연결, 전달](#personal) 절차를 따릅니다. 아래에서 효과를 빼거나 바꾸라는 말은 선택 효과에만 해당합니다. Brief의 필수 효과이면 그 구간을 멈추고 사용자의 결정을 받습니다.

| 메시지에 있는 말 | 뜻과 다음 할 일 |
|---|---|
| 제작 모드가 없거나 다릅니다, 이미 시작했거나 기존 기록이 있습니다 | 작업을 중단하고 원래 Run, 모드와 owner를 확인합니다. 기존 파일을 교체하거나 다시 시작하지 않습니다 |
| 열린 턴이 없습니다, Coordinator 설정이 다릅니다 | [세션 확인](#세션-확인)을 따릅니다. 실제 채팅과 모델을 확인하기 전에는 Run을 만들지 않습니다 |
| 이미 쓴 슬롯입니다, 허락되지 않았거나 철회한 슬롯입니다 | `guard status`로 현재 허락을 확인합니다. 새 범위는 [Personal](#personal)의 새 slot으로 승인받습니다 |
| 확인 중 원본, 목록 또는 분석이 변경됐습니다 | 변경된 목록을 다시 확인하기 전에는 전달하지 않습니다 |
| 출력 폴더 하나만 적습니다, 이미 맡고 있는 출력 폴더, director 역할로만 맡깁니다 | [`--output`의 제한](#허락-해제-전달)에 걸렸습니다. 폴더 하나로 좁히거나 이미 맡은 packet을 이어 씁니다. 거절을 피하려고 `run.json`의 `director`를 바꾸지 않습니다 |
| 계약 값이 없거나 다릅니다, 계약 표시가 run.json과 다릅니다, 기록이 섞인 Run | `run.json`이 시작한 계약과 다릅니다. 기존 Run이나 `contract.json`을 고쳐 맞추지 말고 owner가 확인합니다 |
| 실작 허용 기록이 없습니다, allowed가 아닙니다, 이 역할, 모델, 세션이 없습니다 | 사용자가 실제 격리를 확인하고 [실작 허용 기록](../docs/workspace.ko.md#실작-허용-기록)을 적습니다. 확인하지 못하면 시작하지 않습니다 |
| owner에, owner와 다릅니다, 이 Run을 시작한 세션과 다릅니다, coordinator를 정확히 한 줄 | `run.json`의 `owner`, 실작 허용 기록의 `coordinator`, 처음 봉인한 세션이 모두 같아야 합니다. 값을 고쳐 맞추지 말고 사용자가 원래 세션을 확인합니다. 철회와 상태 확인은 계속할 수 있습니다 |
| 사용자가 정한 감독의 세션만 쓸 수 있습니다 | `run.json`의 `director`와 이 판을 맡은 `director` packet의 세션이 같아야 합니다. 비교 후보면 그래픽을 뺍니다 |
| job_id가 없습니다, 아직 들여오지 않은 그래픽입니다 | 요청을 보내고 `gfx accept`까지 마친 뒤 번호를 적습니다 |
| 이미 쓴 요청 번호입니다, 소스가 바뀌었습니다, 정의가 바뀌었습니다 | 고친 내용을 새 `q` 번호로 요청합니다 |
| 거둔 그래픽과 같은 그림입니다 | 이름만 바꿔 다시 넣지 않습니다. 소스나 값을 고치거나 뺍니다 |
| 쓸 수 없는 재료 참조, 더 쓸 수 없는 제작 키트 | 상세까지 전달받았는지, 철회나 퇴역하지 않았는지 확인합니다. 다른 재료를 받거나 새로 그립니다 |
| receipt.json이 이 묶음의 결과가 아닙니다, 약속한 형식이 아니어서 | 다른 job의 결과이거나 옮기다 바뀌었습니다. 같은 묶음을 VM에서 다시 그립니다 |
| 두 칸의 공통 시각을 확인할 수 없습니다 | `clock.json`에서 맞추거나, 같은 순간이 아니면 `simultaneous`를 `false`로 적습니다 |
| 윤곽을 놓쳤습니다, 대상을 놓쳤습니다, 배치가 화면 밖으로 나갑니다 | 구간을 줄이거나 고정 배치로 바꾸거나 그 효과를 뺍니다 |
| 직접 그린 그림이 보이는 결과물입니다 | 사용자가 `play`로 본 뒤 자신의 터미널에서 `guard release` 또는 Personal의 동일한 `personal share`를 실행합니다 |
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
| 동결한 값과 다른 것이 있습니다, 동결한 글꼴, 동결한 장면 합성이 | 편집, 원본, 글꼴, macOS, ffmpeg, FilmVision 중 하나가 바뀌었습니다. 새 revision과 승인 2로 돌아갑니다 |
| 원본 내용이 등록한 버전과 다릅니다 | 같은 파일을 복구하거나 새 버전으로 등록합니다 |
| FilmVision을 빌드하지 못했습니다 | Swift 도구와 macOS 버전을 확인합니다. 보호 없이 진행하지 않습니다 |
| 실행 실패 | 도구가 멈췄습니다. 적힌 이유를 해결하고 한 번만 다시 시도합니다 |
| 사용자가 자신의 터미널에서 | 모델 세션이 할 수 없는 일입니다. 사용자에게 넘깁니다 |

경고 없이 끝났더라도 화면과 소리의 품질은 사람이 보고 판단합니다.

## 앞선 계약의 Run 이어 가기

시작한 Film Flow 버전과 owner로만 이어 갑니다. `run.json`의 버전을 고쳐 새 기능을 열지 않습니다. 새 기능이 필요하면 [v1.4.1으로 새 Run](#작품-시작하기)을 만들고, 같은 작품을 다시 만들 때는 `--restart`를 씁니다. 앞선 계약으로는 새 Run을 만들 수 없습니다. 계약 1.0~1.2에는 `mode`와 Personal 기록을 넣지 않습니다.

### v1.3.0 Run 이어 가기

스킬 `1.3.0`, workflow `v7`, 계약 `1.3`, 엔진 `5`와 기록된 `mode`를 유지합니다. `edit.json`의 `contract`는 `"1.3"`입니다. 허락, 승인, 출력은 **재개 전용**이라고 적은 절을 따릅니다.

### v1.2.0 Run 이어 가기

스킬 `1.2.0`, workflow `v7`, 계약 `1.2`, 엔진 `5`를 유지합니다. 기존 격리, 사용자 경계 기록과 packet 절차를 따릅니다. `boundary.json`의 `workshop_contract`와 `edit.json`의 `contract` 모두 `"1.2"`입니다.

### v1.1.0 Run 이어 가기

`skill_version` `1.1.0`, `workflow` `v7`, `workshop_contract` `1.1`, `engine` `4`인 Run입니다. 보호, 해제, 승인, 출력은 이 문서와 같고 다음만 다릅니다.

- `edit.json`의 `contract`는 `"1.1"`입니다.
- `gfx`, `catalog`, `graphics`, `composites`, `overlays`의 `graphic`, 자막과 지명의 `id`와 `style_ref`는 거절합니다. 등록한 투명 PNG와 MOV는 그대로 씁니다.
- `boundary.json`과 `contract.json`을 만들지 않습니다. 이 파일이 있으면 계약이 섞인 것으로 보고 멈춥니다. 역할별 격리는 똑같이 필요합니다.

### v1.0.0 Run 이어 가기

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
- Workshop은 직접 업로드하거나 게시하지 않습니다.
- 1.4에서는 사용자의 제작 요청이 지정한 촬영분과 [배정 표](#작업-배정과-기록)의 역할에 적용되며 기록한 `limits`를 넘지 않습니다. 추가 비용과 공개는 따로 결정받습니다.
- 계약 1.1~1.3에서 로컬 작업 허락은 전송 허락이 아닙니다. 모델에 자료를 보내는 일은 자료와 모델마다 따로 허락받고, 승인된 로컬 packet에만 사본을 놓습니다.

## 한계

- Vision은 반사, 뒷모습, 먼 얼굴, 군중을 놓칠 수 있습니다. 추적은 누락이 없다고 보장하지 않습니다. 1.4에서는 요청한 가림을 최종 구도에서 직접 확인합니다. 계약 1.1~1.3에서는 사용자가 확인하기 전까지 모두 보류합니다.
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
- 이 버전의 CLI, VM 렌더, 장면 합성을 실제 작품에서 확인하지 못했습니다. 처리 시간, 추적 성능, Core Image가 그린 화면의 위아래 방향은 확인하지 못했습니다. 첫 원본에서 `guard review --veiled`로 원의 위치부터 봅니다. 사람 윤곽과 대상 추적을 더한 FilmVision은 실제 기기에서 Swift 릴리스 빌드까지만 성공했습니다. 실행하지 않았으므로 동작과 품질은 확인하지 못했습니다.
- 투명 경계의 색, 한글 글꼴, 머리카락과 손의 윤곽, 군중 속 추적은 실제 화면으로 확인하지 못했습니다. 구간본에서 사람이 봅니다.
- 그림의 코드 검사는 잘못된 요청을 일찍 돌려보낼 뿐입니다. 격리는 VM이 맡고, 그림에 숨긴 글자나 닮은꼴은 사용자가 봐야 압니다. 영수증도 서명이 아닙니다.
- 9:16 별도 납품, 화면 안정화, 외부 LUT, 목표 LUFS 정규화, 사물 뒤 가림, 배경 복원은 지원하지 않습니다.
