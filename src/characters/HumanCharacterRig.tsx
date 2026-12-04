import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { CharacterActor, CharacterEmotion, HairStyle, MouthShape, OutfitStyle } from '../types/scene';
import { HeldPropItem } from './CharacterProps';

const POSE_ANGLES: Record<string, { lShoulder: number; lElbow: number; rShoulder: number; rElbow: number; headTilt: number }> = {
  idle: { lShoulder: 10, lElbow: -12, rShoulder: -10, rElbow: 12, headTilt: 0 },
  explaining: { lShoulder: 14, lElbow: -16, rShoulder: -52, rElbow: -64, headTilt: -3 },
  thinking_chin: { lShoulder: 12, lElbow: -18, rShoulder: 34, rElbow: 136, headTilt: 6 },
  pointing: { lShoulder: 10, lElbow: -14, rShoulder: -68, rElbow: -28, headTilt: -4 },
  hands_up: { lShoulder: 125, lElbow: 24, rShoulder: -125, rElbow: -24, headTilt: 0 },
  namaste: { lShoulder: -24, lElbow: -118, rShoulder: 24, rElbow: 118, headTilt: 4 },
  walking: { lShoulder: 22, lElbow: -20, rShoulder: -22, rElbow: 20, headTilt: -2 },
};

const renderHair = (hairstyle: HairStyle, hairColor: string) => {
  if (hairstyle === 'bun_flowers') {
    return (
      <g>
        <circle cx={-48} cy={-114} r={24} fill={hairColor} />
        <path d="M -68 -102 A 24 24 0 0 1 -34 -132" fill="none" stroke="#F8FAFC" strokeWidth={7} strokeDasharray="6 4" strokeLinecap="round" />
        <path d="M -62 -82 C -64 -148 64 -148 62 -82 C 42 -114 -42 -114 -62 -82 Z" fill={hairColor} />
        <circle cx={0} cy={-106} r={4} fill="#DC2626" />
      </g>
    );
  }
  if (hairstyle === 'braid') {
    return (
      <g>
        <path d="M -52 -72 Q -74 -10 -60 68" fill="none" stroke={hairColor} strokeWidth={16} strokeLinecap="round" />
        <circle cx={-60} cy={70} r={7} fill="#FACC15" />
        <path d="M -62 -82 C -64 -148 64 -148 62 -82 C 42 -114 -42 -114 -62 -82 Z" fill={hairColor} />
        <circle cx={0} cy={-106} r={4} fill="#DC2626" />
      </g>
    );
  }
  if (hairstyle === 'elder_bald') {
    return (
      <g>
        <path d="M -62 -86 C -64 -112 -46 -116 -42 -84 Z" fill={hairColor} />
        <path d="M 62 -86 C 64 -112 46 -116 42 -84 Z" fill={hairColor} />
        <path d="M -22 -46 Q 0 -54 22 -46" fill="none" stroke={hairColor} strokeWidth={5} strokeLinecap="round" />
      </g>
    );
  }
  if (hairstyle === 'turban') {
    return (
      <g>
        <path d="M -68 -92 C -70 -164 70 -164 68 -92 Z" fill="#D97706" />
        <path d="M -64 -104 Q 0 -132 64 -104" fill="none" stroke="#FACC15" strokeWidth={7} />
        <circle cx={0} cy={-136} r={11} fill="#DC2626" stroke="#FACC15" strokeWidth={3} />
      </g>
    );
  }
  if (hairstyle === 'side_part') {
    return (
      <g>
        <path d="M -62 -84 C -64 -152 64 -150 62 -84 C 48 -116 14 -126 -18 -110 C -38 -118 -54 -108 -62 -84 Z" fill={hairColor} />
        <path d="M -22 -48 Q 0 -55 22 -48" fill="none" stroke={hairColor} strokeWidth={5.5} strokeLinecap="round" />
      </g>
    );
  }
  return (
    <path d="M -62 -86 C -64 -148 64 -148 62 -86 C 54 -116 26 -122 0 -116 C -26 -122 -54 -116 -62 -86 Z" fill={hairColor} />
  );
};

