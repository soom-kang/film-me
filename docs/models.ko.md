# 세션별로 열 수 있는 자료

**로컬 1.7.0 · 신규 작품 전용** 두 저장소의 대응 소스와 workflow v8, 엔진 7, 팔레트 4를 쓴다. 생성 전 Film Me 루트의 실제 Orca Codex 주 채팅에서 `.venv/bin/python -m workshop session --inherit`로 supported=true, 같은 작업공간과 진입 지침 일치를 확인한다. 호스트 정책 안에서 실제 모델과 추론 강도를 상속한다. 기존 Run은 최초 owner와 버전을 유지한다. 1.7 조사 절차와 1.7 전달 보호 규칙을 적용한다.

[English](models.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.7.0

이 세션에서 허용된 도구로 직접 확인한 화면, 글, 소리만 기록합니다. Mac에 파일이 있거나 Orca 요청에 경로가 들어 있어도 모델이 보고 들은 범위는 알 수 없습니다. 접근 가능 여부를 시험하려고 별도로 호출하지 마세요.

![observe가 만든 파일, 세션 도구가 돌려준 자료, 모델이 실제 확인한 구간을 흐름도로 구분합니다.](figures/models.ko.svg)

[크게 보기](figures/models.ko.svg) · [HTML 원본](figures/models.ko.html)

<a id="세션에-실제로-전달되는-자료"></a>

## 자료가 세션에 도착하는 과정

1. Workshop이 실제 Orca 세션, 화면과 소리의 허용 범위, 입력 해시를 대조합니다. `survey`는 한 페이지에 최대 12개 구간, `observe`는 한 구간을 다룹니다. 각 구간은 밀리초 단위 `[start, end)`로 최대 30초입니다. 기본 1 fps, 정수 1~24 fps에서 최대 48장입니다.
2. 세션은 자기 배정의 `observations/`에서 허용한 파일만 엽니다. `sheet.jpg`가 있으면 시간순으로 읽고 불분명한 시각은 `observation.json`에 연결된 개별 화면을 엽니다.
3. 실제로 본 표본과 들은 소리를 기록합니다. 화면을 발급한 수, 모델에 전달한 수, 직접 확인한 범위를 구분합니다. 개별 표본을 본 일을 연속 재생으로 기록하지 않습니다. [조사 명세](../workshop/COVERAGE.ko.md)에서 배정별 제한을 확인하세요.

<a id="모델-조회표"></a>
<a id="역할별로-쓰는-자료"></a>
<a id="세션-수"></a>

## 역할별 세션 도구

역할 배정은 각 에이전트와 세션 도구를 짝지으며 요청한 모델과 effort는 Orca가 확인한 실제 값과 분리합니다. 같은 모델을 쓰더라도 Coordinator와 Astra Director는 서로 다른 세션으로 동작합니다.

| 실행 환경과 역할 | 화면과 텍스트 도구 | 직접 청취(`--audio`) |
| --- | --- | --- |
| Antigravity(`gemini-helium` Scout, `gemini-4-neon` Close look) | 도구가 실제로 돌려준 시각 표본만 사용 | 검증된 `audio_tool`이 있을 때만 허용 |
| Codex(`gpt-6.3-astra` Coordinator, Astra Director, Astra Audience) | `view_image` 같은 도구로 시간순 PNG와 텍스트 열람 | 검증된 `audio_tool`을 갖춘 Astra 본편 편집과 Astra Audience만 허용 |
| Claude Code(`claude-opus-5-6` Opus Director, Opus Audience) | `Read`로 개별 PNG, 짧은 구간, 텍스트 열람 | 제공하지 않음 |

<a id="audience의-감상"></a>

Audience는 처음 `full_ready:true`가 된 `balanced` 전편의 표본만 한 번 봅니다. 시안, 중간본, 보충본과 승인용 세부 화면은 제공하지 않습니다.

## 소리를 들었다고 기록할 수 있는 조건

각 프레임은 실제로 표본을 뽑은 시각인 `at_ms`(사진은 `null`)를 담으며 프레임 사이의 공백은 미확인으로 남습니다. 프레임 한 장으로는 움직임을 단정할 수 없습니다. `--sound`는 100 ms 단위 `rms_dbfs` 음량(모두 0인 구간은 `null`)을 제공하며 한국어 로컬 MLX Whisper를 쓰는 `--transcribe`와 `--audio`에 필수입니다. 빈 `ok` 전사가 무음을 뜻하지 않으므로 `ok`, `not_requested`, `no_stream`, `no_frames`, `no_samples`, `unavailable`, `failed`를 구분합니다. 초기 owner 관찰, 두 Pilot과 조합본, Opus에는 WAV를 제공하지 않습니다. 그 외 대상도 Coordinator가 허용 도구를 `audio_tool`에 기록하고 그 도구가 실제 소리를 돌려줄 때만 청취로 인정합니다. 직접 듣지 못한 말투, 잡음, 겹치는 대화, 믹스는 재생 확인 대상으로 남깁니다.

<a id="사용량을-줄이는-근거"></a>

## S001 관찰 예시

`S001`의 `[10000, 14000)` 구간에서 늦게 나온 웃음을 12 fps로 확인하면 PNG 48장이 나옵니다(12 fps로 5초를 보려면 4초와 1초로 나눕니다). 초기 관찰과 Pilot에는 WAV가 없으므로 세션은 전사에서 "이제 갈까?"를 읽고 시간순 프레임으로 표정 변화를 확인하며 웃음소리는 미확인으로 남깁니다.

<a id="모델을-쓸-수-없을-때"></a>
<a id="재개-전용--계약-1013"></a>

## 멈출 시점과 다음 단계

배정이 유효한 동안 도구 오류가 나면 원인을 확인한 뒤 한 번만 다시 시도합니다. 입력이 바뀌거나 배정이 만료되거나 `unknown`이 되거나 연결된 상대 Pilot 상태가 `unknown`이거나 권한 요청이 거절되면 즉시 멈춥니다. 전체 프록시, 다른 도구, 다른 폴더로 제한을 우회하지 마십시오. 필수 장면이나 음향 판단의 근거가 허용 범위 어디에도 없으면 구간과 원인을 보고하고 해당 판단은 보류합니다. 영향이 없는 다른 작업은 이어 갑니다. 다음 단계로 확인한 표본 범위와 공백을 인계해 Coordinator가 역할 배정을 맞추고 사용자가 채팅에서 재생 결과를 판단하도록 돕습니다.

## 함께 읽기

[역할별 모델과 effort](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/models.ko.md) · [영상과 소리의 관찰 범위](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/observation.ko.md) · [관찰 결과 읽기](observation.ko.md)

## 계약 1.6

주 채팅에서 확인된 Codex 모델과 추론 강도를 Coordinator에 유지한다. 두 감독과 청취자의 설정은 독립적이다. [연동 조건](../workshop/README.ko.md)
