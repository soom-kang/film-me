import {interpolateColors} from 'remotion';
import {Stroke, ease, envelope, progress, type Stage} from './kit';

type Props = {from?: number; to?: number; line?: string};

/**
 * 해가 호를 따라 지나가며 시간이 흘렀음을 알린다. from과 to는 해의 위치로 0이 뜰 때, 1이 질 때다.
 * 실제 촬영 순서와 때에 맞춰 적고, 정확한 시각은 그리지 않는다.
 */
export default function Daylight({
  frame, durationFrames, width: w, height: h, props,
}: Stage<Props>) {
  const {from = 0.15, to = 0.85, line = '#ffffff'} = props;
  const now = from + (to - from) * progress(frame, 6, durationFrames - 18, ease.both);
  const [reach, rise, ground, size] = [w * 0.42, h * 0.62, h * 0.84, h * 0.09];
  const angle = Math.PI * (1 - now);
  const [x, y] = [w / 2 + Math.cos(angle) * reach, ground - Math.sin(angle) * rise];
  const light = interpolateColors(now, [0, 0.35, 0.65, 1], ['#ff9e7a', '#ffe29a', '#ffd37a', '#ff7f66']);
  return (
    <svg
      width={w}
      height={h}
      viewBox={`0 0 ${w} ${h}`}
      opacity={envelope(frame, durationFrames, 6, 10)}
    >
      <path
        d={`M${w / 2 - reach} ${ground}A${reach} ${rise} 0 0 1 ${w / 2 + reach} ${ground}`}
        fill="none"
        stroke={line}
        strokeWidth={h * 0.014}
        strokeLinecap="round"
        strokeDasharray={`0 ${h * 0.055}`}
        opacity={0.6}
      />
      <Stroke
        d={`M${w * 0.03} ${ground}H${w * 0.97}`}
        drawn={progress(frame, 0, 14)}
        color={line}
        width={h * 0.018}
      />
      <circle cx={x} cy={y} r={size * 1.7} fill={light} opacity={0.22} />
      <circle cx={x} cy={y} r={size} fill={light} />
    </svg>
  );
}
