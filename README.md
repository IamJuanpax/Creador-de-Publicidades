# AdForge AI — Fábrica Automatizada de Creativos Publicitarios ($0 Cost Stack)

Plataforma SaaS / servicio productizado de costo operativo **$0** que transforma fotos crudas de productos en un **Pack de Creativos Publicitarios Listos para Pautar**:
- **6 imágenes estáticas** (`1080x1920` y `1080x1080`, versiones limpias y con tipografía/CTA).
- **3 videos dinámicos MP4** a 30fps (`PromoFlash916`, `LifestyleShowcase916`, `CarouselSquare11`) con animaciones `spring`, safe-zones de Reels/TikTok y música libre de derechos.
- **`copy_ads.txt`** con textos primarios, titulares y CTAs listos para Meta Ads Manager / TikTok Ads, todo empaquetado en `Pack_Creativos_<Producto>.zip`.

---

## Arquitectura del Monorepo

```text
/
├── web/        # Next.js 14 (App Router, Tailwind CSS, Lucide Icons, Supabase Realtime)
├── worker/     # Python 3.11+ (Orquestador: Gemini Vision/Copy, rembg, Pillow, Cloudflare/HF/Local, Remotion CLI, ZIP)
├── renderer/   # Remotion (React + TypeScript + Chromium Headless + FFmpeg)
└── supabase/   # schema.sql (tabla render_jobs, Realtime, RLS y buckets de Storage)
```

---

## Cómo funciona (Flujo End-to-End)

1. **Ingesta (`/web/app/dashboard`):** El usuario sube la foto cruda del producto (y logo opcional), ingresa nombre, precio/oferta, público y tono de marca. La web sube la imagen a Supabase Storage (`raw-uploads`) e inserta un registro `pending` en `render_jobs`.
2. **Estrategia y Copy (`worker/vision_copy.py`):** El Worker toma el job, envía la imagen a **Google Gemini** (`gemini-2.5-flash`) y obtiene un JSON estricto con categoría, paleta hex y 3 ángulos (Dolor/Solución, Oferta/Urgencia, Aspiracional/Lifestyle).
3. **Recorte y Composición (`worker/image_engine.py`):**
   - `rembg` recorta el producto preservando 100% de fidelidad (etiquetas y logos).
   - `BackgroundProvider` genera 3 fondos con fallback automático: **Cloudflare Workers AI** (`@cf/black-forest-labs/flux-1-schnell`) → **Hugging Face** (`FLUX.1-schnell`) → **Estudio local con Pillow/NumPy** (si no hay keys o se agota la cuota).
   - Compone sombras realistas y renderiza las 6 imágenes finales.
4. **Renderizado de Video (`worker/video_bridge.py` → `/renderer`):** Ejecuta `npx remotion render` para generar los 3 videos MP4 usando pistas de `renderer/public/audio/`.
5. **Empaquetado y Entrega (`worker/storage_sync.py`):** Crea el `.zip`, lo sube a Supabase Storage (`creative-packs`), genera la URL firmada de descarga y actualiza `render_jobs` a `completed`.

---

## Requisitos en una PC nueva

- **Node.js 20+** (incluye `npm` y `npx`)
- **Python 3.11 o 3.12** (`winget install Python.Python.3.11`)

---

## Credenciales necesarias (a configurar a mano)

> **Importante:** Los archivos `.env` y `web/.env.local` están en `.gitignore` y **no se suben a Git**. En una computadora nueva debes crearlos a mano.

### 1. Archivo `.env` en la raíz (para el Worker Python)
Copia `.env.example` a `.env` y completa:

| Variable | Obligatoria | Dónde se obtiene |
| :--- | :--- | :--- |
| `LOCAL_TEST_MODE` | Sí | `false` para modo SaaS con Supabase; `true` para probar offline leyendo `worker/test_input/` |
| `SUPABASE_URL` | En modo SaaS | Supabase → *Project Settings → Data API* (`https://<id>.supabase.co`, **sin** `/rest/v1/`) |
| `SUPABASE_SERVICE_ROLE_KEY` | En modo SaaS | Supabase → *Project Settings → API Keys → Secret key* (`sb_secret_...`) |
| `SUPABASE_ANON_KEY` | En modo SaaS | Supabase → *Project Settings → API Keys → Publishable key* (`sb_publishable_...`) |
| `GEMINI_API_KEY` | Sí (en SaaS) | [Google AI Studio](https://aistudio.google.com) → *Get API key* |
| `CLOUDFLARE_ACCOUNT_ID` | Opcional | URL del dashboard de Cloudflare (`dash.cloudflare.com/<ACCOUNT_ID>/home`) |
| `CLOUDFLARE_API_TOKEN` | Opcional | Cloudflare → *My Profile → API Tokens → Create Token* (permiso *Workers AI*) |
| `HF_API_TOKEN` | Opcional | [Hugging Face Tokens](https://huggingface.co/settings/tokens) (permiso *Read / Inference*) |

### 2. Archivo `web/.env.local` (para el Frontend Next.js)
```env
NEXT_PUBLIC_SUPABASE_URL=https://<id>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=sb_publishable_...
```

### 3. Base de datos Supabase (una sola vez por proyecto)
En Supabase → **SQL Editor**, ejecuta el contenido de `supabase/schema.sql`.

---

## Instalación y Ejecución (Windows PowerShell)

### 1. Instalar dependencias de `renderer` y `web`
```powershell
npm --prefix renderer install
cd renderer; npx remotion browser ensure; cd ..
npm --prefix web install
```

### 2. Instalar dependencias de `worker`
```powershell
cd worker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

### 3. Ejecutar el sistema
- **Terminal 1 (Frontend):**
  ```powershell
  npm --prefix web run dev
  ```
  Abrir `http://localhost:3000/dashboard`.

- **Terminal 2 (Worker):**
  ```powershell
  cd worker
  .\.venv\Scripts\Activate.ps1
  python main.py
  ```
