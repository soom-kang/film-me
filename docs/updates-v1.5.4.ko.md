# Film Me v1.5.4 업데이트 노트

2026년 12월 28일 · [English](https://github.com/soom-kang/film-me/blob/v1.5.4/docs/updates-v1.5.4.md) · [Film Flow v1.5.4](https://github.com/soom-kang/film-flow/releases/tag/v1.5.4)

**대화가 멈춘 뒤의 표정과 풍경도 이야기의 일부로 편집합니다.** 새 브이로그의 기획부터 납품까지 같은 기준을 쓰도록 편집 가이드와 Workshop 명세를 맞췄습니다.

## 편집표에 담는 이야기

- 본편을 구성한 뒤 약 20~30초의 예고를 고릅니다. 제목은 따로 띄우고, 예고에서 생긴 궁금증은 본편에서 풀어 줍니다.
- 실제 발화는 하단 `captions[]`에 소리와 연결합니다. 영상이나 사용자의 기억에 근거한 1인칭 회고는 왼쪽 위 `titles[]`에 `pin:false`와 별도 서식을 둡니다. `story.md`에 근거와 시각을 남기고 제목·지명과 겹치지 않게 합니다.
- 웃음이 터지기 전의 단서와 뒤의 반응을 함께 살립니다. 강조 자막, 글자 움직임, 줌, 효과음은 타이밍을 정해 쓰고 이동과 풍경에는 글이 사라진 뒤에도 둘러볼 시간을 남깁니다.

## 전달 전 확인

감독은 편집본을 순서대로 살피고 Coordinator는 실제 전달 파일에서 예고, 이야기, 효과, 호흡, 여행 분위기를 확인합니다. 문제가 있으면 같은 감독에게 시각과 사유를 돌려주고 수정한 구간과 앞뒤를 다시 봅니다.

필수 효과음은 해당 파일에서 소리와 시점을 확인합니다. 직접 들은 범위와 기술적으로 대조한 범위를 구분합니다. 최종본은 승인 2의 동결본과 최신 성공 `master.mp4`를 대조한 뒤 경로를 알립니다.

## 적용 범위

새 작품은 Film Me와 Film Flow 1.5.4, workflow v8, 계약 1.5, 엔진 7로 시작합니다. 기존 작품은 원래 버전에서 이어 갑니다. 편집 형식과 25 fps 시간축은 그대로입니다. 배경음악 추가, 영상 프레임 고정, 자유 배속은 지원하지 않습니다.

[연출 가이드](https://github.com/soom-kang/film-me/blob/v1.5.4/docs/creative-direction.ko.md) · [자막과 효과](https://github.com/soom-kang/film-me/blob/v1.5.4/workshop/EFFECTS.ko.md) · [전달 전 검수](https://github.com/soom-kang/film-me/blob/v1.5.4/docs/delivery.ko.md#story-checks)
