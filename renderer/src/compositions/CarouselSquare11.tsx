import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AdJobProps } from '../types';
import { KenBurnsBackground, ProductHero, SafeAudio, bodyFont, headingFont } from '../components/AdSceneShared';

export const CarouselSquare11: React.FC<AdJobProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primaryBg = props.dominantColors?.[0] || '#0F172A';
  const accent = props.dominantColors?.[1] || '#6366F1';
  const angle1 = props.angles?.[0];
  const angle2 = props.angles?.[1] || angle1;

  const ctaSpring = spring({ frame: Math.max(0, frame - 210), fps, config: { damping: 14, stiffness: 120 } });

  return (
    <AbsoluteFill style={{ backgroundColor: primaryBg }}>
      <SafeAudio audioTrack={props.audioTrack} />

      {/* Escena 1 (0-3s): Hook Feed 1:1 */}
      <Sequence from={0} durationInFrames={95}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[1] || props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.0}
          zoomTo={1.1}
        />
        <AbsoluteFill
          style={{
            padding: 68,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <h1
            style={{
              margin: 0,
              color: '#FFFFFF',
              fontFamily: headingFont,
              fontSize: 58,
              fontWeight: 900,
              textAlign: 'center',
              lineHeight: 1.08,
              textShadow: '0 6px 22px rgba(0,0,0,0.5)',
            }}
          >
            {(angle1?.hook || props.productName).toUpperCase()}
          </h1>

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={560} maxHeight={560} />

          <div
            style={{
              color: '#E2E8F0',
              fontFamily: bodyFont,
              fontSize: 28,
              fontWeight: 500,
              textAlign: 'center',
            }}
          >
            {angle1?.subheadline || ''}
          </div>
        </AbsoluteFill>
      </Sequence>

      {/* Escena 2 (3-7s): Oferta / Beneficio */}
      <Sequence from={95} durationInFrames={115}>
        <KenBurnsBackground
          src={props.backgroundPaths?.[0]}
          fallbackColor={primaryBg}
          accentColor={accent}
          zoomFrom={1.03}
          zoomTo={1.12}
        />
        <AbsoluteFill
          style={{
            padding: 68,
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
                fontSize: 48,
                fontWeight: 800,
              }}
            >
              {angle2?.hook || props.productName}
            </h2>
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

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={520} maxHeight={520} />

          {props.priceTag ? (
            <div
              style={{
                backgroundColor: accent,
                color: '#FFFFFF',
                fontFamily: headingFont,
                fontSize: 44,
                fontWeight: 900,
                padding: '14px 40px',
                borderRadius: 999,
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
          zoomFrom={1.06}
          zoomTo={1.0}
        />
        <AbsoluteFill
          style={{
            padding: 68,
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {props.logoPath ? (
            <Img src={staticFile(props.logoPath)} style={{ maxHeight: 72, maxWidth: 220, objectFit: 'contain' }} />
          ) : (
            <div style={{ color: '#FFFFFF', fontFamily: headingFont, fontSize: 32, fontWeight: 800 }}>
              {props.productName.toUpperCase()}
            </div>
          )}

          <ProductHero cutoutPath={props.cutoutPath} productName={props.productName} maxWidth={500} maxHeight={500} />

          <div
            style={{
              backgroundColor: '#FFFFFF',
              color: '#0F172A',
              fontFamily: headingFont,
              fontSize: 34,
              fontWeight: 900,
              padding: '20px 46px',
              borderRadius: 999,
              transform: `scale(${interpolate(ctaSpring, [0, 1], [0.85, 1.0])})`,
            }}
          >
            {angle2?.cta || 'Compra ahora'}
          </div>
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
