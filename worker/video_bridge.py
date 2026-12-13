"""Paso 3: Puente entre el Worker Python y el motor Remotion (/renderer)."""

import json
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Any

import config

logger = logging.getLogger("adforge.video_bridge")

COMPOSITIONS = [
    ("PromoFlash916", "video_1_promo_9x16.mp4"),
    ("LifestyleShowcase916", "video_2_lifestyle_9x16.mp4"),
    ("CarouselSquare11", "video_3_carousel_1x1.mp4"),
]


def _pick_audio_track(brand_tone: str) -> str:
    tone = (brand_tone or "").lower()
    if any(k in tone for k in ("athlet", "urgente", "promo", "energ", "flash", "deport")):
        candidate = "audio/energetico.wav"
    elif any(k in tone for k in ("urban", "street", "neon")):
        candidate = "audio/urbano.wav"
    elif any(k in tone for k in ("tech", "futur", "innov", "gadget", "digital", "cyber")):
        candidate = "audio/tech.wav"
    elif any(k in tone for k in ("daily", "minimal")):
        candidate = "audio/minimal.wav"
    else:
        candidate = "audio/elegante.wav"

    if (config.RENDERER_DIR / "public" / candidate).exists():
        return candidate

    # Fallback a cualquier pista existente en public/audio
    audio_dir = config.RENDERER_DIR / "public" / "audio"
    if audio_dir.exists():
        for ext in ("*.wav", "*.mp3"):
            files = list(audio_dir.glob(ext))
            if files:
                return f"audio/{files[0].name}"
    return ""


def _find_optional_ia_clip() -> Path | None:
    if not config.CLIPS_IA_DIR.exists():
        return None
    for ext in ("*.mp4", "*.webm", "*.mov"):
        clips = sorted(config.CLIPS_IA_DIR.glob(ext))
        if clips:
            return clips[0]
    return None


def render_videos(
    job_id: str,
    product_name: str,
    price_tag: str | None,
    brand_tone: str,
    strategy: dict[str, Any],
    cutout_path: Path,
    bg_paths: list[Path],
    work_dir: Path,
    logo_path: Path | None = None,
) -> list[Path]:
    """Prepara assets para Remotion, genera job_payload.json y renderiza los 3 videos."""
    public_job_dir = config.RENDERER_DIR / "public" / "job_assets" / job_id
    public_job_dir.mkdir(parents=True, exist_ok=True)

    rendered_videos: list[Path] = []
    try:
        # Copiar cutout y fondos a public/job_assets/<job_id>
        shutil.copy2(cutout_path, public_job_dir / "cutout.png")
        bg_rel_paths: list[str] = []
        for idx, bg in enumerate(bg_paths[:3]):
            dest_name = f"bg_{idx + 1}.png"
            shutil.copy2(bg, public_job_dir / dest_name)
            bg_rel_paths.append(f"job_assets/{job_id}/{dest_name}")

        logo_rel = ""
        if logo_path and logo_path.exists():
            shutil.copy2(logo_path, public_job_dir / "logo.png")
            logo_rel = f"job_assets/{job_id}/logo.png"

        ia_clip_rel = ""
        ia_clip = _find_optional_ia_clip()
        if ia_clip:
            shutil.copy2(ia_clip, public_job_dir / ia_clip.name)
            ia_clip_rel = f"job_assets/{job_id}/{ia_clip.name}"

        payload = {
            "productName": product_name,
            "priceTag": price_tag or "",
            "brandTone": brand_tone or "moderno",
            "dominantColors": strategy.get("dominant_colors") or ["#0F172A", "#6366F1", "#F8FAFC"],
            "angles": strategy.get("angles", [])[:3],
            "cutoutPath": f"job_assets/{job_id}/cutout.png",
            "backgroundPaths": bg_rel_paths,
            "logoPath": logo_rel,
            "audioTrack": _pick_audio_track(brand_tone),
            "iaClipPath": ia_clip_rel,
        }

        work_dir.mkdir(parents=True, exist_ok=True)
        payload_file = work_dir / "job_payload.json"
        payload_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        npx_bin = shutil.which("npx.cmd") or shutil.which("npx") or "npx"

        for comp_id, out_filename in COMPOSITIONS:
            out_path = work_dir / out_filename
            cmd = [
                npx_bin,
                "remotion",
                "render",
                "src/index.ts",
                comp_id,
                str(out_path),
                f"--props={payload_file}",
                "--log=error",
            ]
            logger.info("Renderizando %s -> %s", comp_id, out_filename)
            proc = subprocess.run(
                cmd,
                cwd=str(config.RENDERER_DIR),
                capture_output=True,
                text=True,
                timeout=300,
            )
            if proc.returncode != 0:
                logger.error("Remotion stderr (%s): %s", comp_id, proc.stderr[-800:])
                raise RuntimeError(f"Error renderizando {comp_id}: {proc.stderr[-300:]}")
            rendered_videos.append(out_path)
            logger.info("Video completado: %s", out_path.name)

    finally:
        shutil.rmtree(public_job_dir, ignore_errors=True)

    return rendered_videos
