import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import {
  AmbientParticleField,
  AnimatedSvgPath,
  LivingElement,
  PathFlowParticles,
  SPRING_PRESETS,
} from '../engine/MotionPrimitives';
import { ScienceSceneData } from '../types/scene';

export const ScienceCutawayStage: React.FC<{ data: ScienceSceneData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cutawayProgress = spring({
    frame: frame - (data.cutawayStartOffset ?? 35),
    fps,
    config: SPRING_PRESETS.smooth,
  });

  const headerText = data.headerTa || 'அறிவியல் விளக்கம்';

  return (
    <div style={{ width: '100%', height: '100%', background: 'radial-gradient(circle at 50% 35%, #0F172A 0%, #050811 100%)', position: 'relative' }}>
      <AmbientParticleField mode="dust" count={22} />
      <LivingElement delayFrames={0} preset="snappy" floatPx={3} style={{ position: 'absolute', top: 205, left: 64, right: 170 }}>
        <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 44, fontWeight: 700, lineHeight: 1.48, color: '#F8FAFC', paddingBlock: '0.12em' }}>
          {headerText}
        </div>
        {data.subHeaderTa && (
          <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 28, fontWeight: 600, lineHeight: 1.48, color: '#38BDF8', marginTop: 6 }}>
            {data.subHeaderTa}
          </div>
        )}
      </LivingElement>

      <div style={{ position: 'absolute', top: 390, left: 64, width: 846, height: 680, borderRadius: 32, backgroundColor: 'rgba(15, 23, 42, 0.72)', border: '1.5px solid rgba(56, 189, 248, 0.28)', boxShadow: '0 24px 60px rgba(0, 0, 0, 0.5)' }}>
        <svg viewBox={data.svgViewBox || '0 0 846 680'} width="100%" height="100%">
          {(data.basePaths || []).map((layer, i) => {
            const startOff = Math.min(layer.startFrameOffset ?? i * 18, 90);
            const drawDur = Math.min(Math.max(layer.durationFrames ?? 40, 20), 55);
            const flowCfg =
              typeof layer.flowParticles === 'object' && layer.flowParticles !== null
                ? layer.flowParticles
                : layer.flowParticles
                ? { count: 7, color: layer.stroke || '#FACC15', speedCyclesPerSec: 0.65 }
                : null;

            return (
              <React.Fragment key={layer.id || i}>
                <AnimatedSvgPath d={layer.d} startFrame={startOff} durationFrames={drawDur} stroke={layer.stroke || '#38BDF8'} strokeWidth={layer.strokeWidth ?? 6} fill={layer.fill ?? 'none'} glowColor={layer.glowColor || layer.stroke} />
                {flowCfg && (
                  <PathFlowParticles d={layer.d} count={flowCfg.count || 6} color={flowCfg.color || '#FACC15'} startFrame={startOff + Math.round(drawDur * 0.6)} speedCyclesPerSec={flowCfg.speedCyclesPerSec ?? 0.65} />
                )}
              </React.Fragment>
            );
          })}
          {(data.cutawayPaths || []).length > 0 && (
            <g opacity={cutawayProgress}>
              {data.cutawayPaths!.map((layer, i) => {
                const startOff = Math.min(layer.startFrameOffset ?? 35 + i * 15, 110);
                const drawDur = Math.min(Math.max(layer.durationFrames ?? 35, 20), 50);
                const flowCfg =
                  typeof layer.flowParticles === 'object' && layer.flowParticles !== null
                    ? layer.flowParticles
                    : layer.flowParticles
                    ? { count: 6, color: layer.stroke || '#38BDF8', speedCyclesPerSec: 0.7 }
                    : null;

                return (
                  <React.Fragment key={layer.id || `cut_${i}`}>
                    <AnimatedSvgPath d={layer.d} startFrame={startOff} durationFrames={drawDur} stroke={layer.stroke || '#38BDF8'} strokeWidth={layer.strokeWidth ?? 5} fill={layer.fill ?? 'none'} glowColor={layer.glowColor || layer.stroke} />
                    {flowCfg && (
                      <PathFlowParticles d={layer.d} count={flowCfg.count || 6} color={flowCfg.color || '#38BDF8'} startFrame={startOff + 15} speedCyclesPerSec={flowCfg.speedCyclesPerSec ?? 0.7} />
                    )}
                  </React.Fragment>
                );
              })}
            </g>
          )}
        </svg>

        {(data.callouts || []).map((c, idx) => (
          <LivingElement
            key={idx}
            delayFrames={Math.min(c.delayFrames ?? 25 + idx * 20, 120)}
            preset="pop"
            floatPx={4}
            slideY={16}
            style={{
              position: 'absolute',
              left: Math.min(Math.max(c.x ?? 80, 20), 540),
              top: Math.min(Math.max(c.y ?? 80 + idx * 90, 20), 560),
              backgroundColor: 'rgba(9, 14, 26, 0.92)',
              border: `2px solid ${c.accentColor ?? '#FACC15'}`,
              borderRadius: 16,
              padding: '8px 16px',
              boxShadow: '0 10px 24px rgba(0,0,0,0.45)',
            }}
          >
            <span style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 26, fontWeight: 700, lineHeight: 1.48, color: c.accentColor ?? '#FACC15', whiteSpace: 'nowrap' }}>
              {c.labelTa}
            </span>
          </LivingElement>
        ))}
      </div>
    </div>
  );
};
