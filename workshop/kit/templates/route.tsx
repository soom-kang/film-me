import {RouteLine, ease, envelope, progress, type Point, type Stage} from './kit';

type Props = {
  /** 화면 폭과 높이에 대한 비율로 적은 점들. 두 개 이상. */
  points?: Point[];
  color?: string;
  accent?: string;
  thickness?: number;
};

/** 배나 길을 따라 옮겨 간 느낌만 주는 개략 이동선. 실제 위치와 축척을 뜻하지 않는다. */
export default function Route({
  frame, durationFrames, width: w, height: h, props,
}: Stage<Props>) {
  const {
    points = [[0.08, 0.78], [0.3, 0.5], [0.52, 0.62], [0.72, 0.3], [0.92, 0.24]],
    color, accent, thickness = Math.max(4, h * 0.012),
  } = props;
  return (
    <svg
      width={w}
      height={h}
      viewBox={`0 0 ${w} ${h}`}
      opacity={envelope(frame, durationFrames, 8, 10)}
    >
      <RouteLine
        points={points.map(([x, y]): Point => [x * w, y * h])}
        drawn={progress(frame, 8, durationFrames - 28, ease.both)}
        color={color}
        accent={accent}
        thickness={thickness}
      />
    </svg>
  );
}
