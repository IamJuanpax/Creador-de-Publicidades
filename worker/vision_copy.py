"""Paso 1: Analisis multimodal y copywriting publicitario con Google Gemini API."""

import json
import logging
from pathlib import Path
from typing import Any

from PIL import Image
from pydantic import BaseModel, Field

import config

logger = logging.getLogger("adforge.vision_copy")


class AdAngle(BaseModel):
    angle_type: str = Field(
        description="Tipo de angulo: 'Dolor/Solucion', 'Oferta/Urgencia' o 'Aspiracional/Lifestyle'"
    )
    hook: str = Field(description="Titular corto de alto impacto, maximo 6 palabras")
    subheadline: str = Field(description="Subtitulo persuasivo, maximo 12 palabras")
    cta: str = Field(description="Llamado a la accion claro, ej: 'Pedilo hoy con envio gratis'")
    background_prompt: str = Field(
        description="Descripcion fotorrealista en ingles del entorno ideal SIN el producto, iluminacion de estudio o lifestyle"
    )


class AdStrategy(BaseModel):
    product_category: str = Field(description="Categoria detectada del producto")
    dominant_colors: list[str] = Field(
        description="Paleta de 3 colores hex sugerida que combine con el producto, ej: ['#0F172A', '#F97316', '#F8FAFC']"
    )
    angles: list[AdAngle] = Field(
        description="Exactamente 3 angulos publicitarios distintos: Dolor/Solucion, Oferta/Urgencia y Aspiracional/Lifestyle"
    )


def _build_fallback_strategy(
    product_name: str,
    price_tag: str | None,
    target_audience: str | None,
    brand_tone: str,
) -> dict[str, Any]:
    """Estrategia deterministica de respaldo cuando no hay GEMINI_API_KEY en modo local."""
    oferta_hook = f"Llevate {product_name} hoy" if not price_tag else f"Solo {price_tag} por hoy"
    audience_hint = target_audience or "tu dia a dia"

    return {
        "product_category": "Producto Destacado",
        "dominant_colors": ["#0F172A", "#6366F1", "#F8FAFC"],
        "angles": [
            {
                "angle_type": "Dolor/Solucion",
                "hook": f"Mejora {audience_hint} ya",
                "subheadline": f"Descubre como {product_name} resuelve tus problemas diarios sin esfuerzo",
                "cta": "Probalo hoy mismo",
                "background_prompt": (
                    "Clean minimalist modern studio podium with soft diffused directional lighting, "
                    "subtle architectural shadows, neutral warm slate backdrop, empty center space, 8k photorealistic"
                ),
            },
            {
                "angle_type": "Oferta/Urgencia",
                "hook": oferta_hook[:42],
                "subheadline": f"Stock limitado de {product_name} con envio rapido garantizado",
                "cta": "Compra ahora con descuento",
                "background_prompt": (
                    "Dramatic dark luxury studio pedestal with warm rim lighting, subtle golden bokeh particles, "
                    "sleek matte surface reflection, empty center stage for product placement, commercial photography"
                ),
            },
            {
                "angle_type": "Aspiracional/Lifestyle",
                "hook": f"Tu nuevo {product_name} favorito",
                "subheadline": f"Diseno {brand_tone} pensado para destacar en cada momento",
                "cta": "Descubri la coleccion",
                "background_prompt": (
                    "Sunlit contemporary lifestyle marble countertop, soft morning window light, "
                    "blurred indoor plants in background, airy aesthetic, empty foreground surface, photorealistic"
                ),
            },
        ],
    }


def analyze_product_and_generate_copy(
    image_path: Path,
    product_name: str,
    price_tag: str | None = None,
    target_audience: str | None = None,
    brand_tone: str = "moderno",
) -> dict[str, Any]:
    """Analiza la imagen cruda del producto con Gemini y devuelve el JSON de estrategia."""
    if not config.GEMINI_API_KEY:
        if config.LOCAL_TEST_MODE:
            logger.warning(
                "GEMINI_API_KEY no configurada. Usando estrategia local de respaldo para '%s'.",
                product_name,
            )
            return _build_fallback_strategy(product_name, price_tag, target_audience, brand_tone)
        raise RuntimeError("GEMINI_API_KEY es obligatoria fuera de LOCAL_TEST_MODE.")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=config.GEMINI_API_KEY)
        img = Image.open(image_path)

        prompt = (
            "Eres un Director Creativo experto en Performance Marketing (Meta Ads / TikTok Ads).\n"
            "Analiza la imagen adjunta del producto y sus metadatos para generar una estrategia publicitaria.\n\n"
            f"- Nombre del producto: {product_name}\n"
            f"- Precio / Oferta: {price_tag or 'No especificado'}\n"
            f"- Publico objetivo: {target_audience or 'Publico general interesado en calidad'}\n"
            f"- Tono de marca: {brand_tone}\n\n"
            "REGLAS ESTRICTAS:\n"
            "1. Devuelve exactamente 3 angulos en 'angles':\n"
            "   - Angulo 1: Dolor/Solucion (framework PAS)\n"
            "   - Angulo 2: Oferta/Urgencia (aprovecha el precio/oferta si existe)\n"
            "   - Angulo 3: Aspiracional/Lifestyle (beneficio emocional y estatus)\n"
            "2. Cada 'hook' debe tener MAXIMO 6 palabras y alto impacto visual.\n"
            "3. Cada 'subheadline' debe tener MAXIMO 12 palabras.\n"
            "4. Los textos (hook, subheadline, cta) deben estar en espanol rioplatense/neutro persuasivo.\n"
            "5. Cada 'background_prompt' debe estar en INGLES y describir un escenario fotorrealista "
            "para colocar el producto en el centro, SIN mencionar ni dibujar el producto en si.\n"
            "6. 'dominant_colors' debe incluir 3 codigos hexadecimales armonicos (#RRGGBB).\n"
        )

        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[img, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AdStrategy,
                temperature=0.7,
            ),
        )

        raw_text = response.text.strip()
        data = json.loads(raw_text)
        validated = AdStrategy.model_validate(data)
        return validated.model_dump()

    except Exception as exc:
        logger.error("Error llamando a Gemini API: %s", exc)
        if config.LOCAL_TEST_MODE:
            logger.warning("Recurriendo a estrategia local de respaldo tras error de Gemini.")
            return _build_fallback_strategy(product_name, price_tag, target_audience, brand_tone)
        raise
