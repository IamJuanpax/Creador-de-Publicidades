import { NextRequest, NextResponse } from 'next/server';
import { getSupabaseClient } from '@/lib/supabase';

export async function POST(req: NextRequest) {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json({ error: 'Supabase no configurado' }, { status: 503 });
  }

  try {
    const body = await req.json();
    const { series_id, previous_episode_id, episode_number, premise_override, voice_id, auto_render } = body;

    if (!series_id || !episode_number) {
      return NextResponse.json({ error: 'series_id y episode_number son obligatorios' }, { status: 400 });
    }

    const { data, error } = await supabase
      .from('episodes')
      .insert({
        series_id,
        previous_episode_id: previous_episode_id || null,
        episode_number: Number(episode_number),
        title: `Parte ${episode_number}`,
        premise_override: premise_override ? String(premise_override).trim() : null,
        status: 'pending_script',
        auto_render: auto_render !== false,
        voice_id: voice_id || 'es-AR-TomasNeural',
      })
      .select()
      .single();

    if (error) {
      return NextResponse.json({ error: error.message }, { status: 500 });
    }

    return NextResponse.json({ episode: data }, { status: 201 });
  } catch (err) {
    return NextResponse.json({ error: err instanceof Error ? err.message : 'JSON invalido' }, { status: 400 });
  }
}