const renderBodyOutfit = (outfit: OutfitStyle, primary: string, secondary: string) => {
  if (outfit === 'veshti') {
    return (
      <g>
        <rect x={108} y={232} width={124} height={118} rx={34} fill={primary} />
        <path d="M 142 232 L 170 264 L 198 232 Z" fill="rgba(0,0,0,0.12)" />
        <rect x={110} y={344} width={120} height={154} rx={10} fill="#FFFBEB" stroke="#CBD5E1" strokeWidth={2} />
        <rect x={110} y={482} width={120} height={10} fill="#F59E0B" />
        <path d="M 122 232 L 144 232 L 138 352 L 116 352 Z" fill="#FFFBEB" stroke="#DC2626" strokeWidth={2.5} />
      </g>
    );
  }
  if (outfit === 'saree') {
    return (
      <g>
        <rect x={108} y={232} width={124} height={266} rx={36} fill={primary} />
        <path d="M 114 236 L 226 376 L 226 445 L 110 302 Z" fill={secondary} />
        <path d="M 114 236 L 226 376" stroke="#FACC15" strokeWidth={5} />
        <rect x={108} y={482} width={124} height={10} fill="#FACC15" />
      </g>
    );
  }
  if (outfit === 'blazer') {
    return (
      <g>
        <rect x={108} y={232} width={124} height={266} rx={38} fill={primary} />
        <path d="M 142 232 L 170 302 L 198 232 Z" fill="#F8FAFC" />
        <path d="M 165 256 L 175 256 L 178 308 L 170 318 L 162 308 Z" fill={secondary} />
      </g>
    );
  }
  if (outfit === 'student_uniform') {
    return (
      <g>
        <rect x={108} y={232} width={124} height={116} rx={32} fill="#F8FAFC" />
        <rect x={110} y={344} width={120} height={154} rx={12} fill={primary} />
        <path d="M 164 244 L 176 244 L 179 316 L 170 326 L 161 316 Z" fill={secondary} />
      </g>
    );
  }
  return (
    <g>
      <rect x={108} y={232} width={124} height={132} rx={36} fill={primary} />
      <rect x={114} y={358} width={50} height={140} rx={16} fill="#1E293B" />
      <rect x={176} y={358} width={50} height={140} rx={16} fill="#1E293B" />
    </g>
  );
};

const renderVisemeMouth = (viseme: MouthShape, emotion: CharacterEmotion) => {
  switch (viseme) {
    case 'A':
      return (
        <g>
          <path d="M -17 -38 Q 0 -35 17 -38" fill="none" stroke="#5C1916" strokeWidth={4.5} strokeLinecap="round" />
          <path d="M -10 -34 Q 0 -32 10 -34" fill="none" stroke="rgba(120, 50, 40, 0.35)" strokeWidth={2} strokeLinecap="round" />
        </g>
      );
    case 'B':
      return (
        <g>
          <rect x={-16} y={-44} width={32} height={11} rx={5.5} fill="#FFFFFF" stroke="#5C1916" strokeWidth={2.5} />
          <line x1={-15} y1={-38.5} x2={15} y2={-38.5} stroke="#CBD5E1" strokeWidth={1.6} />
        </g>
      );
    case 'C':
      return (
        <g>
          <ellipse cx={0} cy={-38} rx={16} ry={9.5} fill="#7F1D1D" stroke="#450A0A" strokeWidth={2.5} />
          <path d="M -11 -44 Q 0 -42 11 -44 L 9 -41 Q 0 -40 -9 -41 Z" fill="#FFFFFF" />
          <ellipse cx={0} cy={-32} rx={8.5} ry={3.5} fill="#F43F5E" />
        </g>
      );
    case 'D':
      return (
        <g>
          <ellipse cx={0} cy={-36} rx={17} ry={13.5} fill="#7F1D1D" stroke="#450A0A" strokeWidth={2.5} />
          <path d="M -12 -45 Q 0 -43 12 -45 L 10 -41 Q 0 -40 -10 -41 Z" fill="#FFFFFF" />
          <ellipse cx={0} cy={-28} rx={10} ry={5} fill="#F43F5E" />
        </g>
      );
    case 'E':
      return (
        <ellipse cx={0} cy={-37} rx={11.5} ry={10.5} fill="#7F1D1D" stroke="#450A0A" strokeWidth={2.5} />
      );
    case 'F':
      return (
        <g>
          <path d="M -15 -40 Q 0 -37 15 -40" fill="none" stroke="#5C1916" strokeWidth={3.5} strokeLinecap="round" />
          <rect x={-11} y={-41} width={22} height={5} rx={2} fill="#FFFFFF" stroke="#5C1916" strokeWidth={1.5} />
        </g>
      );
    case 'G':
      return (
        <g>
          <ellipse cx={0} cy={-38} rx={15} ry={8} fill="#7F1D1D" stroke="#450A0A" strokeWidth={2.5} />
          <path d="M -8 -36 Q 0 -43 8 -36" fill="none" stroke="#FB7185" strokeWidth={4} strokeLinecap="round" />
        </g>
      );
    case 'H':
      return (
        <ellipse cx={0} cy={-37} rx={7.5} ry={8} fill="#7F1D1D" stroke="#450A0A" strokeWidth={2.5} />
      );
    case 'X':
    default:
      if (emotion === 'happy' || emotion === 'explaining') {
        return <path d="M -18 -42 Q 0 -24 18 -42" fill="none" stroke="#7F1D1D" strokeWidth={4.5} strokeLinecap="round" />;
      }
      if (emotion === 'surprised') {
        return <circle cx={0} cy={-38} r={9} fill="#7F1D1D" />;
      }
      return <path d="M -14 -38 Q 0 -42 14 -36" fill="none" stroke="#7F1D1D" strokeWidth={4} strokeLinecap="round" />;
  }
};

