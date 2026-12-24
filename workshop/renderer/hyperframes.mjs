import {mkdir, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {execute} from './processes.mjs';
import {Refusal, readJson} from './shared.mjs';

const PINNED = '0.10.58';
// kit의 film.css, type.tsx와 같은 글꼴이다.
const KOREAN = '"Apple SD Gothic Neo", "Noto Sans CJK KR", sans-serif';
const FORBIDDEN = new RegExp(
  '<\\s*/?\\s*(?:html|head|body|base|iframe|frame|object|embed|audio|video|source)\\b'
  + '|data-composition-|@import', 'i');
const NAMESPACE = /https?:\/\/www\.w3\.org\//gi;

/** 미리 설치한 패키지 폴더에서 고정 버전의 실행 파일을 찾는다. */
async function locate(folder) {
  if (!folder || !path.isAbsolute(folder)) {
    throw new Refusal('hyperframes 작업에는 --hyperframes로 설치된 패키지 폴더의 절대 경로가 필요합니다.');
  }
  const manifest = await readJson(path.join(folder, 'package.json'), '설치된 hyperframes');
  const bin = typeof manifest.bin === 'string' ? manifest.bin : manifest.bin?.hyperframes;
  if (manifest.name !== 'hyperframes' || manifest.version !== PINNED || typeof bin !== 'string') {
    throw new Refusal(`hyperframes ${PINNED} 설치본이 아닙니다.`);
  }
  return path.join(folder, bin);
}

export async function version(folder) {
  await locate(folder);
  return `hyperframes ${PINNED}`;
}

/** 크기와 길이는 작업 요청이 정한다. 감독의 조각은 이 화면 안에만 놓인다. css는 키트를 쓸 때만 있다. */
function page(job, fragment, css = '') {
  const [width, height] = job.size;
  const {frames, fps, seed, props} = job;
  // 소수 초를 다시 프레임으로 바꿀 때 한 장이 늘지 않게 100분의 1프레임을 뺀다.
  const duration = ((frames - 0.01) / fps).toFixed(6);
  const film = JSON.stringify({frames, fps, width, height, seed, props}).replaceAll('<', '\\u003c');
  return `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=${width}, height=${height}">
<style>
html, body { margin: 0; background: transparent; }
#film { position: relative; width: ${width}px; height: ${height}px; overflow: hidden; font-family: ${KOREAN}; --length: ${duration}s; }
${css}
</style>
<script>window.film = ${film};</script>
</head>
<body>
<div id="film" data-composition-id="film" data-start="0" data-duration="${duration}" data-width="${width}" data-height="${height}">
${fragment}
</div>
</body>
</html>
`;
}

export async function draw({room, frames, job, entry, kit, browser, hyperframes}) {
  const command = await locate(hyperframes);
  if (FORBIDDEN.test(entry)) {
    throw new Refusal('index.html은 화면 안에 놓을 조각입니다. html, head, body 틀, 외부 문서, 소리와 영상 태그, '
      + 'data-composition 속성을 쓰지 않습니다.');
  }
  if (/\b(?:https?|wss?|ftp|file):/i.test(entry.replace(NAMESPACE, ''))) {
    throw new Refusal('index.html에는 외부 주소를 쓸 수 없습니다.');
  }
  const stage = path.join(room, 'stage');
  await mkdir(stage);
  await writeFile(path.join(stage, 'index.html'), page(job, entry, kit['film.css']));
  await execute(process.execPath, [
    command, 'render', stage, '--output', frames,
    '--format', 'png-sequence', '--fps', String(job.fps), '--workers', '1',
  ], {
    what: 'hyperframes',
    cwd: stage,
    // worker가 정해 준 환경에 더하기만 한다.
    env: {
      ...process.env,
      HYPERFRAMES_NO_TELEMETRY: '1',
      HYPERFRAMES_NO_UPDATE_CHECK: '1',
      HYPERFRAMES_BROWSER_PATH: browser,
      PRODUCER_HEADLESS_SHELL_PATH: browser,
    },
  });
}
