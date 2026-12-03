import React from 'react';
import { Composition } from 'remotion';
import { demoScienceShort } from './episodes/demoScienceShort';
import { UniversalShort } from './scenes/UniversalShort';
import { EpisodeManifest } from './types/scene';

export const RemotionRoot: React.FC = () => {
  const totalFrames = demoScienceShort.scenes.reduce((max, s) => Math.max(max, s.startFrame + s.durationInFrames), 600);
  return (
    <Composition
      id="TamilAnimatedShort"
      component={UniversalShort}
      durationInFrames={totalFrames}
      fps={60}
      width={1080}
      height={1920}
      defaultProps={{ manifest: demoScienceShort } satisfies { manifest: EpisodeManifest }}
      calculateMetadata={({ props }) => ({
        durationInFrames: props.manifest.scenes.reduce((max, s) => Math.max(max, s.startFrame + s.durationInFrames), 600),
        fps: 60,
        width: 1080,
        height: 1920,
      })}
    />
  );
};
