# 오프라인 VM에서 그래픽 한 개 렌더하기

[English](README.md) · **한국어** · [Film Me](../../README.ko.md) · [문서 찾아보기](../../docs/README.ko.md) · Workshop 1.5

내보낸 읽기 전용 `bundle` 폴더만 일회용 오프라인 VM으로 보내 무음 투명 ProRes 4444 영상(`output.mov`) 한 건과 `receipt.json`을 만듭니다. 호스트 Workshop은 Director 코드를 실행하지 않으며, 호스트에는 `/etc/film-me-renderer`를 만들지 마십시오. 실제 VM에서의 알파, 한글 글꼴, PNG, 타이밍 동작은 아직 확인되지 않았습니다.

[호스트에서 묶음을 보내고 결과 받기](#호스트에서-묶음을-보내고-결과-받기) · [입력 묶음과 소스 규칙](#입력-묶음과-소스-규칙) · [워커 옵션과 VM 준비](#워커-옵션과-vm-준비) · [반환 계약과 실패 상태](#반환-계약과-실패-상태)

![호스트에서 읽기 전용 묶음을 내보내고 오프라인 VM이 만든 투명 영상과 영수증만 되돌려 받아 검증합니다.](../../docs/figures/render.ko.svg)

[크게 보기](../../docs/figures/render.ko.svg) · [HTML 원본](../../docs/figures/render.ko.html)

<a id="한-건을-그리는-순서"></a>

## 호스트에서 묶음을 보내고 결과 받기

계약 `1.4`와 `1.5`의 본편 그래픽은 `--packet` 없이 작업을 바로 반출하고 반입합니다.

Film Me 루트에서 `workshop`은 `.venv/bin/python -m workshop`을 뜻합니다. `RUN_ID`를 현재 Run ID로 바꿉니다. 요청 번호 `q07`과 작업 번호 `j01`은 따로 정해집니다.

```bash
workshop gfx export --run RUN_ID --rev r01 --request q07
```

1. 호스트 응답의 `job_id`를 확인합니다. `state`가 `held`이고 `code`가 `render`일 때 응답의 `bundle`과 `return`을 사용합니다. 두 경로는 프로젝트 루트 기준입니다. `ready`이면 다시 렌더할 필요가 없습니다. `failed` 또는 `unknown`이면 멈춥니다.
2. `job_id`가 `j01`이라면 `work/film-flow/RUN_ID/private/graphics/j01/bundle/`만 VM에 읽기 전용으로 복사합니다. 아래 워커 명령에서 별도의 빈 출력 폴더를 지정합니다. `{"id":"j01","state":"rendered","frames":75}`는 VM 렌더가 끝났다는 뜻입니다.
3. `output.mov`와 `receipt.json`만 호스트의 `work/film-flow/RUN_ID/private/graphics/j01/return/`에 넣습니다. 반입할 때도 `--id`에 같은 `job_id`를 씁니다. 그림을 수정했다면 새 요청 번호를 사용합니다.

```bash
workshop gfx accept --run RUN_ID --id j01
```

호스트가 `ready`를 반환한 뒤에 영상을 사용합니다. 작업을 마치면 VM을 폐기합니다.

**재개 전용**(`1.2`–`1.3`)에서는 `.venv/bin/python -m workshop gfx export`(Pilot은 `--candidate`), 흑백 배경 터미널 확인이 포함된 `accept`, `gfx status`, `gfx revoke --reason REASON`을 쓰며 패킷, `run.json`, `private/boundary.json`을 다시 검사합니다.

<a id="받는-소스"></a>

## 입력 묶음과 소스 규칙

워커는 숨김 파일을 무시하고 예상 밖의 파일을 거부합니다. 묶음에는 `job.json`(`id`, `engine`, `size`, `frames`, `fps`, `seed`, `props`, `renderer`, `bundle_digest`), `index.tsx`나 `index.html` 한 개, 필요시 `kit/`(`.ts`/`.tsx` 또는 `film.css`)만 담습니다.

- Remotion(`index.tsx`)은 `./kit`, `react`, `remotion`만 가져오며 `frame`, `fps`, `width`, `height`, `durationFrames`, `seed`, `props`를 받는 기본 컴포넌트 하나를 내보냅니다.
- HyperFrames(`index.html`)는 `window.film`과 CSS 모션을 쓰며 `kit-`, `var(--ink)`, `var(--accent)` 사용 시 `film.css`를 불러옵니다.
- 규격은 짝수 `16`–`1920x1080`, 최대 `900`프레임, 소스 `256 KB`, `props` `16 KB`(자료형 엄격 구분)입니다. 작업에 지정된 대로 계약 1.5 본편은 `25` fps, 기존 계약은 `30` fps를 씁니다. 1.5 Pilot과 조합 시안에는 [내장 효과](../EFFECTS.ko.md)를 씁니다. 주소, 외부 파일, 통신, 현재 시각, 난수를 금지하며 미수정 템플릿은 `materials`에 `ID@VERSION`으로 적습니다.

<a id="worker-옵션"></a>
<a id="vm-준비"></a>

## 워커 옵션과 VM 준비

```bash
node /opt/film-me-renderer/worker.mjs \
  --input /mnt/bundle --output /home/render/out \
  --browser /opt/chrome-headless-shell/chrome-headless-shell --ffmpeg /usr/bin/ffmpeg
```

| 옵션 | 값 |
| --- | --- |
| `--input`, `--output` | 필수 입력 묶음 폴더와 빈 출력 폴더 |
| `--browser`, `--ffmpeg` | `chrome-headless-shell`과 `prores_ks` 지원 FFmpeg의 절대 경로 |
| `--hyperframes` | HyperFrames `0.10.58`의 절대 경로 |
| `--font` | 한글 글꼴(기본값 macOS `/System/Library/Fonts/AppleSDGothicNeo.ttc`, Linux `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`) |
| `--work`, `--minutes` | 임시 상위 폴더와 `1`–`240`분 제한(기본 `20`) |

작업이나 호스트 마운트 없이 온라인 상태에서 게스트를 준비합니다. Node.js `20+`, FFmpeg, `chrome-headless-shell`, `/bin/ps`(`procps`), 시스템 한글 글꼴(Linux의 Noto Sans CJK KR은 Apple SD Gothic Neo와 다르게 보입니다), HyperFrames `0.10.58`을 설치합니다. `node_modules`를 제외하고 `package.json`, `package-lock.json`, `*.mjs`, `*.tsx`를 `/opt/film-me-renderer/`에 복사해 `npm ci --ignore-scripts --no-audit --no-fund`를 실행하며 `npm install`은 쓰지 않습니다. 게스트에만 빈 `/etc/film-me-renderer`와 비권한 워커 계정을 만들고 네트워크, 클립보드, 호스트 소켓을 제거하며 디스크와 메모리를 제한합니다. `workshop/renderer`가 바뀌면 이미지를 다시 만듭니다.

### 보안 패치 후 VM 전환

Remotion `4.0.550`이 지정한 `semver@7.5.3`에만 [버전 범위 해석 취약점](https://github.com/advisories/GHSA-rfgr-cjwv-66j6)을 수정한 `7.8.6`을 적용합니다. Remotion을 업데이트할 때는 패치가 포함된 의존성으로 바뀌었는지 확인한 뒤 불필요해진 `overrides` 항목을 제거하세요.

두 npm 파일이 렌더러 식별값에 포함됩니다. 새 묶음을 처리하기 전에 **Remotion과 HyperFrames 모두** 호스트와 같은 커밋으로 VM 이미지를 다시 만드세요. 이미 반입한 그래픽은 그대로 둡니다. 대기 중인 이전 묶음은 새 VM에 넣지 마세요. 진행 중인 렌더가 없는지 확인한 뒤 계약 1.4와 1.5에서는 새 요청 번호로 다시 내보내세요. 기존 번호는 원래 작업을 가리킵니다.

<a id="묶음과-영수증"></a>
<a id="멈출-때"></a>

## 반환 계약과 실패 상태

`receipt.json`은 `id`, `engine`, `bundle_digest`, `input_digest`, `runtime`, `sha256`을 담습니다. SHA-256 다이제스트는 정렬된 `hash  name` 줄을 해시합니다(`bundle_digest`는 소스와 `kit/`, `input_digest`는 `job.json` 포함, `renderer`는 렌더러 파일과 락파일). `runtime`은 버전과 도구·글꼴 해시 앞 16자를 기록합니다. 영수증에는 서명이 없습니다.

예상 밖의 파일, 락파일이나 다이제스트 불일치, 다른 HyperFrames 버전, 시간 초과, 강제 종료 시 멈추고 VM을 폐기합니다. `receipt.json` 없는 `output.mov`는 쓰지 않습니다. 오류 시 워커는 번들러, 브라우저, 하위 프로세스를 종료한 뒤 임시 파일을 지우며, 종료를 확인하지 못하면 임시 파일을 남기고 결과물을 쓰지 않습니다. VM이 없으면 선택 그림을 생략하고 필수 효과는 대화에서 사용자에게 묻습니다.

## 함께 읽기

[그래픽과 장면 합성](../../docs/graphics.ko.md) · [중단된 로컬 작업 복구](../../docs/recovery.ko.md) · [Workshop CLI와 edit.json](../README.ko.md)
