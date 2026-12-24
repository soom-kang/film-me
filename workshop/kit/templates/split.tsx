import {AbsoluteFill} from 'remotion';
import {Inset, columns, full, keyedBox, type Box, type Stage} from './kit';

type Props = {
  /** composites의 boxes와 같은 값. */
  boxes?: Box[];
  /** 처음에 있던 자리. 비우면 화면 전체에서 갈라진다. */
  from?: Box[];
  moveFrames?: number;
  line?: string;
  thickness?: number;
};

/** 나란히 놓인 두 앵글의 테두리. 영상 배치는 composites가 맡으므로 상자와 시간을 똑같이 적는다. */
export default function Split({frame, width, height, props}: Stage<Props>) {
  const {
    boxes = columns(width, height, 8), moveFrames = 0, line = '#ffffff', thickness = 6,
  } = props;
  const from = props.from ?? boxes.map(() => full(width, height));
  return (
    <AbsoluteFill>
      {boxes.map((box, n) => (
        <Inset
          key={n}
          width={width}
          height={height}
          box={moveFrames ? keyedBox(frame, [{at: 0, box: from[n]}, {at: moveFrames, box}]) : box}
          line={line}
          thickness={thickness}
        />
      ))}
    </AbsoluteFill>
  );
}
