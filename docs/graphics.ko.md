# 장면에 자막과 그래픽 합성하기

[English](graphics.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.7.0

v8에서는 필수 연출을 **두 시안 모두**에서 보여 줍니다. 같은 로컬 도구로 강조 자막, 움직이는 글자, 허용한 효과음, Zoom, Cutaway·전환, 좌상단 장소 핀을 만듭니다. 두 파일의 같은 순간에서 글자와 움직임, 구도와 소리를 확인하고 사용자가 고른 방향을 본편에 반영합니다.

[1.5 효과 필드](../workshop/EFFECTS.ko.md)를 따릅니다. 시안과 조합본의 그래픽 스타일은 내장 글자 프리셋, 이름이 정해진 모션과 [내장 리액션](../workshop/EFFECTS.ko.md#cut-accents)만 씁니다. 오버레이, 합성과 별도 그래픽은 본편에서만 씁니다. 장소는 간판·촬영 기록·사용자 확인으로 정하고 민감한 위치는 공개 가능한 상위 지역만 씁니다. 첫 도착, 이동과 재방문 때 짧은 도착 소제목을 움직입니다. 글이 사라지면 `pin:true`로 지명과 핀을 좌상단에 고정합니다. 그림에는 대사·독백·지명을 넣지 않습니다.

[메인 타이틀과 작은 부제](../workshop/EFFECTS.ko.md#kinetic-type)는 별도 제목 컷에서 각각 한 항목씩 차례로 등장시킵니다. [독백·회고](creative-direction.ko.md#diary)는 일반 자막과 같은 하단 중앙에 `( 자막내용 )`으로 표시합니다. `diary[]`에는 괄호를 뺀 본문을 적습니다. 핀이 있는 지명까지 모든 `titles[]`의 시간을 나눕니다. 움직이는 동안과 멈춘 뒤 실제 크기에서 눈과 손, 간판을 가리거나 대사와 경쟁하면 글의 길이와 시점을 조정합니다.

놀람과 뒤늦은 표정에는 `shake`와 `impact`, 물건에는 `arrow`나 `ring`을 씁니다. 주 화면을 움직인 뒤 화면 좌표에 도형을 놓고 자막과 핀을 그립니다. 두 시안에서 가림 경계와 시선이 닿는 대상을 대조합니다. 움직이는 물건이 표시를 벗어나면 시간을 줄이거나 위치를 다시 잡습니다. 승인 1 뒤 필요하면 별도 구간에서 기존 `follow` 합성, 빛 번짐, 스포트라이트, 아이콘을 허용된 소재나 VM으로 추가합니다.

![마지막에 적용한 마스크는 화면과 그 위에 놓인 자막을 모두 가릴 수 있습니다.](figures/graphics.ko.svg)

[크게 보기](figures/graphics.ko.svg) · [HTML 원본](figures/graphics.ko.html)

Film Me 루트에서 실행하는 `.venv/bin/python -m workshop`을 아래에서는 `workshop`으로 줄여 씁니다.

## 표정과 동작을 살리는 효과

[팔레트 3](../workshop/EFFECTS.ko.md#story-lettering)에서는 놀란 눈이 커지는 순간에 짧은 의성어, 빠른 줌과 강조선을 묶고 웃음이 번질 때 둘의 구도로 돌아옵니다. 얼굴이 이미 크면 반응을 받은 사람의 컷을 살립니다. 실수는 흑백·다시 보기, 놓치기 쉬운 물건은 화살표나 원, 동작은 말이 없는 삽입 컷의 감속으로 강조할 수 있습니다. 감탄을 미리 알리거나 연속으로 번쩍이지 않습니다. 숨과 현장음이 들려야 하면 효과음을 덜어냅니다.

최대 확대와 반동, 구도 복귀 때 발화·손·표정과 겹치면 중심과 시각을 조정하고 그래도 겹치면 장식을 걷습니다. 복잡한 그림은 승인 1 뒤 권리와 허용된 렌더 VM이 있을 때만 더합니다. 프레임 정지, 연속 속도 변화, 모션 블러와 새 음원 획득은 이 기능에 포함되지 않습니다.

## 레이어 합성 순서

Workshop은 반투명 픽셀과 알파 값을 유지하면서 정해진 순서대로 각 컷을 합성합니다.

1. 디코드 후 HLG 또는 PQ 영상을 SDR Rec.709로 한 번 변환합니다.
2. 저장 픽셀 단계에서 컷 단위 `face_blur`를 적용합니다(인물 마스크와 `skin`은 재개 전용입니다).
3. `rotate_cw`, `tilt_deg`, `crop`, `fit`, `zoom`을 적용합니다.
4. 전체 `color` 보정을 적용합니다.
5. 컷 구성과 최상위 `composites`를 합성합니다.
6. 등록된 `overlays`와 반입된 새 그림 `graphics`를 올립니다.
7. `captions`와 겹치지 않는 `titles`(최대 두 줄, 80자)를 그립니다.
8. 자막까지 덮는 고정된 검은 `protection` `mask`를 최상위에 놓습니다.

## 글자, 오버레이, 장면 합성

| 방식 | 배치 위치 | 본편 규칙 |
| --- | --- | --- |
| 로컬 글자 | 최상위 `graphics`(`engine` `"type"`) | `preset`(`plain`, `aside`, `place`), `font` `"local-ko-01"`, `motion`을 지정합니다. 움직이지 않을 때도 `none`을 씁니다. 문구는 `captions`나 `titles`에 두고 `style_ref`로 연결하며, 스타일이 없으면 조립이 멈춥니다 |
| 등록 오버레이 | 컷의 `overlays`(`source`) | `assets/`의 투명 PNG나 ProRes 4444 MOV를 `start`로 열어 `in_ms`, `out_ms`, `x`, `y`, `w`를 지정합니다. MOV 소리는 무시하고 짧은 영상은 마지막 프레임을 유지합니다 |
| 장면 합성 | 최상위 `composites` | `1920x1080` 기준 정수 `[x, y, width, height]`와 편집 밀리초로 `behind_person`, `follow`(최대 30 s), `moving_frame`, `split`, `matte_transition`을 지정합니다 |

합성된 `title_id`나 `caption_id` 글자는 기본 위치에서 사라지며 컷 시각과 정확히 일치해야 합니다. `split`은 기본값이 동시 장면이며 `clock.json`이나 같은 원본으로 100 ms 안에 맞추고, 다른 시각이면 `simultaneous`를 `false`로 둡니다. `split`, `moving_frame`, `matte_transition`은 다른 동시 합성을 배제하며 `behind_person` 하나와 `follow` 하나만 겹칠 수 있습니다. 부분 `mask` 위에는 `moving_frame`이나 `split`을 쓰지 않습니다.

## 오프라인 VM에서 만든 그래픽 가져오기

1.5 본편의 새 그래픽은 25 fps에 맞는 오프라인 렌더러가 필요합니다. 이전 작품은 원래 속도를 유지합니다. 호스트 Workshop은 Director의 그래픽 코드를 직접 실행하지 않습니다. 카탈로그 자료를 재사용하려면 `catalog browse`나 `catalog give --detail`로 조회한 `source`를 `gfx/GRAPHIC/`에 복사해 수정하고 `materials`에 `ref`를 적습니다.

```bash
workshop gfx export --run RUN_ID --rev r01 --request q07
workshop gfx accept --run RUN_ID --id j07
```

보고된 `bundle`을 오프라인 VM으로 옮기고 결과인 `output.mov`와 `receipt.json`을 `return` 폴더에 넣어 `accept`를 실행합니다. 입력이 같으면 하나의 `job_id`를 유지하고, 바뀌면 새 `q` 번호가 필요합니다. `catalog draft`와 `catalog keep`은 시사본 승인 후 사용자가 대화에서 요청할 때만 실행합니다. `catalog retire`와 `catalog revoke`는 사용자 터미널이 필요합니다. `--packet` 옵션과 반입 확인 절차는 재개 전용입니다.

## 멈출 지점과 다음 단계

지정 컷이 합성 구간을 채우지 못하거나, 추적이 벗어나거나, 스타일이 없거나, VM을 쓸 수 없으면 멈춥니다. 그래픽 파일의 길이에 맞추려고 컷을 늘리거나 대사를 옮기지 않습니다. 독백을 읽을 시간은 [편집 단계](editing.ko.md)에서 먼저 확보합니다. 선택 효과는 구간을 줄이거나 고정 배치하거나 생략합니다. 사용자가 요구한 필수 효과는 해당 구간을 보류하고 대화에서 원인을 보고한 뒤 다른 장면을 계속 작업합니다.

다음으로 `observe --edit`으로 앞뒤 대화와 함께 장면을 확인하고 선택 효과를 다듬거나 뺀 뒤 Coordinator 채택 전에 이음매를 다시 점검합니다.

## 함께 읽기

[오프라인 렌더러](../workshop/renderer/README.ko.md) · [엔진과 실행 환경](engines.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)
