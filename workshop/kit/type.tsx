import type {CSSProperties} from 'react';

/** 렌더 VM에 두는 글꼴. 앞은 macOS, 뒤는 Linux 게스트의 것이고 Workshop의 자막은 앞의 것을 쓴다. */
export const KOREAN = '"Apple SD Gothic Neo", "Noto Sans CJK KR", sans-serif';

/** 영상 위에서 흰 글자가 묻히지 않을 만큼의 그림자. */
export const lift = (size: number) => (
  `0 ${size * 0.02}px ${size * 0.06}px rgba(0, 0, 0, 0.5), 0 0 ${size * 0.4}px rgba(0, 0, 0, 0.3)`
);

export type LinesProps = {
  /** 한 항목이 한 줄이다. 저절로 줄을 바꾸지 않는다. *별표*로 감싼 말을 강조한다. */
  lines: string[];
  size: number;
  color?: string;
  accent?: string;
  weight?: number;
  leading?: number;
  align?: 'left' | 'center' | 'right';
  /** 줄마다 드러난 정도. 0에서 1 사이. */
  shown?: (line: number) => number;
  style?: CSSProperties;
};

/**
 * 작품에 새로 쓰는 말만 그린다. 들리는 대사는 captions, 지명은 titles로 적어 Workshop이 그리게 한다.
 */
export const Lines = ({
  lines, size, color = '#ffffff', accent = '#ffd37a', weight = 600, leading = 1.35,
  align = 'left', shown = () => 1, style,
}: LinesProps) => (
  <div
    style={{
      color,
      fontFamily: KOREAN,
      fontSize: size,
      fontWeight: weight,
      letterSpacing: '-0.015em',
      lineHeight: leading,
      textAlign: align,
      textShadow: lift(size),
      whiteSpace: 'pre',
      ...style,
    }}
  >
    {lines.map((line, n) => {
      const level = shown(n);
      return (
        <div key={n} style={{opacity: level, transform: `translateY(${(1 - level) * size * 0.2}px)`}}>
          {line.split(/(\*[^*]+\*)/).map((piece, m) => (
            /^\*[^*]+\*$/.test(piece)
              ? <span key={m} style={{color: accent}}>{piece.slice(1, -1)}</span>
              : piece
          ))}
        </div>
      );
    })}
  </div>
);
