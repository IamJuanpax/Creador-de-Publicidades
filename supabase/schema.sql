-- ==============================================================================
-- AdForge AI — Supabase PostgreSQL Schema & Storage Setup
-- ==============================================================================

-- 1. Tabla principal de cola de trabajos
create table if not exists public.render_jobs (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz default now(),
  client_name text not null,
  product_name text not null,
  price_tag text,
  target_audience text,
  brand_tone text default 'moderno',
  raw_image_url text not null,
  logo_url text,
  status text default 'pending' check (status in ('pending', 'processing', 'completed', 'failed')),
  ai_strategy_json jsonb,
  output_zip_url text,
  error_log text
);

-- Indice para polling eficiente del Worker local
create index if not exists idx_render_jobs_status_created
  on public.render_jobs (status, created_at asc);

-- 2. Habilitar Realtime en render_jobs para el Dashboard Next.js
alter publication supabase_realtime add table public.render_jobs;

-- 3. RLS basico (ajustar segun autenticacion de clientes si se habilita Auth)
alter table public.render_jobs enable row level security;

create policy "Permitir lectura publica de jobs"
  on public.render_jobs for select
  using (true);

create policy "Permitir insercion publica de jobs"
  on public.render_jobs for insert
  with check (true);

create policy "Permitir actualizacion de jobs"
  on public.render_jobs for update
  using (true);

-- 4. Buckets de Storage (ejecutar o crear desde Supabase Dashboard -> Storage)
insert into storage.buckets (id, name, public)
values ('raw-uploads', 'raw-uploads', true)
on conflict (id) do nothing;

insert into storage.buckets (id, name, public)
values ('creative-packs', 'creative-packs', false)
on conflict (id) do nothing;

-- Politicas de Storage para raw-uploads (lectura/escritura desde frontend)
create policy "Public read raw-uploads"
  on storage.objects for select
  using (bucket_id = 'raw-uploads');

create policy "Public upload raw-uploads"
  on storage.objects for insert
  with check (bucket_id = 'raw-uploads');

-- Nota Free Tier (1GB Storage):
-- Programar un Edge Function o pg_cron (si esta disponible) para limpiar
-- archivos y registros con created_at < now() - interval '7 days'.
