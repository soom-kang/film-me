import {
  Stroke, boil, curve, ease, envelope, jitter, progress, pulse, type Point, type Stage,
} from './kit';

type Props = {blinks?: number[]; line?: string; light?: string};

/** 키트에 없는 모양을 직접 그리는 예. 손으로 그린 등대의 불이 두 번 켜진다. */
export default function Lamp({
  frame, durationFrames, width, height, seed, props,
}: Stage<Props>) {
  const {blinks = [18, 40], line = '#ffffff', light = '#ffd37a'} = props;
  const hand = boil(seed, frame, 6);
  const glow = pulse(frame, blinks, 3, 16);
  const near = (name: string, x: number, y: number): Point => [
    x + jitter(hand, `${name}-x`, 0.9),
    y + jitter(hand, `${name}-y`, 0.9),
  ];
  const strokes = [
    curve([near('left-1', 74, 150), near('left-2', 79, 105), near('left-3', 83, 64)]),
    curve([near('right-1', 118, 150), near('right-2', 113, 105), near('right-3', 109, 64)]),
    curve([near('deck-1', 76, 64), near('deck-2', 96, 62), near('deck-3', 116, 64)]),
    curve([near('band-1', 78, 112), near('band-2', 96, 115), near('band-3', 114, 111)]),
    'M86 62V44M106 62V44M82 44L96 30L110 44Z',
    curve([
      near('sea-1', 20, 154), near('sea-2', 62, 149), near('sea-3', 104, 155),
      near('sea-4', 172, 150),
    ]),
  ];
  return (
    <svg
      width={width}
      height={height}
      viewBox="0 0 360 180"
      opacity={envelope(frame, durationFrames, 0, 10)}
    >
      <defs>
        <linearGradient id="beam" x1="0" x2="1">
          <stop offset="0" stopColor={light} stopOpacity={0.75} />
          <stop offset="1" stopColor={light} stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d="M104 53L352 18V96Z" fill="url(#beam)" opacity={glow} />
      <circle cx={96} cy={53} r={5 + glow * 4} fill={light} opacity={0.25 + glow * 0.75} />
      {strokes.map((d, n) => (
        <Stroke key={n} d={d} drawn={progress(frame, n * 2, 10, ease.hand)} color={line} width={4} />
      ))}
    </svg>
  );
}
