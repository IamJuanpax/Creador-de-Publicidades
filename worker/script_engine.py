"""Etapa 1: Guionista IA y Biblia de Historia para cortometrajes animados (narrador + accion)."""

import json
import logging
from typing import Any

from pydantic import BaseModel, Field

import config
from story_presets import get_visual_style

logger = logging.getLogger("adforge.script_engine")


class CharacterProfile(BaseModel):
    name: str = Field(description="Nombre del personaje")
    role: str = Field(description="Rol en la historia (protagonista, antagonista, aliado)")
    visual_traits: str = Field(
        description=(
            "Descripcion fisica INMUTABLE en ingles para consistencia 3D/visual: "
            "especie o tipo (ej. anthropomorphic muscular red apple / stylized 3D young man), "
            "ojos grandes expresivos, ropa/accesorios fijos"
        )
    )
    current_state: str = Field(description="Estado emocional/fisico actual del personaje")


class LocationProfile(BaseModel):
    name: str = Field(description="Nombre del lugar recurrente")
    visual_description: str = Field(
        description="Descripcion visual fija en ingles del entorno, colores, iluminacion y atmosfera"
    )


class StoryBible(BaseModel):
    world_rules: str = Field(description="Reglas del universo narrativo y tono")
    visual_aesthetic: str = Field(description="Estetica visual fija en ingles para toda la serie")
    characters: list[CharacterProfile] = Field(description="Personajes principales con rasgos visuales fijos")
    locations: list[LocationProfile] = Field(description="Locaciones clave con apariencia fija")


class SceneScript(BaseModel):
    scene_order: int = Field(description="Numero de escena empezando en 1")
    scene_type: str = Field(
        description=(
            "'narrator_cam' cuando el personaje habla directo a camara contando la historia, "
            "o 'story_action' cuando se ve lo que esta ocurriendo en la historia"
        )
    )
    character_emotion: str = Field(
        description="Emocion dominante: 'emocionado', 'sorprendido', 'picaro', 'asustado', 'decidido' o 'gracioso'"
    )
    narration_text: str = Field(
        description="Texto exacto hablado en primera persona o relato agil (8 a 18 palabras, ritmo rapido de TikTok)"
    )
    visual_prompt: str = Field(
        description=(
            "Prompt visual detallado en INGLES repitiendo rasgos fisicos de story_bible + pose/expresion + entorno. "
            "Si scene_type es 'narrator_cam', el personaje mira directo a camara gesticulando con boca abierta hablando; "
            "si es 'story_action', el personaje actua la escena en movimiento dinamico. SIN texto en imagen."
        )
    )
    camera_motion: str = Field(
        description="Movimiento de camara: 'zoom_in', 'zoom_out', 'pan_left', 'pan_right' o 'dramatic_push'"
    )
    transition: str = Field(description="Transicion de entrada: 'cut', 'flash' o 'whip'")
    estimated_duration_sec: float = Field(description="Duracion estimada en segundos (3.0 a 5.5)")
    reuse_scene_key: str = Field(
        default="",
        description="Clave corta opcional solo si la escena repite exactamente un plano fijo previo",
    )


class EpisodeScriptOutput(BaseModel):
    episode_title: str = Field(description="Titulo atractivo del episodio (ej. 'Parte 1: El Dia que Entre al Gym')")
    tiktok_title: str = Field(description="Titulo corto para portada")
    tiktok_caption: str = Field(description="Descripcion para TikTok invitando a comentar/seguir")
    tiktok_hashtags: list[str] = Field(description="5 a 7 hashtags relevantes")
    summary: str = Field(description="Resumen de lo ocurrido en este episodio para continuidad")
    next_episode_hook: str = Field(
        description="Estado exacto del cliffhanger final para arrancar el proximo episodio"
    )
    continuity_updates: list[str] = Field(
        description="Lista de cambios clave ocurridos en este episodio, ej: ['meta_nueva: competir en torneo']"
    )
    story_bible: StoryBible = Field(description="Biblia de historia creada o actualizada con continuidad")
    scenes: list[SceneScript] = Field(description="Lista ordenada de 7 a 9 escenas agiles (30 a 45 segundos totales)")


