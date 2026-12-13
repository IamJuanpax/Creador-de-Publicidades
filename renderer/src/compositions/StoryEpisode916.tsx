import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import { StoryEpisodeProps, StorySceneProps } from '../types';

const { fontFamily: headingFont } = loadMontserrat();
const { fontFamily: bodyFont } = loadInter();

function getColorGradeFilter(grade: string): string {
  switch (grade) {
    case 'vibrant_3d':
      return 'contrast(1.10) saturate(1.22)';
    case 'noir_contrast':
      return 'contrast(1.18) saturate(0.86)';
    case 'analog_horror':
      return 'contrast(1.16) saturate(0.74) brightness(0.92)';
    case 'neon_scifi':
      return 'contrast(1.14) saturate(1.22)';
    case 'warm_drama':
      return 'contrast(1.06) saturate(1.08) sepia(0.1)';
    case 'dark_thriller':
    default:
      return 'contrast(1.12) saturate(0.98)';
  }
}

const PARTICLES = [
  { x: 14, y: 22, size: 7, speed: 0.9, phase: 0.2 },
  { x: 78, y: 18, size: 5, speed: 1.2, phase: 1.4 },
  { x: 32, y: 48, size: 8, speed: 0.7, phase: 2.1 },
  { x: 85, y: 55, size: 6, speed: 1.1, phase: 3.3 },
  { x: 22, y: 74, size: 5, speed: 1.3, phase: 4.0 },
  { x: 64, y: 68, size: 7, speed: 0.8, phase: 5.1 },
];

const FloatingParticles: React.FC<{ accentColor: string }> = ({ accentColor }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'hidden' }}>
      {PARTICLES.map((p, idx) => {
        const yOffset = Math.sin(frame * 0.04 * p.speed + p.phase) * 35;
        const xOffset = Math.cos(frame * 0.03 * p.speed + p.phase) * 22;
        const opacity = 0.22 + 0.18 * Math.sin(frame * 0.08 + p.phase);
        return (
          <div
            key={idx}
            style={{
              position: 'absolute',
              left: `${p.x}%`,
              top: `${p.y}%`,
              width: p.size,
              height: p.size,
              borderRadius: '50%',
              backgroundColor: idx % 2 === 0 ? accentColor : '#FFFFFF',
              opacity,
              filter: 'blur(1px)',
              transform: `translate(${xOffset}px, ${yOffset}px)`,
            }}
          />
        );
      })}
    </div>
  );
};

