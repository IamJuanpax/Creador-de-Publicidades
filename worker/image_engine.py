"""Paso 2: Segmentacion limpia, generacion de fondos con fallback y composicion editorial."""

import io
import itertools
import logging
import textwrap
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import requests
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import config

logger = logging.getLogger("adforge.image_engine")

_REMBG_SESSION = None


def _get_rembg_session():
    global _REMBG_SESSION
    if _REMBG_SESSION is None:
        from rembg import new_session

        logger.info("Inicializando sesion rembg (%s)...", config.REMBG_MODEL)
        _REMBG_SESSION = new_session(config.REMBG_MODEL)
    return _REMBG_SESSION


def _refine_cutout_edges(cutout: Image.Image) -> Image.Image:
    """Suaviza bordes y reduce halos claros residuales de rembg sin perder detalle."""
    rgba = np.array(cutout.convert("RGBA"))
    alpha = rgba[:, :, 3]

    # Erosion minima de 1px en la mascara binaria para limpiar halo blanco externo
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    eroded = cv2.erode(alpha, kernel, iterations=1)
    # Suavizado sutil solo en la transicion de bordes
    feathered = cv2.GaussianBlur(eroded, (3, 3), 0.7)
    # Conservar opacidad solida en el interior del producto
    final_alpha = np.where(alpha > 240, alpha, np.minimum(alpha, feathered))
    rgba[:, :, 3] = final_alpha.astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def extract_cutout(image_path: Path, output_path: Path) -> Path:
    """Elimina el fondo con rembg, refina bordes, recorta margenes y guarda cutout.png."""
    from rembg import remove

    with Image.open(image_path) as raw:
        rgba = raw.convert("RGBA")
        session = _get_rembg_session()
        cutout = remove(rgba, session=session)

    cutout = _refine_cutout_edges(cutout)
    bbox = cutout.getbbox()
    if bbox:
        cutout = cutout.crop(bbox)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cutout.save(output_path, format="PNG")
    logger.info("Cutout refinado guardado en %s (%dx%d)", output_path.name, cutout.width, cutout.height)
    return output_path


