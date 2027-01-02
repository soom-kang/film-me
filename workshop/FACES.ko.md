# Workshop 1.10 얼굴 가림

새 작품은 [1.10 원본 조사](COVERAGE.ko.md#review-first)를 우선한다. 나머지 1.6 규칙과 기존 작품의 원래 계약을 유지한다.

**로컬 1.10.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. edit.json의 contract는 `1.10`이다. 1.6 규칙보다 [1.10 조사](COVERAGE.ko.md#review-first)를 먼저 적용한다.

[English](FACES.md) · [Workshop CLI](README.ko.md)

<a id="preview-first"></a>
## 1.10에서 가림을 시작하는 단계

Brief의 `face_roles`에 `husband`를 유지한다. `husband_blur_from`을 처음 지정하거나 변경할 때 `source`에 이 작품에서 받은 사용자 지시와 출처를 적는다. 생략한 기존 설정은 유지한다. 대상이 없거나 값이 잘못되면 `invalid_husband_blur_scope`, 남편의 구간별 `privacy`와 예외가 충돌하면 `conflicting_husband_privacy`로 멈춘다. 구간 보호를 임의로 삭제하지 않는다.

| 값 | 남편 얼굴을 가리지 않는 범위 |
|---|---|
| `pilot` 또는 최초 생략 | 없음 |
| `micro` | 비공개 A/B와 해당 교정판 및 사본 |
| `balanced` | 위 범위와 승인 1 전 조합본 |

아래의 가림 대상은 배정의 `effective_face_roles`다. 다른 대상은 계속 가린다. 대상이 없으면 가림용 조사, 역할 확인, 등장표와 효과를 생략하고 `snapshot`을 쓴다. 대상이 남으면 `face-track`을 쓴다. `use_snapshot`이나 `face_track_required`가 나오면 배정과 명령을 대조한다. 미적용은 인물 부재나 검사 성공을 뜻하지 않는다.

승인 1 뒤에는 선택한 연출만 이어받는다. 시안의 같은 장면도 원본에서 다시 구성한다. 첫 전편, 발췌, 수정본, 예고, 확정본과 Master에서 남편 얼굴을 기본 강도로 가리고 실제 출력에서 확인한다. 누락이나 오가림이 미결이면 전달하지 않는다.

1.9 이하의 v8 작품에서는 Brief의 `face_roles`를 그대로 적용한다. 가릴 역할이 없으면 `presence`와 `face_blur`를 모두 생략한다. 편집 미리보기와 출력의 가림은 관찰용 원본을 익명화하지 않는다. 원본 관찰과 전달의 제한은 배정 전에 따로 적용한다. 계약 1.4로 시작한 작품은 [기존 얼굴 가림 방식](README.ko.md#얼굴-가림)을 유지한다.

## 팔레트 3의 가림과 글자

1.5.7에서는 현재 스냅샷의 `visual`에 핀과 의성어 표시도 연결됩니다. 같은 원본 트랙의 분석을 재사용해도 구도·글자·가림이 달라지면 현재 표시 프레임에서 다시 확인합니다. 보호막이 닿는 핀과 의성어의 예상 글자 영역은 읽기 시간에서 빠집니다. 실제 글자 폭, 눈·입·손의 가림과 줌·흔들림의 전후는 [각 출력](BALANCED.ko.md#story-output)에서 직접 봅니다. `mask_check`와 `work_segment`는 내부 작업용입니다.

## 감독

영상 컷과 허용된 원본 오버레이마다 필수 역할별로 등장 상태가 일정한 구간을 나눠 `presence`에 적는다. 한 컷에는 장면 하나를 쓰고 장면이나 회전이 바뀌면 컷을 나눈다. 예시의 ID는 실제 배정에서 받은 것으로 바꾼다.

```json
{
  "presence": [{
    "source_revision":"S001/v1", "scene":"sc2", "time_base":"1/1000",
    "start_pts":12000, "end_pts":14800, "role":"husband",
    "presence":"visible", "evidence":["34f32e8688b74fc7993578a2eb30cfb7"]
  }]
}
```

- 등록한 원본 판과 그 원본의 시간 단위를 쓴다. 원본 PTS 구간은 시작을 포함하고 끝을 뺀다. 사진은 `1/1000`에서 `[0,1)`을 쓴다. `scene`을 생략하면 컷 ID가 된다. `evidence`는 이 배정의 `observe --source` 화면 관찰 ID 목록이다. 여러 건을 합쳐 해당 구간 전체를 포함해도 된다.
- 검출하지 못한 옆얼굴도 보이면 `visible`이다. 화면에서 부재를 확인한 경우에만 `absent`를 쓴다. 이때 확인하지 않은 얼굴이 검출되면 다시 본다. `uncertain`, 누락 또는 근거가 없는 구간은 검토가 필요하다. 목소리만으로 화면에 보인다고 판단하지 않는다.
- 담당 감독 세션이 `.venv/bin/python -m workshop face-track --run example --task dir-a --edit`을 실행한다. 선택 옵션 `--profile`은 배정값과 같아야 한다. 처음에는 효과 없이 시작한다. Coordinator가 로컬 근거로 역할을 확인하면 이 배정에서 받은 분석과 트랙 별칭으로 효과를 적는다.
- 원본의 얼굴이 최종 구도에서 완전히 잘린 것을 확인했다면 `visible`을 유지하고 해당 판의 `framing` ID를 `outside`에 넣을 수 있다. 기울기와 합성이 없는 단순 컷에서 확인된 역할의 얼굴과 여백이 매 프레임 화면 밖으로 나갈 때만 예외를 인정한다. 편집판과 구도가 달라지면 다시 확인한다.
- 1.5.7에서 [`shake`](EFFECTS.ko.md#cut-accents)를 쓰면 현재 확대 구도와 프레임별 흔들림을 한 번에 계산한다. 줌이나 흔들림을 고치면 `outside`, 자동·수동 가림 범위와 양쪽 경계를 다시 확인한다. 도형은 가림 근거로 쓰지 않는다.

```json
{
  "effects": [{
    "type":"face_blur", "start_ms":0, "end_ms":2800,
    "selection":"include", "analysis":"ft07", "tracks":["t03"],
    "preset":"auto", "strength":"standard"
  }]
}
```

시각은 **속도 적용 후** 컷 첫 화면부터 센 밀리초이며 끝은 뺀다. `include`와 `exclude`는 중복 없는 트랙을 하나 이상 적는다. `all`에는 `tracks`를 생략한다. 선택된 얼굴은 역할과 강도를 확인해야 한다. 제외할 사람을 놓치면 해당 선택은 보류한다. 강도가 다르면 효과를 나눈다. 필수 대상은 `standard`, 시선을 끄는 `bystander` 또는 `bystander-<id>`만 `light`로 가린다. 그 밖의 인물에게 효과를 만들지 않는다. 사용자가 요청해 Brief의 `privacy`에 기록한 대상과 구간만 따로 나눠 `preset: privacy`와 `strength: strong`을 함께 쓴다. 실제 출력 단계에서 결정된 프리셋을 편집표에 복사하지 않는다.

옆얼굴 미검출이나 교차 구간은 수동 효과로 교체한다. `target`은 역할이다. `box` 하나는 그 자리에 고정된다. 이동하면 `box` 대신 `keys`를 쓴다. 각 키는 `at_ms`와 `box`를 갖고, 시각은 증가하며 처음과 마지막 표시 프레임까지 덮는다. 좌표는 회전한 뒤 기울기·크롭·확대 전 원본의 `[x,y,폭,높이]` 비율이다.

```json
{"type":"face_blur","target":"husband","start_ms":0,"end_ms":2800,"box":[0.31,0.15,0.18,0.24]}
```

수동 효과의 기본값은 `auto`와 `standard`다. 다른 보완이 어렵고 요청을 충족할 때만 `temporary: {"method":"…","reason":"…"}`를 제안한다. 임시 허용은 승인용 판에 이어지지 않는다. 수정할 때마다 `face-track`을 다시 실행한다.

### 완료 전에 편집 화면에서 가림 확인하기

분석 보고서의 `analyses[].roles`에는 확인되어 연결된 역할만, `masks`에는 수동 가림 제안만 나온다. 빈 목록으로 자동 가림 여부를 판단하지 않는다. 같은 판의 미결 항목은 `basis`, `snapshot`과 달라진 구별 단서·부족한 근거를 한 번만 보낸다. owner가 Workshop에서 직접 조회할 수 없는 부분만 컷, 편집 프레임, 분석 또는 가림 ID, 원본 PTS와 시간 단위, 관찰 ID로 보충한다. 확인하는 동안 그 판을 유지한다.

같은 배정에서 `face-track`을 다시 실행하거나 수동 가림 확인본을 만들 때는 직전 분석의 원본 트랙을 재사용할 수 있다. 원본과 구간, 화면 접근 범위, 등장 근거, 검출·추적 설정과 가림 조건이 일치하는 컷만 해당한다. 역할과 현재 구도에서의 프레임별 가림은 다시 계산한다.

배정된 높이로 만든 `survey --edit` 또는 `observe --edit` 화면 표본의 `face_preview.state`를 읽는다.

| 값 | 의미와 다음 행동 |
| --- | --- |
| `snapshot` | 현재 편집과 배정에 맞고 미결이 없는 최신 가림 위치를 출력과 같은 방식으로 복원한다. `face_preview.snapshot`이 방금 받은 ID와 같은지 확인한다. 인물 교차, 회전, 화면 경계에서 가림이 빠지거나 다른 인물을 덮으면 인계 전에 고친다. |
| `draft` | 구도 확인용이다. 자동 가림이 생략된다. `reason`이 `face_track_required` 또는 `edit_changed`이면 현재 편집으로 추적하고, `mask_review`이면 미결을 해결한 뒤 다시 추적한다. |
| `not_requested` | Brief에 가릴 역할이 없다. |

표본은 관찰용이다. 전 프레임이 필요한 수동 가림 확인과 실제 출력 검수는 별도로 진행한다.

## Coordinator

같은 스냅샷의 수동 제안 여러 건은 제안마다 전 구간을 포함하도록 `ranges`를 정해 한 번의 `mask_check`로 요청할 수 있다. 각 제안의 판정은 따로 기록한다. 다른 시안의 확인 기록이 추가돼도 이 배정의 분석은 계속된다.

[배정 기록](README.ko.md)에 정확한 배정, 위치, 프로필, 직접 확인한 근거와 현재 기준 ID를 쓴다.

1. `role_required`이면 로컬 표본 PTS와 상자를 허용된 화면, 미리 받은 단서와 대조한다. `kind=role` 확인은 분석 근거를 사용하고 `value`에 `source_revision, scene, time_base, start_pts, end_pts, analysis, track, role`을 적는다. 사람을 구분할 수 있는 구간만 확인한다. 옆에 있는 트랙에 역할을 넘기지 않는다.
2. `mask_check_required`이면 최신 스냅샷으로 `purpose=mask_check`인 `extract`를 요청한다. 제안한 구간 전체를 실제 구도에서 25 fps로 확인한다. 강도와 다른 인물 침범 여부를 보고 적합할 때만 구간 출력 근거로 `manual` 또는 `temporary`를 확인한다. `value`에는 정확히 `role, cut, from_frame, to_frame, mask_id`를 넣는다. 프레임 번호는 전체 편집의 25 fps 시간축이며 끝을 뺀다.
3. 미결 결과는 내부에서만 쓴다. 확인 저장만으로 전달할 수 없다. 감독이 다시 대조하여 필수 미결이 0개여야 한다. 확인은 해당 해상도에만 유효하다. 540p에서 360p로 내리면 다시 확인한다. 25 fps의 부분집합인 12.5 fps에는 그 근거를 재사용할 수 있다.
4. 승인용 판은 25 fps 전체를 대조한다. 분석이 달라지면 서로 다른 공통 PTS가 두 개 이상이고 모든 공통 표본에서 IoU가 0.5 이상이며 양방향으로 유일하게 대응해야 한다. `track_rebind_required`나 `temporary_mask`이면 같은 감독에게 이전 판을 기준으로 새 `conform` 판을 맡긴다. 가림만 고친다. `analysis_refresh_required`이면 이전 배정 별칭을 새 판에서 대응한 별칭으로 바꾼다. 새 수동 위치는 720p에서 확인한다. 세부 구간을 다시 정하고 동결한 마스크가 1080p 세부 출력과 Master에 제대로 적용됐는지 확인한다. 문제가 남으면 전달을 멈추고 해당 판을 다시 만든다.

### 한 번에 기록하는 확인

owner는 `workshop task --run ID --analysis BASIS --cuts CUT ...`으로 현재 분석의 필요한 컷만 조회합니다. `--cuts`를 생략하면 전체입니다. `--pending`을 붙이면 현재 판에서 미결인 컷만 공통 `columns`에 맞춰 추적 표본·미확인 마스크·사용 가능한 근거 ID와 함께 돌려줍니다. 목록이 길면 `--pending --compact`로 `cuts_by_reason`을 먼저 읽고 `--pending --cuts CUT ...`으로 해당 근거를 엽니다. `pending_ranges`는 필터 전 전체 미결 수입니다. 둘을 함께 쓸 때는 미결 컷만 지정합니다. 각 항목을 직접 확인한 후 `task --file`의 `action=confirm_faces`에 `task`, `place`, `profile`, `snapshot`, `kind`, `basis`와 `items` 1~256건을 보냅니다. 편집을 유지하고 같은 종류·근거끼리만 묶습니다.

- `role`은 현재 분석의 `basis`입니다. 항목마다 고유 `id`, 원본 관찰 ID 목록 `evidence`, `cut`, `track`, `role`, `start_pts`, `end_pts`를 씁니다. 원본 판·장면·시계·분석 ID는 해당 컷에서 읽습니다.
- `manual`은 현재 스냅샷의 같은 `mask_check` 출력 근거를 씁니다. 항목은 고유 `id`, 그 근거가 포함된 `evidence`와 위 수동 확인의 `value`입니다. 임시 가림은 기존 `confirm`으로 따로 처리합니다.

한 항목이라도 맞지 않으면 새 확인은 모두 보류합니다. 오류의 `item_index`가 있으면 0부터 셉니다. 성공 시 새 기록은 `accepted`, 동일한 기존 기록은 `reused`로 셉니다. 감독이 `face-track`으로 다시 대조합니다.

### 같은 감독의 balanced 수정

가림이 필요한 가장 최근 채택판에서 수정할 때 `assign`에 `reuse_faces: true`, 전체 `base`와 필요한 원본 범위를 지정하고 `cuts`는 생략합니다. 같은 감독 세션·모델·승인 방향·프로필·높이와 유효한 기존 스냅샷이 필요합니다. 재사용할 원본 판마다 이전·현재 배정의 `sources`에 같은 화면 구간을 명시해야 합니다. 겹치거나 맞닿은 구간은 합쳐 비교합니다. `base`에서 가져온 범위로는 빠진 배정을 채울 수 없습니다. 일치하는 원본이 하나도 없으면 `invalid_face_base`로 중단됩니다. 이때는 `reuse_faces`를 빼고 현재 근거를 확보합니다. 원본 판과 실제 화면 권한, 등장 근거, 프레임·구도·겹친 층·가림 조건이 일치한 컷만 이전 확인을 참조합니다. 기존 근거를 유지할 컷은 `presence`와 자동 가림의 이전 선택자를 그대로 둘 수 있습니다. 추적 해시·트랙 표·표본 식별자가 일치할 때만 현재 분석에 다시 연결합니다. 결정에는 현재 분석 ID를 씁니다. `analysis_refresh_required`이면 선택자를 갱신하고 해당 컷을 다시 확인합니다. 변경한 컷에는 현재 근거를 씁니다.

`reused_cuts`는 일치한 컷 수, `rebound_selectors`는 다시 연결한 자동 선택자 수입니다. 별도 장면 합성이 겹친 구간을 제외해도 다른 컷의 재사용은 가능합니다. 임시 가림, 화면 밖 판정, 별도 합성이나 호환 기록이 없는 컷은 새로 확인합니다. 새 판의 모든 표시 프레임과 실제 출력, 필요한 사용자 결정은 다시 대조합니다. 이 옵션은 기존 conform 복구 배정과 구분합니다.

### 같은 배정에서 다시 확인할 때

balanced `face-track`을 반복하면 Workshop이 현재 원본 접근·관찰 근거·선택자·역할 결정을 대조합니다. 같은 작업의 검증된 스냅샷에서 이미 해결된 컷은 원본 프레임 선택, 표시 범위, 구도와 겹치는 층, 권한, 모델 설정, 추적 결과, 가림과 확인 기록이 모두 같을 때만 25 fps 판정과 자동 좌표를 다시 씁니다. 미결·임시·화면 밖 판정·별도 합성이 걸린 컷과 재사용 기록이 없는 컷은 다시 계산합니다. `task --metrics`의 이벤트에서 같은 작업의 `reused_face_cuts`와 채택한 기준 판에서 이어받은 `reused_cuts`를 구분합니다.

내부 `mask_check`는 요청 구간에 걸친 층을 분석하고 해당 원본, 겹치는 소리와 자막의 발화 원본까지 해시를 대조합니다. 첫 요청부터 마지막 구간 사이에 별도 합성이 걸리면 전편 검사를 유지합니다. 구간 분석은 스냅샷으로 동결하거나 전달 근거로 쓸 수 없습니다. 제안한 전체 구간을 25 fps로 직접 확인하고 전편 얼굴 검사와 실제 출력 대조도 유지합니다.

## 로컬 실행 환경

`auto`는 pilot, micro, balanced에서 `fast`, conform에서 `natural`이다. 원본 PTS에 따라 25 fps 기준 약 5프레임 또는 2~3프레임 간격으로 검출한다. 강한 보호를 요청했거나 이동이 불확실한 구간은 더 자주 확인한다. FilmVision은 레이어마다 회전·구도 적용 전 동결한 타원을 부드러운 경계로 흐린다. 장면 경계, 이동, 평활화, 강도와 여백은 초기 설정이다. 교차, 옆얼굴, 반사, 화면 가장자리를 특히 살핀다. 명령 성공만으로 식별할 수 없는 상태라고 단정할 수 없다.

- Apple silicon CPU, [OpenCV](https://github.com/opencv/opencv) 본체(Apache-2.0), `opencv-python-headless==4.13.0.92`, OpenCV 런타임 `4.13.0`을 쓴다. 재배포 전 wheel에 포함된 다른 구성 요소의 조건도 검토한다.
- [YuNet 원 프로젝트](https://github.com/ShiqiYu/YuNet)와 [OpenCV Zoo 배포 파일](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet)의 출처를 구분한다. 채택한 파일은 `cache/models/face_detection_yunet_2023mar.onnx`이고 SHA-256은 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`이다. 허용된 복사본에는 `cache/models/yunet-LICENSE`의 MIT 고지를 유지한다.
- `cache/models/yunet-approved.json`의 `sha256`, `opencv`, `approved: true`가 승인한 값과 맞아야 한다. 런타임이 없거나 모델이 일치하지 않아도 수동 위치를 쓸 수 있다. Workshop은 내려받지 않는다. 버전 변경 전 호환성·출처·재배포 조건을 다시 검토한다.
- `private/cache/faces/`와 `private/face_tracks/`는 로컬에서만 보관한다. 얼굴 임베딩이나 썸네일 모음은 만들지 않는다. Coordinator에게는 원본에서 대조할 위치를 제공한다. 재현에 필요한 동결 좌표와 설정은 유지하며 생성 가능한 캐시만 추후 정리 대상으로 둔다.

## 계약 1.6

같은 판의 미결 단서를 역할과 사유별로 모아도 각 인물·구간의 판단은 보존한다.
