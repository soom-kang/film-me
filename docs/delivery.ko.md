# 최종 영상 파일 확인하기

[English](delivery.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · v1.4.1

최종본은 전체 시사본에서 승인한 revision의 가장 최근에 성공한 출력 시도에서 만들어진 `output/film-flow/RUN_ID/rNN/aNN/master.mp4` 파일입니다. 사용자가 이 파일을 보고 채팅에서 수락하면 납품이 끝납니다. 기본 납품물은 `master.mp4` 하나이며, 자막 파일, 챕터, 짧은 버전은 요청할 때만 만듭니다.

![승인 2를 받은 revision이 번호가 붙은 출력 시도를 거쳐 최종 수락한 master.mp4가 되는 단계를 보여 줍니다.](figures/delivery.ko.svg)

[크게 보기](figures/delivery.ko.svg) · [HTML 원본](figures/delivery.ko.html)

<a id="변경-후-다시-진행하기"></a>
<a id="새-판이-필요한-변경"></a>
<a id="출력-기록과-재시도"></a>

## 편집을 고칠 때와 출력만 다시 할 때

한 번 렌더를 마친 폴더는 고정되며 덮어쓰지 않습니다. Film Me는 편집 변경과 같은 편집의 출력 재시도를 두 단계의 번호 폴더로 구분합니다.

| 단계 | 경로 형식 | 폴더 번호가 바뀌는 경우 |
| --- | --- | --- |
| 시안 시사본 | `work/film-flow/RUN_ID/private/renders/pilot/A/preview.mp4` | 새 후보 배정 또는 방향 변경 |
| 전체 시사본 | `work/film-flow/RUN_ID/private/renders/revisions/r01/preview.mp4` | 컷, 소리, 자막, 효과를 고치면 `r02` 생성 |
| 최종 Master | `output/film-flow/RUN_ID/r01/a01/master.mp4` | 승인한 같은 revision의 출력 재시도는 `a02` 사용 |

사용자는 채팅에서만 보고 결정합니다. 승인 2가 끝나면 Coordinator가 로컬에서 `workshop master --run RUN_ID --rev r01 --attempt a01`을 실행하며, 추가 모델 Task나 새 연출 변경을 넣지 않습니다. Master는 승인한 시사본과 동일한 편집, 효과, 소리, 자막, 그래픽을 그대로 씁니다. 각 시도 번호는 한 번만 쓰며, Workshop은 실패한 시도와 이유도 함께 기록합니다.

<a id="채팅에서-하는-세-가지-결정"></a>

## 시사본을 승인한 뒤의 예

`S001`에서 "이제 갈까?"라는 질문 뒤에 상대가 잠시 후 웃는 장면이 담긴 전체 시사본 `r01`을 승인했다고 가정합니다. `output/film-flow/RUN_ID/r01/a01/master.mp4`를 수락하기 전에 웃음을 더 길게 보여 달라고 요청하면 `r02`가 배정되면서 이전 `r01`의 시사본 승인은 만료됩니다. 감독이 편집을 고쳐 전체 시사본 `r02`를 다시 승인받은 뒤, 첫 출력 시도 `r02/a01`이 도중에 실패하더라도 revision은 `r02`를 유지합니다. 원인을 해결한 다음 `output/film-flow/RUN_ID/r02/a02/master.mp4`를 만들고, 채팅에서 이 파일을 수락하면 해당 파일이 최종본이 됩니다.

<a id="기본-납품물"></a>
<a id="공유와-재사용"></a>

## 파일 확인, 수락, 보관 방법

- **보고된 경로를 확인하세요.** Coordinator는 완성된 `master.mp4`의 정확한 경로를 알려 주며 아직 아무도 그 파일을 보지 않았다면 그대로 밝힙니다. 시청 증명, 해시 복사, 터미널 명령은 요구하지 않습니다.
- **채팅에서 수락하십시오.** 채팅에서 수락 의사를 밝히면 가장 최근에 성공한 파일에 승인 3이 기록되며 작품이 완료됩니다. 해당 파일이 사라지거나 바뀌었다면 Coordinator가 새 시도를 출력합니다.
- **필요한 폴더를 보관하십시오.** 수락한 `master.mp4`를 보관하시고 `input/` 원본의 백업은 직접 관리하십시오. 이전 시사본과 출력 시도는 그대로 남으며, `work/film-flow/RUN_ID/`를 유지하면 나중에 새 revision을 이어서 요청할 수 있습니다.

<a id="재개-전용--계약-1013"></a>
<a id="보호-대상이-노출되었을-때"></a>

## 멈출 시점과 다음 단계

컷, 소리, 자막, 효과를 더 고치고 싶다면 수락 전에 멈추시고 새 revision을 요청하십시오. 전체 방향 자체가 바뀐다면 시안과 승인 1 단계로 돌아갑니다. 시사본과 함께 안내된 출력 조건을 바꿔야 한다면 렌더 전에 멈추며, Coordinator가 먼저 확인을 구합니다. 승인 3은 로컬 파일의 완료만 뜻하며, 게시나 제작 범위 밖 전달은 별도의 명시적 요청이 있을 때만 진행합니다. 다음 단계로 채팅에 안내된 `master.mp4` 경로를 열어 끝까지 보고 들은 뒤, 수락하거나 수정 사항을 답해 주십시오.

## 함께 읽기

[승인과 수정](https://github.com/soom-kang/film-flow/blob/main/docs/production.ko.md) · [작업공간과 기록](workspace.ko.md) · [중단된 로컬 작업 복구](recovery.ko.md)
