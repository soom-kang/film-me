import {
  Stroke, arrow, boil, ease, envelope, full, inner, progress, rays, ring, underline, type Stage,
} from './kit';

type Props = {
  shape?: 'ring' | 'underline' | 'arrow' | 'rays';
  color?: string;
  thickness?: number;
  /** 몇 프레임마다 선이 흔들릴지. 0이면 멈춘다. */
  every?: number;
};

/** 놓치기 쉬운 작은 움직임 하나를 가리킨다. 이미 잘 보이면 쓰지 않는다. */
export default function Mark({
  frame, durationFrames, width: w, height: h, seed, props,
}: Stage<Props>) {
  const {shape = 'ring', color = '#ffd37a', every = 6} = props;
  const thickness = props.thickness ?? Math.max(4, h * 0.03);
  const hand = boil(seed, frame, every);
  const drawn = progress(frame, 0, 14, ease.hand);
  const line = {color, width: thickness};
  const pointer = arrow([w * 0.12, h * 0.75], [w * 0.86, h * 0.35], hand);
  return (
    <svg
      width={w}
      height={h}
      viewBox={`0 0 ${w} ${h}`}
      opacity={envelope(frame, durationFrames, 0, 8)}
    >
      {shape === 'ring' ? (
        <Stroke {...line} d={ring(inner(full(w, h), h * 0.12), hand)} drawn={drawn} />
      ) : null}
      {shape === 'underline' ? (
        <Stroke
          {...line}
          d={underline([w * 0.05, h * 0.55], [w * 0.95, h * 0.45], hand, h * 0.06)}
          drawn={drawn}
        />
      ) : null}
      {shape === 'arrow' ? (
        <>
          <Stroke {...line} d={pointer.shaft} drawn={drawn} />
          <Stroke {...line} d={pointer.head} drawn={progress(frame, 12, 6)} />
        </>
      ) : null}
      {shape === 'rays' ? rays([w / 2, h * 0.95], h * 0.45, h * 0.8, 5, hand).map((d, n) => (
        <Stroke key={n} {...line} d={d} drawn={progress(frame, n * 2, 7)} />
      )) : null}
    </svg>
  );
}
