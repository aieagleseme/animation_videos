import '@fontsource/noto-sans-tamil/600.css';
import '@fontsource/noto-sans-tamil/700.css';
import React, { useEffect, useState } from 'react';
import { continueRender, delayRender, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { WordTiming } from '../types/scene';

export const useTamilFontReady = () => {
  const [handle] = useState(() => delayRender('Waiting for Noto Sans Tamil'));
  useEffect(() => {
    document.fonts.ready.then(() => continueRender(handle));
  }, [handle]);
};

export const TamilKineticCaption: React.FC<{
  words: WordTiming[];
  maxWordsPerLine?: number;
}> = ({ words, maxWordsPerLine = 4 }) => {
  useTamilFontReady();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  const chunks: WordTiming[][] = [];
  for (let i = 0; i < words.length; i += maxWordsPerLine) {
    chunks.push(words.slice(i, i + maxWordsPerLine));
  }

  const activeChunk =
    chunks.find(
      (chunk) => currentMs >= chunk[0].startMs - 80 && currentMs <= chunk[chunk.length - 1].endMs + 200
    ) ?? null;

  if (!activeChunk) return null;

  return (
    <div
      style={{
        position: 'absolute',
        left: 64,
        right: 170,
        bottom: 430,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignItems: 'center',
        gap: '12px 16px',
        padding: '20px 26px',
        borderRadius: 26,
        backgroundColor: 'rgba(9, 14, 26, 0.86)',
        border: '1.5px solid rgba(255, 255, 255, 0.16)',
        boxShadow: '0 20px 50px rgba(0, 0, 0, 0.55)',
      }}
    >
      {activeChunk.map((item, idx) => {
        const isActive = currentMs >= item.startMs - 30 && currentMs <= item.endMs + 60;
        const isPast = currentMs > item.endMs + 60;
        const wordStartFrame = Math.floor((item.startMs / 1000) * fps);
        const pop = spring({
          frame: frame - wordStartFrame,
          fps,
          config: { damping: 14, stiffness: 260, mass: 0.6 },
        });
        const scale = isActive ? 1 + pop * 0.08 : 1;

        return (
          <span
            key={`${item.startMs}-${idx}`}
            style={{
              fontFamily: '"Noto Sans Tamil", sans-serif',
              fontSize: 48,
              fontWeight: 700,
              lineHeight: 1.5,
              paddingTop: '0.18em',
              paddingBottom: '0.18em',
              paddingInline: '0.26em',
              borderRadius: 14,
              color: isActive ? '#090E1A' : isPast ? '#F1F5F9' : '#94A3B8',
              backgroundColor: isActive ? '#FACC15' : 'transparent',
              transform: `scale(${scale.toFixed(3)})`,
              display: 'inline-block',
              whiteSpace: 'nowrap',
            }}
          >
            {item.word}
          </span>
        );
      })}
    </div>
  );
};
