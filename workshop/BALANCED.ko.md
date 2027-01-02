# Workshop 1.10 · Balanced Preview

새 작품은 [1.10 원본 조사](COVERAGE.ko.md#review-first)를 우선한다. 나머지 1.6 규칙과 기존 작품의 원래 계약을 유지한다.

**로컬 1.10.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. edit.json의 contract는 `1.10`이다. 1.6 규칙보다 [1.10 조사](COVERAGE.ko.md#review-first)를 먼저 적용한다.

[English](BALANCED.md) · **한국어** · [Workshop 명세](README.ko.md) · 1.10.0

작품을 시작한 Coordinator 세션(owner)이 제작 명령을 실행하고 결정을 기록합니다. 감독은 배정된 편집표를 쓰고 분석을 요청합니다. 사용자는 채팅에서 진행합니다. 이 장에서 `workshop`은 Film Me 루트의 `.venv/bin/python -m workshop`입니다. 예시 ID와 경로는 실제 기록으로 바꾸고 각 인계가 끝난 뒤 다음 명령을 실행하세요.

<a id="preview-first"></a>
## 1.10 교정과 첫 전편

이 절은 기존 시안 복구와 출력 확인에 더해 적용한다. 한 단계에서 첫 출력이 성공하기 전에는 필수 문제만 해결한다. [남편 가림 시작 단계](FACES.ko.md#preview-first)는 Brief의 선택 필드다. 가림이 필요 없는 시안에서는 가림용 표본을 추가로 요청하지 않는다.

- 처음 만든 편집을 정상 속도로 보며 이야기와 필수 연출을 확인한다. 자막이 턱이나 입술을 잠깐 지나거나 효과음 크기가 취향에 따라 다르면 반려하지 않는다. 개인정보 노출, 원음 권한 위반, 필수 확인 미결은 해당 파일 전달을 막는다. 잘못된 대사나 반복되는 화면 깨짐처럼 이해를 해치는 문제는 모아서 고친다.
- 동일 단계에 성공한 출력이 있으면 진행자가 감독 `assign`에 변경 사유 하나를 넣는다. 자율 교정은 `repair` 객체에 최신 `render_id`, `reason`(blocking 또는 major), `impact`, `outcome`을 쓴다. 시각은 `instructions`에 적는다. 시안은 기존 `retry_of`와 같은 세션 조건도 지킨다.
- 실제 사용자 피드백은 `user_request` 원문과 `feedback` 객체에 검수한 파일의 `delivery_id`, 첫 의견의 시간대 포함 `message_at`을 쓴다. 전달 후 배정 전의 발언이어야 한다. 새 비교 쌍은 양쪽에 같은 근거를 쓴다. 본편은 같은 감독 세션을 명시한다. 사용자 요청으로 고친 전편의 첫 `shown`에도 같은 `value.feedback`을 연결한다. 중간에 자율 교정이 있어도 유지한다.
- 자율 교정은 원래 후보 또는 본편, 단계와 피드백 차수별로 배정 접수 때 한 번 차감한다. 재연결과 근거 보완은 차감하지 않는다. `repair_required`는 대상을 확인하고 `repair_limit`이면 멈춰 남은 문제를 알린다. `render_already_completed`이면 기존 출력을 찾아 쓴다. 같은 실패를 원인 해결 없이 반복하지 않는다.
- 수정 시 `change_set`과 `joins`에서 바뀐 컷과 연결을 먼저 본다. 자막 진입과 복귀, 줌·가림 위치, J/L컷, 겹친 음향과 감쇠, 후속 시각까지 영향을 따라간다. 전역 믹스가 바뀌면 음향 전체를 다시 확인한다. 범위를 모르면 해당 작업 전체를 확인한다. 기존 승인과 파일 검수를 새 판으로 옮기지 않는다.
- `task --metrics --compact`와 `task --budget`의 `first_preview`에서 요청·두 초안·비교본·전달·선택·첫 전편 준비와 전달을 구분한다. `pilot_metrics.drafts_at`은 두 첫 렌더가 모두 끝난 시각이다. `elapsed_s`는 대기 포함, `since_selection_s`는 선택 이후다. 실제 첫 전달 전에는 미측정이다. 누락 사용량은 unknown이다. `lifetime_outputs`와 `lifetime_repairs`는 후속 작업까지 포함한다. technical은 성공 횟수에 포함되며 failed는 영상 생성 중 실패다.

<a id="story-scope"></a>

## 편집 전 청취 범위

1.5.7에서는 모든 `action=brief`에 같은 최초 범위를 적습니다. 시안만 요청했으면 `listening_scope=pilot`, 처음부터 전편이면 `film`입니다. 누락·잘못된 값은 `listening_scope_required`, 범위 변경은 `listening_scope_changed`로 보류합니다. 시안과 조합본은 최초 범위를 쓰며 본편과 승인본은 항상 전체입니다. 시안에서 본편으로 넓히려고 최초 Brief를 교체하지 않습니다.

확인된 의성어 표현은 `effect=accent`로 요구하거나 방향의 `elements`에 선택할 수 있습니다. 발화 동작 `kinetic`, 도형 `reaction`과 구분합니다. 양쪽의 사건·원본 판·표본·허용 범위·효과 목록은 일치해야 합니다.

1.5.7에서 [원본 권한과 청취](COVERAGE.ko.md#listening)의 `update.audio_scope`, `update.capture_scope`, `listen_returns`, `listen_status`가 추가됩니다. 편집 열기·인계·렌더에서 범위를 다시 대조합니다. `task --run ID --metrics --compact`의 추가 `listening`은 채택된 기록의 `allowed_ms,heard_ms,missing_ms,replay_ms,pending_count,missing_samples_by_time_base,status,reasons`입니다. 응답 블록별로 실제 청취한 합집합의 길이를 더하고 서로 다른 블록까지 합친 고유 길이를 빼면 재청취입니다. 트랙별 정수 차이를 유리수로 더하고 마지막에만 ms로 반올림합니다. 실제 파일의 현재 상태를 대조하지 않는 진행용 수치입니다. [단계별 비교](../docs/workflow.ko.md#accounting)를 따릅니다.

<a id="story-handoff"></a>

## 팔레트 3의 방문·반응 인계

1.5.7에서 감독은 `pilot, micro, balanced, conform` 모두 `story.md`와 `handoff.json`을 `outputs`에 포함합니다. 인계 파일에는 `snapshot, placements, details`와 두 목록 `visits, beats`가 필요합니다. `result.handoff`는 최신 스냅샷 ID입니다. 세 필드만 쓰거나 본문에 직접 적는 방식은 이를 지원하는 이전 버전에서만 씁니다. 프레임은 전역 25 fps 정수, `frames`는 끝을 제외한 두 값입니다.

| 항목 | 공통 필드 |
| --- | --- |
| `Visit` | `visit_id, event_id, cut_id, arrival_frame, disclosure, name_ref, address_ref, pin_id, reason` |
| `Beat` | `sequence_id, event_id, beat_id, cut_id, source_refs, frames, focus, choice, items, return_frame, next_cut_id, reason, audio_cues, audio_reason` |
| `Item` | `kind, cut_id, frames` |
| `AudioCue` | `clip_id, source_ref, start_pts, end_pts, time_base, purpose` |

1. `visits`에는 주요 목적지별로 `Visit`을 둡니다. 같은 방문의 안내는 [핀](EFFECTS.ko.md#story-lettering) 한 개입니다. 입장과 첫 표시가 같은 `event_id`의 계기 안에 있어야 합니다. 도착 후 다른 컷에 표시하면 이유를 적습니다. `public_address`는 이름과 주소 양쪽의 근거가 필요합니다. `name_only`와 `region_only`는 이름 근거만, `omit`은 핀과 근거 없이 사유만 둡니다. 쓰지 않는 참조와 ID는 `null`, `reason`은 같은 컷의 공개 주소에서만 생략값 `null`이 가능합니다. 방문이 전혀 없으면 빈 목록을 쓰고 `story.md`의 단독 행 `### visits` 바로 다음 줄에 설명합니다.
2. 근거는 같은 사건의 `source_refs`에 있는 허용 ID 또는 `story.md`에 `### fact ID`로 한 번만 적은 공개 사실 ID입니다. 후자는 바로 다음 한 줄에 표시가 허용된 문구만 정확히 적습니다. 같은 지점인지와 공개 가능 여부를 감독이 확인합니다. 비공개 주소 후보와 증빙 원문은 남기지 않습니다.
3. 모든 시퀀스에 `Beat`를 하나 이상 두고 계기와 방문 ID가 서로 겹치지 않게 합니다. `frames`는 기준 주 영상이 보이는 구간입니다. `source_refs`는 그 구간에 실제로 쓰인 현재 배정의 원본 관찰 ID, 본편에서는 유효한 채택 조사 행 ID와 같은 제출의 행 ID도 허용합니다. 주 영상의 화면 근거가 필요합니다. 본편에서 `effect=title`로 지정한 회차 제목 컷의 첫 번째 핀 없는 제목 하나만 `focus=title`로 연결한 경우에만 빈 목록을 허용합니다. 시안·조합본과 부제·소제목에는 화면 근거를 첨부합니다. 회차 제목과 다른 항목을 한 계기에 함께 넣을 때도 화면 근거가 필요합니다. 예고는 `focus=opening`으로 표기하고 동일 사건의 뒤쪽 본편 반응과 연결합니다.
4. 여운은 `choice=hold`, 빈 `items`와 사유를 둡니다. 강조는 `emphasize`, 실제 항목과 사유, 컷 안의 복귀 `return_frame` 또는 바로 다음 `next_cut_id` 중 하나를 둡니다. 마지막은 끝 경계도 허용합니다. 쓰지 않는 복귀 키는 `null`입니다. 각 항목의 실제 표시·재생 구간이 계기와 만나야 합니다. 한 항목은 한 계기에만 연결합니다.
5. `Item.kind`가 `caption, kinetic, title, diary, reaction, accent, location`이면 `item_id`를 추가합니다. 구절 강조와 전체 문장 동작은 같은 자막 ID로 각각 남깁니다. 핀은 방문에 귀속됩니다. `sfx`는 `asset_id, start_ms`를 추가하고 시작은 컷 상대 ms입니다. `zoom, transition`은 추가 필드가 없습니다. 글자는 전체 표시 범위, 줌은 실제 배율·중심 변화부터 유지·복귀까지의 컷 안 범위, 전환은 진입 한 프레임 또는 실제 겹침·페이드, 소리는 꼬리까지 바깥으로 잡은 프레임을 씁니다. 전환은 선택한 곳만 연결합니다. 이름 있는 강조 항목과 각 줌·도형·효과음은 반복될 때마다 따로 연결합니다.
6. `audio_cues`는 효과가 없어도 주요 말·대답·웃음·말끝을 지정합니다. `purpose`는 `dialogue, reply, laugh, tail, ambience`입니다. 원본 소리 PTS와 시간 단위, 이를 덮는 근거 ID, 실제 소리 클립 ID를 씁니다. 영상 속도와 별개로 48 kHz 믹스에 대응하며 음소거 경계는 제외합니다. 목록이 비면 `audio_reason`에 현장음·무음·제거 이유를 쓰고 그 외에는 `null`이 가능합니다. 자막 발화와 소리가 이어지거나 교체·겹치는 경계는 별도로 남습니다. 누락과 중복, 실제로 보이지 않는 항목은 `review / story_reference_required`에서 해당 근거를 바로잡습니다.

같은 원본의 서로 다른 시각이 겹칠 때는 기준 컷에서 실제로 표시한 프레임의 PTS를 근거로 씁니다. 한 컷 안에서 기본 구도로 돌아온 뒤 다시 확대하면 두 `zoom`으로 나눕니다. 각 항목의 동작·표시·재생이 시작된 뒤에 복귀를 잡습니다. `next_cut_id`는 계기가 시작된 뒤 실제로 다음 화면이 되는 컷입니다. 디졸브 아래에 남아 있는 직전 컷을 쓰지 않습니다.

이 판의 [한쪽 시안 복구](#pilot-repair)에서 원래 감독의 세션이 바뀌면 `blocked / retry_session_changed`, 유효하게 연결된 상대 배정이 하나가 아니면 `blocked / retry_peer_required`입니다. 기존 배정과 세션을 확인할 때까지 비교를 보류합니다.

<a id="story-output"></a>

### 팔레트 3 출력 확인

진행자는 실제 파일 옆 `binding.json`에서 렌더의 `rendition.story_windows` 또는 구간 출력의 `story_windows`를 읽습니다. `story_count`는 대상 수입니다. 각 행은 `target_id, owner_id, kind, cut_id, ref, phase, windows, method, fps`와 해당 파일 색인을 가집니다. `before, motion, read, return, sound`를 구분합니다. `source_audio, audio_join`도 확인합니다. 경계 양쪽 12프레임에서 관련 말과 웃음 끝까지 넓히고 해당 파일의 복구 이음매를 포함합니다.

- `kind=output`에서 해당 `basis`와 `value.render_id` 또는 `value.extract_id`, 기존 `value.checks`에 `value.story_checks`를 더합니다. 각 행에 `target_id, cut_id, from_frame, to_frame, method, result`를 적습니다. 전편은 색인 없이, 세부 파일은 `detail_index`, 조각은 `piece_index`만 0부터 적습니다. 기존 조각 `checks`에도 구간이 겹쳐 구별되지 않으면 `piece_index`가 필요합니다. 파일 0초는 해당 파일의 전역 시작 프레임입니다.
- 한 행은 한 연속 구간 안에 둡니다. 겹친 곳은 한 번 열어도 각 항목에 나누어 기록합니다. 파일별 실제 표시 구간을 모두 확인합니다. 교집합이 없는 조각만 새 목록을 비울 수 있습니다. 12.5 fps에서 전역 짝수 프레임이 하나도 없는 필수 시각 구간이 생기면 같은 편집의 25 fps를 씁니다.
- 지정된 `visual, technical, listening`의 결과는 `verified`여야 합니다. 실제 효과음의 존재와 시각은 확인했고 취향만 남은 `sfx`에 한해 `technical / listen_pending`을 허용합니다. 필수 청취 수단이 없으면 진행자가 출력 확인을 제출하지 않고 `blocked / audio_unavailable`로 보고합니다. Workshop은 제출한 확인에 `missing`이나 누락이 있으면 `review / story_check_required`, 판·파일이 다르면 `blocked / basis_changed`를 반환합니다. 기존 확인까지 모두 끝나야 `checked`를 남기고 해당 전편의 `full_ready`를 엽니다. 익명 사본과 Master는 [파일별 확인](../docs/delivery.ko.md#story-checks) 규칙을 유지합니다.

## 시작과 재개

Film Flow와 Film Me `1.5.7`, workflow `v8`, 계약 `1.5`, 엔진 `7`을 함께 씁니다. `mode`는 없습니다. 시작 전에 설치된 Skill과 프로젝트·Orca 진입 지침, 실제 `gpt-6.3-astra xhigh` Coordinator를 대조하세요. 다르면 새 제작을 보류합니다. 이전 작품은 원래 설치본, 세션과 작업공간에서 이어 갑니다. 계약 표시를 고치거나 승인을 옮기지 않습니다.

| owner 명령 | 용도 |
| --- | --- |
| `workshop start --workflow v8 --run example input/event input/trip` | 명시적 제작 요청과 허용된 촬영분이 있을 때만 시작합니다. Run 폴더에는 미리 `brief.md`만 둘 수 있습니다. 응답의 전송 안내를 한 번 전합니다. |
| `workshop task --run example` | 재개 전에 배정, 채택본, 스냅샷, 출력, 익명 쌍, 첫 전편, 확인과 최종 출력 시도를 조회합니다. |
| `workshop task --run example --budget` | owner가 진행 중인 배정, 경과 시간과 다음 전달까지 남은 시간을 봅니다. |
| `workshop task --run example --metrics --compact` | 원본·편집 표본과 보고된 모델별 합계를 먼저 봅니다. |
| `workshop task --run example --metrics` | owner가 저장된 기록에서 첫 비교 쌍의 완성·전달 시간, 원본 해시 처리, 전체 시안과 작품의 모델별 사용량, 사건과 출력 시도를 읽습니다. 원본 상태를 갱신하거나 제작 기록을 다시 쓰지 않습니다. |
| `workshop start --run example input/event` | 복구한 원본을 다시 열거나 허용된 촬영분을 더하고 영향받은 작업을 대조합니다. |
| `workshop start --workflow v8 --run remake --restart example input/event` | 이전 작업이 끝나고 사용자가 다시 만들라고 요청할 때만 씁니다. 허용된 경로와 연출 메모만 가져오고 Brief와 권한을 새로 정합니다. |
| `workshop task --run example --file work/film-flow/example/tasks/brief.json` | 이 Run의 `tasks/` 아래 owner가 쓴 파일 한 개에 `action`이 있는 JSON 객체 한 개를 넣습니다. 작업마다 파일을 나눕니다. |

### 관찰 전

1. `brief.md`에 최초 요청 시각과 출처, 제한, 필수 순간과 효과를 적습니다. 관찰과 배정 전에 전송, 원본, 트랙과 모델 제한부터 적용합니다. `action=limits`는 `sources`, `models`, `external` 전체를 교체합니다. 제외마다 `source`와 `reason`을 적고 `track`(`picture` 또는 `sound`, 생략하면 둘 다)과 `ranges`를 선택할 수 있습니다. 실패한 항목은 전체만 제외합니다. [원본 등록과 제외](COVERAGE.ko.md#sources)를 따르고, 허용됐지만 열리지 않는 항목은 복구나 사용자 제외 결정까지 미결로 둡니다. `stop_and_cancel`에 나온 배정은 중지합니다.
2. `action=brief`에 `requested_at`(시차를 포함한 ISO 시각 또는 `"unknown"`), 새 `brief_revision`, 최초 요청에 따른 `listening_scope`, 비어 있지 않은 `requirements`를 넣습니다. 요구마다 고유 `id`, `pilot`, `micro`, `balanced`, `conform` 중 적용할 단계 목록 `profiles`, 내용이 있는 `target`과 `evidence`를 적습니다. 두 전편 모두에 적용될 요구는 두 프로필에 넣고 필수 시연마다 ID를 나눕니다. 특정 효과 요구에는 `requirements[].effect`에 `caption`(강조), `kinetic`(발화 자막 움직임), `sfx`, `zoom`, `transition`(Cutaway 포함), `location`(핀), `title`(핀 없음), `diary`(하단 독백), `reaction`(내장 반응), `accent`(의성어) 중 하나를 지정합니다. 이야기 판단에는 이 필드를 생략합니다. 후보에게는 중립적으로 정리한 요구만 전합니다.
3. 선택 필드는 `source`, `direction_notes`, `sfx_ids`, `husband_blur_from` (1.10), `face_roles`, `privacy`입니다. 새 작품의 기본 [브이로그 효과음](EFFECTS.ko.md#브이로그-효과음-준비)을 쓰려면 첫 Brief의 `sfx_ids`를 생략합니다. 특정 목록은 허용 ID로 지정하고, 효과음을 끄려면 `[]`로 지정한 뒤 해당 요구도 뺍니다. 두 감독에게는 반환된 `presets`와 `sfx` 선택지만 줍니다. `face_roles`와 `privacy`는 기본값이 빈 목록입니다. 두 사람의 브이로그에서 남자 주인공이 확인되면 해당 역할을 `face_roles`에 넣어 얼굴만 기본 강도로 가립니다. 강한 가림을 명시한 예외마다 `role, source_revision, time_base, start_pts, end_pts`가 필요합니다. 변경할 때는 새 Brief 판을 씁니다.
4. `$film-flow`의 기본 연출에서는 Coordinator가 `caption`, `kinetic`, `sfx`, `zoom`, `transition`, `location`을 `pilot`, `balanced`, `conform`에 각각 독립된 요구로 넣습니다. `balanced`와 `conform`에는 [예고](../docs/creative-direction.ko.md#opening) 약 20~30초와 별도 제목 컷(`effect:"title"`)을 나눠 넣습니다. `micro`에는 비교할 조합만 요청합니다. 작품별 요청과 제한을 우선하고 기본값을 사용자 발언이나 승인으로 기록하지 않습니다.
5. 기존 `target`과 `evidence`에 [글자가 움직일 계기](EFFECTS.ko.md#kinetic-type)와 확인할 장면을 적습니다. 두 감독에게 같은 사건에서 발화 강조와 움직임, 뒤늦은 반응, 도착 소제목에서 고정 핀으로 넘어가는 순서를 공통으로 전합니다. 본편에서 부제가 새 맥락을 더하면 메인 타이틀 뒤에 띄웁니다. `balanced`와 `conform`의 이야기 연결 요구에는 부제·소제목·풍경·회고가 앞뒤 상황을 어떻게 잇는지 적고 `effect`를 생략합니다.
6. 1.5.7에서 최초 조사를 마치고 양쪽 배정 전, 화자의 근거와 말이 비는 시간이 함께 있으면 `diary`를, 표정 변화·손짓·짚을 대상이 보이면 `reaction`을 양쪽에 각각 필수로 넣습니다. 공통 순간 ID와 계기는 `target`에, 확인할 대상은 `evidence`에 씁니다. 적용할 전편 두 단계에도 유지합니다. Brief를 고치면 최초 요청 시각을 유지하고 새 판을 기록합니다. 근거 없는 기본 항목은 제외 사유를 남기고 명시적 필수 요구는 허용된 다른 순간을 찾아도 해결되지 않으면 해당 인계를 보류합니다.
7. `effect`가 `reaction`인 요구에만 선택 필드 `reaction_kind`를 붙일 수 있습니다. 값은 `shake`, `impact`, `arrow`, `ring` 중 하나입니다. 여러 종류가 필수면 ID를 나눕니다. 생략하면 각 감독이 [네 종류](EFFECTS.ko.md#cut-accents) 중에서 고릅니다. 필수 본편 합성은 별도 이야기 요구로 둡니다.

본편 전환 시 사용자가 두 번째 트랙을 제외한 판에는 별도로 [첫 소리 트랙 제한](COVERAGE.ko.md#first-audio-only)을 기록하고 현재 청취 범위를 다시 조회합니다.

<a id="sound-tails"></a>

### 최초 조사 중 끝소리 제외

발급을 잠시 멈추고 사용자가 정한 제외 구간부터 확인합니다. owner는 `action=limits`에 `narrow_task`로 현재 작업 ID를 적을 수 있습니다. 기존 `sources`의 순서와 내용, `models`와 `external:true`를 유지합니다. 해당 별칭마다 `track:"sound"` 한 행을 추가하고 사유와 `ranges` 한 구간을 적습니다. 시작은 배정 구간 안, 끝은 등록된 소리의 마지막 경계인 ms이며 배정 구간 일부가 남아야 합니다. 사용자가 결정할 때까지 누락 구간은 미결입니다.

선택된 balanced 감독이 세션과 Dispatch에 연결돼 있고 방향과 정책이 유효한 진행 중 배정에만 적용합니다. 기준 판, 초안, 조사 파일, 영향을 받는 채택 결과가 없어야 합니다. 성공하면 `narrowed.task`와 원본 판별 `narrowed.sound`를 반환합니다. 이전 배정 범위·제외 사유·시각을 기록하고 재연결 시 `narrowed_at`을 보여 줍니다. 같은 세션·Dispatch·요청을 유지합니다. 변경된 범위만 감독에게 알리고 이전 cursor를 버린 뒤 해당 원본과 남은 조사부터 이어갑니다. 유효한 근거를 유지하고 제한과 겹치는 요청은 다시 발급합니다. 화면과 소리를 함께 요청했다면 화면도 새로 발급합니다. 과거 파일이 남아 있어도 접근 권한은 늘지 않습니다.

소리가 늦게 시작하는 파일도 처음부터 요청한 유효한 구간을 보존합니다. 제외된 소리와 겹친 요청이나 그 요청을 간접 참조한 화면은 근거로 쓸 수 없습니다. Workshop은 `--seen`에서 해당 참조를 빼고 필요한 화면을 다시 발급합니다. `excluded_sound_receipt`가 나오면 현재 범위로 다시 발급한 ID를 씁니다.

조건이 맞지 않아도 유효한 제한은 적용되며 영향을 받는 작업은 `stop_and_cancel`에 나옵니다. `narrowed`가 null이면 그 값으로 재개하지 않습니다. 응답이 유실되면 같은 조건에서 마지막 `limits` 요청을 그대로 보내 현재 범위를 다시 받을 수 있습니다. 만료된 요청은 되살리지 않고 필요하면 기존 취소·재배정 절차를 따릅니다.

### 시간과 사용량

owner의 `workshop task --run ID --budget`은 현재 단계, 열린 배정, 편집 길이와 최초 요청부터 첫 Master 전달 기록까지의 `elapsed_s`를 반환합니다. 전달 전에는 현재까지의 시간입니다. 대기와 재시도를 포함하며 시작을 모르면 `unknown`입니다. `shown_elapsed_s`는 구간 출력을 제외한 단계별 첫 전달 시간입니다. `targets_by_finished_minutes`에서 10분 완성본은 120분, 60분 완성본은 240분 목표·300분 상한을 초 단위 `goal_s`, `limit_s`로 봅니다. `remaining_s`는 상한까지 남은 시간으로 초과 시 음수입니다. 시간 때문에 편집 길이를 자르거나 확인을 생략하지 않습니다.

`goal_remaining_s`는 목표까지, `checkpoint_remaining_s`는 다음 첫 전달(`next_checkpoint`)까지 남은 계획 시간입니다. Pilot·balanced·Master 순으로 10분 편은 15·80·100분, 60분 편은 20·155·210분을 누적 기준으로 삼습니다. 목표 안에 각각 20분과 30분을 대기·복구에 남겼습니다. 음수면 지연 원인과 남은 작업을 바로 확인합니다. 첫 Master 전달 후 다음 단계와 해당 잔여 시간은 null입니다.

`--metrics`는 같은 시간 기준의 `budget`과 배정별 `tasks`를 포함합니다. `all`은 기존과 같이 작업자 배정의 합계입니다. Coordinator의 최초 원본 조사는 `owner_source`에 따로 집계하며 Coordinator의 모델 토큰은 이 명령에 포함되지 않습니다. `source`의 발급 건수·화면 수·모음 수, 트랙별 캐시 적중과 로컬 추출 시간은 모델 전달량과 별개입니다. 과거 발급 화면 수가 없으면 `source_frames_issued`는 `unknown`, 해당 건수는 `unmetered_observations`입니다. `usage`에는 보고된 값만 남깁니다. 토큰과 캐시 읽기를 중복 합산하거나 주간 한도 비율로 환산하지 않습니다.

모델별로 입력, 출력, 캐시 읽기, 캐시 쓰기를 각각 합산합니다. 한 배정이라도 어떤 값을 보고하지 않았으면 그 모델의 해당 항목은 `unknown`입니다. 나머지 값은 그대로 표시합니다. 배정별 보고값은 전체 지표의 `tasks`에서 확인합니다.

`--metrics --compact`는 개별 `tasks`, `events`, `attempts`를 빼고 합계를 보여 줍니다. `referenced_frames`는 같은 원본 표본이라 모음에서 생략한 수입니다. `edit_survey`는 발급 기록이 있는 편집 조사의 `windows`, `pictures`, `sheets`, `segment_frames`, `mix_windows`를 집계합니다. 같은 발급본을 다시 열어도 창 수가 늘지 않습니다. 일반 관찰, 모델이 연 횟수와 과금 토큰은 별도로 봅니다.

두 조회 모두 원본 집계와 `edit_survey`에 `unverified_receipts`를 각각 표시합니다. 발급 기록과 관찰 결과, 집계 수치를 대조합니다. 발급 당시의 파일 정보가 바뀌었거나 기록에 없으면 내용 해시를 비교합니다. 결과가 사라졌거나 경로가 안전하지 않거나 내용이 다르면 로컬 합계에서 빼고 `unverified_receipts`에 더합니다. 비공개 발급 기록 목록 자체를 읽을 수 없으면 이 건수는 `unknown`입니다. 다른 배정의 합계와 모델이 보고한 사용량은 그대로 볼 수 있습니다.

폴더를 발급하기 전에 중단한 것으로 확인된 건은 집계하지 않습니다. 결과 경로가 안전하지 않으면 발급 여부를 확인할 수 없어 준비 기록도 미확인으로 셉니다. 발급 표시가 없는 옛 기록만 있고 폴더가 없으면 발급 전 중단과 발급 후 유실을 구분할 수 없습니다. 이 경우 동일한 자료를 복원하기 전까지 두 건수에서 모두 뺍니다. Pilot 비교와 재사용은 항상 파일 내용을 대조합니다.

## 배정과 채택

`action=assign`에는 새 `id`, `role`, effort를 포함한 `model`, 범위가 명확한 `instructions`가 필요합니다. Film Flow의 역할표를 따릅니다. `sources` 또는 현재 `base`와 대상 `cuts` ID를 씁니다. 원본당 한 줄로 묶습니다. 예를 들어 `{"source":"S001","version":"v1","picture":[[0,6000]],"sound":[[0,6000]]}`입니다. 원본 밀리초로 시작 포함·끝 제외 구간을 적거나 `"all"`을 씁니다. 빠진 트랙은 허용하지 않습니다. `output`에 감독의 새 폴더를 지정합니다. 보조 역할의 기본 폴더는 `packets/ID`입니다. 실제 `session`과 `dispatch`만 적습니다. `user_request`로 예외를 기록하더라도 v8 비교 쌍과 세션 조건은 유지합니다.

| 감독 프로필 | 추가 필드와 범위 |
| --- | --- |
| `pilot` | 모델과 세션이 다른 두 감독에게 각각 `output=pilot/NAME`을 맡깁니다. `pair_id`, 원본과 `common`은 같게 맞추고 `base`는 생략합니다. 둘 다 연결한 뒤 실제 화면 표본과 허용된 간접 소리 근거를 똑같이 제공합니다. |
| `micro` | 승인 1 전 필요할 때만 8~12초 조합본을 새 `pilot/NAME`에 맡깁니다. 보여 준 쌍의 `pair_id`, 기준 감독 세션, 모델과 원본을 유지하고 아래 선택 필드를 씁니다. |
| `balanced` | 승인 1 뒤 선택한 감독의 세션, 새 `revisions/rNN`, `height` 540(기본) 또는 360을 씁니다. 편집 변경마다 새 판을 엽니다. |
| `conform` | 가림을 복구할 때만 최신 판을 `base`로, 영향받은 컷을 `cuts`로 지정해 같은 감독에게 새 판을 맡깁니다. 이야기는 유지합니다. 변경이 없으면 owner가 기존 balanced 판에서 바로 렌더합니다. |

`common`에는 사건 `event`, 동일한 표본 명세 `samples`, 순서대로 정리한 `moments`를 넣습니다. 순간마다 고유 `id`, `S001/v1` 같은 `source_revision`, 정수 `pts`와 `time_base`가 필요합니다. Workshop이 공통 효과 목록의 판을 연결합니다. 연출 방향은 모델과 독립적으로 배정합니다. 교체는 [한쪽 시안 복구](#pilot-repair)를 따릅니다.

- `send:true`일 때만 보냅니다. `action=update`에 `id`, 실제 `session`, `dispatch`, `reported_model`, `reported_effort`, `state`(`assigned`, `running`, `unknown`)를 넣습니다. 확인할 수 없는 설정은 `unknown`으로 남깁니다. 설정이 다르면 보류합니다. `audio_tool`은 [관찰 규칙](COVERAGE.ko.md#evidence) 안에서만 연결합니다. 상태 불명일 때 재전송하지 않습니다. 취소를 확인한 뒤 `action=cancel`에 `id,reason`을 적습니다.
- `survey --edit --compact`로 배정된 `edit.json`을 순서대로 살피고 `observe --edit`로 세부를 대조합니다. [공통 컷 필드](README.ko.md#editjson)와 `contract:"1.5"`, `rev`, `sources`, `sequences`, `music:[]`, 고정된 1080p25 `output`, 선택 필드 `graphics,composites,sfx`에 [1.5 효과 규칙](EFFECTS.ko.md)을 적용합니다. 완료 전에 [등장과 가림](FACES.ko.md)을 확정합니다.
- 실제 작업 종료 뒤 `action=result`에 `id`, `state:"completed"`, `worker_done:true`, 배정 폴더 상대 경로인 `outputs`를 씁니다. 감독의 `edit.json`과 해당하는 [조사 기록](COVERAGE.ko.md#ranges)을 포함합니다. 실패는 `state:"failed"`로 남깁니다. 선택 필드 `usage`는 토큰 수(`input,output,cache_read,cache_write`), `images_delivered`, `inference_ms`, `model_wait_ms`에 0 이상 정수 또는 `"unknown"`을 받습니다. 캐시 생성량은 별도로 남깁니다. 제공사의 입력 집계 기준을 따르고 제공하지 않은 수치는 미상으로 둡니다.
- 감독 결과의 `placements`는 적용 요구와 Pilot 핵심 순간 ID마다 실제 컷 ID를 하나 이상 담은 목록으로 연결합니다. balanced 채택 때 conform 효과의 위치도 포함합니다. 글자, 핀, 얼굴 경계, 빠른 반응과 전환의 세부 확인 구간을 프레임 쌍 목록 `details`로 제안합니다. `adopted:true`를 확인한 뒤 렌더합니다. 채택 근거 `basis`를 보존하세요.
- 감독은 [다섯 필드](#story-handoff)를 배정 폴더의 `handoff.json`에 적습니다. `edit.json`, `story.md`, `handoff.json`과 나머지 필수 파일을 `outputs`에 넣습니다. `action=result`의 `handoff`에는 최신 준비 완료 스냅샷 ID를 넣고 `placements`, `details`는 본문에서 뺍니다. Workshop은 스냅샷과 현재 편집, 인계 파일의 일치 여부와 기존 채택 조건을 확인합니다. 재개할 때는 기존 연출 메모에서 마지막으로 살핀 구간과 남은 판단을 확인합니다. 완료·사용량·승인은 이 파일에서 받지 않습니다.

감독은 인계 전에 [편집본 검수](../docs/delivery.ko.md#story-checks)를 마칩니다. `story.md`에서 예고와 본편 회수, 독백의 근거와 목적, 놓친 연출과 보완을 해당 시각에 연결합니다. 주요 문구마다 역할·항목 ID·편집 시각·동작의 계기를 짧게 남깁니다. `placements`에는 **컷 ID**를 씁니다. 제목 요구는 실제 회차 제목 컷에만 연결합니다. 부제·소제목도 핀 없는 제목 후보로 잡힙니다. `diary`와 `reaction`은 해당 항목을 담은 주 영상 컷에 연결하고 공통 순간 ID도 배치합니다. `story.md`에 독백 화자와 반응의 대상·복귀 시각을 적습니다. 이 메모를 `handoff.json`에 추가하지 않습니다.

1080p에서 두 문구의 연결을 확인할 때는 메인 제목 등장부터 부제 퇴장까지, 도착 소제목 등장부터 핀과 지명을 읽을 때까지를 각각 **하나의** `details` 구간으로 제안합니다. 끝과 시작이 맞닿기만 한 두 구간은 합쳐지지 않습니다. 부제·소제목·회고가 이야기를 잇는 실제 컷은 해당 이야기 요구의 `placements`에도 넣습니다.

<a id="pilot-repair"></a>

### 한쪽 시안 복구

시안에서 자막이 표정을 덮는 등 편집 문제가 발견되면 비교를 멈춥니다. 인계 전에는 열린 배정 안에서 고칩니다. 편집이 유효하고 출력만 실패했다면 [출력 오류 복구](#오류와-복구)를 따릅니다. 아래는 **승인 1 전, `neutral`이 익명 쌍을 만들기 전**에 종료한 `pilot` 한쪽의 편집을 교체할 때만 씁니다.

1. owner가 `workshop task --run ID`에서 원래 요청서와 `tasks[].task`, `state`, `adopted`, `expired`, `edits`와 `pairs`를 대조합니다. 해당 쌍·모델의 첫 배정이 실패로 끝났거나 `completed`와 `adopted:true`로 끝난 뒤 실제 파일에서 문제가 드러난 경우에 한 번만 교체합니다. 성공 기록을 실패로 바꾸지 않습니다. `assigned`·`running`은 기존 작업에 연결하고 `unknown`은 상태를 복구할 때까지 재발송하지 않습니다.
2. 원래 감독과 다른 쪽의 세션이 유지되고 상대 배정이 유효한지 먼저 확인합니다. 같은 Brief에서 `action=assign`, 새 `id`, `role=director`, `profile=pilot`, 새 `output=pilot/NEW`를 지정합니다. `retry_of`에는 **원래 Workshop 배정 ID**를 넣습니다. `pair_id`, `model`과 effort, `sources`의 판·화면·소리 범위, `common`의 사건·순서 있는 순간·표본, 허용 효과를 유지합니다. `instructions`에 해당 시안의 문제 시각과 수정 범위를 적습니다. `base`·`cuts`·`reuse_faces`는 쓰지 않습니다. 재배정이 성립하면 Workshop이 원래 배정과 그 편집을 `pilot_retry`로 만료시킵니다. 파일은 보존합니다.
3. `send:true`일 때만 원래 감독 세션으로 이어서 맡기고 새 ID에 실제 세션과 Dispatch를 `action=update`로 연결합니다. 새 세션이거나 두 후보의 연결이 불확실하면 자료를 열기 전에 멈춥니다. 새 배정에는 상대 배정과 동일한 원본 표본·허용 전사·음량을 추가 관찰분까지 다시 발급합니다. 공통 순간별 PTS가 관찰에 포함돼야 합니다. WAV를 요청하거나 만료한 근거를 복사하거나 상대편 편집을 열람하지 않습니다.
4. 새 편집의 조사와 가림, 최신 스냅샷과 인계를 다시 확인합니다. 실제 `worker_done`과 `action=result` 뒤 `adopted:true`이면 `workshop pilot --run ID --candidate NEW --profile pilot`을 실행합니다. 새 파일의 공통 순간, 효과와 가림을 실제로 확인한 뒤 `kind=output`을 기록합니다. 상대편의 유효한 확인은 유지합니다. 양쪽에 확인된 출력이 한 편씩 있으면 `workshop neutral --run ID --packet PAIR_ID NEW PEER`에 두 폴더의 이름만 씁니다. 두 익명 사본과 `moments.json`을 다시 대조한 뒤 함께 보여 주고 `shown`을 기록합니다.

`2 review`의 `common_evidence_required`나 `output_required`이면 실제 공통 근거와 각 출력 확인을 대조합니다. 종료한 배정에 근거를 끼워 넣지 않습니다. 이미 `pairs`에 있으면 아직 보여 주지 않았어도 같은 쌍을 고칠 수 없습니다. `3 blocked`의 `common_required`·`common_changed`·`retry_limit`, 교체 권한이나 세션 부족도 비교를 보류하고 이유를 알립니다.

기존 작업이 끝난 뒤 사용자가 비교 교체를 요청했거나 원본 변경 등으로 비교 근거가 실제로 만료된 경우에만 새 쌍을 검토합니다. 재시도 때 생긴 `pilot_retry` 기록만으로 한도를 초기화하지 않습니다. 유효한 채택본을 교체하려면 사용자의 요청 원문을 `user_request`에 적습니다. 새 `pair_id`로 양쪽을 다시 맞추며, 한쪽을 자동 선택하거나 `micro`·본편 판으로 대체하지 않습니다. 승인 1 뒤에는 [변경 범위에 따른 재승인](../docs/recovery.ko.md)을 따릅니다.

## 출력 규격

감독의 `snapshot`과 `face-track` 응답은 원본 소리 클립이 배치되지 않은 `unplaced_sound_count`와 해당 구간이 있으면 `unplaced_sound_ms`를 줍니다. 효과음과 실제 음량은 별도로 봅니다. 의도한 쉼인지 확인하고, 필요한 변경은 작업 종료 전에 감독이 결정합니다.

두 시안의 세션을 모두 연결하면 조사를 시작합니다. 진행자가 양쪽 배정의 `listen_status`에서 `ready`를 확인한 뒤 두 감독이 동시에 편집합니다. 각 감독의 `worker_done`이 도착하는 대로 결과를 기록하고 `adopted:true`인 시안부터 출력해 확인합니다. 양쪽 모두 출력 확인을 마쳐야 익명 비교본을 만듭니다.

편집 프레임 구간은 모두 전체 25 fps 시간축에서 시작을 포함하고 끝을 제외합니다. 프록시는 전역 짝수 프레임을 보여 줍니다. 소리, 자막, 가림과 컷 시각은 유지합니다.

| 채택 뒤 owner 명령 | 결과 |
| --- | --- |
| `workshop pilot --run example --candidate cut-a --profile pilot` | 720p25, 보통 45~75초, 최대 90초입니다. 두 후보를 각각 렌더하고 확인합니다. |
| `workshop neutral --run example --packet pair01 cut-a cut-b` | 순서를 섞은 25 fps 사본 두 편, 밀리초 시각표 `moments.json`과 쌍의 `basis`를 받습니다. `receipts/neutral-map-PAIR.json`은 비공개입니다. 보여 주기 전에 양쪽의 같은 순간을 대조합니다. |
| `workshop pilot --run example --candidate mix01 --profile micro` | 별도 렌더 ID를 가진 720p25 조합본입니다. |
| `workshop coverage --run example` | 전편은 빠뜨린 구간 없이 제외 컷까지 조사를 마쳐야 합니다. Pilot은 공통 사건으로 먼저 진행할 수 있습니다. |
| `workshop preview --run example --rev r01 --profile balanced` | 피드백용 전편의 기본은 960×540, 25 fps입니다. 여기서만 `--height 540\|360`과 `--fps 25\|25/2`를 선택합니다. 실제 규격을 알리세요. 편집 프레임 수가 홀수면 `fallback=odd_frame_count`로 25 fps를 유지합니다. |
| `workshop preview --run example --rev r01 --profile conform` | 세부 구간을 확정한 뒤 1280×720 전편과 1920×1080 세부 구간을 모두 25 fps로 렌더하고 함께 확인합니다. |
| `workshop master --run example --rev r01 --attempt a01` | 승인 2 뒤 동결 묶음을 복원하고 `output/film-flow/example/r01/a01/master.mp4`를 1080p25로 만듭니다. 실제 파일을 확인하고 반환된 `basis`를 보존합니다. |

`pilot`과 `preview`에는 프로필 지정이 필수입니다. `detail`과 `master`는 렌더 프로필 값으로 전달하지 않습니다. Workshop은 실제 규격과 동결값에 따라 `private/renders/PLACE/PROFILE/RENDER_ID/preview.mp4`와 해당 `detail/NNNN.mp4`를 따로 보존합니다. 반환된 `path`, `render_id`, `basis`, `details`, `format`, `purpose`를 씁니다. 파일 생성만으로 전달 조건을 충족하지 않습니다.

익명 사본은 영상과 소리를 다시 인코딩하지 않고 식별 메타데이터를 제외해 만듭니다. 전달 전에 두 사본에서 화면과 소리, 핵심 순간의 시각을 함께 확인합니다.

<a id="output-checks"></a>

## owner의 확인

출력 직후, 보여 주기 전에 [실제 파일 검수](../docs/delivery.ko.md#story-checks)를 적용합니다. 예고와 회수, 반응과 여운을 보고 `story.md`와 대조해 `title`은 메인 타이틀이 보인 시각, `kinetic`은 발화 자막이 움직인 시각, `location`은 핀과 지명이 고정된 시각에서 확인합니다. 같은 컷에서도 부제와 소제목, 회고의 등장·정착·퇴장을 따로 봅니다. `checks`는 해당 판에서 확인한 구간만 가리킵니다. [효과음의 근거](EFFECTS.ko.md#sound-evidence)를 구분합니다.

`diary`와 `reaction`은 `method`를 `visual`로 기록합니다. 연결한 컷 안에서 독백 또는 지정 종류가 보이는 실제 프레임과 겹쳐야 합니다. `shake`는 원래 구도인 양끝 프레임을 제외한 움직임이 포함되어야 합니다. `kinetic`은 발화 자막이 실제로 움직이는 프레임에서 확인합니다. 12.5 fps 전편은 겹치는 범위에 전역 짝수 프레임이 있어야 합니다. 동작이 빠지면 전달 전에 같은 판의 전편을 25 fps로 다시 출력하고 확인합니다. 하단 괄호와 정착 뒤 읽을 시간, 강조선의 빈 중심, 화살촉과 원의 대상, 흔들림 전후 구도와 가림을 직접 대조합니다.

두 시안을 실제로 전달하고 `kind=shown`에 `value.pair_id`를 기록하면 owner 응답의 `pilot_metrics`에 해당 쌍의 시간과 사용량이 함께 나옵니다. `requested_at`부터 두 익명 사본이 완성될 때까지가 `pilot_elapsed_s`, 최초 전달 시각 또는 아래 대체 기록 시각까지가 `pilot_shown_elapsed_s`입니다. 두 값 모두 대기를 포함한 초 단위 경과 시간이므로 합치지 않습니다. 같은 쌍을 다시 전달해도 첫 전달 시각을 유지합니다.

`models`는 해당 쌍의 재시도를 포함한 모델별 합계이고 `retries`는 재시도 횟수입니다. 보고가 빠진 항목은 `unknown`입니다. 사용량 화면을 기다리지 않습니다. 상세 내역이 필요하면 전달 뒤 `--metrics`를 조회합니다. 이때 `pilot` 사용량은 모든 비교 쌍의 시도 전체를 포함합니다. 이 조회로 현재 제작 가능 여부를 판단할 수 없습니다.

확인 하나마다 `action=confirm`, 고유 `id`, `kind`, 감독 배정 `task`, 배정 폴더 `place`, 실제 `profile`, 현재 `basis`, `evidence`, `value`를 씁니다. `evidence:[basis]`에는 실제 근거 ID를 넣습니다. `role`만 배정의 원본 관찰 ID 목록을 씁니다. 같은 ID와 내용은 재사용하고, 충돌하면 보류합니다. 확인으로 사용자 결정을 기록할 수 없습니다.

| `kind` | 근거와 `value` |
| --- | --- |
| `role` | 활성 감독의 분석 근거입니다. `workshop task --run example --analysis BASIS`로 로컬에서 살펴보고 [원본 PTS와 트랙 필드](FACES.ko.md)를 씁니다. |
| `manual`, `temporary` | 내부 가림 확인 영상의 근거와 정확한 `role,cut,from_frame,to_frame,mask_id`입니다. 해당 해상도의 모든 프레임을 살핀 뒤에만 확인하고 채택 전에 다시 분석합니다. |
| `details` | 채택된 판의 근거에 `profile:"conform"`을 씁니다. 감독과 사용자 구간을 모아 겹치는 것만 합칩니다. `{"ranges":[[250,325]],"reason":"화면 가장자리의 얼굴"}`처럼 씁니다. 필요한 구간이 없을 때만 이유와 함께 `[]`를 씁니다. 제출하지 않으면 `details_required`입니다. 목록이 바뀌면 새 묶음이 필요합니다. |
| `output` | `pilot`·`micro`·`balanced`·`conform` 렌더 또는 사용자용 구간 출력의 근거에 각각 `render_id`나 `extract_id`와 비어 있지 않은 `checks`를 넣습니다. 1.5.7에서는 [파일별 `story_checks`](#story-output)도 함께 보냅니다. 보여 주기 전에 확인합니다. |
| `shown` | 실제 전달 뒤 쌍, 렌더, 구간 출력 또는 Master의 근거에 새 `delivery_id`와 아래 필드를 넣습니다. |

`checks` 각 항목은 `requirement_id,cut_id,from_frame,to_frame,method,result`를 받습니다. 실제 출력의 해당 컷 안에 있는 구간을 씁니다. 주 영상에서 적용 요구와 Pilot 순간마다 확인합니다. 12.5 fps에서는 확인 구간에 표시된 전역 짝수 프레임을 포함합니다. 확인할 순간이 빠졌으면 25 fps로 다시 출력합니다. 세부 파일은 0부터 시작하는 `detail_index`로 각각 추가합니다. 구간 출력은 모든 조각을 확인합니다. 효과의 실제 구간에서 화면 효과는 `visual`, `sfx`는 `technical`이나 `listening`을 씁니다. 결과는 `verified`, `listen_pending`, `missing` 중 하나입니다. 이야기의 연결과 가독성은 구조 검사와 별도로 판단합니다. 누락된 요구가 있으면 전달을 보류합니다. [큐별 파일 대조와 판정](EFFECTS.ko.md#sound-evidence)에 따라 필수 효과음의 존재와 위치가 확인된 경우에만 믹스 취향 판단을 사용자에게 남길 수 있습니다. 프록시가 건너뛴 프레임까지 가림을 확인하고 1080p 세부 구간과 Master는 동결한 가림과 실제 출력을 대조합니다.

별도 효과 요구가 없는 부제·소제목·회고만 보이는 세부 파일은 해당 컷에 연결한 **이야기 요구 ID**를 `requirement_id`로 씁니다. `detail_index`를 붙이고 `method`는 `visual`로 지정합니다. 해당 파일과 컷에 함께 속한 전역 프레임 중 실제로 본 범위를 기록합니다. 문구 자체의 ID와 동작은 기존 메모에서 구분합니다. 메인 제목이나 고정 핀이 없는 구간에 `title`이나 `location` 확인을 기록하지 않습니다. 적용할 요구가 없으면 확인을 보류하고 허용 범위 안에서 연결 장면을 포함해 세부 구간을 다시 확정합니다. 목록이 달라지면 새 묶음을 확인합니다.

`purpose=full`인 출력을 확인해 `full_ready:true`가 되어야 전편으로 보여 줍니다. 선택 사항인 Audience는 이 조건을 처음 만족한 `balanced` 파일만 새 세션에 한 번 배정합니다. `base`만 지정하고 원본과 컷은 빼고 `observe --preview`를 씁니다. Audience를 기다리지 않고 사용자 의견을 받습니다.

예를 들어 필수 연출이 장소 핀 하나이고 세부 구간도 하나라면 전편과 세부 구간 0에서 각각 확인합니다. 아래 형식의 자리표시자는 실제 근거로 바꿉니다.

```json
{
  "action": "confirm", "id": "cf12", "kind": "output",
  "task": "dir-full", "place": "revisions/r01", "profile": "conform",
  "basis": "<render basis>", "evidence": ["<render basis>"],
  "value": {
    "render_id": "<render ID>",
    "checks": [
      {"requirement_id":"place1","cut_id":"c07","from_frame":250,"to_frame":280,"method":"visual","result":"verified"},
      {"requirement_id":"place1","cut_id":"c07","from_frame":250,"to_frame":280,"method":"visual","result":"verified","detail_index":0}
    ]
  }
}
```

### 전달과 채팅 결정

`shown`의 `value`에는 `delivery_id`와 파일 식별자를 넣습니다. `profile`, `task`, `place`는 최상위에 둡니다. `action=decide`에는 사용자의 실제 말을 `text`에 옮깁니다. 피드백이나 파일만으로 수락을 추정하지 않습니다.

실제 전달 시각을 알면 `value.delivered_at`에 시간대가 있는 ISO 8601 시각을 넣습니다. 파일이 준비된 뒤부터 기록 요청을 접수할 때까지가 유효합니다. `pilot_clock`과 시간 예산의 `shown_clock`은 실제 전달 `delivery`, 시각 생략 시 요청 접수 `receipt`, 이전 기록의 이벤트 종료 `legacy_record`를 구분합니다. `received_at`은 파일 재검사 전의 접수 시각이고 이벤트 `end`에는 재검사 시간이 포함됩니다.

<a id="master-delivery"></a>

익명 쌍과 Master에는 `kind=output` 확인이 없습니다. 각각 실제 사본과 시각표, [최신 Master의 필수 검수](../docs/delivery.ko.md#master-check) 결과를 기존 메모에 남깁니다. 필수 확인 전에는 경로도 전달하지 않습니다. Master를 실제 전달한 뒤에만 `action=confirm`, 새 `id`, `kind=shown`, `profile=master`, 최종 편집의 `task`·`place`, Master가 반환한 `basis`와 `evidence:[basis]`를 씁니다. `value`에는 `rev`, `attempt`와 새 `delivery_id`를 넣습니다. 그 시도를 사용자가 수락한 원문이 있을 때만 아래 승인 3을 기록합니다.

| 전달 대상 | `shown` 필드 | 결정 |
| --- | --- | --- |
| 익명 쌍 | `pair_id`, 프로필 `pilot`입니다. owner 조회 결과에서 공개 이름 `pilot-a.mp4`에 해당하는 배정과 폴더를 찾습니다. 입력 순서로 추정하지 않습니다. | 승인 1은 `decision:"direction"`, `pair_id`, `base_label`과 선택 필드를 씁니다. `output`은 생략합니다. |
| 조합본 | `render_id`, 프로필 `micro`입니다. | 보여 줬다면 승인 1에 최근 `micro_render_id`를 넣습니다. 최종 조합이 다르면 차이를 설명한 사용자 원문 `difference_text`도 넣습니다. |
| 피드백용 전편 또는 사용자용 구간 | balanced는 `render_id`, 구간 출력은 `extract_id`입니다. | 피드백만 받습니다. |
| 전체 승인 묶음 | `render_id`, 프로필 `conform`입니다. | 승인 2는 `decision:"preview"`, `output:"revisions/r01"`과 해당 `render_id`를 씁니다. |
| 최종 파일 | `rev,attempt`, 프로필 `master`와 최종 감독 배정·폴더를 씁니다. | 승인 3은 최근 성공해 전달한 파일의 `decision:"final"`, `output:"r01/a01"`을 씁니다. |

방향 선택과 micro 배정의 `base_label`에는 `pilot-a.mp4` 또는 `pilot-b.mp4`를 씁니다. `elements`는 `caption,kinetic,sfx,zoom,transition,location,diary,reaction`을 두 이름 중 하나와 연결합니다. 생략한 요소는 기준 시안을 따릅니다. `adjustments`는 `caption_size,kinetic_intensity,sfx_density,sfx_level,zoom_intensity,transition_density`에 `lower`, `same`(기본), `higher` 중 하나를 지정합니다. 두 객체 모두 기본은 `{}`입니다. 기준 흐름이 모호하면 그 부분만 묻습니다. 선택된 감독에게 확정한 방향만 줍니다. 반응 강도 변경은 사용자 원문대로 선택된 감독에게 전합니다. `adjustments`에 새 키를 만들지 않습니다.

## 구간 처리

가릴 역할이 없으면 활성 감독이 `workshop snapshot --run example --task dir-a --edit`를, 있으면 `workshop face-track --run example --task dir-a --edit --profile pilot`을 씁니다. 수정 뒤 갱신합니다. 응답이 길면 미결, 분석과 마스크를 담은 `report` 파일명을 줍니다. 감독의 배정 폴더에서 지정된 파일만 엽니다. 초안 구간을 요청할 때는 **스냅샷 ID**를 `basis`에 넣습니다. 역할 확인에 쓰는 분석 근거 ID와 구분하세요.

owner가 `action=extract`에 고유 `id`, `purpose`, `task`, `place`, `profile`, `basis`와 비어 있지 않은 편집 프레임 쌍 목록 `ranges`를 씁니다. 1.5.7에서는 모든 구간 출력을 25 fps로 만듭니다. `balanced` 구간은 `height`와 `fps:"25"`를 함께 지정하거나 둘 다 생략합니다. `25/2`는 피드백용 전편에만 허용합니다. 이전 Run은 원래 판의 구간 규칙을 따릅니다. 반환된 실제 파일 규격을 따르세요. v8에서는 기존 `range` 명령이 차단됩니다. 네 가지 결과는 `private/extracts/PLACE/PURPOSE/ID/`에 `full_ready:false`로 남습니다. Audience, 시간 목표, 승인, Master에서 제외합니다.

- `mask_check`는 배정 해상도와 25 fps로 내부 확인용 제안을 만들고 `2 review`를 반환합니다. 540p 수동 가림을 360p로 바꾸면 `2 review / mask_check_required`가 나올 수 있습니다. 새 높이로 balanced 배정을 만들어 전체 구간을 다시 확인합니다.
- `work_segment`는 승인 1 뒤 확인을 마친 balanced 구간의 내부 조각을 준비합니다.
- `interim`은 활성 balanced 편집 중 사용자가 명시적으로 요청해야 합니다. 먼저 `{"action":"request","id":"rq01","purpose":"interim","text":"<사용자 원문>"}`을 제출한 뒤 반환된 `request_id`를 구간 요청에 더합니다. 해당 범위의 권리, 조사와 가림을 확인하고 `unreviewed` 공백을 알립니다.
- `supplement`는 이미 전달한 25/2 전편의 렌더 근거와 `parent_render_id`를 씁니다. 지정 구간만 같은 해상도와 25 fps로 만듭니다. **전달 전** 반응이 사라졌다면 `--fps 25`로 같은 판의 전편을 다시 렌더합니다. 사용자용 두 종류는 모두 구간 출력 자체의 근거로 `output`을 확인하고 `shown`을 남깁니다.

1.5.7 사용자용 구간에서 효과 요구 ID를 인용하면 그 조각 안에 실제로 효과가 있는 컷·시각과 대조합니다. `interim`은 해당 스냅샷에서, `supplement`는 채택한 요구별 컷과 효과 구간에서 가져옵니다. 해당 효과가 없는 구간의 검수에는 실제로 적용하는 이야기 요구를 씁니다. 구간 확인은 전편 확인이나 승인으로 이어지지 않습니다.

## 오류와 복구

일반 화면 구간이 60프레임을 넘고 FFmpeg가 244로 종료하면 Workshop은 그 구간만 60프레임 이하의 조각으로 나눠 한 번 다시 처리합니다. 별도 장면 합성이나 그림 장식이 겹치면 자동으로 나누지 않습니다. 편집표와 소리 믹스는 그대로 둡니다. 관찰·구간 추출·프리뷰·Master의 `recovered_segments`에 남은 `joins`를 해당 출력에서 대조합니다. `segment_failed`이면 실패한 프레임 범위와 오류를 확인하고 성공한 편집과 출력을 보존합니다. 전체 지표의 `attempts`에서도 Master의 복구 연결점을 볼 수 있습니다.

v8 상태 명령은 JSON 결과와 종료 코드를 함께 읽습니다. `0 ready`는 그 명령 범위에 한합니다. 새 구문 오류는 코드 1입니다. JSON이 없는 사용법 오류를 `review`로 읽지 않습니다. `2 review`는 판단을 보완합니다. `3 blocked`는 거부된 방향 선택을 포함해 범위, 입력, 규격 또는 결정을 바로잡습니다. `4 failed`에는 영구 오류도 포함됩니다. 확인된 일시적 로컬 오류만 원인을 해소하고 배정이 유효할 때 한 번 재시도합니다. `5 unknown`은 중복 작업을 금합니다. 인코딩 재시도에는 새 시도 번호와 유효한 승인 2가 필요합니다. 바뀐 승인 조건을 새 시도로 우회하지 마세요. 새 판을 쓰기 전에 [복구 안내](../docs/recovery.ko.md)를 확인하세요.

<a id="palette-4"></a>

## 계약 1.6

1.6의 targets_by_finished_minutes는 비어 있다. 현재 방향 선택부터 해당 방향의 첫 balanced 전편 전달까지는 preview를 읽는다. reviewed_at은 전달된 파일의 검토 시각이다. 첫 시안 두 편의 전달 목표는 별도로 90분이다.

방향 결정에 시간대를 포함한 사용자 메시지 시각 message_at을 남긴다. 최신 micro 또는 micro가 없을 때 pair의 실제 전달 시각이 기록됐다면 그보다 이를 수 없다. 승인 후 준비된 사건만 병행하고 최종 편집표의 모든 필수 구간을 채택 전에 확인한다. snapshot의 change_set과 joins를 보고 인접 발화까지 고친다. 같은 시각을 함께 열어도 대상마다 checks와 story_checks를 남긴다.

verified의 output_audio에는 target, 파일 index(0부터), id, 별도 전송 허가 decision_ref, 해당 파일 sha256, recipient(진행자 모델과 추론 강도를 공백 하나로 구분)를 보낸다. target.kind별 식별자는 render(place, profile, render_id), extract(extract_id), pair(pair_id), master(rev, attempt)다. 인코딩본 이후 detail 순서, 익명본은 A와 B 순서다. 직접 들은 뒤 output_listening에 target, index, id, heard=true, item(tool_call_ref, response_ref, block_index)을 기록한다. 새 id로 다음 미결을 이어간다. 수신 불명은 보류하고 호스트가 미전달을 확정한 경우에만 재발급한다. 트랙이 없으면 사전에 brief.silent_outputs에 기록한 해당 profile 또는 pair, extract, master의 무음 승인 참조와 silent_decision이 같아야 한다. 미결이 없으면 기존 output 확인을 마치고 전달 직전 delivery_ready에 target과 파일별 screen_refs를 제출한다. 익명 사본과 Master에도 이 절차를 적용한다. 실제 전달 뒤 shown에 value.delivered_at을 반드시 기록한다.

### 팔레트 4

1.6은 인계 최상위 다섯 필드를 유지한다. 각 Beat에 trigger와 intent(각각 표시 가능한 1~120자), intensity(L1 풍경과 여운, L2 일상, L3 반응 강조, L4 예능)를 추가한다. 정적에도 근거를 남긴다. phrases에는 자막 ID를 지정하고 kinetic으로, 강조가 있으면 caption으로도 연결한다. camera는 zoom으로 연결한다. retime에는 kind, cut_id, 시작부터 원속도 복귀 첫 프레임을 포함하는 전역 반열린 frames를 쓴다. 전후와 움직임을 확인한다. 큰 스냅샷 응답은 change_counts, join_count, report를 준다. 반환된 report 경로에서 change_set과 joins를 읽는다. 되돌린 경우에도 직전 스냅샷 또는 같은 세션의 유효한 기준본과 비교해 자동 배치된 자막 위치와 공통 스타일, 인접 컷도 알려 준다. 필수 확인은 유지한다.

방향 결정 시 선택한 시안 또는 일치하는 micro의 style_basis를 기록한다. 혼합 요소를 존중하며 유사한 순간을 대조한다. pair와 balanced의 delivery_ready에는 screen_refs 순서로 direction_reviews를 추가한다. 각 객체에는 실제 파일 시각을 적은 진행자 메모 ID인 pace_ref, reaction_ref, type_camera_ref와 decision=retain이 필요하다. 결함을 먼저 고친다. A와 B는 익명을 유지한다. balanced에는 pilot_match_ref 및 audience_task(같은 렌더와 해시, 완료·채택) 또는 owner_reason(다른 렌더는 later_revision, 미배정은 unavailable, 진행 중은 pending, 만료·취소·실패는 failed, 채택 전 권한 제한은 restricted) 중 하나를 추가한다. 어느 경우든 진행자가 직접 확인한다. 최초 full_ready에만 Audience를 초대하고 늦은 답을 기다리지 않는다. 판단 기록에 자동 채점이나 승인 효력은 없다.

### 1.6 출력 검수 방식

local에서는 대상별 output_status로 파일을 확인한다. 실제 인코딩된 파일별로 대사 경계·동기·무음·피크·연결부와 기준 효과음의 시각 및 형태를 대조한다. 결함이나 기술 근거 누락은 보류한다. 기술 검수만 마쳤다면 output_review에 target, index, sha256, 시각별 note_ref와 heard_all=false를 적는다. Workshop은 트랙 연속성과 디코딩을 확인한다. 실제 전편을 들었을 때만 heard_all=true와 playback_ref를 쓴다. 다른 파일의 검수는 재사용하지 않는다. 승인된 트랙 부재에도 output_listening의 silent_decision이 필요하다. 해당 파일을 청취했다고 기록하지 않는다. output_track_missing이면 필수 소리를 복원한 새 파일을 검수한 뒤 전달한다.

technical=true, reviewed=false, listening_pending=true에서 ready는 다음 검사로 진행할 수 있다는 뜻이다. story_checks에서 listening 대상의 모든 창과 파일 번호를 유지하고 해당 창은 method=technical, result=listen_pending으로 제출한다. 시각 검사와 다른 기술 검사는 그대로 유지한다. checks에서는 효과음 시점과 형태가 확인되고 믹스 취향만 남았을 때만 technical / listen_pending을 쓴다. 청취 완료로 표시하지 않는다. 해당되는 output 확인 뒤 delivery_ready에 screen_refs와 필요한 direction_reviews를 넣는다. 전달 시 미청취 파일 번호를 밝히고 익명 선택·balanced 피드백·conform 승인에 청취 의견을 함께 받는다. 비공개 시안은 공개하지 않는다. 실제 전달 후 shown을 기록한다. 최종 수락에는 최신 Master 전체를 보고 들었다는 사용자 확인이 필요하다. verified 출력은 수신 증명을 유지한다.

output_status에서 같은 해시의 파일에 한해 실패한 시간 측정을 한 번 다시 시도한다. invalid_clock이 계속되면 파일 목록은 제공하고 전달은 보류한다. 사용자가 실제 전달된 최신 Master 전체를 보고 들었다고 확인하면 decide의 decision=final에 실제 메시지 user_ref, watched_all=true, heard_all=true를 넣는다. 사전에 승인된 트랙 부재에만 heard_all="not_applicable"을 쓴다.

## 1.10 전체 프리뷰 리뷰

local + selective의 balanced snapshot 또는 face-track 결과가 길면 report 파일에서 creative_windows를 읽는다. 각 행은 편집본 시작 ms, 끝 직후 ms, 자막 ID 순이다. 속마음을 우선해 최대 30개, 총 5분 이하로 제안한다. 해당 출력과 연결된 시각만 전달한다. 별도 Audience는 기본 생략한다. 피드백을 묶어 영향받은 구간과 연결을 갱신하고 매번 검수한 전체 수정본을 준다. conform 승인과 최신 Master 전체 시청·청취 수락을 유지한다.

수정한 전체 balanced 파일의 첫 shown에서 value.feedback에 이전 전체본의 delivery_id와 묶음의 첫 피드백 message_at(시간대 포함)을 넣는다. 같은 감독 선택에 연결된 다른 place여야 한다. 시각을 모르면 생략한다. invalid_feedback_source이면 실제 전달 ID와 판, 피드백 시각을 확인한다. task --metrics의 preview.revisions는 이전 전달부터 피드백까지의 간격 feedback_wait_s, 피드백부터 재전달까지 elapsed_s, phases와 usage를 회차별로 표시한다. 간격 전체를 실제 시청 시간으로 간주하지 않는다.
