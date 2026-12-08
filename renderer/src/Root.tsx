import React from 'react';
import { Composition } from 'remotion';
import { PromoFlash916 } from './compositions/PromoFlash916';
import { LifestyleShowcase916 } from './compositions/LifestyleShowcase916';
import { CarouselSquare11 } from './compositions/CarouselSquare11';
import { DEFAULT_JOB_PROPS } from './types';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PromoFlash916"
        component={PromoFlash916}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={DEFAULT_JOB_PROPS}
      />
      <Composition
        id="LifestyleShowcase916"
        component={LifestyleShowcase916}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={DEFAULT_JOB_PROPS}
      />
      <Composition
        id="CarouselSquare11"
        component={CarouselSquare11}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1080}
        defaultProps={DEFAULT_JOB_PROPS}
      />
    </>
  );
};
