"""Orquestador principal del Worker de AdForge AI (Polling Supabase o LOCAL_TEST_MODE)."""

import json
import logging
import shutil
import time
import uuid
from pathlib import Path
from typing import Any

import requests

import config
from image_engine import extract_cutout, generate_creative_images
from storage_sync import package_and_deliver
from video_bridge import render_videos
from vision_copy import analyze_product_and_generate_copy

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("adforge.worker")

SUPPORTED_IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def _download_file(url: str, dest: Path) -> Path:
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def process_job(job: dict[str, Any], supabase_client: Any | None = None) -> dict[str, str]:
    """Ejecuta el pipeline completo E2E para un job."""
    job_id = str(job["id"])
    product_name = job.get("product_name") or "Producto"
    price_tag = job.get("price_tag")
    target_audience = job.get("target_audience")
    brand_tone = job.get("brand_tone") or "moderno"

    work_dir = config.TMP_DIR / job_id
    work_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()

    try:
        logger.info("[%s] Iniciando procesamiento para '%s'", job_id[:8], product_name)

        # Obtener imagen cruda
        raw_source = job["raw_image_url"]
        if str(raw_source).startswith(("http://", "https://")):
            raw_image_path = _download_file(raw_source, work_dir / "raw_product.png")
        else:
            raw_image_path = Path(raw_source)

        logo_path: Path | None = None
        logo_source = job.get("logo_url")
        if logo_source:
            if str(logo_source).startswith(("http://", "https://")):
                logo_path = _download_file(logo_source, work_dir / "logo.png")
            elif Path(logo_source).exists():
                logo_path = Path(logo_source)

        # Paso 1: Vision & Copywriting
        strategy = analyze_product_and_generate_copy(
            image_path=raw_image_path,
            product_name=product_name,
            price_tag=price_tag,
            target_audience=target_audience,
            brand_tone=brand_tone,
        )

        # Paso 2: Segmentacion y Composicion Fotografica
        cutout_path = extract_cutout(raw_image_path, work_dir / "cutout.png")
        img_result = generate_creative_images(
            cutout_path=cutout_path,
            strategy=strategy,
            work_dir=work_dir / "images",
            price_tag=price_tag,
            logo_path=logo_path,
        )

        # Paso 3: Renderizado de Video Programatico (Remotion)
        video_paths = render_videos(
            job_id=job_id,
            product_name=product_name,
            price_tag=price_tag,
            brand_tone=brand_tone,
            strategy=strategy,
            cutout_path=cutout_path,
            bg_paths=img_result["backgrounds"],
            work_dir=work_dir / "videos",
            logo_path=logo_path,
        )

        # Paso 4: Empaquetado y Entrega
        delivery = package_and_deliver(
            job_id=job_id,
            product_name=product_name,
            price_tag=price_tag,
            strategy=strategy,
            image_paths=img_result["images"],
            video_paths=video_paths,
            work_dir=work_dir,
            supabase_client=supabase_client,
        )

        elapsed = time.perf_counter() - t_start
        logger.info("[%s] Job completado en %.1fs -> %s", job_id[:8], elapsed, delivery["zip_path"])
        return delivery

    except Exception as exc:
        logger.exception("[%s] Error procesando job: %s", job_id[:8], exc)
        if supabase_client is not None:
            try:
                supabase_client.table("render_jobs").update(
                    {"status": "failed", "error_log": str(exc)[:1500]}
                ).eq("id", job_id).execute()
            except Exception as db_exc:
                logger.error("No se pudo actualizar error_log en Supabase: %s", db_exc)
        raise
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def run_local_test_mode() -> None:
    """Procesa todas las imagenes en worker/test_input sin depender de Supabase."""
    logger.info("Ejecutando en LOCAL_TEST_MODE=True. Escaneando: %s", config.TEST_INPUT_DIR)
    images = [
        p
        for p in sorted(config.TEST_INPUT_DIR.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED_IMAGE_EXTS
    ]

    if not images:
        logger.warning(
            "No se encontraron imagenes en %s. Coloca una foto (.jpg/.png) y vuelve a ejecutar.",
            config.TEST_INPUT_DIR,
        )
        return

    for img_path in images:
        meta_file = img_path.with_suffix(".json")
        if not meta_file.exists():
            meta_file = config.TEST_INPUT_DIR / "metadata.json"

        meta: dict[str, Any] = {}
        if meta_file.exists():
            meta = json.loads(meta_file.read_text(encoding="utf-8"))

        job = {
            "id": str(uuid.uuid4()),
            "client_name": meta.get("client_name", "Cliente Demo"),
            "product_name": meta.get("product_name", img_path.stem.replace("_", " ").title()),
            "price_tag": meta.get("price_tag", "$29.990"),
            "target_audience": meta.get("target_audience", "Compradores online 20-45 anos"),
            "brand_tone": meta.get("brand_tone", "moderno"),
            "raw_image_url": str(img_path),
            "logo_url": meta.get("logo_url"),
        }
        process_job(job, supabase_client=None)


def run_supabase_polling() -> None:
    """Loop infinito de polling a Supabase tabla `render_jobs`."""
    if not config.SUPABASE_URL or not config.SUPABASE_SERVICE_ROLE_KEY:
        raise RuntimeError("Faltan SUPABASE_URL o SUPABASE_SERVICE_ROLE_KEY para modo produccion.")

    from supabase import create_client

    supabase = create_client(config.SUPABASE_URL, config.SUPABASE_SERVICE_ROLE_KEY)
    logger.info("Worker conectado a Supabase. Esperando jobs pendientes...")

    while True:
        try:
            res = (
                supabase.table("render_jobs")
                .select("*")
                .eq("status", "pending")
                .order("created_at", desc=False)
                .limit(1)
                .execute()
            )
            rows = res.data or []
            if rows:
                job = rows[0]
                supabase.table("render_jobs").update({"status": "processing"}).eq("id", job["id"]).execute()
                try:
                    process_job(job, supabase_client=supabase)
                except Exception:
                    pass  # Ya registrado en error_log dentro de process_job
            else:
                time.sleep(config.POLL_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            logger.info("Worker detenido por el usuario.")
            break
        except Exception as exc:
            logger.error("Error en ciclo de polling: %s", exc)
            time.sleep(config.POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    if config.LOCAL_TEST_MODE:
        run_local_test_mode()
    else:
        run_supabase_polling()
