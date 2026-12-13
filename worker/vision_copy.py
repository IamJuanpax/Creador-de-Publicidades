"""Paso 1: Analisis multimodal y direccion de arte publicitaria con Google Gemini API."""

import json
import logging
from pathlib import Path
from typing import Any

from PIL import Image
from pydantic import BaseModel, Field

import config
from creative_presets import CreativeTheme, AudienceProfile, build_variant_matrix

logger = logging.getLogger("adforge.vision_copy")


class AdAngle(BaseModel):
    angle_type: str = Field(
        description="Tipo de angulo: 'Performance/Solucion', 'Oferta/Urgencia' o 'Editorial/Lifestyle'"
    )
    hook: str = Field(description="Titular corto de alto impacto estilo Nike/Adidas, maximo 5 palabras")
    subheadline: str = Field(description="Subtitulo persuasivo concreto, maximo 11 palabras")
    cta: str = Field(description="Llamado a la accion claro y directo, ej: 'Llevatelo hoy'")
    camera_spec: str = Field(
        description="Especificacion optica en ingles, ej: 'Low-angle 24mm f/2.8 cinematic depth of field'"
    )
    background_prompt: str = Field(
        description=(
            "Prompt fotorrealista en INGLES para render comercial 3D/editorial SIN dibujar el producto, "
            "detallando iluminacion (rim light/sombras), camara/lente, texturas reales y atmosfera"
        )
    )
    # Metadatos enriquecidos desde creative_presets (inyectados/asegurados en post-proceso)
    theme_id: str = ""
    audience_segment: str = ""
    lighting_direction: str = "hard_rim_left"
    color_grade: str = "high_contrast_cinematic"
    motion_style: str = "speed_ramp"


class AdStrategy(BaseModel):
    product_category: str = Field(description="Categoria detectada del producto")
    dominant_colors: list[str] = Field(
        description="Paleta de 3 colores hex armonicos (#RRGGBB): [fondo oscuro/base, acento vibrante, texto claro]"
    )
    angles: list[AdAngle] = Field(
        description="Exactamente 3 angulos publicitarios con direccion visual y publico diferenciados"
    )


def _compose_campaign_prompt(theme: CreativeTheme) -> str:
    """Construye un prompt base de nivel comercial/render 3D desde un CreativeTheme."""
    return (
        f"{theme.art_direction} "
        f"Environment: {theme.environment_prompt}. "
        f"Lighting: {theme.lighting_prompt}. "
        f"Camera: {theme.camera_prompt}. "
        "Commercial advertising still life background ONLY, empty central hero space for product compositing, "
        "no text, no watermark, no product in frame, ultra-detailed 8k photorealistic render."
    )


def _attach_preset_metadata(
    strategy_dict: dict[str, Any],
    matrix: list[dict[str, Any]],
) -> dict[str, Any]:
    """Asegura coherencia entre los angulos generados y la matriz Tema + Publico."""
    angles = strategy_dict.get("angles", [])
    for idx, angle in enumerate(angles[:3]):
        slot = matrix[idx]
        theme: CreativeTheme = slot["theme"]
        audience: AudienceProfile = slot["audience"]
        angle["theme_id"] = theme.id
        angle["audience_segment"] = audience.label
        angle["lighting_direction"] = theme.lighting_direction
        angle["color_grade"] = theme.color_grade
        angle["motion_style"] = theme.motion_style
        if not angle.get("camera_spec"):
            angle["camera_spec"] = theme.camera_prompt
    return strategy_dict


def _build_fallback_strategy(
    product_name: str,
    price_tag: str | None,
    target_audience: str | None,
    brand_tone: str,
) -> dict[str, Any]:
    """Estrategia deterministica de nivel campana cuando no hay GEMINI_API_KEY en modo local."""
    matrix = build_variant_matrix(brand_tone, target_audience)
    primary_theme: CreativeTheme = matrix[0]["theme"]

    copy_templates = [
        {
            "hook": f"Domina cada jugada",
            "subheadline": f"{product_name} disenado para rendir al maximo bajo cualquier exigencia",
            "cta": "Elegi el tuyo hoy",
        },
        {
            "hook": f"Solo {price_tag}" if price_tag else f"Edicion limitada hoy",
            "subheadline": f"Ultimas unidades de {product_name} con envio prioritario garantizado",
            "cta": "Aprovecha ahora",
        },
        {
            "hook": f"Eleva tu estilo diario",
            "subheadline": f"Diseno autentico en {product_name} para destacar en cada momento",
            "cta": "Descubri la coleccion",
        },
    ]

    angles: list[dict[str, Any]] = []
    for idx, slot in enumerate(matrix):
        theme: CreativeTheme = slot["theme"]
        audience: AudienceProfile = slot["audience"]
        tpl = copy_templates[idx]
        angles.append(
            {
                "angle_type": slot["angle_type"],
                "hook": tpl["hook"][:42],
                "subheadline": tpl["subheadline"],
                "cta": tpl["cta"],
                "camera_spec": theme.camera_prompt,
                "background_prompt": _compose_campaign_prompt(theme),
                "theme_id": theme.id,
                "audience_segment": audience.label,
                "lighting_direction": theme.lighting_direction,
                "color_grade": theme.color_grade,
                "motion_style": theme.motion_style,
            }
        )

    return {
        "product_category": "Producto de Campana",
        "dominant_colors": list(primary_theme.default_palette),
        "angles": angles,
    }


