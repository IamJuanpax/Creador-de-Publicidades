import { NextRequest, NextResponse } from 'next/server';
import { getSupabaseClient } from '@/lib/supabase';

export async function PATCH(
  req: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const supabase = getSupabaseClient();
  if (!supabase) {
    return NextResponse.json({ error: 'Supabase no configurado' }, { status: 503 });
  }

  try {
    const { id } = await context.params;
    const body = await req.json();
    const { scenes, status } = body;

    if (Array.isArray(scenes)) {
      for (const sc of scenes) {
        if (!sc.id) continue;
        await supabase
          .from('scenes')
          .update({
            narration_text: sc.narration_text,
            visual_prompt: sc.visual_prompt,
            camera_motion: sc.camera_motion || 'zoom_in',
            transition: sc.transition || 'cut',
          })
          .eq('id', sc.id);
      }
    }

    if (status) {
      const { error } = await supabase
        .from('episodes')
        .update({ status, error_log: null })
        .eq('id', id);

      if (error) {
        return NextResponse.json({ error: error.message }, { status: 500 });
      }
    }

    return NextResponse.json({ ok: true });
  } catch (err) {
    return NextResponse.json({ error: err instanceof Error ? err.message : 'Error actualizando episodio' }, { status: 400 });
  }
}
