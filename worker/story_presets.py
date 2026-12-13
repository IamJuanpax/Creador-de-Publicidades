"""Estilos visuales (incluyendo Animacion 3D estilo Pixar / Frutas Humanas) y voces gratuitas."""

from dataclasses import dataclass


@dataclass(frozen=True)
class VisualStylePreset:
    id: str
    label: str
    prompt_anchor: str
    color_grade: str  # vibrant_3d | dark_thriller | noir_contrast | analog_horror | neon_scifi | warm_drama
    audio_track: str
    palette: tuple[str, str, str]
    is_animated_3d: bool = False


VISUAL_STYLES: dict[str, VisualStylePreset] = {
    "pixar_fruits": VisualStylePreset(
        id="pixar_fruits",
        label="Animacion 3D — Frutas / Objetos Humanos (Viral TikTok)",
        prompt_anchor=(
            "Pixar and DreamWorks 3D animated movie still, expressive anthropomorphic humanized fruit/object character "
            "with big glossy eyes, expressive eyebrows, arms and legs, vibrant subsurface scattering, "
            "cinematic rim lighting, rich 3D Octane render, vertical 9:16 framing, ultra-detailed"
        ),
        color_grade="vibrant_3d",
        audio_track="audio/energetico.wav",
        palette=("#111827", "#F97316", "#FFFFFF"),
        is_animated_3d=True,
    ),
    "pixar_3d": VisualStylePreset(
        id="pixar_3d",
        label="Animacion 3D — Personajes Humanos (Estilo Pixar)",
        prompt_anchor=(
            "Pixar and Sony Animation 3D feature film still, stylized expressive 3D human character "
            "with big emotive eyes, dynamic facial expression, rich clothing textures, cinematic studio rim light, "
            "colorful depth of field, vertical 9:16 framing, 8k 3D render"
        ),
        color_grade="vibrant_3d",
        audio_track="audio/energetico.wav",
        palette=("#0F172A", "#38BDF8", "#FFFFFF"),
        is_animated_3d=True,
    ),
    "cinematic_dark": VisualStylePreset(
        id="cinematic_dark",
        label="Cinematografico Oscuro (Suspenso / Misterio)",
        prompt_anchor=(
            "Cinematic 35mm film still, moody atmospheric low-key lighting, deep teal and amber shadows, "
            "subtle volumetric mist, sharp focus, shallow depth of field, vertical 9:16 framing, photorealistic 8k"
        ),
        color_grade="dark_thriller",
        audio_track="audio/elegante.wav",
        palette=("#090D16", "#F59E0B", "#F8FAFC"),
    ),
    "noir_thriller": VisualStylePreset(
        id="noir_thriller",
        label="Neo-Noir Urbano (Policial / Crimen)",
        prompt_anchor=(
            "Neo-noir cinematic still, rain-slicked streets, harsh venetian shadow lines, wet sodium-vapor reflections, "
            "high contrast dramatic rim lighting, 50mm anamorphic lens, vertical 9:16 composition, gritty realism"
        ),
        color_grade="noir_contrast",
        audio_track="audio/urbano.wav",
        palette=("#0A0A0F", "#38BDF8", "#F8FAFC"),
    ),
    "analog_horror": VisualStylePreset(
        id="analog_horror",
        label="Terror Psicologico / Atmosferico",
        prompt_anchor=(
            "Eerie atmospheric horror film still, dim cold fluorescent and moonlight shadows, unsettling liminal space, "
            "subtle 35mm grain, eerie mist, dramatic shadows, vertical 9:16 framing, hyper-realistic"
        ),
        color_grade="analog_horror",
        audio_track="audio/minimal.wav",
        palette=("#08090C", "#EF4444", "#E2E8F0"),
    ),
    "cyberpunk_scifi": VisualStylePreset(
        id="cyberpunk_scifi",
        label="Sci-Fi / Cyberpunk Cinematografico",
        prompt_anchor=(
            "High-budget sci-fi movie still, volumetric cyan and magenta rim lighting, futuristic architecture, "
            "holographic haze, anamorphic lens flare, 24mm cinematic lens, vertical 9:16 composition, 8k render"
        ),
        color_grade="neon_scifi",
        audio_track="audio/tech.wav",
        palette=("#070B18", "#06B6D4", "#F8FAFC"),
    ),
    "urban_gritty": VisualStylePreset(
        id="urban_gritty",
        label="Relato Urbano Realista",
        prompt_anchor=(
            "Raw handheld documentary cinema still, realistic urban night lighting, authentic city textures, "
            "naturalistic skin tones, 35mm f/2.0 lens, vertical 9:16 framing, ultra-realistic photography"
        ),
        color_grade="noir_contrast",
        audio_track="audio/urbano.wav",
        palette=("#111318", "#F97316", "#F8FAFC"),
    ),
    "dramatic_realism": VisualStylePreset(
        id="dramatic_realism",
        label="Drama Emotivo / Golden Hour",
        prompt_anchor=(
            "Intimate cinema still, warm golden hour directional window light, soft dust particles in air, "
            "85mm portrait cinema lens, emotional depth of field, vertical 9:16 composition, photorealistic"
        ),
        color_grade="warm_drama",
        audio_track="audio/elegante.wav",
        palette=("#1C1917", "#D97706", "#FAFaf9"),
    ),
}


VOICE_OPTIONS: dict[str, str] = {
    "es-AR-TomasNeural": "Tomas (Argentina — Masculina, expresiva)",
    "es-AR-ElenaNeural": "Elena (Argentina — Femenina, clara/dinamica)",
    "es-MX-JorgeNeural": "Jorge (Mexico — Masculina, narrativa)",
    "es-MX-DaliaNeural": "Dalia (Mexico — Femenina, dinamica)",
    "es-ES-AlvaroNeural": "Alvaro (Espana — Masculina, relato)",
    "es-CO-GonzaloNeural": "Gonzalo (Colombia — Masculina, neutra)",
}


def get_visual_style(style_id: str | None) -> VisualStylePreset:
    key = (style_id or "pixar_fruits").strip().lower()
    return VISUAL_STYLES.get(key, VISUAL_STYLES["pixar_fruits"])
