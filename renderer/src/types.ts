export type SubtitleChunk = {
  text: string;
  startSec: number;
  endSec: number;
};

export type StorySceneProps = {
  sceneOrder: number;
  visualPath: string;
  audioPath: string;
  durationInFrames: number;
  cameraMotion: string; // zoom_in | zoom_out | pan_left | pan_right | dramatic_push
  transition: string;   // cut | flash | fade
  subtitles: SubtitleChunk[];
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
  seriesTitle: 'La Senal del Subsuelo',
  episodeNumber: 1,
  episodeTitle: 'Parte 1: La Puerta Siete',
  colorGrade: 'dark_thriller',
  accentColor: '#F59E0B',
  bgMusicTrack: '',
  nextEpisodeHook: 'Alguien abrio la puerta desde afuera...',
  totalFrames: 240,
  scenes: [
    {
      sceneOrder: 1,
      visualPath: '',
      audioPath: '',
      durationInFrames: 90,
      cameraMotion: 'dramatic_push',
      transition: 'cut',
      subtitles: [
        { text: 'A las tres de la manana,', startSec: 0, endSec: 1.5 },
        { text: 'la radio apagada lo llamo.', startSec: 1.5, endSec: 3.0 },
      ],
    },
    {
      sceneOrder: 2,
      visualPath: '',
      audioPath: '',
      durationInFrames: 90,
      cameraMotion: 'pan_right',
      transition: 'flash',
      subtitles: [
        { text: 'La senal venia del subsuelo', startSec: 0, endSec: 1.5 },
        { text: 'clausurado hace veinte anos.', startSec: 1.5, endSec: 3.0 },
      ],
    },
  ],
};
