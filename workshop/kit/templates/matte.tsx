import {ease, jitter, progress, type Point, type Stage} from './kit';

type Props = {toward?: 'right' | 'left'; rough?: number; teeth?: number};

/**
 * 찢은 종이 모양으로 넓어지는 매트. 흰 면은 첫 프레임에 없고 마지막 프레임에 화면을 모두 덮는다.
 * 흰 면이 차지한 자리에 뒤 컷이 나온다고 보고 그린다.
 */
export default function TornMatte({
  frame, durationFrames, width: w, height: h, seed, props,
}: Stage<Props>) {
  const {toward = 'right', rough = 0.035, teeth = 18} = props;
  const reach = w * rough * 2;
  const front = -reach + (w + 2 * reach) * progress(frame, 0, durationFrames - 1, ease.both);
  const edge = Array.from({length: teeth + 1}, (_, n): Point => [
    front + jitter(seed, `tooth-${n}`, reach * 0.9),
    (h * n) / teeth,
  ]);
  const shape = [[-2 * reach, 0], ...edge, [-2 * reach, h]].join(' ');
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <polygon
        points={shape}
        fill="#ffffff"
        transform={toward === 'left' ? `translate(${w} 0) scale(-1 1)` : undefined}
      />
    </svg>
  );
}
