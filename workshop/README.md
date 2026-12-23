# Workshop

[문서 목록](../docs/README.md) · [Film Me](../README.md)

## 개요

Workshop은 원본 등록, 프록시 생성, 전사, 미리보기, Master 출력을 맡는 Film Me의 로컬 제작 엔진입니다. 감독이 `edit.json`에 장면의 순서와 길이를 기록하면 Workshop이 이를 영상으로 만듭니다.

![원본과 편집 데이터에서 미리보기와 Master를 만드는 엔진 구조](../docs/figures/engine.svg)

[도식 원본](../docs/figures/engine.html)

미리보기와 Master는 모두 원본에서 생성합니다. 프록시는 관찰을 돕는 파일로 씁니다. STT 전사는 대화를 검색하는 데 활용하며, 실제 말과 감정은 원본의 영상과 소리로 확인합니다.

![원본 시각과 완성본 시각을 연결하는 타임라인](../docs/figures/timeline.svg)

[도식 원본](../docs/figures/timeline.html)

편집 시각은 `timeline.json`으로 추적합니다. 항구에서 질문한 친구가 화면 밖으로 걸어 나가는 장면을 고치고 싶다면, 미리보기의 시각을 기준으로 해당 원본 구간을 찾을 수 있습니다.

원본은 읽기만 하며 출력 파일은 덮어쓰지 않습니다. 전체 제작 순서는 [제작 흐름](../docs/workflow.md)에서, 폴더별 역할은 [작업공간](../docs/workspace.md)에서 확인합니다.

승인, 작업 배정, 재시도, 작성자 지정은 Film Flow가 맡습니다. `master`는 Coordinator만 실행합니다.

## 준비

- macOS, Python 3.12.x. 모든 명령은 프로젝트 루트에서 `.venv/bin/python`으로 실행합니다.
- `ffmpeg-full`(libass, zimg, libx264 포함)
- 전사할 때만 `mlx_whisper`와 미리 받아 둔 `mlx-community/whisper-large-v3-mlx`

Workshop은 아무것도 내려받지 않습니다. 전사 모델은 하나로 고정되어 있고, 없으면 멈춥니다.

```text
input/                                  원본. 읽기만 합니다
cache/RUN_ID/                           프록시, 보기, 전사, 화면과 소리 조각
work/film-flow/RUN_ID/
  brief.md  sources.json  run.json
  assets/                               따로 등록할 PNG, MOV
  pilot/CANDIDATE/edit.json
  revisions/r01/edit.json
  packets/PACKET/                       pilot-a.mp4, pilot-b.mp4
  receipts/                             Coordinator만 보는 대응표
output/film-flow/RUN_ID/r01/a01/        attempt 하나의 폴더
  master.mp4                            최종 파일
```

캐시는 Run마다 나뉘며 다른 Run의 결과를 다시 쓰지 않습니다. 한 Run에서는 한 번에 한 명령만 씁니다.

## 제작 순서

| 단계 | 하는 일과 명령 | 넘어가는 조건 |
|---|---|---|
| 1. Brief | 목적, 범위, 빼야 할 것을 적음 | 작업 범위를 허락받음 |
| 2. Ingest | `ingest`, `list`, `proxy` | 등록 실패를 처리함 |
| 3. Discover | `view`, `transcribe`, `pts` | 허용된 범위를 실제로 보고 들음 |
| 4. Story | 이야기 방향을 적음 | Pilot으로 만들 방향을 정함 |
| 5. Pilot | `pilot`, 필요하면 `neutral` | 승인 1: Pilot의 방향 |
| 6. Edit | 필요한 촬영분과 사진을 모두 본 뒤 `range`, `preview` | 전체 이야기가 이어짐 |
| 7. Polish | 새 revision에서 소리, 색, 자막을 다듬고 `range`, `preview` | 전체 미리보기가 나옴 |
| 8. Review | 사람이 현재의 안전한 전체 `preview.mp4`를 끝까지 보고 들음 | 승인 2: 그 파일과 고정값 |
| 9. Master | `master`로 만든 파일을 사람이 끝까지 보고 들음 | 승인 3: 바로 그 `master.mp4` |

