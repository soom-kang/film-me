# 격리 렌더러

[English](README.md) · **한국어** · [Film Me](../../README.ko.md) · [문서 목록](../../docs/README.ko.md)

감독이 쓴 그래픽 코드 한 건을 네트워크가 없는 일회용 VM에서 투명한 무음 영상으로 만듭니다. 계약 1.2 또는 1.3 Run에서만 씁니다.

![작업 묶음만 렌더 VM으로 옮기고 무음 투명 영상과 영수증만 받는 순서](../../docs/figures/render.ko.svg)

[도식 크게 보기](../../docs/figures/render.ko.svg) · [HTML 원본](../../docs/figures/render.ko.html)

**호스트에는 이 코드를 실행하는 명령이 없습니다.** 빠뜨린 것이 아니라 일부러 두지 않았습니다. 호스트의 Workshop은 묶음을 만들고 돌아온 영상을 받기만 하며, 옮기는 일은 사용자가 직접 합니다. VM이 없으면 선택 그래픽은 빼고 편집할 수 있습니다. 필수 그래픽이 있으면 멈추고 사용자에게 알립니다. 호스트에 `/etc/film-me-renderer`를 만들어 이 제한을 우회하지 마세요.

> 이 버전은 실제 VM에서 아직 돌려 보지 않았습니다. 설치, 투명도, 한국어 글꼴, HyperFrames의 PNG 출력 옵션, 걸리는 시간은 모두 확인이 필요합니다.

## 한 건을 그리는 순서

1번과 3번은 사용자가 호스트 터미널에서 직접 확인합니다. 아래 `q07`은 감독이 정한 요청 번호이고 `j01`은 Workshop이 따로 발급한 작업 번호의 예입니다. `RUN_ID`와 `j01`은 실제 Run과 `gfx export` 결과에 맞게 바꾸세요.

