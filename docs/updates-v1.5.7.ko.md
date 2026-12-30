# Film Me v1.5.7 업데이트 노트

2026년 12월 30일 · [English](https://github.com/soom-kang/film-me/blob/v1.5.7/docs/updates-v1.5.7.md) · [Film Flow v1.5.7](https://github.com/soom-kang/film-flow/releases/tag/v1.5.7)

**편집 전에 어떤 소리를 어디까지 들었는지 기록하고, 주요 장소와 반응이 실제 파일에 어떻게 담겼는지 확인합니다.**

## 편집 전 원음 청취

- 시안만 요청하면 두 감독이 다룰 사건의 허용 원음을 처음부터 끝까지 듣습니다. 처음부터 전편을 요청하면 허용된 모든 원음을 먼저 듣습니다. 시안에서 전편으로 넓힐 때는 이미 확인한 구간을 제외하고 이어서 듣습니다.
- Workshop은 실제 오디오 응답과 청취자가 남긴 구간을 대조해 빠진 곳을 표시합니다. 전사와 음량은 대사와 쉼을 찾는 데 씁니다. 어느 부분을 쓸지는 감독이 따로 결정합니다.
- 원음 전송에는 별도 허락이 필요합니다. 진행자가 호스트에서 청취 도구의 실제 응답을 확인할 수 없으면 `audio_return_unavailable`로 보고하고 편집을 보류합니다. [청취와 구간 결정](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/COVERAGE.ko.md#listening)

## 장소와 표정을 살리는 연출

- 주요 장소가 바뀌면 좌상단에 장소명을 고정하고 해당 지점의 공개 주소를 작은 글자로 덧붙입니다. 이름과 주소를 따로 확인하고, 확인하지 못한 주소나 사적인 주소는 표시하지 않습니다.
- 놀라는 표정에는 짧은 의성어와 빠른 줌인, 강조선을 함께 쓸 수 있습니다. `accents[]`로 넣은 글자는 실제 대사와 구분하고 얼굴이나 손을 가리지 않도록 배치합니다. [장소 핀과 의성어](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/EFFECTS.ko.md#story-lettering)
- 감독이 `handoff.json`에 방문과 주요 순간을 기록합니다. 진행자는 시안과 전편, 세부 구간마다 글자가 읽히는지, 구도가 돌아오는지, 말끝과 웃음이 온전히 이어지는지 확인합니다. [출력별 확인](https://github.com/soom-kang/film-me/blob/v1.5.7/workshop/BALANCED.ko.md#story-output)

## 설치와 비교

Film Me와 Film Flow를 모두 1.5.7로 맞추면 새 작품에 팔레트 3을 적용합니다. workflow v8, 계약 1.5, 엔진 7은 그대로입니다. 1.5.6 작품은 팔레트 2와 원래 설치본을 유지합니다.

`task --metrics --compact`에서 청취한 시간과 누락·재청취 시간을 구분합니다. [제작 시간과 토큰](https://github.com/soom-kang/film-me/blob/v1.5.7/docs/workflow.ko.md#accounting)은 범위와 집계 조건이 같은 작업끼리 비교합니다. 이번 릴리스에는 실제 작품의 절감률이나 호스트별 청취 결과가 포함되지 않습니다.
