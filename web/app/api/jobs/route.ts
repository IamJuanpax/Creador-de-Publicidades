import { NextRequest, NextResponse } from 'next/server';
import { getSupabaseClient } from '@/lib/supabase';

export async function GET() {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json(
      {
        jobs: [],
        configured: false,
        message: 'Supabase no configurado en .env.local',
      },
      { status: 200 }
    );
  }

  const { data, error } = await supabase
    .from('render_jobs')
    .select('*')
    .order('created_at', { ascending: false })
    .limit(30);

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  return NextResponse.json({ jobs: data ?? [], configured: true });
}

export async function POST(req: NextRequest) {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json(
      { error: 'Configura NEXT_PUBLIC_SUPABASE_URL y NEXT_PUBLIC_SUPABASE_ANON_KEY en /web/.env.local' },
      { status: 503 }
    );
  }

  try {
    const body = await req.json();
    const { client_name, product_name, price_tag, target_audience, brand_tone, raw_image_url, logo_url } = body;

    if (!client_name || !product_name || !raw_image_url) {
      return NextResponse.json(
        { error: 'client_name, product_name y raw_image_url son obligatorios' },
        { status: 400 }
      );
    }

    const { data, error } = await supabase
      .from('render_jobs')
      .insert({
        client_name,
        product_name,
        price_tag: price_tag || null,
        target_audience: target_audience || null,
        brand_tone: brand_tone || 'moderno',
        raw_image_url,
        logo_url: logo_url || null,
        status: 'pending',
      })
      .select()
      .single();

    if (error) {
      return NextResponse.json({ error: error.message }, { status: 500 });
    }

    return NextResponse.json({ job: data }, { status: 201 });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : 'JSON invalido' },
      { status: 400 }
    );
  }
}
