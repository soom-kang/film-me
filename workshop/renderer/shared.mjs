import {createHash} from 'node:crypto';
import {constants} from 'node:fs';
import {lstat, open} from 'node:fs/promises';
import os from 'node:os';

const TEXT_LIMIT = 1024 * 1024;
const MARKER = '/etc/film-me-renderer';

/** 사용자가 고칠 수 있는 입력, 환경 문제나 실제 작업 실패. */
export class Refusal extends Error {}

/** 표식은 VM 이미지에만 둔다. macOS 게스트에 늘 있는 utun의 링크 로컬 주소만 예외다. */
export async function requireIsolation() {
  const marker = await lstat(MARKER).catch(() => null);
  if (!marker?.isFile() || marker.uid !== 0) {
    throw new Refusal(`렌더 VM 표식(${MARKER})이 없습니다. 호스트에서는 그래픽 코드를 실행하지 않습니다.`);
  }
  if (process.getuid() === 0) throw new Refusal('관리자 계정으로는 실행하지 않습니다.');
  const connected = Object.entries(os.networkInterfaces()).some(([name, addresses]) => (
    addresses.some(({internal, address}) => (
      !internal && !(name.startsWith('utun') && address.startsWith('fe80:'))))));
  if (connected) throw new Refusal('네트워크가 연결된 환경입니다. VM의 네트워크 장치를 빼고 다시 시작하세요.');
}

/** 끝이 링크이거나 일반 파일이 아니면 읽지 않는다. */
export async function readBytes(file, what) {
  let handle;
  try {
    handle = await open(file, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  } catch (error) {
    throw new Refusal(error.code === 'ENOENT'
      ? `${what} 파일이 없습니다.`
      : `${what} 파일을 열 수 없습니다. 링크와 특수 파일은 받지 않습니다.`);
  }
  try {
    const info = await handle.stat();
    if (!info.isFile()) throw new Refusal(`${what} 자리에 일반 파일이 아닌 것이 있습니다.`);
    if (info.size > TEXT_LIMIT) throw new Refusal(`${what} 파일이 1MiB보다 큽니다.`);
    return await handle.readFile();
  } finally {
    await handle.close();
  }
}

export function toText(data, what) {
  try {
    return new TextDecoder('utf-8', {fatal: true}).decode(data);
  } catch {
    throw new Refusal(`${what} 파일의 인코딩이 UTF-8이 아닙니다.`);
  }
}

export function toJson(data, what) {
  const text = toText(data, what);
  try {
    return JSON.parse(text);
  } catch {
    throw new Refusal(`${what} 파일이 올바른 JSON이 아닙니다.`);
  }
}

export const readJson = async (file, what) => toJson(await readBytes(file, what), what);

export const sha256 = (data) => createHash('sha256').update(data).digest('hex');

/** gfx.py의 manifest_digest와 같은 식. 이름순으로 한 줄씩 `해시  이름`을 이은 글의 해시다. */
export const sealed = (files) => sha256(
  Object.keys(files).sort().map((name) => `${files[name]}  ${name}\n`).join(''));

/** 도구와 그래픽 코드가 낸 문구에서 임시 경로와 제어 문자를 뺀다. */
export function plain(text, room) {
  return (room ? String(text).replaceAll(room, '') : String(text))
    .replace(/\u001b\[[0-9;]*[A-Za-z]/g, '')
    .replace(/[^\P{C}\n\t]/gu, '')
    .trim()
    .slice(0, 2000);
}
