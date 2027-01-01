# Film Me v1.6.0 업데이트 노트

2027년 1월 1일 · [English](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/updates-v1.6.0.md) · [Film Flow v1.6.0](https://github.com/soom-kang/film-flow/releases/tag/v1.6.0)

## 새 작품 시작

[준비 안내](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/getting-started.ko.md)에 따라 `film-flow`와 `film-me` 1.6.0을 같은 상위 폴더에 둡니다. 새 작품은 workflow v8, 계약 1.6, 엔진 7, 팔레트 4를 씁니다. 기존 작품은 최초 버전과 작업공간, 담당 세션에서 재개합니다.

숨김 폴더 `.agents`와 그 안의 프로젝트 링크를 유지하세요. 프로젝트에 포함된 Scout 플러그인 설정만으로 원음 수신이 확인되지는 않습니다.

## [연출과 제작](https://github.com/soom-kang/film-me/blob/v1.6.0/docs/creative-direction.ko.md)

- 청취 계획에 원본 판과 트랙별 구간을 기록합니다. 두 번째 트랙 제외는 사용자가 지정한 판에 한해 첫 계획 전에 반영합니다.
- 팔레트 4에서 구절별 자막 움직임, 가림 회피, 그래픽 프리셋, 카메라 동작과 속도 변화를 지원합니다.
- 발췌본과 세부 파일을 포함해 파일별 기술 검수와 실제 청취를 구분합니다. 트랙 생략 승인으로 필수 소리 검수를 대체할 수 없습니다.

## Workshop 변경 사항

[편집 명세](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/EFFECTS.ko.md#palette-4)의 `captions[].phrases`, `captions[].avoid`, `graphics[].preset`, `video.camera`, `video.retime`으로 장면을 구성합니다. [청취 계획](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/COVERAGE.ko.md)은 소규모 로컬 시안에서 별도 Scout 없이도 감독별 조사 근거를 받습니다. [출력 검수](https://github.com/soom-kang/film-me/blob/v1.6.0/workshop/BALANCED.ko.md#palette-4)는 발췌 구간이 여러 파일과 일치하면 `piece_index`를 요구합니다.

`task --metrics --compact`에서 보고된 사용량을 확인합니다. 분석, 대기, 편집, 렌더링과 검수 시간이 겹칠 수 있습니다. 누락된 사용량은 미상으로 남깁니다.

## 청취와 승인

원본과 출력은 각각 `local`이 기본입니다. 요청 범위 전체를 분석하고 의미가 불분명한 대화와 연결된 반응은 실제로 듣습니다. `full`은 전량 청취를 유지합니다. 현재 Orca 연결은 `verified` 수신을 지원하지 않아 해당 요청을 보류합니다. 원음 전송 권한은 자동으로 부여되지 않습니다.

기술 검수만 마친 파일은 미청취 사실을 알립니다. 시안 선택, 승인용 전편과 세부 구간 검토, 최신 Master 전체 시청·청취 후 수락의 세 단계를 유지합니다. 실제 제작 시간과 토큰 절감률은 아직 측정하지 않았습니다.
