"""Configuracion centralizada del Worker de AdForge AI."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

# Cargar .env desde raiz o carpeta worker
load_dotenv(ROOT_DIR / ".env")
load_dotenv(BASE_DIR / ".env")


def _parse_bool(val: str | None, default: bool = False) -> bool:
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _parse_key_list(val: str | None) -> list[str]:
    if not val:
        return []
    return [k.strip() for k in val.split(",") if k.strip()]


LOCAL_TEST_MODE: bool = _parse_bool(os.getenv("LOCAL_TEST_MODE"), default=True)

# Directorios locales
TEST_INPUT_DIR = BASE_DIR / "test_input"
TEST_OUTPUT_DIR = BASE_DIR / "test_output"
WATCH_DIR = BASE_DIR / "watch"
CLIPS_IA_DIR = BASE_DIR / "clips_ia"
TMP_DIR = BASE_DIR / "tmp"
RENDERER_DIR = ROOT_DIR / "renderer"

for _d in (TEST_INPUT_DIR, TEST_OUTPUT_DIR, WATCH_DIR, CLIPS_IA_DIR, TMP_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Supabase
SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
SUPABASE_RAW_BUCKET: str = os.getenv("SUPABASE_RAW_BUCKET", "raw-uploads")
SUPABASE_OUTPUT_BUCKET: str = os.getenv("SUPABASE_OUTPUT_BUCKET", "creative-packs")

# Gemini
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Generacion de fondos (rotacion de keys)
CLOUDFLARE_ACCOUNT_ID: str = os.getenv("CLOUDFLARE_ACCOUNT_ID", "")
CLOUDFLARE_API_TOKENS: list[str] = _parse_key_list(os.getenv("CLOUDFLARE_API_TOKEN"))
HF_API_TOKENS: list[str] = _parse_key_list(os.getenv("HF_API_TOKEN"))

# Worker
REMBG_MODEL: str = os.getenv("REMBG_MODEL", "u2net")
POLL_INTERVAL_SECONDS: int = int(os.getenv("POLL_INTERVAL_SECONDS", "5"))
WEBHOOK_URL: str = os.getenv("WEBHOOK_URL", "")
