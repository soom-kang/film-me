# 원본 시각과 편집 시각 맞추기

[English](editing.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.5.3

`edit.json`이 25 fps 시간축에서 원본 PTS 구간을 절대 편집 밀리초에 배치할 때 말과 화면이 만납니다. 원본 시각은 각 촬영본에서 꺼낼 구간을 정하고, 편집 시각은 컷 경계에서 화면, 현장음, 자막을 맞춥니다.

![원본 PTS 구간이 편집 시간축으로 옮겨져 화면, 현장음, 자막이 컷 경계에서 맞물립니다.](figures/editing.ko.svg)

[크게 보기](figures/editing.ko.svg) · [HTML 원본](figures/editing.ko.html)

Film Me 루트에서 실행하는 `.venv/bin/python -m workshop`을 아래에서는 `workshop`으로 줄여 씁니다.

## 원본 시각과 편집 시각

`contract`는 `"1.5"`, `output`은 `{"width":1920,"height":1080,"fps":"25/1"}`, `music`은 `[]`로 둡니다. 기존 1.4 편집표는 30 fps를 유지합니다. 각 컷에 `id`, `source`, `video`나 `audio`가 필요합니다. 구간은 시작을 포함하고 끝을 제외합니다(`[start,end)`). 가림을 요청했다면 [1.5 얼굴 필드](../workshop/FACES.ko.md)를 씁니다.

- 원본 시각은 평균 fps를 쓰지 않고 스트림의 `in_pts`, `out_pts`, `time_base`로 화면과 소리를 자릅니다. 자막의 발화 기준(`speech_in_ms`, `speech_out_ms`)은 원본 밀리초를 씁니다.
- 편집 시각은 영상, 오디오, 사진(`duration_ms`)의 `place_ms`와 자막, 장소 제목, 오버레이, 보호 요소의 `in_ms`, `out_ms`에 씁니다.
- `video`나 `audio`를 생략하면 J컷과 L컷을 만들 수 있습니다. 뒤에 배치한 화면이 앞 화면 위에 올라오며, 화면이 겹치는 길이가 `dissolve` 전환 시간이 됩니다.

## 컷 경계에 S001 배치하기

한 사람이 `"이제 갈까?"`라고 묻고 상대가 웃는 `S001` `[10000, 14000)` 구간(PTS `0` 시작 기준)에서 `place_ms`를 `2000`으로 두면, 이 4 s가 앞 컷 직후인 편집 `[2000, 6000)`에 놓입니다.

| 요소 | 필드 | `S001` 10–14 s를 편집 2–6 s에 배치한 값 |
| --- | --- | --- |
| 비디오 | `in_pts`, `out_pts`, `time_base`, `place_ms` | `6000`, `8400`, `"1/600"`, `2000` |
| 오디오 | `in_pts`, `out_pts`, `time_base`, `place_ms` | `480000`, `672000`, `"1/48000"`, `2000` |
| 자막(`"이제 갈까?"`) | `audio_cut_id`, `speech_in_ms`, `speech_out_ms`, `in_ms`, `out_ms` | `"Q01-C02"`, `10200`, `11400`, `2200`, `3700` |

다음 컷이 `S002`의 첫 2초라면 편집 시각 6초에 배치합니다. 두 컷은 프레임이 겹치지 않고 6초에서 이어집니다.

## 속도, 케이던스, 현장음

Workshop은 각 출력 프레임마다 목표 시각 이하의 가장 마지막 실제 원본 PTS를 고릅니다.

- 대화는 `"1/1"`을 유지합니다. 화면만 있는 삽입 컷에서 `video.speed`를 `"1/2"` 또는 `"5/12"`로 둘 수 있습니다. 뒤의 값은 정확한 60 fps와 프레임에 맞춘 양 끝점이 필요합니다. 60프레임은 2.4초가 됩니다.
- `video.cadence`는 25를 쓰거나 생략합니다. 한 프레임은 40 ms이며 48 kHz에서 채널당 1,920샘플입니다. 12.5 fps 프록시는 전체 시간축의 짝수 프레임만 보여 줍니다. 시각과 소리는 그대로 유지하고 [효과와 소리](../workshop/EFFECTS.ko.md)를 편집 시간축에서 확인합니다.
- 겹치는 오디오는 함께 섞입니다. 오디오는 `gain_db`(−60에서 12), `fade_in_ms`, `fade_out_ms`, `low_boom`(`"mild"`)을 지원합니다. 클릭음을 막으려면 10–30 ms 페이드를 직접 넣고, `music`은 비워 두며, 컷 단위의 `protection` `mute`는 해당 말이 다시 나오는 컷마다 반복합니다.

감독이 `snapshot`이나 `face-track`을 요청하면 `unplaced_sound_ms`에 원본 소리 클립이 없는 편집 구간이 나옵니다. 의도한 쉼인지, 현장음이 끊겼는지 앞뒤를 비교하세요. 효과음이 들릴 수도 있습니다. 원본을 읽지 못한 `shortfall_pts`와 구분하고, [조사한 믹스와 실제 출력](observation.ko.md)을 따로 확인합니다.

## 대사에 맞춰 자막 띄우기

`audio_cut_id`는 소리가 나는 컷을 가리킵니다. `workshop cue`를 실행하면 원본 밀리초를 0.3 s 여유가 붙은 편집 밀리초로 바꿉니다.

```bash
workshop cue --run RUN_ID --rev r01 --cut Q01-C02 --from-ms 10200 --to-ms 11400
```

말이 시작되는 시각이나 그 직후의 첫 편집 프레임에 자막을 띄웁니다. 말이 끝난 뒤에도 0.2–0.5초 동안 자막을 남깁니다. **말이 끝난 시점부터** 0.2초 안에 같은 `position`(기본값 `bottom` 또는 `top`)의 다음 자막이 시작되거나 편집본이 끝나면 더 일찍 내릴 수 있습니다. 같은 위치에서 자막이 겹치지 않도록 하고 두 줄까지만 씁니다.

## 멈출 지점과 다음 단계

`in_pts` 기준 0.1 s 안에 원본 프레임이 없거나, 알 수 없는 필드로 실패하거나, `cue`가 `muted`를 `true`로 돌려주면 멈추고 `edit.json`을 고칩니다. 음소거된 오디오와 앞뒤 150 ms에 닿는 발화, `[확인 필요]` 표시가 붙은 대사는 자막에서 뺍니다. `video.skin`과 `guard` 절차는 이전 계약의 재개 전용입니다.

다음으로 Director가 `observe --edit`으로 연속 구간과 바뀐 이음매를 확인하고, 이어서 Coordinator가 `edit.json`을 채택해 사용자가 대화에서 검토할 시사본을 렌더합니다.

## 함께 읽기

[관찰 결과 읽기](observation.ko.md) · [얼굴 가림](face-blur.ko.md) · [그래픽과 장면 합성](graphics.ko.md) · [Workshop CLI와 edit.json](../workshop/README.ko.md)
