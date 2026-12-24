import {copyFile, mkdir, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {Refusal, readJson} from './shared.mjs';

const SHARED = new Set(['react', 'remotion', 'react/jsx-runtime', 'react/jsx-dev-runtime']);

/** 그래픽은 './kit', react, remotion만, 키트는 거기에 자기 옆 파일만 불러온다. */
class ImportGate {
  constructor(source) {
    this.source = source + path.sep;
    this.kit = path.join(source, 'kit') + path.sep;
  }

  allows(issuer, request) {
    if (!issuer?.startsWith(this.source) || SHARED.has(request)) return true;
    return issuer.startsWith(this.kit)
      ? /^\.\/[a-z][a-z0-9-]*$/.test(request)
      : request === './kit';
  }

  apply(compiler) {
    compiler.hooks.normalModuleFactory.tap('ImportGate', (factory) => {
      factory.hooks.beforeResolve.tap('ImportGate', (data) => {
        if (!this.allows(data.contextInfo?.issuer, data.request)) {
          throw new Refusal(`허용하지 않은 import입니다: ${data.request}`);
        }
      });
    });
    // 경로를 실행 중에 정하는 import()와 require.context는 여기로 온다.
    compiler.hooks.contextModuleFactory.tap('ImportGate', (factory) => {
      factory.hooks.beforeResolve.tap('ImportGate', (data) => {
        if (data && `${data.context}${path.sep}`.startsWith(this.source)) {
          throw new Refusal('import 경로는 고정된 문자열이어야 합니다.');
        }
        return data;
      });
    });
  }
}

/** 설치본이 package.json에 고정한 버전과 다르면 쓰지 않는다. */
export async function version(runtime) {
  const {dependencies} = await readJson(path.join(runtime, 'package.json'), '렌더러 package.json');
  for (const [name, wanted] of Object.entries(dependencies)) {
    const file = path.join(runtime, 'node_modules', name, 'package.json');
    const installed = await readJson(file, `설치된 ${name}`);
    if (installed.version !== wanted) {
      throw new Refusal(`${name} 버전이 고정한 ${wanted}과 다릅니다.`);
    }
  }
  return `remotion ${dependencies.remotion}, react ${dependencies.react}`;
}

/** 읽기 전용 런타임은 그대로 두고 임시 폴더에서 번들링해 투명 PNG를 만든다. */
export async function draw({runtime, room, frames, job, entry, kit, browser}) {
  const stage = path.join(room, 'stage');
  const source = path.join(stage, 'source');
  const site = path.join(room, 'site');
  await mkdir(path.join(source, 'kit'), {recursive: true});
  await mkdir(path.join(stage, 'public'));
  await copyFile(path.join(runtime, 'root.tsx'), path.join(stage, 'root.tsx'));
  const {size, fps, seed, props} = job;
  await writeFile(path.join(stage, 'job.json'),
    JSON.stringify({size, frames: job.frames, fps, seed, props}));
  // tsconfig를 받지 않으므로 JSX 변환 방식을 파일마다 정한다. 줄 번호는 바뀌지 않는다.
  const jsx = (text) => `/** @jsxRuntime automatic */ ${text}`;
  await writeFile(path.join(source, 'index.tsx'), jsx(entry));
  for (const [name, text] of Object.entries(kit)) {
    if (/\.tsx?$/.test(name)) {
      await writeFile(path.join(source, 'kit', name), name.endsWith('x') ? jsx(text) : text);
    }
  }

  const {bundle} = await import('@remotion/bundler');
  const {renderFrames, selectComposition} = await import('@remotion/renderer');
  const serveUrl = await bundle({
    entryPoint: path.join(stage, 'root.tsx'),
    rootDir: stage,
    publicDir: path.join(stage, 'public'),
    outDir: site,
    enableCaching: false,
    onProgress: () => undefined,
    webpackOverride: (config) => ({
      ...config,
      // 임시 폴더 위쪽에는 node_modules가 없으므로 마지막에 런타임 설치본에서 찾는다.
      resolve: {
        ...config.resolve,
        modules: ['node_modules', path.join(runtime, 'node_modules')],
      },
      plugins: [...(config.plugins ?? []), new ImportGate(source)],
    }),
  });
  const chrome = {
    serveUrl,
    inputProps: {},
    envVariables: {},
    browserExecutable: browser,
    chromeMode: 'headless-shell',
    logLevel: 'error',
    onBrowserLog: () => undefined,
    onBrowserDownload: () => {
      throw new Refusal('브라우저를 내려받지 않습니다. --browser 경로를 확인하세요.');
    },
  };
  const composition = await selectComposition({...chrome, id: 'film'});
  await renderFrames({
    ...chrome,
    composition,
    outputDir: frames,
    imageFormat: 'png',
    muted: true,
    onStart: () => undefined,
    onFrameUpdate: () => undefined,
  });
}
