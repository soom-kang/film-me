# 프로젝트 스킬

[문서 목록](README.md) · [Film Me](../README.md)

## 제작 단계별 스킬 활용

Film Me는 로컬 스킬 13종을 제작 단계에 맞춰 활용합니다. 모든 스킬을 한 작품에 쓸 필요는 없습니다. 감독은 장면에서 해결할 문제를 먼저 정하고, 도움이 되는 스킬만 고릅니다.

| 시점 | 스킬 예시 | 활용 예 |
| --- | --- | --- |
| 취향 정리 | `taste-distillation` | 좋아하는 장면의 공통점을 연출 기준으로 정리합니다 |
| 관찰 | `watch` | 해제된 보호본에서 친구의 질문과 뒤이은 표정을 살핍니다 |
| 이야기와 편집 | `video-editing`, `yt-edit` | 질문, 반응, 빈 항구의 순서와 호흡, 리듬과 확대를 다듬습니다 |
| 자막 | `remotion-captions` | 말이 들리는 순간에 맞추고 표정을 가리지 않게 배치합니다 |
| 미디어 처리 | `ffmpeg` | 편집한 장면의 음량, 소리 이음매, 색을 조정합니다 |
| 공개 준비 | `yt-chapters` | 필요한 경우 완성된 흐름을 챕터로 정리합니다 |

예를 들어 항구에서 질문한 친구가 화면 밖으로 걸어 나가는 장면이라면, `watch`로 반응을 살핀 뒤 `video-editing`을 참고해 빈 화면의 길이를 정할 수 있습니다. 자막 없이도 상황이 잘 전달되면 자막 스킬은 생략합니다.

스킬 묶음에는 외부 엔진이 포함되지 않습니다. 스킬 문서가 별도 프로그램이나 서비스를 언급하면 사용 가능 여부, 자료 전송, 비용을 먼저 확인합니다. 실제 미리보기와 Master 출력은 [Workshop CLI](../workshop/README.md)를 기준으로 진행합니다. 비교 후보와 Audience에게는 로컬 스킬을 전달하지 않습니다.

