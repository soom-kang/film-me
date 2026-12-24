import {PlaceRule, ease, envelope, progress, type Stage} from './kit';

type Props = {color?: string; accent?: string; thickness?: number};

/** Workshop이 그리는 조용한 지명 아래에 놓는 점과 밑줄. 위쪽은 지명이 들어갈 자리로 비워 둔다. */
export default function PlaceMark({
  frame, durationFrames, width: w, height: h, seed, props,
}: Stage<Props>) {
  const {color, accent, thickness = 3} = props;
  const dot = thickness * 2.2;
  return (
    <svg
      width={w}
      height={h}
      viewBox={`0 0 ${w} ${h}`}
      opacity={envelope(frame, durationFrames, 0, 12)}
    >
      <PlaceRule
        from={[dot * 1.2, h - dot * 1.6]}
        to={[w - dot, h - dot * 1.6]}
        dot={dot}
        drawn={progress(frame, 0, 24, ease.hand)}
        seed={seed}
        color={color}
        accent={accent}
        thickness={thickness}
      />
    </svg>
  );
}