def analyze_product_and_generate_copy(
    image_path: Path,
    product_name: str,
    price_tag: str | None = None,
    target_audience: str | None = None,
    brand_tone: str = "moderno",
) -> dict[str, Any]:
    """Analiza la imagen cruda del producto con Gemini y devuelve direccion de arte + copy."""
    matrix = build_variant_matrix(brand_tone, target_audience)

    if not config.GEMINI_API_KEY:
        if config.LOCAL_TEST_MODE:
            logger.warning(
                "GEMINI_API_KEY no configurada. Usando estrategia campana local para '%s'.",
                product_name,
            )
            return _build_fallback_strategy(product_name, price_tag, target_audience, brand_tone)
        raise RuntimeError("GEMINI_API_KEY es obligatoria fuera de LOCAL_TEST_MODE.")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=config.GEMINI_API_KEY)
        img = Image.open(image_path)

        matrix_brief = "\n".join(
            [
                f"  * Angulo {s['index'] + 1} ({s['angle_type']}) — "
                f"Tema Visual: '{s['theme'].label}' | Publico: '{s['audience'].label}' "
                f"(dolor: {s['audience'].pain_point}; deseo: {s['audience'].desire}; tono: {s['audience'].copy_tone}).\n"
                f"    Direccion de arte base -> Iluminacion: {s['theme'].lighting_prompt} | "
                f"Camara: {s['theme'].camera_prompt} | Entorno: {s['theme'].environment_prompt}"
                for s in matrix
            ]
        )

        prompt = (
            "Eres Director Creativo y Director de Fotografia Comercial de nivel Nike / Adidas.\n"
            "Analiza la imagen real del producto adjunto y disena una campana con 3 piezas diferenciadas.\n\n"
            f"- Producto: {product_name}\n"
            f"- Precio / Oferta: {price_tag or 'No especificado'}\n"
            f"- Publico base indicado: {target_audience or 'Publico general exigente'}\n"
            f"- Estilo / Tono elegido: {brand_tone}\n\n"
            "MATRIZ OBLIGATORIA DE 3 VARIANTES (TEMA + PUBLICO):\n"
            f"{matrix_brief}\n\n"
            "REGLAS ESTRICTAS DE SALIDA:\n"
            "1. Genera exactamente 3 objetos en 'angles' respetando el orden de la matriz.\n"
            "2. 'hook': maximo 5 palabras, estilo titular deportivo/editorial potente (sin cliches genericos).\n"
            "3. 'subheadline': maximo 11 palabras en espanol persuasivo adaptado al publico de ese angulo.\n"
            "4. 'cta': llamado a la accion breve y contundente.\n"
            "5. 'camera_spec': especificacion optica precisa en INGLES (ej: 'Heroic low-angle 24mm f/2.8, crisp DOF').\n"
            "6. 'background_prompt': descripcion fotorrealista y de render 3D comercial en INGLES que integre "
            "el producto por color/materiales sin mencionarlo ni dibujarlo en la escena. DEBE especificar:\n"
            "   - Esquema de iluminacion (rim light, luz lateral dura, volumetric haze, reflejos coherentes)\n"
            "   - Camara, lente (24mm/35mm/85mm) y profundidad de campo\n"
            "   - Texturas reales de superficie (concreto, asfalto mojado, travertino, titanio) y atmosfera sutil\n"
            "   - Centro libre y despejado ('empty central hero podium/stage, no product, no text').\n"
            "7. 'dominant_colors': 3 codigos hex (#RRGGBB): [base oscura/fondo, acento de alto contraste, blanco/claro].\n"
        )

        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[img, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AdStrategy,
                temperature=0.75,
            ),
        )

        raw_text = response.text.strip()
        data = json.loads(raw_text)
        validated = AdStrategy.model_validate(data)
        result = validated.model_dump()
        return _attach_preset_metadata(result, matrix)

    except Exception as exc:
        logger.error("Error llamando a Gemini API: %s", exc)
        if config.LOCAL_TEST_MODE:
            logger.warning("Recurriendo a estrategia local de respaldo tras error de Gemini.")
            return _build_fallback_strategy(product_name, price_tag, target_audience, brand_tone)
        raise
