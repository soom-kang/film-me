#!/usr/bin/env node
/**
 * 네트워크가 없는 일회용 VM 안에서 그래픽 작업 한 건을 무음 ProRes 4444로 만든다.
 * 격리는 VM이 맡는다. 여기의 확인은 잘못된 환경과 입력을 일찍 거절할 뿐이다.
 * 끝나면 rendered라고만 알린다. ready는 사용자가 gfx accept로 확인한 뒤 호스트만 답한다.
 */
import {createHash} from 'node:crypto';
import {constants, createReadStream} from 'node:fs';
import {
  access, copyFile, lstat, mkdir, mkdtemp, open, readdir, realpath, rename, rm, stat, writeFile,
} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';
import * as hyperframes from './hyperframes.mjs';
import {Leak, PS, supervise} from './processes.mjs';
import * as remotion from './remotion.mjs';
import {Refusal, plain, readBytes, requireIsolation, sealed, sha256, toJson, toText} from './shared.mjs';

const RUNTIME = path.dirname(fileURLToPath(import.meta.url));
// gfx.py의 RENDERER_FILE과 같은 파일을 센다.
const RUNTIME_FILE = /^(?:package(?:-lock)?\.json|[a-z]+\.(?:mjs|tsx))$/;
const ENTRIES = {remotion: 'index.tsx', hyperframes: 'index.html'};
const FIELDS = ['bundle_digest', 'engine', 'fps', 'frames', 'id', 'props', 'renderer', 'seed', 'size'];
// gfx.py가 내보내고 다시 받는 한도와 같다.
const LIMITS = {size: [1920, 1080], frames: 900, bytes: 2 * 1024 ** 3};
// 키트의 글꼴 이름과 같은 파일. 임시 HOME을 쓰므로 브라우저는 시스템 폴더의 글꼴만 본다.
const FONTS = {
  darwin: '/System/Library/Fonts/AppleSDGothicNeo.ttc',
  linux: '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
};
const FONT_HOMES = ['/System/Library/Fonts/', '/Library/Fonts/', '/usr/share/fonts/',
  '/usr/local/share/fonts/'];
const PNG = Buffer.from('89504e470d0a1a0a', 'hex');
const TO_709 = 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,'
  + 'format=yuva444p10le,setsar=1,'
  + 'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709';
const TAGS_709 = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
  '-color_range', 'tv'];
const USAGE = '사용법: node worker.mjs --input 폴더 --output 빈폴더 --browser 실행파일 --ffmpeg 실행파일 '
  + '[--hyperframes 패키지폴더] [--font 글꼴파일] [--work 임시폴더] [--minutes 20]';

const limit = new AbortController();
let room = '';

function readOptions() {
  const text = {type: 'string'};
  let values;
  try {
    ({values} = parseArgs({options: {
      input: text, output: text, browser: text, ffmpeg: text,
      hyperframes: text, font: text, work: text, minutes: {...text, default: '20'},
    }}));
  } catch {
    throw new Refusal(USAGE);
  }
  if (!values.input || !values.output) throw new Refusal(USAGE);
  const minutes = Number(values.minutes);
  if (!Number.isInteger(minutes) || minutes < 1 || minutes > 240) {
    throw new Refusal('--minutes는 1부터 240 사이의 정수여야 합니다.');
  }
  return {...values, minutes};
}

async function requireFolder(value, what) {
  const found = await realpath(value).catch(() => null);
  if (!found || !(await stat(found)).isDirectory()) throw new Refusal(`${what} 폴더가 없습니다.`);
  return found;
}

async function requireProgram(value, option) {
  const usable = value && path.isAbsolute(value)
    && (await stat(value).catch(() => null))?.isFile()
    && await access(value, constants.X_OK).then(() => true, () => false);
  if (!usable) throw new Refusal(`${option}에 실행 파일의 절대 경로를 적어야 합니다.`);
  return value;
}

async function requireFont(value) {
  const found = await realpath(value ?? FONTS[process.platform] ?? '').catch(() => null);
  if (!found || !FONT_HOMES.some((home) => found.startsWith(home)) || !(await stat(found)).isFile()) {
    throw new Refusal('한국어 글꼴이 없습니다. VM의 시스템 글꼴 폴더에 설치하고 --font에 그 파일을 적으세요.');
  }
  return found;
}

/** 이 VM에 둔 렌더러 파일의 값. 호스트가 묶음을 만들 때의 파일과 다르면 그리지 않는다. */
async function ownDigest() {
  const files = {};
  for (const name of await readdir(RUNTIME)) {
    if (RUNTIME_FILE.test(name)) files[name] = sha256(await readBytes(path.join(RUNTIME, name), name));
  }
  return sealed(files);
}