const SceneView: React.FC<{
  scene: StorySceneProps;
  colorGrade: string;
  accentColor: string;
}> = ({ scene, colorGrade, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(30, scene.durationInFrames);

  const isNarrator = scene.sceneType === 'narrator_cam';
  const envArr = scene.speechEnvelope || [];
  const speechEnergy =
    envArr.length > 0
      ? envArr[Math.min(frame, envArr.length - 1)] || 0
      : isNarrator
        ? 0.5 + 0.35 * Math.abs(Math.sin(frame * 0.7))
        : 0;

  // Movimiento base progresivo + handheld continuo (nunca estatico)
  const progress = interpolate(frame, [0, dur], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.18, 0.88, 0.32, 1),
  });

  let baseScale = 1.08;
  let panX = 0;
  let panY = 0;
  switch (scene.cameraMotion) {
    case 'zoom_out':
      baseScale = interpolate(progress, [0, 1], [1.18, 1.05]);
      break;
    case 'pan_left':
      baseScale = 1.13;
      panX = interpolate(progress, [0, 1], [36, -36]);
      break;
    case 'pan_right':
      baseScale = 1.13;
      panX = interpolate(progress, [0, 1], [-36, 36]);
      break;
    case 'dramatic_push':
      baseScale = interpolate(progress, [0, 1], [1.04, 1.22]);
      panY = interpolate(progress, [0, 1], [14, -18]);
      break;
    case 'zoom_in':
    default:
      baseScale = interpolate(progress, [0, 1], [1.05, 1.17]);
      break;
  }

  // Movimiento organico constante 30fps (respiracion + camara en mano)
  const handheldX = Math.sin(frame * 0.13) * 8 + Math.cos(frame * 0.07) * 5;
  const handheldY = Math.cos(frame * 0.11) * 7 + Math.sin(frame * 0.17) * 4;
  const microRotate = Math.sin(frame * 0.08) * 0.9;

  // Rebote expresivo sincronizado a la voz cuando el personaje habla a camara
  const voiceBounceY = isNarrator ? -speechEnergy * 10 : 0;
  const voiceSquashY = isNarrator ? 1 + speechEnergy * 0.026 : 1;
  const voiceSquashX = isNarrator ? 1 - speechEnergy * 0.012 : 1;

  // Transiciones de entrada dinamicas (whip pan / flash / fade)
  const whipX =
    scene.transition === 'whip' && frame < 7
      ? interpolate(frame, [0, 7], [220, 0], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) })
      : 0;
  const fadeOpacity =
    scene.transition === 'fade'
      ? interpolate(frame, [0, 8], [0, 1], { extrapolateRight: 'clamp' })
      : 1;
  const flashOpacity =
    scene.transition === 'flash' && frame < 7
      ? interpolate(frame, [0, 7], [0.55, 0], { extrapolateRight: 'clamp' })
      : 0;

  // Subtitulo activo sincronizado por palabra/bloque
  const sec = frame / fps;
  const activeChunk = (scene.subtitles || []).find((c) => sec >= c.startSec && sec <= c.endSec);
  const subPop = activeChunk
    ? spring({
        frame: Math.max(0, Math.round((sec - activeChunk.startSec) * fps)),
        fps,
        config: { damping: 12, stiffness: 210 },
      })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#070A12', opacity: fadeOpacity }}>
      {scene.audioPath ? <Audio src={staticFile(scene.audioPath)} volume={1.0} /> : null}

      {/* Capa visual con movimiento continuo 30fps + rebote de voz */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          overflow: 'hidden',
          filter: getColorGradeFilter(colorGrade),
        }}
      >
        {scene.visualPath ? (
          <Img
            src={staticFile(scene.visualPath)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `translate(${panX + handheldX + whipX}px, ${panY + handheldY + voiceBounceY}px) scale(${
                baseScale * voiceSquashX
              }, ${baseScale * voiceSquashY}) rotate(${microRotate}deg)`,
            }}
          />
        ) : (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: `radial-gradient(circle at 50% 35%, ${accentColor}55 0%, #090D16 78%)`,
              transform: `scale(${baseScale})`,
            }}
          />
        )}

        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(180deg, rgba(5,7,14,0.42) 0%, rgba(5,7,14,0.04) 34%, rgba(5,7,14,0.16) 58%, rgba(5,7,14,0.86) 100%)',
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

      {/* Particulas atmosfericas continuas */}
      <FloatingParticles accentColor={accentColor} />

      {/* Indicador sutil de narrador hablando (en escenas narrator_cam) */}
      {isNarrator && speechEnergy > 0.15 ? (
        <div
          style={{
            position: 'absolute',
            top: 175,
            right: 112,
            display: 'flex',
            alignItems: 'center',
            gap: 5,
            backgroundColor: 'rgba(7,10,18,0.65)',
            border: `1.5px solid ${accentColor}88`,
            borderRadius: 999,
            padding: '8px 14px',
          }}
        >
          {[0.6, 1.0, 0.75].map((mult, idx) => (
            <div
              key={idx}
              style={{
                width: 5,
                height: Math.max(8, Math.round(10 + speechEnergy * 18 * mult)),
                borderRadius: 99,
                backgroundColor: accentColor,
              }}
            />
          ))}
        </div>
      ) : null}

      {/* Subtitulos dinamicos palabra/bloque en zona segura de TikTok */}
      {activeChunk ? (
        <div
          style={{
            position: 'absolute',
            left: 80,
            right: 112,
            bottom: 350,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            transform: `scale(${interpolate(subPop, [0, 1], [0.84, 1.04])})`,
          }}
        >
          <div
            style={{
              backgroundColor: 'rgba(7, 10, 18, 0.78)',
              border: `2.5px solid ${accentColor}`,
              borderRadius: 24,
              padding: '16px 32px',
              textAlign: 'center',
              boxShadow: '0 14px 38px rgba(0,0,0,0.65)',
            }}
          >
            <span
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 56,
                fontWeight: 900,
                lineHeight: 1.12,
                letterSpacing: '-0.02em',
                textTransform: 'uppercase',
                textShadow: '0 4px 14px rgba(0,0,0,0.9)',
              }}
            >
              {activeChunk.text}
            </span>
          </div>
        </div>
      ) : null}

      {flashOpacity > 0 ? (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundColor: '#FFFFFF',
            opacity: flashOpacity,
            pointerEvents: 'none',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

export const StoryEpisode916: React.FC<StoryEpisodeProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const accent = props.accentColor || '#F97316';
  let cursorFrame = 0;

  const sceneEntries = (props.scenes || []).map((sc) => {
    const start = cursorFrame;
    const dur = Math.max(30, sc.durationInFrames || 90);
    cursorFrame += dur;
    return { scene: sc, start, dur };
  });

  const outroStart = cursorFrame;
  const outroDuration = Math.max(45, (props.totalFrames || cursorFrame + 60) - cursorFrame);
  const lastVisual = props.scenes?.[props.scenes.length - 1]?.visualPath || '';

  const introBadgeOpacity = interpolate(frame, [0, 8, 65, 80], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const outroSpring = spring({
    frame: Math.max(0, frame - outroStart),
    fps,
    config: { damping: 14, stiffness: 130 },
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#070A12' }}>
      {props.bgMusicTrack ? <Audio src={staticFile(props.bgMusicTrack)} volume={0.14} loop /> : null}

      {sceneEntries.map(({ scene, start, dur }) => (
        <Sequence key={scene.sceneOrder} from={start} durationInFrames={dur}>
          <SceneView scene={scene} colorGrade={props.colorGrade} accentColor={accent} />
        </Sequence>
      ))}

      {introBadgeOpacity > 0 ? (
        <div
          style={{
            position: 'absolute',
            top: 175,
            left: 80,
            right: 112,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            opacity: introBadgeOpacity,
            pointerEvents: 'none',
          }}
        >
          <div
            style={{
              backgroundColor: accent,
              color: '#090D16',
              fontFamily: headingFont,
              fontSize: 22,
              fontWeight: 900,
              letterSpacing: 3,
              padding: '8px 24px',
              borderRadius: 999,
              textTransform: 'uppercase',
            }}
          >
            PARTE {props.episodeNumber}
          </div>
          <div
            style={{
              marginTop: 10,
              color: '#F8FAFC',
              fontFamily: headingFont,
              fontSize: 32,
              fontWeight: 800,
              textAlign: 'center',
              textShadow: '0 4px 18px rgba(0,0,0,0.85)',
            }}
          >
            {props.seriesTitle}
          </div>
        </div>
      ) : null}

      <Sequence from={outroStart} durationInFrames={outroDuration}>
        <AbsoluteFill style={{ backgroundColor: '#070A12' }}>
          {lastVisual ? (
            <Img
              src={staticFile(lastVisual)}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: 'blur(12px) brightness(0.32)',
                transform: 'scale(1.08)',
              }}
            />
          ) : null}
          <AbsoluteFill
            style={{
              paddingTop: 220,
              paddingBottom: 340,
              paddingLeft: 84,
              paddingRight: 110,
              justifyContent: 'center',
              alignItems: 'center',
              textAlign: 'center',
              transform: `scale(${interpolate(outroSpring, [0, 1], [0.92, 1])})`,
              opacity: outroSpring,
            }}
          >
            <div
              style={{
                backgroundColor: accent,
                color: '#090D16',
                fontFamily: headingFont,
                fontSize: 24,
                fontWeight: 900,
                letterSpacing: 3,
                padding: '10px 28px',
                borderRadius: 999,
                marginBottom: 24,
                textTransform: 'uppercase',
              }}
            >
              CONTINUARA...
            </div>
            <h2
              style={{
                margin: 0,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 52,
                fontWeight: 900,
                lineHeight: 1.15,
                textShadow: '0 8px 26px rgba(0,0,0,0.8)',
              }}
            >
              ¿Quieres ver la Parte {props.episodeNumber + 1}?
            </h2>
            <p
              style={{
                marginTop: 22,
                color: '#CBD5E1',
                fontFamily: bodyFont,
                fontSize: 30,
                fontWeight: 500,
                lineHeight: 1.35,
              }}
            >
              Comenta &ldquo;PARTE {props.episodeNumber + 1}&rdquo; y sigue la historia.
            </p>
          </AbsoluteFill>
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
