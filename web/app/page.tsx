import Link from 'next/link';
import { ArrowRight, Film, Image as ImageIcon, Sparkles, Zap } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800/70">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 font-bold text-white shadow-lg shadow-indigo-600/30">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="text-lg font-bold tracking-tight">AdForge AI</span>
          </div>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-500"
          >
            Abrir Dashboard
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </header>

      {/* Hero */}
      <main className="mx-auto max-w-6xl px-6 py-20">
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-medium text-indigo-300">
            <Zap className="h-3.5 w-3.5" />
            Arquitectura $0 Costo Operativo · Local Worker + Remotion + Gemini
          </div>
          <h1 className="text-4xl font-extrabold tracking-tight text-white sm:text-6xl">
            De foto cruda a{' '}
            <span className="bg-gradient-to-r from-indigo-400 to-cyan-300 bg-clip-text text-transparent">
              Pack de Creativos
            </span>{' '}
            listo para pautar.
          </h1>
          <p className="mt-6 text-lg leading-relaxed text-slate-400">
            Sube la foto de tu producto y deja que AdForge AI genere 6 imagenes estaticas (1:1 y 9:16),
            3 videos dinamicos tipo Reels/TikTok Ads y los copys AIDA/PAS en un solo ZIP descargable.
          </p>
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-7 py-3.5 text-base font-semibold text-white shadow-xl shadow-indigo-600/25 transition hover:bg-indigo-500"
            >
              Crear Nuevo Pack
              <ArrowRight className="h-5 w-5" />
            </Link>
          </div>
        </div>

        {/* 3 Features */}
        <div className="mt-24 grid gap-6 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-500/15 text-indigo-400">
              <Sparkles className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">1. Estrategia Multimodal</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Gemini analiza tu producto y redacta 3 angulos persuasivos (Dolor/Solucion, Oferta y Lifestyle) con hooks de alto impacto.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-cyan-500/15 text-cyan-400">
              <ImageIcon className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">2. Recorte 100% Fiel</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Segmentacion local con rembg que preserva etiquetas y logos intactos, compuesta sobre escenarios generados por IA o estudio local.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400">
              <Film className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">3. Videos Remotion 30fps</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Renderizado local en 1080x1920 y 1080x1080 con animaciones spring, safe-zones de Reels/TikTok, badge de precio y musica.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
