export type VideoGenre = 'science' | 'story' | 'fact' | 'history';

export interface WordTiming {
  word: string;
  startMs: number;
  endMs: number;
}

export type MouthShape = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H' | 'X';

export interface MouthCue {
  start: number;
  end: number;
  value: MouthShape;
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

export type CharacterEmotion = 'neutral' | 'thinking' | 'surprised' | 'happy' | 'confused' | 'explaining';
export type CharacterPose = 'idle' | 'explaining' | 'thinking_chin' | 'pointing' | 'hands_up' | 'namaste' | 'walking';
export type OutfitStyle = 'casual' | 'veshti' | 'saree' | 'blazer' | 'student_uniform';
export type HairStyle = 'short_modern' | 'side_part' | 'bun_flowers' | 'braid' | 'elder_bald' | 'turban';
export type HeldProp = 'none' | 'magnifying_glass' | 'locked_chest' | 'clock' | 'book' | 'torch' | 'scroll';
export type DialogueSetting = 'room' | 'office' | 'outdoor' | 'classroom' | 'village' | 'palace';

export interface CastProfile {
  id: string;
  nameTa: string;
  role: 'hero' | 'friend' | 'elder' | 'mentor';
  outfit: OutfitStyle;
  hairstyle: HairStyle;
  skinColor: string;
  primaryColor: string;
  secondaryColor?: string;
  hairColor: string;
  hasGlasses?: boolean;
}

export interface CharacterActor {
  id: string;
  nameTa?: string;
  role?: 'hero' | 'friend' | 'elder' | 'mentor';
  outfit?: OutfitStyle;
  hairstyle?: HairStyle;
  skinColor?: string;
  shirtColor?: string;
  primaryColor?: string;
  secondaryColor?: string;
  hairColor?: string;
  hasGlasses?: boolean;
  facing: 'left' | 'right';
  emotion: CharacterEmotion;
  pose: CharacterPose;
  heldProp?: HeldProp;
  isSpeaking: boolean;
}

export interface DialogueSceneData {
  kind: 'dialogue';
  setting: DialogueSetting;
  shotType?: 'wide' | 'medium' | 'closeup';
  backgroundImage?: string;
  weather?: 'clear' | 'rain' | 'storm' | 'night' | 'golden';
  chapterBadgeTa: string;
  bubbleTextTa: string;
  speakerNameTa?: string;
  propBadgeTa?: string;
  actors: CharacterActor[];
}

export type ScenePayload =
  | ScienceSceneData
  | StorySceneData
  | FactSceneData
  | TimelineSceneData
  | DialogueSceneData;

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
  cast?: Record<string, CastProfile>;
  words: WordTiming[];
  mouthCues?: MouthCue[];
  scenes: AnimatedScene[];
}
