# Workshop은 영상을 어떻게 만드나요?

[English](architecture.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.6.0

Film Flow가 한 편의 연출과 역할을 정하면 Workshop이 Mac에서 원본을 읽고 편집표대로 합성합니다. Film Me는 workflow `v8`, Workshop 계약 `1.6`, 엔진 `7`을 함께 씁니다.

<a id="네-영역의-책임"></a>
<a id="film-flow와-film-me의-연결"></a>
<a id="작업실을-구성하는-여섯-영역"></a>
<a id="얼굴-가림"></a>
<a id="기능-조회표"></a>

## 모듈과 로컬 도구

| 담당 | 모듈 | 처리 내용 |
|---|---|---|
| 작업 배정과 권한 | `core.py`, `production.py`, `workflow.py` | 최초 계약과 owner를 보존하고 사용 범위, 필수 연출과 담당 세션을 연결합니다. |
| 촬영분 조사 | `library.py`, `samples.py`, `observe.py`, `survey.py`, `coverage.py` | 허용 범위를 나누고 화면과 소리를 따로 캐시합니다. 관찰 근거를 감독의 사용·제외 판단에 연결합니다. |
| 컷과 효과 | `edit.py`, `cadence.py`, `lettering.py`, `effects.py` | 원본 시각을 25 fps 편집 시간축에 맞추고 자막, 장소 핀, 줌, 전환과 허용 효과음을 배치합니다. |
| 편집 화면 표본 | `survey.py`, `edit_samples.py` | 단순한 구간은 선택한 시각만 합성합니다. 장면 전환 등 주변 프레임이 필요하면 조각 전체를 처리합니다. |
| 얼굴 가림 | `face_tracks.py`, `blur.py`, `bridge.py`, FilmVision | 선택 구간만 분석합니다. YuNet 검출 결과를 원본 기준으로 재사용하고, 촬영 구도가 바뀌기 전에 해당 레이어에 마스크를 합성합니다. |
| 렌더와 결정 | `profiles.py`, `render.py`, `compose.py`, `protected.py`, `deliveries.py` | 익명 시안, 피드백용 전편, 승인 묶음과 Master를 구분하고 전달한 파일에 사용자 결정을 연결합니다. |

## 한 컷을 수정하면 어디까지 다시 작업하나요?

1. 같은 감독이 새 편집판에서 허용 범위와 원본 판을 다시 확인합니다. [원본 조사](../workshop/COVERAGE.ko.md)에서 화면과 소리를 따로 대조합니다. 이전 판과 정확히 일치하는 전사는 응답에서 줄여도 현재 관찰 파일에 전문이 남습니다.
2. [얼굴 추적](../workshop/FACES.ko.md)은 이전 채택본에서 이어받은 컷과 같은 배정에서 다시 계산할 필요가 없는 컷을 구분합니다. 구도가 바뀌거나 새로 등장한 얼굴이 있으면 해당 구간을 다시 봅니다.
3. 감독은 새 판의 연결과 소리를 확인하고 편집판 ID, 배치와 세부 구간, 방문과 주요 순간의 기록를 넘깁니다. Coordinator는 해당 판의 결과를 채택한 뒤 출력합니다. 이전 확인 기록과 새 출력에서 직접 본 결과를 구분합니다.

[v1.5.3 업데이트 노트](updates-v1.5.3.ko.md)에서 중단 후 재개 방법과 시간·사용량의 집계 범위를 볼 수 있습니다.

<a id="파일은-어디에-있나요"></a>
<a id="재개-전용--계약-1013"></a>
<a id="새-run-안에서-일어나는-일"></a>
<a id="시안부터-납품본까지-같은-편집"></a>
<a id="승인-1-뒤의-인수인계"></a>

## 저장 위치와 Run 기록

원본은 읽기 전용입니다. `work/film-flow/RUN_ID/` 안의 `run.json`에 배정과 결정을 기록합니다. 폴더마다 지정된 작성자 한 명만 편집합니다.

| 위치 | 내용 |
|---|---|
| `cache/models/` | 로컬 YuNet 모델, 사용 승인 기록과 라이선스 |
| `pilot/NAME/`, `revisions/rNN/` | Run 안의 시안별·편집판별 편집표와 작업 근거 |
| `private/neutral/PAIR/` | Run 안의 익명 사본 두 편과 `moments.json`. 감독 대응표는 `receipts/`에 따로 보관합니다. |
| `private/renders/`, `private/extracts/` | Run 안의 프로필별 출력과 용도별 구간 파일 |
| `output/film-flow/RUN_ID/rNN/aNN/master.mp4` | 승인한 편집판에서 만든 최종 출력 시도 |

<a id="접근-경계"></a>
<a id="직접-그린-그래픽"></a>
<a id="지켜야-할-경계"></a>
<a id="직접-그린-그래픽이-지나가는-길"></a>

## 로컬 처리와 오프라인 VM

기본 자막과 핀, 얼굴 가림, 허용된 효과음은 로컬에서 처리합니다. 별도 TSX·HTML 그래픽만 [오프라인 VM](../workshop/renderer/README.ko.md)에 맡깁니다. VM에 원본을 보내지 않습니다.

자막만 바뀌면 해당 컷과 영향을 받는 연결부를 다시 만듭니다. 원본 판과 검출 설정이 같으면 얼굴을 다시 찾지 않습니다. 원본이 바뀌면 이전 결과와 승인 중 영향을 받는 항목을 만료하고 [복구 절차](recovery.ko.md)를 따릅니다.

[Workshop 명세](../workshop/README.ko.md)에서 명령과 기록 형식을 확인할 수 있습니다.

## 함께 읽기

[Film Me와의 연계](https://github.com/soom-kang/film-flow/blob/v1.6.0/docs/film-me.ko.md) · [엔진과 실행 환경](engines.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)

## 계약 1.6

시작 계약과 장부 양쪽에 소유자·스레드·모델을 연결한다. 원본 계획 판과 출력별 재생 기록은 따로 보존한다. [연동 조건](../workshop/README.ko.md)
