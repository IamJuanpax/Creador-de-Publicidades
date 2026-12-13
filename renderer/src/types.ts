export type AdAngle = {
  angle_type: string;
  hook: string;
  subheadline: string;
  cta: string;
  background_prompt?: string;
  camera_spec?: string;
  theme_id?: string;
  audience_segment?: string;
  lighting_direction?: string;
  color_grade?: string;
  motion_style?: string;
};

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
  brandTone: 'athletic_impact',
  dominantColors: ['#090D16', '#F97316', '#F8FAFC'],
  angles: [
    {
      angle_type: 'Performance/Solucion',
      hook: 'Domina cada jugada',
      subheadline: 'Diseno de alto rendimiento listo para exigirte al maximo',
      cta: 'Elegi el tuyo hoy',
      theme_id: 'athletic_impact',
      audience_segment: 'Atletas y Alto Rendimiento',
      lighting_direction: 'hard_rim_left',
      color_grade: 'high_contrast_cinematic',
      motion_style: 'speed_ramp',
    },
    {
      angle_type: 'Oferta/Urgencia',
      hook: 'Edicion limitada hoy',
      subheadline: 'Stock reducido con envio prioritario y garantia oficial',
      cta: 'Aprovecha ahora',
      theme_id: 'flash_promo',
      audience_segment: 'Cazadores de Oferta',
      lighting_direction: 'studio_top_spot',
      color_grade: 'high_contrast_cinematic',
      motion_style: 'fast_cut',
    },
    {
      angle_type: 'Editorial/Lifestyle',
      hook: 'Eleva tu estilo diario',
      subheadline: 'Presencia arquitectonica y materiales nobles en cada detalle',
      cta: 'Descubri la coleccion',
      theme_id: 'luxury_editorial',
      audience_segment: 'Diseno y Estetica',
      lighting_direction: 'golden_hour_right',
      color_grade: 'warm_editorial',
      motion_style: 'editorial_glide',
    },
  ],
  cutoutPath: '',
  backgroundPaths: [],
  logoPath: '',
  audioTrack: '',
  iaClipPath: '',
};
