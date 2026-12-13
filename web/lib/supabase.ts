import { createClient, SupabaseClient } from '@supabase/supabase-js';

export interface RenderJob {
  id: string;
  created_at: string;
  client_name: string;
  product_name: string;
  price_tag: string | null;
  target_audience: string | null;
  brand_tone: string;
  raw_image_url: string;
  logo_url: string | null;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  ai_strategy_json: {
    product_category?: string;
    dominant_colors?: string[];
    angles?: Array<{
      angle_type: string;
      hook: string;
      subheadline: string;
      cta: string;
      theme_id?: string;
      audience_segment?: string;
      color_grade?: string;
    }>;
  } | null;
  output_zip_url: string | null;
  error_log: string | null;
}

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || '';

export function getSupabaseClient(): SupabaseClient | null {
  if (!supabaseUrl || !supabaseAnonKey || supabaseUrl.includes('tu-proyecto')) {
    return null;
  }
  return createClient(supabaseUrl, supabaseAnonKey);
}
