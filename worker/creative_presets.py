"""Catalogo modular de Temas Visuales (Direccion de Arte) y Perfiles de Publico Objetivo."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CreativeTheme:
    id: str
    label: str
    art_direction: str
    lighting_prompt: str
    camera_prompt: str
    environment_prompt: str
    lighting_direction: str  # hard_rim_left | golden_hour_right | studio_top_spot | neon_split
    color_grade: str         # high_contrast_cinematic | warm_editorial | cool_tech | neon_urban
    motion_style: str        # speed_ramp | kinetic_pan | editorial_glide | fast_cut
    default_palette: tuple[str, str, str]


@dataclass(frozen=True)
class AudienceProfile:
    id: str
    label: str
    pain_point: str
    desire: str
    copy_tone: str
    preferred_themes: tuple[str, ...]


CREATIVE_THEMES: dict[str, CreativeTheme] = {
    "athletic_impact": CreativeTheme(
        id="athletic_impact",
        label="Alto Impacto Deportivo (Nike / Adidas)",
        art_direction=(
            "High-contrast athletic commercial campaign aesthetic inspired by Nike and Adidas hero ads: "
            "bold dramatic energy, crisp dark shadows, intense specular highlights, kinetic tension."
        ),
        lighting_prompt=(
            "dramatic hard directional rim light from upper left cutting sharp edge highlights, "
            "deep moody ambient fill, subtle volumetric light beam through faint mist, crisp wet-surface reflections"
        ),
        camera_prompt=(
            "heroic low-angle shot, 24mm wide-angle commercial cinema lens, f/2.8 shallow depth of field, "
            "dramatic perspective leading to empty center hero pedestal"
        ),
        environment_prompt=(
            "wet dark slate athletic track and raw architectural concrete stadium floor, "
            "subtle atmospheric haze and micro-droplets suspended in backlight, empty center foreground for product"
        ),
        lighting_direction="hard_rim_left",
        color_grade="high_contrast_cinematic",
        motion_style="speed_ramp",
        default_palette=("#090D16", "#F97316", "#F8FAFC"),
    ),
    "urban_streetwear": CreativeTheme(
        id="urban_streetwear",
        label="Urbano / Streetwear Nocturno",
        art_direction=(
            "Gritty modern streetwear editorial campaign: urban night atmosphere, neon accents, "
            "authentic street textures and rebellious energy."
        ),
        lighting_prompt=(
            "split neon cyan and warm sodium-vapor rim lighting, glossy wet-pavement specular reflections, "
            "cinematic night contrast"
        ),
        camera_prompt=(
            "dynamic slightly tilted 35mm editorial street lens, f/2.0 creamy bokeh city lights in deep background, "
            "sharp foreground contact plane"
        ),
        environment_prompt=(
            "rain-slicked dark asphalt and brutalist concrete curb with subtle urban vapor mist, "
            "out-of-focus city night lights far behind, empty center hero stage"
        ),
        lighting_direction="neon_split",
        color_grade="neon_urban",
        motion_style="kinetic_pan",
        default_palette=("#0B1020", "#06B6D4", "#F8FAFC"),
    ),
    "luxury_editorial": CreativeTheme(
        id="luxury_editorial",
        label="Editorial Premium / Minimalista",
        art_direction=(
            "Sculptural high-fashion commercial still life: architectural minimalism, tactile stone, "
            "refined shadows and timeless luxury."
        ),
        lighting_prompt=(
            "hard golden-hour directional sunlight from right casting crisp architectural gobo shadows, "
            "warm rim glow and soft bounce fill"
        ),
        camera_prompt=(
            "eye-level 85mm medium-format commercial lens, f/2.2 ultra-clean optical compression, "
            "razor-sharp pedestal plane and soft background falloff"
        ),
        environment_prompt=(
            "monolithic carved travertine stone plinth against warm plaster architectural wall, "
            "subtle warm dust motes in a diagonal sunbeam, empty center pedestal"
        ),
        lighting_direction="golden_hour_right",
        color_grade="warm_editorial",
        motion_style="editorial_glide",
        default_palette=("#1C1917", "#D97706", "#FAFaf9"),
    ),
    "daily_ritual": CreativeTheme(
        id="daily_ritual",
        label="Lifestyle / Uso Diario Moderno",
        art_direction=(
            "Authentic contemporary lifestyle commercial: warm natural daylight, tactile everyday surfaces, "
            "elevated relatable realism."
        ),
        lighting_prompt=(
            "crisp natural morning window light from upper right with soft diffused wrap-around shadows "
            "and clean natural highlights"
        ),
        camera_prompt=(
            "50mm prime lifestyle lens at three-quarter angle, f/2.4 natural depth of field, "
            "inviting foreground surface"
        ),
        environment_prompt=(
            "matte micro-cement and warm oak countertop in a sunlit modern minimalist interior, "
            "softly blurred architectural background foliage, empty center hero surface"
        ),
        lighting_direction="golden_hour_right",
        color_grade="warm_editorial",
        motion_style="editorial_glide",
        default_palette=("#1E293B", "#10B981", "#F8FAFC"),
    ),
    "flash_promo": CreativeTheme(
        id="flash_promo",
        label="Oferta Flash / Alto Contraste",
        art_direction=(
            "High-urgency commercial studio drop: dark obsidian stage, laser-sharp spotlight, "
            "electric accent energy built to stop the scroll."
        ),
        lighting_prompt=(
            "intense overhead volumetric studio spotlight with sharp rim kickers on both edges, "
            "dramatic falloff into deep obsidian darkness"
        ),
        camera_prompt=(
            "punchy 35mm hero product shot, low three-quarter perspective, crisp studio optics, "
            "dark glossy reflective floor"
        ),
        environment_prompt=(
            "sleek matte-black anodized metal studio podium with subtle glowing horizon rim and dark smoke wisps, "
            "empty center hero stage"
        ),
        lighting_direction="studio_top_spot",
        color_grade="high_contrast_cinematic",
        motion_style="fast_cut",
        default_palette=("#09090B", "#EF4444", "#FFFFFF"),
    ),
    "tech_cyber": CreativeTheme(
        id="tech_cyber",
        label="Tech / Precision Futurista",
        art_direction=(
            "Precision industrial-design commercial render: brushed titanium, micro-optics, "
            "cool studio telemetry aesthetic."
        ),
        lighting_prompt=(
            "cool electric-indigo and silver rim light grazing metallic edges, clean top softbox reflection, "
            "high-precision studio contrast"
        ),
        camera_prompt=(
            "90mm macro-grade commercial lens, crisp geometric framing, shallow depth of field, "
            "razor-sharp surface reflection"
        ),
        environment_prompt=(
            "brushed dark titanium and glass studio platform with subtle volumetric blue light haze, "
            "clean minimalist dark backdrop, empty center stage"
        ),
        lighting_direction="hard_rim_left",
        color_grade="cool_tech",
        motion_style="kinetic_pan",
        default_palette=("#090D16", "#6366F1", "#E2E8F0"),
    ),
}


AUDIENCE_PROFILES: dict[str, AudienceProfile] = {
    "performance": AudienceProfile(
        id="performance",
        label="Atletas y Alto Rendimiento",
        pain_point="Productos genericos que fallan bajo exigencia real",
        desire="Superar limites, precision, resistencia y ventaja competitiva",
        copy_tone="directo, desafiante, orientado a resultados y potencia",
        preferred_themes=("athletic_impact", "flash_promo", "tech_cyber"),
    ),
    "urban_trend": AudienceProfile(
        id="urban_trend",
        label="Urbano / Tendencia & Streetwear",
        pain_point="Verse igual que todo el mundo sin identidad propia",
        desire="Destacar en la calle, estilo autentico y exclusividad de drop",
        copy_tone="seguro, moderno, con actitud urbana y ritmo agil",
        preferred_themes=("urban_streetwear", "athletic_impact", "flash_promo"),
    ),
    "practical_daily": AudienceProfile(
        id="practical_daily",
        label="Practicidad y Uso Diario",
        pain_point="Perder tiempo o incomodidad en la rutina diaria",
        desire="Comodidad inmediata, durabilidad y solucion sin complicaciones",
        copy_tone="claro, cercano, enfocado en beneficios concretos del dia a dia",
        preferred_themes=("daily_ritual", "luxury_editorial", "flash_promo"),
    ),
    "value_hunter": AudienceProfile(
        id="value_hunter",
        label="Cazadores de Oferta / Compra Impulsiva",
        pain_point="Pagar de mas o quedarse sin stock en promociones",
        desire="Aprovechar una oportunidad unica con maxima relacion precio-calidad",
        copy_tone="urgente, persuasivo, enfocado en ahorro, garantia y envio rapido",
        preferred_themes=("flash_promo", "athletic_impact", "daily_ritual"),
    ),
    "premium_lifestyle": AudienceProfile(
        id="premium_lifestyle",
        label="Diseno, Lujo y Estetica",
        pain_point="Objetos comunes sin diseno ni presencia",
        desire="Estatus, materiales nobles y experiencia sensorial superior",
        copy_tone="sofisticado, minimalista, aspiracional y sereno",
        preferred_themes=("luxury_editorial", "tech_cyber", "daily_ritual"),
    ),
}


def resolve_primary_theme(brand_tone: str | None) -> CreativeTheme:
    """Mapea el brand_tone (o ID de preset directo) a un CreativeTheme."""
    raw = (brand_tone or "moderno").strip().lower()
    if raw in CREATIVE_THEMES:
        return CREATIVE_THEMES[raw]

    if any(k in raw for k in ("deport", "nike", "adidas", "atlet", "perform", "fitness", "gym")):
        return CREATIVE_THEMES["athletic_impact"]
    if any(k in raw for k in ("urban", "street", "neon", "noche")):
        return CREATIVE_THEMES["urban_streetwear"]
    if any(k in raw for k in ("lujo", "elegante", "minimal", "editorial", "premium")):
        return CREATIVE_THEMES["luxury_editorial"]
    if any(k in raw for k in ("urgent", "flash", "oferta", "promo")):
        return CREATIVE_THEMES["flash_promo"]
    if any(k in raw for k in ("tech", "futur", "cyber", "innov")):
        return CREATIVE_THEMES["tech_cyber"]
    return CREATIVE_THEMES["daily_ritual"]


def resolve_audience_profile(target_audience: str | None) -> AudienceProfile:
    """Detecta el perfil de publico objetivo desde ID directo o texto libre."""
    raw = (target_audience or "").strip().lower()
    if raw in AUDIENCE_PROFILES:
        return AUDIENCE_PROFILES[raw]

    if any(k in raw for k in ("runner", "atlet", "deport", "gym", "entren", "fitness")):
        return AUDIENCE_PROFILES["performance"]
    if any(k in raw for k in ("urban", "joven", "street", "moda", "gen z", "tendenc")):
        return AUDIENCE_PROFILES["urban_trend"]
    if any(k in raw for k in ("ofert", "desc", "precio", "ahorr", "promo")):
        return AUDIENCE_PROFILES["value_hunter"]
    if any(k in raw for k in ("lujo", "arquitect", "disen", "premium", "ejecutiv", "exclusiv")):
        return AUDIENCE_PROFILES["premium_lifestyle"]
    return AUDIENCE_PROFILES["practical_daily"]


def build_variant_matrix(brand_tone: str | None, target_audience: str | None) -> list[dict[str, Any]]:
    """Genera 3 combinaciones distintas de (Angulo + Tema Visual + Perfil de Publico) para variedad real."""
    primary_theme = resolve_primary_theme(brand_tone)
    primary_audience = resolve_audience_profile(target_audience)

    # Asegurar 3 temas distintos sin repetir para dar variedad real en cada ejecucion
    candidate_theme_ids: list[str] = [primary_theme.id]
    for tid in primary_audience.preferred_themes:
        if tid not in candidate_theme_ids:
            candidate_theme_ids.append(tid)
    for tid in ("athletic_impact", "flash_promo", "luxury_editorial", "urban_streetwear", "daily_ritual"):
        if tid not in candidate_theme_ids:
            candidate_theme_ids.append(tid)

    # 3 perfiles de publico complementarios para cubrir distintos segmentos
    audience_rotation = [
        primary_audience,
        AUDIENCE_PROFILES["value_hunter"] if primary_audience.id != "value_hunter" else AUDIENCE_PROFILES["performance"],
        AUDIENCE_PROFILES["urban_trend"] if primary_audience.id != "urban_trend" else AUDIENCE_PROFILES["premium_lifestyle"],
    ]

    angle_types = ["Performance/Solucion", "Oferta/Urgencia", "Editorial/Lifestyle"]

    matrix: list[dict[str, Any]] = []
    for idx in range(3):
        theme = CREATIVE_THEMES[candidate_theme_ids[idx]]
        aud = audience_rotation[idx]
        matrix.append(
            {
                "index": idx,
                "angle_type": angle_types[idx],
                "theme": theme,
                "audience": aud,
            }
        )
    return matrix
