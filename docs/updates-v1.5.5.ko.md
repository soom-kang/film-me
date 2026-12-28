# Film Me v1.5.5 업데이트 노트

2026년 12월 28일 · [English](https://github.com/soom-kang/film-me/blob/v1.5.5/docs/updates-v1.5.5.md) · [Film Flow v1.5.5](https://github.com/soom-kang/film-flow/releases/tag/v1.5.5)

**글자가 나타날 순간과 사라진 뒤 시청자가 볼 장면을 함께 정합니다.** 이번 버전은 기존 Workshop 기능으로 제목, 장소, 대사와 표정의 리듬을 살리는 편집법과 출력 검수 기준을 정리했습니다.

## 장면에 맞춰 움직이는 글자

- 약 20~30초의 예고 뒤 별도 컷에서 메인 타이틀이 올라옵니다. 제목이 사라진 뒤 첫 장면에 새 맥락을 더할 때만 작은 부제가 부드럽게 나타납니다.
- 도착 소제목은 문이 열리거나 길을 돌아서는 동작에 맞춥니다. 소제목이 사라지면 확인된 공개 지명과 핀을 좌상단에 고정합니다.
- 하단 발화 자막은 핵심 구절에 색을 주고 자막 전체를 움직입니다. 뒤늦은 반응에는 글을 걷고 표정을 남깁니다. 풍경 위 회고는 발화와 다른 서식으로 조용히 나타납니다.

움직임이 끝난 뒤 최소 400 ms, 고정 핀과 지명은 최소 800 ms를 확보합니다. 읽을 시간이 모자라면 문구를 줄이거나 장면을 늘립니다.

## 실제 파일에서 확인할 것

제목과 부제, 도착 소제목과 핀은 각각 한 구간에 담아 등장부터 읽고 사라질 때까지 봅니다. 부제·소제목·회고만 담긴 세부 파일은 해당 컷의 이야기 연결 요구로 확인합니다. 발화 자막의 색과 움직임, 다음 표정도 따로 봅니다.

필수 효과음을 직접 듣지 못했다면 허용된 범위에서 실제 출력과 승인 음원의 시각과 고유한 패턴을 대조합니다. 음량 변화만으로 통과시키지 않습니다. 필수 확인이 남으면 전달을 보류합니다.

## 호환성

새 작품은 Film Me와 Film Flow 1.5.5, workflow v8, 계약 1.5, 엔진 7을 함께 씁니다. 이전 작품은 원래 버전과 작업공간에서 재개합니다. 편집 형식과 25 fps 시간축은 그대로입니다.

[연출 가이드](https://github.com/soom-kang/film-me/blob/v1.5.5/docs/creative-direction.ko.md#kinetic-type) · [글자와 효과](https://github.com/soom-kang/film-me/blob/v1.5.5/workshop/EFFECTS.ko.md#kinetic-type) · [출력 검수](https://github.com/soom-kang/film-me/blob/v1.5.5/docs/delivery.ko.md#story-checks)
