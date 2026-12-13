import Link from 'next/link';
import { ArrowRight, BookOpen, Film, Mic, Sparkles } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100">
      <header className="border-b border-slate-800/70">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-amber-500 font-bold text-slate-950 shadow-lg shadow-amber-500/20">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="text-lg font-bold tracking-tight">StoryForge AI</span>
          </div>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-amber-400"
          >
            Abrir Estudio
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-20">
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-amber-500/30 bg-amber-500/10 px-4 py-1.5 text-xs font-medium text-amber-300">
            <Film className="h-3.5 w-3.5" />
            Pipeline $0 Costo · Biblia de Historia + Continuidad Parte 1, 2, 3...
          </div>
          <h1 className="text-4xl font-extrabold tracking-tight text-white sm:text-6xl">
            Crea{' '}
            <span className="bg-gradient-to-r from-amber-400 to-orange-300 bg-clip-text text-transparent">
              Historias Serializadas
            </span>{' '}
            para TikTok en piloto automatico.
          </h1>
          <p className="mt-6 text-lg leading-relaxed text-slate-400">
            Escribe una premisa y StoryForge AI genera la Biblia de personajes, guion por escenas con
            cliffhanger, voz neural gratuita, visuales consistentes 9:16 y montaje final con subtitulos sincronizados.
          </p>
          <div className="mt-10 flex justify-center">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-7 py-3.5 text-base font-bold text-slate-950 shadow-xl shadow-amber-500/20 transition hover:bg-amber-400"
            >
              Crear Mi Primera Serie
              <ArrowRight className="h-5 w-5" />
            </Link>
          </div>
        </div>

        <div className="mt-24 grid gap-6 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-amber-500/15 text-amber-400">
              <BookOpen className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">1. Biblia y Continuidad</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Guarda rasgos fijos de personajes, escenarios y el cliffhanger final para lanzar la Parte 2, Parte 3 y mas sin perder coherencia.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-cyan-500/15 text-cyan-400">
              <Mic className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">2. Voz Neural + Visuales 9:16</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Locucion gratuita con Edge-TTS midiendo la duracion real de cada escena, y visuales generados con ancla fija de estilo y personajes.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
            <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400">
              <Film className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-bold text-white">3. Montaje Remotion 1080x1920</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Sincroniza movimiento de camara, transiciones, musica ambiental y subtitulos dinamicos en la zona segura de TikTok.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
