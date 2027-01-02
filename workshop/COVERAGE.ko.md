# 계약 1.10의 원본 근거와 전편 조사

새 작품은 [1.10 원본 조사](COVERAGE.ko.md#review-first)를 우선한다. 나머지 1.6 규칙과 기존 작품의 원래 계약을 유지한다.

**로컬 1.10.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. edit.json의 contract는 `1.10`이다. 1.6 규칙보다 [1.10 조사](COVERAGE.ko.md#review-first)를 먼저 적용한다.

[English](COVERAGE.md) · **한국어** · [Workshop 명령](README.ko.md) · [관찰 결과 읽기](../docs/observation.ko.md)

허용된 v8 제작 환경에서 사용합니다. Coordinator가 원본 등록, 사용자 제외, 인계와 집계를 맡습니다. 작업자는 자기 배정에 지정된 파일만 제출합니다. 사용자는 채팅에서 연출을 결정합니다.

<a id="sources"></a>

## 허용한 입력 등록

Coordinator와 두 저장소의 버전을 확인하고, 로컬에서 **파일 전체를 읽을 수 있는 원본**만 Film Me 루트에서 지정합니다. 비교할 사건이 정해졌다면 그 파일부터 지정합니다. 파일 일부만 읽을 수 있다면 허용된 별도 파일을 요청합니다. 자료가 들어오거나 사용자가 제외할 때까지 그 입력은 미결입니다.

```bash
.venv/bin/python -m workshop start --workflow v8 --run example input/event input/trip
.venv/bin/python -m workshop list --run example
```

Workshop은 요청 항목을 먼저 미결로 남깁니다. 각 파일을 로컬에서 끝까지 읽어 해시를 구하고, 읽기 전후의 파일과 경로가 같은지, 트랙 정보를 읽은 뒤에도 같은 파일인지 확인합니다. 원본 판이 확정돼야 배정할 수 있습니다. 파일 사이에는 Run 잠금을 풀어 조사할 수 있게 합니다. 복구 후 `start --run example PATH`로 해당 경로를 다시 엽니다. 경로 없이 재연결하면 미결 항목이 유지됩니다.

- `inputs.sources`에는 별칭, 버전과 `tracks`가 있습니다. 원본에 있는 `picture`와 `sound` 트랙별로 `time_base`, `first_pts`, 끝 직후의 `end_pts`가 있습니다. 사진은 `picture.photo_id`를 씁니다. 원본 경로와 내용 해시는 로컬에만 둡니다.
- `inputs.ask`와 `inputs.failures`에는 `id`와 `reason`이 있습니다. 한 번도 등록되지 않은 미결 항목은 `F…` 별칭을 받습니다. 길이를 몰라도 분모에 남고, 복구되면 해당 항목을 실제 트랙으로 교체합니다.
- 관찰과 배정 전에 사용자 제한을 적용합니다. `limits` 작업은 제한 목록 전체를 교체합니다. 각 원본 항목에 비어 있지 않은 `reason`을 적습니다. 확인된 입력은 `S001` 같은 원본 ID를 쓰고, 미결 항목 전체를 뺄 때는 발급된 미결 ID를 씁니다. 등록한 원본에서 `"track":"picture"`나 `"track":"sound"`는 한 트랙만 제한합니다. `track`을 생략하면 둘 다 제한합니다. 전체 길이는 `ranges`를 생략하고, 부분 제외는 비어 있지 않은 원본 ms의 시작 포함·끝 제외 구간 쌍을 씁니다. 배정마다 화면과 소리 허용 범위는 따로 제한합니다.
- 감독이 `drop`을 선택해도 관찰 근거와 현재 원본 판이 필요합니다. 사용자가 명시적으로 제외한 범위만 조사 대상에서 빠집니다.

<a id="first-audio-only"></a>

### 이 작품의 두 번째 소리 트랙 제외

1.5.7에서 감독을 고른 뒤 사용자가 원본 판을 지정해 두 번째 소리를 제외한 경우에만 진행자가 별도 `action=limits`에 `first_audio_only={run,sources,text}`를 넣습니다. 현재 Run ID, 중복 없는 원본 판 목록과 사용자 원문입니다. 기존 `sources,models,external`은 그대로 두고 `narrow_task`는 함께 쓰지 않습니다. 현재 판에 소리 트랙이 두 개이고 등록된 첫 트랙 번호가 1이어야 합니다. 응답의 `first_audio_only` 목록을 대조합니다.

제외는 이 작품과 진행자, 원본 판과 내용 해시에 묶여 이후 일반 제한 변경에도 유지됩니다. 새 판에는 이어지지 않습니다. 목록을 바꾸거나 제외를 철회하려면 해당 작업을 멈추고 재결정합니다. 화면과 원본은 유지합니다. 나머지 복수 트랙 파일은 계속 차단합니다. 청취 및 전송은 별도 허락과 아래 연결이 있어야 합니다.

<a id="listening"></a>

## 팔레트 3의 청취와 구간 결정

1.5.7로 시작한 작품에 적용합니다. 1.5.6과 이전 버전에는 아래 동작과 필드를 보내지 않습니다. 모든 구간은 끝을 포함하지 않습니다. 원본 별칭과 판은 `source` 하나로 적습니다. 요청·참조 ID는 Workshop 이름 규칙을 따르는 로컬 식별자입니다. 원본, 응답 본문, 파일 경로, 전사문은 넣지 않습니다.

1. 진행자는 실제 수신자·목적·원본 판·트랙·범위에 대한 현재 사용자의 허용과, 해당 세션에서 소리를 반환하고 응답 근거를 대조할 수 있는 도구를 확인합니다. 먼저 허용된 Scout 한 명, 좁은 추가 조사에는 Close look을 씁니다. 전편 확대 후 선택된 `balanced` 감독도 자기 배정에서 직접 들을 수 있습니다. owner 최초 관찰, 시안·조합본, Opus에는 WAV를 주지 않습니다. Audience는 시사본만 봅니다. 한 제공사에 준 허락을 다른 역할·제공사에 옮기지 않습니다.
2. 진행자의 `task --run ID --file FILE`에서 `action=update`에 실제 `id, session, reported_model, reported_effort`를 연결합니다. 원본 청취에는 `audio_tool`과 `audio_scope={decision_ref,purpose,sources}`를 함께 적습니다. `purpose=source_listening`입니다. 각 항목은 `{source,stream,sound}`입니다. `stream`은 등록 응답의 `tracks.sound.stream` 정수입니다. `sound`는 기존 소리 배정 안의 `all` 또는 밀리초 구간 목록입니다. 촬영 시각 공유는 별도 `capture_scope={decision_ref,sources}`이며 `sources`는 허용한 판들의 문자열 목록입니다. 두 범위 모두 기본값은 공유 안 함입니다. 허락이 끝나면 해당 범위를 `null`로 철회합니다. `unknown`이면 접근을 일시 중지합니다. 상태를 `running`으로 바꾼 뒤에도 자동으로 복구되지 않습니다. 같은 세션과 모델을 확인하고 같은 범위를 다시 연결하세요. 청취에는 원래 도구도 함께 지정합니다. 같은 배정의 철회된 범위 재개, 도구 교체나 확대는 허용하지 않습니다. 이미 채택한 자료 제한은 `limits`에 반영합니다.
3. 청취자는 `observe --run ID --task TASK --source ALIAS --from-ms START --to-ms END --no-picture --sound --audio`를 사용합니다. 원본별 처음부터 30초 이하 인접 창을 듣고 말 경계만 필요한 만큼 겹칩니다. 빈 전사와 현장음도 포함합니다. `survey`로 WAV를 요청하거나 편집 소리로 대체하지 않습니다. 첫 스트림만 표현할 수 있어 복수 소리 스트림이 대상이면 `blocked / audio_stream_scope`입니다. 소리 없는 자료는 화면만 조사합니다.
4. 진행자가 허용된 도구 원 응답에서 해당 세션의 호출, 실제 오디오 블록, 발급 관찰과 원본 PTS를 직접 대조합니다. 이 기능을 갖춘 호스트 연결은 확인 필요입니다. 대조 수단이 없거나 작업자의 전언·WAV·경로만 있으면 등록을 보내지 않고 `blocked / audio_return_unavailable`로 보고합니다. 진행자가 대조한 경우에만 `action=listen_returns`의 `id,task,items`를 보냅니다. 각 항목은 `{evidence_id,response_ref,tool_call_ref,block_index,start_pts,end_pts}`입니다. 블록 번호는 0부터 셉니다. 한 블록당 고유한 응답 참조 하나를 쓰고, 실제로 일치한 발급 범위만 기록합니다. 진행자, 시각, 세션, 도구, 결정 참조는 장부에서 정합니다. 같은 요청의 재접수는 원래 결과를 돌려줍니다. 다른 내용에 같은 요청·참조·세션 내 호출 블록을 쓰면 `return_conflict`입니다. 등록은 담당 진행자의 대조 기록입니다. Workshop이 외부 수신이나 이해를 증명하지 않습니다.
5. 배정의 `moments.md`에 `### NOTE_ID` 독립 제목과 비어 있지 않은 단락으로 시각·질문·대답·웃음·여운·불명을 적습니다. `coverage.json`의 `method=heard` 행에 `return_refs` 목록과 `note_ref`를 추가하고 두 파일을 제출합니다. 같은 원본·트랙의 해당 행 `evidence`와 연결된 반환과 선언 구간의 교집합에서 `unverified`를 뺍니다. `reviewed`, 전사, 음량, WAV 발급만으로는 청취량이 늘지 않습니다.
6. 양쪽 시안 연결 후 편집 지시 전, 전편 조사 완료와 누락 복구 후에 진행자가 `action=listen_status,task=TASK`로 조회합니다. 시안만 요청한 경우 공통 배정, 최초부터 전편이거나 전편으로 확대하면 현행 원본 전체에서 사용자 제외만 뺍니다. 유효한 채택 기록에 현재 열린 선택 감독의 청취 초안만 더합니다. 조회로 채택하지 않습니다. `ready` 뒤 편집을 시작합니다. `review / listen_required`는 `pending`에 있는 PTS만 복구합니다. `blocked / audio_unavailable`이면 허락·도구·배정을 해결합니다. 한 표본도 임의로 버리지 않습니다. [끝소리 처리](BALANCED.ko.md#sound-tails)에서 시작만 바꾸는 재시도는 한 번입니다. 사용자 제외와 갱신 없이는 범위를 줄이지 않습니다.
7. 감독은 명시적인 `decisions`의 `range_id,decision,reason`에 필요하면 `start_pts,end_pts`를 함께 적습니다. `keep` 또는 `drop`은 허용된 관찰 범위 안에 둡니다. 생략하면 유효 행 전체입니다. 같은 판의 같은 위치에서 판단이 어긋나면 `decision_conflict`, 판단이 없으면 `decision_required`로 보완합니다. 다음 판의 판단은 명시한 부분에만 앞섭니다. 관찰자 메모를 복제하지 않습니다. 인계 전 전량 청취와 전편 감독 판단을 각각 충족하고 채택 후 `coverage --run ID`로 원본까지 확인합니다. `--compact`는 진행 조회입니다.

<a id="scout-audio"></a>

### Gemini Scout 원음 응답 대조

이 프로젝트의 `.agents/plugins.json`과 `.agents/plugins/filmme`는 프로젝트 가상 환경에서 `workshop/scout_audio.py`를 stdio로 실행하도록 설정한다. 전역 설정과 네트워크 서버는 사용하지 않는다. 버전 1.5.7의 Gemini Helium Scout 전용이다.

**현재 호스트의 제한** · Orca 1.4.327과 Antigravity CLI 1.6.5 조합의 실제 배정에서는 서버가 시작된 뒤 도구가 나타났다. 일반 `audio` 블록에서는 참조 텍스트만 도착했고, WAV를 담은 `resource`는 호스트가 `Resource offloaded` 파일 참조로 바꿨다. 둘 다 미청취다. 같은 조건에서 원음을 다시 보내지 않는다. 도구가 보이거나 서버에 전송 기록이 있어도 직접 반환 지원을 확인하기 전에는 이 경로를 열지 않는다.

1. Film Flow 진행자는 같은 작품에서 해당 수신자와 구간을 허용한 결정을 확인한다. 새 배정에 Run ID를 포함하고 도구 목록에서 `film_me_listen`을 확인한다. 시험 청취는 하지 않는다. 실제 Orca 연결과 모델을 확인한 뒤 기존 `update`에 `audio_tool=film_me_listen`과 `audio_scope`를 함께 보낸다. 로컬 Orca의 프로젝트 색인에서 이 Run의 검색 결과 중 현재 Scout 세션과 일치하는 Gemini 대화가 하나여야 한다. 실패하면 배정과 색인을 확인하고 전송을 보류한다.
2. Scout는 위의 소리 전용 `observe`가 발급한 관찰마다 도구에 `run`, `task`, `evidence_id`만 보낸다. 호스트가 별도로 요구하는 `toolSummary`에는 원본 별칭과 목적만 쓴다. MCP가 제공한 대화 ID와 배정, 실제 원본 판, 허용 범위 및 WAV가 모두 일치해야 한다. 0번 블록에 `type=resource`와 실제 `audio/wav` 본문을 함께 넣고 1번에 텍스트 참조를 넣는다. URI는 로컬 식별자다. 같은 관찰을 다시 보내지 않는다. 소리가 들리지 않거나 참조만 보이면 즉시 중단한다.
3. 진행자는 `private/scout-audio/<evidence_id>.json`의 응답 메타데이터와 실제 세션의 해당 도구 호출·결과를 함께 대조한다. `item`의 참조는 그 응답과 호출을 구별하는 로컬 ID다. `sent_at`은 stdio 쓰기 완료만 뜻한다. 수신 누락, 오류, 대조 불가 또는 청취 근거 누락은 보류한다. 일치한 항목만 기존 `listen_returns`에 넣고 청취자에게 참조를 돌려준다. 해당 근거와 청취자 인계가 채택되기 전에는 편집을 열지 않는다. 중단되면 기존 배정 상태와 전송 여부부터 확인한다.

<a id="evidence"></a>

## 관찰 근거 발급

작업자는 실제로 연결된 세션에서 명령을 실행합니다. 원본 6초의 화면과 소리가 모두 허용된 경우의 예입니다.

```bash
.venv/bin/python -m workshop observe --run example --task scout01 --source S001 --from-ms 0 --to-ms 6000 --fps 2 --sound --transcribe
```

허용된 트랙만 요청합니다. 요청당 30초·48장 이내, 1–24 fps입니다. 소리만 요청할 때는 `--no-picture --sound`를 씁니다. 사진은 `"picture":"all"`로 배정하고 0ms부터 요청합니다. 금지된 소리는 음량, 전사, 음원 모두 요청하지 않습니다. WAV는 해당 세션에 확인된 `audio_tool`이 있어야 `--sound --audio`로 요청할 수 있습니다. 최초 owner, 시안 작업자와 Opus는 WAV를 받지 않습니다.

응답의 상대 `path` 아래에 표시된 파일만 열고, 원본 관찰에서 받은 실제 `evidence_id`를 적습니다. `picture.frames[].at_pts`는 표본의 원본 PTS이며 사진은 null입니다. 이미지·음량·전사 생성만으로 재생이나 청취를 확인할 수 없습니다. 실제로 열어 본 표본과 미확인 범위를 구분합니다. 대화와 반응은 직전 상황부터 말끝과 여운까지 연속 구간을 살핍니다. 안정된 풍경은 앞·중간·끝과 전후 사건, 소리 변화를 봅니다. 사진은 사건과의 관계를 확인하고, 영상이 무음인지 판단할 때는 실제 트랙 유무를 확인합니다.

두 시안은 같은 쌍과 공통 입력에 두 세션이 연결된 뒤 관찰합니다. 추가 관찰도 양쪽에 똑같이 제공합니다. 공통 사건의 각 순간은 해당 트랙 시계와 PTS가 유효한 관찰 구간에 들어가야 합니다. 사진은 `1/1000`에서 PTS 0을 씁니다. 전사가 실패했다면 원인을 해결한 뒤 양쪽에 다시 제공합니다. 익명 비교 전에 실제 자료가 일치하는지 대조합니다. 원본 내용과 판, 구간, 설정, 제한이 일치하면 한 작성자가 로컬 표본을 준비합니다. 배정과 권한을 다시 확인한 뒤 각 폴더에 별도 사본과 ID를 발급합니다. 상대 요청과 경로, 재사용 여부는 작업자에게 전달하지 않습니다. 편집본이나 시사본 관찰은 원본 근거로 쓸 수 없습니다.

### 모음 화면과 이어 보기

1.5.7 시안의 소리 없는 화면 관찰에서 한쪽만 `--overview`로 받았을 때도 원본 판, 시간 구간, fps, 모든 표본의 순서·시각·PTS와 PNG 내용이 같아야 합니다. Workshop은 각 발급 키를 대조하고 개별 PNG에서 메모리로 구성한 모음이 상대편의 실제 `sheet.jpg`와 바이트 단위로 일치하는 경우에만 두 표시 방식을 같은 자료로 처리합니다. 형식 차이가 있는 창에 발급 방식이 여러 개 섞여 있거나 대조할 수 없으면 비교를 보류합니다. 기존 발급본과 기록은 변경하지 않습니다. 소리·전사 또는 소리와 함께 요청한 화면에는 이 처리를 적용하지 않습니다.

v8에서 `observe`에 `--overview`를 붙이면 해당 창의 표본을 순서와 시각이 표시된 `picture.sheet` 한 장으로 봅니다. 원본 PNG와 `observation.json`은 같은 `path`에 둡니다. 소리 요약에는 1초 묶음별 100ms RMS 최댓값과 요청한 전사의 문장 시각·본문이 들어갑니다. 컷 양쪽과 표정, 말끝, 가림과 작은 글씨는 개별 화면과 상세 단어 시각을 확인합니다. 로컬 OpenCV나 NumPy가 없으면 일반 `observe`를 씁니다.

배정된 작업자는 `workshop survey --run ID --task TASK`에 아래 대상 하나를 지정합니다.

- `--assigned`는 명시적으로 배정된 원본만 배정 순서로 살핍니다. 기준 편집판만으로 원본 범위가 늘지 않습니다. 요청한 트랙이 없는 원본은 첫 페이지의 `skipped`에 나옵니다. 발급 도중 중단된 첫 페이지의 오류 응답에서도 확인합니다. 모든 원본이 빠지면 `survey_stopped`와 함께 전체 제외 목록이 나옵니다. 필요한 자료가 빠졌다면 미결로 알립니다.
- `--sources ALIAS ...`는 명시한 원본별로 배정된 트랙의 전체 허용 구간을 차례로 다룹니다. 중복 ID는 받지 않습니다. 더 좁은 구간은 `observe --source`를 씁니다. 화면과 소리를 독립적으로 나누며 소리 경계는 허용 범위 안에서 2ms 겹칩니다.
- `--edit --from-ms START --to-ms END`는 감독이 맡은 편집의 연속 구간입니다. 전체 확인은 0ms부터 시작합니다. 가능한 경우 실제 출력의 구간 경계에서 나눕니다.
- 공통 옵션은 `--fps`(기본 1), `--sound`, `--no-picture`, `--transcribe`입니다. 마지막 둘은 `--sound`가 필요합니다. WAV, 최초 owner 관찰과 Audience는 `survey` 대상에서 빠집니다. 창당 30초·48장 한도와 시안의 동일 표본 규칙을 유지합니다.
- `--compact`는 공통 `columns`와 창마다 배열 하나를 돌려줍니다. `picture`가 숫자이고 `referenced`보다 크면 배정 폴더의 `observations/<id>/sheet.jpg`를 엽니다. 같은 폴더의 `observation.json`에서 정확한 시각과 개별 화면, 참조, 상세 음량과 요청한 전사를 찾습니다. 원본의 `id`는 근거 ID이고 편집의 `id`는 폴더 이름입니다. 축약 응답에서도 트랙 상태와 `shortfall_pts`를 확인합니다.

응답의 `windows`에는 최대 12개 창이 있습니다. `next_offset`이 null이면 끝입니다. 이어갈 때 같은 인자에 `--cursor`로 응답의 `cursor`, `--offset`으로 `next_offset`을 넣습니다. 발급 중 멈추면 원인과 `interval_ms`를 확인합니다. `unknown`은 기존 요청 상태부터 확인하고 `survey_changed`는 배정과 조사 조건을 다시 확인합니다. 복구 후에도 권한과 조건이 유효하면 이번 페이지의 `completed` 경로를 먼저 살피고 0부터 센 `offset`에서 잇습니다. 앞선 결과를 받지 못했다면 `page_offset`에서 페이지를 다시 엽니다. 같은 작업의 같은 원본·편집 조사 요청은 권한·파일·기존 발급 근거와 해당 편집 스냅샷을 다시 대조해 돌려줍니다. 전사 실패는 고친 뒤 다시 요청할 수 있습니다.

발급 기록과 결과 폴더가 함께 있는 건만 Pilot 비교와 사용량 집계에 반영합니다. 폴더 이동 전에 중단되면 같은 창을 다시 요청합니다. 이동 직후 중단되면 Workshop이 파일을 대조하고 기록을 확정합니다. 이전 방식의 기록만 남은 건은 다시 만든 관찰 내용과 파일의 해시가 모두 일치할 때만 복원합니다. 확정한 결과가 사라졌거나 내용이 다르면 확인이 필요합니다. 발급 기록을 직접 지우거나 교체하지 않습니다.

선택된 balanced 감독만 원본 화면 `survey` 또는 `observe --source`와 `--overview`에 `--seen ID ...`(이번 배정에서 직접 본 서로 다른 화면 근거 1~48개), `--changes`(세션·모델·연출·정책·높이가 같은 최신 채택 balanced `base`의 `samples` 구간)를 붙일 수 있습니다. 직접 본 자료만 참조합니다. 원본 판·실제 PTS·PNG 내용이 모두 같은 화면만 모음에서 뺍니다. 새 창에 PNG는 모두 남습니다. `picture.references`는 이전 ID별로 새 창의 화면 번호를 1부터 기록합니다. 모두 일치하면 모음은 없습니다. 불분명한 곳과 연결부는 개별 화면을 다시 봅니다. 참조한 구간도 지금의 근거 ID와 사용·제외 판단을 기록합니다.

`--changes`는 실제 화면 표본 시각으로 이전 근거를 좁힌 뒤 파일을 대조합니다. 색인이 없는 기존 판에는 발급 기록과 대조한 관찰 시각을 씁니다. 색인만으로 같은 표본이라고 판단하지 않습니다.

`survey --edit`는 창 안에서 초당 1~24개 표본 시각마다 그 시각 또는 그 직후의 첫 25 fps 프레임을 고릅니다. 단순 구간은 선택한 프레임에 현재 구도·가림·자막을 적용하고 복잡한 구간은 조각 전체를 처리합니다. `segment_frames`는 캐시 적중분을 포함해 표본 추출 전 조각이 나타내는 프레임 수입니다. `--sound`로 인코딩 전 믹스(`mix_pcm`)를 조사합니다. 인코딩 결과와 직접 청취 여부는 따로 확인합니다. 상세 대조에는 `observe --edit`를 쓰고 실제 출력도 별도로 확인합니다.

선택된 감독은 새로 허용된 balanced 관찰의 `picture.content_id`와 원본 `sound.content_id`를 자신이 이미 살핀 자료와 트랙별로 비교할 수 있습니다. 일치하는 표본만 이전 판단을 참조하고 지금 받은 ID와 실제 확인 범위를 적습니다. 편집 화면은 현재 가림이 적용됐거나 가림 요청이 없을 때만 비교합니다. 표본 일치로 사이 프레임이나 소리, 실제 출력까지 확인하지 않습니다. 만료된 폴더를 열지 않습니다.

`phase:page_check`는 창 발급 뒤 페이지를 반환하기 전의 오류입니다. `completed`와 첫 페이지의 `skipped`를 보관합니다. `source_unreadable` 등 일시적인 오류를 고치고 권한과 조건이 같으면 `page_offset`부터 다시 엽니다.

창 발급이나 페이지 확인 중 `source_changed`가 발생하면 원본 목록이 갱신되기 전에도 `replan_required:true`가 적용됩니다. 이 표시가 있으면 Workshop은 `completed`를 빈 목록으로 돌려주고 완료한 창 수를 `completed_count`에 남깁니다. 기존 `cursor`를 버리고 배정·제한과 현재 판을 다시 확인합니다.

### 편집 전에 끝소리 확인

원본 `sound.shortfall_pts`는 요청 범위에서 실제 반환 구간을 뺀 PTS 목록입니다. `tail_ms`는 응답에만 표시하므로 이전 시안과 비교할 때 발급 기록이나 표본 지문이 바뀌지 않습니다.

모음이나 조사에서 소리를 일부 받았지만 기록된 끝에 도달하지 못하면 `sound.tail_ms`에 누락된 원본 구간이 나옵니다. 시작 시각은 밀리초 단위로 내리고 끝 시각은 올립니다. 이웃 창의 `shortfall_pts`를 대조한 뒤 허용 범위 안에서 시작점을 바꿔 `--no-picture --sound`로 한 번 더 확인합니다. 표본이 전혀 없으면 마지막 유효 시각을 알 수 없습니다. `edit.json`이나 `coverage.json`을 쓰기 전에 실제 누락 구간과 밀리초로 표시한 범위의 차이를 owner에게 알립니다. 끝점이 같아도 무음이나 제외 허락으로 해석하지 않습니다. 사용자가 결정한 뒤 [끝소리 처리 절차](BALANCED.ko.md#sound-tails)를 따릅니다.

### 같은 자료를 다시 볼 때

Workshop은 페이지 시작과 반환 직전에 전체 배정을 검사합니다. 매 창에서 세션과 배정, 제한을 확인하고 원본 목록과 해당 편집표의 바이트를 대조합니다. 같은 페이지에서 일치하는 내용만 해석 결과를 재사용합니다. 캐시를 쓸 때도 요청한 원본, 기준 판의 원본과 현재 편집의 의존 파일을 확인합니다.

선택된 balanced 감독은 직접 살핀 자료를 다시 볼 때 `survey --compact`에 `--compare`를 붙일 수 있습니다. `picture_content_id` 열에는 값이 없으면 null이 들어가며 원본 소리에 지문이 있으면 `sound.content_id`도 표시합니다. 같은 감독이 최근 채택한 `base`에서 구간 전체를 조사했고 전사가 같으면 `transcript.same_as`에 이전 근거 ID, `segment_count`에 문장 수가 나옵니다. Workshop이 발급 기록·원본 판·구간·소리 지문·문구를 대조합니다.

새 전사, 변경분, 일부만 확인한 구간, 소리가 누락된 창, 색인이 없는 구간은 본문을 표시합니다. 이전에 함께 발급한 화면을 현재 배정에서 볼 수 없어도 본문을 표시합니다. 현재 `observation.json`에는 요청한 결과를 그대로 남깁니다. 모호하면 열어서 확인하고 현재 근거 ID와 실제로 살핀 범위를 기록합니다. 표시 옵션은 발급과 cursor에 영향을 주지 않습니다.

<a id="ranges"></a>

## 구간과 감독 판단 인계

전사된 말이 없는 구간도 전경, 이동 방향, 손동작, 빛의 변화와 현장음의 시작·끝을 살핍니다. 뒤늦은 반응이나 다음 장소를 이해할 단서가 있는 구간은 앞뒤와 함께 [장면 메모](../style/MOMENT.ko.md)에 연결합니다. 근거가 되는 실제 관찰과 감독이 쓸 회고 문장을 구분합니다. 기존 트랙별 조사 범위와 기록 형식은 유지합니다.

한 원본 판의 같은 트랙을 직접 살펴보고 연속된 전체 구간에 같은 판단을 내렸다면 `coverage.json`의 선택 배열 `reviewed`를 쓸 수 있습니다. 각 행은 새 `range_id`, `track`, 이 배정의 실제 `evidence` ID 목록입니다. 본편 감독은 `decision`과 `reason`을 함께 추가할 수 있습니다. `ranges`는 비어 있어도 둡니다. Workshop이 원본 판과 시각을 대조해 화면은 표본 창, 소리는 실제 `source_pts`만 합칩니다. 떨어진 구간은 `disjoint_review`로 보류합니다. 일부만 확인한 창, 서로 다른 판단, 직접 청취나 미확인 구간에는 아래 상세 형식을 씁니다.

Scout와 Close look은 자기 `packets/NAME/` 아래에 `coverage.json`을 씁니다. 승인 1 뒤 선택된 본편 감독도 빠진 구간을 관찰할 수 있습니다. 작업 결과의 `outputs`에 `coverage.json`을 넣습니다. 감독만 배정받은 편집판의 `coverage.json`에 판단을 추가하고, `outputs`에 편집표와 `moments.md`도 함께 넣습니다. 같은 ID와 판단 사유를 메모에 남깁니다. 작성자가 작업을 마친 뒤에 인계합니다. Coordinator는 담당 감독에게 필요한 구간 ID만 전해 다른 작업자 폴더를 열지 않고도 이어가게 합니다.

감독이 화면 6초를 살펴본 경우의 형식입니다. 예시의 자리표시자를 실제 발급 ID로 바꾸고 원본 트랙의 시각 단위를 씁니다.

```json
{
  "ranges": [
    {
      "range_id": "scene01-picture",
      "source": "S001/v1",
      "track": "picture",
      "time_base": "1/1000",
      "start_pts": 0,
      "end_pts": 6000,
      "method": "samples",
      "evidence": ["<evidence_id>"],
      "unverified": []
    }
  ],
  "decisions": [
    {"range_id": "scene01-picture", "decision": "keep", "reason": "대화 뒤의 반응까지 보여 준다."}
  ]
}
```

- `ranges`는 필수입니다. 새 관찰마다 Run에서 쓰지 않은 `range_id`를 씁니다. 감독 판단만 추가할 때는 `"ranges":[]`와 자기 배정 안에서 채택된 관찰의 ID를 씁니다. `decisions`는 선택이며 각 항목에는 `keep` 또는 `drop`과 비어 있지 않은 `reason`이 필요합니다.
- `picture`와 `sound`는 별도 행으로 적습니다. 시각은 해당 트랙의 정수 `[start_pts,end_pts)`입니다. 사진은 시각 필드 세 개를 빼고 실제 ID로 `"photo_id":"S001/v1"`을 적습니다. `unverified`에는 같은 PTS 단위로 미확인 구간 쌍을 적습니다. 확인하지 못한 사진은 행을 생략해 미결로 둡니다.
- `evidence`에는 해당 배정에서 받은 원본 관찰 ID를 씁니다. 미확인 부분을 뺀 나머지가 배정 트랙과 발급한 근거의 합집합 안에 있어야 합니다. 후속 관찰로 공백을 채우되 기존 기록은 보존합니다.

| 트랙 | `method` | 판단 근거 |
| --- | --- | --- |
| 화면 | `samples` | 실제로 살펴본 화면 표본 |
| 소리 | `indirect` | 음량과 허용된 전사로 판단 가능 |
| 소리 | `heard` | 허용된 도구로 실제 청취함. 발급된 WAV 근거가 필요 |
| 소리 | `listen_required` | 의미를 판단하려면 청취가 필요하며 허용된 경로가 있음. `reason` 필수, 근거 목록은 비어도 됨 |
| 소리 | `unavailable` | 필요한 소리나 허용 경로가 없음. `reason` 필수, 근거 목록은 비어도 됨 |
| 소리 | `mix` | 사용자에게 믹스 취향 판단만 남음. `mix_checks`에 구간 표시 |

필수 청취 미결은 해당 구간의 유효한 청취 기록과 감독 판단으로 해소합니다. 파일·음량·전사만으로 `heard`를 적지 않습니다. `sound.source_pts`에는 실제 추출한 구간이 나오며 요청보다 짧을 수 있습니다. 필요한 소리 트랙 자체가 없으면 `unavailable`에 `no_stream` 관찰 근거와 빈 `unverified` 목록을 적고 시각 필드를 생략합니다. 그 외 무음 영상은 화면만 조사합니다.

<a id="report"></a>

## Owner가 집계를 읽는 법

`coverage --run ID --compact`는 채택 기록과 원본 목록으로 건수, `pending_by_reason`, `mix_count`, `progress_only:true`, `verified:false`를 돌려줍니다. 원본 파일을 열거나 작업을 갱신하거나 내용을 검증하지 않습니다. 기록이 모두 갖춰져도 `2 review`와 `coverage_verification_required`가 나오며 차단 사유가 있으면 `3 blocked`입니다. 미결 구간 확인과 인계에는 전체 명령을 씁니다.

```bash
.venv/bin/python -m workshop coverage --run example
```

`pending`에서 빠진 원본 구간, 사진 ID 또는 미결 별칭을 확인합니다. 원본 판과 트랙별로 관찰 시작·끝에서 겹침을 나눠 한 번씩만 셉니다. `total_ranges = completed_ranges + pending_ranges`이며 `blocked_ranges`는 미결에 포함됩니다. 내용 대조가 필요했다면 `hashing`에 읽은 바이트와 소요 시간이 ms로 남습니다.

| 종료 코드 | 다음 행동 |
| --- | --- |
| `0 ready` | 허용한 입력마다 관찰과 감독 판단이 있습니다. 이야기, 연출, 가림, 권리, 실제 출력은 따로 확인합니다 |
| `2 review` | 남은 관찰, 필수 청취 또는 감독 판단만 보완합니다 |
| `3 blocked` | 빠진 자료, 접근 권한, 원본 변경이나 필수 소리 문제부터 해결합니다. 유효한 입력이 없으면 완료할 수 없습니다 |

시안은 비교 사건만 조사하고 먼저 진행할 수 있습니다. 진행 중인 감독의 초안은 내부 조각이나 사용자가 명시적으로 요청한 참고본에 한해 실제 보이는 층, 오버레이, 소리와 자막 발화를 대조합니다. 전체 미조사 범위를 표시하고, 초안만으로 전편 조사나 전달을 확정하지 않습니다.

전편 조사 완료 직전에 감독이 쓰지 않기로 한 자료까지 허용 입력 전체의 내용을 다시 대조합니다. 다른 인계 때는 해당 결과에 쓰인 원본을 대조합니다. `source_changed`이면 새 판의 권한·배정·관찰과 의존 결정을 다시 확인합니다. 읽기 실패만으로 교체됐다고 판단하지 않습니다. 검사는 그 시점의 내용만 확인하므로 두 검사 사이에 바뀌었다가 복원된 내용은 감지하지 못할 수 있습니다.

## 이전 계약과 출시 근거

1.4의 메타데이터 기반 원본 판독과 더 오래된 보호 계약의 기록을 각각 원래 계약으로 유지합니다. Run 버전을 고치거나 승인을 복사하지 않습니다. 호환성을 확인할 때 판독 필드와 거부 조건을 허용된 원기록과 대조합니다. 실제 재개는 최초 owner가 원래 설치본과 작업공간에서만 확인합니다. 각각의 버전, 환경, 확인 시각과 결과를 구분해 기록합니다. 정적 대조만 했다면 실제 재개는 미확인이며 호환성 인수는 보류합니다.

## 계약 1.6

brief의 listening_scope는 pilot 또는 film으로 유지한다. listening_policy 기본값은 selective이며 명시한 full은 전량이다. 승인 범위 전체에 samples와 로컬 전사·음량 관찰(indirect 또는 mix)을 먼저 확보한다. 전사 실패는 복구나 명시 제외가 필요하다. 빈 전사는 사건 전체로 확대한다.

owner의 listening_plan은 id, task(감독), revision(최초 0), events를 받는다. 사건은 id, links, parts와 선택적 expand 사유다. 각 부분은 source(판 포함), stream, time_base, start_pts, end_pts, kind(candidate, risk, exclude), reason과 선택적 quiet를 갖는다. 사건순으로 허용 원음 전체를 겹침 없이 적는다. 대상이 없으면 no_audio_reason을 기록한다. 공통 사건과 연결 문맥을 두 Pilot에 동일하게 등록한다. 말끝·반응·예고에 양끝 3초를 더하고 계속되는 대화는 수동으로 넓힌다. 사건별 나머지가 30초 이하면 전부, 길면 삼등분해 각 10초를 듣는다. 의미를 발견하면 expand를 남기고 연결 사건도 다시 판단한다. 후보 편집 후 edit에 현재 edit.json의 SHA-256을 넣어 다시 제출한다. 최종 사용분과 제외 표본이 바뀌면 listen_status에서 미결을 확인한다.

listening_batch는 id, task(청취자), plans(감독 배정 ID별 basis), event를 받는다. 양쪽의 동일 사건을 묶는다. windows의 from_ms, to_ms로 순서대로 발급하며 실제 절단은 정수 PTS다. 한 묶음 최대 12창, 각 30초 이하다. 등록 후 미청취분은 registered_pending에서 기존 참조로 보완한다. listen_returns의 동일 요청은 재발송하지 않는다. 채택 전 Scout 보고는 완료에 포함하지 않는다. quota에 task와 state=waiting, 알 때만 resume_at을 적고 원래 신호를 받은 뒤 state=resumed로 복구한다. 대기 중 재조회·계정 전환·자동 재발송을 금지한다.

선택 필드 quiet는 불리언이다. 연결된 대화는 관련 사건이 모두 준비된 뒤 편집한다. 방향 선택 후 선택 청취에서는 별개로 준비된 사건부터 편집할 수 있다. 일시 중단 중 활성 청취 권한이 없는 미결 구간은 보류한다. 현재 묶음은 같은 ID와 내용으로만 복구한다. 교체한 묶음의 ID는 다시 쓸 수 없다.

### 1.6 로컬 원본 검토

source_mode=local에서는 위 직접 청취 절차 대신 다음을 따른다. listening_scope, 허용 범위 전체의 분석, 원본 판, 제한, 판단 기록, 두 Pilot의 공통 사건과 연결 관계를 유지한다. 원음 권한이나 청취 묶음을 발급하지 않는다. 근거가 충분한 장면은 candidate, 불명확한 대사·억양·웃음·동시 발화·반응 시점이나 중요한 소리 단서는 risk로 분류한다. 전사와 음량만으로 감정을 단정하지 않는다. 빈 전사나 확장한 사건도 확인한다. selective는 위험 사건과 연결 대화 전체, full은 범위 내 모든 사건을 편집 전에 확인한다. 전량 청취나 verified 요청을 임의로 줄이지 않는다.

listen_status는 mode, analyzed_ms, verified_heard_ms(로컬은 0), reviewed_events, events와 local_playback_required인 pending 사건 ID를 반환한다. ready는 편집 준비 상태다. 사용자가 해당 사건의 모든 부분을 로컬에서 직접 들었다고 확인하면 진행자가 source_review에 task, 현재 계획의 basis와 비어 있지 않은 items를 제출한다. 각 항목에는 event, user_ref(실제 메시지 ID), note_ref(시각별 판단 메모), heard_all=true를 적는다. 두 감독에게는 공통 사실만 전달한다. 같은 검토 범위와 제한일 때만 재사용한다. 채택 전 미결을 해소한다. selective 본편 초안에 한해 독립적으로 준비된 사건을 먼저 편집할 수 있다. 로컬 검토를 heard로 기록하거나 확인을 꾸며내지 않는다. 확인할 수 없으면 관련 사건을 보류한다. verified는 기존 묶음과 반환 대조를 유지한다.

로컬 본편 계획 등록 전에는 coverage가 listening_plan_required로 표시한다. 개정해도 위험 구간을 유지한다. 한 Pilot이 채택된 뒤 공통 계획을 변경하면 common_plan_frozen으로 보류한다. 작은 촬영에서 local 모드로 Scout 없이 시작하면 두 Pilot 감독이 같은 허용 표본을 각자 조사해 첫 listening_plan 전에 coverage.json에 기록하고 제출할 때 outputs에 포함한다. 기록은 해당 배정에서만 쓴다. verified 모드에서는 한쪽 채택 후에도 listening_batch에 두 Pilot의 ID와 basis를 모두 넣는다. 채택본을 고정하고 작업 중인 감독에게 필요한 미청취 구간만 요청한다.

local Pilot과 micro 보고에는 ranges에 samples, indirect, mix를 쓰거나 판단 없는 reviewed를 쓴다. 이야기 근거로는 발급된 관찰 ID를 쓴다. 개인 보고로 청취나 양쪽 공통 표본 대조를 대신할 수 없다. balanced에서는 선택된 감독이 해당 판의 조사 기록을 포함하고 판단과 메모도 제출한다. 미제출 관찰에 의존하는 동안 장부 집계에는 draft_analysis가 표시된다. 현재 배정은 listen_status로 확인한다. verified 계획 또는 배정 밖의 미조사 범위에는 허용된 Scout나 Close look의 보고를 먼저 채택한다. analysis_required가 뜨면 권한을 넓히지 않고 해당 계획을 보류한다.

local selective에서 애매한 부분만 화면·단어 시각·100ms 음량으로 다시 살핀다. 원본 요약의 timing_cues에는 가능한 경우 peak_ms, peak_word_ms, word_overlap_ms, rise_ms, pauses_ms(최대 두 곳), words_per_s가 나온다. 허용된 소리에 --sound --transcribe를 사용한다. 단어 시각의 겹침은 동시 발화의 증거가 아니며 모든 수치는 타이밍 후보로만 쓴다. 전사가 비었지만 장면의 의미가 말에 의존하지 않고 부수적인 소리로 판단할 근거가 충분할 때만 최초 등록 전 사건에 context_ref를 적는다. 근거와 이유가 있는 시각별 공통 관찰 메모를 참조한다. 전사 실패, 명시한 risk, 확장 또는 full에는 쓰지 않는다. 말뜻·억양·핵심 소리가 여전히 모호하면 risk로 표시하고 연결 대화까지 묶어 실제 청취를 요청한다. 독립적으로 확인된 표정과 행동은 적극적으로 연출한다.

1.6에서는 해당 원본의 첫 계획 전에 감독 선택 전이라도 위 first_audio_only 제한을 기록할 수 있다. 사용자가 명시적으로 두 번째 트랙을 제외한 판만 추가한다. 제한 변경이나 대화 재분할 후에도 허용 범위에 남은 기존 위험 사건과 답변을 같은 연결 그룹에 유지한다. linked_context_required이면 빠진 연결을 복구한다.

<a id="direction-first"></a>
## 연출 중심 조사

계약 1.7에서 원본이 local + selective일 때만 위 전수 조사 규정보다 이 절이 우선한다. 최초 Brief 범위, 실제 출력 검토, 제한과 버전 연결을 유지한다. full 또는 verified 원본 요청은 1.6의 근거 요건을 지킨다.

1. 조합 시안은 같은 쌍과 세션의 위험 구간 및 연결 기록을 유지한다. 전편 요청도 Pilot과 micro는 연결 맥락을 포함한 배정 범위로 시작한다. 첫 적합한 비교 사건을 찾으면 탐색을 끝낸다. common.samples와 common.moments를 유지한다. 두 감독에게 같은 common을 준다. range_ids에는 채택한 Scout 또는 Close look 구간 ID, owner_refs에는 최초 owner 관찰 ID 앞에 owner-를 붙여 중복 없이 적는다. 허용한 트랙과 구간만 쓴다. owner 근거를 story에서 참조할 때는 접두사를 붙인 ID 뒤에 -picture 또는 -sound를 붙인다. 비공개 보고서를 복사하지 않는다. 각 배정 화면 구간에는 표본이 필요하고 두 시안의 추가 관찰도 일치해야 한다.
2. listening_plan과 revision 순서를 유지한다. 관련 원음 부분만 실제 시계와 links로 적는다. 부분끼리 겹치지 않게 하고 각각에 음량이나 전사 관찰을 겹쳐 둔다. 계획한 원음이 없으면 events=[]와 no_audio_reason을 보낸다. 사용하는 원음은 모두 사건에 포함하고 사용하는 각 화면 원본에 편집과 겹치는 표본을 둔다. 편집 digest와 준비 확인은 유지한다. 미사용 구간을 전부 전사하거나 사건으로 분할할 필요는 없다.
3. 한 차례 더 살펴도 모호하면 연결 대화를 빼거나 그룹 내 모든 사건에 original_ref로 로컬 메모 ID를 적는다. 재생 순서대로 부분을 적는다. 전체 그룹을 빼거나 각 부분을 동기 1배속 단일 화면과 원음으로 끊김 없이 잇는다. 음소거, 재생 속도 변경, 반복, 자막, 독백, 반응 그래픽, 강조 글자, 오버레이와 장면 합성를 넣지 않는다. 제목·컷·효과음으로 의미를 단정하지 않는다. 이외의 위험 사건은 실제 청취한다. original_events는 보존 정책이며 청취 증명이 아니다. sampled_ms와 analyzed_ms는 관찰한 원음 범위를 중복 없이 센다. 로컬 verified_heard_ms는 0이다.
4. 선택 뒤 남은 파일을 한 번 살핀다. coverage.json의 reviewed에 track, range_id, evidence, decision, reason을 적거나 채택한 Scout 구간에 decisions를 붙인다. 선택 감독은 현재 입력 권한 안에서 기존 owner- ID를 evidence에 재사용할 수 있다. 새 range_id를 쓴다. 표본별 keep 또는 drop을 남기고 허용 파일마다 대표 화면 하나 이상을 포함한다. 소리만 허용되면 소리 표본을 쓴다. moments.md를 유지한다. 필수 미결은 보류하고 대표 판단 누락 시 전편 채택을 막는다. 미조사 길이를 검토 완료로 세지 않는다.
5. analysis_required이면 빠진 표본을 확보한다. used_outside_scope이면 허용 범위 안에서 사용한 원음을 사건에 넣는다. linked_context_required이면 연결을 복원한다. original_exchange_required 또는 unconfirmed_caption이면 동기본을 복구하거나 대화 전체를 빼거나 실제 검토한다. 수정본 digest를 다시 연결한다. 권한을 넓히거나 청취를 꾸미지 않는다. 가림, 실제 출력 확인과 세 번의 결정을 유지한다.

<a id="review-first"></a>
## 1.10 사람의 리뷰 우선

신규 local + selective에서 이 절을 먼저 적용하고 나머지는 1.7 연출 중심 조사를 따른다. full과 verified 범위는 유지한다.

- 현재 그룹의 survey --sources 또는 --assigned에 --representative --compact를 붙인다. 1fps 화면 전용이며 허용 길이 30초 이하는 중앙 한 곳, 초과는 세 등분한 각 중앙을 최대 1초씩 살핀다. 제외 구간을 건너지 않는다. 소리만 허용된 파일은 --no-picture --sound로 각 최대 3초를 살핀다. 전사·편집과 함께 쓸 수 없다. 특정 장면이나 최초 owner는 좁은 observe를 쓴다. 선택 뒤 나머지 파일의 대표 판단을 마친다.
- 의무 자료 확보와 구분해 선택 재조사에는 observe --source에 --revisit EVENT와 --reason cut 또는 --reason quote를 반드시 붙인다. 같은 사건 ID는 작품 전체 1회, 최대 10초, 감독 선택 전 합산 2회, 이후 수정 포함 5회다. 추출 시작 전 차감하며 실패도 포함한다. task --metrics의 revisits로 확인한다. 상한에 도달하면 기존 자료로 연출한다.
- 감정·의도만 추론할 때 연결된 모든 candidate 사건에 creative_ref로 로컬 메모 ID를 적는다. original_ref, context_ref, expand와 혼용하지 않는다. 위험 사건은 실제 검토한다. original_ref와 같은 동기·순서·무음 금지 조건에서 줌, 반응 및 창작 자막을 허용한다. 이 구간에는 발언 자막, 일반 의성어, 독백, 제목, 오버레이, 장식, 합성, 다른 원음, 효과음을 겹치지 않는다. creative_events는 청취 증명이 아니다. 실제 청취를 거쳐 인용할 때는 새 계획에서 creative_ref를 빼고 위험 근거를 연결한다.
