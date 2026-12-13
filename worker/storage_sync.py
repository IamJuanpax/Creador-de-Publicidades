"""Etapa 5: Exportacion de metadata TikTok, estado de continuidad, ZIP y sincronizacion Supabase."""

import json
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
    return clean.strip("_") or "Historia"


def build_tiktok_post_txt(
    series_title: str,
    episode_number: int,
    script_data: dict[str, Any],
    scenes: list[dict[str, Any]],
    output_path: Path,
) -> Path:
    hashtags = " ".join(
        h if str(h).startswith("#") else f"#{h}"
        for h in (script_data.get("tiktok_hashtags") or ["#historiastiktok", "#suspenso"])
    )
    lines = [
        "======================================================================",
        f"STORYFORGE AI — {series_title.upper()} (PARTE {episode_number})",
        "======================================================================",
        f"TITULO EPISODIO: {script_data.get('episode_title', f'Parte {episode_number}')}",
        f"TITULO TIKTOK:   {script_data.get('tiktok_title', series_title)}",
        "",
        "--- CAPTION LISTO PARA TIKTOK ---",
        script_data.get("tiktok_caption", ""),
        hashtags,
        "",
        "--- CONTINUIDAD PARA PROXIMO EPISODIO ---",
        f"RESUMEN: {script_data.get('summary', '')}",
        f"CLIFFHANGER / HOOK SIGUIENTE: {script_data.get('next_episode_hook', '')}",
        "",
        "--- GUION POR ESCENAS ---",
    ]
    for s in scenes:
        lines.append(
            f"[Escena {s.get('scene_order')}] ({s.get('actual_duration_sec', s.get('estimated_duration_sec', 0))}s) "
            f"{s.get('narration_text', '')}"
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def package_and_sync_episode(
    series: dict[str, Any],
    episode_id: str,
    episode_number: int,
    script_data: dict[str, Any],
    scenes: list[dict[str, Any]],
    video_path: Path,
    work_dir: Path,
    supabase_client: Any | None = None,
) -> dict[str, str]:
    """Empaqueta MP4 + tiktok_post.txt + continuity_state.json y sube resultados."""
    series_title = series.get("title") or "Serie"
    slug = _slugify(series_title)

    post_txt = build_tiktok_post_txt(series_title, episode_number, script_data, scenes, work_dir / "tiktok_post.txt")

    continuity_state = {
        "series_id": str(series.get("id", "")),
        "series_title": series_title,
        "last_episode_number": episode_number,
        "summary": script_data.get("summary", ""),
        "next_episode_hook": script_data.get("next_episode_hook", ""),
        "continuity_updates": script_data.get("continuity_updates", {}),
        "story_bible": script_data.get("story_bible", series.get("story_bible", {})),
    }
    cont_file = work_dir / "continuity_state.json"
    cont_file.write_text(json.dumps(continuity_state, ensure_ascii=False, indent=2), encoding="utf-8")

    zip_name = f"Episodio_{episode_number:02d}_{slug}.zip"
    zip_path = work_dir / zip_name
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(video_path, arcname=f"Episodio_{episode_number:02d}_{slug}.mp4")
        zf.write(post_txt, arcname="tiktok_post.txt")
        zf.write(cont_file, arcname="continuity_state.json")

    if config.LOCAL_TEST_MODE or supabase_client is None:
        dest_dir = config.TEST_OUTPUT_DIR / f"{slug}_ep{episode_number:02d}_{episode_id[:6]}"
        dest_dir.mkdir(parents=True, exist_ok=True)
        final_mp4 = dest_dir / f"Episodio_{episode_number:02d}_{slug}.mp4"
        final_zip = dest_dir / zip_name
        shutil.copy2(video_path, final_mp4)
        shutil.copy2(zip_path, final_zip)
        shutil.copy2(post_txt, dest_dir / "tiktok_post.txt")
        shutil.copy2(cont_file, dest_dir / "continuity_state.json")
        # Guardar memoria local para poder encadenar Parte 2 en LOCAL_TEST_MODE
        (config.TEST_OUTPUT_DIR / f"{slug}_continuity.json").write_text(
            json.dumps(continuity_state, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return {"video_url": str(final_mp4), "pack_url": str(final_zip)}

    # Subida a Supabase Storage (bucket publico story-outputs)
    vid_key = f"{series['id']}/ep_{episode_number:02d}_{episode_id[:8]}.mp4"
    zip_key = f"{series['id']}/{zip_name}"

    with open(video_path, "rb") as vf:
        supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).upload(
            path=vid_key,
            file=vf,
            file_options={"content-type": "video/mp4", "upsert": "true"},
        )
    with open(zip_path, "rb") as zf:
        supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).upload(
            path=zip_key,
            file=zf,
            file_options={"content-type": "application/zip", "upsert": "true"},
        )

    video_url = supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).get_public_url(vid_key)
    pack_url = supabase_client.storage.from_(config.SUPABASE_OUTPUT_BUCKET).get_public_url(zip_key)

    supabase_client.table("episodes").update(
        {
            "status": "completed",
            "output_video_url": video_url,
            "output_pack_url": pack_url,
            "error_log": None,
        }
    ).eq("id", episode_id).execute()

    if config.WEBHOOK_URL:
        try:
            requests.post(
                config.WEBHOOK_URL,
                json={
                    "series_title": series_title,
                    "episode_id": episode_id,
                    "episode_number": episode_number,
                    "status": "completed",
                    "output_video_url": video_url,
                    "output_pack_url": pack_url,
                },
                timeout=10,
            )
        except Exception as exc:
            logger.warning("No se pudo enviar webhook: %s", exc)

    return {"video_url": video_url, "pack_url": pack_url}
