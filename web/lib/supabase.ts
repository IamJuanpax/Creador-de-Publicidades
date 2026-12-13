import { createClient, SupabaseClient } from '@supabase/supabase-js';

export interface StoryBible {
  world_rules?: string;
  visual_aesthetic?: string;
  characters?: Array<{
    name: string;
    role: string;
    visual_traits: string;
    current_state?: string;
  }>;
  locations?: Array<{
    name: string;
    visual_description: string;
  }>;
}

export interface SceneRecord {
  id: string;
  episode_id: string;
  scene_order: number;
  narration_text: string;
  visual_prompt: string;
  camera_motion: string;
  transition: string;
  estimated_duration_sec: number;
  actual_duration_sec: number | null;
  reuse_scene_key: string | null;
}

export type EpisodeStatus =
  | 'pending_script'
  | 'scripting'
  | 'awaiting_review'
  | 'pending_render'
  | 'voicing'
  | 'visuals'
  | 'editing'
  | 'completed'
  | 'failed';

export interface EpisodeRecord {
  id: string;
  created_at: string;
  series_id: string;
  episode_number: number;
  previous_episode_id: string | null;
  title: string | null;
  premise_override: string | null;
  summary: string | null;
  next_episode_hook: string | null;
  continuity_updates: Record<string, string> | null;
  script_json: {
    tiktok_title?: string;
    tiktok_caption?: string;
    tiktok_hashtags?: string[];
  } | null;
  status: EpisodeStatus;
  auto_render: boolean;
  voice_id: string | null;
  output_video_url: string | null;
  output_pack_url: string | null;
  error_log: string | null;
  scenes?: SceneRecord[];
}

export interface SeriesRecord {
  id: string;
  created_at: string;
  title: string;
  genre: string;
  visual_style: string;
  premise: string;
  continuity_rules: string | null;
  story_bible: StoryBible | null;
  episodes?: EpisodeRecord[];
}

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || '';

export function getSupabaseClient(): SupabaseClient | null {
  if (!supabaseUrl || !supabaseAnonKey || supabaseUrl.includes('tu-proyecto')) {
    return null;
  }
  return createClient(supabaseUrl, supabaseAnonKey);
}
