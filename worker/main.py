"""Orquestador principal del Worker de StoryForge AI (Polling Supabase o LOCAL_TEST_MODE)."""

import json
import logging
import shutil
import time
import uuid
from typing import Any

import config
from editor_engine import render_story_episode
from script_engine import generate_episode_script
from storage_sync import package_and_sync_episode
from visual_engine import generate_scene_visuals
from voice_engine import generate_scene_voices

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("adforge.worker")


def _update_episode_status(supabase_client: Any | None, episode_id: str, status: str, extra: dict[str, Any] | None = None) -> None:
    if supabase_client is None:
        return
    payload = {"status": status, **(extra or {})}
    supabase_client.table("episodes").update(payload).eq("id", episode_id).execute()


def _run_render_stages(
    series: dict[str, Any],
    episode: dict[str, Any],
    script_data: dict[str, Any],
    scenes: list[dict[str, Any]],
    supabase_client: Any | None = None,
) -> dict[str, str]:
    """Ejecuta Etapas 2 -> 3 -> 4 -> 5 (Voz -> Visuales -> Edicion -> Entrega)."""
    episode_id = str(episode["id"])
    ep_num = int(episode.get("episode_number") or 1)
    work_dir = config.TMP_DIR / episode_id
    work_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    try:
        # Etapa 2: Voz en off y tiempos reales
        _update_episode_status(supabase_client, episode_id, "voicing")
        scenes_with_voice = generate_scene_voices(
            scenes=scenes,
            work_dir=work_dir / "audio",
            voice_id=episode.get("voice_id") or config.DEFAULT_VOICE,
        )

        # Persistir duracion real en tabla scenes si hay Supabase
        if supabase_client is not None:
            for sc in scenes_with_voice:
                if sc.get("id"):
                    supabase_client.table("scenes").update(
                        {"actual_duration_sec": sc["actual_duration_sec"]}
                    ).eq("id", sc["id"]).execute()

        # Etapa 3: Visuales 9:16 consistentes con Story Bible
        _update_episode_status(supabase_client, episode_id, "visuals")
        story_bible = script_data.get("story_bible") or series.get("story_bible") or {}
        scenes_with_visuals = generate_scene_visuals(
            series_id=str(series["id"]),
            visual_style=series.get("visual_style") or "cinematic_dark",
            story_bible=story_bible,
            scenes=scenes_with_voice,
            work_dir=work_dir / "visuals",
        )

        # Etapa 4: Edicion y montaje automatico Remotion (1080x1920)
        _update_episode_status(supabase_client, episode_id, "editing")
        video_path = render_story_episode(
            episode_id=episode_id,
            series_title=series.get("title") or "Historia",
            episode_number=ep_num,
            episode_title=episode.get("title") or script_data.get("episode_title") or f"Parte {ep_num}",
            visual_style=series.get("visual_style") or "cinematic_dark",
            next_episode_hook=episode.get("next_episode_hook") or script_data.get("next_episode_hook") or "",
            scenes=scenes_with_visuals,
            work_dir=work_dir / "render",
        )

        # Etapa 5: Empaquetado y entrega
        delivery = package_and_sync_episode(
            series=series,
            episode_id=episode_id,
            episode_number=ep_num,
            script_data=script_data,
            scenes=scenes_with_visuals,
            video_path=video_path,
            work_dir=work_dir,
            supabase_client=supabase_client,
        )
        logger.info("[%s] Episodio %d completado en %.1fs -> %s", episode_id[:8], ep_num, time.perf_counter() - t0, delivery["video_url"])
        return delivery

    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def process_supabase_episode(supabase: Any, episode: dict[str, Any]) -> None:
    """Procesa un episodio pendiente de guion (`pending_script`) o pendiente de render (`pending_render`)."""
    ep_id = str(episode["id"])
    status = episode["status"]

    try:
        series_res = supabase.table("series").select("*").eq("id", episode["series_id"]).single().execute()
        series = series_res.data

        if status == "pending_script":
            logger.info("[%s] Generando guion y Biblia para '%s' (Parte %s)", ep_id[:8], series["title"], episode["episode_number"])
            _update_episode_status(supabase, ep_id, "scripting")

            prev_ep = None
            if episode.get("previous_episode_id"):
                prev_res = supabase.table("episodes").select("*").eq("id", episode["previous_episode_id"]).single().execute()
                prev_ep = prev_res.data

            script_data = generate_episode_script(
                series=series,
                episode_number=int(episode["episode_number"]),
                previous_episode=prev_ep,
                premise_override=episode.get("premise_override"),
            )

            # Guardar Biblia actualizada en la serie
            supabase.table("series").update(
                {"story_bible": script_data["story_bible"]}
            ).eq("id", series["id"]).execute()
            series["story_bible"] = script_data["story_bible"]

            # Guardar guion y continuidad en episodio
            ep_updates = {
                "title": script_data["episode_title"],
                "summary": script_data["summary"],
                "next_episode_hook": script_data["next_episode_hook"],
                "continuity_updates": script_data["continuity_updates"],
                "script_json": script_data,
            }
            supabase.table("episodes").update(ep_updates).eq("id", ep_id).execute()
            episode.update(ep_updates)

            # Limpiar escenas previas (si reintento) e insertar nuevas escenas
            supabase.table("scenes").delete().eq("episode_id", ep_id).execute()
            scene_rows = [
                {
                    "episode_id": ep_id,
                    "scene_order": sc["scene_order"],
                    "narration_text": sc["narration_text"],
                    "visual_prompt": sc["visual_prompt"],
                    "camera_motion": sc.get("camera_motion", "zoom_in"),
                    "transition": sc.get("transition", "cut"),
                    "estimated_duration_sec": sc.get("estimated_duration_sec", 5.0),
                    "reuse_scene_key": sc.get("reuse_scene_key") or None,
                }
                for sc in script_data["scenes"]
            ]
            inserted = supabase.table("scenes").insert(scene_rows).execute()
            db_scenes = inserted.data or scene_rows
            # Conservar scene_type y character_emotion del guion en memoria
            for idx, sc in enumerate(db_scenes):
                if idx < len(script_data["scenes"]):
                    sc["scene_type"] = script_data["scenes"][idx].get("scene_type", "story_action")
                    sc["character_emotion"] = script_data["scenes"][idx].get("character_emotion", "emocionado")
            scenes = db_scenes

            if not episode.get("auto_render", True):
                _update_episode_status(supabase, ep_id, "awaiting_review")
                logger.info("[%s] Guion listo. En pausa (`awaiting_review`) esperando aprobacion en el Dashboard.", ep_id[:8])
                return

            _run_render_stages(series, episode, script_data, scenes, supabase_client=supabase)

        elif status == "pending_render":
            logger.info("[%s] Reanudando render aprobado para '%s' (Parte %s)", ep_id[:8], series["title"], episode["episode_number"])
            scenes_res = (
                supabase.table("scenes")
                .select("*")
                .eq("episode_id", ep_id)
                .order("scene_order", desc=False)
                .execute()
            )
            scenes = scenes_res.data or []
            if not scenes:
                raise RuntimeError("No hay escenas cargadas para renderizar este episodio.")

            script_data = episode.get("script_json") or {}
            script_data["story_bible"] = series.get("story_bible") or script_data.get("story_bible") or {}
            script_scenes = script_data.get("scenes") or []
            for idx, sc in enumerate(scenes):
                if idx < len(script_scenes):
                    sc["scene_type"] = script_scenes[idx].get("scene_type", "story_action")
                    sc["character_emotion"] = script_scenes[idx].get("character_emotion", "emocionado")
            _run_render_stages(series, episode, script_data, scenes, supabase_client=supabase)

    except Exception as exc:
        logger.exception("[%s] Error procesando episodio: %s", ep_id[:8], exc)
        try:
            _update_episode_status(supabase, ep_id, "failed", {"error_log": str(exc)[:1500]})
        except Exception as db_exc:
            logger.error("No se pudo guardar error_log en Supabase: %s", db_exc)


