import { NextRequest, NextResponse } from 'next/server';
import { getSupabaseClient } from '@/lib/supabase';

export async function GET() {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json({ series: [], configured: false }, { status: 200 });
  }

  const { data: seriesData, error: sErr } = await supabase
    .from('series')
    .select('*')
    .order('created_at', { ascending: false })
    .limit(20);

  if (sErr) {
    return NextResponse.json({ error: sErr.message }, { status: 500 });
  }

  const { data: episodesData } = await supabase
    .from('episodes')
    .select('*')
    .order('episode_number', { ascending: true });

  const { data: scenesData } = await supabase
    .from('scenes')
    .select('*')
    .order('scene_order', { ascending: true });

  const scenesByEp = new Map<string, typeof scenesData>();
  for (const sc of scenesData ?? []) {
    const arr = scenesByEp.get(sc.episode_id) ?? [];
    arr.push(sc);
    scenesByEp.set(sc.episode_id, arr);
  }

  const epsBySeries = new Map<string, Array<Record<string, unknown>>>();
  for (const ep of episodesData ?? []) {
    const arr = epsBySeries.get(ep.series_id) ?? [];
    arr.push({ ...ep, scenes: scenesByEp.get(ep.id) ?? [] });
    epsBySeries.set(ep.series_id, arr);
  }

  const combined = (seriesData ?? []).map((s) => ({
    ...s,
    episodes: epsBySeries.get(s.id) ?? [],
  }));

  return NextResponse.json({ series: combined, configured: true });
}

export async function POST(req: NextRequest) {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json({ error: 'Supabase no configurado en web/.env.local' }, { status: 503 });
  }

  try {
    const body = await req.json();
    const { title, genre, visual_style, premise, continuity_rules, voice_id, auto_render } = body;

    if (!title || !premise) {
      return NextResponse.json({ error: 'title y premise son obligatorios' }, { status: 400 });
    }

    const { data: newSeries, error: sErr } = await supabase
      .from('series')
      .insert({
        title: String(title).trim(),
        genre: genre || 'suspenso',
        visual_style: visual_style || 'cinematic_dark',
        premise: String(premise).trim(),
        continuity_rules: continuity_rules ? String(continuity_rules).trim() : null,
      })
      .select()
      .single();

    if (sErr || !newSeries) {
      return NextResponse.json({ error: sErr?.message || 'Error creando serie' }, { status: 500 });
    }

    const { data: ep1, error: eErr } = await supabase
      .from('episodes')
      .insert({
        series_id: newSeries.id,
        episode_number: 1,
        title: `Parte 1: ${newSeries.title}`,
        status: 'pending_script',
        auto_render: auto_render !== false,
        voice_id: voice_id || 'es-AR-TomasNeural',
      })
      .select()
      .single();

    if (eErr) {
      return NextResponse.json({ error: eErr.message }, { status: 500 });
    }

    return NextResponse.json({ series: newSeries, episode: ep1 }, { status: 201 });
  } catch (err) {
    return NextResponse.json({ error: err instanceof Error ? err.message : 'JSON invalido' }, { status: 400 });
  }
}
