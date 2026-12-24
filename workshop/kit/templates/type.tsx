import {AbsoluteFill} from 'remotion';
import {Lines, envelope, progress, type Stage} from './kit';

type Props = {lines?: string[]; size?: number; color?: string; accent?: string; gap?: number};

/** 날이 바뀌거나 이야기가 접힐 때 감독이 쓰는 짧은 말. 대사와 지명에는 쓰지 않는다. */
export default function Note({frame, durationFrames, height, props}: Stage<Props>) {
  const {lines = ['둘째 날,', '*조금 늦은* 아침'], gap = 6, color, accent} = props;
  const size = props.size ?? (height * 0.62) / (lines.length * 1.35);
  return (
    <AbsoluteFill
      style={{justifyContent: 'center', opacity: envelope(frame, durationFrames, 0, 12)}}
    >
      <Lines
        lines={lines}
        size={size}
        color={color}
        accent={accent}
        shown={(line) => progress(frame, line * gap, 14)}
        style={{paddingLeft: size * 0.5}}
      />
    </AbsoluteFill>
  );
}
