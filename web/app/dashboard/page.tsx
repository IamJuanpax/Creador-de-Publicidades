'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import {
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Clock,
  Download,
  Loader2,
  Package,
  RefreshCw,
  Sparkles,
  UploadCloud,
} from 'lucide-react';
import { getSupabaseClient, RenderJob } from '@/lib/supabase';

const CREATIVE_THEMES = [
  { id: 'athletic_impact', label: 'Alto Impacto Deportivo (Nike / Adidas)' },
  { id: 'urban_streetwear', label: 'Urbano / Streetwear Nocturno' },
  { id: 'luxury_editorial', label: 'Editorial Premium / Minimalista' },
  { id: 'daily_ritual', label: 'Lifestyle / Uso Diario Moderno' },
  { id: 'flash_promo', label: 'Oferta Flash / Alto Contraste' },
  { id: 'tech_cyber', label: 'Tech / Precision Futurista' },
];

const AUDIENCE_PRESETS = [
  { id: 'performance', label: 'Atletas / Rendimiento' },
  { id: 'urban_trend', label: 'Urbano / Tendencia' },
  { id: 'practical_daily', label: 'Uso Diario / Practico' },
  { id: 'value_hunter', label: 'Oferta / Impulso' },
  { id: 'premium_lifestyle', label: 'Diseno / Lujo' },
];

