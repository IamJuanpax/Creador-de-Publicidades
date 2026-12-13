# StoryForge AI — Generador Automatizado de Historias Serializadas para TikTok (9:16)

Pipeline automatizado de costo **$0** que genera series verticales para TikTok con **Biblia de Historia**, **continuidad entre episodios (Parte 1, Parte 2, ...)**, voz en off neural (`edge-tts`), visuales consistentes (`Cloudflare Workers AI` / `Hugging Face` / fallback local) y montaje vertical `1080x1920` con subtítulos sincronizados en **Remotion**.

## Arquitectura del Monorepo

```text
/
├── web/        # Next.js 14 (Dashboard de Series, Biblia, Editor de Guion/Prompts, Progreso en vivo)
├── worker/     # Python 3.11+ (script_engine, voice_engine, visual_engine, editor_engine, storage_sync)
├── renderer/   # Remotion (StoryEpisode916: 1080x1920 30fps, movimiento de camara, subtitulos TikTok safe-zone)
└── supabase/   # schema.sql (tablas series, episodes, scenes + Realtime + buckets story-assets/story-outputs)
```

## Pipeline por Etapas
1. **Guion (`worker/script_engine.py`):** Crea o actualiza `story_bible` (personajes, locaciones, estética) y genera 6–8 escenas con hook inicial de 2–3s y cliffhanger final.
2. **Voz (`worker/voice_engine.py`):** Genera audio por escena con `edge-tts` (gratis) o fallback local, mide duración real y calcula subtítulos sincronizados.
3. **Visuales (`worker/visual_engine.py`):** Genera imágenes `1080x1920` inyectando los rasgos fijos de la `story_bible`, con caché de reutilización por serie y fallback automático.
4. **Edición (`worker/editor_engine.py` → `renderer/src/compositions/StoryEpisode916.tsx`):** Ensambla cada escena a su duración exacta, aplica cámara/transiciones, música de fondo suave y subtítulos en zona segura.
5. **Entrega (`worker/storage_sync.py`):** Exporta `.mp4`, `tiktok_post.txt`, `continuity_state.json` y `Episodio_XX_<Serie>.zip`.

## Puesta en Marcha (Windows PowerShell)

1. **Base de datos Supabase:** Ejecuta `supabase/schema.sql` en el SQL Editor de Supabase.
2. **Dependencias del Worker:**
   ```powershell
   .\worker\.venv\Scripts\pip.exe install -r worker\requirements.txt
   ```
3. **Terminal 1 — Web (`Next.js`):**
   ```powershell
   npm --prefix web run dev
   ```
   Abrir `http://localhost:3000/dashboard`.
4. **Terminal 2 — Worker (`Python`):**
   ```powershell
   cd worker
   .\.venv\Scripts\python.exe main.py
   ```
