import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CameraKeyframe } from '../types/scene';

export const CameraRig: React.FC<{
  children: React.ReactNode;
  keyframes?: CameraKeyframe[];
  ambientDrift?: boolean;
}> = ({
  children,
  keyframes = [
    { frame: 0, zoom: 1.0, x: 0, y: 0 },
    { frame: 240, zoom: 1.07, x: 0, y: -16 },
  ],
  ambientDrift = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  let zoom = keyframes[0]?.zoom ?? 1;
  let panX = keyframes[0]?.x ?? 0;
  let panY = keyframes[0]?.y ?? 0;

  for (let i = 0; i < keyframes.length - 1; i++) {
    const curr = keyframes[i];
    const next = keyframes[i + 1];
    if (frame >= curr.frame && frame <= next.frame) {
      const t = spring({
        frame: frame - curr.frame,
        fps,
        durationInFrames: Math.max(1, next.frame - curr.frame),
        config: { damping: 26, stiffness: 110, mass: 1 },
      });
      zoom = interpolate(t, [0, 1], [curr.zoom, next.zoom]);
      panX = interpolate(t, [0, 1], [curr.x, next.x]);
      panY = interpolate(t, [0, 1], [curr.y, next.y]);
      break;
    } else if (frame > next.frame) {
      zoom = next.zoom;
      panX = next.x;
      panY = next.y;
    }
  }

  const sec = frame / fps;
  const driftX = ambientDrift ? Math.sin(sec * 1.25) * 4.5 : 0;
  const driftY = ambientDrift ? Math.cos(sec * 0.9) * 5.5 : 0;
  const driftRot = ambientDrift ? Math.sin(sec * 0.65) * 0.25 : 0;

  return (
    <div style={{ width: '100%', height: '100%', overflow: 'hidden', position: 'relative' }}>
      <div
        style={{
          width: '100%',
          height: '100%',
          transform: `translate3d(${(panX + driftX).toFixed(2)}px, ${(panY + driftY).toFixed(2)}px, 0) scale(${zoom.toFixed(4)}) rotate(${driftRot.toFixed(2)}deg)`,
          transformOrigin: 'center center',
          willChange: 'transform',
        }}
      >
        {children}
      </div>
    </div>
  );
};
