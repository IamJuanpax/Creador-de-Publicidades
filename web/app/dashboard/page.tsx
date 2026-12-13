'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import {
  AlertCircle,
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  Download,
  Edit3,
  Film,
  Loader2,
  Play,
  Plus,
  RefreshCw,
  RotateCcw,
  Sparkles,
} from 'lucide-react';
import { EpisodeRecord, EpisodeStatus, getSupabaseClient, SceneRecord, SeriesRecord } from '@/lib/supabase';

const GENRES = [
  { id: 'suspenso', label: 'Suspenso / Thriller' },
  { id: 'misterio', label: 'Misterio / Enigmas' },
  { id: 'terror', label: 'Terror Psicologico' },
  { id: 'sci-fi', label: 'Sci-Fi / Distopia' },
  { id: 'relatos_urbanos', label: 'Relatos Urbanos' },
  { id: 'drama', label: 'Drama / Emotivo' },
];

const VISUAL_STYLES = [
  { id: 'pixar_fruits', label: 'Animacion 3D — Frutas / Objetos Humanos' },
  { id: 'pixar_3d', label: 'Animacion 3D — Personajes Estilo Pixar' },
  { id: 'cinematic_dark', label: 'Cinematografico Oscuro (Suspenso)' },
  { id: 'noir_thriller', label: 'Neo-Noir Urbano (Policial)' },
  { id: 'analog_horror', label: 'Terror Atmosferico' },
  { id: 'cyberpunk_scifi', label: 'Sci-Fi / Cyberpunk' },
  { id: 'urban_gritty', label: 'Relato Urbano Realista' },
  { id: 'dramatic_realism', label: 'Drama Golden Hour' },
];

const VOICES = [
  { id: 'es-AR-TomasNeural', label: 'Tomas (AR — Masculina narrativa)' },
  { id: 'es-AR-ElenaNeural', label: 'Elena (AR — Femenina expresiva)' },
  { id: 'es-MX-JorgeNeural', label: 'Jorge (MX — Masculina suspenso)' },
  { id: 'es-MX-DaliaNeural', label: 'Dalia (MX — Femenina misterio)' },
  { id: 'es-ES-AlvaroNeural', label: 'Alvaro (ES — Documental)' },
];

const PIPELINE_STAGES = [
  { key: 'guion', label: 'Guion' },
  { key: 'voz', label: 'Voz' },
  { key: 'visuales', label: 'Visuales' },
  { key: 'edicion', label: 'Edicion' },
  { key: 'listo', label: 'Listo' },
];

function getStageIndex(status: EpisodeStatus): number {
  switch (status) {
    case 'pending_script':
    case 'scripting':
    case 'awaiting_review':
      return 0;
    case 'pending_render':
    case 'voicing':
      return 1;
    case 'visuals':
      return 2;
    case 'editing':
      return 3;
    case 'completed':
      return 4;
    default:
      return -1;
  }
}

