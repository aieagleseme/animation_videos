import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { CameraRig } from '../engine/CameraRig';
import { EpisodeManifest } from '../types/scene';
import { TamilKineticCaption } from '../typography/TamilKineticCaption';
import { CharacterDialogueStage } from './CharacterDialogueStage';
import { FactMetricStage } from './FactMetricStage';
import { ScienceCutawayStage } from './ScienceCutawayStage';
import { StoryParallaxStage } from './StoryParallaxStage';
import { TimelineHistoryStage } from './TimelineHistoryStage';

export const UniversalShort: React.FC<{ manifest: EpisodeManifest }> = ({ manifest }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progressPct = Math.min(100, Math.max(0, (frame / Math.max(1, durationInFrames - 1)) * 100));

  return (
    <AbsoluteFill style={{ backgroundColor: '#050811' }}>
      {manifest.audioFile ? <Audio src={staticFile(manifest.audioFile)} /> : null}
      {manifest.scenes.map((scene) => (
        <Sequence key={scene.id} from={scene.startFrame} durationInFrames={scene.durationInFrames}>
          <CameraRig keyframes={scene.cameraKeyframes}>
            {scene.payload.kind === 'science' && <ScienceCutawayStage data={scene.payload} />}
            {scene.payload.kind === 'story' && <StoryParallaxStage data={scene.payload} />}
            {scene.payload.kind === 'fact' && <FactMetricStage data={scene.payload} />}
            {scene.payload.kind === 'timeline' && <TimelineHistoryStage data={scene.payload} />}
            {scene.payload.kind === 'dialogue' && (
              <CharacterDialogueStage
                data={scene.payload}
                globalFrame={frame}
                words={manifest.words}
                mouthCues={manifest.mouthCues}
                cast={manifest.cast}
              />
            )}
          </CameraRig>
        </Sequence>
      ))}
      <div style={{ position: 'absolute', top: 175, left: 64, right: 170, height: 8, borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.16)', overflow: 'hidden' }}>
        <div style={{ width: `${progressPct.toFixed(2)}%`, height: '100%', backgroundColor: '#FACC15', borderRadius: 999 }} />
      </div>
      <TamilKineticCaption words={manifest.words} maxWordsPerLine={4} />
    </AbsoluteFill>
  );
};
