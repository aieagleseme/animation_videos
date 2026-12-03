import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { AmbientParticleField, LivingElement, SPRING_PRESETS } from '../engine/MotionPrimitives';
import { TimelineSceneData } from '../types/scene';

export const TimelineHistoryStage: React.FC<{ data: TimelineSceneData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const spineHeightPct = interpolate(frame, [0, 75], [0, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const badgeText = data.badgeTa || 'படிப்படியான நிகழ்வுகள்';
  const headerText = data.headerTa || 'முக்கிய கட்டங்கள்';

  return (
    <div style={{ width: '100%', height: '100%', background: 'radial-gradient(circle at 30% 25%, #0F2942 0%, #050811 100%)', position: 'relative' }}>
      <AmbientParticleField mode="dust" count={24} />
      <LivingElement delayFrames={0} preset="snappy" floatPx={3} style={{ position: 'absolute', top: 205, left: 64, right: 170 }}>
        <div style={{ display: 'inline-block', padding: '8px 20px', borderRadius: 999, backgroundColor: '#38BDF8', color: '#090E1A', fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 26, fontWeight: 700, lineHeight: 1.48 }}>
          {badgeText}
        </div>
        <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 42, fontWeight: 700, lineHeight: 1.48, color: '#F8FAFC', marginTop: 12 }}>
          {headerText}
        </div>
      </LivingElement>

      <div style={{ position: 'absolute', top: 410, left: 88, width: 6, height: 620, backgroundColor: 'rgba(255,255,255,0.12)', borderRadius: 999 }}>
        <div style={{ width: '100%', height: `${spineHeightPct.toFixed(1)}%`, backgroundColor: '#38BDF8', boxShadow: '0 0 16px #38BDF8', borderRadius: 999 }} />
      </div>

      <div style={{ position: 'absolute', top: 400, left: 126, right: 170, display: 'flex', flexDirection: 'column', gap: 22 }}>
        {(data.milestones || []).slice(0, 3).map((item, idx) => {
          const delay = 14 + idx * 20;
          const pop = spring({ frame: frame - delay, fps, config: SPRING_PRESETS.pop });
          const accent = item.accentColor ?? '#FACC15';

          return (
            <LivingElement key={idx} delayFrames={delay} preset="smooth" floatPx={3} style={{ position: 'relative', padding: '18px 24px', borderRadius: 22, backgroundColor: 'rgba(15, 23, 42, 0.85)', border: `1.5px solid ${accent}55` }}>
              <div style={{ position: 'absolute', left: -47, top: 28, width: 22, height: 22, borderRadius: 999, backgroundColor: accent, boxShadow: `0 0 14px ${accent}`, transform: `scale(${pop.toFixed(3)})` }} />
              <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 24, fontWeight: 700, lineHeight: 1.45, color: accent }}>{item.markerTa}</div>
              <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 32, fontWeight: 700, lineHeight: 1.48, color: '#F8FAFC', marginTop: 4 }}>{item.titleTa}</div>
              <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 26, fontWeight: 600, lineHeight: 1.48, color: '#CBD5E1', marginTop: 4 }}>{item.detailTa}</div>
            </LivingElement>
          );
        })}
      </div>
    </div>
  );
};
