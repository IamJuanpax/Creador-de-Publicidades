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
      return 'contrast(1.12) saturate(0.96)';
  }
}

const SceneView: React.FC<{
  scene: StorySceneProps;
  colorGrade: string;
  accentColor: string;
}> = ({ scene, colorGrade, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(30, scene.durationInFrames);

  const progress = interpolate(frame, [0, dur], [0, 1], {
    extrapolateRight: 'clamp',
    easing:
      scene.cameraMotion === 'dramatic_push'
        ? Easing.bezier(0.16, 0.9, 0.3, 1)
        : Easing.bezier(0.25, 0.1, 0.25, 1),
  });

  let scale = 1.06;
  let tx = 0;
  let ty = 0;
  switch (scene.cameraMotion) {
    case 'zoom_out':
      scale = interpolate(progress, [0, 1], [1.14, 1.02]);
      break;
    case 'pan_left':
      scale = 1.1;
      tx = interpolate(progress, [0, 1], [28, -28]);
      break;
    case 'pan_right':
      scale = 1.1;
      tx = interpolate(progress, [0, 1], [-28, 28]);
      break;
    case 'dramatic_push':
      scale = interpolate(progress, [0, 1], [1.0, 1.18]);
      ty = interpolate(progress, [0, 1], [10, -14]);
      break;
    case 'zoom_in':
    default:
      scale = interpolate(progress, [0, 1], [1.02, 1.13]);
      break;
  }

  // Transicion de entrada
  const fadeOpacity =
    scene.transition === 'fade'
      ? interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' })
      : 1;
  const flashOpacity =
    scene.transition === 'flash' && frame < 8
      ? interpolate(frame, [0, 8], [0.5, 0], { extrapolateRight: 'clamp' })
      : 0;

  // Subtitulo activo sincronizado por segundo real
  const sec = frame / fps;
  const activeChunk = (scene.subtitles || []).find((c) => sec >= c.startSec && sec <= c.endSec);
  const subPop = activeChunk
    ? spring({
        frame: Math.max(0, Math.round((sec - activeChunk.startSec) * fps)),
        fps,
        config: { damping: 14, stiffness: 180 },
      })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#070A12', opacity: fadeOpacity }}>
      {scene.audioPath ? <Audio src={staticFile(scene.audioPath)} volume={1.0} /> : null}

      {/* Visual principal con movimiento de camara y color grading */}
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
              transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
            }}
          />
        ) : (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: `radial-gradient(circle at 50% 35%, ${accentColor}44 0%, #090D16 78%)`,
              transform: `scale(${scale})`,
            }}
          />
        )}

        {/* Vineta cinematografica y degradado inferior para legibilidad de subtitulos */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(180deg, rgba(5,7,14,0.45) 0%, rgba(5,7,14,0.05) 35%, rgba(5,7,14,0.18) 58%, rgba(5,7,14,0.88) 100%)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            boxShadow: 'inset 0 0 160px rgba(0,0,0,0.62)',
          }}
        />
      </div>

      {/* Subtitulos dinamicos en zona segura de TikTok (evita UI derecha e inferior) */}
      {activeChunk ? (
        <div
          style={{
            position: 'absolute',
            left: 84,
            right: 112,
            bottom: 360,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            transform: `scale(${interpolate(subPop, [0, 1], [0.9, 1.0])})`,
          }}
        >
          <div
            style={{
              backgroundColor: 'rgba(7, 10, 18, 0.72)',
              border: `2px solid ${accentColor}99`,
              borderRadius: 22,
              padding: '18px 30px',
              textAlign: 'center',
              boxShadow: '0 14px 36px rgba(0,0,0,0.6)',
            }}
          >
            <span
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 52,
                fontWeight: 900,
                lineHeight: 1.15,
                letterSpacing: '-0.01em',
                textTransform: 'uppercase',
                textShadow: '0 4px 14px rgba(0,0,0,0.9)',
              }}
            >
              {activeChunk.text}
            </span>
          </div>
        </div>
      ) : null}

      {/* Flash transition overlay */}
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

  const accent = props.accentColor || '#F59E0B';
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

  const introBadgeOpacity = interpolate(frame, [0, 10, 75, 90], [0, 1, 1, 0], {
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
      {/* Musica de fondo suave sin pisar la narracion */}
      {props.bgMusicTrack ? <Audio src={staticFile(props.bgMusicTrack)} volume={0.14} loop /> : null}

      {/* Escenas secuenciales sincronizadas */}
      {sceneEntries.map(({ scene, start, dur }) => (
        <Sequence key={scene.sceneOrder} from={start} durationInFrames={dur}>
          <SceneView scene={scene} colorGrade={props.colorGrade} accentColor={accent} />
        </Sequence>
      ))}

      {/* Encabezado sutil de Serie / Parte en zona segura superior (primeros 3s) */}
      {introBadgeOpacity > 0 ? (
        <div
          style={{
            position: 'absolute',
            top: 175,
            left: 80,
            right: 110,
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

      {/* Cierre / Cliffhanger Outro */}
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
