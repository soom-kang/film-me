import {Easing, interpolate} from 'remotion';

export const FPS = 30;

/** 렌더러가 그래픽에 넘기는 값 전부. 원본, 위치, 시각 정보는 들어오지 않는다. */
export type Stage<Props = Record<string, unknown>> = {
  frame: number;
  fps: number;
  width: number;
  height: number;
  durationFrames: number;
  seed: number;
  props: Props;
};

export type Curve = (t: number) => number;

export const ease = {
  linear: Easing.linear as Curve,
  out: Easing.bezier(0.22, 0.8, 0.3, 1) as Curve,
  in: Easing.bezier(0.6, 0, 0.85, 0.4) as Curve,
  both: Easing.bezier(0.6, 0, 0.2, 1) as Curve,
  /** 손으로 긋는 속도. 천천히 대고 빠르게 지나가 멈춘다. */
  hand: Easing.bezier(0.5, 0.05, 0.25, 1) as Curve,
};

export const seconds = (value: number) => Math.round(value * FPS);

/** start 프레임에 0, start + length 프레임에 1이 되고 그 밖에서는 멈춰 있다. */
export const progress = (frame: number, start: number, length: number, curve: Curve = ease.out) => (
  interpolate(frame, [start, start + Math.max(1, length)], [0, 1], {
    easing: curve,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  })
);

/** 들어오고 머물다 나간다. 마지막 프레임에서 0이 된다. leave가 0이면 끝까지 남는다. */
export const envelope = (frame: number, durationFrames: number, enter = 10, leave = 10) => (
  Math.min(
    enter ? progress(frame, 0, enter) : 1,
    leave ? 1 - progress(frame, durationFrames - 1 - leave, leave, ease.in) : 1,
  )
);

/** 적은 프레임마다 켜졌다가 천천히 꺼지는 빛. 0에서 1 사이. */
export const pulse = (frame: number, at: number[], attack = 3, release = 14) => (
  at.reduce((level, start) => Math.max(level, Math.min(
    progress(frame, start, attack),
    1 - progress(frame, start + attack, release, ease.linear),
  )), 0)
);

/** 손그림이 살아 있게 몇 프레임마다 다른 선을 쓰는 씨앗. every가 0이면 선이 멈춘다. */
export const boil = (seed: number | string, frame: number, every = 5, drawings = 3) => (
  every ? `${seed}-${Math.floor(frame / every) % drawings}` : `${seed}`
);
