import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AdJobProps } from '../types';
import { KenBurnsBackground, ProductHero, SafeAudio, bodyFont, headingFont } from '../components/AdSceneShared';

export const PromoFlash916: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#0F172A';
  const accent = props.dominantColors?.[1] || '#F97316';
  const angle1 = props.angles?.[0];
  const angle2 = props.angles?.[1] || angle1;

  const hookSpring = spring({ frame, fps, config: { damping: 12, stiffness: 140 } });
  const badgeSpring = spring({ frame: Math.max(0, frame - 95), fps, config: { damping: 12, stiffness: 120 } });
  const ctaSpring = spring({ frame: Math.max(0, frame - 210), fps, config: { damping: 14, stiffness: 120 } });

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-3s): Hook + Zoom-in */}
      <Sequence from={0} durationInFrames={95}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.0}
          zoomTo={1.12}
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 280,
            paddingLeft: 84,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div
            style={{
              textAlign: 'center',
              transform: `translateY(${interpolate(hookSpring, [0, 1], [-40, 0])}px)`,
              opacity: hookSpring,
            }}
          >
            <div
              style={{
                display: 'inline-block',
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 24,
                fontWeight: 800,
                letterSpacing: 2,
                padding: '10px 26px',
                borderRadius: 999,
                marginBottom: 24,
                textTransform: 'uppercase',
              }}
            >
              OFERTA FLASH
            </div>
            <h1
              style={{
                margin: 0,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 68,
                fontWeight: 900,
                lineHeight: 1.08,
                textShadow: '0 8px 28px rgba(0,0,0,0.55)',
              }}
            >
              {(angle1?.hook || props.productName).toUpperCase()}
            </h1>
          </div>

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={700} maxHeight={760} />
        </AbsoluteFill>
      </Sequence>

      {/* Escena 2 (3-7s): Cambio de fondo + Beneficio + Badge de Precio */}
      <Sequence from={95} durationInFrames={115}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.05}
          zoomTo={1.15}
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 280,
            paddingLeft: 84,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <h2
              style={{
                margin: 0,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 52,
                fontWeight: 800,
                lineHeight: 1.15,
                textShadow: '0 6px 24px rgba(0,0,0,0.55)',
              }}
            >
              {angle2?.hook || props.productName}
            </h2>
            <p
              style={{
                marginTop: 18,
                color: '#E2E8F0',
                fontFamily: bodyFont,
                fontSize: 32,
                fontWeight: 500,
                lineHeight: 1.3,
              }}
            >
              {angle2?.subheadline || ''}
            </p>
          </div>

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={660} maxHeight={680} />

          {props.priceTag ? (
            <div
              style={{
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 54,
                fontWeight: 900,
                padding: '18px 48px',
                borderRadius: 999,
                boxShadow: '0 14px 34px rgba(0,0,0,0.45)',
                transform: `scale(${interpolate(badgeSpring, [0, 1], [0.7, 1])})`,
              }}
            >
              {props.priceTag}
            </div>
          ) : (
            <div />
          )}
        </AbsoluteFill>
      </Sequence>

      {/* Escena 3 (7-10s): Cierre con Logo + CTA */}
      <Sequence from={210} durationInFrames={90}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[2] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.08}
          zoomTo={1.0}
        />
        <AbsoluteFill
          style={{
            paddingTop: 180,
            paddingBottom: 290,
            paddingLeft: 84,
            paddingRight: 100,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 90, maxWidth: 260, objectFit: 'contain' }} />
          ) : (
            <div
              style={{
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 36,
                fontWeight: 800,
                letterSpacing: 1.5,
              }}
            >
              {props.productName.toUpperCase()}
            </div>
          )}

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={620} maxHeight={640} />

          <div
            style={{
              backgroundColor: '#FFFFFF',
              color: '#0F172A',
              fontFamily: headingFont,
              fontSize: 38,
              fontWeight: 900,
              padding: '24px 52px',
              borderRadius: 999,
              textAlign: 'center',
              boxShadow: '0 16px 40px rgba(0,0,0,0.45)',
              transform: `scale(${interpolate(ctaSpring, [0, 1], [0.85, 1.03])})`,
            }}
          >
            {angle2?.cta || 'Pedilo hoy'}
          </div>
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
