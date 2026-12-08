import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AdJobProps } from '../types';
import { KenBurnsBackground, ProductHero, SafeAudio, bodyFont, headingFont } from '../components/AdSceneShared';

export const LifestyleShowcase916: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#1E293B';
  const accent = props.dominantColors?.[1] || '#6366F1';
  const angle = props.angles?.[2] || props.angles?.[0];
  const angleBenefit = props.angles?.[0] || angle;

  const cardSpring = spring({ frame: Math.max(0, frame - 90), fps, config: { damping: 16, stiffness: 100 } });
  const ctaSpring = spring({ frame: Math.max(0, frame - 210), fps, config: { damping: 14, stiffness: 110 } });

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-3s): Showcase limpio + Hook Aspiracional */}
      <Sequence from={0} durationInFrames={95}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[2] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.0}
          zoomTo={1.09}
        />
        <AbsoluteFill
          style={{
            paddingTop: 190,
            paddingBottom: 280,
            paddingLeft: 84,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <div
              style={{
                color: '#CBD5E1',
                fontFamily: bodyFont,
                fontSize: 26,
                fontWeight: 600,
                letterSpacing: 3,
                textTransform: 'uppercase',
                marginBottom: 14,
              }}
            >
              {props.productName}
            </div>
            <h1
              style={{
                margin: 0,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 64,
                fontWeight: 800,
                lineHeight: 1.1,
                textShadow: '0 8px 26px rgba(0,0,0,0.45)',
              }}
            >
              {angle?.hook || 'Diseno que inspira'}
            </h1>
          </div>

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={720} maxHeight={780} />
        </AbsoluteFill>
      </Sequence>

      {/* Escena 2 (3-7s): Tarjeta Glassmorphism con beneficio */}
      <Sequence from={95} durationInFrames={115}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.04}
          zoomTo={1.12}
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
          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={680} maxHeight={700} />

          <div
            style={{
              width: '100%',
              backgroundColor: 'rgba(15, 23, 42, 0.72)',
              backdropFilter: 'blur(16px)',
              border: '1px solid rgba(255,255,255,0.22)',
              borderRadius: 32,
              padding: '34px 38px',
              textAlign: 'center',
              transform: `translateY(${interpolate(cardSpring, [0, 1], [50, 0])}px)`,
              opacity: cardSpring,
            }}
          >
            <div
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 40,
                fontWeight: 800,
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
      </Sequence>

      {/* Escena 3 (7-10s): Cierre elegante con precio y CTA */}
      <Sequence from={210} durationInFrames={90}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.06}
          zoomTo={1.0}
        />
        <AbsoluteFill
          style={{
            paddingTop: 190,
            paddingBottom: 290,
            paddingLeft: 84,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 84, maxWidth: 250, objectFit: 'contain' }} />
          ) : (
            <div style={{ height: 40 }} />
          )}

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={620} maxHeight={620} />

          <div style={{ textAlign: 'center', opacity: ctaSpring }}>
            {props.priceTag ? (
              <div
                style={{
                  color: '#FFFFFF',
                  fontFamily: headingFont,
                  fontSize: 44,
                  fontWeight: 800,
                  marginBottom: 18,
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
                fontSize: 36,
                fontWeight: 800,
                padding: '22px 48px',
                borderRadius: 999,
                boxShadow: '0 16px 38px rgba(0,0,0,0.45)',
              }}
            >
              {angle?.cta || 'Descubri la coleccion'}
            </div>
          </div>
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