소량 촬영에서 감독 미정이면 승인 1 전에는 한 사건만 다룹니다. 그 뒤 감독이 남은 원본을 봅니다. 본편 Edit는 허용된 촬영분과 사진, 참고작 10편의 [최초 연구](../AGENTS.md#참고작을-처음-연구할-때)를 모두 마쳐야 시작합니다. 취향과 자료를 볼 수 있는 역할은 [작업 권한](../AGENTS.md)을 따릅니다.

Polish를 마친 감독은 전편을 소리와 함께 봅니다. Review에서는 다른 모델 계열의 격리된 새 Audience가 첫 번째 안전한 전체 시사본과 대상 관객 설명만 받아 한 번 봅니다. 사용자도 같은 판을 본 뒤 감상을 공개합니다. 수정하면 새 판을 사용자에게 전편으로 다시 보여 줍니다. Audience의 추가 시청은 별도 승인이 필요하며 이전 의견을 새 판의 시청으로 기록하지 않습니다. 실제 시청이나 필요한 격리를 할 수 없으면 그 단계에서 멈춥니다.

```bash
# Ingest
.venv/bin/python -m workshop ingest --run jeju --version "card copy 1" input/day2
.venv/bin/python -m workshop list --run jeju
.venv/bin/python -m workshop proxy --run jeju --source S001

# Discover
.venv/bin/python -m workshop transcribe --run jeju --source S001
.venv/bin/python -m workshop view --run jeju --source S001 --from-ms 123000 --to-ms 131000 --play
.venv/bin/python -m workshop pts --run jeju --source S001 --ms 123000

# Pilot: pilot/A/edit.json을 놓은 뒤
.venv/bin/python -m workshop pilot --run jeju --candidate A

# Edit: revisions/r01/edit.json을 놓은 뒤
.venv/bin/python -m workshop range --run jeju --rev r01 --from-ms 40000 --to-ms 50000 --play
.venv/bin/python -m workshop preview --run jeju --rev r01

# Master: 승인 2와 실행 기록을 적은 뒤, Coordinator만
.venv/bin/python -m workshop master --run jeju --rev r01 --attempt a01
```

### 등록

- 파일을 교체했다면 새 버전 이름으로 다시 등록합니다. 경로까지 바뀌었다면 `--id S001`을 붙입니다. 이전 항목은 그대로 남습니다.
- 하나라도 실패하면 명령은 실패로 끝납니다. 성공한 파일은 등록되고, 열지 못한 폴더와 링크까지 `failures`에 남습니다.
- `list`는 원본 내용을 다시 읽어 버전 상태를 알려 줍니다. 실패는 `F001` 같은 번호와 이유만 보여 주며, 경로는 `sources.json`에서 같은 번호로 찾습니다.
- 스트림의 시작이나 끝 시각을 알 수 없으면 파일 전체 길이로 추정하지 않고 등록을 보류합니다.
- 이름이 `.`으로 시작하는 파일은 건너뜁니다. 등록할 파일이 없는 폴더는 실패로 남깁니다.
- `sources.json`에는 시계 방향 회전과 회전한 뒤의 크기를 적습니다. 보기, 프록시, 렌더링에서는 ffmpeg가 이 회전을 자동으로 적용합니다. 회전 정보가 서로 다르면 등록을 보류합니다.
- 이전 형식의 원본 목록에 회전이나 알파 정보가 없다면 새 Run에서 다시 등록합니다.

## 시간

원본 ms는 **첫 표시 프레임을 0으로** 셉니다. 소리가 화면보다 먼저 시작했다면 그 부분은 음수입니다. 소리만 있는 원본은 첫 소리가 0입니다.

```text
원본 ms = 파일 ms + offset_ms
```

- **프록시**: 가장 먼저 시작한 스트림부터 담습니다. `offset_ms`는 `sources.json`에 있고, 소리가 0.5초 먼저 시작했다면 `-500`입니다.
- **보기**: `offset_ms`는 `--from-ms` 값입니다. 앞선 소리는 `--from-ms -500`처럼 봅니다.
- **전사**: 문장과 단어 시각은 이미 원본 ms입니다. 다시 더하지 않습니다. `audio_ms`는 소리가 실제로 기록된 범위입니다.
- **PTS**: `pts`는 영상과 소리의 PTS를 따로 줍니다. 그 순간에 스트림이 없으면 `null`입니다. 스트림의 끝은 제외합니다. 끝까지 쓸 때는 `sources.json`에서 해당 스트림의 `end_pts`를 그대로 `out_pts`에 넣습니다.

`list`의 `audio_ms`가 `null`이면 소리 스트림이 없는 원본입니다. `view`는 스트림이 없는 경우, 구간에 기록이 없는 경우, 앞뒤를 무음으로 채운 경우를 구분해 알려 줍니다. 가변 프레임 간격은 프록시와 보기에서 그대로 둡니다.

사진에는 시간축이 없습니다. 프록시는 5초 길이이고, `view`의 구간 길이는 화면에 띄울 시간입니다(최대 10분).

### 피드백 시각에서 원본으로 돌아가기

`timeline.json`의 `items`는 Film Flow가 사용하는 컷별 배치입니다. `video_ms`와 `audio_ms`는 각 트랙이 놓인 편집 시각이며 없는 트랙은 해당 칸을 생략합니다. 겹친 컷에서 무엇이 보였는지는 `video`의 `layers`, `overlays`와 표시 프레임 범위를 봅니다. 소리는 `audio`에서 같은 시각을 포함하는 모든 항목의 샘플 위치와 원본 PTS를 읽습니다. `cut` 또는 `id`로 그 판의 `edit.snapshot.json`과 연결합니다.

### PTS 추적의 한계

`pts`가 주는 값은 그 ms에 가장 가까운 시계 눈금입니다. 그 눈금에 실제 프레임이 있다는 뜻은 아닙니다. `timeline.json`의 `pts`도 편집 구간을 원본 시간축에 투영한 범위입니다. 가변 프레임 원본에서는 실제로 보인 프레임의 PTS가 이와 다를 수 있으며, Workshop은 그 값을 기록하지 않습니다. 평균 fps로 계산해 채우지 않습니다.

## edit.json

컷은 원본 PTS와 `time_base`를 씁니다. `place_ms`, 자막, 오버레이, 보호 구간은 편집 타임라인의 절대 ms입니다. 모든 구간은 시작을 포함하고 끝을 뺍니다.

```json
{
  "rev": "r01",
  "output": { "width": 1920, "height": 1080, "fps": "30000/1001" },
  "sources": { "S001": "card copy 1", "S002": "card copy 1", "TITLE": "v1" },
  "sequences": [
    {
      "id": "Q01",
      "change": "졸린 도착이 함께 웃는 순간이 된다",
      "cuts": [
        {
          "id": "Q01-C01",
          "source": "S001",
          "video": { "in_pts": 73800, "out_pts": 78600, "time_base": "1/600", "place_ms": 0, "fade_in_ms": 500 },
          "audio": { "in_pts": 5904000, "out_pts": 6336000, "time_base": "1/48000", "place_ms": 0, "gain_db": -2, "fade_out_ms": 300, "low_boom": "mild" },
          "transition": "cut",
          "captions": [{ "text": "우리 여기 왜 왔지", "in_ms": 1500, "out_ms": 3300 }],
          "color": "dawn-match",
          "protection": [
            { "type": "mask", "x": 0.7, "y": 0.1, "w": 0.2, "h": 0.2, "in_ms": 2000, "out_ms": 4000 },
            { "type": "mute", "in_ms": 5000, "out_ms": 5600 }
          ],
          "overlays": [{ "source": "TITLE", "in_ms": 500, "out_ms": 3000, "x": 0.1, "y": 0.1, "w": 0.4 }]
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

S001은 영상, S002는 사진입니다. 첫 컷은 소리가 화면보다 1초 길게 이어집니다. `rev`는 폴더 이름과 같아야 하므로 Pilot A의 `rev`는 `"A"`입니다. 본편은 `r01`, `r02`처럼 번호를 붙입니다.

| 필드 | 쓸 수 있는 값 |
|---|---|
| `video`, `audio` | 하나를 빼면 소리만, 또는 화면만 쓰는 컷. 사진은 `duration_ms` 사용 |
| `transition` | `cut`, `dissolve`. dissolve 길이는 앞 컷과 화면이 겹친 길이 |
| `color` | `none`, `dawn-match`, `warm`, `cool`, `soft`, 또는 `preset`, `temperature`, `brightness`, `contrast`, `saturation`, `gamma`를 담은 객체 |
| `crop` | 회전을 적용한 원본에서 0~1 비율의 `x`, `y`, `w`, `h` |
| `fit` | `contain`(기본, 검은 여백), `cover`(가득 채움) |
| 소리 | `gain_db`(-60~12), `fade_in_ms`, `fade_out_ms`, `low_boom: "mild"` |
| `captions` | `position`은 `bottom`(기본) 또는 `top`. 줄바꿈 가능 |
| `music` | `id`, `source`와 소리 필드. 비워 두면 아무것도 넣지 않음 |

- 화면이 겹치면 나중에 시작한 컷이 위에 놓입니다. 겹친 소리는 모두 섞습니다.
- `in_pts`가 두 프레임 사이면 그 뒤의 첫 프레임을 컷 시작부터 보여 줍니다. 그 프레임이 0.1초보다 늦으면 당기지 않으므로 그때까지 검은 화면이 보입니다. 이때는 `in_pts`를 고칩니다. 나머지 프레임은 원본 시계의 한 눈금(반올림 오차)보다 더 앞당기지 않습니다.
- 소리가 끊겨 튀는 곳에는 10~30ms 페이드를 직접 넣습니다. 자동으로 넣지 않습니다.
- 메모는 `note`에 적습니다. 그 밖의 모르는 필드는 오류로 멈춥니다.

### 보호

`mask`는 완성 화면 기준 0~1 비율이며, 자막과 오버레이까지 합친 맨 위를 검은 면으로 덮습니다. 시간을 빼면 컷 전체에 적용합니다. 대상을 따라 움직이지 않으므로 움직임을 모두 덮는 크기로 정합니다.

`mute`는 그 컷의 소리만 앞뒤 10ms 여유를 두고 지웁니다. 같은 때 겹친 다른 컷에도 들리면 그 컷에도 적습니다.

보호 구간이 컷의 화면이나 소리 구간을 벗어나거나, `mask` 구간의 일부에서라도 그 컷이 다른 컷에 가려 보이지 않으면 오류로 멈춥니다. 이때는 보이는 구간만 나누어 적습니다.

### 그래픽 자산

비공개 모션 재료인 SVG는 위치와 크기를 정하는 배치 기준으로만 씁니다. Workshop은 SVG를 읽거나 렌더링하지 않습니다. 화면에 올릴 것은 투명 PNG나 알파가 있는 MOV(ProRes 4444)로 `assets/`에 놓고 원본처럼 따로 등록합니다.

```bash
.venv/bin/python -m workshop ingest --run jeju --version v1 --id TITLE work/film-flow/jeju/assets/title.png
```

`edit.json`의 `sources`에 버전을 묶고 컷의 `overlays`에 배치합니다. `x`, `y`는 왼쪽 위, `w`는 화면 폭에 대한 비율이며 높이는 자동입니다. MOV는 `in_ms`에 첫 프레임부터 재생하고, 짧으면 마지막 프레임을 유지합니다. 자산의 소리는 쓰지 않습니다.

오버레이는 이 Run의 `assets/`에서 등록한 알파 PNG와 알파 MOV만 받습니다. 사용 허락은 코드가 알 수 없으므로 등록하기 전에 사람이 확인합니다. 층은 컷, 오버레이(적은 순서대로 위로), 자막, 검은 `mask` 순서로 고정되어 있습니다.

## Pilot과 가린 비교

- **경로를 이미 정한 경우**: 그 경로로 Pilot 하나만 만들고 승인 1을 받습니다.
- **가린 비교를 하는 경우**: 같은 사건을 다룬 두 후보를 같은 720p, 60~90초로 만듭니다. 사건이 짧으면 둘 다 더 짧게 합니다.

후보의 이야기와 `edit.json`은 후보마다 격리한 환경의 출력 폴더에서 씁니다. 후보 작업자는 공유 작업 폴더와 다른 후보에 접근하지 않습니다. 접근 통제는 Workshop 밖의 도구가 강제해야 합니다. 그런 환경이 없으면 미디어를 열기 전에 멈춥니다.

후보의 `edit.json`은 믿을 수 없는 입력입니다. Workshop은 packet의 범위를 모르므로, 전체 Run에서 그대로 렌더링하면 후보가 받지 않은 원본까지 읽을 수 있습니다. Coordinator는 렌더링하기 전에 반드시 다음을 직접 합니다.

1. 후보가 낸 파일을 고치지 않고 그대로 `pilot/A/`, `pilot/B/`에 넣습니다.
2. `edit.json`에서 모든 참조를 하나씩 읽습니다. `sources`, 컷의 화면과 소리, 사진, `overlays`, `music`을 빠뜨리지 않습니다.
3. 참조마다 원본 ID, 버전, 스트림, `time_base`, `[in_pts, out_pts)`를 공통 사건 packet의 범위, 후보에게 실제로 준 격리 미디어와 맞춰 봅니다. 사진과 자산은 packet에 있는 것만 허용합니다.
4. 하나라도 벗어나거나 알 수 없으면 멈춥니다. 렌더링하지 않고, 접근 범위를 넓히거나 후보의 편집을 대신 고치지 않습니다.

이 확인은 사람이나 Coordinator가 눈으로 하며 스크립트로 대신하지 않습니다. 모두 범위 안일 때만 렌더링합니다.

```bash
.venv/bin/python -m workshop pilot --run jeju --candidate A
.venv/bin/python -m workshop pilot --run jeju --candidate B
.venv/bin/python -m workshop neutral --run jeju --packet blind1 A B
```

`neutral`은 서로 다른 두 후보만 받습니다. 순서를 섞고 메타데이터와 챕터를 지운 `pilot-a.mp4`, `pilot-b.mp4`를 만듭니다. 파일 이름의 a, b는 후보 이름과 관계가 없으며, 대응표는 `receipts/neutral-map-PACKET.json`에 있습니다.

비교 후보와 Audience, 사용자가 폴더 범위를 지정한 작업은 미디어 접근 전에 도구로 범위를 강제해야 합니다. 실제 격리가 불가능하면 미디어를 열기 전에 멈춥니다. 받는 사람마다 읽을 수 있는 자료가 다릅니다.

| 받는 사람 | Coordinator가 전달하는 범위 |
|---|---|
| 사용자 | 비교 전용 공간에 중립본 `pilot-a.mp4`, `pilot-b.mp4` 두 편만 제공합니다. 대응표는 선택 전까지 Coordinator만 보관합니다. |
| 비교 후보 각각 | 중립 Brief, 공통 사건 하나와 그 소리, 공통 `directing.md`와 최소 도구를 담은 각자의 격리된 packet만 받습니다. 본인 결과만 쓸 수 있습니다. 상대 결과와 중립본에는 접근하지 않습니다. |
| Audience | 다른 후보와 분리된 새 세션에서 첫 안전한 전편 `preview.mp4` 한 편과 대상 관객 설명만 받습니다. 두 Pilot이나 자료 목록을 전달하지 않습니다. |

후보와 Audience의 작업 공간에는 공용 저장소와 `receipts/`를 연결하지 않습니다. 별도로 지정한 폴더 제한은 위 범위와 함께 적용합니다.

## 승인과 출력

`preview`는 네 파일을 읽기 전용으로 남깁니다. 다시 만들려면 다음 번호의 revision을 씁니다.

| 파일 | 내용 |
|---|---|
| `preview.mp4` | 짧은 변을 최대 720px로 만든 미리보기 |
| `timeline.json` | 화면 구간마다 보이는 컷과 오버레이, 원본 시간축에 투영한 PTS 구간, 소리의 샘플 위치 |
| `edit.snapshot.json` | 렌더링한 편집 그대로 |
| `binding.json` | 편집과 미리보기의 SHA-256, 엔진 버전, 원본마다 버전, 내용, 스트림 번호, 시간축, 회전, 색 전달 특성 |

`view`와 `range`는 `--play`로 재생하고, 전체 미리보기와 Master는 설치된 `ffplay`로 엽니다. Intel Mac에서는 `/opt/homebrew`를 `/usr/local`로 바꿉니다.

```bash
/opt/homebrew/opt/ffmpeg-full/bin/ffplay -autoexit work/film-flow/jeju/revisions/r01/preview.mp4
/opt/homebrew/opt/ffmpeg-full/bin/ffplay -autoexit output/film-flow/jeju/r01/a01/master.mp4
```

창을 연 것만으로는 시청이 아닙니다. 사람이 처음부터 끝까지 소리와 함께 봐야 합니다. 편집을 고쳤다면 새 미리보기를 다시 봅니다.

`preview` 명령은 `binding.json`의 값을 출력합니다. Coordinator는 사람이 현재의 전체 미리보기를 끝까지 보고 승인한 뒤에만 그 값을 승인 2에 그대로 옮기고, 출력 직전에 실행 기록을 적습니다. `sources`는 원본마다 출력된 객체를 통째로 옮깁니다. 다른 필드가 함께 있어도 됩니다. 아래 예시의 `출력된 … 객체 전체` 자리에는 문자열 대신 해당 JSON 객체를 넣습니다.

```json
{
  "run": "jeju",
  "approvals": [
    {
      "approval": 2, "rev": "r01", "engine": "3",
      "edit_sha256": "출력된 값", "preview_sha256": "출력된 값",
      "sources": {
        "S001": "출력된 S001 객체 전체",
        "S002": "출력된 S002 객체 전체",
        "TITLE": "출력된 TITLE 객체 전체"
      },
      "text": "사용자가 쓴 승인 문장 그대로", "at": "2026-01-10T14:20:00+09:00"
    }
  ],
  "attempts": [
    {
      "rev": "r01", "attempt": "a01", "status": "running", "edit_sha256": "출력된 값",
      "path": "output/film-flow/jeju/r01/a01"
    }
  ]
}
```

- 실행 기록의 `path`는 파일이 아니라 **attempt 폴더**이며 끝에 `/`를 붙이지 않습니다.
- 승인 3은 그 폴더 안의 최종 파일 `master.mp4`에 대한 승인입니다. 사람이 바로 그 파일을 끝까지 본 뒤에 받고, `master`가 출력한 `file`과 `master_sha256`을 씁니다.
- `master`는 렌더링 전과 결과 확정 직전에 편집, 원본 내용, 미리보기, `run.json`을 새로 읽어 맞춰 봅니다. 하나라도 다르거나 승인 문장이나 시각이 비어 있으면 멈춥니다.
- 엔진 버전이 바뀌면 이전 미리보기의 승인으로 출력할 수 없습니다.
- attempt 폴더는 `master`가 만듭니다. 이미 있으면 멈춥니다. 실패한 폴더는 남겨 두고 다음 번호를 씁니다.
- `master`는 `run.json`을 고치지 않습니다. Coordinator가 끝난 상태와 실패 이유를 적습니다. 같은 출력 조건의 재시도는 원인을 해결하고 이전 작성자가 멈춘 뒤 한 번만 가능합니다. 새 attempt로 횟수가 초기화되지 않습니다. 상태가 불명확하면 멈추고 추가 재시도는 사용자 승인을 받습니다.

## 렌더링 방식

- 미리보기와 Master는 모두 원본에서 만듭니다.
- 화면은 최대 12초 조각으로 캐시하며, 같은 Run의 다음 revision에서는 바뀐 조각만 만듭니다.
- 소리는 48kHz 샘플 단위 PCM으로 섞고 마지막에 한 번만 AAC로 인코딩합니다. 이때 -1dB 리미터를 겁니다.
- 긴 편집은 캐시에 시간당 1GB가 넘는 PCM을 남길 수 있습니다. 작업이 없을 때 `cache/`를 비워도 원본과 결과는 남습니다.

## 외부 경계

- 네트워크를 쓰지 않으며 URL, 재생 목록, 심볼릭 링크, 허용한 폴더 밖의 경로를 받지 않습니다.
- 오류에는 도구 이름과 이유만 나오고 원본 경로와 도구의 원문은 나오지 않습니다.
- 원본의 메타데이터와 챕터는 결과물에 복사하지 않습니다.
- 로컬 작업 허락은 전송 허락이 아닙니다. 모델에 자료를 보내는 일은 자료와 모델마다, 유료 호출과 공개는 건마다 따로 허락받습니다.
- `sources.json`에는 상대 경로가 있으므로 외부로 보내지 않습니다. 공유와 업로드는 Workshop이 하지 않습니다.

## 한계

- 입력은 MOV, MP4, M4V, M4A, MKV, WebM, WAV, FLAC, JPEG, PNG입니다. MP3와 HEIC는 WAV와 JPEG로 바꿔 등록합니다.
- 속도 변경, 움직이는 마스크, 키프레임, 소리 자동 줄이기, 사용자 필터는 지원하지 않습니다.
- 원본마다 첫 영상과 첫 소리 스트림만 씁니다. 정사각 픽셀이 아닌 영상은 등록하지 않습니다.
- HDR(HLG, PQ)은 SDR로 바꿉니다. 결과는 8비트 H.264와 AAC입니다.
- 사진은 회전을 실제 픽셀에 적용해 저장한 파일을 씁니다.
- ffmpeg나 ffprobe가 오류를 한 줄이라도 알리면 결과를 쓰지 않고 멈춥니다. 재생은 되지만 일부가 손상된 원본도 여기에 걸릴 수 있습니다.
- 이 코드는 작성 과정에서 실행하지 않았습니다.
