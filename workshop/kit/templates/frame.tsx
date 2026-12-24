import {AbsoluteFill} from 'remotion';
import {Inset, ease, envelope, full, inner, progress, type Box, type Stage} from './kit';

type Props = {box?: Box; radius?: number; line?: string; thickness?: number};

/** 사진이나 회상 장면을 가볍게 감싸는 테두리. 안쪽과 바깥이 모두 투명하다. */
export default function Border({frame, durationFrames, width, height, props}: Stage<Props>) {
  const {box = inner(full(width, height), height * 0.05), radius = 18, line, thickness = 5} = props;
  return (
    <AbsoluteFill style={{opacity: envelope(frame, durationFrames, 0, 10)}}>
      <Inset
        width={width}
        height={height}
        box={box}
        radius={radius}
        line={line}
        thickness={thickness}
        drawn={progress(frame, 0, 22, ease.hand)}
      />
    </AbsoluteFill>
  );
}