def run_local_test_mode() -> None:
    """Ejecuta un episodio completo localmente leyendo worker/test_input/story_seed.json (sin Supabase)."""
    seed_file = config.TEST_INPUT_DIR / "story_seed.json"
    if seed_file.exists():
        seed = json.loads(seed_file.read_text(encoding="utf-8"))
    else:
        seed = {
            "title": "La Senal del Subsuelo",
            "genre": "suspenso",
            "visual_style": "cinematic_dark",
            "premise": "Un guardia nocturno de una estacion abandonada escucha su nombre por una radio desconectada.",
            "continuity_rules": "Mantener atmosfera fria nocturna, linterna de bronce y campera azul oscura.",
            "voice_id": config.DEFAULT_VOICE,
            "episode_number": 1,
        }
        seed_file.write_text(json.dumps(seed, ensure_ascii=False, indent=2), encoding="utf-8")

    series = {
        "id": seed.get("series_id", "local-series-01"),
        "title": seed["title"],
        "genre": seed.get("genre", "suspenso"),
        "visual_style": seed.get("visual_style", "cinematic_dark"),
        "premise": seed["premise"],
        "continuity_rules": seed.get("continuity_rules", ""),
        "story_bible": seed.get("story_bible") or {},
    }
    ep_num = int(seed.get("episode_number", 1))
    prev_ep = seed.get("previous_episode")

    logger.info("LOCAL_TEST_MODE=True | Generando '%s' (Parte %d)", series["title"], ep_num)
    script_data = generate_episode_script(series, episode_number=ep_num, previous_episode=prev_ep)
    series["story_bible"] = script_data["story_bible"]

    episode = {
        "id": str(uuid.uuid4()),
        "episode_number": ep_num,
        "title": script_data["episode_title"],
        "next_episode_hook": script_data["next_episode_hook"],
        "voice_id": seed.get("voice_id") or config.DEFAULT_VOICE,
    }
    _run_render_stages(series, episode, script_data, script_data["scenes"], supabase_client=None)


def run_supabase_polling() -> None:
    """Loop de polling a Supabase buscando episodios en `pending_script` o `pending_render`."""
    if not config.SUPABASE_URL or not config.SUPABASE_SERVICE_ROLE_KEY:
        raise RuntimeError("Faltan SUPABASE_URL o SUPABASE_SERVICE_ROLE_KEY para modo produccion.")

    from supabase import create_client

    supabase = create_client(config.SUPABASE_URL, config.SUPABASE_SERVICE_ROLE_KEY)
    logger.info("StoryForge Worker conectado a Supabase. Esperando episodios pendientes...")

    while True:
        try:
            res = (
                supabase.table("episodes")
                .select("*")
                .in_("status", ["pending_script", "pending_render"])
                .order("created_at", desc=False)
                .limit(1)
                .execute()
            )
            rows = res.data or []
            if rows:
                process_supabase_episode(supabase, rows[0])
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
