import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { AmbientParticleField, LivingElement, SPRING_PRESETS } from '../engine/MotionPrimitives';
import { FactSceneData } from '../types/scene';

export const FactMetricStage: React.FC<{ data: FactSceneData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const badgeText = data.badgeTa || 'அறிவியல் உண்மை';
  const hookText = data.questionOrHookTa || (data as unknown as { descriptionTa?: string }).descriptionTa || '';

  return (
    <div style={{ width: '100%', height: '100%', background: 'radial-gradient(circle at 50% 25%, #1E1B4B 0%, #050811 100%)', position: 'relative' }}>
      <AmbientParticleField mode="stars" count={26} />
      <LivingElement delayFrames={0} preset="snappy" floatPx={3} style={{ position: 'absolute', top: 205, left: 64, right: 170 }}>
        <div style={{ display: 'inline-block', padding: '8px 20px', borderRadius: 999, backgroundColor: '#FACC15', color: '#090E1A', fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 26, fontWeight: 700, lineHeight: 1.48 }}>
          {badgeText}
        </div>
        {hookText && (
          <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 42, fontWeight: 700, lineHeight: 1.48, color: '#F8FAFC', marginTop: 14 }}>
            {hookText}
          </div>
        )}
      </LivingElement>

      <div style={{ position: 'absolute', top: 430, left: 64, right: 170, display: 'flex', flexDirection: 'column', gap: 24 }}>
        {(data.metrics || []).map((m, idx) => {
          const rawVal = m.value ?? (m as unknown as { numericValue?: number | string }).numericValue ?? 0;
          const targetVal = Number(rawVal) || 0;
          const maxVal = Math.max(1, Number(m.maxBarValue) || targetVal || 100);
          const decimals = Number.isInteger(targetVal) ? 0 : 1;

          const delay = 14 + idx * 14;
          const progress = spring({ frame: frame - delay, fps, config: SPRING_PRESETS.smooth });
          const currentVal = interpolate(progress, [0, 1], [0, targetVal]);
          const formattedNum = currentVal.toLocaleString('en-IN', {
            minimumFractionDigits: decimals,
            maximumFractionDigits: decimals,
          });
          const barPct = Math.min(100, Math.max(4, (targetVal / maxVal) * 100 * progress));

          return (
            <LivingElement key={idx} delayFrames={delay} preset="smooth" floatPx={3} style={{ padding: '22px 26px', borderRadius: 24, backgroundColor: 'rgba(15, 23, 42, 0.82)', border: '1.5px solid rgba(255,255,255,0.12)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 12 }}>
                <span style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 30, fontWeight: 600, lineHeight: 1.48, color: '#E2E8F0' }}>
                  {m.labelTa}
                </span>
                <span style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 38, fontWeight: 700, lineHeight: 1.45, color: m.color || '#FACC15', whiteSpace: 'nowrap' }}>
                  {formattedNum} {m.suffixTa}
                </span>
              </div>
              <div style={{ marginTop: 14, height: 18, borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.1)', overflow: 'hidden' }}>
                <div style={{ width: `${barPct.toFixed(1)}%`, height: '100%', borderRadius: 999, backgroundColor: m.color || '#FACC15', boxShadow: `0 0 14px ${m.color || '#FACC15'}` }} />
              </div>
            </LivingElement>
          );
        })}
      </div>
    </div>
  );
};
