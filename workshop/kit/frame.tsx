import {full, inner, type Box} from './layout';

/** 모서리가 둥근 상자의 경로. 왼쪽 위에서 시작해 시계 방향으로 돈다. */
export const rounded = ([x, y, w, h]: Box, radius = 0) => {
  const r = Math.max(0, Math.min(radius, w / 2, h / 2));
  const turn = (dx: number, dy: number) => `a${r} ${r} 0 0 1 ${dx} ${dy}`;
  return `M${x + r} ${y}h${w - 2 * r}${turn(r, r)}v${h - 2 * r}${turn(-r, r)}`
    + `h${2 * r - w}${turn(-r, -r)}v${2 * r - h}${turn(r, -r)}z`;
};

export type InsetProps = {
  width: number;
  height: number;
  /** 영상이 비칠 투명한 자리. */
  box: Box;
  radius?: number;
  /** 상자 바깥을 덮는 색. 비우면 바깥도 투명하다. */
  panel?: string;
  line?: string;
  thickness?: number;
  /** 테두리가 그려진 정도. 0에서 1 사이. */
  drawn?: number;
};

/** 영상은 들어 있지 않다. 가운데가 뚫린 판과 테두리만 그려 Workshop이 놓은 영상 위에 겹친다. */
export const Inset = ({
  width, height, box, radius = 0, panel, line = '#ffffff', thickness = 4, drawn = 1,
}: InsetProps) => (
  <svg
    width={width}
    height={height}
    viewBox={`0 0 ${width} ${height}`}
    style={{position: 'absolute', left: 0, top: 0}}
  >
    {panel ? (
      <path d={rounded(full(width, height)) + rounded(box, radius)} fill={panel} fillRule="evenodd" />
    ) : null}
    {thickness > 0 && drawn > 0 ? (
      <path
        d={rounded(inner(box, thickness / 2), radius - thickness / 2)}
        fill="none"
        stroke={line}
        strokeWidth={thickness}
        pathLength={1}
        strokeDasharray={drawn < 1 ? '1 1' : undefined}
        strokeDashoffset={drawn < 1 ? 1 - drawn : undefined}
      />
    ) : null}
  </svg>
);
