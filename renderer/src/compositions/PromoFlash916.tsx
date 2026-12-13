import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AdJobProps } from '../types';
import {
  EditorialKicker,
  KenBurnsBackground,
  KineticHeadline,
  ProductHero,
  SafeAudio,
  SceneFlashTransition,
  bodyFont,
  headingFont,
} from '../components/AdSceneShared';

export const PromoFlash916: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#090D16';
  const accent = props.dominantColors?.[1] || '#F97316';
  const angle1 = props.angles?.[0];
  const angle2 = props.angles?.[1] || angle1;
  const angle3 = props.angles?.[2] || angle2;

  const badgeSpring = spring({ frame: Math.max(0, frame - 90), fps, config: { damping: 11, stiffness: 150 } });
  const ctaSpring = spring({ frame: Math.max(0, frame - 208), fps, config: { damping: 12, stiffness: 145 } });
  const ctaPulse = 1 + Math.sin(Math.max(0, frame - 220) / 5) * 0.025;

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-2.8s): Hook Explosivo + Speed Ramp */}
      <Sequence from={0} durationInFrames={85}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle1?.motion_style || 'speed_ramp'}
          colorGrade={angle1?.color_grade || 'high_contrast_cinematic'}
          panDirection="right"
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 280,
            paddingLeft: 80,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <EditorialKicker
              text={angle1?.angle_type?.split('/')[0] || 'PERFORMANCE'}
              accentColor={accent}
            />
            <KineticHeadline text={angle1?.hook || props.productName} fontSize={70} />
          </div>

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle={angle1?.motion_style || 'speed_ramp'}
            maxWidth={700}
            maxHeight={760}
          />
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>

      {/* Escena 2 (2.8-6.8s): Cambio de escenario + Beneficio + Badge de Precio */}
      <Sequence from={85} durationInFrames={120}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle2?.motion_style || 'fast_cut'}
          colorGrade={angle1?.color_grade || 'high_contrast_cinematic'}
          panDirection="left"
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 280,
            paddingLeft: 80,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <KineticHeadline text={angle2?.hook || props.productName} fontSize={56} />
            <p
              style={{
                marginTop: 18,
                color: '#E2E8F0',
                fontFamily: bodyFont,
                fontSize: 31,
                fontWeight: 500,
                lineHeight: 1.3,
                textShadow: '0 4px 16px rgba(0,0,0,0.6)',
              }}
            >
              {angle2?.subheadline || ''}
            </p>
          </div>

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle={angle2?.motion_style || 'fast_cut'}
            maxWidth={660}
            maxHeight={660}
          />

          {props.priceTag ? (
            <div
              style={{
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 54,
                fontWeight: 900,
                letterSpacing: '-0.02em',
                padding: '18px 50px',
                borderRadius: 999,
                boxShadow: '0 16px 38px rgba(0,0,0,0.5)',
                transform: `scale(${interpolate(badgeSpring, [0, 1], [0.68, 1])})`,
              }}
            >
              {props.priceTag}
            </div>
          ) : (
            <div />
          )}
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>

      {/* Escena 3 (6.8-10s): Cierre con Logo + CTA de Alto Impacto */}
      <Sequence from={205} durationInFrames={95}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[2] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle3?.motion_style || 'speed_ramp'}
          colorGrade={angle1?.color_grade || 'high_contrast_cinematic'}
          panDirection="up"
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 290,
            paddingLeft: 80,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 88, maxWidth: 260, objectFit: 'contain' }} />
          ) : (
            <div
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 34,
                fontWeight: 900,
                letterSpacing: 3,
              }}
            >
              {props.productName.toUpperCase()}
            </div>
          )}

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle="speed_ramp"
            maxWidth={630}
            maxHeight={640}
          />

          <div
            style={{
              backgroundColor: '#FFFFFF',
              color: '#090D16',
              fontFamily: headingFont,
              fontSize: 36,
              fontWeight: 900,
              letterSpacing: 1,
              textTransform: 'uppercase',
              padding: '24px 52px',
              borderRadius: 999,
              textAlign: 'center',
              boxShadow: '0 18px 42px rgba(0,0,0,0.5)',
              transform: `scale(${interpolate(ctaSpring, [0, 1], [0.82, 1]) * ctaPulse})`,
            }}
          >
            {angle2?.cta || 'Pedilo hoy'}
          </div>
        </AbsoluteFill>
        <SceneFlashTransition accentColor="#FFFFFF" />
      </Sequence>
    </AbsoluteFill>
  );
};
