"""Paso 4: Empaquetado ZIP, generacion de copy_ads.txt y sincronizacion con Supabase."""

import logging
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

import requests

import config

logger = logging.getLogger("adforge.storage_sync")


def _slugify(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip())
    return clean.strip("_") or "Producto"


def build_copy_ads_txt(
    product_name: str,
    price_tag: str | None,
    strategy: dict[str, Any],
    output_path: Path,
) -> Path:
    """Genera copy_ads.txt listo para copiar y pegar en Meta Ads Manager / TikTok Ads."""
    lines = [
        "======================================================================",
        f"ADFORGE AI — PACK DE COPY PUBLICITARIO: {product_name.upper()}",
        f"Categoria detectada: {strategy.get('product_category', 'N/A')}",
        f"Oferta / Precio: {price_tag or 'No especificado'}",
        f"Paleta sugerida: {', '.join(strategy.get('dominant_colors', []))}",
        "======================================================================",
        "",
    ]

    for idx, angle in enumerate(strategy.get("angles", []), start=1):
        lines.extend(
            [
                f"--- ANGULO {idx}: {angle.get('angle_type', 'Variante')} ---",
                f"TEMA VISUAL: {angle.get('theme_id', 'N/A')} | PUBLICO: {angle.get('audience_segment', 'General')}",
                f"CAMARA / COLOR: {angle.get('camera_spec', '')} [{angle.get('color_grade', '')}]",
                f"HOOK (Texto en pantalla / Titular): {angle.get('hook', '')}",
                f"TEXTO PRIMARIO (Meta Ads): {angle.get('hook', '')}. {angle.get('subheadline', '')}",
                f"DESCRIPCION: {angle.get('subheadline', '')}",
                f"CTA SUGERIDO: {angle.get('cta', '')}",
                "",
            ]
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def package_and_deliver(
    job_id: str,
    product_name: str,
    price_tag: str | None,
    strategy: dict[str, Any],
    image_paths: list[Path],
    video_paths: list[Path],
    work_dir: Path,
    supabase_client: Any | None = None,
) -> dict[str, str]:
    """Crea el ZIP final, lo guarda localmente o lo sube a Supabase y dispara webhook."""
    copy_file = build_copy_ads_txt(product_name, price_tag, strategy, work_dir / "copy_ads.txt")
    zip_name = f"Pack_Creativos_{_slugify(product_name)}.zip"
    zip_path = work_dir / zip_name

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(copy_file, arcname="copy_ads.txt")
        for img in image_paths:
            if img.exists():
                zf.write(img, arcname=f"imagenes/{img.name}")
        for vid in video_paths:
            if vid.exists():
                zf.write(vid, arcname=f"videos/{vid.name}")

    logger.info("ZIP creado: %s (%.2f MB)", zip_path.name, zip_path.stat().st_size / (1024 * 1024))

    if config.LOCAL_TEST_MODE or supabase_client is None:
        dest_dir = config.TEST_OUTPUT_DIR / f"{_slugify(product_name)}_{job_id[:8]}"
        dest_dir.mkdir(parents=True, exist_ok=True)
        final_zip = dest_dir / zip_name
        shutil.copy2(zip_path, final_zip)
        shutil.copy2(copy_file, dest_dir / "copy_ads.txt")
        for asset in [*image_paths, *video_paths]:
            if asset.exists():
                shutil.copy2(asset, dest_dir / asset.name)
        return {"zip_path": str(final_zip), "download_url": str(final_zip)}

    # Subida a Supabase Storage
    storage_key = f"{job_id}/{zip_name}"
    with open(zip_path, "rb") as f:
        supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).upload(
            path=storage_key,
            file=f,
            file_options={"content-type": "application/zip", "upsert": "true"},
        )

    signed = supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).create_signed_url(
        storage_key,
        expires_in=60 * 60 * 24 * 7,  # 7 dias
    )
    download_url = signed.get("signedURL") or signed.get("signedUrl") or ""

    supabase_client.table("render_jobs").update(
        {
            "status": "completed",
            "ai_strategy_json": strategy,
            "output_zip_url": download_url,
            "error_log": None,
        }
    ).eq("id", job_id).execute()

    if config.WEBHOOK_URL:
        try:
            requests.post(
                config.WEBHOOK_URL,
                json={
                    "job_id": job_id,
                    "product_name": product_name,
                    "status": "completed",
                    "output_zip_url": download_url,
                },
                timeout=10,
            )
        except Exception as exc:
            logger.warning("No se pudo enviar webhook: %s", exc)

    return {"zip_path": str(zip_path), "download_url": download_url}
