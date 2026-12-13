"""Etapa 1: Guionista IA y Biblia de Historia con continuidad entre episodios."""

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
            "Descripcion fisica INMUTABLE en ingles para consistencia de imagen: "
            "edad, cabello, rostro, ropa fija, accesorios clave"
        )
    )
    current_state: str = Field(description="Estado emocional/fisico actual del personaje")


class LocationProfile(BaseModel):
    name: str = Field(description="Nombre del lugar recurrente")
    visual_description: str = Field(
        description="Descripcion visual fija en ingles del entorno, arquitectura, iluminacion y atmosfera"
    )


class StoryBible(BaseModel):
    world_rules: str = Field(description="Reglas del universo narrativo y tono")
    visual_aesthetic: str = Field(description="Estetica visual fija en ingles para toda la serie")
    characters: list[CharacterProfile] = Field(description="Personajes principales con rasgos visuales fijos")
    locations: list[LocationProfile] = Field(description="Locaciones clave con apariencia fija")


class SceneScript(BaseModel):
    scene_order: int = Field(description="Numero de escena empezando en 1")
    narration_text: str = Field(
        description="Texto exacto que leera la voz en off en espanol (10 a 22 palabras, ritmo agil de TikTok)"
    )
    visual_prompt: str = Field(
        description=(
            "Prompt visual detallado en INGLES para esta escena, repitiendo explicitamente los rasgos fisicos "
            "fijos del personaje y el entorno de la story_bible, tipo de plano e iluminacion. SIN texto en imagen."
        )
    )
    camera_motion: str = Field(
        description="Movimiento de camara: 'zoom_in', 'zoom_out', 'pan_left', 'pan_right' o 'dramatic_push'"
    )
    transition: str = Field(description="Transicion de entrada: 'cut', 'flash' o 'fade'")
    estimated_duration_sec: float = Field(description="Duracion estimada en segundos (3.5 a 7.5)")
    reuse_scene_key: str = Field(
        default="",
        description="Clave corta opcional (ej. 'loc_pasillo_oscuro') solo si la escena repite exactamente un plano fijo previo",
    )


class EpisodeScriptOutput(BaseModel):
    episode_title: str = Field(description="Titulo atractivo del episodio (ej. 'Parte 1: La Puerta del Subsuelo')")
    tiktok_title: str = Field(description="Titulo corto para portada/encabezado")
    tiktok_caption: str = Field(description="Descripcion persuasiva para TikTok invitando a comentar/seguir")
    tiktok_hashtags: list[str] = Field(description="5 a 7 hashtags relevantes (sin # o con #)")
    summary: str = Field(description="Resumen claro de lo ocurrido en este episodio para memoria futura")
    next_episode_hook: str = Field(
        description="Estado exacto del cliffhanger final y pista de por donde debe arrancar el proximo episodio"
    )
    continuity_updates: dict[str, str] = Field(
        description="Cambios clave ocurridos en este episodio (ej. {'objeto_encontrado': 'llave oxidada'})"
    )
    story_bible: StoryBible = Field(description="Biblia de historia creada o actualizada con continuidad")
    scenes: list[SceneScript] = Field(description="Lista ordenada de 6 a 8 escenas (35 a 55 segundos totales)")


