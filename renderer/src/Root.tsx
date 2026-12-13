import React from 'react';
import { Composition } from 'remotion';
import { StoryEpisode916 } from './compositions/StoryEpisode916';
import { DEFAULT_STORY_PROPS, StoryEpisodeProps } from './types';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="StoryEpisode916"
        component={StoryEpisode916}
        durationInFrames={DEFAULT_STORY_PROPS.totalFrames}
        calculateMetadata={({ props }: { props: StoryEpisodeProps }) => ({
          durationInFrames: Math.max(90, Math.round(props.totalFrames || DEFAULT_STORY_PROPS.totalFrames)),
        })}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={DEFAULT_STORY_PROPS}
      />
    </>
  );
};
