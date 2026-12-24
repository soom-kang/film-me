/**
 * 작업마다 임시 폴더로 복사되는 고정 진입점이다. 옆의 source/와 job.json은 worker가 놓는다.
 * 그래픽에는 여기서 넘기는 값만 준다.
 */
import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';
import job from './job.json';
import Graphic from './source';

const [width, height] = job.size;

const Film = () => (
  <AbsoluteFill style={{overflow: 'hidden'}}>
    <Graphic
      frame={useCurrentFrame()}
      fps={job.fps}
      width={width}
      height={height}
      durationFrames={job.frames}
      seed={job.seed}
      props={job.props}
    />
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition
    id="film"
    component={Film}
    width={width}
    height={height}
    fps={job.fps}
    durationInFrames={job.frames}
  />
));
