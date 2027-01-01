# 작업 파일과 기록을 보관하는 위치

[English](workspace.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.6.0

원본은 `input/`, 작품별 기록은 `work/film-flow/RUN_ID/`, 납품본은 `output/film-flow/RUN_ID/`에 둡니다. `cache/`에는 다시 만들 수 있는 중간 파일과 별도로 준비한 모델이 함께 있습니다.

**`cache/models/`의 YuNet 모델·라이선스·승인 기록은 보존하세요.** 제작 중에는 다시 내려받지 않습니다. 다른 Mac으로 옮길 때는 [모델 사용 조건](../workshop/FACES.ko.md)을 따릅니다.

<a id="새-작품에서는"></a>
<a id="원본을-다루는-방법"></a>

## 폴더 구조

Film Me 1.6.0은 workflow `v8`, 계약 `1.6`, 엔진 `7`을 쓰며 `mode`가 없습니다. 1.4.0과 1.4.1은 [v7 구조](../workshop/README.ko.md#v14-제작)를 유지합니다.

감독의 배정 폴더(`pilot/NAME/` 또는 `revisions/rNN/`)에 `observations/ID/`, 이야기 메모 `story.md`와 편집판 인계 파일 `handoff.json`을 둡니다. 모음 화면은 해당 관찰의 `sheet.jpg`에, 세부 시각은 `observation.json`에 있습니다. 원본과 편집의 비공개 발급 기록은 Workshop이 관리합니다. 중단한 조사를 이어 갈 때 이 기록이나 결과 폴더를 직접 바꾸지 마세요.

```text
input/                                 읽기 전용 원본
workshop/README.md                     명령과 편집 형식 기준 문서
workshop/kit/                          배포하는 제작 키트와 예시
workshop/renderer/                     오프라인 렌더 VM용 파일
workshop/materials/                    Git에서 제외하는 로컬 소재
media/sfx/vlog/                        새 작품의 기본 로컬 효과음, 추천 ID, 출처와 미리듣기
style/                                 연출 방향과 참고 메모
research/references/                   선택용 참고 관찰 카드
cache/                                 중간 파일과 별도로 준비한 로컬 모델
work/film-flow/RUN_ID/                 작품별 기록과 편집
  brief.md                             지정 원본, 연출 요청과 제한
  run.json                             봉인된 계약과 실행 상태
  sources.json                         원본 ID, 경로와 버전
  observations/                        owner가 처음 요청한 관찰 자료
  moments.md                           관찰한 구간과 공백 기록
  tasks/                               Coordinator 작업 요청 JSON 파일
  packets/                             배정별 메모와 조사 기록
  receipts/                            가린 시안 비교 대조표
  pilot/NAME/                          각 감독의 편집표와 장면 근거
  revisions/r01/                       본편 edit.json, moments.md, coverage.json
  private/observations/                원본 관찰 발급 기록
  private/edit-survey/                 편집 조사 발급 기록
  private/renders/PLACE/PROFILE/ID/    시사본과 선택한 detail/ 파일
  private/extracts/PLACE/PURPOSE/ID/   내부·사용자용 구간 출력
  private/neutral/PAIR/                익명 사본과 공개 시각표
  private/snapshots/                   감독 초안 동결 기록
  private/sfx/                         해당 작품에 허용한 WAV와 목록 사본
output/film-flow/RUN_ID/r01/a01/       번호별 최종 출력 폴더
  master.mp4                           최종 납품 파일
```

작업자가 요청한 표본은 각자 배정받은 출력 폴더의 `observations/`에 저장됩니다. [관찰 결과 읽기](observation.ko.md)에서 반환 경로와 시간 기준을 확인하세요.

<a id="중단된-run-이어-가기"></a>

## 작업을 이어 가려면 무엇을 남겨야 하나요?

`input/`의 원본은 수정, 이동, 이름 변경, 삭제하지 마시고 백업도 직접 관리하세요. 사용 중인 원본이 바뀌면 그 파일을 쓴 컷의 시각, 효과, 캐시, 출력과 이후 결정만 만료되며 무관한 장면은 남습니다. 진행 중인 작품을 원래 owner, 작업공간, 버전, 계약 그대로 이어 가려면 `work/film-flow/RUN_ID/`를 보관해야 합니다. `start` 이전에는 이 폴더에 `brief.md`만 두고 `tasks/`는 그 뒤에 만듭니다. `cache/models/`의 허용된 모델과 고지문은 보관하세요. Workshop은 다시 내려받을 수 없습니다.

완료된 편집, 시사본, 납품본은 덮어쓰지 않습니다. `S001`의 늦게 나온 웃음 장면에서 `r01` 뒤에 여운을 늘려 달라고 요청하면 `revisions/r01/`과 `output/film-flow/RUN_ID/r01/a01/master.mp4`는 보존한 채 `revisions/r02/`와 `r02/a01/master.mp4`를 새로 만듭니다. "같은 촬영분으로 새로 만들어 줘"라고 요청하면 미결 요청이 끝나거나 취소된 뒤 `--restart`로 새 Run ID를 열며 허용된 경로와 기록된 `direction_notes`만 이어 갑니다.

`run.json`을 직접 고치거나 원본을 옮기거나 완료된 폴더를 덮어쓰려 할 때, 또는 계약이 손상되어 알 수 없을 때는 멈추세요. `run.json`의 버전을 고쳐도 작품이 새 계약으로 올라가지 않습니다. 다음 단계로 `input/`을 읽기 전용으로 유지하고 최종 수락까지 `work/film-flow/RUN_ID/`를 보존한 채 채팅에서 재개나 새로 만들기를 요청하십시오.

<a id="재개-전용--계약-1013"></a>
<a id="personal-작업공간"></a>
<a id="만드는-순서"></a>
<a id="역할을-더하거나-바꿀-때"></a>
<a id="멈추는-조건"></a>
<a id="요청을-전달하는-방법"></a>
<a id="렌더-vm의-경계"></a>
<a id="권한과-자료-수명"></a>
<a id="원본을-보호하는-방법"></a>
<a id="이전-run을-재개하는-순서"></a>

## 계약 1.0–1.3 재개 전용

이 절은 v1.4.0 이전에 시작한 기존 Run에만 적용합니다. 계약 1.4와 1.5 작품에는 모드, 경계 기록, 동의 파일, 해제 packet을 만들지 마십시오.

### 실작 허용 기록

기존 Run은 처음 사용한 스킬 버전, owner, 작업공간으로만 재개하며 계약 1.0보다 오래된 Run은 원래 환경에서만 이어 갑니다. 계약 1.0–1.2에는 `mode`가 없으며, 계약 1.3은 기록된 `protected` 또는 `personal` 모드를 바꾸지 않고 유지합니다. 계약 1.2와 계약 1.3 `protected`에서는 사용자가 `private/boundary.json`을 유지하고 모델은 읽거나 쓰지 않으며, `private/guard.json`과 `packets/`가 해제 사본을 관리합니다. 계약 1.3 `personal`에서는 사용자 동의가 `private/personal.json`에 남고 Coordinator는 경로 대신 ID만 적은 제안서를 `work/film-flow/RUN_ID/personal.json`에 씁니다. 두 파일을 서로 덮어쓰거나 `boundary.json`을 만들지 마십시오.

## 함께 읽기

[개인정보와 전송 제한](privacy.ko.md) · [중단된 로컬 작업 복구](recovery.ko.md) · [이전 계약으로 재개하기](legacy.ko.md)
