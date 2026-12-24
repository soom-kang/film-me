/**
 * 렌더러가 띄운 프로세스를 끝까지 따라가 모두 끝낸다. 브라우저는 자기 프로세스 그룹을 새로 만들므로 자식의
 * 그룹만 끝내면 남는다.
 */
import {execFile, spawn} from 'node:child_process';
import {setTimeout as delay} from 'node:timers/promises';
import {promisify} from 'node:util';
import {Refusal} from './shared.mjs';

export const PS = '/bin/ps';
const TABLE = ['-A', '-o', 'pid=', '-o', 'ppid=', '-o', 'pgid=', '-o', 'stat='];
const LOOK_EVERY = 500;
const LAST_WORDS = 1500;

/** 끝내지 못한 프로세스가 남았다. 임시 폴더를 지우지 않고 VM을 폐기해야 한다. */
export class Leak extends Refusal {}

/** 살아 있는 프로세스의 [번호, 부모, 그룹]. 이미 끝나 거두기만 남은 것은 세지 않는다. */
async function living() {
  const {stdout} = await promisify(execFile)(PS, TABLE, {
    env: {LC_ALL: 'C'}, timeout: 10000, killSignal: 'SIGKILL', maxBuffer: 8 * 1024 * 1024,
  });
  return stdout.trim().split('\n').map((line) => line.trim().split(/\s+/))
    .filter(([, , , state]) => !state?.startsWith('Z'))
    .map((row) => row.slice(0, 3).map(Number));
}

/** 자식 하나와 거기서 갈라진 프로세스. 부모가 먼저 끝나도 알아보도록 번호와 그룹을 함께 기억한다. */
class Family {
  constructor(pid) {
    this.pids = new Set([pid]);
    this.groups = new Set([pid]);
    this.turn = Promise.resolve();
  }

  /** 겹쳐 부르면 차례로 본다. 오래된 표로 새로 찾은 것을 지우지 않기 위해서다. */
  look() {
    this.turn = this.turn.catch(() => undefined).then(() => this.update());
    return this.turn;
  }

  async update() {
    const rows = await living();
    for (let grew = true; grew;) {
      grew = false;
      for (const [pid, parent, group] of rows) {
        const mine = this.pids.has(pid) || this.pids.has(parent) || this.groups.has(group);
        if (mine && !(this.pids.has(pid) && this.groups.has(group))) {
          this.pids.add(pid);
          this.groups.add(group);
          grew = true;
        }
      }
    }
    // 끝난 번호는 다른 프로세스가 다시 쓸 수 있으므로 바로 잊는다.
    const left = rows.filter(([pid]) => this.pids.has(pid));
    this.pids = new Set(left.map(([pid]) => pid));
    this.groups = new Set(left.map(([, , group]) => group));
    return left.length;
  }

  async end() {
    try {
      for (let round = 0; round < 50; round += 1) {
        if (!(await this.look())) return;
        for (const target of [...[...this.groups].map((group) => -group), ...this.pids]) {
          try {
            process.kill(target, 'SIGKILL');
          } catch {
            // 그 사이 끝났거나 끝낼 권한이 없다. 다음에 볼 때 남아 있으면 다시 센다.
          }
        }
        await delay(100);
      }
    } catch {
      // 프로세스 표를 읽지 못하면 모두 끝났다고 볼 수 없다.
    }
    throw new Leak('렌더러가 띄운 프로세스를 모두 끝냈는지 확인하지 못했습니다. 결과를 쓰지 말고 VM을 끈 뒤 '
      + '폐기하세요.');
  }
}

/**
 * 자식을 따로 떼어 실행하고, 성공, 실패, 시간 초과 어느 쪽이든 갈라진 프로세스를 모두 끝낸 뒤에만 돌아간다.
 * order가 있으면 준비를 알린 자식에게 넘기고 그 답을 결과로 본다. 없으면 종료 코드를 본다.
 */
export async function supervise(command, args, {what, cwd, env, signal, order}) {
  signal.throwIfAborted();
  const child = spawn(command, args, {
    cwd, env, detached: true, stdio: ['ignore', 'pipe', 'pipe', ...(order ? ['ipc'] : [])],
  });
  child.on('error', () => undefined);
  if (!child.pid) throw new Refusal(`${what} 실행을 시작하지 못했습니다.`);
  let said = '';
  for (const stream of [child.stdout, child.stderr]) {
    stream.on('data', (chunk) => {
      said = (said + chunk).slice(-LAST_WORDS);
    });
  }
  const closed = new Promise((resolve) => {
    child.once('close', resolve);
  });
  const family = new Family(child.pid);
  const watch = setInterval(() => family.look().catch(() => undefined), LOOK_EVERY);
  let answer;
  try {
    answer = await new Promise((resolve, reject) => {
      signal.addEventListener('abort', () => reject(signal.reason), {once: true});
      // 브라우저가 출력을 붙잡고 있으면 close가 오지 않으므로 답을 기다리는 자식은 exit을 본다.
      child.once(order ? 'exit' : 'close', (code) => resolve({ok: !order && code === 0, code}));
      child.on('message', (message) => {
        if (!message.ready) resolve(message);
        else child.send(order, (error) => error && resolve({ok: false, code: 'IPC'}));
      });
    });
  } finally {
    clearInterval(watch);
    await family.end();
    await Promise.race([closed, delay(2000)]);
  }
  if (!answer.ok) {
    throw new Refusal(`${what} 실행이 실패했습니다.\n${answer.text ?? `(${answer.code}) ${said}`}`);
  }
}

/** 그리는 자식 안에서 도구 하나를 실행한다. 시간을 재고 끝내는 일은 바깥의 supervise가 맡는다. */
export function execute(command, args, {what, cwd, env}) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, {cwd, env, stdio: ['ignore', 'pipe', 'pipe']});
    let said = '';
    for (const stream of [child.stdout, child.stderr]) {
      stream.on('data', (chunk) => {
        said = (said + chunk).slice(-LAST_WORDS);
      });
    }
    child.on('error', () => reject(new Refusal(`${what} 실행을 시작하지 못했습니다.`)));
    child.on('exit', (code) => (code === 0
      ? resolve()
      : setTimeout(() => reject(new Refusal(`${what} 실행이 실패했습니다 (${code}).\n${said}`)), 200)));
  });
}
