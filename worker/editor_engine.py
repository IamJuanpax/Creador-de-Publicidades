"""Etapa 4: Ensamblaje y renderizado automatico 9:16 con Remotion (StoryEpisode916)."""

import json
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Any

import config
from story_presets import get_visual_style

logger = logging.getLogger("adforge.editor_engine")

FPS = 30
OUTRO_FRAMES = 60  # 2 segundos de cierre / cliffhanger


def _resolve_music_track(visual_style: str) -> str:
    style = get_visual_style(visual_style)
    candidate = style.audio_track
    if (config.RENDERER_DIR / "public" / candidate).exists():
        return candidate
    audio_dir = config.RENDERER_DIR / "public" / "audio"
    if audio_dir.exists():
        for ext in ("*.wav", "*.mp3"):
            files = list(audio_dir.glob(ext))
            if files:
                return f"audio/{files[0].name}"
    return ""


def render_story_episode(
    episode_id: str,
    series_title: str,
    episode_number: int,
    episode_title: str,
    visual_style: str,
    next_episode_hook: str,
    scenes: list[dict[str, Any]],
    work_dir: Path,
) -> Path:
    """Prepara assets por escena, escribe episode_payload.json y renderiza el MP4 1080x1920."""
    public_ep_dir = config.RENDERER_DIR / "public" / "story_assets" / episode_id
    public_ep_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    style = get_visual_style(visual_style)
    out_video = work_dir / f"episodio_{episode_number:02d}.mp4"

    try:
        scene_payloads: list[dict[str, Any]] = []
        total_frames = 0

        for idx, scene in enumerate(scenes, start=1):
            order = int(scene.get("scene_order") or idx)
            vis_src = Path(scene["visual_local_path"])
            aud_src = Path(scene["audio_local_path"])

            vis_name = f"scene_{order:02d}{vis_src.suffix.lower()}"
            aud_name = f"scene_{order:02d}{aud_src.suffix.lower()}"
            shutil.copy2(vis_src, public_ep_dir / vis_name)
            shutil.copy2(aud_src, public_ep_dir / aud_name)

            dur_sec = float(scene.get("actual_duration_sec") or scene.get("estimated_duration_sec") or 4.5)
            dur_frames = max(60, int(round(dur_sec * FPS)))
            total_frames += dur_frames

            scene_payloads.append(
                {
                    "sceneOrder": order,
                    "sceneType": scene.get("scene_type") or "story_action",
                    "characterEmotion": scene.get("character_emotion") or "emocionado",
                    "visualPath": f"story_assets/{episode_id}/{vis_name}",
                    "audioPath": f"story_assets/{episode_id}/{aud_name}",
                    "durationInFrames": dur_frames,
                    "cameraMotion": scene.get("camera_motion") or "zoom_in",
                    "transition": scene.get("transition") or "cut",
                    "subtitles": scene.get("subtitles") or [],
                    "speechEnvelope": scene.get("speech_envelope") or [],
                }
            )

        payload = {
            "seriesTitle": series_title,
            "episodeNumber": episode_number,
            "episodeTitle": episode_title or f"Parte {episode_number}",
            "colorGrade": style.color_grade,
            "accentColor": style.palette[1],
            "bgMusicTrack": _resolve_music_track(visual_style),
            "nextEpisodeHook": next_episode_hook or f"Comenta 'PARTE {episode_number + 1}' para continuar",
            "totalFrames": total_frames + OUTRO_FRAMES,
            "scenes": scene_payloads,
        }

        payload_file = (work_dir / "episode_payload.json").resolve()
        out_video = out_video.resolve()
        payload_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        npx_bin = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
        cmd = [
            npx_bin,
            "remotion",
            "render",
            "src/index.ts",
            "StoryEpisode916",
            str(out_video),
            f"--props={payload_file}",
            "--log=error",
        ]

        logger.info("Renderizando StoryEpisode916 (%d frames / %.1fs)...", payload["totalFrames"], payload["totalFrames"] / FPS)
        proc = subprocess.run(
            cmd,
            cwd=str(config.RENDERER_DIR),
            capture_output=True,
            text=True,
            timeout=480,
        )
        if proc.returncode != 0:
            logger.error("Remotion stderr: %s", proc.stderr[-800:])
            raise RuntimeError(f"Error renderizando StoryEpisode916: {proc.stderr[-300:]}")

        logger.info("Episodio renderizado: %s (%.2f MB)", out_video.name, out_video.stat().st_size / (1024 * 1024))
        return out_video

    finally:
        shutil.rmtree(public_ep_dir, ignore_errors=True)
