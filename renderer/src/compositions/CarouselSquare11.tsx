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

export const CarouselSquare11: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#090D16';
  const accent = props.dominantColors?.[1] || '#F97316';
  const angle1 = props.angles?.[0];
  const angle2 = props.angles?.[1] || angle1;
  const grade = angle1?.color_grade || 'high_contrast_cinematic';

  const ctaSpring = spring({ frame: Math.max(0, frame - 208), fps, config: { damping: 12, stiffness: 140 } });

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-2.8s): Hook Feed 1:1 con Kinetic Pan */}
      <Sequence from={0} durationInFrames={85}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle1?.motion_style || 'kinetic_pan'}
          colorGrade={grade}
          panDirection="right"
        />
        <AbsoluteFill
          style={{
            padding: 64,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <EditorialKicker text={angle1?.angle_type?.split('/')[0] || 'DESTACADO'} accentColor={accent} />
            <KineticHeadline text={angle1?.hook || props.productName} fontSize={58} />
          </div>

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle={angle1?.motion_style || 'speed_ramp'}
            maxWidth={540}
            maxHeight={540}
          />

          <div
            style={{
              color: '#E2E8F0',
              fontFamily: bodyFont,
              fontSize: 27,
              fontWeight: 500,
              textAlign: 'center',
              textShadow: '0 4px 12px rgba(0,0,0,0.6)',
            }}
          >
            {angle1?.subheadline || ''}
          </div>
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>

      {/* Escena 2 (2.8-6.8s): Oferta / Beneficio + Speed Ramp */}
      <Sequence from={85} durationInFrames={120}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle2?.motion_style || 'speed_ramp'}
          colorGrade={grade}
          panDirection="left"
        />
        <AbsoluteFill
          style={{
            padding: 64,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <KineticHeadline text={angle2?.hook || props.productName} fontSize={50} />
            <p
              style={{
                marginTop: 12,
                color: '#E2E8F0',
                fontFamily: bodyFont,
                fontSize: 26,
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
            maxWidth={500}
            maxHeight={500}
          />

          {props.priceTag ? (
            <div
              style={{
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 44,
                fontWeight: 900,
                padding: '14px 42px',
                borderRadius: 999,
                boxShadow: '0 14px 30px rgba(0,0,0,0.45)',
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

      {/* Escena 3 (6.8-10s): Cierre con Logo + CTA */}
      <Sequence from={205} durationInFrames={95}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[2] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle="editorial_glide"
          colorGrade={grade}
          panDirection="up"
        />
        <AbsoluteFill
          style={{
            padding: 64,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 72, maxWidth: 220, objectFit: 'contain' }} />
          ) : (
            <div
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 30,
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
            maxWidth={500}
            maxHeight={500}
          />

          <div
            style={{
              backgroundColor: '#FFFFFF',
              color: '#090D16',
              fontFamily: headingFont,
              fontSize: 32,
              fontWeight: 900,
              textTransform: 'uppercase',
              letterSpacing: 1,
              padding: '20px 48px',
              borderRadius: 999,
              boxShadow: '0 16px 36px rgba(0,0,0,0.45)',
              transform: `scale(${interpolate(ctaSpring, [0, 1], [0.85, 1.0])})`,
            }}
          >
            {angle2?.cta || 'Compra ahora'}
          </div>
        </AbsoluteFill>
        <SceneFlashTransition accentColor="#FFFFFF" />
      </Sequence>
    </AbsoluteFill>
  );
};
