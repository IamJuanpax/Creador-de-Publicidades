export interface AdAngle {
  angle_type: string;
  hook: string;
  subheadline: string;
  cta: string;
  background_prompt?: string;
}

export type AdJobProps = {
  productName: string;
  priceTag: string;
  brandTone: string;
  dominantColors: string[];
  angles: AdAngle[];
  cutoutPath: string;
  backgroundPaths: string[];
  logoPath: string;
  audioTrack: string;
  iaClipPath?: string;
};

export const DEFAULT_JOB_PROPS: AdJobProps = {
  productName: 'Producto Estrella',
  priceTag: '$29.990',
  brandTone: 'moderno',
  dominantColors: ['#0F172A', '#6366F1', '#F8FAFC'],
  angles: [
    {
      angle_type: 'Dolor/Solucion',
      hook: 'Eleva tu rutina hoy',
      subheadline: 'Diseno premium pensado para durar y destacar',
      cta: 'Pedilo hoy con envio gratis',
    },
    {
      angle_type: 'Oferta/Urgencia',
      hook: 'Solo por tiempo limitado',
      subheadline: 'Stock reducido con garantia oficial incluida',
      cta: 'Aprovecha la oferta ahora',
    },
    {
      angle_type: 'Aspiracional/Lifestyle',
      hook: 'Tu nuevo favorito',
      subheadline: 'Calidad superior en cada detalle',
      cta: 'Descubri mas',
    },
  ],
  cutoutPath: '',
  backgroundPaths: [],
  logoPath: '',
  audioTrack: '',
  iaClipPath: '',
};
