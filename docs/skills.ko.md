# 프로젝트 Skill 27개를 고르는 기준

[English](skills.md) · **한국어** · [Film Me](../README.ko.md) · [문서 찾아보기](README.ko.md) · 1.6.0

[Skill 색인](../workshop/skill-index.json) 1.2.0에는 27개 항목이 있습니다. 현재 단계와 역할에 맞고 실제 작업공간에서 열 수 있는 자료만 사용합니다. 색인에 이름이 있어도 설치 상태는 다를 수 있습니다.

검증·테스트 코드를 요구하는 절차는 생략합니다. 임시 명령과 위임 작업에도 [프로젝트 규칙](../AGENTS.md)을 적용합니다.

[표 읽는 법](#표-읽는-법) · [none](#engine-none-12개) · [workshop](#engine-workshop-5개) · [remotion](#engine-remotion-7개) · [hyperframes](#engine-hyperframes-3개) · [질문이 끝난 뒤 웃음이 나온 장면](#질문이-끝난-뒤-웃음이-나온-장면) · [멈출 지점과 다음 단계](#멈출-지점과-다음-단계)

![중복 없이 등록된 27개 Skill을 none 12개, remotion 7개, workshop 5개, hyperframes 3개로 나눈 분포를 보여 줍니다.](figures/skills.ko.svg)

[크게 보기](figures/skills.ko.svg) · [HTML 원본](figures/skills.ko.html)

<a id="clone-범위"></a>
<a id="지식과-실행은-다릅니다"></a>
<a id="고른-사용법을-감독에게-전달하기"></a>
<a id="출처와-사용권"></a>
<a id="외부-설치본-20개"></a>
<a id="프로젝트판-7개"></a>
<a id="설치본으로-바뀐-6개의-이전-기록"></a>

## 표 읽는 법

표의 링크는 각 Skill의 설치 경로를 가리킵니다. 파일이 없으면 해당 항목을 건너뜁니다.

workflow `v8`, Workshop 계약 `1.6`, engine `7`에서 Run 도중 프로젝트 Skill 하나를 부르는 일은 다른 에이전트에게 위임하는 요청이 아니며 새 권한이나 승인 단계를 만들지 않습니다. 부른 역할이 배정된 범위 안에서 직접 적용합니다. 사용자 채팅 요청과 운영자 또는 Coordinator의 Run 지시는 구분합니다. `별도 요청` Skill은 사용자가 채팅에서 직접 요청할 때만 쓰며, Run 밖에서 Skill을 쓰면 결과를 사용자 채팅으로 내고 사용자가 저장 경로를 정할 때만 `work/film-flow/` 바깥에 새 파일로 남깁니다.

27개 Skill은 색인 `1.2.0`에 중복 없이 한 번씩만 등록돼 있습니다. 같은 이름의 하위 지침이 있으면 최상위에 등록된 Skill을 따릅니다. Skill을 선택해도 동봉된 스크립트를 실행하거나 자동으로 컷을 만들고 전사·업로드·게시하지 않습니다.

| 항목 | 값과 뜻 |
|---|---|
| `origin` | `lock` (외부 기준에서 고정한 20개), `local` (Film Me 내부에서 직접 작성한 7개) |
| `modified` | `true` (`lock` 출처 가운데 Film Me 규칙에 맞춰 수정한 6개), `false` (수정하지 않은 21개) |
| `use` | `가이드` 핵심 제작 지침, `선택` 상황별 보조, `별도 요청` 사용자의 명시적 채팅 요청 전용, `연구` 허락받은 참고작 분석, `참고` 구현자 조회용, `P1` 1순위 그래픽·자막 경로, `P2` 2순위 그래픽·분리 경로 |
| `engine` | `none` (판단·계획·문구 12개), `workshop` (로컬 Workshop 설정 5개), `remotion` (격리 VM TSX 그래픽 7개), `hyperframes` (격리 VM HTML·CSS·SVG 3개) |

<a id="27개-목록"></a>

## engine none (12개)

이 12개 Skill은 별도 렌더 엔진을 호출하지 않고 참고 분석, 관찰 기록, 대화 정리, 수정 표 작성, 요청 문구 초안을 돕습니다. 취향 메모와 참고 카드는 승인 1 뒤 선택된 감독에게만 전달하며 비교 시안을 만드는 감독 후보에게는 주지 않습니다.

| Skill | 출처, 수정, 용도, 엔진 | 단계와 역할 | 목적과 선택 이유 | 적용 입력과 출력 | 생략할 때와 금지 사항 |
|---|---|---|---|---|---|
| [`taste-distillation`](../.agents/skills/taste-distillation/SKILL.md) | `local`, `false`, `가이드`, `none` | 시작 전, Story, Edit / 승인 1 뒤 선택된 감독 | 참고작에서 화면과 소리의 사실과 해석을 나누어 쓸 조건과 뺄 조건을 정리합니다 | 참고작 관찰 내용을 사실 줄과 해석 줄로 나눈 사용·제외 조건 메모로 정리합니다 | 참고작이 없으면 생략합니다. 작품을 새로 수집하지 않습니다 |
| [`taste-application`](../.agents/skills/taste-application/SKILL.md) | `lock`, `false`, `가이드`, `none` | Edit, Polish / 승인 1 뒤 선택된 감독 | 참고 카드의 색과 리듬 원리 하나가 현재 컷의 문제를 푸는지 판단합니다 | 촬영분 문제와 카드 원리를 적용 구간과 미적용 구간 비교 결과로 정리합니다 | 적용하지 않은 쪽 표정이 더 잘 보이거나 감독 미정 시안 단계면 생략합니다. 외부 생성 서비스로 화면을 만들지 않습니다 |
| [`taste`](../.agents/skills/taste/SKILL.md) | `lock`, `false`, `선택`, `none` | Brief, Edit, Polish / 승인 1 뒤 선택된 감독 | 추상적인 느낌을 빛의 방향, 대비, 입자처럼 확인 가능한 말로 바꿉니다 | 원하는 분위기를 화면에서 확인 가능한 빛과 질감 설명으로 정리합니다 | 기본 색 맞춤으로 충분하면 생략합니다. 음악영상 장르나 속도를 여행 장면에 강제하지 않습니다 |
| [`content-engine`](../.agents/skills/content-engine/SKILL.md) | `lock`, `false`, `별도 요청`, `none` | Review 이후, Master, Run 밖 / Coordinator 또는 Director | 완성본에 실제로 나오는 순간만 근거로 제목, 설명, 짧은 영상 기획 초안을 씁니다 | 완성본 장면을 제목, 설명, 짧은 영상 기획 초안 문구로 옮깁니다 | 사용자가 채팅에서 따로 요청하지 않으면 생략합니다. 게시하지 않습니다 |
| [`reverse-any-video`](../.agents/skills/reverse-any-video/SKILL.md) | `lock`, `false`, `연구`, `none` | Run 밖 / 허락받은 연구자 또는 Director | 허락받은 참고 구간의 컷 길이, 소리 이음, 글자 체류 시간을 원리 카드로 정리합니다 | 허락받은 참고 구간을 관찰 구간이 붙은 리듬·배치 원리 카드로 만듭니다 | 새 Run 시작이나 편집 조건이 아니므로 일반 제작에서는 생략합니다. 완성본을 복제하거나 내려받지 않습니다 |
| [`style-sampling`](../.agents/skills/style-sampling/SKILL.md) | `lock`, `false`, `선택`, `none` | Edit, Polish / Director | 정보를 설명하는 짧은 장면에 어울리는 스타일을 골라 구간 한정으로 씁니다 | 설명 구간 요청을 구간 전용 스타일 선택과 원래 대화 스타일 복귀 계획으로 정리합니다 | 설명용 스타일이 필요 없으면 생략합니다. 여행 전체에 한 스타일을 일괄 적용하지 않습니다 |
| [`ffmpeg-skill`](../.agents/skills/ffmpeg-skill/SKILL.md) | `lock`, `false`, `참고`, `none` | 구현 참고 / Workshop 구현자 | 감독은 원하는 결과를 말로 적고, Workshop 구현자가 필터와 인자 뜻을 찾아봅니다 | 필터 질문을 Workshop 제공 옵션에 대응하는 인자 설명으로 확인합니다 | 편집 중 감독은 Workshop 값만 고르므로 생략합니다. 딸린 스크립트를 실행하거나 자동 평가에 쓰지 않습니다 |
| [`video-use`](../.agents/skills/video-use/SKILL.md) | `lock`, `false`, `가이드`, `none` | Story, Pilot, Edit / Director | 대화 덩어리마다 남길 말, 표정, 덜어낼 설명을 정리해 편집과 그래픽 아이디어를 얻습니다 | 대화 구간을 남길 말, 남길 표정, 덜어낼 설명 목록으로 정리합니다 | `moments.md`와 `story.md`로 구성이 끝났으면 생략합니다. 따로 전사하거나 다른 작업자에게 자동으로 맡기지 않습니다 |
| [`openchatcut`](../.agents/skills/openchatcut/SKILL.md) | `local`, `false`, `선택`, `none` | Review, 수정 Edit / Coordinator 또는 Director | 흩어진 컷과 자막 수정 의견을 다음 판에 반영할 표로 정리합니다 | 검토 의견을 편집 시각, 바꿀 것, 이유 한 줄 표로 정리합니다 | 수정 의견이 없으면 생략합니다. 외부 편집 앱이나 서비스에 연결하지 않습니다 |
| [`watch`](../.agents/skills/watch/SKILL.md) | `local`, `false`, `가이드`, `none` | Discover, Edit, Polish / Coordinator, Scout, Close look, Director | 실제로 본 화면 구간, 직접 들은 소리 구간, 빠진 구간을 구분해 정직하게 기록합니다 | 관찰 표본과 직접 반환된 소리 범위를 시각, 청취, 누락 기록으로 나눕니다 | 전사나 정지 화면을 시청으로 적지 않습니다. 비교 후보와 Audience에게 전달하지 않습니다 |
| [`yt-chapters`](../.agents/skills/yt-chapters/SKILL.md) | `local`, `false`, `별도 요청`, `none` | Review 이후, Master / Coordinator 또는 Director | 승인한 완성본의 시각을 기준으로 결말을 미리 알리지 않는 챕터 문구 초안을 씁니다 | 승인한 판의 시각을 챕터 문구 초안으로 정리합니다 | 기본 납품물은 `master.mp4` 하나이므로 사용자 채팅 요청이 없으면 생략합니다. 공개하거나 업로드하지 않습니다 |
| [`yt-edit`](../.agents/skills/yt-edit/SKILL.md) | `local`, `false`, `가이드`, `none` | Discover, Story, Edit / Coordinator, Scout, Director | 허가된 전사에서 컷 후보를 먼저 찾고 영상과 소리 확인으로 이어 줍니다 | 허가된 전사를 영상, 소리, 말 끝 표정까지 재확인한 컷 후보로 정리합니다 | 전사만 보고 컷을 확정하지 않습니다. 말 없는 구간이나 군말을 자동으로 자르지 않습니다 |

## engine workshop (5개)

이 5개 Skill은 편집 구조, 사용권이 확인된 시각 소재, 소리·색·이음매 보정, 자막 설계, 사람 앞뒤 배치를 로컬 Workshop 설정으로 옮깁니다.

| Skill | 출처, 수정, 용도, 엔진 | 단계와 역할 | 목적과 선택 이유 | 적용 입력과 출력 | 생략할 때와 금지 사항 |
|---|---|---|---|---|---|
| [`video-editing`](../.agents/skills/video-editing/SKILL.md) | `lock`, `true`, `가이드`, `workshop` | Story, Pilot, Edit / Director | 장면 전후의 변화를 기준으로 사건, 말, 반응의 순서를 정해 `edit.json`으로 옮깁니다 | `moments.md`, `story.md`, 허용 표본을 소리 우선 연결과 화면 시작·끝 지정 `edit.json`으로 작성합니다 | 빼도 이야기가 그대로인 컷은 뺀 채로 둡니다. 목표 길이나 자동 편집 규칙을 두지 않습니다 |
| [`media-use`](../.agents/skills/media-use/SKILL.md) | `lock`, `true`, `선택`, `workshop` | Pilot, Edit, Polish / Director | 출처와 사용 범위를 확인한 이미지와 아이콘을 얼굴과 시선을 피한 자리에 놓습니다 | 사용권 확인 소재를 얼굴과 시선 방향을 비운 `edit.json` 배치로 옮깁니다 | 촬영분만으로 충분하면 생략합니다. 음악, 음성, 효과음을 만들거나 넣지 않으며 소재를 검색하거나 내려받지 않습니다 |
| [`ffmpeg`](../.agents/skills/ffmpeg/SKILL.md) | `local`, `false`, `가이드`, `workshop` | Pilot, Edit, Polish / Director | 대화 명료도, 현장음, 색, 소리 이음매 보정을 Workshop 설정으로 옮깁니다 | 허용된 소리와 화면 확인 결과를 음량, 짧은 페이드, 저역 완화, 무보정 기준 색 설정으로 반영합니다 | 원 화면과 소리가 매끄러우면 생략합니다. 임의 필터나 새 음악, 효과음 트랙을 만들지 않습니다 |
| [`remotion-captions`](../.agents/skills/remotion-captions/SKILL.md) | `lock`, `true`, `P1`, `workshop` | Pilot, Edit, Polish / Director | Workshop이 출력할 대사 자막의 글자 모양, 두 줄 이내 의미 줄바꿈, 위치를 설계합니다 | Workshop 대사 문구와 구도를 첫 프레임부터 읽히고 아래쪽 표정을 피하는 자막 스타일로 정리합니다 | 과한 글자 움직임은 생략합니다. 말의 시점과 실제 글자는 Workshop이 정하며 그림 글자가 대사 자막을 대신하지 않습니다 |
| [`object-separation`](../.agents/skills/object-separation/SKILL.md) | `local`, `false`, `P2`, `workshop` | Edit, Polish / Director | 사람이 지나갈 때도 필수 글자가 읽히도록 사람 주변 여백과 앞뒤 관계를 설계합니다 | 인물 움직임과 배치 요구를 Workshop 전경·배경 계층 설정으로 옮깁니다 | 머리카락이나 손이 글자를 자주 가리면 앞에 두거나 다른 컷을 고릅니다. 분리 연산은 Workshop만 수행하며 요청된 사람 가림을 줄이거나 대신하지 않습니다 |

## engine remotion (7개)

이 7개 Skill은 격리된 오프라인 VM에서 렌더링하는 결정론적 TSX 그래픽을 다룹니다. 기존 컷과 기본 Workshop 자막으로 부족할 때만 고릅니다.

| Skill | 출처, 수정, 용도, 엔진 | 단계와 역할 | 목적과 선택 이유 | 적용 입력과 출력 | 생략할 때와 금지 사항 |
|---|---|---|---|---|---|
| [`remotion-best-practices`](../.agents/skills/remotion-best-practices/SKILL.md) | `lock`, `true`, `P1`, `remotion` | Pilot, Edit, Polish / Director | TSX 그래픽 필요 여부를 가리고 프레임, 크기, 길이, 고정 seed만으로 결정되게 나눕니다 | 장면 그래픽 요구를 결정론적 TSX 분할 설계로 정리합니다 | 기존 컷이나 기본 자막으로 충분하면 생략합니다. 현재 시각이나 매번 바뀌는 난수를 쓰지 않으며 같은 이름의 하위 지침보다 최상위 등록을 따릅니다 |
| [`remotion-markup`](../.agents/skills/remotion-markup/SKILL.md) | `lock`, `true`, `P1`, `remotion` | Pilot, Edit, Polish / Director | 가장 오래 보일 정지 프레임을 먼저 완성하고 화면 비율 기준 TSX 배치와 움직임을 씁니다 | 그래픽 설계와 키트 도구를 시사본과 최종본 구도가 맞는 TSX 소스로 작성합니다 | TSX 그래픽이 필요 없으면 생략합니다. 원본, 사람 위치, 외부 주소를 읽지 않습니다 |
| [`remotion-render`](../.agents/skills/remotion-render/SKILL.md) | `lock`, `false`, `P1`, `remotion` | Edit, Polish / Director와 Coordinator | 투명 그래픽 한 조각의 VM 출력 조건을 확인합니다 | 단일 TSX 그래픽 요청을 30fps, 무음, 투명 배경, 필요 길이 조건으로 점검합니다 | 새 TSX 그래픽이 없으면 생략합니다. 격리된 렌더러에서만 실행하며 전편이나 Master를 만들지 않습니다 |
| [`remotion-studio`](../.agents/skills/remotion-studio/SKILL.md) | `lock`, `false`, `선택`, `remotion` | Edit, Polish, Review / 사용자와 Director | 사용자가 격리된 환경에서 그래픽만 따로 보고 수정 의견을 감독에게 돌려줍니다 | 격리된 TSX 그래픽 확인 결과를 감독이 소스에 반영할 수정 메모로 전달합니다 | 시안이나 전체 시사본 확인으로 충분하면 생략합니다. 자동 저장으로 편집판을 바꾸지 않습니다 |
| [`remotion-elements`](../.agents/skills/remotion-elements/SKILL.md) | `lock`, `false`, `P1`, `remotion` | Edit, Polish / Director | 사용권이 확인된 로컬 요소에서 불필요한 층과 움직임을 지워 장면에 맞게 고칩니다 | 승인된 로컬 요소를 간결한 장면용 TSX 구성 요소로 다듬습니다 | 새로 그리는 편이 낫거나 그래픽이 필요 없으면 생략합니다. 외부에서 가져오려면 사용자의 별도 승인이 필요합니다 |
| [`remotion-maps`](../.agents/skills/remotion-maps/SKILL.md) | `lock`, `false`, `P2`, `remotion` | Edit, Polish / Director | 허용된 로컬 지도나 개략 경로선으로 이동 순서와 방향을 보여 줍니다 | 허용된 로컬 지도나 개략선과 공개 확인된 Workshop 지명을 단순 이동 그래픽으로 구성합니다 | 촬영분이나 지명 `titles`로 충분하면 생략합니다. 실제 좌표를 쓰지 않으며 외부 지도 타일을 요청하지 않습니다 |
| [`remotion-motion-graphics`](../.agents/skills/remotion-motion-graphics/SKILL.md) | `lock`, `false`, `P1`, `remotion` | Edit, Polish / Director | 말, 동작, 반응 가운데 하나를 기준으로 완급 곡선과 순차 등장을 설계합니다 | 다중 요소 연출 신호를 중요 요소 우선 등장과 충분한 머묾 시간으로 구성합니다 | 정지 화면이 더 잘 읽히면 생략합니다. 층을 억지로 늘리거나 화면을 계속 움직이지 않습니다 |

## engine hyperframes (3개)

이 3개 Skill은 HTML, CSS, SVG로 그리는 편이 간결한 그래픽 한 조각을 격리된 오프라인 VM에서 만들 때 사용합니다.

| Skill | 출처, 수정, 용도, 엔진 | 단계와 역할 | 목적과 선택 이유 | 적용 입력과 출력 | 생략할 때와 금지 사항 |
|---|---|---|---|---|---|
| [`hyperframes`](../.agents/skills/hyperframes/SKILL.md) | `lock`, `true`, `P2`, `hyperframes` | Edit, Polish / Director | 정지 화면을 먼저 완성하고 프레임 번호로 시작, 머묾, 퇴장을 계산하는 무음 투명 그래픽을 만듭니다 | 그래픽 구상을 프레임 기반 결정론적 HTML, CSS, SVG 한 조각으로 작성합니다 | 격리된 렌더러가 없거나 TSX나 기본 자막이 더 맞으면 생략합니다. 한 조각에 다른 엔진을 섞지 않습니다 |
| [`hyperframes-cli`](../.agents/skills/hyperframes-cli/SKILL.md) | `lock`, `false`, `P2`, `hyperframes` | Edit, Polish / Director와 Coordinator | 격리된 렌더러에서 투명 그래픽을 뽑고 형식을 바꾸는 조건을 확인합니다 | 그래픽 ID, 크기, 프레임 수 요청을 격리된 렌더러 출력 조건으로 점검합니다 | HyperFrames 그래픽이 없으면 생략합니다. 업로드, 공개 미리보기, 원격 렌더, 사용 기록 전송을 하지 않습니다 |
| [`hyperframes-registry`](../.agents/skills/hyperframes-registry/SKILL.md) | `lock`, `false`, `P2`, `hyperframes` | Edit, Polish / Director | 미리 승인한 로컬 블록을 새 ID로 복사해 원본을 유지한 채 고칩니다 | 승인된 로컬 블록을 새 ID 복사본으로 수정하거나 맞는 블록이 없으면 빈 파일에서 시작합니다 | 맞는 로컬 블록이 없으면 생략하고 빈 파일에서 그립니다. 새 블록을 내려받거나 의견을 전송하지 않습니다 |

<a id="장면에서-고르기"></a>

## 질문이 끝난 뒤 웃음이 나온 장면

`S001` `[10000, 14000)`을 12 fps로 관찰해 편집 시각 `[2000, 6000)`에 배치하는 장면에서 한 사람이 "이제 갈까?"라고 묻고 상대가 잠시 뒤 웃습니다. 이때 `watch`로 확인한 화면 구간과 직접 듣지 못한 소리를 구분해 기록하고, `video-editing`으로 늦게 나온 웃음에 맞춰 컷 순서를 잡습니다. `ffmpeg`로 대사 명료도와 짧은 이음매 페이드를 점검하고, `remotion-captions`로 Workshop 자막의 두 줄 호흡을 정합니다. 표정이 충분히 읽히고 사용자가 채팅에서 챕터를 요청하지 않았으므로 `remotion-best-practices`, `hyperframes`, `media-use`, `yt-chapters`는 생략합니다.

<a id="고칠-때"></a>

## 멈출 지점과 다음 단계

사용자 채팅 요청이 없는 `별도 요청` Skill, 시안 비교 중 취향 카드를 활용하는 Skill, 격리된 VM 렌더러가 없는 그래픽 엔진 Skill, 사용권이 불분명한 소재 Skill처럼 조건이 맞지 않으면 적용을 멈춥니다. Skill 조회를 위임이나 자동 실행으로 취급하지 않습니다.

다음으로 현재 단계와 대상 엔진에 맞는 Skill만 골라 `edit.json`, `gfx/`, 또는 사용자 채팅 범위에 직접 반영한 뒤 Coordinator 채택이나 사용자 검토로 넘깁니다.

## 함께 읽기

[제작을 운영하는 Skill](https://github.com/soom-kang/film-flow/blob/v1.6.0/docs/skills.ko.md) · [엔진과 실행 환경](engines.ko.md) · [편집 재료](materials.ko.md)

[프로젝트 Skill 목록 · JSON](../workshop/skill-index.json)
