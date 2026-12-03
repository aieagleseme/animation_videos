export type VideoGenre = 'science' | 'story' | 'fact' | 'history';

export interface WordTiming {
  word: string;
  startMs: number;
  endMs: number;
}

export interface CameraKeyframe {
  frame: number;
  zoom: number;
  x: number;
  y: number;
}

export interface SvgPathLayer {
  id: string;
  d: string;
  stroke: string;
  strokeWidth?: number;
  fill?: string;
  startFrameOffset: number;
  durationFrames?: number;
  glowColor?: string;
  flowParticles?: {
    count: number;
    color: string;
    speedCyclesPerSec?: number;
  };
}

export interface CalloutBadge {
  labelTa: string;
  x: number;
  y: number;
  delayFrames: number;
  accentColor?: string;
}

export interface ScienceSceneData {
  kind: 'science';
  headerTa: string;
  subHeaderTa?: string;
  svgViewBox: string;
  basePaths: SvgPathLayer[];
  cutawayPaths?: SvgPathLayer[];
  cutawayStartOffset?: number;
  callouts: CalloutBadge[];
}

export interface StorySceneData {
  kind: 'story';
  eraOrChapterTa: string;
  headlineTa: string;
  subTextTa?: string;
  skyColors: [string, string];
  midgroundSvgD: string;
  foregroundSvgD: string;
  focalIconName: string;
  accentColor: string;
  particleMode: 'embers' | 'stars' | 'rain' | 'dust';
}

export interface FactMetricItem {
  labelTa: string;
  value: number;
  suffixTa: string;
  maxBarValue: number;
  color: string;
}

export interface FactSceneData {
  kind: 'fact';
  badgeTa: string;
  questionOrHookTa: string;
  metrics: FactMetricItem[];
  highlightNoteTa?: string;
}

export interface TimelineMilestone {
  markerTa: string;
  titleTa: string;
  detailTa: string;
  accentColor?: string;
}

export interface TimelineSceneData {
  kind: 'timeline';
  badgeTa: string;
  headerTa: string;
  milestones: TimelineMilestone[];
}

export type ScenePayload =
  | ScienceSceneData
  | StorySceneData
  | FactSceneData
  | TimelineSceneData;

export interface AnimatedScene {
  id: string;
  startFrame: number;
  durationInFrames: number;
  cameraKeyframes?: CameraKeyframe[];
  payload: ScenePayload;
}

export interface EpisodeManifest {
  id: string;
  genre: VideoGenre;
  titleTa: string;
  youtubeTitle: string;
  youtubeDescription: string;
  youtubeTags: string[];
  fps: 60;
  width: 1080;
  height: 1920;
  audioFile: string;
  words: WordTiming[];
  scenes: AnimatedScene[];
}