실행 절차와 승인은 전역 `film-flow` v1.1.0의 workflow v7을, 접근 권한은 [작업 지침](../AGENTS.md)을 따릅니다. 스킬이 말하는 영상과 소리는 언제나 그 세션에 해제된 보호본입니다. 인물을 가리는 일은 스킬이 아니라 Workshop의 [보호 결정](../workshop/README.md#보호-결정)이 맡습니다.

## 언제 무엇을 쓰나

| 하고 싶은 일 | 스킬 |
| --- | --- |
| 참고 작품에서 원리와 빼기 기준 얻기 | [taste-distillation](../.agents/skills/taste-distillation/SKILL.md) |
| 전사문에서 컷 경계 후보 찾기 | [yt-edit](../.agents/skills/yt-edit/SKILL.md) |
| 이야기를 정하고 편집 시각으로 옮기기 | [video-editing](../.agents/skills/video-editing/SKILL.md) |
| 컷과 자막 의견을 표로 주고받기 | [openchatcut](../.agents/skills/openchatcut/SKILL.md) |
| 소리 이음매, 음량, 색 마감하기 | [ffmpeg](../.agents/skills/ffmpeg/SKILL.md) |
| 사용 조건을 아는 소재 배치하기 | [media-use](../.agents/skills/media-use/SKILL.md) |
| 한국어 대사 자막 만들기 | [remotion-captions](../.agents/skills/remotion-captions/SKILL.md) |
| 그래픽이 필요한지, 어떻게 구성할지 정하기 | [remotion-best-practices](../.agents/skills/remotion-best-practices/SKILL.md) |
| 그래픽의 정지 화면 배치와 시간표 만들기 | [remotion-markup](../.agents/skills/remotion-markup/SKILL.md) |
| 투명 그래픽의 움직임 설계하기 | [hyperframes](../.agents/skills/hyperframes/SKILL.md) |
| 얼굴을 가리지 않게 하거나 인물 뒤에 글자 두기 | [object-separation](../.agents/skills/object-separation/SKILL.md) |
| 실제로 재생해 보고 느낀 점 남기기 | [watch](../.agents/skills/watch/SKILL.md) |
| 유튜브 챕터 문구 쓰기 | [yt-chapters](../.agents/skills/yt-chapters/SKILL.md) |

비교 후보와 Audience의 격리된 세션에는 이 목록과 프로젝트 스킬을 건네지 않는다. 스킬을 모두 거칠 필요는 없다. 필요한 것만 부른다. 스킬은 새 역할이나 권한을 만들지 않는다.

## 출처

아래 이름과 커밋은 아이디어의 출처를 남긴 기록이다. 13개 스킬은 이 프로젝트에 맞춰 새로 썼으며, 원본 파일은 내려받거나 복사하지 않았다. 원본의 라이선스와 재사용 조건은 **확인 필요**다. 확인하기 전에는 원본의 글, 코드, 예시, 소재를 가져오지 않는다.

| 원본 이름 | 저장소 | 커밋 |
| --- | --- | --- |
| `ffmpeg` | `OpenMontageInc/OpenMontage` | `2e003e65fa99a0f329478a2c1cdcf26bc481933a` |
| `hyperframes` | `heygen-com/hyperframes` | `018e93a9156955fb7d081748b811a2be6ee30016` |
| `media-use` | `heygen-com/hyperframes` | `018e93a9156955fb7d081748b811a2be6ee30016` |
| `object-separation` | `Barty-Bart/motion-graphics` | `3d83d987d658601d8a1269eb691622bdcd427335` |
| `openchatcut` | `0xsline/OpenChatCut` | `43f4e08c3155e14fc0b01545cf6aa1890edab5a5` |
| `remotion-best-practices` | `remotion-dev/skills` | `2d814248b8204fd4ee081ec67a8d334f020a3b88` |
| `remotion-captions` | `remotion-dev/skills` | `2d814248b8204fd4ee081ec67a8d334f020a3b88` |
| `remotion-markup` | `remotion-dev/skills` | `2d814248b8204fd4ee081ec67a8d334f020a3b88` |
| `taste-distillation` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |
| `video-editing` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |
| `watch` | `bradautomates/claude-video` | `03ceb42f7fa2c4439aca01752118044baabffb8f` |
| `yt-chapters` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |
| `yt-edit` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |

## 로컬 역할과 차이

`이 프로젝트의 차이`는 원본을 평가한 내용이 아니라, 같은 이름의 스킬을 여기서 쓸 때 지키는 범위다.

| 스킬 | 목적 | 허용한 로컬 역할 | 이 프로젝트의 차이 |
| --- | --- | --- | --- |
| `ffmpeg` | 정해진 컷을 자연스럽게 마감 | 음량, 이음매, 색, 피부 보정의 세기 결정 | workshop이 정한 변환 순서만 쓰고 임의 필터를 만들지 않는다. 방향은 `orientation.json`에서만 정한다 |
| `hyperframes` | 그래픽 움직임 설계 | 투명하고 소리 없는 HTML과 움직임 표 작성 | 도구 설치, 외부 요청, 텔레메트리가 없다 |
| `media-use` | 소재를 알맞은 자리에 배치 | `workshop/materials/`의 소재 카드와 배치표 작성 | 소재를 검색하거나 생성하거나 내려받지 않는다 |
| `object-separation` | 인물과 글자의 앞뒤 관계 정리 | 손으로 정한 문자 여백과 허용된 알파 레이어 배치 | 글자 배치에만 쓴다. 인물 보호나 블러에 쓰지 않고 분리 모델도 쓰지 않는다 |
| `openchatcut` | 컷과 자막 의견 교환 | 사람이 채우는 교환표 작성과 의견 정리 | 편집 앱이나 서비스에 연결하지 않는다 |
| `remotion-best-practices` | 그래픽 구성 결정 | 필요 여부, 시간 기준, 층, 반복 규칙 결정 | Remotion 코드와 패키지를 쓰지 않는다 |
| `remotion-captions` | 읽기 편한 한국어 자막 | 로컬 전사문 교정, 줄 나눔, 시각 조정 | 자막의 시점과 줄바꿈은 이 스킬이 우선한다. 음성 인식은 기기 안의 MLX Whisper만 쓴다 |
| `remotion-markup` | 그래픽 정지 화면 설계 | SVG 배치와 컷 기준 시간표 작성 | 렌더 프로젝트를 만들지 않고 설계만 한다 |
| `taste-distillation` | 참고 작품에서 원리 추리기 | 관찰 카드와 빼기 기준 작성 | 작품을 수집하지 않고 블라인드 역할에 전달하지 않는다 |
| `video-editing` | 이야기를 편집으로 옮기기 | `story.md` 구상, PTS 기준 컷, 리듬과 확대 결정 | 목표 길이나 자동 편집 규칙을 두지 않는다 |
| `watch` | 실제 시청 감상 기록 | 해제된 영상 구간, 사진과 미리보기의 시각별 관찰 메모 | 비교 후보와 Audience는 이 스킬을 사용하지 않는다 |
| `yt-chapters` | 챕터 문구 작성 | 완성본 시각에 맞춘 문구 작성 | 검사 도구와 업로드 기능이 없다 |
| `yt-edit` | 컷 경계 후보 찾기 | 전사문 검색과 후보표 작성 | 말 없는 구간이나 군말을 자동으로 자르지 않는다 |

## 고칠 때

- 스킬 본문은 `.agents/skills/<name>/SKILL.md`에서만 고친다. `.claude/skills/`는 상대 링크다.
- 역할이나 범위가 바뀌면 위 표도 함께 고친다.
- 명령은 스킬에 옮겨 적지 않고 `workshop/README.md`로 연결한다.
