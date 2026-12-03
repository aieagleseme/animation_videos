import React from 'react';
import { useVideoConfig } from 'remotion';
import { HumanCharacterRig } from '../characters/HumanCharacterRig';
import { AmbientParticleField, LivingElement } from '../engine/MotionPrimitives';
import { CastProfile, CharacterActor, DialogueSceneData, DialogueSetting, WordTiming } from '../types/scene';

const SETTING_THEMES: Record<
  DialogueSetting,
  { bg: string; wallAccent: string; floor: string; particle: 'dust' | 'stars' | 'embers' }
> = {
  room: {
    bg: 'linear-gradient(180deg, #1E293B 0%, #0F172A 72%, #090D16 100%)',
    wallAccent: '#38BDF8',
    floor: '#1E1B4B',
    particle: 'dust',
  },
  office: {
    bg: 'linear-gradient(180deg, #0F172A 0%, #1E293B 72%, #090E1A 100%)',
    wallAccent: '#FACC15',
    floor: '#172554',
    particle: 'dust',
  },
  outdoor: {
    bg: 'linear-gradient(180deg, #0C4A6E 0%, #065F46 74%, #052E16 100%)',
    wallAccent: '#34D399',
    floor: '#064E3B',
    particle: 'dust',
  },
  classroom: {
    bg: 'linear-gradient(180deg, #14532D 0%, #0F172A 74%, #090E1A 100%)',
    wallAccent: '#FDE047',
    floor: '#1E293B',
    particle: 'dust',
  },
  village: {
    bg: 'linear-gradient(180deg, #7C2D12 0%, #B45309 42%, #064E3B 76%, #022C22 100%)',
    wallAccent: '#FDE047',
    floor: '#14532D',
    particle: 'dust',
  },
  palace: {
    bg: 'linear-gradient(180deg, #3B0764 0%, #701A75 55%, #1E1B4B 78%, #090D16 100%)',
    wallAccent: '#FACC15',
    floor: '#311042',
    particle: 'embers',
  },
};

const renderSettingScenery = (setting: DialogueSetting, accent: string) => {
  if (setting === 'village') {
    return (
      <svg viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' }}>
        <circle cx={760} cy={540} r={85} fill="rgba(254, 240, 138, 0.25)" />
        <path d="M 120 1160 L 120 930 L 290 830 L 460 930 L 460 1160 Z" fill="rgba(15, 23, 42, 0.45)" />
        <path d="M 95 935 L 290 815 L 485 935 Z" fill="#9A3412" opacity={0.75} />
        <rect x={255} y={1020} width={70} height={140} rx={6} fill="#451A03" opacity={0.75} />
        <path d="M 830 1160 Q 815 920 855 720" fill="none" stroke="#451A03" strokeWidth={18} opacity={0.7} />
        <path d="M 855 720 Q 760 690 710 750 M 855 720 Q 940 680 990 740 M 855 720 Q 780 630 730 660 M 855 720 Q 920 620 975 655" fill="none" stroke="#065F46" strokeWidth={16} strokeLinecap="round" opacity={0.8} />
      </svg>
    );
  }
  if (setting === 'palace') {
    return (
      <svg viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' }}>
        <rect x={110} y={560} width={54} height={600} fill="rgba(250, 204, 21, 0.16)" stroke="#FACC15" strokeWidth={2} />
        <rect x={760} y={560} width={54} height={600} fill="rgba(250, 204, 21, 0.16)" stroke="#FACC15" strokeWidth={2} />
        <path d="M 164 650 Q 462 490 760 650" fill="none" stroke="#FACC15" strokeWidth={6} opacity={0.5} />
      </svg>
    );
  }
  return (
    <div
      style={{
        position: 'absolute',
        top: 520,
        left: 110,
        width: 440,
        height: 240,
        borderRadius: 24,
        backgroundColor: 'rgba(255,255,255,0.05)',
        border: `2px solid ${accent}33`,
      }}
    />
  );
};