function readJob(data) {
  const job = toJson(data, 'job.json');
  const plainObject = (value) => (
    value !== null && typeof value === 'object' && !Array.isArray(value));
  const whole = (value, low, high) => Number.isInteger(value) && value >= low && value <= high;
  const hash = (value) => typeof value === 'string' && /^[0-9a-f]{64}$/.test(value);
  if (!plainObject(job) || Object.keys(job).sort().join() !== FIELDS.join()) {
    throw new Refusal(`job.json에는 ${FIELDS.join(', ')}만 모두 있어야 합니다.`);
  }
  const checks = {
    id: typeof job.id === 'string' && /^j[0-9]{2,9}$/.test(job.id),
    engine: typeof job.engine === 'string' && Object.hasOwn(ENTRIES, job.engine),
    size: Array.isArray(job.size) && job.size.length === 2
      && job.size.every((side, n) => whole(side, 16, LIMITS.size[n])),
    frames: whole(job.frames, 1, LIMITS.frames),
    fps: job.fps === 30 || job.fps === 25,
    seed: Number.isSafeInteger(job.seed),
    props: plainObject(job.props),
    renderer: hash(job.renderer),
    bundle_digest: hash(job.bundle_digest),
  };
  const wrong = Object.keys(checks).filter((key) => !checks[key]);
  if (wrong.length) throw new Refusal(`job.json의 값을 쓸 수 없습니다: ${wrong.join(', ')}`);
  return job;
}

/**
 * 묶음을 한 번만 읽는다. 해시는 그릴 때 쓰는 바로 그 바이트에서 세고, 호스트가 영수증의 값과 견준다.
 * 파일을 옮길 때 생기는 숨은 파일만 무시하고 그 밖의 파일이 있으면 거절한다.
 */
async function readBundle(input) {
  const listed = async (folder) => (await readdir(folder)).filter((name) => !name.startsWith('.'));
  const files = {'job.json': await readBytes(path.join(input, 'job.json'), 'job.json')};
  const job = readJob(files['job.json']);
  const entry = ENTRIES[job.engine];
  files[entry] = await readBytes(path.join(input, entry), entry);
  const names = await listed(input);
  if (names.includes('kit')) {
    const folder = path.join(input, 'kit');
    if (!(await lstat(folder)).isDirectory()) throw new Refusal('kit은 폴더여야 합니다.');
    for (const name of await listed(folder)) {
      if (!/^[a-z][a-z0-9-]*\.(?:tsx?|css)$/.test(name)) throw new Refusal('kit에 모르는 파일이 있습니다.');
      files[`kit/${name}`] = await readBytes(path.join(folder, name), `kit/${name}`);
    }
  }
  if (names.some((name) => !['job.json', entry, 'kit'].includes(name))) {
    throw new Refusal(`묶음에는 job.json, ${entry}, kit만 있어야 합니다.`);
  }
  const hashes = Object.fromEntries(Object.entries(files).map(([name, data]) => [name, sha256(data)]));
  const {'job.json': _, ...sources} = hashes;
  if (sealed(sources) !== job.bundle_digest) {
    throw new Refusal('소스나 키트가 호스트에서 내보낸 것과 다릅니다. 묶음을 다시 옮기세요.');
  }
  const kit = Object.fromEntries(Object.entries(files).filter(([name]) => name.startsWith('kit/'))
    .map(([name, data]) => [name.slice(4), toText(data, name)]));
  return {job, entry: toText(files[entry], entry), kit, input_digest: sealed(hashes)};
}

/** 엔진마다 다른 번호를 0부터 다시 붙인다. 장수, 크기, 투명도가 요청과 다르면 쓰지 않는다. */
async function collect(frames, neat, job) {
  const rows = (await readdir(frames)).filter((name) => name.endsWith('.png'))
    .map((name) => ({name, number: Number(/(\d+)\.png$/.exec(name)?.[1] ?? NaN)}))
    .sort((a, b) => a.number - b.number);
  if (rows.length !== job.frames || rows.some((row, n) => row.number !== rows[0].number + n)) {
    throw new Refusal(`요청한 ${job.frames}프레임과 결과가 다릅니다 (${rows.length}프레임).`);
  }
  for (const [n, {name}] of rows.entries()) {
    const file = path.join(frames, name);
    const head = Buffer.alloc(26);
    const handle = await open(file, constants.O_RDONLY | constants.O_NOFOLLOW);
    try {
      await handle.read(head, 0, head.length, 0);
    } finally {
      await handle.close();
    }
    if (!head.subarray(0, 8).equals(PNG) || head.readUInt32BE(16) !== job.size[0]
        || head.readUInt32BE(20) !== job.size[1] || head[25] !== 6) {
      throw new Refusal(`${n}번 프레임의 크기나 투명도 형식이 요청과 다릅니다.`);
    }
    await rename(file, path.join(neat, `${String(n).padStart(6, '0')}.png`));
  }
}

async function digest(file) {
  const hash = createHash('sha256');
  for await (const chunk of createReadStream(file)) hash.update(chunk);
  return hash.digest('hex');
}

