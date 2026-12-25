# 아홉 단계에서 만드는 파일

[English](workflow.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

<a id="항구-이야기"></a>
<a id="한-번의-요청"></a>
<a id="시안-두-편"></a>
<a id="파도-소리를-남긴-편집"></a>
<a id="등대-하나"></a>
<a id="전체-시사본"></a>
<a id="최종-납품본"></a>
<a id="순서별-작업"></a>
<a id="감독-선정"></a>
<a id="촬영분-규모에-따른-분기"></a>
<a id="그래픽과-장면-합성이-들어가는-자리"></a>
<a id="뒤로-돌아갈-때"></a>
<a id="재개-전용--계약-1013"></a>
<a id="단계별-작업"></a>
<a id="관찰과-비교"></a>
<a id="그래픽과-변경"></a>

Film Me `1.4.1`(workflow `v7`, Workshop 계약 `1.4`, 엔진 `6`)은 작업 파일을 네 폴더로 나누어 남깁니다. 원본은 `input/`이나 이 Run의 `assets/`에 읽기 전용으로 유지되며, 다시 만들 수 있는 중간 파일은 `cache/`에 보관합니다. 기록과 편집안, 비공개 시사본은 `work/film-flow/RUN_ID/`에 남고, 최종 파일은 `output/film-flow/RUN_ID/`에 출력됩니다. 아홉 단계는 파일이 바뀌는 지점을 구분하며, 단계마다 새 세션을 열지는 않습니다.

![감독이 moments.md를 토대로 이야기를 정하고 edit.json을 쓰면 Workshop이 master.mp4를 출력합니다.](figures/workflow.ko.svg)

[크게 보기](figures/workflow.ko.svg) · [HTML 원본](figures/workflow.ko.html)

## 단계별 입력과 결과

사용자는 채팅에서 경로와 제한, 세 번의 승인만 전하며, 명령을 실행하거나 JSON을 고치지 않습니다. Coordinator가 Workshop을 실행하고 결과를 채택하며, `work/film-flow/RUN_ID/` 안의 배정 폴더마다 작성자를 한 명으로 유지합니다.

| 단계 | 입력 | 남는 파일과 상태 |
| --- | --- | --- |
| 1 Brief | 채팅 경로, 연출 목표, 제한 | 관찰 전에 적용할 제한을 담은 `brief.md` |
| 2 Ingest | 지정 원본 경로 | `sources.json`에 원본 ID와 버전을 기록하고 응답에 제외 수량을 표시 |
| 3 Discover | `observe --source` | `observations/` 아래의 `observation.json`과 표본, 확인한 구간과 공백을 적은 `moments.md` |
| 4 Story | `brief.md`, `moments.md` | 지정 Director의 `story.md` 또는 중립 사실 자료 |
| 5 Pilot | 이야기 또는 중립 사실 | `pilot/A`(비교 시 `pilot/B` 포함)의 `edit.json`, 채택 결과, `private/renders/pilot/A/preview.mp4`, 두 시안을 비교할 때만 쓰는 비공개 `receipts/` 대조표, 승인 1 |
| 6 Edit | 시안 방향, 전체 촬영분 | `revisions/r01`의 초안 `edit.json`(`observe --edit`) |
| 7 Polish | `revisions/r01`의 첫 편집본 | 완성된 `edit.json`, 채택 결과, `private/renders/revisions/r01/preview.mp4` |
| 8 Review | 채택된 전체 시사본 | 해당 시사본의 승인 2 또는 채팅 수정 요청 |
| 9 Master | 승인된 편집안, 추가 모델 작업 없음 | `output/film-flow/RUN_ID/r01/a01/master.mp4`, 승인 3 |

Workshop은 계약과 작업, 결정을 `run.json`에 기록합니다. `observe`가 반환하는 `path`의 기준은 작업자에게 배정된 출력 폴더입니다. owner가 처음 관찰할 때는 Run 루트가 기준입니다. 응답에 명시된 파일만 엽니다.

## 늦게 나온 웃음을 한 박자 더 보여 주려면

한 사람이 "이제 갈까?"라고 묻고 상대가 잠시 뒤 웃는 가상 장면을 예로 듭니다. 촬영분이 적고 감독을 아직 정하지 않았다면 Coordinator가 `S001`의 `[10000, 14000)` ms 구간을 `12 fps`로 살피고, 말투를 추정하지 않은 채 전사 내용과 화면 표정을 구분해 `moments.md`에 `pilot_only`로 남깁니다. 두 후보는 같은 구간과 간접 음향 자료를 함께 배정받은 뒤 `pilot/A`와 `pilot/B`에 각자 `edit.json`을 작성합니다. Coordinator는 두 결과를 모두 채택한 뒤 각 `preview.mp4`를 렌더하고, `receipts/neutral-map-compare1.json`은 비공개로 둔 채 이름을 가린 사본만 채팅에 보여 줍니다.

승인 1 뒤 선택된 Director가 이 4초 구간을 정상 속도로 `revisions/r01`의 `[2000, 6000)` ms에 배치하면, Coordinator가 `private/renders/revisions/r01/preview.mp4`를 렌더합니다. `r01` 승인 뒤 반응을 더 길게 보여 달라고 요청해도 `revisions/r01`은 그대로 고정됩니다. Coordinator는 `revisions/r01`을 바탕으로 `revisions/r02`를 열어 승인 2를 다시 받고, 기본으로 `output/film-flow/RUN_ID/r02/a01/master.mp4`를 출력하며 자막 파일, 챕터, 짧은 버전은 요청이 있을 때만 추가합니다.

## 편집을 고칠 때와 출력만 다시 할 때

시작 조건이 맞지 않거나 필수 촬영분이 빠졌거나 필수 장면과 효과의 근거가 부족하거나 결과가 채택되지 않으면, Coordinator는 렌더 전에 멈춥니다. 이때 `brief.md`와 이전 파일은 보존하고 늦게 도착한 결과는 제외하며, 이미 렌더한 폴더는 고정합니다. 원본이 바뀌면 그 원본에 의존한 시각, 효과, 캐시, 출력, 승인만 만료되며, 다시 확인하는 작업은 `Pilot`이나 전체 시사본부터 시작합니다.

채팅에서 수정을 요청하면 Coordinator가 새 편집안을 열어 승인 2를 다시 진행하고, 연출 방향이 바뀌면 승인 1로 돌아갑니다. 최종 출력이 실패하거나 수락 전에 파일이 바뀌면 Coordinator가 원인을 해결한 뒤 한 번씩만 쓰는 시도 번호 `a02`로 다시 출력합니다. Coordinator는 정확한 파일 경로를 알리고 아무도 그 파일을 보지 않았다면 그 사실을 밝힙니다. 채팅에서 해당 최종본을 수락하면 제작이 끝납니다. 시청 증명은 요구하지 않습니다.

## 함께 읽기

[첫 요청부터 최종본까지](https://github.com/soom-kang/film-flow/blob/main/docs/workflow.ko.md) · [촬영분 열기](ingest.ko.md) · [편집과 시간 좌표](editing.ko.md) · [납품과 수락](delivery.ko.md)
