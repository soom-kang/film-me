# Film Me v1.5.6 업데이트 노트

2026년 12월 28일 · [English](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/updates-v1.5.6.md) · [Film Flow v1.5.6](https://github.com/soom-kang/film-flow/releases/tag/v1.5.6)

**두 시안부터 독백은 하단 중앙에, 리액션은 표정과 손짓이 바뀌는 순간에 보여 줍니다.**

## 독백과 대사

- 주 영상 컷의 `diary[]`에 독백을 쓰면 일반 자막 자리에 `( 자막내용 )` 형식으로 표시합니다. 두 줄이어도 괄호는 한 쌍입니다. 발화 자막, 제목, 지명 핀과 시간을 나눕니다.
- 실제 발화 자막에는 `kick`과 `bounce`를 추가했습니다. 핵심 구절을 강조하고 자막 전체를 움직일 수 있습니다.

## 리액션과 줌

- `reactions[]`의 `shake`로 화면을 짧게 흔들고 `impact`로 강조선을 그립니다. `arrow`와 `ring`은 물건이나 동작을 짚어 줍니다.
- 흔들림은 기존 줌 구도 안에서 시작해 원래 구도로 돌아옵니다. 얼굴 가림과 실제 출력에 같은 구도를 적용하고 자막과 핀은 제자리에 둡니다.

## 출력 확인과 호환성

독백과 리액션을 각각 선택하고, 해당 컷의 실제 표시 구간에서 확인합니다. 키네틱 자막은 글자가 움직이는 순간을 포함해 살펴봅니다. 시안과 구간 출력은 25 fps입니다. 피드백용 `balanced` 전편에서만 12.5 fps를 선택할 수 있습니다.

새 작품은 Film Me와 Film Flow 1.5.6, workflow v8, 계약 1.5, 엔진 7을 함께 씁니다. 기존 작품은 시작 당시의 버전과 효과 목록, 작업공간을 유지합니다.

[편집 필드](https://github.com/soom-kang/film-me/blob/v1.5.6/workshop/EFFECTS.ko.md#cut-accents) · [연출 기준](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/creative-direction.ko.md#diary) · [출력 검수](https://github.com/soom-kang/film-me/blob/v1.5.6/docs/delivery.ko.md#story-checks)
