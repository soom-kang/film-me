/** 왼쪽 위 x, y와 폭, 높이. edit.json의 box와 순서가 같다. */
export type Box = [x: number, y: number, w: number, h: number];

export const full = (width: number, height: number): Box => [0, 0, width, height];

/** 음수를 주면 바깥으로 넓어진다. */
export const inner = ([x, y, w, h]: Box, by: number): Box => (
  [x + by, y + by, w - 2 * by, h - 2 * by]
);

export const columns = (width: number, height: number, gap = 0, share = 0.5): [Box, Box] => {
  const left = Math.round((width - gap) * share);
  return [[0, 0, left, height], [left + gap, 0, width - left - gap, height]];
};

export const rows = (width: number, height: number, gap = 0, share = 0.5): [Box, Box] => {
  const top = Math.round((height - gap) * share);
  return [[0, 0, width, top], [0, top + gap, width, height - top - gap]];
};

/** 16:9 화면 안에 세로 화면(9:16)이 놓일 자리. */
export const portrait = (
  width: number,
  height: number,
  align: 'left' | 'center' | 'right' = 'center',
  margin = 0,
): Box => {
  const h = height - 2 * margin;
  const w = Math.round((h * 9) / 16);
  const x = {left: margin, center: Math.round((width - w) / 2), right: width - w - margin}[align];
  return [x, margin, w, h];
};