def _hex_to_rgb(hex_color: str, default: tuple[int, int, int] = (30, 41, 59)) -> tuple[int, int, int]:
    try:
        cleaned = hex_color.strip().lstrip("#")
        if len(cleaned) == 6:
            return tuple(int(cleaned[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except Exception:
        pass
    return default


class BackgroundProvider:
    """Capa abstracta con rotacion de API Keys y fallback a estudio editorial local."""

    def __init__(self) -> None:
        self._cf_cycle = itertools.cycle(config.CLOUDFLARE_API_TOKENS) if config.CLOUDFLARE_API_TOKENS else None
        self._hf_cycle = itertools.cycle(config.HF_API_TOKENS) if config.HF_API_TOKENS else None

    def generate(
        self,
        prompt: str,
        width: int,
        height: int,
        dominant_colors: list[str],
        variant_index: int = 0,
        lighting_direction: str = "hard_rim_left",
    ) -> Image.Image:
        # 1. Intentar Cloudflare Workers AI
        if config.CLOUDFLARE_ACCOUNT_ID and self._cf_cycle:
            for _ in range(len(config.CLOUDFLARE_API_TOKENS)):
                token = next(self._cf_cycle)
                img = self._try_cloudflare(prompt, width, height, token)
                if img is not None:
                    return img

        # 2. Intentar Hugging Face Inference API
        if self._hf_cycle:
            for _ in range(len(config.HF_API_TOKENS)):
                token = next(self._hf_cycle)
                img = self._try_huggingface(prompt, width, height, token)
                if img is not None:
                    return img

        # 3. Fallback local de estudio cinematografico ($0 offline)
        logger.info("Generando set de estudio cinematografico local (fallback) variante %d", variant_index + 1)
        return self._generate_studio_backdrop(width, height, dominant_colors, variant_index, lighting_direction)

    def _try_cloudflare(self, prompt: str, width: int, height: int, token: str) -> Image.Image | None:
        url = (
            f"https://api.cloudflare.com/client/v4/accounts/{config.CLOUDFLARE_ACCOUNT_ID}"
            "/ai/run/@cf/black-forest-labs/flux-1-schnell"
        )
        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json={"prompt": prompt, "num_steps": 4},
                timeout=45,
            )
            if resp.status_code == 200:
                content_type = resp.headers.get("content-type", "")
                if "application/json" in content_type:
                    import base64

                    b64 = resp.json().get("result", {}).get("image")
                    if b64:
                        img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
                        return img.resize((width, height), Image.Resampling.LANCZOS)
                else:
                    img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    return img.resize((width, height), Image.Resampling.LANCZOS)
            logger.warning("Cloudflare AI status %s: %s", resp.status_code, resp.text[:160])
        except Exception as exc:
            logger.warning("Fallo Cloudflare AI: %s", exc)
        return None

    def _try_huggingface(self, prompt: str, width: int, height: int, token: str) -> Image.Image | None:
        url = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json={"inputs": prompt},
                timeout=60,
            )
            if resp.status_code == 200 and resp.content:
                img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                return img.resize((width, height), Image.Resampling.LANCZOS)
            logger.warning("HuggingFace status %s: %s", resp.status_code, resp.text[:160])
        except Exception as exc:
            logger.warning("Fallo HuggingFace: %s", exc)
        return None

    def _generate_studio_backdrop(
        self,
        width: int,
        height: int,
        dominant_colors: list[str],
        variant_index: int,
        lighting_direction: str,
    ) -> Image.Image:
        """Crea un estudio editorial 3D-like con haz volumetrico, horizonte y grano filmico."""
        c1 = np.array(_hex_to_rgb(dominant_colors[0] if len(dominant_colors) > 0 else "#090D16"), dtype=np.float32)
        c2 = np.array(_hex_to_rgb(dominant_colors[1] if len(dominant_colors) > 1 else "#F97316"), dtype=np.float32)

        y_coords = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
        x_coords = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]

        # Direccion del spotlight principal segun esquema de iluminacion
        if lighting_direction == "hard_rim_left":
            cx, cy = 0.28, 0.34
        elif lighting_direction == "golden_hour_right":
            cx, cy = 0.74, 0.32
        elif lighting_direction == "neon_split":
            cx, cy = 0.50, 0.42
        else:
            cx, cy = 0.50, 0.25

        dist = np.sqrt(((x_coords - cx) * 1.15) ** 2 + ((y_coords - cy) * 0.85) ** 2)
        spotlight = np.clip(1.0 - dist * 1.1, 0.0, 1.0) ** 2.0

        # Haz volumetrico diagonal suave
        beam_angle = (x_coords - cx) * 0.85 + (y_coords - 0.1) * 0.52
        beam = np.exp(-((beam_angle * 3.8) ** 2)) * np.clip(1.0 - y_coords * 0.65, 0.0, 1.0)

        base = c1 * 0.5 + np.array([10, 13, 22], dtype=np.float32) * 0.5
        accent = c2 * 0.82 + np.array([255, 255, 255], dtype=np.float32) * 0.18

        rgb = (
            base[None, None, :] * (1.0 - spotlight[:, :, None] * 0.68)
            + accent[None, None, :] * (spotlight[:, :, None] * 0.68)
            + accent[None, None, :] * (beam[:, :, None] * 0.22)
        )

        # Neon split secundario en borde opuesto
        if lighting_direction == "neon_split":
            dist2 = np.sqrt(((x_coords - 0.82) * 1.2) ** 2 + ((y_coords - 0.52) * 1.0) ** 2)
            rim2 = np.clip(1.0 - dist2 * 1.35, 0.0, 1.0) ** 2.2
            cyan = np.array([14, 165, 233], dtype=np.float32)
            rgb = rgb + cyan[None, None, :] * (rim2[:, :, None] * 0.35)

        # Horizonte arquitectonico y superficie reflectante en tercio inferior
        horizon = 0.67
        floor_mask = np.clip((y_coords - horizon) / (1.0 - horizon), 0.0, 1.0)
        horizon_line = np.exp(-(((y_coords - horizon) * 65.0) ** 2))
        floor_color = base * 0.48
        rgb = (
            rgb * (1.0 - floor_mask[:, :, None] * 0.72)
            + floor_color[None, None, :] * (floor_mask[:, :, None] * 0.72)
            + accent[None, None, :] * (horizon_line[:, :, None] * 0.18)
        )

        # Particulas sutiles + grano cinematografico anti-banding
        rng = np.random.default_rng(100 + variant_index)
        grain = rng.normal(0.0, 2.6, (height, width, 3)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)

        return Image.fromarray(rgb, mode="RGB")


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/impact.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _sample_environment_light(background: Image.Image) -> tuple[int, int, int]:
    """Extrae el color ambiental dominante de la zona superior/media del fondo."""
    small = background.convert("RGB").resize((32, 32), Image.Resampling.BILINEAR)
    arr = np.array(small, dtype=np.float32)[:22, :, :]
    # Promediar pixeles mas luminosos para capturar la luz de acento del entorno
    luminance = arr.mean(axis=2)
    thresh = np.percentile(luminance, 72)
    bright_pixels = arr[luminance >= thresh]
    if len(bright_pixels) == 0:
        return (220, 225, 235)
    mean_rgb = bright_pixels.mean(axis=0)
    return tuple(int(np.clip(v, 30, 255)) for v in mean_rgb)  # type: ignore[return-value]


