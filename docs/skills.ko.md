# 프로젝트 스킬

[English](skills.md) · **한국어** · [Film Me](../README.ko.md) · [문서 목록](README.ko.md)

Film Me v1.2.0의 [스킬 카탈로그](../workshop/skill-index.json)에는 프로젝트가 직접 쓴 활용 가이드 27개가 있습니다. 사용자가 이 중 필요한 가이드를 감독에게 건넵니다. 감독은 장면에 맞게 응용하거나 기존 컷만으로 충분하면 생략합니다.

![사용자가 찾은 가이드 중 감독에게 건넨 항목만 검색할 수 있는 과정](figures/skills.ko.svg)

[도식 크게 보기](figures/skills.ko.svg) · [HTML 원본](figures/skills.ko.html)

실행 절차와 승인은 전역 `film-flow` v1.2.0의 workflow v7을, 접근 권한은 [작업 지침](../AGENTS.md)을 따릅니다. 감독이 보고 듣는 영상과 소리는 그 세션에 허락된 보호본으로 한정됩니다. 화면 속 인물은 Workshop의 [보호 결정](../workshop/README.ko.md#보호-결정)에 따라 가립니다.

## clone 범위

**새 Mac에서도 외부 스킬을 따로 설치하지 않고 27개 가이드를 모두 찾아볼 수 있습니다.** 개별 스킬의 전체 안내 파일인 `SKILL.md`는 13개가 들어 있습니다. [27개 목록](#27개-목록)에서 스킬별로 확인하세요.

| 묶음 | 개수 | clone한 저장소의 상태 |
| --- | --- | --- |
| 프로젝트판 | 7 | `SKILL.md`가 있고 개발 기기의 파일과 같습니다 |
| 개발 기기에서 외부 설치본으로 바뀐 스킬 | 6 | 저장소의 프로젝트판 `SKILL.md`가 있습니다. 개발 기기의 설치본과 내용이 다릅니다 |
| 외부 설치본만 쓰던 스킬 | 14 | `SKILL.md`가 없습니다. 프로젝트 사용법만 있습니다 |

`.claude/skills/`의 링크 13개는 `.agents/skills/`에 있는 같은 13개를 가리킵니다. 개발 기기에는 외부 설치본 20개(6개와 14개)가 있습니다. v1.2.0 배포 때 사용자가 별도로 관리하던 설치본과 추가 링크, `skills-lock.json`은 로컬에 남겼습니다. 스킬별 재배포 조건도 확인이 필요했습니다. 새로 clone해도 이 설치 상태는 자동으로 복원되지 않습니다.

**외부 스킬을 설치해도 감독의 권한은 그대로입니다.** [카탈로그 구현](../workshop/catalog.py)은 프로젝트 가이드를 읽습니다. 설치된 `SKILL.md`나 스크립트를 찾아 감독에게 넘기거나 실행하지 않습니다. 감독은 사용자가 자기 세션에 전달한 항목만 검색할 수 있습니다.

## 지식과 실행은 다릅니다

스킬 문서가 있다는 사실은 그 엔진을 실행할 수 있다는 뜻이 아닙니다. 편집, 자막, 합성, 출력은 [Workshop](../workshop/README.ko.md)이 하고, 감독이 그린 TSX와 HTML은 [렌더 VM](../workshop/renderer/README.ko.md)에서만 그립니다. v1.2.0에서 요청, VM 렌더, 결과 받기, 편집 배치, Master까지의 경로를 코드로 연결했지만 **아직 한 번도 실행하지 않았습니다.** Remotion 4.0.550과 React 19.3.1은 의존성만 설치했고, 렌더용 브라우저와 VM은 준비하지 않았습니다. HyperFrames는 의존성에 없습니다.

| 지금 상태 | 뜻 |
| --- | --- |
| 가이드 | 편집 판단에 바로 참고합니다. 결과는 `edit.json`과 `story.md`에 옮깁니다 |
| 선택 | 장면에 필요하고 허가된 환경이 있을 때만 참고합니다 |
| 연구, 참고 | 참고작 연구나 구현자의 이해에만 씁니다 |
| 별도 요청 | 사용자가 따로 요청할 때만 씁니다. 기본 납품물에 넣지 않습니다 |
| P1 | Remotion 그래픽과 Workshop의 자막 스타일을 설계할 때 참고합니다 |
| P2 | HyperFrames 그래픽, Remotion 경로 그림, Workshop의 장면 합성에 참고합니다 |

P1과 P2는 v1.2.0에서 기능을 추가한 순서입니다. 실행 도구는 카탈로그의 `engine`을 보세요. 예를 들어 `remotion-captions`는 P1, `object-separation`은 P2이지만 둘 다 `workshop`을 씁니다. 기존 자막 모양을 바꾸거나 사람 뒤에 글자를 놓을 때는 VM이 필요 없습니다. 새 TSX나 HTML을 그릴 때만 [렌더 VM](getting-started.ko.md#그래픽을-쓸-때만-준비할-것)이 필요합니다.

원격 가져오기, 텔레메트리, 설치, 업로드, 자동 평가를 요구하는 지침은 따르지 않습니다. 비용이나 자료 전송이 필요하면 사용자에게 먼저 묻습니다. 스킬은 새 역할, 권한, 승인 단계를 만들지 않습니다.

## 장면에서 고르기

| 하고 싶은 일 | 먼저 볼 스킬 |
| --- | --- |
| 좋아하는 장면의 공통점을 연출 기준으로 정리하기 | `taste-distillation` |
| 그 기준을 이번 컷에 쓸지 뺄지 정하기 | `taste-application` |
| 해제된 보호본에서 질문과 뒤이은 표정 살피기 | `watch` |
| 이야기, 순서, 호흡을 편집 시각으로 옮기기 | `video-editing`, `yt-edit` |
| 자막의 줄 나눔과 읽는 호흡 정하기 | `remotion-captions` |
| 음량, 소리 이음매, 색 마감하기 | `ffmpeg` |
| 얼굴을 피해 글자 자리 잡기, 사람 뒤에 글자 놓기 | `object-separation` |
| 새 그림을 그릴지 정하고 TSX로 쓰기 | `remotion-best-practices`, `remotion-markup` |
| 그림이 나타나고 머무는 완급 정하기 | `remotion-motion-graphics` |
| 이동을 단순한 선으로 보여 주기 | `remotion-maps` |

예를 들어 항구에서 질문한 친구가 화면 밖으로 걸어 나가는 장면이라면, `watch`로 반응을 살핀 뒤 `video-editing`을 참고해 빈 화면의 길이를 정할 수 있습니다. 자막 없이도 상황이 잘 전달되면 자막 스킬은 생략합니다.

## 고른 사용법을 감독에게 전달하기

친구들이 항구로 가는 길을 간단한 선으로 보여 주고 싶다면 `remotion-maps`를 찾아볼 수 있습니다. clone에는 이 스킬의 `SKILL.md`가 없지만, 카탈로그에는 프로젝트가 쓴 다음 사용법이 있습니다.

> 실제 축척 대신 순서와 방향이 읽히는 단순한 선을 쓴다.

사용자는 v1.2.0 Run에서 자신의 터미널로 목록을 찾아보고 고른 항목을 감독에게 건넵니다. 한 세션에 허락한 자료 묶음을 **packet**이라고 합니다. 아래 예시의 값은 현재 작품에 맞게 바꾸세요.

- `RUN_ID`는 현재 작품의 `run.json`에 적힌 `run` 값입니다.
- `director2`는 사용자가 [본편용 `guard packet`](../workshop/README.ko.md#승인-1-뒤에-본편-권한을-새로-줍니다)에서 `--name`으로 정한 이름의 예입니다. 현재 감독 세션과 편집본에 배정한 이름을 씁니다. 후보 시절의 packet은 쓸 수 없습니다.

먼저 사용자가 `browse`로 이 기기의 목록을 찾습니다.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID browse --kind skill --word map --detail
```

결과에서 `remotion-maps`의 `ref` 전체를 복사해 아래 `skill-remotion-maps@VERSION` 자리에 넣습니다. `VERSION`은 이 항목의 버전입니다. Film Me의 릴리스 번호를 적지 않습니다.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID give --packet director2 \
  --item skill-remotion-maps@VERSION --detail
```

사용자가 화면에 나온 수신 세션과 내용을 확인하고 packet 이름을 입력하면 Workshop이 선택한 가이드를 전달합니다. 결과의 `state`가 `ready`이면 `delivery`에 전달 번호가 표시됩니다. `give`에서 `--detail`을 빼면 용도와 제한을 담은 요약만 가고, 위와 같은 사용법 문장은 빠집니다.

감독이 검색을 요청하면 로컬 Workshop이 다음과 같이 `find`로 처리합니다.

```bash
.venv/bin/python -m workshop catalog --run RUN_ID find --packet director2 --word map
```

`find`는 이미 전달받은 항목의 번호와 전달 내역을 돌려줍니다. `empty`는 이 packet에서 지금 검색 조건에 맞는 항목이 없다는 뜻입니다. 다른 곳에 무엇이 있는지는 알 수 없습니다. 새 항목이 필요하면 사용자가 다시 골라 전달합니다. 전체 옵션은 [재료 목록](../workshop/README.ko.md#재료-목록)에 있습니다.

지정했거나 승인 1에서 고른 감독만 항목을 받을 수 있습니다. **비교 후보와 Audience에게는 이 목록과 프로젝트 스킬을 전달하지 않습니다.** 감독에게 가는 내용은 카탈로그에 있는 사용법, 제한, 분류입니다. `SKILL.md`의 원문이나 스크립트는 넣지 않습니다.

여기까지 하면 감독은 경로를 그리는 원칙을 참고할 수 있습니다. 실제로 선을 움직이려면 사용자가 [경로 키트](../workshop/kit/route.tsx)도 따로 건네거나 감독이 직접 TSX를 씁니다. 그 코드는 렌더 VM에서 Remotion으로 그립니다. GPS나 외부 지도 타일을 불러오는 기능은 없습니다.

## 27개 목록

각 가이드의 본문은 [skill-index.json](../workshop/skill-index.json)에 있습니다. ‘clone의 `SKILL.md`’는 v1.2.0 태그 기준입니다. 스킬 이름을 누르면 현재 열어 둔 저장소의 파일로 이동합니다. ‘출처’의 `lock`은 개발 기기에 외부 설치본이 있다는 뜻입니다. ‘수정됨’으로 표시한 여섯 개는 로컬에서 열면 태그와 다른 내용이 보일 수 있습니다.

| 스킬 | clone의 `SKILL.md` | 출처 | 지금 상태 | 범위와 제한 |
| --- | --- | --- | --- | --- |
| [video-editing](../.agents/skills/video-editing/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | 가이드 | 사건, 컷, 타임라인을 정해 `edit.json`으로 옮긴다. 목표 길이나 자동 편집 규칙을 두지 않는다 |
| [taste-distillation](../.agents/skills/taste-distillation/SKILL.md) | 있음 | 프로젝트판 | 가이드 | 관찰과 해석, 재사용과 생략 조건을 나눈다 |
| `taste-application` | 없음 | lock | 가이드 | 카드의 색과 리듬을 이번 컷에 쓸지 정한다. fal 제작 경로는 쓰지 않는다 |
| `taste` | 없음 | lock | 선택 | 빛과 질감의 어휘만 필요할 때 참고한다. 장르를 강제하지 않는다 |
| `content-engine` | 없음 | lock | 별도 요청 | 제목, 설명, 숏폼 기획 초안. 게시하지 않는다 |
| [hyperframes](../.agents/skills/hyperframes/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | 그래픽 P2 | 로컬 HTML/CSS와 SVG 그래픽. 최종 편집과 출력은 Workshop이 맡는다 |
| `hyperframes-cli` | 없음 | lock | 그래픽 P2 | 격리 렌더와 형식 변환만 대상이다. beacon, 업로드, 공개 프리뷰, 원격 렌더는 쓰지 않는다 |
| `hyperframes-registry` | 없음 | lock | 그래픽 P2 | 미리 승인한 로컬 블록만 대상이다. 새 add와 피드백 전송은 쓰지 않는다 |
| [media-use](../.agents/skills/media-use/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | 선택 | 사용권을 확인한 이미지와 아이콘의 배치. 음악, 음성, 효과음 생성은 쓰지 않는다 |
| `reverse-any-video` | 없음 | lock | 연구 | 허락받은 참고 구간의 리듬과 배치 원리만 카드로 남긴다. 복제와 다운로드는 하지 않는다 |
| `style-sampling` | 없음 | lock | 선택 | 필요한 정보 장면에만 응용한다. 여행 전체에 일괄 적용하지 않는다 |
| `ffmpeg-skill` | 없음 | lock | 참고 | 구현자가 필터와 인자의 뜻을 찾아본다. 스크립트 실행과 자동 평가는 하지 않는다 |
| [ffmpeg](../.agents/skills/ffmpeg/SKILL.md) | 있음 | 프로젝트판 | 가이드 | 대화와 현장음, 색, 컷 이음매를 Workshop 설정으로 옮긴다 |
| [remotion-best-practices](../.agents/skills/remotion-best-practices/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | 그래픽 P1 | 필요한 하위 가이드만 고른다. 안에 같은 이름의 스킬이 있으면 최상위 등록본을 쓴다 |
| [remotion-markup](../.agents/skills/remotion-markup/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | 그래픽 P1 | TSX 그래픽, 행 배치, 프레임 기준 움직임 |
| [remotion-captions](../.agents/skills/remotion-captions/SKILL.md) | 있음, 프로젝트판 | lock, 수정됨 | P1 · Workshop | 글자 모양과 읽는 호흡을 Workshop의 글자 스타일로 옮긴다. 발화 시각은 `cue`가 정하고, 그림으로 그린 글자는 자막을 대신하지 않는다 |
| `remotion-render` | 없음 | lock | 그래픽 P1 | 투명 PNG와 ProRes 4444 조각만 대상이다. Master를 출력할 권한이 없다 |
| `remotion-studio` | 없음 | lock | 선택 | 렌더 VM 안에서 사용자만 그래픽을 본다. 자동 저장으로 판을 바꾸지 않는다 |
| `remotion-elements` | 없음 | lock | 그래픽 P1 | 사용권을 확인한 로컬 요소만 대상이다. 외부 가져오기는 따로 승인받는다 |
| `remotion-maps` | 없음 | lock | 그래픽 P2 | 허용된 로컬 지도나 직접 그린 경로와 공개 지명. GPS와 외부 타일은 쓰지 않는다 |
| `remotion-motion-graphics` | 없음 | lock | 그래픽 P1 | 곡선과 순차 등장 기법. 두 감독 모두 고를 수 있다. 강제 레이어, 상시 움직임, 자동 검수는 쓰지 않는다 |
| `video-use` | 없음 | lock | 가이드 | 대화별 편집과 그래픽 아이디어만 참고한다. 별도 전사와 자동 위임은 쓰지 않는다 |
| [object-separation](../.agents/skills/object-separation/SKILL.md) | 있음 | 프로젝트판 | P2 · Workshop | 사람 주변 여백과 앞뒤 관계를 설계해 `composites`로 옮긴다. 분리 연산은 Workshop만 한다 |
| [openchatcut](../.agents/skills/openchatcut/SKILL.md) | 있음 | 프로젝트판 | 선택 | 컷과 자막 의견을 표로 정리해 새 판에 반영한다 |
| [watch](../.agents/skills/watch/SKILL.md) | 있음 | 프로젝트판 | 가이드 | 실제로 보고 들은 범위와 누락을 적는다. 블라인드 역할에는 전달하지 않는다 |
| [yt-chapters](../.agents/skills/yt-chapters/SKILL.md) | 있음 | 프로젝트판 | 별도 요청 | 승인판의 챕터 초안. 공개와 업로드는 하지 않는다 |
| [yt-edit](../.agents/skills/yt-edit/SKILL.md) | 있음 | 프로젝트판 | 가이드 | 허가된 전사에서 컷 후보를 찾고 그 영상과 소리를 다시 본다 |

## 출처와 사용권

### 외부 설치본 20개

개발 기기의 설치본은 로컬 `skills-lock.json`으로 관리합니다. 아래 표는 v1.2.0을 만들 때 참고한 출처와 커밋입니다. 다른 Mac에서 같은 원문을 읽으려면 각 저장소의 사용 조건을 확인하고 해당 버전을 따로 준비해야 합니다. 같은 이름의 프로젝트판을 덮어쓰면 기존 파일이 바뀝니다. 원문만 비교하려면 별도 폴더에 보관하세요.

| 저장소 | 잠금 커밋 | 스킬 |
| --- | --- | --- |
| `affaan-m/ECC` | `88e768f59660` | `video-editing`, `taste-application`, `taste`, `content-engine` |
| `heygen-com/hyperframes` | `70b8ac7b4526` | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling` |
| `remotion-dev/skills` | `2d814248b820` | `remotion-best-practices`, `remotion-markup`, `remotion-captions`, `remotion-render`, `remotion-studio`, `remotion-elements`, `remotion-maps` |
| `haidrrrry/claude-remotion-skill` | `f76b998b8835` | `remotion-motion-graphics` |
| `kajisho5/ffmpeg-skill` | `6e452fe4f3f1` | `ffmpeg-skill` |
| `browser-use/video-use` | `43cfc5668335` | `video-use` |

라이선스와 재배포 조건은 스킬마다 **확인 필요**입니다. 스킬의 사용권과 그 스킬이 다루는 엔진, 폰트, 소재의 사용권도 따로 확인합니다. 확인하기 전에는 원문, 코드, 예시, 소재를 다른 곳에 옮기거나 배포하지 않습니다.

### 프로젝트판 7개

아래 이름과 커밋은 아이디어의 출처를 남긴 기록입니다. 스킬은 이 프로젝트에 맞춰 새로 썼고 원본 파일을 내려받거나 복사하지 않았습니다. 원본의 라이선스와 재사용 조건은 **확인 필요**입니다.

| 원본 이름 | 저장소 | 커밋 |
| --- | --- | --- |
| `ffmpeg` | `OpenMontageInc/OpenMontage` | `2e003e65fa99a0f329478a2c1cdcf26bc481933a` |
| `object-separation` | `Barty-Bart/motion-graphics` | `3d83d987d658601d8a1269eb691622bdcd427335` |
| `openchatcut` | `0xsline/OpenChatCut` | `43f4e08c3155e14fc0b01545cf6aa1890edab5a5` |
| `taste-distillation` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |
| `watch` | `bradautomates/claude-video` | `03ceb42f7fa2c4439aca01752118044baabffb8f` |
| `yt-chapters` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |
| `yt-edit` | `Jakeschincariol/youtube-agent-skill` | `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` |

### 설치본으로 바뀐 6개의 이전 기록

v1.1.0 문서는 아래 여섯 개도 프로젝트판으로 기록했습니다. 이 커밋은 그때 참고한 아이디어의 출처이며 **개발 기기에 지금 설치된 버전을 뜻하지 않습니다.**

| 이름 | 저장소 | 당시 참고한 커밋 |
| --- | --- | --- |
| `hyperframes`, `media-use` | `heygen-com/hyperframes` | `018e93a9156955fb7d081748b811a2be6ee30016` |
| `remotion-best-practices`, `remotion-captions`, `remotion-markup` | `remotion-dev/skills` | `2d814248b8204fd4ee081ec67a8d334f020a3b88` |
| `video-editing` | `affaan-m/ECC` | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` |

## 고칠 때

- 프로젝트판의 본문은 `.agents/skills/<name>/SKILL.md`에서만 고칩니다. `.claude/skills/`는 상대 링크입니다.
- 기기에 외부 설치본, 추가 링크, `skills-lock.json`이 있다면 사용자가 요청할 때만 고칩니다. 이미 수정된 여섯 개를 원문으로 되돌리지 않습니다.
- 상태나 범위가 바뀌면 위 목록과 `workshop/skill-index.json`을 함께 고칩니다. 실제로 실행하기 전에는 엔진이 동작한다고 쓰지 않습니다.
- 명령은 스킬에 옮겨 적지 않고 `workshop/README.md`로 연결합니다.
