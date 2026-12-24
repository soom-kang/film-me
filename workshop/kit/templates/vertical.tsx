import {Inset, portrait, type Stage} from './kit';

type Props = {
  align?: 'left' | 'center' | 'right';
  margin?: number;
  radius?: number;
  panel?: string;
  line?: string;
  thickness?: number;
};

/**
 * 16:9 안에 놓은 세로 촬영분의 둘레를 종이색으로 채운다. 컷과 함께 바뀌도록 움직이지 않는다.
 * 가운데는 뚫려 있으므로 Workshop이 놓은 영상의 자리와 align, margin을 맞춘다.
 */
export default function Portrait({width, height, props}: Stage<Props>) {
  const {
    align = 'center', margin = 0, radius = 0, panel = '#efe9dd', line = '#2b2a28', thickness = 4,
  } = props;
  return (
    <Inset
      width={width}
      height={height}
      box={portrait(width, height, align, margin)}
      radius={radius}
      panel={panel}
      line={line}
      thickness={thickness}
    />
  );
}
