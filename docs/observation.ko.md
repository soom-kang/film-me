# 관찰 결과를 읽는 법

[English](observation.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

계약 `1.4`의 담당 세션은 `.venv/bin/python -m workshop observe`로 미디어를 살피며, `observation.json`에 담긴 제한된 PNG 프레임, 100 ms 음량 블록, 선택 전사나 WAV를 근거로 삼습니다.

[원본과 편집본, 시사본의 시간 기준](#원본과-편집본-시사본의-시간-기준) · [12 fps로 5초를 살피려면](#12-fps로-5초를-살피려면) · [JSON 필드와 상태](#json-필드와-상태) · [실패했을 때 다시 요청할 수 있는 조건](#실패했을-때-다시-요청할-수-있는-조건)

![지정된 구간에서 표본을 추출하고 observation.json 경로를 받으면 다음 구간을 요청합니다.](figures/observation.ko.svg)

[크게 보기](figures/observation.ko.svg) · [HTML 원본](figures/observation.ko.html)

Film Me 루트에서 실행하는 `.venv/bin/python -m workshop`을 아래에서는 `workshop`으로 줄여 씁니다.

## 원본과 편집본, 시사본의 시간 기준

채팅 사용자는 `observe`를 실행하지 않습니다. Workshop은 Orca의 현재 세션 ID와 배정을 대조합니다. `--task` 생략은 감독 배정 전 초기 `prepare` 관찰에서 원래 owner만 쓸 수 있으며(이전 Scout·Close look 요청이 모두 종료된 상태), 작업자는 실제 `session`이 기록된 뒤 `--task`를 넘깁니다.

구간은 밀리초 정수 반열린 구간 `[from_ms, to_ms)`이며 요청당 최대 30초입니다. 화면은 기본 `1` fps(`1`–`24` fps)이고 `ceil(duration_ms × fps / 1000) <= 48`을 지켜야 합니다(사건 `1`–`2` fps, 짧은 반응 `5`–`12` fps, 빠른 컷 잠깐 `24` fps).

| 대상 | `clock` | 적용 범위 |
| --- | --- | --- |
| `--source ID` | `source` | owner, Scout, Close look, Director. 배정된 버전과 분리된 `picture`·`sound` 범위만 허용하며 사진은 `"picture": "all"`, `--from-ms 0` 필요 |
| `--edit` | `edit` | Director의 `edit.json`. 배정된 `sources`나 `base` 컷 안의 미디어만 허용(`base`로 원본 직접 접근 불가). 임시 `range`는 첫 프레임 기준 오프셋 |
| `--preview` | `edit` | 새 Audience 세션의 최신 시사본(`"base": "revisions/r01"`, `cuts`·`sources` 생략). 채택 편집·시사본·해시 일치 필요, 순서대로 1회 확인 |

## 12 fps로 5초를 살피려면

`S001`에서 한 사람이 "이제 갈까?"라고 묻고 상대가 잠시 뒤 웃는 장면을 가정합니다. 감독이 미정일 때 Coordinator는 `[10000, 14000)`을 `12` fps로 요청합니다(48장). `12` fps로 5초(`[10000, 15000)`)를 보려면 4초에서 `[10000, 14000)`과 `[14000, 15000)`으로 나눠야 합니다. 이 4초를 편집 시각 2초에 두면 `--edit`로 `[2000, 6000)`을 확인합니다.

```bash
workshop observe --run jeju --source S001 --from-ms 10000 --to-ms 14000 --fps 12 --sound --transcribe
workshop observe --run jeju --source S001 --from-ms 14000 --to-ms 15000 --fps 12 --sound
workshop observe --run jeju --task edit-r01 --edit --from-ms 2000 --to-ms 6000 --fps 12
workshop observe --run jeju --task viewer --preview --from-ms 0 --to-ms 20000 --sound
```

`--sound`는 음량을 추가하며 `--no-picture --sound`는 소리만 요청합니다. `--transcribe`(로컬 MLX Whisper)와 `--audio`(WAV)에는 각각 `--sound`가 필요합니다. `--audio`는 Scout, Close look, Astra 본편 편집, Astra Audience 중 `audio_tool`이 확인·기록된 세션에만 허용되며(초기 owner, 모든 Pilot, Opus 제외), 소리 금지 구간에는 소리 옵션을 쓰지 않습니다.

## JSON 필드와 상태

응답은 `observations/` 아래 고유 `path`를 돌려주며, `observation.json`은 `clock`, `from_ms`, `to_ms`, `fps`(화면 미요청 시 `null`)와 표본 데이터를 담습니다. 응답에 명시된 파일만 엽니다.

| 필드 | 상태와 데이터 |
| --- | --- |
| `picture.status`, `picture.frames` | `ok`, `not_requested`, `no_stream`, `no_frames`. PNG `file`과 실제 `at_ms`(사진은 `null`), `1/fps`당 최대 1장 |
| `sound.status`, `sound.levels`, `sound.file` | `ok`, `not_requested`, `no_stream`, `no_samples`. 100 ms `in_ms`, `out_ms`, `rms_dbfs`(무음 블록은 `null`). `--audio` 시 `sound.file` |
| `sound.transcript.status`, `sound.transcript.segments` | `ok`, `not_requested`, `unavailable`, `failed`. 시각별 `text`, `words`. 빈 `ok` 전사로 무음을 단정 불가 |

`S001`에서 Coordinator는 `sound.transcript.segments`의 "이제 갈까?"와 `picture.frames`의 늦은 표정을 구분해 `pilot_only` 메모에 남기며, 말투나 웃음소리는 추정하지 않습니다.

## 실패했을 때 다시 요청할 수 있는 조건

프레임을 연 일은 연속 재생이 아니며 파일 생성만으로 확인이 증명되지 않습니다. 추출 실패나 입력 변경 시 새 관찰 묶음은 게시되지 않습니다. 도구 오류는 원인을 해결하고 한 번 재시도합니다. 배정이 바뀌거나 만료됐거나 `unknown`이면(시안 상대 후보가 `unknown`인 경우 포함) 멈춥니다. 필수 근거가 빠졌으면 의존 부분의 제출·채택을 보류하고 독립 컷만 이어 가며, 확인 못 한 구간을 알리고 검증된 사실을 `moments.md`에 남깁니다.

## 함께 읽기

[영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/main/docs/observation.ko.md) · [세션별로 열 수 있는 자료](models.ko.md) · [장면 메모 양식](../style/MOMENT.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md#observe)