def _build_fallback_episode(
    series: dict[str, Any],
    episode_number: int,
    previous_episode: dict[str, Any] | None = None,
    premise_override: str | None = None,
) -> dict[str, Any]:
    """Genera un cortometraje animado de respaldo alternando narrador a camara y accion."""
    style = get_visual_style(series.get("visual_style"))
    title = series.get("title") or "Historia Animada"
    genre = series.get("genre") or "drama"
    premise = premise_override or series.get("premise") or "Un personaje decide cambiar su destino para siempre."
    existing_bible = series.get("story_bible") or {}

    if existing_bible and existing_bible.get("characters"):
        bible = existing_bible
    else:
        is_fruit = style.id == "pixar_fruits"
        char_traits = (
            "Pixar 3D animated anthropomorphic green apple character with big expressive glossy eyes, "
            "tiny headband, wearing a gray tank top and sneakers"
            if is_fruit
            else "Pixar 3D animated young man with messy brown hair, big expressive eyes, wearing a fitted dark hoodie and sneakers"
        )
        bible = {
            "world_rules": f"Cortometraje animado de {genre} contado en primera persona con humor y tension.",
            "visual_aesthetic": style.prompt_anchor,
            "characters": [
                {
                    "name": "Leo",
                    "role": "Protagonista",
                    "visual_traits": char_traits,
                    "current_state": "Motivado y contando su historia",
                }
            ],
            "locations": [
                {
                    "name": "Gimnasio Neon",
                    "visual_description": "Vibrant 3D animated modern gym with glowing orange rim lights, dumbbells and mirrors",
                }
            ],
        }

    char_desc = bible["characters"][0]["visual_traits"]
    loc_desc = bible["locations"][0]["visual_description"]
    prev_hook = (previous_episode or {}).get("next_episode_hook") or ""

    raw_scenes = [
        ("narrator_cam", "sorprendido", "No vas a creer lo que me paso cuando intente cambiar mi vida en un dia.",
         f"Close-up talking to camera, {char_desc}, expressive raised eyebrows, mouth open speaking, gesturing with hands in {loc_desc}", "dramatic_push", "cut"),
        ("story_action", "decidido", f"Todo empezo asi: {premise[:65]}.",
         f"Dynamic wide 3D action shot of {char_desc} standing determined at the entrance of {loc_desc}", "zoom_in", "whip"),
        ("narrator_cam", "gracioso", "Al principio todos se reian de mi, y siendo honesto, yo tampoco sabia que hacia.",
         f"Medium close-up talking directly to camera, {char_desc}, awkward funny grin, shrugging shoulders in {loc_desc}", "pan_right", "cut"),
        ("story_action", "emocionado", "Pero cada manana volvia con mas fuerza, hasta que algo inesperado cambio todo.",
         f"Energetic 3D action shot of {char_desc} lifting heavy weights with glowing sweat and determination in {loc_desc}", "dramatic_push", "flash"),
        ("narrator_cam", "picaro", "Lo mejor no fue el cambio fisico, sino lo que descubri justo cuando iba a rendirme.",
         f"Close-up talking to camera, {char_desc}, confident smirk, pointing finger at viewer in {loc_desc}", "zoom_out", "cut"),
        ("story_action", "sorprendido", "De repente aparecio alguien frente a mi con una propuesta que no esperaba.",
         f"Dramatic low-angle 3D scene of {char_desc} turning around shocked in bright rim light inside {loc_desc}", "dramatic_push", "flash"),
    ]

    if episode_number > 1 and prev_hook:
        raw_scenes[0] = (
            "narrator_cam",
            "sorprendido",
            f"Parte {episode_number}. Justo despues de eso: {prev_hook[:65]}",
            f"Close-up talking to camera, {char_desc}, intense wide eyes, gesturing excitedly in {loc_desc}",
            "dramatic_push",
            "cut",
        )

    scenes = [
        {
            "scene_order": i + 1,
            "scene_type": st,
            "character_emotion": emo,
            "narration_text": txt,
            "visual_prompt": vp,
            "camera_motion": cam,
            "transition": tr,
            "estimated_duration_sec": 4.2,
            "reuse_scene_key": "",
        }
        for i, (st, emo, txt, vp, cam, tr) in enumerate(raw_scenes)
    ]

    return {
        "episode_title": f"Parte {episode_number}: {title}",
        "tiktok_title": f"{title} — Parte {episode_number}",
        "tiktok_caption": f"Parte {episode_number} de {title}. ¿Que harias vos en su lugar? Comenta 'PARTE {episode_number + 1}'!",
        "tiktok_hashtags": ["#historiastiktok", "#animacion3d", f"#{genre}", "#storytime", f"#parte{episode_number}"],
        "summary": f"Episodio {episode_number} de {title}: {premise[:100]}",
        "next_episode_hook": "Alguien le ofrece un desafio imposible frente a todo el gimnasio.",
        "continuity_updates": [f"ultimo_episodio: {episode_number}", "protagonista: mas confiado"],
        "story_bible": bible,
        "scenes": scenes,
    }


