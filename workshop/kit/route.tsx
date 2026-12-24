import type {Point} from './mark';

const STEPS = 16;

const spline = (a: number, b: number, c: number, d: number, t: number) => (
  0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
    + (3 * b - a - 3 * c + d) * t ** 3)
);

/** 점을 모두 지나는 선을 잘게 나눈다. */
const dense = (points: Point[]): Point[] => [points[0], ...points.slice(1).flatMap((to, n) => {
  const from = points[n];
  const before = points[n - 1] ?? from;
  const after = points[n + 2] ?? to;
  return Array.from({length: STEPS}, (_, step): Point => {
    const t = (step + 1) / STEPS;
    return [
      spline(before[0], from[0], to[0], after[0], t),
      spline(before[1], from[1], to[1], after[1], t),
    ];
  });
})];

/** 전체 길이 가운데 level만큼 걸어온 점들. 마지막 점이 지금 위치다. */
export const walked = (points: Point[], level: number): Point[] => {
  const path = dense(points);
  const lengths = path.slice(1).map(([x, y], n) => Math.hypot(x - path[n][0], y - path[n][1]));
  let left = lengths.reduce((sum, length) => sum + length, 0) * level;
  const past = [path[0]];
  for (let n = 0; n < lengths.length && left > 0; n += 1) {
    const share = Math.min(1, left / lengths[n]);
    const [[ax, ay], [bx, by]] = [path[n], path[n + 1]];
    past.push([ax + (bx - ax) * share, ay + (by - ay) * share]);
    left -= lengths[n];
  }
  return past;
};

export type RouteLineProps = {
  /** 감독이 직접 그린 개략 경로. 실제 좌표나 지도에서 옮긴 값을 넣지 않는다. */
  points: Point[];
  drawn: number;
  color?: string;
  accent?: string;
  thickness?: number;
  /** 아직 가지 않은 길의 진하기. 0이면 보이지 않는다. */
  ahead?: number;
};

/** svg 안에서 쓴다. 지명은 그리지 않는다. */
export const RouteLine = ({
  points, drawn, color = '#ffffff', accent = '#ffd37a', thickness = 6, ahead = 0.35,
}: RouteLineProps) => {
  const past = walked(points, drawn);
  const [x, y] = past[past.length - 1];
  const line = {
    fill: 'none', stroke: color, strokeWidth: thickness,
    strokeLinecap: 'round', strokeLinejoin: 'round',
  } as const;
  return (
    <g>
      {ahead > 0 ? (
        <polyline
          {...line}
          points={walked(points, 1).join(' ')}
          opacity={ahead}
          strokeDasharray={`0 ${thickness * 2.4}`}
        />
      ) : null}
      <polyline {...line} points={past.join(' ')} />
      <circle cx={points[0][0]} cy={points[0][1]} r={thickness * 1.3} fill={color} />
      <circle cx={x} cy={y} r={thickness * 1.9} fill={accent} stroke={color} strokeWidth={thickness * 0.6} />
    </g>
  );
};
