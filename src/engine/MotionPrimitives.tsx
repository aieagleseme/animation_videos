import React, { useMemo } from 'react';
import { getLength, getPointAtLength } from '@remotion/paths';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const SPRING_PRESETS = {
  snappy: { damping: 18, stiffness: 220, mass: 0.8 },
  smooth: { damping: 24, stiffness: 140, mass: 1.0 },
  pop: { damping: 12, stiffness: 190, mass: 0.85 },
} as const;

export const LivingElement: React.FC<{
  children: React.ReactNode;
  delayFrames?: number;
  preset?: keyof typeof SPRING_PRESETS;
  floatPx?: number;
  slideY?: number;
  style?: React.CSSProperties;
}> = ({ children, delayFrames = 0, preset = 'smooth', floatPx = 5, slideY = 26, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entrance = spring({ frame: frame - delayFrames, fps, config: SPRING_PRESETS[preset] });
  const sec = frame / fps;
  const ambientY = Math.sin(sec * 2.6 + delayFrames * 0.1) * floatPx;
  const ambientScale = 1 + Math.sin(sec * 2.1) * 0.012;
  const translateY = interpolate(entrance, [0, 1], [slideY, 0]) + ambientY;
  const opacity = interpolate(entrance, [0, 0.35], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(entrance, [0, 1], [0.92, 1]) * ambientScale;

  return (
    <div
      style={{
        opacity,
        transform: `translate3d(0, ${translateY.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`,
        willChange: 'transform, opacity',
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const AnimatedSvgPath: React.FC<{
  d: string;
  startFrame: number;
  durationFrames?: number;
  stroke?: string;
  strokeWidth?: number;
  fill?: string;
  glowColor?: string;
}> = ({ d, startFrame, durationFrames = 45, stroke = '#38BDF8', strokeWidth = 4, fill = 'none', glowColor }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const eased = 1 - Math.pow(1 - progress, 3);

  return (
    <path
      d={d}
      pathLength={1}
      strokeDasharray="1"
      strokeDashoffset={1 - eased}
      stroke={stroke}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      fill={fill}
      style={{ filter: glowColor ? `drop-shadow(0 0 10px ${glowColor})` : undefined }}
    />
  );
};

export const PathFlowParticles: React.FC<{
  d: string;
  count: number;
  color: string;
  startFrame: number;
  speedCyclesPerSec?: number;
  radius?: number;
}> = ({ d, count, color, startFrame, speedCyclesPerSec = 0.45, radius = 6 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const totalLen = useMemo(() => {
    try {
      return getLength(d);
    } catch {
      return 0;
    }
  }, [d]);

  if (totalLen <= 0 || frame < startFrame) return null;
  const elapsedSec = (frame - startFrame) / fps;
  const fadeIn = interpolate(frame, [startFrame, startFrame + 18], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <g opacity={fadeIn}>
      {Array.from({ length: count }).map((_, idx) => {
        const t = (elapsedSec * speedCyclesPerSec + idx / count) % 1;
        const pt = getPointAtLength(d, t * totalLen);
        return (
          <circle
            key={idx}
            cx={pt.x}
            cy={pt.y}
            r={radius}
            fill={color}
            style={{ filter: `drop-shadow(0 0 8px ${color})` }}
          />
        );
      })}
    </g>
  );
};

export const AmbientParticleField: React.FC<{
  mode: 'embers' | 'stars' | 'rain' | 'dust';
  count?: number;
}> = ({ mode, count = 28 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const sec = frame / fps;
  const seeds = useMemo(
    () =>
      Array.from({ length: count }).map((_, i) => ({
        x0: ((i * 173) % 100) / 100,
        y0: ((i * 293) % 100) / 100,
        size: 3 + (i % 5) * 1.6,
        speed: 0.08 + (i % 7) * 0.025,
        phase: i * 1.1,
      })),
    [count]
  );
  const colorMap = { embers: '#FB923C', stars: '#E0F2FE', rain: '#38BDF8', dust: '#FDE68A' };

  return (
    <svg width={width} height={height} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      {seeds.map((s, idx) => {
        let x = s.x0 * width + Math.sin(sec * 1.4 + s.phase) * 24;
        let y = s.y0 * height;
        if (mode === 'embers') y = (((s.y0 - sec * s.speed) % 1) + 1) % 1 * height;
        else if (mode === 'rain') {
          y = ((s.y0 + sec * s.speed * 4.5) % 1) * height;
          x = (((s.x0 - sec * 0.12) % 1) + 1) % 1 * width;
        } else if (mode === 'dust') y = (((s.y0 + Math.cos(sec * 0.6 + s.phase) * 0.05) % 1) + 1) % 1 * height;
        const twinkle = mode === 'stars' ? 0.25 + 0.75 * Math.abs(Math.sin(sec * 2.2 + s.phase)) : 0.55;

        return mode === 'rain' ? (
          <line key={idx} x1={x} y1={y} x2={x - 6} y2={y + 24} stroke={colorMap[mode]} strokeWidth={2} opacity={0.45} />
        ) : (
          <circle key={idx} cx={x} cy={y} r={s.size} fill={colorMap[mode]} opacity={twinkle} />
        );
      })}
    </svg>
  );
};