export default function DashboardPage() {
  const [jobs, setJobs] = useState<RenderJob[]>([]);
  const [configured, setConfigured] = useState<boolean>(true);
  const [loadingJobs, setLoadingJobs] = useState<boolean>(true);

  // Formulario
  const [clientName, setClientName] = useState('');
  const [productName, setProductName] = useState('');
  const [priceTag, setPriceTag] = useState('');
  const [targetAudience, setTargetAudience] = useState('');
  const [brandTone, setBrandTone] = useState('athletic_impact');
  const [productFile, setProductFile] = useState<File | null>(null);
  const [logoFile, setLogoFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);

  const fetchJobs = useCallback(async () => {
    try {
      const res = await fetch('/api/jobs', { cache: 'no-store' });
      const json = await res.json();
      setConfigured(json.configured !== false);
      if (Array.isArray(json.jobs)) {
        setJobs(json.jobs);
      }
    } catch {
      // Silenciar errores transitorios de red
    } finally {
      setLoadingJobs(false);
    }
  }, []);

  useEffect(() => {
    fetchJobs();

    const supabase = getSupabaseClient();
    if (supabase) {
      const channel = supabase
        .channel('render_jobs_realtime')
        .on(
          'postgres_changes',
          { event: '*', schema: 'public', table: 'render_jobs' },
          () => {
            fetchJobs();
          }
        )
        .subscribe();

      return () => {
        supabase.removeChannel(channel);
      };
    }

    const timer = setInterval(fetchJobs, 5000);
    return () => clearInterval(timer);
  }, [fetchJobs]);

  const handleFileSelected = (file: File | null) => {
    if (!file) return;
    setProductFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleDrop = (e: React.DragEvent<HTMLLabelElement>) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file && file.type.startsWith('image/')) {
      handleFileSelected(file);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);

    if (!productFile) {
      setFeedback({ type: 'err', text: 'Sube una imagen cruda del producto para continuar.' });
      return;
    }

    const supabase = getSupabaseClient();
    if (!supabase) {
      setFeedback({
        type: 'err',
        text: 'Supabase no esta configurado en /web/.env.local. Revisa .env.example.',
      });
      return;
    }

    setSubmitting(true);
    try {
      const ts = Date.now();
      const prodExt = productFile.name.split('.').pop() || 'png';
      const prodPath = `products/${ts}_${Math.random().toString(36).slice(2, 8)}.${prodExt}`;

      const { error: upErr } = await supabase.storage
        .from('raw-uploads')
        .upload(prodPath, productFile, { upsert: false });

      if (upErr) throw new Error(`Error subiendo imagen: ${upErr.message}`);

      const { data: pubProd } = supabase.storage.from('raw-uploads').getPublicUrl(prodPath);

      let logoUrl: string | null = null;
      if (logoFile) {
        const logoExt = logoFile.name.split('.').pop() || 'png';
        const logoPath = `logos/${ts}_logo.${logoExt}`;
        const { error: logoErr } = await supabase.storage
          .from('raw-uploads')
          .upload(logoPath, logoFile, { upsert: false });
        if (!logoErr) {
          logoUrl = supabase.storage.from('raw-uploads').getPublicUrl(logoPath).data.publicUrl;
        }
      }

      const res = await fetch('/api/jobs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          client_name: clientName.trim() || 'Cliente',
          product_name: productName.trim(),
          price_tag: priceTag.trim() || null,
          target_audience: targetAudience.trim() || null,
          brand_tone: brandTone,
          raw_image_url: pubProd.publicUrl,
          logo_url: logoUrl,
        }),
      });

      const json = await res.json();
      if (!res.ok) throw new Error(json.error || 'No se pudo crear el job');

      setFeedback({
        type: 'ok',
        text: 'Pedido encolado correctamente. El Worker local comenzara a procesarlo en segundos.',
      });
      setProductName('');
      setPriceTag('');
      setTargetAudience('');
      setProductFile(null);
      setLogoFile(null);
      setPreviewUrl(null);
      fetchJobs();
    } catch (err) {
      setFeedback({
        type: 'err',
        text: err instanceof Error ? err.message : 'Error inesperado al crear pedido',
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-950/50 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-4">
            <Link
              href="/"
              className="inline-flex items-center gap-1.5 text-sm text-slate-400 transition hover:text-white"
            >
              <ArrowLeft className="h-4 w-4" />
              Inicio
            </Link>
            <div className="h-4 w-px bg-slate-800" />
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-indigo-400" />
              <span className="font-bold tracking-tight">AdForge AI Studio</span>
            </div>
          </div>

          <button
            onClick={fetchJobs}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Actualizar
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        {!configured && (
          <div className="mb-6 flex items-start gap-3 rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-200">
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
            <div>
              <strong>Modo vista previa (Supabase no configurado):</strong> Agrega{' '}
              <code className="rounded bg-slate-900 px-1.5 py-0.5 text-xs">NEXT_PUBLIC_SUPABASE_URL</code> y{' '}
              <code className="rounded bg-slate-900 px-1.5 py-0.5 text-xs">NEXT_PUBLIC_SUPABASE_ANON_KEY</code> en{' '}
              <code className="rounded bg-slate-900 px-1.5 py-0.5 text-xs">/web/.env.local</code> para encolar
              trabajos hacia tu Worker local.
            </div>
          </div>
        )}

        <div className="grid gap-8 lg:grid-cols-12">
          {/* Formulario de nuevo job */}
          <section className="lg:col-span-5">
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h2 className="text-lg font-bold text-white">Nuevo Pack de Creativos</h2>
              <p className="mt-1 text-xs text-slate-400">
                Sube la foto cruda del producto; el Worker generara 6 imagenes + 3 videos + copy.
              </p>

              <form onSubmit={handleSubmit} className="mt-5 space-y-4">
                {/* Drag & Drop */}
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-300">
                    Foto cruda del producto *
                  </label>
                  <label
                    onDragOver={(e) => {
                      e.preventDefault();
                      setIsDragging(true);
                    }}
                    onDragLeave={() => setIsDragging(false)}
                    onDrop={handleDrop}
                    className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-6 text-center transition ${
                      isDragging
                        ? 'border-indigo-400 bg-indigo-500/10'
                        : 'border-slate-700 bg-slate-950/50 hover:border-slate-500'
                    }`}
                  >
                    <input
                      type="file"
                      accept="image/*"
                      className="hidden"
                      onChange={(e) => handleFileSelected(e.target.files?.[0] || null)}
                    />
                    {previewUrl ? (
                      <div className="space-y-2">
                        <img
                          src={previewUrl}
                          alt="Preview"
                          className="mx-auto max-h-40 rounded-lg object-contain"
                        />
                        <p className="text-xs text-indigo-300">{productFile?.name}</p>
                      </div>
                    ) : (
                      <>
                        <UploadCloud className="mb-2 h-8 w-8 text-slate-400" />
                        <p className="text-sm font-medium text-slate-200">
                          Arrastra tu imagen o haz clic aqui
                        </p>
                        <p className="mt-1 text-xs text-slate-500">JPG, PNG o WEBP</p>
                      </>
                    )}
                  </label>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">Cliente / Marca</label>
                    <input
                      type="text"
                      value={clientName}
                      onChange={(e) => setClientName(e.target.value)}
                      placeholder="Ej. Tienda Urbana"
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">Producto *</label>
                    <input
                      type="text"
                      required
                      value={productName}
                      onChange={(e) => setProductName(e.target.value)}
                      placeholder="Ej. Auriculares Pro X"
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">
                      Precio / Oferta (opcional)
                    </label>
                    <input
                      type="text"
                      value={priceTag}
                      onChange={(e) => setPriceTag(e.target.value)}
                      placeholder="Ej. $29.990 · 20% OFF"
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">
                      Direccion de Arte / Tema
                    </label>
                    <select
                      value={brandTone}
                      onChange={(e) => setBrandTone(e.target.value)}
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-indigo-500 focus:outline-none"
                    >
                      {CREATIVE_THEMES.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-300">
                    Publico objetivo (elige perfil o escribe uno)
                  </label>
                  <div className="mb-2 flex flex-wrap gap-1.5">
                    {AUDIENCE_PRESETS.map((aud) => (
                      <button
                        key={aud.id}
                        type="button"
                        onClick={() => setTargetAudience(aud.label)}
                        className={`rounded-full border px-2.5 py-1 text-[11px] font-medium transition ${
                          targetAudience === aud.label
                            ? 'border-indigo-500 bg-indigo-500/20 text-indigo-200'
                            : 'border-slate-700 bg-slate-950 text-slate-400 hover:border-slate-500 hover:text-slate-200'
                        }`}
                      >
                        {aud.label}
                      </button>
                    ))}
                  </div>
                  <input
                    type="text"
                    value={targetAudience}
                    onChange={(e) => setTargetAudience(e.target.value)}
                    placeholder="Ej. Runners y deportistas 20-40 anos"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-300">
                    Logo PNG transparente (opcional)
                  </label>
                  <input
                    type="file"
                    accept="image/png,image/webp"
                    onChange={(e) => setLogoFile(e.target.files?.[0] || null)}
                    className="w-full text-xs text-slate-400 file:mr-3 file:rounded-lg file:border-0 file:bg-slate-800 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-slate-200 hover:file:bg-slate-700"
                  />
                </div>

                {feedback && (
                  <div
                    className={`rounded-lg p-3 text-xs ${
                      feedback.type === 'ok'
                        ? 'border border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                        : 'border border-rose-500/30 bg-rose-500/10 text-rose-300'
                    }`}
                  >
                    {feedback.text}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={submitting}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 disabled:opacity-50"
                >
                  {submitting ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Enviando a la cola...
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-4 w-4" />
                      Generar Pack Publicitario
                    </>
                  )}
                </button>
              </form>
            </div>
          </section>

          {/* Cola de trabajos */}
          <section className="lg:col-span-7">
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <div className="mb-4 flex items-center justify-between">
                <h2 className="text-lg font-bold text-white">Cola de Produccion</h2>
                <span className="text-xs text-slate-400">{jobs.length} pedidos recientes</span>
              </div>

              {loadingJobs ? (
                <div className="flex items-center justify-center py-16 text-slate-400">
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Cargando pedidos...
                </div>
              ) : jobs.length === 0 ? (
                <div className="rounded-xl border border-dashed border-slate-800 py-16 text-center">
                  <Package className="mx-auto mb-3 h-10 w-10 text-slate-600" />
                  <p className="text-sm font-medium text-slate-300">No hay pedidos todavia</p>
                  <p className="mt-1 text-xs text-slate-500">
                    Crea tu primer pack desde el formulario o usa LOCAL_TEST_MODE=True en el Worker.
                  </p>
                </div>
              ) : (
                <div className="space-y-3">
                  {jobs.map((job) => (
                    <div
                      key={job.id}
                      className="flex flex-col justify-between gap-4 rounded-xl border border-slate-800 bg-slate-950/60 p-4 sm:flex-row sm:items-center"
                    >
                      <div className="flex items-start gap-3.5">
                        <img
                          src={job.raw_image_url}
                          alt={job.product_name}
                          className="h-14 w-14 rounded-lg border border-slate-800 bg-slate-900 object-cover"
                        />
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="font-semibold text-white">{job.product_name}</h3>
                            <StatusBadge status={job.status} />
                          </div>
                          <p className="mt-0.5 text-xs text-slate-400">
                            {job.client_name} · Tono: {job.brand_tone}
                            {job.price_tag ? ` · ${job.price_tag}` : ''}
                          </p>
                          {job.ai_strategy_json?.angles && job.ai_strategy_json.angles.length > 0 && (
                            <div className="mt-2 flex flex-wrap gap-1.5">
                              {job.ai_strategy_json.angles.map((a, i) => (
                                <span
                                  key={i}
                                  className="rounded-md border border-slate-800 bg-slate-900 px-2 py-0.5 text-[10px] text-slate-300"
                                >
                                  {a.theme_id || a.angle_type}: &ldquo;{a.hook}&rdquo;
                                </span>
                              ))}
                            </div>
                          )}
                          {job.error_log && (
                            <p className="mt-1 text-xs text-rose-400">{job.error_log}</p>
                          )}
                        </div>
                      </div>

                      <div className="flex shrink-0 items-center gap-2">
                        {job.status === 'completed' && job.output_zip_url && (
                          <a
                            href={job.output_zip_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-2 rounded-lg bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-emerald-500"
                          >
                            <Download className="h-4 w-4" />
                            Descargar ZIP
                          </a>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

function StatusBadge({ status }: { status: RenderJob['status'] }) {
  if (status === 'completed') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
        <CheckCircle2 className="h-3 w-3" /> Completado
      </span>
    );
  }
  if (status === 'processing') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-indigo-500/15 px-2.5 py-0.5 text-[11px] font-medium text-indigo-300">
        <Loader2 className="h-3 w-3 animate-spin" /> Renderizando
      </span>
    );
  }
  if (status === 'failed') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-medium text-rose-300">
        <AlertCircle className="h-3 w-3" /> Error
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-amber-500/15 px-2.5 py-0.5 text-[11px] font-medium text-amber-300">
      <Clock className="h-3 w-3" /> En cola
    </span>
  );
}