export default function DashboardPage() {
  const [seriesList, setSeriesList] = useState<SeriesRecord[]>([]);
  const [configured, setConfigured] = useState(true);
  const [loading, setLoading] = useState(true);

  // Formulario Nueva Serie
  const [title, setTitle] = useState('');
  const [genre, setGenre] = useState('suspenso');
  const [visualStyle, setVisualStyle] = useState('pixar_fruits');
  const [premise, setPremise] = useState('');
  const [continuityRules, setContinuityRules] = useState('');
  const [voiceId, setVoiceId] = useState('es-AR-TomasNeural');
  const [reviewBeforeRender, setReviewBeforeRender] = useState(false);

  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);

  // Estado de edicion de guion (cuando status === 'awaiting_review')
  const [editingEpisodeId, setEditingEpisodeId] = useState<string | null>(null);
  const [draftScenes, setDraftScenes] = useState<SceneRecord[]>([]);
  const [savingReview, setSavingReview] = useState(false);

  // Estado de "Siguiente Episodio"
  const [nextEpTwist, setNextEpTwist] = useState<Record<string, string>>({});
  const [creatingNextFor, setCreatingNextFor] = useState<string | null>(null);

  const fetchSeries = useCallback(async () => {
    try {
      const res = await fetch('/api/series', { cache: 'no-store' });
      const json = await res.json();
      setConfigured(json.configured !== false);
      if (Array.isArray(json.series)) {
        setSeriesList(json.series);
      }
    } catch {
      // Silenciar errores transitorios
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSeries();
    const supabase = getSupabaseClient();
    if (supabase) {
      const channel = supabase
        .channel('storyforge_realtime')
        .on('postgres_changes', { event: '*', schema: 'public', table: 'episodes' }, fetchSeries)
        .on('postgres_changes', { event: '*', schema: 'public', table: 'series' }, fetchSeries)
        .subscribe();
      return () => {
        supabase.removeChannel(channel);
      };
    }
    const timer = setInterval(fetchSeries, 5000);
    return () => clearInterval(timer);
  }, [fetchSeries]);

  const handleCreateSeries = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    setSubmitting(true);
    try {
      const res = await fetch('/api/series', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title,
          genre,
          visual_style: visualStyle,
          premise,
          continuity_rules: continuityRules || null,
          voice_id: voiceId,
          auto_render: !reviewBeforeRender,
        }),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.error || 'Error creando serie');

      setFeedback({
        type: 'ok',
        text: reviewBeforeRender
          ? 'Serie creada. El Worker generara el guion y pausara para tu revision.'
          : 'Serie creada y Episodio 1 encolado para produccion completa.',
      });
      setTitle('');
      setPremise('');
      setContinuityRules('');
      fetchSeries();
    } catch (err) {
      setFeedback({ type: 'err', text: err instanceof Error ? err.message : 'Error inesperado' });
    } finally {
      setSubmitting(false);
    }
  };

  const handleCreateNextEpisode = async (series: SeriesRecord, lastEp: EpisodeRecord) => {
    setCreatingNextFor(series.id);
    try {
      const res = await fetch('/api/episodes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          series_id: series.id,
          previous_episode_id: lastEp.id,
          episode_number: lastEp.episode_number + 1,
          premise_override: nextEpTwist[series.id] || null,
          voice_id: lastEp.voice_id || voiceId,
          auto_render: !reviewBeforeRender,
        }),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.error || 'Error creando episodio');
      setNextEpTwist((prev) => ({ ...prev, [series.id]: '' }));
      fetchSeries();
    } catch (err) {
      setFeedback({ type: 'err', text: err instanceof Error ? err.message : 'Error al continuar serie' });
    } finally {
      setCreatingNextFor(null);
    }
  };

  const openReviewEditor = (ep: EpisodeRecord) => {
    setEditingEpisodeId(ep.id);
    setDraftScenes(ep.scenes ? ep.scenes.map((s) => ({ ...s })) : []);
  };

  const handleApproveAndRender = async (epId: string) => {
    setSavingReview(true);
    try {
      const res = await fetch(`/api/episodes/${epId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenes: draftScenes, status: 'pending_render' }),
      });
      if (!res.ok) throw new Error('Error aprobando episodio');
      setEditingEpisodeId(null);
      fetchSeries();
    } catch (err) {
      setFeedback({ type: 'err', text: err instanceof Error ? err.message : 'Error al guardar' });
    } finally {
      setSavingReview(false);
    }
  };

  const handleRetryEpisode = async (ep: EpisodeRecord) => {
    const nextStatus = ep.scenes && ep.scenes.length > 0 ? 'pending_render' : 'pending_script';
    await fetch(`/api/episodes/${ep.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: nextStatus }),
    });
    fetchSeries();
  };

  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-950/60 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-4">
            <Link href="/" className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-white">
              <ArrowLeft className="h-4 w-4" /> Inicio
            </Link>
            <div className="h-4 w-px bg-slate-800" />
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-amber-400" />
              <span className="font-bold tracking-tight">StoryForge AI Studio</span>
            </div>
          </div>

          <button
            onClick={fetchSeries}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Actualizar
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        {!configured && (
          <div className="mb-6 flex items-start gap-3 rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-200">
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
            <div>
              <strong>Supabase no configurado:</strong> Ejecuta <code>supabase/schema.sql</code> y verifica{' '}
              <code>web/.env.local</code>.
            </div>
          </div>
        )}

        <div className="grid gap-8 lg:grid-cols-12">
          {/* Columna Izquierda: Nueva Serie */}
          <section className="lg:col-span-4">
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h2 className="text-lg font-bold text-white">Nueva Serie para TikTok</h2>
              <p className="mt-1 text-xs text-slate-400">
                Crea la Biblia de Historia y lanza automaticamente el Episodio 1 (9:16).
              </p>

              <form onSubmit={handleCreateSeries} className="mt-5 space-y-4">
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-300">Titulo de la serie *</label>
                  <input
                    type="text"
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Ej. La Senal del Subsuelo"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-amber-500 focus:outline-none"
                  />
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">Genero</label>
                    <select
                      value={genre}
                      onChange={(e) => setGenre(e.target.value)}
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-amber-500 focus:outline-none"
                    >
                      {GENRES.map((g) => (
                        <option key={g.id} value={g.id}>
                          {g.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-medium text-slate-300">Estilo Visual</label>
                    <select
                      value={visualStyle}
                      onChange={(e) => setVisualStyle(e.target.value)}
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-amber-500 focus:outline-none"
                    >
                      {VISUAL_STYLES.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-300">Premisa / Idea inicial *</label>
                  <textarea
                    required
                    rows={3}
                    value={premise}
                    onChange={(e) => setPremise(e.target.value)}
                    placeholder="Ej. Un guardia nocturno escucha su nombre en una radio desconectada y descubre un subsuelo clausurado..."
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-amber-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-300">
                    Reglas de continuidad (opcional)
                  </label>
                  <input
                    type="text"
                    value={continuityRules}
                    onChange={(e) => setContinuityRules(e.target.value)}
                    placeholder="Ej. Protagonista siempre con campera azul y linterna de bronce"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-amber-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-300">Voz narrativa (Edge-TTS Gratis)</label>
                  <select
                    value={voiceId}
                    onChange={(e) => setVoiceId(e.target.value)}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-amber-500 focus:outline-none"
                  >
                    {VOICES.map((v) => (
                      <option key={v.id} value={v.id}>
                        {v.label}
                      </option>
                    ))}
                  </select>
                </div>

                <label className="flex cursor-pointer items-center gap-2.5 rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs text-slate-300">
                  <input
                    type="checkbox"
                    checked={reviewBeforeRender}
                    onChange={(e) => setReviewBeforeRender(e.target.checked)}
                    className="h-4 w-4 rounded accent-amber-500"
                  />
                  Pausar tras generar guion para revisar/editar escenas antes de renderizar
                </label>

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
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-amber-500 px-4 py-3 text-sm font-bold text-slate-950 transition hover:bg-amber-400 disabled:opacity-50"
                >
                  {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                  Crear Serie + Episodio 1
                </button>
              </form>
            </div>
          </section>

          {/* Columna Derecha: Series y Episodios */}
          <section className="lg:col-span-8">
            <div className="space-y-6">
              {loading ? (
                <div className="flex items-center justify-center rounded-2xl border border-slate-800 bg-slate-900/50 py-20 text-slate-400">
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Cargando series...
                </div>
              ) : seriesList.length === 0 ? (
                <div className="rounded-2xl border border-dashed border-slate-800 bg-slate-900/40 py-20 text-center">
                  <BookOpen className="mx-auto mb-3 h-10 w-10 text-slate-600" />
                  <p className="text-sm font-medium text-slate-300">Todavia no creaste ninguna serie</p>
                  <p className="mt-1 text-xs text-slate-500">
                    Escribe una premisa a la izquierda para generar la Biblia de Historia y el Episodio 1.
                  </p>
                </div>
              ) : (
                seriesList.map((series) => {
                  const episodes = series.episodes ?? [];
                  const lastEp = episodes[episodes.length - 1];
                  const canCreateNext =
                    lastEp && (lastEp.status === 'completed' || lastEp.status === 'awaiting_review');

                  return (
                    <div key={series.id} className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
                      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-800 pb-4">
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="text-xl font-bold text-white">{series.title}</h3>
                            <span className="rounded-full bg-amber-500/15 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-amber-300">
                              {series.genre}
                            </span>
                            <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-[11px] text-slate-300">
                              {series.visual_style}
                            </span>
                          </div>
                          <p className="mt-1 text-xs text-slate-400">{series.premise}</p>
                        </div>
                      </div>

                      {/* Story Bible resumida */}
                      {series.story_bible?.characters && series.story_bible.characters.length > 0 && (
                        <details className="mt-4 rounded-xl border border-slate-800 bg-slate-950/60 p-3 text-xs">
                          <summary className="cursor-pointer font-semibold text-amber-300">
                            Biblia de Historia ({series.story_bible.characters.length} personajes ·{' '}
                            {series.story_bible.locations?.length || 0} locaciones)
                          </summary>
                          <div className="mt-3 space-y-2 text-slate-300">
                            {series.story_bible.characters.map((c, idx) => (
                              <div key={idx} className="rounded-lg bg-slate-900 p-2">
                                <strong className="text-white">{c.name}</strong> ({c.role}): {c.visual_traits}
                              </div>
                            ))}
                          </div>
                        </details>
                      )}

                      {/* Lista de episodios */}
                      <div className="mt-4 space-y-4">
                        {episodes.map((ep) => {
                          const stageIdx = getStageIndex(ep.status);
                          const isEditing = editingEpisodeId === ep.id;

                          return (
                            <div
                              key={ep.id}
                              className="rounded-xl border border-slate-800 bg-slate-950/70 p-4"
                            >
                              <div className="flex flex-wrap items-center justify-between gap-3">
                                <div>
                                  <div className="flex items-center gap-2">
                                    <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] font-bold text-amber-300">
                                      PARTE {ep.episode_number}
                                    </span>
                                    <h4 className="font-semibold text-white">
                                      {ep.title || `Episodio ${ep.episode_number}`}
                                    </h4>
                                  </div>
                                  {ep.summary && (
                                    <p className="mt-1 text-xs text-slate-400">{ep.summary}</p>
                                  )}
                                </div>

                                <div className="flex flex-wrap items-center gap-2">
                                  {ep.status === 'awaiting_review' && (
                                    <button
                                      onClick={() => openReviewEditor(ep)}
                                      className="inline-flex items-center gap-1.5 rounded-lg bg-amber-500 px-3 py-1.5 text-xs font-bold text-slate-950 hover:bg-amber-400"
                                    >
                                      <Edit3 className="h-3.5 w-3.5" /> Revisar y Renderizar
                                    </button>
                                  )}
                                  {ep.status === 'failed' && (
                                    <button
                                      onClick={() => handleRetryEpisode(ep)}
                                      className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/40 bg-rose-500/15 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/25"
                                    >
                                      <RotateCcw className="h-3.5 w-3.5" /> Reintentar
                                    </button>
                                  )}
                                  {ep.status === 'completed' && ep.output_video_url && (
                                    <a
                                      href={ep.output_video_url}
                                      target="_blank"
                                      rel="noreferrer"
                                      className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-500"
                                    >
                                      <Play className="h-3.5 w-3.5" /> Ver MP4
                                    </a>
                                  )}
                                  {ep.status === 'completed' && ep.output_pack_url && (
                                    <a
                                      href={ep.output_pack_url}
                                      target="_blank"
                                      rel="noreferrer"
                                      className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500"
                                    >
                                      <Download className="h-3.5 w-3.5" /> Pack ZIP
                                    </a>
                                  )}
                                </div>
                              </div>

                              {/* Barra de progreso por etapas */}
                              <div className="mt-3 grid grid-cols-5 gap-1.5">
                                {PIPELINE_STAGES.map((st, idx) => {
                                  const isDone = ep.status === 'completed' || stageIdx > idx;
                                  const isCurrent = ep.status !== 'completed' && ep.status !== 'failed' && stageIdx === idx;
                                  return (
                                    <div
                                      key={st.key}
                                      className={`flex items-center justify-center gap-1 rounded-md px-2 py-1 text-[11px] font-medium ${
                                        isDone
                                          ? 'bg-emerald-500/15 text-emerald-300'
                                          : isCurrent
                                            ? 'border border-amber-500/40 bg-amber-500/15 text-amber-200'
                                            : 'bg-slate-900 text-slate-500'
                                      }`}
                                    >
                                      {isDone ? (
                                        <CheckCircle2 className="h-3 w-3" />
                                      ) : isCurrent ? (
                                        <Loader2 className="h-3 w-3 animate-spin" />
                                      ) : null}
                                      {st.label}
                                    </div>
                                  );
                                })}
                              </div>

                              {ep.next_episode_hook && (
                                <p className="mt-2.5 text-[11px] text-amber-300/90">
                                  <strong>Cliffhanger:</strong> {ep.next_episode_hook}
                                </p>
                              )}

                              {ep.error_log && (
                                <p className="mt-2 rounded-lg border border-rose-500/30 bg-rose-500/10 p-2 text-xs text-rose-300">
                                  {ep.error_log}
                                </p>
                              )}

                              {/* Editor de Guion / Prompts antes de renderizar */}
                              {isEditing && (
                                <div className="mt-4 space-y-3 border-t border-slate-800 pt-4">
                                  <div className="flex items-center justify-between">
                                    <h5 className="text-xs font-bold uppercase text-amber-300">
                                      Editar Escenas y Prompts Visuales
                                    </h5>
                                    <button
                                      onClick={() => setEditingEpisodeId(null)}
                                      className="text-xs text-slate-400 hover:text-white"
                                    >
                                      Cancelar
                                    </button>
                                  </div>
                                  {draftScenes.map((sc, i) => (
                                    <div key={sc.id} className="space-y-2 rounded-lg border border-slate-800 bg-slate-900 p-3">
                                      <div className="text-[11px] font-bold text-slate-400">
                                        Escena {sc.scene_order} ({sc.camera_motion})
                                      </div>
                                      <textarea
                                        rows={2}
                                        value={sc.narration_text}
                                        onChange={(e) => {
                                          const copy = [...draftScenes];
                                          copy[i] = { ...copy[i], narration_text: e.target.value };
                                          setDraftScenes(copy);
                                        }}
                                        className="w-full rounded border border-slate-700 bg-slate-950 p-2 text-xs text-white"
                                        placeholder="Narracion en espanol"
                                      />
                                      <textarea
                                        rows={2}
                                        value={sc.visual_prompt}
                                        onChange={(e) => {
                                          const copy = [...draftScenes];
                                          copy[i] = { ...copy[i], visual_prompt: e.target.value };
                                          setDraftScenes(copy);
                                        }}
                                        className="w-full rounded border border-slate-700 bg-slate-950 p-2 text-xs text-slate-300"
                                        placeholder="Prompt visual en ingles"
                                      />
                                    </div>
                                  ))}
                                  <button
                                    onClick={() => handleApproveAndRender(ep.id)}
                                    disabled={savingReview}
                                    className="inline-flex items-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-xs font-bold text-white hover:bg-emerald-500 disabled:opacity-50"
                                  >
                                    {savingReview ? <Loader2 className="h-4 w-4 animate-spin" /> : <Film className="h-4 w-4" />}
                                    Aprobar Guion y Renderizar Video
                                  </button>
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>

                      {/* Generador de Siguiente Episodio con Continuidad */}
                      {canCreateNext && (
                        <div className="mt-4 flex flex-col gap-2 rounded-xl border border-amber-500/25 bg-amber-500/5 p-3 sm:flex-row">
                          <input
                            type="text"
                            value={nextEpTwist[series.id] || ''}
                            onChange={(e) =>
                              setNextEpTwist((prev) => ({ ...prev, [series.id]: e.target.value }))
                            }
                            placeholder={`Giro opcional para la Parte ${lastEp.episode_number + 1} (o dejar vacio para continuar el cliffhanger)`}
                            className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-amber-500 focus:outline-none"
                          />
                          <button
                            onClick={() => handleCreateNextEpisode(series, lastEp)}
                            disabled={creatingNextFor === series.id}
                            className="inline-flex shrink-0 items-center justify-center gap-1.5 rounded-lg bg-amber-500 px-4 py-2 text-xs font-bold text-slate-950 transition hover:bg-amber-400 disabled:opacity-50"
                          >
                            {creatingNextFor === series.id ? (
                              <Loader2 className="h-3.5 w-3.5 animate-spin" />
                            ) : (
                              <Plus className="h-3.5 w-3.5" />
                            )}
                            Generar Parte {lastEp.episode_number + 1}
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