def _build_fallback_episode(
    series: dict[str, Any],
    episode_number: int,
    previous_episode: dict[str, Any] | None = None,
    premise_override: str | None = None,
) -> dict[str, Any]:
    """Genera un episodio estructurado de respaldo cuando no hay GEMINI_API_KEY en modo local."""
    style = get_visual_style(series.get("visual_style"))
    title = series.get("title") or "La Senal Nocturna"
    genre = series.get("genre") or "suspenso"
    premise = premise_override or series.get("premise") or "Un vigilante descubre una grabacion imposible."
    existing_bible = series.get("story_bible") or {}

    if existing_bible and existing_bible.get("characters"):
        bible = existing_bible
    else:
        bible = {
            "world_rules": f"Historia serializada de {genre} con atmosfera realista y giros inesperados.",
            "visual_aesthetic": style.prompt_anchor,
            "characters": [
                {
                    "name": "Mateo",
                    "role": "Protagonista",
                    "visual_traits": (
                        "32-year-old Latin American man with short dark hair, light stubble, wearing a dark navy "
                        "weathered jacket and holding a brass flashlight"
                    ),
                    "current_state": "Alerta y decidido a descubrir la verdad",
                }
            ],
            "locations": [
                {
                    "name": "Estacion Abandonada",
                    "visual_description": (
                        "Dimly lit underground concrete corridor with flickering cold fluorescent lamps, "
                        "damp stone floor and rusted steel doors"
                    ),
                }
            ],
        }

    char_desc = bible["characters"][0]["visual_traits"]
    loc_desc = bible["locations"][0]["visual_description"]
    prev_hook = (previous_episode or {}).get("next_episode_hook") or ""

    if episode_number == 1:
        scenes = [
            {
                "scene_order": 1,
                "narration_text": "A las tres de la manana, la radio apagada empezo a llamarlo por su nombre.",
                "visual_prompt": f"Extreme close-up of a dusty vintage radio glowing faintly in the dark, {loc_desc}",
                "camera_motion": "dramatic_push",
                "transition": "cut",
                "estimated_duration_sec": 4.8,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 2,
                "narration_text": f"Mateo conocia cada rincon del edificio, pero nunca habia escuchado esa voz. {premise[:70]}",
                "visual_prompt": f"Medium shot of {char_desc}, looking shocked in {loc_desc}",
                "camera_motion": "zoom_in",
                "transition": "cut",
                "estimated_duration_sec": 5.5,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 3,
                "narration_text": "La senal venia del subsuelo clausurado hace veinte anos detras de la puerta siete.",
                "visual_prompt": f"Wide low-angle shot of a heavy rusted steel door marked with number 7 in {loc_desc}",
                "camera_motion": "pan_right",
                "transition": "fade",
                "estimated_duration_sec": 5.2,
                "reuse_scene_key": "loc_puerta_7",
            },
            {
                "scene_order": 4,
                "narration_text": "Cada paso hacia abajo hacia que la linterna parpadeara con mas fuerza.",
                "visual_prompt": f"Over-the-shoulder shot of {char_desc} walking down wet concrete stairs, beam of light cutting mist",
                "camera_motion": "zoom_in",
                "transition": "cut",
                "estimated_duration_sec": 4.8,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 5,
                "narration_text": "Al abrir la cerradura, encontro una mesa con cintas etiquetadas con la fecha de manana.",
                "visual_prompt": f"Close-up of cassette tapes on a metal table illuminated by flashlight beam, {loc_desc}",
                "camera_motion": "pan_left",
                "transition": "flash",
                "estimated_duration_sec": 5.5,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 6,
                "narration_text": "Pero lo peor no eran las cintas: detras de el, la puerta acababa de cerrarse sola.",
                "visual_prompt": f"Dramatic back-lit silhouette of {char_desc} turning around in panic as heavy door slams shut, {loc_desc}",
                "camera_motion": "dramatic_push",
                "transition": "flash",
                "estimated_duration_sec": 5.5,
                "reuse_scene_key": "",
            },
        ]
        summary = "Mateo escucha su nombre en una radio apagada, baja al subsuelo clausurado, halla cintas con fecha del dia siguiente y queda atrapado."
        next_hook = "Mateo esta encerrado en el subsuelo con las cintas del futuro mientras alguien camina del otro lado de la puerta."
    else:
        scenes = [
            {
                "scene_order": 1,
                "narration_text": f"Parte {episode_number}. La puerta estaba trabada por fuera, y alguien respiraba del otro lado.",
                "visual_prompt": f"Tense close-up of {char_desc} pressing his ear against rusted steel door in {loc_desc}",
                "camera_motion": "dramatic_push",
                "transition": "cut",
                "estimated_duration_sec": 5.0,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 2,
                "narration_text": f"Recordando lo ocurrido: {prev_hook[:80] or 'las cintas escondian la clave de todo'}.",
                "visual_prompt": f"Medium shot of {char_desc} holding a cassette tape under flickering light in {loc_desc}",
                "camera_motion": "zoom_in",
                "transition": "cut",
                "estimated_duration_sec": 5.2,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 3,
                "narration_text": "Al presionar play, escucho su propia voz adviertiendole que no mire los monitores.",
                "visual_prompt": f"Close-up of a cassette player spinning while faint security monitors glow behind in {loc_desc}",
                "camera_motion": "pan_right",
                "transition": "flash",
                "estimated_duration_sec": 5.4,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 4,
                "narration_text": "Ignorando el aviso, levanto la vista: en la pantalla habia una sala identica a la suya.",
                "visual_prompt": f"Over-the-shoulder shot of {char_desc} staring at glowing CRT security monitors in {loc_desc}",
                "camera_motion": "zoom_out",
                "transition": "cut",
                "estimated_duration_sec": 5.4,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 5,
                "narration_text": "Y en el monitor central, una figura igual a el acababa de abrir la puerta desde afuera.",
                "visual_prompt": f"Chilling wide shot of {loc_desc} as the rusted door slowly opens revealing a backlit silhouette",
                "camera_motion": "dramatic_push",
                "transition": "flash",
                "estimated_duration_sec": 5.5,
                "reuse_scene_key": "",
            },
            {
                "scene_order": 6,
                "narration_text": "Cuando la luz ilumino su rostro, Mateo entendio por que las cintas tenian fecha de manana.",
                "visual_prompt": f"Dramatic close-up of {char_desc} wide-eyed in cold cyan rim lighting inside {loc_desc}",
                "camera_motion": "zoom_in",
                "transition": "fade",
                "estimated_duration_sec": 5.4,
                "reuse_scene_key": "",
            },
        ]
        summary = f"En la Parte {episode_number}, Mateo reproduce la cinta del futuro, ve los monitores y descubre a alguien identico a el abriendo la puerta."
        next_hook = "Mateo queda cara a cara con su doble del futuro en el subsuelo."

    return {
        "episode_title": f"Parte {episode_number}: {title}",
        "tiktok_title": f"{title} — Parte {episode_number}",
        "tiktok_caption": f"Parte {episode_number} de {title}. ¿Te animarias a abrir esa puerta? Comenta 'PARTE {episode_number + 1}' para el proximo episodio.",
        "tiktok_hashtags": ["#historiastiktok", f"#{genre}", "#suspenso", "#relatos", "#parte" + str(episode_number)],
        "summary": summary,
        "next_episode_hook": next_hook,
        "continuity_updates": {"ultimo_episodio": str(episode_number), "estado": "cliffhanger_activo"},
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
    """Genera/actualiza la Story Bible y el guion estructurado por escenas del episodio."""
    target_scenes = scene_count or config.DEFAULT_SCENE_COUNT
    style = get_visual_style(series.get("visual_style"))

    if not config.GEMINI_API_KEY:
        if config.LOCAL_TEST_MODE:
            logger.warning("GEMINI_API_KEY no configurada. Usando guion local de respaldo.")
            return _build_fallback_episode(series, episode_number, previous_episode, premise_override)
        raise RuntimeError("GEMINI_API_KEY es obligatoria fuera de LOCAL_TEST_MODE.")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=config.GEMINI_API_KEY)

        existing_bible_json = json.dumps(series.get("story_bible") or {}, ensure_ascii=False)
        prev_context = "Este es el EPISODIO 1. Crea una Story Bible solida y memorable."
        if episode_number > 1 and previous_episode:
            prev_context = (
                f"Este es el EPISODIO {episode_number} (continuacion directa del Episodio {episode_number - 1}).\n"
                f"- Resumen episodio anterior: {previous_episode.get('summary', '')}\n"
                f"- Cliffhanger / Hook anterior: {previous_episode.get('next_episode_hook', '')}\n"
                f"- Cambios de continuidad previos: {json.dumps(previous_episode.get('continuity_updates') or {}, ensure_ascii=False)}\n"
                "DEBES continuar exactamente desde el cliffhanger anterior y mantener 100% los rasgos fisicos de los personajes."
            )

        prompt = (
            "Eres Showrunner y Guionista experto en historias serializadas virales para TikTok (formato 9:16).\n"
            f"Serie: {series.get('title')}\n"
            f"Genero: {series.get('genre', 'suspenso')}\n"
            f"Premisa de la serie: {series.get('premise')}\n"
            f"Reglas de continuidad: {series.get('continuity_rules') or 'Mantener apariencia fisica, vestuario y tono constantes.'}\n"
            f"Estilo visual fijo (ancla): {style.prompt_anchor}\n"
            f"Story Bible actual: {existing_bible_json}\n"
            f"Direccion especifica de este episodio: {premise_override or 'Avanzar la trama principal con tension creciente.'}\n\n"
            f"{prev_context}\n\n"
            "REGLAS ESTRICTAS:\n"
            f"1. Genera exactamente {target_scenes} escenas en 'scenes' (para un video de 35 a 55 segundos).\n"
            "2. Escena 1: HOOK de retencion inmediata en los primeros 2-3 segundos (frase impactante en espanol).\n"
            "3. Escenas intermedias: escalada de tension, misterio o revelacion con frases cortas y ritmicas.\n"
            "4. Ultima escena: CLIFFHANGER intenso que obligue a pedir la siguiente parte.\n"
            "5. Cada 'narration_text' debe estar en espanol natural, 10 a 22 palabras, sin acotaciones ni emojis.\n"
            "6. Cada 'visual_prompt' debe estar en INGLES y REPETIR los rasgos fisicos clave del personaje y "
            "el entorno de la 'story_bible' + tipo de plano + iluminacion. NUNCA incluir texto ni subtitulos en la imagen.\n"
            "7. 'camera_motion' solo puede ser: 'zoom_in', 'zoom_out', 'pan_left', 'pan_right' o 'dramatic_push'.\n"
            "8. 'transition' solo puede ser: 'cut', 'flash' o 'fade'.\n"
            "9. Actualiza 'story_bible', 'summary', 'next_episode_hook' y 'continuity_updates' para el proximo episodio.\n"
        )

        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EpisodeScriptOutput,
                temperature=0.8,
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
