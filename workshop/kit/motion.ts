import type {CSSProperties} from 'react';
import type {Box} from './layout';
import {ease, progress, type Curve} from './time';

type Timed = {at: number; curve?: Curve};
export type Key = Timed & {value: number};
export type BoxKey = Timed & {box: Box};

/** 지금 프레임을 감싸는 두 키의 번호와 그 사이의 진행. 키는 at 순서로 적는다. */
const between = (frame: number, keys: Timed[]): [number, number, number] => {
  const next = keys.findIndex((key) => key.at > frame);
  if (next === 0) return [0, 0, 0];
  if (next < 0) return [keys.length - 1, keys.length - 1, 0];
  const {at, curve = ease.both} = keys[next];
  const start = keys[next - 1].at;
  return [next - 1, next, progress(frame, start, at - start, curve)];
};

export const keyed = (frame: number, keys: Key[]) => {
  const [from, to, level] = between(frame, keys);
  return keys[from].value + (keys[to].value - keys[from].value) * level;
};

/** 화면과 함께 움직이는 테두리는 moving_frame에 적은 상자와 같은 키를 쓴다. */
export const keyedBox = (frame: number, keys: BoxKey[]) => {
  const [from, to, level] = between(frame, keys);
  return keys[from].box.map((value, n) => value + (keys[to].box[n] - value) * level) as Box;
};

/** 고정점을 중심으로 옮기고 돌리고 키운다. */
export const pinned = (
  x: number,
  y: number,
  {scale = 1, rotate = 0, dx = 0, dy = 0}: {
    scale?: number; rotate?: number; dx?: number; dy?: number;
  },
): CSSProperties => ({
  transformOrigin: `${x}px ${y}px`,
  transform: `translate(${dx}px, ${dy}px) rotate(${rotate}deg) scale(${scale})`,
});

/** 적은 방향으로 드러난다. */
export const wipe = (
  level: number,
  toward: 'right' | 'left' | 'down' | 'up' = 'right',
): CSSProperties => {
  const rest = `${(1 - level) * 100}%`;
  return {clipPath: {
    right: `inset(0 ${rest} 0 0)`,
    left: `inset(0 0 0 ${rest})`,
    down: `inset(0 0 ${rest} 0)`,
    up: `inset(${rest} 0 0 0)`,
  }[toward]};
};