export const HumanCharacterRig: React.FC<{
  actor: CharacterActor;
  isAudioActive: boolean;
  activeViseme?: MouthShape;
  scale?: number;
}> = ({ actor, isAudioActive, activeViseme = 'X', scale = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;

  const outfit: OutfitStyle = actor.outfit || 'veshti';
  const hairstyle: HairStyle = actor.hairstyle || (actor.role === 'elder' ? 'elder_bald' : 'side_part');
  const skin = actor.skinColor || (actor.role === 'elder' ? '#D69E72' : '#E0A97B');
  const primary = actor.primaryColor || actor.shirtColor || '#DC2626';
  const secondary = actor.secondaryColor || '#FACC15';
  const hair = actor.hairColor || (actor.role === 'elder' ? '#CBD5E1' : '#1E1B18');
  const sleeveColor = outfit === 'student_uniform' ? '#F8FAFC' : primary;

  const poseKey = (actor.pose as string) || 'idle';
  const poseSpring = spring({ frame, fps, config: { damping: 16, stiffness: 150, mass: 0.9 } });
  const target = POSE_ANGLES[poseKey] || POSE_ANGLES.idle;

  const isActivelyTalking = actor.isSpeaking && (activeViseme !== 'X' || isAudioActive);
  const isWalking = poseKey === 'walking';
  const walkSwing = isWalking ? Math.sin(sec * 8) * 18 : 0;
  const speakingGesture = isActivelyTalking ? Math.sin(sec * 9) * 10 : 0;
  const idleSway = Math.sin(sec * 2.2) * 3;

  const lShoulder = interpolate(poseSpring, [0, 1], [10, target.lShoulder]) + idleSway + walkSwing;
  const lElbow = interpolate(poseSpring, [0, 1], [-12, target.lElbow]) - speakingGesture * 0.4;
  const rShoulder = interpolate(poseSpring, [0, 1], [-10, target.rShoulder]) - idleSway - walkSwing;
  const rElbow = interpolate(poseSpring, [0, 1], [12, target.rElbow]) + speakingGesture;
  const headTilt =
    interpolate(poseSpring, [0, 1], [0, target.headTilt]) +
    (isActivelyTalking ? Math.sin(sec * 7.5) * 2.8 : Math.sin(sec * 1.6) * 1.2);

  const breatheY = isWalking ? Math.abs(Math.sin(sec * 8)) * -8 : Math.sin(sec * 2.8) * 3.2;
  const blinkCycle = frame % 190;
  const isBlinking = blinkCycle >= 182 && blinkCycle <= 188;
  const eyeRy = isBlinking ? 1.2 : actor.emotion === 'surprised' ? 11 : 8.5;

  const resolvedViseme: MouthShape =
    !actor.isSpeaking
      ? 'X'
      : activeViseme !== 'X'
      ? activeViseme
      : isAudioActive
      ? (['B', 'C', 'D', 'E', 'C'][Math.floor(frame / 4) % 5] as MouthShape)
      : 'X';

  const browOffset = {
    neutral: { lRot: 0, rRot: 0, y: -104 },
    happy: { lRot: -6, rRot: 6, y: -107 },
    surprised: { lRot: -10, rRot: 10, y: -112 },
    thinking: { lRot: 8, rRot: -12, y: -106 },
    confused: { lRot: 14, rRot: -14, y: -104 },
    explaining: { lRot: -5, rRot: 5, y: -106 },
  }[actor.emotion] || { lRot: 0, rRot: 0, y: -104 };

  const flipTransform = actor.facing === 'left' ? 'translate(340, 0) scale(-1, 1)' : undefined;

  return (
    <svg viewBox="0 0 340 530" width={340 * scale} height={530 * scale} style={{ overflow: 'visible' }}>
      <g transform={flipTransform}>
        <ellipse cx={170} cy={516} rx={78} ry={13} fill="rgba(0,0,0,0.35)" />
        <rect x={132} y={494} width={28} height={22} rx={8} fill="#78350F" />
        <rect x={180} y={494} width={28} height={22} rx={8} fill="#78350F" />

        <g transform={`translate(0, ${breatheY.toFixed(2)})`}>
          <g transform={`translate(112, 252) rotate(${lShoulder.toFixed(2)})`}>
            <rect x={-14} y={0} width={28} height={88} rx={14} fill={sleeveColor} />
            <g transform={`translate(0, 80) rotate(${lElbow.toFixed(2)})`}>
              <rect x={-12} y={0} width={24} height={78} rx={12} fill={skin} />
              <circle cx={0} cy={82} r={15} fill={skin} />
            </g>
          </g>

          {renderBodyOutfit(outfit, primary, secondary)}
          <rect x={156} y={206} width={28} height={36} rx={12} fill={skin} />

          <g transform={`translate(170, 214) rotate(${headTilt.toFixed(2)})`}>
            <circle cx={-64} cy={-76} r={14} fill={skin} />
            <circle cx={64} cy={-76} r={14} fill={skin} />
            <ellipse cx={0} cy={-78} rx={62} ry={72} fill={skin} />
            {renderHair(hairstyle, hair)}

            <ellipse cx={-23} cy={-82} rx={8.5} ry={eyeRy} fill="#0F172A" />
            <ellipse cx={23} cy={-82} rx={8.5} ry={eyeRy} fill="#0F172A" />
            {!isBlinking && (
              <>
                <circle cx={-20} cy={-85} r={2.8} fill="#FFFFFF" />
                <circle cx={26} cy={-85} r={2.8} fill="#FFFFFF" />
              </>
            )}

            {actor.hasGlasses && (
              <g stroke="#1E293B" strokeWidth={3.5} fill="rgba(255,255,255,0.12)">
                <rect x={-41} y={-96} width={36} height={26} rx={7} />
                <rect x={5} y={-96} width={36} height={26} rx={7} />
                <line x1={-5} y1={-83} x2={5} y2={-83} />
              </g>
            )}

            <g transform={`translate(-23, ${browOffset.y}) rotate(${browOffset.lRot})`}>
              <rect x={-15} y={-3.5} width={30} height={7} rx={3.5} fill={hair} />
            </g>
            <g transform={`translate(23, ${browOffset.y}) rotate(${browOffset.rRot})`}>
              <rect x={-15} y={-3.5} width={30} height={7} rx={3.5} fill={hair} />
            </g>

            <path d="M 0 -74 L -5 -58 L 5 -58" fill="none" stroke="rgba(120, 65, 30, 0.45)" strokeWidth={3.2} strokeLinecap="round" />

            {renderVisemeMouth(resolvedViseme, actor.emotion)}
          </g>

          <g transform={`translate(228, 252) rotate(${rShoulder.toFixed(2)})`}>
            <rect x={-14} y={0} width={28} height={88} rx={14} fill={sleeveColor} />
            <g transform={`translate(0, 80) rotate(${rElbow.toFixed(2)})`}>
              <rect x={-12} y={0} width={24} height={78} rx={12} fill={skin} />
              <circle cx={0} cy={82} r={15} fill={skin} />
              <g transform="translate(0, 82)">
                <HeldPropItem prop={actor.heldProp} />
              </g>
            </g>
          </g>
        </g>
      </g>
    </svg>
  );
};
