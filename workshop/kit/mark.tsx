import {random} from 'remotion';
import type {Box} from './layout';

export type Point = [x: number, y: number];
type Seed = number | string;

/** 같은 씨앗과 이름이면 언제나 같은 값이 나온다. -amount에서 amount 사이. */
export const jitter = (seed: Seed, name: Seed, amount: number) => (
  (random(`${seed}-${name}`) - 0.5) * 2 * amount
);

/** 점을 모두 지나는 부드러운 선. */
export const curve = (points: Point[]) => points.map(([x, y], n) => {
  if (n === 0) return `M${x} ${y}`;
  const [ax, ay] = points[Math.max(0, n - 2)];
  const [bx, by] = points[n - 1];
  const [dx, dy] = points[Math.min(points.length - 1, n + 1)];
  return `C${bx + (x - ax) / 6} ${by + (y - ay) / 6} `
    + `${x - (dx - bx) / 6} ${y - (dy - by) / 6} ${x} ${y}`;
}).join('');

/** 상자를 한 바퀴 조금 넘게 감싸는 동그라미. */
export const ring = ([x, y, w, h]: Box, seed: Seed, rough = 0.04) => {
  const steps = 15;
  return curve(Array.from({length: steps + 1}, (_, n): Point => {
    const angle = -2.1 + (n / steps) * Math.PI * 2.2;
    const reach = 1 + (n / steps) * 0.05 + jitter(seed, `ring-${n}`, rough);
    return [
      x + w / 2 + (Math.cos(angle) * reach * w) / 2,
      y + h / 2 + (Math.sin(angle) * reach * h) / 2,
    ];
  }));
};

export const underline = (from: Point, to: Point, seed: Seed, rough = 3) => (
  curve([0, 0.3, 0.65, 1].map((share, n): Point => [
    from[0] + (to[0] - from[0]) * share,
    from[1] + (to[1] - from[1]) * share + jitter(seed, `line-${n}`, rough),
  ]))
);

/** 몸통과 촉을 따로 돌려준다. 촉은 몸통이 다 그려진 뒤에 붙인다. bend는 휘는 정도다. */
export const arrow = (from: Point, to: Point, seed: Seed, bend = 0.18, head = 0.16) => {
  const [dx, dy] = [to[0] - from[0], to[1] - from[1]];
  const middle: Point = [
    (from[0] + to[0]) / 2 - dy * (bend + jitter(seed, 'bend', 0.02)),
    (from[1] + to[1]) / 2 + dx * (bend + jitter(seed, 'bend', 0.02)),
  ];
  const back = Math.atan2(middle[1] - to[1], middle[0] - to[0]);
  const reach = Math.hypot(dx, dy) * head;
  const side = (turn: number): Point => [
    to[0] + Math.cos(back + turn) * reach,
    to[1] + Math.sin(back + turn) * reach,
  ];
  const [a, b] = [side(0.5 + jitter(seed, 'a', 0.08)), side(-0.5 + jitter(seed, 'b', 0.08))];
  return {
    shaft: curve([from, middle, to]),
    head: `M${a[0]} ${a[1]}L${to[0]} ${to[1]}L${b[0]} ${b[1]}`,
  };
};

/** 한 점에서 퍼지는 짧은 강조선. 각도는 도 단위이고 0도가 오른쪽, 270도가 위다. */
export const rays = (
  [x, y]: Point, near: number, far: number, count: number, seed: Seed, from = 200, to = 340,
) => Array.from({length: count}, (_, n) => {
  const share = count === 1 ? 0.5 : n / (count - 1);
  const angle = ((from + (to - from) * share + jitter(seed, `turn-${n}`, 4)) * Math.PI) / 180;
  const end = far * (1 + jitter(seed, `far-${n}`, 0.12));
  return `M${x + Math.cos(angle) * near} ${y + Math.sin(angle) * near}`
    + `L${x + Math.cos(angle) * end} ${y + Math.sin(angle) * end}`;
});

export type StrokeProps = {
  d: string;
  /** 그어진 정도. 0에서 1 사이. */
  drawn?: number;
  color?: string;
  width?: number;
  opacity?: number;
};

/** svg 안에서 쓴다. */
export const Stroke = ({
  d, drawn = 1, color = '#ffffff', width = 6, opacity = 1,
}: StrokeProps) => (drawn > 0 ? (
  <path
    d={d}
    fill="none"
    stroke={color}
    strokeWidth={width}
    strokeLinecap="round"
    strokeLinejoin="round"
    opacity={opacity}
    pathLength={1}
    strokeDasharray={drawn < 1 ? '1 1' : undefined}
    strokeDashoffset={drawn < 1 ? 1 - drawn : undefined}
  />
) : null);
