import React from 'react';
import { Audio, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';

export const { fontFamily: headingFont } = loadMontserrat();
export const { fontFamily: bodyFont } = loadInter();

export const SafeAudio: React.FC<{ audioTrack?: string }> = ({ audioTrack }) => {
  if (!audioTrack) return null;
  return <Audio src={staticFile(audioTrack)} volume={0.35} />;
};

export function getColorGradeFilter(colorGrade?: string): string {
  switch (colorGrade) {
    case 'warm_editorial':
      return 'contrast(1.06) saturate(1.08) sepia(0.08)';
    case 'cool_tech':
      return 'contrast(1.1) saturate(0.95) hue-rotate(-6deg)';
    case 'neon_urban':
      return 'contrast(1.14) saturate(1.22)';
    case 'high_contrast_cinematic':
    default:
      return 'contrast(1.14) saturate(1.08)';
  }
}

export const KenBurnsBackground: React.FC<{
  src?: string;
  fallbackColor: string;
  accentColor: string;
  motionStyle?: string;
  colorGrade?: string;
  panDirection?: 'left' | 'right' | 'up' | 'none';
}> = ({
  src,
  fallbackColor,
  accentColor,
  motionStyle = 'speed_ramp',
  colorGrade = 'high_contrast_cinematic',
  panDirection = 'right',
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Speed-ramp no lineal: arranque rapido al corte y desaceleracion cinematografica
  const progress = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateRight: 'clamp',
    easing:
      motionStyle === 'editorial_glide'
        ? Easing.bezier(0.25, 0.1, 0.25, 1)
        : Easing.bezier(0.14, 0.92, 0.28, 1),
  });

  // Micro-punch final antes del corte en estilos dinamicos
  const endPunch =
    motionStyle === 'speed_ramp' || motionStyle === 'fast_cut'
      ? interpolate(frame, [Math.max(0, durationInFrames - 10), durationInFrames], [0, 0.04], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const scale = interpolate(progress, [0, 1], [1.02, 1.13]) + endPunch;

  const panX =
    panDirection === 'left'
      ? interpolate(progress, [0, 1], [16, -16])
      : panDirection === 'right'
        ? interpolate(progress, [0, 1], [-16, 16])
        : 0;
  const panY = panDirection === 'up' ? interpolate(progress, [0, 1], [14, -14]) : 0;

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', filter: getColorGradeFilter(colorGrade) }}>
      {src ? (
        <Img
          src={staticFile(src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `translate(${panX}px, ${panY}px) scale(${scale})`,
          }}
        />
      ) : (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `radial-gradient(circle at 50% 38%, ${accentColor}55 0%, ${fallbackColor} 78%)`,
            transform: `scale(${scale})`,
          }}
        />
      )}

      {/* Scrim editorial + vineta cinematografica */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(6,9,18,0.68) 0%, rgba(6,9,18,0.10) 36%, rgba(6,9,18,0.14) 64%, rgba(6,9,18,0.82) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          boxShadow: 'inset 0 0 150px rgba(0,0,0,0.55)',
        }}
      />
    </div>
  );
};

export const SceneFlashTransition: React.FC<{ accentColor?: string }> = ({ accentColor = '#FFFFFF' }) => {
  const frame = useCurrentFrame();
  if (frame > 9) return null;

  const opacity = interpolate(frame, [0, 9], [0.42, 0], {
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.quad),
  });

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: `radial-gradient(circle at 50% 45%, ${accentColor}99 0%, #090D16 90%)`,
        opacity,
        pointerEvents: 'none',
      }}
    />
  );
};

export const ProductHero: React.FC<{
  cutoutPath?: string;
  productName: string;
  accentColor?: string;
  motionStyle?: string;
  maxWidth?: number;
  maxHeight?: number;
  enterDelay?: number;
}> = ({
  cutoutPath,
  productName,
  accentColor = '#F97316',
  motionStyle = 'speed_ramp',
  maxWidth = 720,
  maxHeight = 760,
  enterDelay = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const springConfig =
    motionStyle === 'editorial_glide'
      ? { damping: 20, stiffness: 85 }
      : { damping: 12, stiffness: 165 };

  const enter = spring({
    frame: Math.max(0, frame - enterDelay),
    fps,
    config: springConfig,
  });

  const floatY = Math.sin(frame / 16) * (motionStyle === 'editorial_glide' ? 5 : 9);
  const scale = interpolate(enter, [0, 1], [motionStyle === 'fast_cut' ? 1.18 : 0.82, 1.0]);
  const tilt =
    motionStyle === 'speed_ramp' || motionStyle === 'kinetic_pan'
      ? interpolate(enter, [0, 1], [-2.5, 0])
      : 0;
  const opacity = interpolate(enter, [0, 1], [0, 1]);

  return (
    <div
      style={{
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `translateY(${floatY}px) scale(${scale}) rotate(${tilt}deg)`,
        opacity,
      }}
    >
      {/* Aura / Rim light sutil detras del producto */}
      <div
        style={{
          position: 'absolute',
          width: maxWidth * 0.72,
          height: maxHeight * 0.55,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${accentColor}44 0%, transparent 72%)`,
          filter: 'blur(32px)',
          zIndex: 0,
        }}
      />

      {!cutoutPath ? (
        <div
          style={{
            position: 'relative',
            zIndex: 1,
            width: 420,
            height: 420,
            borderRadius: 40,
            background: 'rgba(255,255,255,0.10)',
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
          }}
        >
          {productName}
        </div>
      ) : (
        <Img
          src={staticFile(cutoutPath)}
          style={{
            position: 'relative',
            zIndex: 1,
            maxWidth,
            maxHeight,
            objectFit: 'contain',
            filter: 'drop-shadow(0px 30px 40px rgba(0, 0, 0, 0.65))',
          }}
        />
      )}
    </div>
  );
};

export const EditorialKicker: React.FC<{
  text: string;
  accentColor: string;
}> = ({ text, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 150 } });

  return (
    <div
      style={{
        display: 'inline-block',
        backgroundColor: accentColor,
        color: '#FFFFFF',
        fontFamily: headingFont,
        fontSize: 22,
        fontWeight: 800,
        letterSpacing: 3,
        padding: '10px 26px',
        borderRadius: 999,
        marginBottom: 20,
        textTransform: 'uppercase',
        boxShadow: '0 8px 24px rgba(0,0,0,0.35)',
        transform: `scale(${interpolate(pop, [0, 1], [0.85, 1])})`,
        opacity: pop,
      }}
    >
      {text}
    </div>
  );
};

export const KineticHeadline: React.FC<{
  text: string;
  fontSize?: number;
  uppercase?: boolean;
}> = ({ text, fontSize = 66, uppercase = true }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = (uppercase ? text.toUpperCase() : text).split(/\s+/).filter(Boolean);

  return (
    <h1
      style={{
        margin: 0,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        gap: '8px 16px',
        color: '#FFFFFF',
        fontFamily: headingFont,
        fontSize,
        fontWeight: 900,
        letterSpacing: '-0.02em',
        lineHeight: 1.04,
        textShadow: '0 10px 30px rgba(0,0,0,0.6)',
      }}
    >
      {words.map((word, idx) => {
        const s = spring({
          frame: Math.max(0, frame - idx * 3),
          fps,
          config: { damping: 14, stiffness: 170 },
        });
        return (
          <span
            key={`${word}-${idx}`}
            style={{
              display: 'inline-block',
              transform: `translateY(${interpolate(s, [0, 1], [34, 0])}px)`,
              opacity: s,
            }}
          >
            {word}
          </span>
        );
      })}
    </h1>
  );
};
