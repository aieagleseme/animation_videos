import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { HeldProp } from '../types/scene';

export const HeldPropItem: React.FC<{ prop?: HeldProp }> = ({ prop = 'none' }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;

  if (!prop || prop === 'none') return null;

  if (prop === 'magnifying_glass') {
    return (
      <g transform="translate(8, -10) rotate(-32)">
        <rect x={-4} y={14} width={8} height={36} rx={4} fill="#78350F" />
        <circle cx={0} cy={-6} r={22} fill="rgba(186, 230, 253, 0.42)" stroke="#FACC15" strokeWidth={5} />
        <path d="M -9 -14 A 12 12 0 0 1 5 -18" fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" />
      </g>
    );
  }

  if (prop === 'locked_chest') {
    return (
      <g transform="translate(-26, -24)">
        <rect x={0} y={8} width={58} height={38} rx={6} fill="#92400E" stroke="#451A03" strokeWidth={2.5} />
        <path d="M 0 16 L 58 16" stroke="#FACC15" strokeWidth={4} />
        <rect x={22} y={11} width={14} height={16} rx={3} fill="#FACC15" />
        <circle cx={29} cy={18} r={2.5} fill="#451A03" />
      </g>
    );
  }

  if (prop === 'clock') {
    const minuteAngle = (sec * 45) % 360;
    return (
      <g transform="translate(4, -18)">
        <circle cx={0} cy={0} r={24} fill="#F8FAFC" stroke="#DC2626" strokeWidth={5} />
        <line x1={0} y1={0} x2={0} y2={-13} stroke="#0F172A" strokeWidth={3} strokeLinecap="round" />
        <g transform={`rotate(${minuteAngle.toFixed(1)})`}>
          <line x1={0} y1={0} x2={12} y2={0} stroke="#DC2626" strokeWidth={2.5} strokeLinecap="round" />
        </g>
        <circle cx={0} cy={0} r={3} fill="#0F172A" />
      </g>
    );
  }

  if (prop === 'book') {
    return (
      <g transform="translate(-20, -18) rotate(-10)">
        <rect x={0} y={0} width={44} height={34} rx={4} fill="#1D4ED8" stroke="#1E3A8A" strokeWidth={2} />
        <rect x={4} y={3} width={36} height={28} rx={2} fill="#FEF3C7" />
        <line x1={22} y1={3} x2={22} y2={31} stroke="#D97706" strokeWidth={2} />
      </g>
    );
  }

  if (prop === 'torch') {
    const flicker = 1 + Math.sin(sec * 18) * 0.14;
    return (
      <g transform="translate(4, -22) rotate(-18)">
        <rect x={-4} y={0} width={8} height={44} rx={3} fill="#78350F" />
        <g transform={`translate(0, -6) scale(${flicker.toFixed(2)})`}>
          <path d="M 0 -24 C 12 -10 10 4 0 8 C -10 4 -12 -10 0 -24 Z" fill="#F97316" />
          <path d="M 0 -15 C 6 -6 5 2 0 5 C -5 2 -6 -6 0 -15 Z" fill="#FACC15" />
        </g>
      </g>
    );
  }

  return (
    <g transform="translate(-18, -14) rotate(-15)">
      <rect x={0} y={0} width={42} height={24} rx={4} fill="#FDE68A" stroke="#B45309" strokeWidth={2} />
      <circle cx={0} cy={12} r={5} fill="#D97706" />
      <circle cx={42} cy={12} r={5} fill="#D97706" />
    </g>
  );
};