def _harmonize_product_lighting(
    prod: Image.Image,
    env_rgb: tuple[int, int, int],
    lighting_direction: str,
) -> Image.Image:
    """Integra tonalmente el producto y agrega rim light direccional en el borde."""
    rgb = prod.convert("RGB")
    alpha = prod.getchannel("A")

    # 1. Ajuste de micro-contraste y nitidez comercial
    rgb = ImageEnhance.Contrast(rgb).enhance(1.10)
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.15)

    # 2. Tinte ambiental sutil (10%) para igualar temperatura de color del entorno
    env_layer = Image.new("RGB", rgb.size, env_rgb)
    rgb = Image.blend(rgb, env_layer, alpha=0.10)

    # 3. Rim light direccional en el contorno del alpha
    dx, dy = 0, 4
    if lighting_direction == "hard_rim_left":
        dx, dy = 8, 5
    elif lighting_direction == "golden_hour_right":
        dx, dy = -8, 5
    elif lighting_direction == "neon_split":
        dx, dy = 7, 2

    shifted_alpha = ImageChops.offset(alpha, dx, dy)
    # Restar mascara desplazada para aislar exactamente el borde iluminado
    rim_mask = ImageChops.subtract(alpha, shifted_alpha).filter(ImageFilter.GaussianBlur(radius=3))
    rim_arr = np.array(rim_mask, dtype=np.float32) / 255.0
    rgb_arr = np.array(rgb, dtype=np.float32)

    rim_color = np.array(env_rgb, dtype=np.float32) * 0.75 + np.array([255.0, 255.0, 255.0]) * 0.25
    rgb_arr = np.clip(rgb_arr + rim_arr[:, :, None] * rim_color[None, None, :] * 0.55, 0, 255)

    harmonized = Image.fromarray(rgb_arr.astype(np.uint8), mode="RGB")
    return Image.merge("RGBA", (*harmonized.split(), alpha))


