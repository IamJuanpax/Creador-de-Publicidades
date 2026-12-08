import React from 'react';
import { Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';

export const { fontFamily: headingFont } = loadMontserrat();
export const { fontFamily: bodyFont } = loadInter();

export const SafeAudio: React.FC<{ audioTrack?: string }> = ({ audioTrack }) => {
  if (!audioTrack) return null;
  return <Audio src={staticFile(audioTrack)} volume={0.32} />;
};

export const KenBurnsBackground: React.FC<{
  src?: string;
  fallbackColor: string;
  accentColor: string;
  zoomFrom?: number;
  zoomTo?: number;
}> = ({ src, fallbackColor, accentColor, zoomFrom = 1.0, zoomTo = 1.12 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const scale = interpolate(frame, [0, durationInFrames], [zoomFrom, zoomTo], {
    extrapolateRight: 'clamp',
  });

  if (!src) {
    return (
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 50% 38%, ${accentColor}55 0%, ${fallbackColor} 75%)`,
        }}
      />
    );
  }

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${scale})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(8,12,24,0.58) 0%, rgba(8,12,24,0.08) 38%, rgba(8,12,24,0.12) 65%, rgba(8,12,24,0.72) 100%)',
        }}
      />
    </div>
  );
};

export const ProductHero: React.FC<{
  cutoutPath?: string;
  productName: string;
  maxWidth?: number;
  maxHeight?: number;
  enterDelay?: number;
}> = ({ cutoutPath, productName, maxWidth = 720, maxHeight = 760, enterDelay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({
    frame: Math.max(0, frame - enterDelay),
    fps,
    config: { damping: 14, stiffness: 110 },
  });

  const floatY = Math.sin(frame / 18) * 8;
  const scale = interpolate(enter, [0, 1], [0.84, 1.0]);
  const opacity = interpolate(enter, [0, 1], [0, 1]);

  if (!cutoutPath) {
    return (
      <div
        style={{
          width: 420,
          height: 420,
          borderRadius: 40,
          background: 'rgba(255,255,255,0.12)',
          border: '2px solid rgba(255,255,255,0.28)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#FFFFFF',
          fontFamily: headingFont,
          fontSize: 36,
          fontWeight: 800,
          textAlign: 'center',
          padding: 24,
          transform: `translateY(${floatY}px) scale(${scale})`,
          opacity,
        }}
      >
        {productName}
      </div>
    );
  }

  return (
    <Img
      src={staticFile(cutoutPath)}
      style={{
        maxWidth,
        maxHeight,
        objectFit: 'contain',
        filter: 'drop-shadow(0px 28px 36px rgba(0, 0, 0, 0.55))',
        transform: `translateY(${floatY}px) scale(${scale})`,
        opacity,
      }}
    />
  );
};
