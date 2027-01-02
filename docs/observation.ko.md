# 관찰 결과를 읽는 법

[English](observation.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.10.0

1.10 로컬 선택 조사에서는 현재 그룹의 원본부터 `survey --sources ALIAS --representative --compact`로 살핍니다. 선택한 대화는 짧은 `observe`로 확인합니다. 최초 owner 관찰과 Audience, 허용된 WAV 요청에는 `observe`를 씁니다. 계약 1.4는 원래의 `observe`를 유지합니다. [조사 명세](../workshop/COVERAGE.ko.md#ranges)에서 원본 근거와 사용·제외 판단을 연결하는 방법을 확인하세요.

[원본과 편집본, 시사본의 시간 기준](#원본과-편집본-시사본의-시간-기준) · [12 fps로 5초를 살피려면](#12-fps로-5초를-살피려면) · [JSON 필드와 상태](#json-필드와-상태) · [실패했을 때 다시 요청할 수 있는 조건](#실패했을-때-다시-요청할-수-있는-조건)

![지정된 구간에서 표본을 추출하고 observation.json 경로를 받으면 다음 구간을 요청합니다.](figures/observation.ko.svg)

[크게 보기](figures/observation.ko.svg) · [HTML 원본](figures/observation.ko.html)

Film Me 루트에서 실행하는 `.venv/bin/python -m workshop`을 아래에서는 `workshop`으로 줄여 씁니다.

<a id="listening"></a>

## 1.10.0 원본 청취

1.10 로컬 선택 청취에서는 공용 표본으로 시안을 만들고 선택 뒤 나머지 파일을 살핍니다. 감정만 추론하는 동기 대화에는 creative_ref를 쓰고 예능 자막과 실제 발언을 구분합니다. 선택 재조사는 --revisit EVENT와 --reason cut 또는 --reason quote를 붙입니다. `full`은 전체 청취를 유지합니다.

### 1.5.7 기존 작품

팔레트 3에서만 전량 청취가 편집 시작 조건입니다. 제한된 시안은 공통 사건부터, 전편 요청은 허용된 전체를 대상으로 합니다. 먼저 한 명이 승인된 배정과 도구로 원본별 인접 구간을 차례로 듣고 말끝·대답·웃음·겹침과 주변 소리를 시각별로 기록합니다. 허용 길이와 유효한 실제 반환·청취 범위를 트랙의 PTS로 대조합니다. 전사·음량·WAV 발급만으로 완료할 수 없습니다.

진행자는 실제 응답의 허용된 메타데이터만 확인합니다. 확인 경로가 없으면 보류합니다. 필수 범위가 비면 빠진 부분부터 복구합니다. 모두 들었어도 불분명한 말은 불명으로 둡니다. 해석에 따라 뜻이 바뀌는 연결을 보류합니다. 청취자의 개인 메모는 전송하지 않습니다. 두 후보에게는 같은 범위의 허용된 사실만 줍니다. [조사 명세](../workshop/COVERAGE.ko.md)를 따릅니다. 1.5.6의 간접 판단과 구분합니다.

1.5.7의 [청취 명세](../workshop/COVERAGE.ko.md#listening)를 따릅니다. 진행자는 실제 응답 대조 후 `listen_returns`를 묶어서 기록하고 청취자는 담당 폴더의 관찰 ID, 응답 참조와 메모를 연결합니다. 진행자가 `listen_status`를 확인하기 전에는 원본 조사만 합니다. 필요한 음성 반환 근거를 확인할 수 없다면 그 지점에서 멈춥니다.

## 원본과 편집본, 시사본의 시간 기준

채팅 사용자는 `observe`를 실행하지 않습니다. Workshop은 Orca의 현재 세션 ID와 배정을 대조합니다. `--task` 생략은 감독 배정 전 초기 `prepare` 관찰에서 원래 owner만 쓸 수 있으며(이전 Scout·Close look 요청이 모두 종료된 상태), 작업자는 실제 `session`이 기록된 뒤 `--task`를 넘깁니다.

구간은 밀리초 정수 반열린 구간 `[from_ms, to_ms)`이며 요청당 최대 30초입니다. 화면은 기본 `1` fps(`1`–`24` fps)이고 `ceil(duration_ms × fps / 1000) <= 48`을 지켜야 합니다(사건 `1`–`2` fps, 짧은 반응 `5`–`12` fps, 빠른 컷 잠깐 `24` fps).

| 대상 | `clock` | 적용 범위 |
| --- | --- | --- |
| `--source ID` | `source` | owner, Scout, Close look, Director. 배정된 버전과 분리된 `picture`·`sound` 범위만 허용하며 사진은 `"picture": "all"`, `--from-ms 0` 필요 |
| `--edit` | `edit` | Director의 `edit.json`. 배정된 `sources`나 `base` 컷 안의 미디어만 허용(`base`로 원본 직접 접근 불가). 임시 `range`는 첫 프레임 기준 오프셋 |
| `--preview` | `edit` | 새 Audience 세션이 1.5에서는 조건을 갖춘 첫 `balanced` 전편을, 1.4에서는 최신 전체 시사본을 순서대로 한 번 봅니다. 지정된 `base`를 쓰고 `cuts`·`sources`는 생략합니다 |

## 사건의 양끝과 이동 경로

첫 조사에서 발화를 따라가다가 표정이나 장소가 바뀌면 앞뒤를 함께 봅니다. 질문이 나온 이유, 답을 들은 쪽의 반응, 말없이 머무는 전경, 창밖에서 거리로 이어지는 움직임을 [장면 메모](../style/MOMENT.ko.md)에 원본 시각으로 남깁니다. 전사가 비어 있어도 화면과 허용된 소리를 살핍니다. 전사와 음량만으로 발걸음이나 파도 소리가 들렸다고 쓰지 않습니다.

사건은 1~2 fps로 시작하고, 의미를 바꿀 짧은 반응은 5~12 fps, 빠른 컷은 필요한 순간만 최대 24 fps로 좁혀 봅니다. 시안에서는 WAV 없이 공통 화면 표본과 허용된 전사·음량을 씁니다. 편집본에서 독백이 뜨기 전과 사라진 뒤의 구도까지 보고, 출력에서는 [자막을 읽고 풍경을 볼 시간](delivery.ko.md#story-checks)을 다시 확인합니다. 표본 사이를 연속으로 봤다고 적지 않습니다.

## 12 fps로 5초를 살피려면

`S001`에서 한 사람이 "이제 갈까?"라고 묻고 상대가 잠시 뒤 웃는 장면을 가정합니다. 두 감독을 배정하기 전 Coordinator는 `[10000, 14000)`을 `12` fps로 요청합니다(48장). `12` fps로 5초(`[10000, 15000)`)를 보려면 4초에서 `[10000, 14000)`과 `[14000, 15000)`으로 나눠야 합니다. 이 4초를 편집 시각 2초에 두면 `--edit`로 `[2000, 6000)`을 확인합니다.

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

`S001`에서는 전사에 나온 말과 표본에서 확인한 반응을 구분해 적습니다. 직접 듣기 전에는 말투나 웃음소리를 단정하지 않습니다.

## 1.5의 원본 근거

owner와 Audience의 첫 관찰은 `observe --overview`로 시작합니다. 같은 자료를 다시 볼 때 선택된 balanced 감독은 `survey --compact`에 [`--compare`](../workshop/COVERAGE.ko.md)를 붙여 현재 근거 ID와 바뀐 대사, 빠진 구간을 확인할 수 있습니다. `same_as`로 표시한 전사의 본문은 현재 관찰에 남아 있습니다. [읽히지 않는 끝소리](../workshop/BALANCED.ko.md#sound-tails)는 편집 전에 확인합니다. 제외는 사용자만 결정합니다.

owner가 진척만 파악할 때는 `coverage --compact`로 채택된 조사 기록을 조회합니다. 전체 `coverage`와 실제 출력 확인은 유지합니다.

첫 조사는 [모음 화면과 이어 보기](../workshop/COVERAGE.ko.md#evidence)를 이용합니다. 한 창은 `observe --overview`, 명시적으로 배정받은 원본은 `survey --assigned`, 일부만 볼 때는 `survey --sources`, 감독의 편집은 `survey --edit`으로 봅니다. `--compact`에서는 `columns` 순서로 읽고 배정 폴더의 `observations/<id>/`에서 각 창을 찾습니다. 일반 응답은 `path`를 씁니다. 모음 화면은 실제로 열어 보고 컷 경계, 표정, 가림, 작은 글씨는 개별 PNG를 확인합니다. 위의 상세 필드는 각 창의 `observation.json`에 남습니다. 선택된 balanced 감독은 원본 모음에 `--seen` 또는 `--changes`를 쓸 수 있습니다. 모음에서 생략한 표본은 `picture.references`로 찾고 이전 검토가 불확실하면 개별 PNG를 다시 엽니다. 사용·제외 판단은 감독이 남깁니다.

`survey --assigned`의 첫 페이지는 발급 중 실패해도 `skipped`에 있는 원본을 알려 줍니다. `completed`를 확인하고 같은 권한과 조건에서 실패한 `offset`부터 재개합니다. `phase:page_check`이면 `page_offset`으로 돌아갑니다. `replan_required:true`이면 기존 cursor를 버리고 권한과 배정부터 다시 확인합니다. 발급 기록과 파일은 그대로 둡니다.

편집 화면 표본은 각 창의 [`face_preview`](../workshop/FACES.ko.md)를 확인합니다. `snapshot`이면 현재 가림을 적용한 판의 ID를 대조합니다. `draft`에서는 자동 가림이 빠져 있으므로 구도만 확인합니다. 이 필드는 원본 관찰과 소리만 요청한 결과에는 없습니다. 축약 응답은 `face_preview`를 페이지에서 한 번 표시합니다. 단순 구간의 편집 조사는 표본 프레임만 합성하고 `--sound`는 인코딩 전 믹스를 조사합니다. 상세 연결부는 `observe --edit`로, 전달 파일은 실제 출력으로 확인합니다.

출력 후에는 Coordinator만 [실제 파일의 큐](../workshop/EFFECTS.ko.md#sound-evidence)를 확인합니다. 재생기 화면을 이용한 기술 확인과 직접 청취를 구분합니다. `--preview`를 owner에게 배정하거나 시안에 WAV를 요청하지 않습니다.

원본 관찰에서 발급한 `evidence_id`를 기록하고 `picture.frames[].at_pts`를 원본 시계에서 확인합니다. owner의 초기 메모는 사건 선정에 씁니다. 전편 조사에는 Scout, Close look, 선택된 본편 감독이 인계한 관찰을 집계합니다. 채택·제외는 감독이 결정합니다. 작업 결과에 [구간별 기록](../workshop/COVERAGE.ko.md#ranges)을 넣습니다.

두 시안은 추가 관찰까지 같은 사건과 실제 [원본 표본](../workshop/COVERAGE.ko.md#evidence)을 받습니다. Workshop이 사본을 발급하기 전에 권한을 다시 확인합니다. 작업자에게는 자기 묶음만 보냅니다. 반응은 인접한 구간을 연속으로 대조하고, 의미 판단에 필요한 소리를 듣지 못했으면 미결로 남깁니다. 믹스 취향만 남으면 사용자가 들을 시각을 적습니다.

owner는 `workshop coverage --run jeju`로 [남은 구간](../workshop/COVERAGE.ko.md#report)을 확인합니다. 풍경, 사진과 소리만 있는 구간도 포함됩니다. 이야기, 필수 연출, 가림과 전편 재생은 따로 확인합니다.

## 실패했을 때 다시 요청할 수 있는 조건

프레임을 연 일은 연속 재생이 아니며 파일 생성만으로 확인이 증명되지 않습니다. 추출 실패나 입력 변경 시 새 관찰 묶음은 게시되지 않습니다. 도구 오류는 원인을 해결하고 한 번 재시도합니다. 배정이 바뀌거나 만료됐거나 `unknown`이면(시안 상대 후보가 `unknown`인 경우 포함) 멈춥니다. 필수 근거가 빠졌으면 의존 부분의 제출·채택을 보류하고 독립 컷만 이어 가며, 확인 못 한 구간을 알리고 검증된 사실을 `moments.md`에 남깁니다.

## 함께 읽기

[영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/observation.ko.md) · [세션별로 열 수 있는 자료](models.ko.md) · [장면 메모 양식](../style/MOMENT.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)

## 계약 1.6

전사와 음량은 편집 근거로 쓰고 실제 로컬 재생 확인은 별도로 기록한다. 발급 오디오와 수신 블록 및 청취 메모가 일치하는 범위만 검증된 AI 청취로 센다. [연동 조건](../workshop/README.ko.md)
