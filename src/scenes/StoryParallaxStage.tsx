import React from 'react';
import { Atom, Award, BookOpen, Brain, Compass, Cpu, Flame, Globe, Lightbulb, Moon, Rocket, Shield, Sparkles, Sun, Zap } from 'lucide-react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { AmbientParticleField, LivingElement } from '../engine/MotionPrimitives';
import { StorySceneData } from '../types/scene';

const ICON_MAP: Record<string, React.ComponentType<{ size?: number; color?: string }>> = {
  Flame, Zap, Rocket, Atom, BookOpen, Compass, Sparkles, Globe, Brain, Cpu, Sun, Moon, Shield, Award, Lightbulb,
};

export const StoryParallaxStage: React.FC<{ data: StorySceneData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;
  const midPanX = interpolate(sec, [0, 8], [0, -36], { extrapolateRight: 'clamp' });
  const forePanX = interpolate(sec, [0, 8], [0, -78], { extrapolateRight: 'clamp' });
  const IconComp = ICON_MAP[data.focalIconName] ?? Sparkles;

  return (
    <div style={{ width: '100%', height: '100%', background: `linear-gradient(180deg, ${data.skyColors[0]} 0%, ${data.skyColors[1]} 100%)`, position: 'relative', overflow: 'hidden' }}>
      <AmbientParticleField mode={data.particleMode} count={34} />
      <svg viewBox="0 0 1200 1920" style={{ position: 'absolute', inset: 0, width: '115%', height: '100%', transform: `translate3d(${midPanX.toFixed(1)}px, 0, 0)` }}>
        <path d={data.midgroundSvgD} fill="rgba(15, 23, 42, 0.58)" />
      </svg>
      <svg viewBox="0 0 1300 1920" style={{ position: 'absolute', inset: 0, width: '125%', height: '100%', transform: `translate3d(${forePanX.toFixed(1)}px, 0, 0)` }}>
        <path d={data.foregroundSvgD} fill="rgba(5, 8, 17, 0.88)" />
      </svg>
      <LivingElement delayFrames={6} preset="pop" floatPx={8} style={{ position: 'absolute', top: 230, left: 64, right: 170, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 20 }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 14, padding: '12px 22px', borderRadius: 999, backgroundColor: 'rgba(9, 14, 26, 0.82)', border: `2px solid ${data.accentColor}` }}>
          <IconComp size={30} color={data.accentColor} />
          <span style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 28, fontWeight: 700, lineHeight: 1.48, color: data.accentColor }}>
            {data.eraOrChapterTa}
          </span>
        </div>
        <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 50, fontWeight: 700, lineHeight: 1.5, color: '#F8FAFC', padding: '24px 28px', borderRadius: 28, backgroundColor: 'rgba(9, 14, 26, 0.78)', border: '1px solid rgba(255,255,255,0.16)', boxShadow: '0 24px 60px rgba(0,0,0,0.5)' }}>
          {data.headlineTa}
          {data.subTextTa && (
            <div style={{ marginTop: 14, fontSize: 30, fontWeight: 600, lineHeight: 1.48, color: '#CBD5E1' }}>
              {data.subTextTa}
            </div>
          )}
        </div>
      </LivingElement>
    </div>
  );
};