def _apply_cinematic_grade(image: Image.Image, color_grade: str) -> Image.Image:
    """Aplica color grading y vineta sutil coherente en toda la escena compuesta."""
    img = image.convert("RGB")
    if color_grade == "high_contrast_cinematic":
        img = ImageEnhance.Contrast(img).enhance(1.12)
        img = ImageEnhance.Color(img).enhance(1.06)
    elif color_grade == "warm_editorial":
        arr = np.array(img, dtype=np.float32)
        arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.04, 0, 255)
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.95, 0, 255)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    elif color_grade == "cool_tech":
        arr = np.array(img, dtype=np.float32)
        arr[:, :, 0] = np.clip(arr[:, :, 0] * 0.94, 0, 255)
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.05, 0, 255)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    elif color_grade == "neon_urban":
        img = ImageEnhance.Contrast(img).enhance(1.10)
        img = ImageEnhance.Color(img).enhance(1.14)

    # Vineta sutil periférica
    w, h = img.size
    y_c = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x_c = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    rad = np.sqrt(x_c**2 + y_c**2)
    vignette = np.clip(1.0 - (rad - 0.55) * 0.38, 0.72, 1.0)
    arr = np.array(img, dtype=np.float32) * vignette[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def _compose_product_on_bg(
    background: Image.Image,
    cutout: Image.Image,
    max_width_ratio: float = 0.68,
    max_height_ratio: float = 0.52,
    center_y_ratio: float = 0.54,
    lighting_direction: str = "hard_rim_left",
    color_grade: str = "high_contrast_cinematic",
) -> Image.Image:
    """Compone el cutout con iluminacion armonizada, sombra proyectada direccional y contacto."""
    canvas = background.convert("RGBA")
    cw, ch = canvas.size

    target_w = int(cw * max_width_ratio)
    target_h = int(ch * max_height_ratio)
    scale = min(target_w / cutout.width, target_h / cutout.height)
    new_w = max(1, int(cutout.width * scale))
    new_h = max(1, int(cutout.height * scale))
    prod = cutout.resize((new_w, new_h), Image.Resampling.LANCZOS)

    env_rgb = _sample_environment_light(background)
    prod = _harmonize_product_lighting(prod, env_rgb, lighting_direction)

    pos_x = (cw - new_w) // 2
    pos_y = int(ch * center_y_ratio) - new_h // 2

    # 1. Sombra proyectada direccional en el plano del suelo (perspectiva aplastada)
    alpha_part = prod.getchannel("A")
    shadow_sil = Image.new("RGBA", prod.size, (0, 0, 0, 0))
    shadow_sil.putalpha(alpha_part.point(lambda p: int(p * 0.45)))

    cast_h = max(24, int(new_h * 0.24))
    cast_w = int(new_w * 1.08)
    skew = 0.35 if lighting_direction == "hard_rim_left" else (-0.35 if lighting_direction == "golden_hour_right" else 0.0)
    cast_shadow = shadow_sil.resize((cast_w, cast_h), Image.Resampling.BILINEAR)
    if skew != 0.0:
        cast_shadow = cast_shadow.transform(
            (cast_w + abs(int(cast_h * skew)), cast_h),
            Image.Transform.AFFINE,
            (1, -skew, max(0, int(cast_h * skew)), 0, 1, 0),
            resample=Image.Resampling.BILINEAR,
        )

    cast_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cast_offset_x = 26 if lighting_direction == "hard_rim_left" else (-26 if lighting_direction == "golden_hour_right" else 0)
    cast_x = (cw - cast_shadow.width) // 2 + cast_offset_x
    cast_y = pos_y + new_h - int(cast_h * 0.45)
    cast_layer.paste(cast_shadow, (cast_x, cast_y))
    cast_layer = cast_layer.filter(ImageFilter.GaussianBlur(radius=20))
    canvas = Image.alpha_composite(canvas, cast_layer)

    # 2. Sombra de oclusion de contacto directa bajo la base
    contact_shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cs_draw = ImageDraw.Draw(contact_shadow)
    shadow_w = int(new_w * 0.72)
    shadow_h = max(14, int(new_h * 0.065))
    sx1 = (cw - shadow_w) // 2
    sy1 = pos_y + new_h - shadow_h // 2
    cs_draw.ellipse([sx1, sy1, sx1 + shadow_w, sy1 + shadow_h], fill=(0, 0, 0, 190))
    contact_shadow = contact_shadow.filter(ImageFilter.GaussianBlur(radius=max(8, shadow_h // 2)))
    canvas = Image.alpha_composite(canvas, contact_shadow)

    # 3. Pegar producto integrado
    canvas.paste(prod, (pos_x, pos_y), prod)

    # 4. Color grading unificado de la escena
    graded = _apply_cinematic_grade(canvas.convert("RGB"), color_grade)
    return graded.convert("RGBA")


def _overlay_ad_typography(
    image: Image.Image,
    hook: str,
    subheadline: str,
    cta: str,
    angle_type: str,
    price_tag: str | None,
    accent_hex: str,
    logo_path: Path | None = None,
) -> Image.Image:
    """Agrega tipografia editorial de alto contraste respetando safe-zones."""
    canvas = image.copy().convert("RGBA")
    w, h = canvas.size
    is_vertical = h > w

    # Scrim cinematografico superior e inferior
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(scrim)
    top_h = int(h * 0.32)
    bot_h = int(h * 0.30)
    for y in range(top_h):
        alpha = int(195 * (1.0 - y / top_h) ** 1.35)
        s_draw.line([(0, y), (w, y)], fill=(6, 9, 18, alpha))
    for y in range(h - bot_h, h):
        alpha = int(210 * ((y - (h - bot_h)) / bot_h) ** 1.25)
        s_draw.line([(0, y), (w, y)], fill=(6, 9, 18, alpha))
    canvas = Image.alpha_composite(canvas, scrim)

    draw = ImageDraw.Draw(canvas)
    accent_rgb = _hex_to_rgb(accent_hex, (249, 115, 22))

    # Safe zones estrictas (Reels / TikTok / Feed)
    top_margin = int(h * (0.10 if is_vertical else 0.065))
    side_margin = int(w * 0.08)
    text_max_w = w - side_margin * 2

    if logo_path and logo_path.exists():
        try:
            with Image.open(logo_path) as lg:
                logo = lg.convert("RGBA")
                logo.thumbnail((150, 62), Image.Resampling.LANCZOS)
                canvas.paste(logo, (side_margin, int(h * 0.04)), logo)
        except Exception as exc:
            logger.warning("No se pudo superponer logo: %s", exc)

    # Kicker / Badge de categoria arriba del hook
    kicker_font = _load_font(22 if is_vertical else 20, bold=True)
    kicker_text = angle_type.split("/")[0].strip().upper()
    kb = draw.textbbox((0, 0), kicker_text, font=kicker_font)
    kw = (kb[2] - kb[0]) + 32
    kh = (kb[3] - kb[1]) + 14
    kx = (w - kw) // 2
    draw.rounded_rectangle([kx, top_margin, kx + kw, top_margin + kh], radius=kh // 2, fill=(*accent_rgb, 240))
    draw.text((kx + 16, top_margin + 6), kicker_text, font=kicker_font, fill=(255, 255, 255, 255))

    # Hook principal fuerte
    hook_font = _load_font(70 if is_vertical else 60, bold=True)
    wrapped_hook = textwrap.wrap(hook.upper(), width=18 if is_vertical else 22)[:3]
    curr_y = top_margin + kh + 18
    for line in wrapped_hook:
        bbox = draw.textbbox((0, 0), line, font=hook_font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        tx = (w - lw) // 2
        draw.text((tx + 3, curr_y + 3), line, font=hook_font, fill=(0, 0, 0, 200))
        draw.text((tx, curr_y), line, font=hook_font, fill=(255, 255, 255, 255))
        curr_y += lh + 10

    # Subheadline
    sub_font = _load_font(31 if is_vertical else 27, bold=False)
    wrapped_sub = textwrap.wrap(subheadline, width=34 if is_vertical else 38)[:2]
    curr_y += 10
    for line in wrapped_sub:
        bbox = draw.textbbox((0, 0), line, font=sub_font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        tx = (w - lw) // 2
        draw.text((tx, curr_y), line, font=sub_font, fill=(226, 232, 240, 245))
        curr_y += lh + 6

    bottom_anchor = int(h * (0.83 if is_vertical else 0.87))
    if price_tag:
        price_font = _load_font(40, bold=True)
        pb = draw.textbbox((0, 0), price_tag, font=price_font)
        pw = (pb[2] - pb[0]) + 46
        ph = (pb[3] - pb[1]) + 22
        px = (w - pw) // 2
        py = bottom_anchor - ph - 78
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=ph // 2, fill=(*accent_rgb, 250))
        draw.text((px + 23, py + 9), price_tag, font=price_font, fill=(255, 255, 255, 255))

    cta_font = _load_font(30, bold=True)
    cta_upper = cta.upper()
    cb = draw.textbbox((0, 0), cta_upper, font=cta_font)
    cw_box = min(text_max_w, (cb[2] - cb[0]) + 60)
    ch_box = (cb[3] - cb[1]) + 28
    cx = (w - cw_box) // 2
    cy = bottom_anchor - ch_box // 2
    draw.rounded_rectangle([cx, cy, cx + cw_box, cy + ch_box], radius=ch_box // 2, fill=(255, 255, 255, 250))
    draw.text((cx + (cw_box - (cb[2] - cb[0])) // 2, cy + 12), cta_upper, font=cta_font, fill=(9, 13, 22, 255))

    return canvas.convert("RGB")


def generate_creative_images(
    cutout_path: Path,
    strategy: dict[str, Any],
    work_dir: Path,
    price_tag: str | None = None,
    logo_path: Path | None = None,
) -> dict[str, Any]:
    """Genera 3 fondos con direccion de arte diferenciada y 6 piezas estaticas (1:1 y 9:16)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    provider = BackgroundProvider()
    cutout = Image.open(cutout_path).convert("RGBA")

    colors = strategy.get("dominant_colors") or ["#090D16", "#F97316", "#F8FAFC"]
    accent_hex = colors[1] if len(colors) > 1 else colors[0]
    angles = strategy.get("angles", [])[:3]

    bg_paths: list[Path] = []
    image_paths: list[Path] = []

    specs = [
        (1080, 1920, "9x16"),
        (1080, 1080, "1x1"),
        (1080, 1920, "9x16"),
    ]

    for idx, angle in enumerate(angles):
        w, h, tag = specs[idx % len(specs)]
        lighting_dir = angle.get("lighting_direction", "hard_rim_left")
        color_grade = angle.get("color_grade", "high_contrast_cinematic")

        bg = provider.generate(
            prompt=angle.get("background_prompt", "Dramatic commercial studio podium, rim lighting, 8k"),
            width=w,
            height=h,
            dominant_colors=colors,
            variant_index=idx,
            lighting_direction=lighting_dir,
        )
        bg_file = work_dir / f"bg_{idx + 1}.png"
        bg.save(bg_file, format="PNG")
        bg_paths.append(bg_file)

        composed = _compose_product_on_bg(
            bg,
            cutout,
            max_width_ratio=0.68 if h > w else 0.56,
            max_height_ratio=0.44 if h > w else 0.50,
            center_y_ratio=0.55 if h > w else 0.53,
            lighting_direction=lighting_dir,
            color_grade=color_grade,
        )

        # 1) Version limpia editorial (sin texto)
        clean_file = work_dir / f"clean_{idx + 1}_{tag}.png"
        composed.convert("RGB").save(clean_file, format="PNG")
        image_paths.append(clean_file)

        # 2) Version con tipografia de campana lista para pautar
        ad_img = _overlay_ad_typography(
            composed,
            hook=angle.get("hook", "Domina tu estilo"),
            subheadline=angle.get("subheadline", ""),
            cta=angle.get("cta", "Compra hoy"),
            angle_type=angle.get("angle_type", "Campana"),
            price_tag=price_tag,
            accent_hex=accent_hex,
            logo_path=logo_path,
        )
        ad_file = work_dir / f"ad_{idx + 1}_{tag}.png"
        ad_img.save(ad_file, format="PNG")
        image_paths.append(ad_file)

    return {
        "backgrounds": bg_paths,
        "images": image_paths,
    }