def generate_episode_script(
    series: dict[str, Any],
    episode_number: int = 1,
    previous_episode: dict[str, Any] | None = None,
    premise_override: str | None = None,
    scene_count: int | None = None,
) -> dict[str, Any]:
    """Genera/actualiza la Story Bible y el guion animado (narrador + accion) del episodio."""
    target_scenes = scene_count or config.DEFAULT_SCENE_COUNT
    style = get_visual_style(series.get("visual_style"))

    if not config.GEMINI_API_KEY:
        if config.LOCAL_TEST_MODE:
            logger.warning("GEMINI_API_KEY no configurada. Usando guion animado local de respaldo.")
            return _build_fallback_episode(series, episode_number, previous_episode, premise_override)
        raise RuntimeError("GEMINI_API_KEY es obligatoria fuera de LOCAL_TEST_MODE.")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=config.GEMINI_API_KEY)

        existing_bible_json = json.dumps(series.get("story_bible") or {}, ensure_ascii=False)
        prev_context = "Este es el EPISODIO 1. Crea una Story Bible memorable."
        if episode_number > 1 and previous_episode:
            prev_context = (
                f"Este es el EPISODIO {episode_number} (continuacion directa del Episodio {episode_number - 1}).\n"
                f"- Resumen anterior: {previous_episode.get('summary', '')}\n"
                f"- Cliffhanger anterior: {previous_episode.get('next_episode_hook', '')}\n"
                f"- Cambios previos: {json.dumps(previous_episode.get('continuity_updates') or [], ensure_ascii=False)}\n"
                "Continua exactamente desde el cliffhanger anterior manteniendo 100% los rasgos fisicos."
            )

        style_instruction = (
            "IMPORTANTE: El estilo elegido es ANIMACION 3D ESTILO PIXAR / PERSONAJES O FRUTAS HUMANAS. "
            "Si la premisa habla de frutas, objetos o personas, disenalo como un cortometraje animado 3D vibrante estilo Pixar."
            if style.is_animated_3d
            else f"Estilo visual fijo: {style.prompt_anchor}"
        )

        prompt = (
            "Eres Director y Guionista de cortometrajes animados virales de TikTok (estilo las historias de frutas humanas "
            "o personajes 3D que cuentan su propia historia a camara mientras vemos lo que ocurre).\n\n"
            f"Serie: {series.get('title')}\n"
            f"Genero: {series.get('genre', 'drama')}\n"
            f"Premisa: {series.get('premise')}\n"
            f"Reglas de continuidad: {series.get('continuity_rules') or 'Mantener rostro, ropa y estetica fijos.'}\n"
            f"{style_instruction}\n"
            f"Story Bible actual: {existing_bible_json}\n"
            f"Direccion de este episodio: {premise_override or 'Avanzar la historia con humor, emocion y giro final.'}\n\n"
            f"{prev_context}\n\n"
            "REGLAS ESTRICTAS DE RITMO Y FORMATO:\n"
            f"1. Genera exactamente {target_scenes} escenas cortas y dinamicas (3 a 5s cada una).\n"
            "2. Alterna constantemente 'scene_type' entre:\n"
            "   - 'narrator_cam': El personaje protagonista mirando directo a camara, hablando y gesticulando (estilo storytime).\n"
            "   - 'story_action': Escena visual en movimiento donde SE VE lo que esta pasando en la historia.\n"
            "3. Narracion en primera persona en espanol natural, 8 a 18 palabras por escena, enganche brutal en Escena 1 y cliffhanger en la ultima.\n"
            "4. En cada 'visual_prompt' (en INGLES): repite los rasgos fijos del personaje de la story_bible. "
            "Para 'narrator_cam' especifica 'looking directly at camera, expressive face, mouth open speaking, gesturing'. "
            "Para 'story_action' especifica una accion dinamica y plano cinematografico.\n"
            "5. 'camera_motion': solo 'zoom_in', 'zoom_out', 'pan_left', 'pan_right' o 'dramatic_push'.\n"
            "6. 'transition': solo 'cut', 'flash' o 'whip'.\n"
        )

        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EpisodeScriptOutput,
                temperature=0.82,
            ),
        )

        data = json.loads(response.text.strip())
        validated = EpisodeScriptOutput.model_validate(data)
        return validated.model_dump()

    except Exception as exc:
        logger.error("Error generando guion con Gemini: %s", exc)
        if config.LOCAL_TEST_MODE:
            logger.warning("Recurriendo a guion local de respaldo tras error de Gemini.")
            return _build_fallback_episode(series, episode_number, previous_episode, premise_override)
        raise
