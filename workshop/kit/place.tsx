import {Stroke, underline, type Point} from './mark';

export type PlaceRuleProps = {
  /** 점이 찍히는 자리와 밑줄이 끝나는 자리. */
  from: Point;
  to: Point;
  dot: number;
  drawn: number;
  seed: number | string;
  color?: string;
  accent?: string;
  thickness?: number;
};

/**
 * 지명 곁의 점과 밑줄. svg 안에서 쓴다. 이름은 그리지 않고 자리만 비워 둔다.
 * 이름은 공개가 확인된 place_id로 titles에 적으면 Workshop이 그린다.
 */
export const PlaceRule = ({
  from, to, dot, drawn, seed, color = '#ffffff', accent = '#ffd37a', thickness = 3,
}: PlaceRuleProps) => {
  const [head, line] = [Math.min(1, drawn * 4), Math.max(0, (drawn - 0.2) / 0.8)];
  return (
    <g>
      <circle cx={from[0]} cy={from[1]} r={dot * head} fill={accent} />
      <Stroke
        d={underline([from[0] + dot * 2.4, from[1]], to, seed, thickness * 0.5)}
        drawn={line}
        color={color}
        width={thickness}
      />
    </g>
  );
};