async function make({job, entry, kit}, options) {
  const {signal} = limit;
  const [frames, neat, home, temporary] = ['frames', 'neat', 'home', 'tmp']
    .map((name) => path.join(room, name));
  for (const folder of [frames, neat, home, temporary]) await mkdir(folder);
  // VM 사용자의 환경 변수는 넘기지 않는다. 번들러와 브라우저도 임시 폴더 안에만 쓴다.
  const env = {
    PATH: [path.dirname(options.ffmpeg), '/usr/bin', '/bin', '/usr/sbin', '/sbin'].join(path.delimiter),
    HOME: home, TMPDIR: temporary, LANG: 'C.UTF-8', CI: '1', DO_NOT_TRACK: '1',
  };
  const {browser, ffmpeg, hyperframes: engineFolder} = options;
  await supervise(process.execPath, [path.join(RUNTIME, 'draw.mjs')], {
    what: job.engine,
    cwd: room,
    env,
    signal,
    order: {runtime: RUNTIME, room, frames, job, entry, kit, browser, ffmpeg, hyperframes: engineFolder},
  });
  await collect(frames, neat, job);
  const movie = path.join(room, 'output.mov');
  await supervise(ffmpeg, [
    '-nostdin', '-hide_banner', '-v', 'error', '-xerror', '-n',
    '-framerate', String(job.fps), '-start_number', '0', '-i', '%06d.png',
    '-map', '0:v:0', '-an', '-sn', '-dn', '-map_metadata', '-1', '-vf', TO_709,
    '-frames:v', String(job.frames), '-c:v', 'prores_ks', '-profile:v', '4444',
    '-alpha_bits', '16', ...TAGS_709, '-fflags', '+bitexact', '-flags:v', '+bitexact', movie,
  ], {what: 'ffmpeg', cwd: neat, env, signal});
  if ((await stat(movie)).size > LIMITS.bytes) throw new Refusal('결과 파일이 크기 한도를 넘었습니다.');
  signal.throwIfAborted();
  return movie;
}

/** 영수증을 마지막에 쓴다. 끝내지 못하면 영상도 남기지 않는다. */
async function publish(movie, output, {job, input_digest}, runtime) {
  const target = path.join(output, 'output.mov');
  await copyFile(movie, target, constants.COPYFILE_EXCL);
  try {
    const {id, bundle_digest, engine} = job;
    const receipt = {id, engine, bundle_digest, input_digest, runtime, sha256: await digest(target)};
    await writeFile(path.join(output, 'receipt.json'), `${JSON.stringify(receipt, null, 2)}\n`,
      {flag: 'wx'});
  } catch (error) {
    await rm(target, {force: true});
    throw error;
  }
}

async function main() {
  const options = readOptions();
  await requireIsolation();
  process.umask(0o077);
  const input = await requireFolder(options.input, '--input');
  const output = await requireFolder(options.output, '--output');
  if (`${output}${path.sep}`.startsWith(`${input}${path.sep}`)) {
    throw new Refusal('--output은 --input 밖에 있어야 합니다.');
  }
  if ((await readdir(output)).length) throw new Refusal('--output 폴더가 비어 있지 않습니다.');
  await requireProgram(options.browser, '--browser');
  await requireProgram(options.ffmpeg, '--ffmpeg');
  await access(PS, constants.X_OK).catch(() => {
    throw new Refusal(`${PS}가 없습니다. 남은 프로세스를 끝낼 수 없으므로 VM에 먼저 설치하세요.`);
  });
  const font = await requireFont(options.font);
  const bundle = await readBundle(input);
  const {job} = bundle;
  if (job.renderer !== await ownDigest()) {
    throw new Refusal('이 VM의 렌더러가 묶음을 만든 호스트의 workshop/renderer와 다릅니다. 같은 파일로 VM을 '
      + '다시 준비하세요.');
  }
  const engine = job.engine === 'remotion'
    ? await remotion.version(RUNTIME)
    : await hyperframes.version(options.hyperframes);
  const mark = async (file) => (await digest(file)).slice(0, 16);
  const runtime = `${engine}, node ${process.versions.node}, browser ${await mark(options.browser)}, `
    + `ffmpeg ${await mark(options.ffmpeg)}, font ${await mark(font)}`;

  const work = await requireFolder(options.work ?? os.tmpdir(), '--work');
  // 떼어 놓은 자식은 터미널의 중단 신호를 받지 않으므로 여기서 받아 함께 끝낸다.
  for (const name of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
    process.on(name, () => limit.abort(new Refusal('사용자가 중단했습니다.')));
  }
  room = await mkdtemp(path.join(work, 'film-me-'));
  const timer = setTimeout(() => {
    limit.abort(new Refusal(`${options.minutes}분 안에 끝나지 않아 중단했습니다.`));
  }, options.minutes * 60000);
  const movie = await make(bundle, options);
  clearTimeout(timer);
  await publish(movie, output, bundle, runtime);
  console.log(JSON.stringify({id: job.id, state: 'rendered', frames: job.frames}));
}

let code = 0;
let leaked = false;
try {
  await main();
} catch (error) {
  code = 1;
  leaked = error instanceof Leak;
  console.error(error instanceof Refusal
    ? plain(error.message, room)
    : `렌더링에 실패했습니다.\n${plain(error?.message ?? error, room)}`);
}
if (room && !leaked) {
  await rm(room, {recursive: true, force: true, maxRetries: 5}).catch(() => {
    console.error('임시 폴더를 지우지 못했습니다. VM을 폐기하세요.');
  });
}
process.exit(code);