1. 호스트에서 [허가된 그래픽 요청](../README.ko.md#그래픽)을 묶음으로 만듭니다. 지정 감독의 Pilot에서만 `--rev` 대신 `--candidate`를 씁니다.

   ```bash
   .venv/bin/python -m workshop gfx export --run RUN_ID --rev r01 --request q07
   ```

   Run의 `private/graphics/j01/bundle/`에 묶음이 생깁니다. 그 폴더만 VM에 읽기 전용으로 옮깁니다. 파일은 소유자만 읽을 수 있으므로 VM의 렌더 계정이 소유하게 둡니다.

2. VM에서 그립니다. `--output`은 비어 있어야 하고 `--input` 밖에 있어야 합니다.

   ```bash
   node /opt/film-me-renderer/worker.mjs \
     --input /mnt/bundle --output /home/render/out \
     --browser /opt/chrome-headless-shell/chrome-headless-shell --ffmpeg /usr/bin/ffmpeg
   ```

   끝나면 `{"id":"j01","state":"rendered","frames":75}`처럼 알립니다. `rendered`는 VM에서 그리기를 마쳤다는 뜻일 뿐, 아직 쓸 수 있는 그래픽이 아닙니다.

3. VM에서 나온 `output.mov`와 `receipt.json`만 `private/graphics/j01/return/`에 두고 받아들입니다. 검은 바탕과 흰 바탕에서 재생되는 그림을 끝까지 본 뒤 확인합니다.

   ```bash
   .venv/bin/python -m workshop gfx accept --run RUN_ID --id j01
   ```

   확인을 마치면 호스트가 그린 packet, `run.json`의 감독, `private/boundary.json`의 역할·모델·세션, 자료와 재료의 허락을 다시 읽습니다. 보는 동안 하나라도 바뀌었으면 받아들이지 않습니다. `ready`는 여기까지 통과한 그래픽에 호스트만 붙이는 상태입니다.

4. 쓴 VM은 버리고, 다음 그래픽은 준비해 둔 이미지에서 새로 시작합니다.

`gfx status --run RUN_ID [--id j01]`로 상태를 보고 `gfx revoke --run RUN_ID --id j01 --reason 이유`로 거둡니다. 거둔 그림은 이름이나 요청 번호를 바꿔도 다시 들어오지 못합니다. 받아들인 뒤에도 packet을 거두거나 감독이나 실작 허용 기록이 바뀌면, 재료를 쓰지 않은 그래픽까지 `ready`가 아니라 `held`로 나옵니다. [상태별 대응](../README.ko.md#새-그림-그리기)도 확인하세요.

## worker 옵션

| 옵션 | 값 |
|---|---|
| `--input` | 묶음 폴더. 필수 |
| `--output` | 빈 폴더. 필수 |
| `--browser` | chrome-headless-shell 실행 파일의 절대 경로. 필수 |
| `--ffmpeg` | `prores_ks` 인코더가 있는 ffmpeg의 절대 경로. 필수 |
| `--hyperframes` | 설치한 hyperframes 패키지 폴더의 절대 경로. HyperFrames 그래픽에만 필수 |
| `--font` | 한국어 글꼴 파일. 빼면 아래 표의 기본 경로 |
| `--work` | 임시 폴더를 만들 곳. 빼면 시스템 임시 폴더 |
| `--minutes` | 전체 시간 한도. 1~240, 기본 20 |

## VM 준비

내려받기는 이미지를 준비할 때만 합니다. 이때 묶음, 촬영본, 호스트 폴더를 연결하지 않습니다. 준비가 끝나면 네트워크 장치를 빼고 그 상태를 이미지로 저장합니다.

1. Node.js 20 이상, ffmpeg, chrome-headless-shell, `/bin/ps`를 설치합니다. Debian 계열에서 `ps`는 `procps`에 있습니다.
2. 이 폴더의 `package.json`, `package-lock.json`, `*.mjs`, `*.tsx`를 고치지 않고 `/opt/film-me-renderer/`에 복사합니다. 호스트의 `node_modules`는 옮기지 않습니다. 그 폴더에서 다음을 실행합니다.

   ```bash
   npm ci --ignore-scripts --no-audit --no-fund
   ```

   `npm install`은 `package-lock.json`을 고칠 수 있으므로 VM에서 쓰지 않습니다. 이 파일이 없거나 한 바이트라도 다르면 worker가 그리지 않고, 호스트에 없으면 `gfx export`가 멈춥니다.
3. HyperFrames를 쓰려면 0.10.58을 다른 폴더에 설치합니다. 이 버전이 아니면 실행하지 않습니다.
4. 시스템 글꼴 폴더에 한국어 글꼴을 둡니다. 렌더링 중에는 임시 홈을 쓰므로 사용자 글꼴 폴더는 보이지 않습니다.

   | 게스트 | 글꼴 | 기본 경로 |
   |---|---|---|
   | macOS | Apple SD Gothic Neo | `/System/Library/Fonts/AppleSDGothicNeo.ttc` |
   | Linux | Noto Sans CJK KR | `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc` |

   Workshop의 자막과 지명은 호스트에서 Apple SD Gothic Neo로 그립니다. Linux 게스트에서 그린 글자는 자막과 모양이 다릅니다.
5. 관리자 권한으로 빈 파일 `/etc/film-me-renderer`를 만들고, worker를 실행할 일반 계정을 따로 만듭니다.
6. 네트워크 장치, 공유 클립보드, 호스트 소켓을 모두 뺍니다. 공유 폴더를 쓰면 묶음은 읽기 전용으로, 빈 출력 폴더 하나만 쓰기로 연결합니다. 메모리와 디스크 한도는 VM 설정에서 정합니다.

Remotion, HyperFrames, 브라우저, 글꼴의 사용 조건은 각각 확인하세요. Remotion은 회사 규모에 따라 유료 라이선스가 필요할 수 있습니다.

`workshop/renderer`를 고치거나 올리면 이미지도 다시 준비해야 합니다. 묶음에 적힌 값과 VM의 렌더러 파일이 다르면 그리지 않습니다.

## 묶음과 영수증

묶음에는 다음 파일만 있습니다. 다른 파일이 있으면 거절하고, 이름이 점으로 시작하는 숨은 파일은 무시합니다.

| 파일 | 내용 |
|---|---|
| `job.json` | `id`, `engine`, `size`, `frames`, `fps`, `seed`, `props`, `renderer`, `bundle_digest` |
| `index.tsx` 또는 `index.html` | 감독의 소스 하나 |
| `kit/` | 소스가 키트를 쓸 때만. Remotion은 `.ts`와 `.tsx` 전체, HyperFrames는 `film.css` |

`receipt.json`에는 `id`, `engine`, `bundle_digest`, `input_digest`, `runtime`, `sha256`만 있습니다.

- 파일마다 바이트의 SHA-256을 구해 이름순으로 `해시  이름` 한 줄씩 잇고, 그 글의 SHA-256을 묶음의 값으로 씁니다.
- `bundle_digest`는 소스와 키트의 값입니다. worker가 다시 세어 `job.json`과 다르면 멈춥니다.
- `input_digest`는 `job.json`까지 더한 값입니다. worker가 실제로 읽은 바이트에서 세며, 호스트는 기록해 둔 값과 다르면 받지 않습니다.
- `renderer`는 `package.json`, `package-lock.json`, `*.mjs`, `*.tsx`를 같은 식으로 센 값입니다. `node_modules`는 들어 있지 않습니다. 설치할 버전은 `package-lock.json`이 정하고, worker는 직접 쓰는 패키지의 설치된 버전만 따로 맞춰 봅니다.
- `runtime`에는 엔진과 Node.js의 버전, 브라우저와 ffmpeg와 글꼴 파일 해시의 앞 16자리를 적습니다.

영수증은 다른 job의 결과를 잘못 가져오거나 옮기다 파일이 바뀐 것을 찾아냅니다. 서명이 아니므로 조작된 VM이 거짓으로 적은 값은 가려내지 못합니다.

## 받는 소스

- TSX는 `./kit`, `react`, `remotion`에서만 가져옵니다. `frame`, `fps`, `width`, `height`, `durationFrames`, `seed`, `props`를 받는 컴포넌트 하나를 기본으로 내보냅니다.
- HTML은 화면 안에 놓을 조각입니다. `window.film`에 `frames`, `fps`, `width`, `height`, `seed`, `props`가 있고 움직임은 CSS로 만듭니다.
- HTML에서 `kit-` 클래스나 `var(--ink)`, `var(--accent)`를 쓰면 `film.css`가 함께 들어갑니다. 쓰지 않으면 글꼴 말고는 정해진 모양이 없습니다.
- 크기는 16부터 1920x1080까지의 짝수, 길이는 30fps로 900프레임까지, 소스는 256KB, `props`는 16KB까지입니다.
- 주소, 외부 파일, 통신, 현재 시각, 난수는 쓰지 못합니다.
- 보관한 템플릿의 소스를 그대로 쓰면 그 `ID@버전`을 `materials`에 적습니다. 적지 않으면 새 요청을 받지 않습니다.
- `props`는 값의 종류까지 맞춰 봅니다. `true`와 `1`은 다른 그림으로 보므로 바꾸면 새로 요청합니다.

키트 파일은 감독이 `materials`에 적지 않아도 `ID@버전`으로 기록합니다. 나중에 그 버전을 철회하면 키트를 쓴 그래픽이 막힙니다. 퇴역은 새 요청만 막고 이미 만든 그래픽은 막지 않습니다. 키트 없이 그린 그래픽은 어느 쪽에도 영향을 받지 않습니다.

## 멈출 때

시간이 다 되거나, 중단하거나, 실패하면 worker는 번들러, 브라우저와 거기서 갈라진 프로세스를 모두 끝낸 뒤에 임시 폴더를 지웁니다. 끝냈는지 확인하지 못하면 임시 폴더를 남기고 결과도 내지 않습니다. 이때는 VM을 끄고 폐기하세요. worker 자체를 강제로 종료하면 브라우저가 남을 수 있으므로 역시 VM을 폐기합니다.

`output.mov`만 있고 `receipt.json`이 없으면 완성되지 않은 결과입니다. 쓰지 마세요.
