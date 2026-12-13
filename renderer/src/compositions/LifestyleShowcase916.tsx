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

export const LifestyleShowcase916: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#1C1917';
  const accent = props.dominantColors?.[1] || '#D97706';
  const angle = props.angles?.[2] || props.angles?.[0];
  const angleBenefit = props.angles?.[0] || angle;
  const grade = angle?.color_grade || 'warm_editorial';

  const cardSpring = spring({ frame: Math.max(0, frame - 92), fps, config: { damping: 16, stiffness: 105 } });
  const ctaSpring = spring({ frame: Math.max(0, frame - 210), fps, config: { damping: 14, stiffness: 115 } });

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-3s): Showcase Editorial + Titular Kicker */}
      <Sequence from={0} durationInFrames={90}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[2] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle={angle?.motion_style || 'editorial_glide'}
          colorGrade={grade}
          panDirection="up"
        />
        <AbsoluteFill
          style={{
            paddingTop: 185,
            paddingBottom: 280,
            paddingLeft: 80,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <EditorialKicker text={props.productName} accentColor={accent} />
            <KineticHeadline text={angle?.hook || 'Diseno que inspira'} fontSize={64} uppercase={false} />
          </div>

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle={angle?.motion_style || 'editorial_glide'}
            maxWidth={720}
            maxHeight={770}
          />
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>

      {/* Escena 2 (3-7s): Glassmorphism Benefit Card + Paneo Cinematografico */}
      <Sequence from={90} durationInFrames={118}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle="kinetic_pan"
          colorGrade={grade}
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
          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle="editorial_glide"
            maxWidth={680}
            maxHeight={680}
          />

          <div
            style={{
              width: '100%',
              backgroundColor: 'rgba(9, 13, 22, 0.78)',
              backdropFilter: 'blur(18px)',
              border: '1px solid rgba(255,255,255,0.24)',
              borderRadius: 32,
              padding: '34px 38px',
              textAlign: 'center',
              boxShadow: '0 24px 48px rgba(0,0,0,0.45)',
              transform: `translateY(${interpolate(cardSpring, [0, 1], [54, 0])}px)`,
              opacity: cardSpring,
            }}
          >
            <div
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 40,
                fontWeight: 900,
                marginBottom: 12,
              }}
            >
              {angleBenefit?.hook || props.productName}
            </div>
            <div
              style={{
                color: '#E2E8F0',
                fontFamily: bodyFont,
                fontSize: 28,
                lineHeight: 1.35,
              }}
            >
              {angle?.subheadline || ''}
            </div>
          </div>
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>

      {/* Escena 3 (7-10s): Cierre Editorial con Precio y CTA */}
      <Sequence from={208} durationInFrames={92}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          motionStyle="editorial_glide"
          colorGrade={grade}
          panDirection="left"
        />
        <AbsoluteFill
          style={{
            paddingTop: 185,
            paddingBottom: 290,
            paddingLeft: 80,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 84, maxWidth: 250, objectFit: 'contain' }} />
          ) : (
            <div
              style={{
                color: '#CBD5E1',
                fontFamily: headingFont,
                fontSize: 26,
                fontWeight: 700,
                letterSpacing: 3,
                textTransform: 'uppercase',
              }}
            >
              {angle?.audience_segment || props.productName}
            </div>
          )}

          <ProductHero
            cutoutPath={props.cutoutPath}
            productName={props.productName}
            accentColor={accent}
            motionStyle="editorial_glide"
            maxWidth={620}
            maxHeight={620}
          />

          <div style={{ textAlign: 'center', opacity: ctaSpring }}>
            {props.priceTag ? (
              <div
                style={{
                  color: '#FFFFFF',
                  fontFamily: headingFont,
                  fontSize: 46,
                  fontWeight: 900,
                  marginBottom: 18,
                  textShadow: '0 6px 20px rgba(0,0,0,0.55)',
                }}
              >
                {props.priceTag}
              </div>
            ) : null}
            <div
              style={{
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 34,
                fontWeight: 900,
                textTransform: 'uppercase',
                letterSpacing: 1,
                padding: '22px 48px',
                borderRadius: 999,
                boxShadow: '0 16px 38px rgba(0,0,0,0.45)',
              }}
            >
              {angle?.cta || 'Descubri la coleccion'}
            </div>
          </div>
        </AbsoluteFill>
        <SceneFlashTransition accentColor={accent} />
      </Sequence>
    </AbsoluteFill>
  );
};
