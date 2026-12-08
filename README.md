# AdForge AI — Fabrica Automatizada de Creativos Publicitarios ($0 Cost Stack)

Plataforma SaaS / servicio productizado de costo operativo **$0** que transforma fotos crudas de productos en un **Pack de Creativos Publicitarios Listos para Pautar** (6 imagenes estaticas en 1:1 y 9:16 + 3 videos dinamicos 30fps + `copy_ads.txt` en un ZIP descargable).

## Arquitectura del Monorepo

```text
/
├── web/        # Next.js 14 (App Router, Tailwind CSS, Lucide, Supabase Realtime)
├── worker/     # Python 3.11+ (Gemini Vision/Copy, rembg, Pillow, Cloudflare/HF/Local fallback, ZIP)
├── renderer/   # Remotion (React + TypeScript + FFmpeg) con 3 plantillas 1080x1920 y 1080x1080
└── supabase/   # schema.sql para PostgreSQL + Storage buckets
```

## Configuracion Rapida (Windows PowerShell)

### 1. Variables de Entorno
Copia `.env.example` a `.env` en la raiz (para el Worker) y crea `web/.env.local` con `NEXT_PUBLIC_SUPABASE_URL` y `NEXT_PUBLIC_SUPABASE_ANON_KEY`.

### 2. Renderer (Remotion)
```powershell
cd renderer
npm install
```

### 3. Web Dashboard (Next.js)
```powershell
cd web
npm install
npm run dev
```

### 4. Worker Python (Modo Prueba Local sin Supabase)
```powershell
cd worker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Coloca una foto de producto en worker/test_input/
python main.py
```
Los resultados se guardan en `worker/test_output/`.
