-- ==============================================================================
-- StoryForge AI — Supabase PostgreSQL Schema (Historias Serializadas TikTok 9:16)
-- ==============================================================================

-- 1. Tabla de Series / Historias (contiene la Story Bible y reglas de continuidad)
create table if not exists public.series (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz default now(),
  updated_at timestamptz default now(),
  title text not null,
  genre text not null default 'suspenso', -- misterio | suspenso | terror | sci-fi | relatos_urbanos | drama
  visual_style text not null default 'cinematic_dark',
  premise text not null,
  continuity_rules text,
  story_bible jsonb default '{}'::jsonb
);

-- 2. Tabla de Episodios (Parte 1, Parte 2, ... con memoria de continuidad)
create table if not exists public.episodes (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz default now(),
  series_id uuid not null references public.series(id) on delete cascade,
  episode_number int not null default 1,
  previous_episode_id uuid references public.episodes(id) on delete set null,
  title text,
  premise_override text,
  summary text,
  next_episode_hook text,
  continuity_updates jsonb default '{}'::jsonb,
  script_json jsonb,
  status text not null default 'pending_script' check (
    status in (
      'pending_script',
      'scripting',
      'awaiting_review',
      'pending_render',
      'voicing',
      'visuals',
      'editing',
      'completed',
      'failed'
    )
  ),
  auto_render boolean not null default true,
  voice_id text default 'es-AR-TomasNeural',
  output_video_url text,
  output_pack_url text,
  error_log text
);

-- 3. Tabla de Escenas por Episodio
create table if not exists public.scenes (
  id uuid primary key default gen_random_uuid(),
  episode_id uuid not null references public.episodes(id) on delete cascade,
  scene_order int not null,
  narration_text text not null,
  visual_prompt text not null,
  camera_motion text not null default 'zoom_in',
  transition text not null default 'cut',
  estimated_duration_sec numeric(5,2) default 5.0,
  actual_duration_sec numeric(5,2),
  audio_url text,
  visual_url text,
  reuse_scene_key text
);

-- Indices para polling eficiente y consultas por serie/episodio
create index if not exists idx_episodes_status_created
  on public.episodes (status, created_at asc);

create index if not exists idx_episodes_series_number
  on public.episodes (series_id, episode_number asc);

create index if not exists idx_scenes_episode_order
  on public.scenes (episode_id, scene_order asc);

-- Permisos explicitos para roles de Supabase (compatible con sb_publishable / sb_secret)
grant select, insert, update, delete on table public.series to anon, authenticated, service_role;
grant select, insert, update, delete on table public.episodes to anon, authenticated, service_role;
grant select, insert, update, delete on table public.scenes to anon, authenticated, service_role;

-- Habilitar Realtime para seguimiento en vivo de etapas en el Dashboard
do $$
begin
  alter publication supabase_realtime add table public.series;
exception when duplicate_object then null;
end $$;

do $$
begin
  alter publication supabase_realtime add table public.episodes;
exception when duplicate_object then null;
end $$;

do $$
begin
  alter publication supabase_realtime add table public.scenes;
exception when duplicate_object then null;
end $$;

-- RLS basico (ajustar si se agrega Auth multiusuario)
alter table public.series enable row level security;
alter table public.episodes enable row level security;
alter table public.scenes enable row level security;

drop policy if exists "Public access series" on public.series;
create policy "Public access series" on public.series for all using (true) with check (true);

drop policy if exists "Public access episodes" on public.episodes;
create policy "Public access episodes" on public.episodes for all using (true) with check (true);

drop policy if exists "Public access scenes" on public.scenes;
create policy "Public access scenes" on public.scenes for all using (true) with check (true);

-- Buckets de Storage para assets y videos finales
insert into storage.buckets (id, name, public)
values ('story-assets', 'story-assets', true)
on conflict (id) do nothing;

insert into storage.buckets (id, name, public)
values ('story-outputs', 'story-outputs', true)
on conflict (id) do nothing;

drop policy if exists "Public read story-assets" on storage.objects;
create policy "Public read story-assets" on storage.objects for select using (bucket_id = 'story-assets');

drop policy if exists "Public write story-assets" on storage.objects;
create policy "Public write story-assets" on storage.objects for insert with check (bucket_id = 'story-assets');

drop policy if exists "Public read story-outputs" on storage.objects;
create policy "Public read story-outputs" on storage.objects for select using (bucket_id = 'story-outputs');

drop policy if exists "Public write story-outputs" on storage.objects;
create policy "Public write story-outputs" on storage.objects for insert with check (bucket_id = 'story-outputs');
