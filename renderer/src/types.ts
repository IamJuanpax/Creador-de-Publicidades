export type SubtitleChunk = {
  text: string;
  startSec: number;
  endSec: number;
};

export type StorySceneProps = {
  sceneOrder: number;
  sceneType?: 'narrator_cam' | 'story_action' | string;
  characterEmotion?: string;
  visualPath: string;
  audioPath: string;
  durationInFrames: number;
  cameraMotion: string; // zoom_in | zoom_out | pan_left | pan_right | dramatic_push
  transition: string;   // cut | flash | whip | fade
  subtitles: SubtitleChunk[];
  speechEnvelope?: number[];
};

export type StoryEpisodeProps = {
  seriesTitle: string;
  episodeNumber: number;
  episodeTitle: string;
  colorGrade: string;
  accentColor: string;
  bgMusicTrack: string;
  nextEpisodeHook: string;
  totalFrames: number;
  scenes: StorySceneProps[];
};

export const DEFAULT_STORY_PROPS: StoryEpisodeProps = {
  seriesTitle: 'Las Aventuras de Manzana Fit',
  episodeNumber: 1,
  episodeTitle: 'Parte 1: El Dia que Entre al Gym',
  colorGrade: 'vibrant_3d',
  accentColor: '#F97316',
  bgMusicTrack: '',
  nextEpisodeHook: 'Alguien le propone un desafio imposible...',
  totalFrames: 240,
  scenes: [
    {
      sceneOrder: 1,
      sceneType: 'narrator_cam',
      characterEmotion: 'sorprendido',
      visualPath: '',
      audioPath: '',
      durationInFrames: 90,
      cameraMotion: 'dramatic_push',
      transition: 'cut',
      subtitles: [
        { text: 'No vas a creer', startSec: 0, endSec: 1.2 },
        { text: 'lo que me paso hoy.', startSec: 1.2, endSec: 2.8 },
      ],
      speechEnvelope: [],
    },
    {
      sceneOrder: 2,
      sceneType: 'story_action',
      characterEmotion: 'emocionado',
      visualPath: '',
      audioPath: '',
      durationInFrames: 90,
      cameraMotion: 'pan_right',
      transition: 'whip',
      subtitles: [
        { text: 'Entre al gimnasio', startSec: 0, endSec: 1.4 },
        { text: 'y todo cambio.', startSec: 1.4, endSec: 2.8 },
      ],
      speechEnvelope: [],
    },
  ],
};
