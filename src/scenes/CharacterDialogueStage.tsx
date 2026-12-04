import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { HumanCharacterRig } from '../characters/HumanCharacterRig';
import { AmbientParticleField, LivingElement } from '../engine/MotionPrimitives';
import { CastProfile, CharacterActor, DialogueSceneData, DialogueSetting, MouthCue, MouthShape, WordTiming } from '../types/scene';

const SETTING_THEMES: Record<
  DialogueSetting,
  { bg: string; wallAccent: string; floor: string; particle: 'dust' | 'stars' | 'embers' }
> = {
  room: { bg: 'linear-gradient(180deg, #1E293B 0%, #0F172A 72%, #090D16 100%)', wallAccent: '#38BDF8', floor: '#1E1B4B', particle: 'dust' },
  office: { bg: 'linear-gradient(180deg, #0F172A 0%, #1E293B 72%, #090E1A 100%)', wallAccent: '#FACC15', floor: '#172554', particle: 'dust' },
  outdoor: { bg: 'linear-gradient(180deg, #0C4A6E 0%, #065F46 74%, #052E16 100%)', wallAccent: '#34D399', floor: '#064E3B', particle: 'dust' },
  classroom: { bg: 'linear-gradient(180deg, #14532D 0%, #0F172A 74%, #090E1A 100%)', wallAccent: '#FDE047', floor: '#1E293B', particle: 'dust' },
  village: { bg: 'linear-gradient(180deg, #7C2D12 0%, #B45309 42%, #064E3B 76%, #022C22 100%)', wallAccent: '#FDE047', floor: '#14532D', particle: 'dust' },
  palace: { bg: 'linear-gradient(180deg, #3B0764 0%, #701A75 55%, #1E1B4B 78%, #090D16 100%)', wallAccent: '#FACC15', floor: '#311042', particle: 'embers' },
};

export const CharacterDialogueStage: React.FC<{
  data: DialogueSceneData;
  globalFrame: number;
  words: WordTiming[];
  mouthCues?: MouthCue[];
  cast?: Record<string, CastProfile>;
}> = ({ data, globalFrame, words, mouthCues = [], cast }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = globalFrame / fps;
  const currentMs = currentSec * 1000;

  const isAudioActive = words.some((w) => currentMs >= w.startMs - 40 && currentMs <= w.endMs + 60);
  const currentCue = mouthCues.find((c) => currentSec >= c.start && currentSec <= c.end);
  const activeViseme: MouthShape = currentCue ? currentCue.value : 'X';

  const theme = SETTING_THEMES[data.setting] || SETTING_THEMES.village;
  const shotType = data.shotType || 'medium';
  const weather = data.weather || 'clear';

  const resolvedActors: CharacterActor[] = (data.actors || []).slice(0, shotType === 'closeup' ? 1 : 2).map((actor, idx) => {
    const profile = cast?.[actor.id];
    return {
      ...actor,
      nameTa: profile?.nameTa || actor.nameTa || (idx === 0 ? 'ரவி' : 'தாத்தா'),
      role: profile?.role || actor.role || (idx === 0 ? 'hero' : 'elder'),
      outfit: profile?.outfit || actor.outfit || 'veshti',
      hairstyle: profile?.hairstyle || actor.hairstyle || 'side_part',
      skinColor: profile?.skinColor || actor.skinColor,
      primaryColor: profile?.primaryColor || actor.primaryColor || actor.shirtColor,
      secondaryColor: profile?.secondaryColor || actor.secondaryColor,
      hairColor: profile?.hairColor || actor.hairColor,
      hasGlasses: profile?.hasGlasses ?? actor.hasGlasses,
    };
  });

  const stageScale = shotType === 'closeup' ? 1.48 : shotType === 'medium' ? 1.18 : 0.96;
  const stageBottom = shotType === 'closeup' ? 430 : shotType === 'medium' ? 540 : 620;
  const lightningFlash = weather === 'storm' && (frame % 135 === 40 || frame % 135 === 43);

  return (
    <div style={{ width: '100%', height: '100%', background: theme.bg, position: 'relative', overflow: 'hidden' }}>
      {data.backgroundImage ? (
        <Img
          src={staticFile(data.backgroundImage)}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter:
              weather === 'night'
                ? 'brightness(0.55) saturate(0.85)'
                : weather === 'rain' || weather === 'storm'
                ? 'brightness(0.68) contrast(1.08)'
                : 'brightness(0.95)',
            transform: `scale(${shotType === 'closeup' ? 1.24 : shotType === 'medium' ? 1.1 : 1.0})`,
          }}
        />
      ) : (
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
      )}

      {weather === 'night' && (
        <div style={{ position: 'absolute', inset: 0, backgroundColor: 'rgba(9, 14, 38, 0.42)', pointerEvents: 'none' }} />
      )}
      {weather === 'golden' && (
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(251, 191, 36, 0.18) 0%, transparent 65%)', pointerEvents: 'none' }} />
      )}
      {lightningFlash && (
        <div style={{ position: 'absolute', inset: 0, backgroundColor: 'rgba(255, 255, 255, 0.55)', pointerEvents: 'none' }} />
      )}

      <AmbientParticleField
        mode={weather === 'rain' || weather === 'storm' ? 'rain' : weather === 'night' ? 'stars' : theme.particle}
        count={weather === 'rain' || weather === 'storm' ? 42 : 20}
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
          bottom: stageBottom,
          left: 44,
          right: 145,
          display: 'flex',
          justifyContent: resolvedActors.length === 1 ? 'center' : 'space-between',
          alignItems: 'flex-end',
        }}
      >
        {resolvedActors.map((actor, idx) => (
          <div key={actor.id || idx} style={{ transform: `scale(${actor.isSpeaking ? 1.03 : 0.97})` }}>
            <HumanCharacterRig
              actor={actor}
              isAudioActive={isAudioActive}
              activeViseme={actor.isSpeaking ? activeViseme : 'X'}
              scale={stageScale}
            />
          </div>
        ))}
      </div>
    </div>
  );
};