export const CharacterDialogueStage: React.FC<{
  data: DialogueSceneData;
  globalFrame: number;
  words: WordTiming[];
  cast?: Record<string, CastProfile>;
}> = ({ data, globalFrame, words, cast }) => {
  const { fps } = useVideoConfig();
  const currentMs = (globalFrame / fps) * 1000;

  const isAudioActive = words.some((w) => currentMs >= w.startMs - 40 && currentMs <= w.endMs + 60);
  const theme = SETTING_THEMES[data.setting] || SETTING_THEMES.room;

  const resolvedActors: CharacterActor[] = (data.actors || []).slice(0, 2).map((actor, idx) => {
    const profile = cast?.[actor.id];
    return {
      ...actor,
      nameTa: profile?.nameTa || actor.nameTa || (idx === 0 ? 'ரவி' : 'மீனா'),
      role: profile?.role || actor.role || (idx === 0 ? 'hero' : 'friend'),
      outfit: profile?.outfit || actor.outfit || 'casual',
      hairstyle: profile?.hairstyle || actor.hairstyle || 'short_modern',
      skinColor: profile?.skinColor || actor.skinColor,
      primaryColor: profile?.primaryColor || actor.primaryColor || actor.shirtColor,
      secondaryColor: profile?.secondaryColor || actor.secondaryColor,
      hairColor: profile?.hairColor || actor.hairColor,
      hasGlasses: profile?.hasGlasses ?? actor.hasGlasses,
    };
  });

  return (
    <div style={{ width: '100%', height: '100%', background: theme.bg, position: 'relative', overflow: 'hidden' }}>
      <AmbientParticleField mode={theme.particle} count={20} />
      {renderSettingScenery(data.setting, theme.wallAccent)}

      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: 760,
          backgroundColor: theme.floor,
          borderTop: `3px solid ${theme.wallAccent}44`,
        }}
      />

      <LivingElement delayFrames={0} preset="snappy" floatPx={3} style={{ position: 'absolute', top: 205, left: 64, right: 170 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
          <span style={{ padding: '8px 20px', borderRadius: 999, backgroundColor: theme.wallAccent, color: '#090E1A', fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 25, fontWeight: 700, lineHeight: 1.48 }}>
            {data.chapterBadgeTa}
          </span>
          {data.propBadgeTa && (
            <span style={{ padding: '8px 18px', borderRadius: 999, backgroundColor: 'rgba(9, 14, 26, 0.85)', border: '1.5px solid #FACC15', color: '#FACC15', fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 24, fontWeight: 700, lineHeight: 1.48 }}>
              {data.propBadgeTa}
            </span>
          )}
        </div>

        <div style={{ marginTop: 16, padding: '20px 26px', borderRadius: 26, backgroundColor: 'rgba(9, 14, 26, 0.88)', border: `2px solid ${theme.wallAccent}66`, boxShadow: '0 18px 40px rgba(0,0,0,0.45)' }}>
          {data.speakerNameTa && (
            <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 24, fontWeight: 700, lineHeight: 1.45, color: '#FACC15', marginBottom: 4 }}>
              {data.speakerNameTa}
            </div>
          )}
          <div style={{ fontFamily: '"Noto Sans Tamil", sans-serif', fontSize: 38, fontWeight: 700, lineHeight: 1.48, color: '#F8FAFC' }}>
            {data.bubbleTextTa}
          </div>
        </div>
      </LivingElement>

      <div
        style={{
          position: 'absolute',
          bottom: 615,
          left: 44,
          right: 145,
          display: 'flex',
          justifyContent: resolvedActors.length === 1 ? 'center' : 'space-between',
          alignItems: 'flex-end',
        }}
      >
        {resolvedActors.map((actor, idx) => (
          <div
            key={actor.id || idx}
            style={{
              transform: `scale(${actor.isSpeaking ? 1.04 : 0.96})`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
            }}
          >
            <HumanCharacterRig actor={actor} isAudioActive={isAudioActive} scale={resolvedActors.length === 1 ? 1.24 : 1.06} />
          </div>
        ))}
      </div>
    </div>
  );
};
