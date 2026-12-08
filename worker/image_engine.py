"""Paso 2: Segmentacion de producto (rembg), generacion de fondos con fallback y composicion."""

import io
import itertools
import logging
import textwrap
from pathlib import Path
from typing import Any

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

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


def extract_cutout(image_path: Path, output_path: Path) -> Path:
    """Elimina el fondo con rembg, recorta bordes transparentes y guarda cutout.png."""
    from rembg import remove

    with Image.open(image_path) as raw:
        rgba = raw.convert("RGBA")
        session = _get_rembg_session()
        cutout = remove(rgba, session=session)

    bbox = cutout.getbbox()
    if bbox:
        cutout = cutout.crop(bbox)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cutout.save(output_path, format="PNG")
    logger.info("Cutout guardado en %s (%dx%d)", output_path.name, cutout.width, cutout.height)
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
    """Capa abstracta con rotacion de API Keys y fallback a estudio local."""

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

        # 3. Fallback local de estudio con Pillow + NumPy ($0 offline)
        logger.info("Generando fondo de estudio local (fallback) variante %d", variant_index + 1)
        return self._generate_studio_backdrop(width, height, dominant_colors, variant_index)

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
    ) -> Image.Image:
        """Crea un fondo fotografico de estudio con degradado radial, suelo y luz ambiental."""
        c1 = np.array(_hex_to_rgb(dominant_colors[0] if len(dominant_colors) > 0 else "#0F172A"), dtype=np.float32)
        c2 = np.array(_hex_to_rgb(dominant_colors[1] if len(dominant_colors) > 1 else "#4F46E5"), dtype=np.float32)

        # Variar direccion y brillo segun el angulo
        y_coords = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
        x_coords = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]

        cx = 0.5 + (variant_index - 1) * 0.12
        cy = 0.42
        dist = np.sqrt(((x_coords - cx) * 1.1) ** 2 + ((y_coords - cy) * 0.9) ** 2)
        spotlight = np.clip(1.0 - dist * 1.15, 0.0, 1.0) ** 1.6

        # Base oscura elegante + spotlight de color de acento
        base = c1 * 0.55 + np.array([15, 18, 28], dtype=np.float32) * 0.45
        accent = c2 * 0.75 + np.array([255, 255, 255], dtype=np.float32) * 0.25

        rgb = base[None, None, :] * (1.0 - spotlight[:, :, None] * 0.75) + accent[None, None, :] * (
            spotlight[:, :, None] * 0.75
        )

        # Suelo / superficie sutil en el tercio inferior
        horizon = 0.68
        floor_mask = np.clip((y_coords - horizon) / (1.0 - horizon), 0.0, 1.0)
        floor_color = base * 0.65
        rgb = rgb * (1.0 - floor_mask[:, :, None] * 0.55) + floor_color[None, None, :] * (
            floor_mask[:, :, None] * 0.55
        )

        # Ruido sutil anti-banding
        rng = np.random.default_rng(42 + variant_index)
        noise = rng.normal(0.0, 2.2, (height, width, 3)).astype(np.float32)
        rgb = np.clip(rgb + noise, 0, 255).astype(np.uint8)

        return Image.fromarray(rgb, mode="RGB")


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/calibrib.ttf",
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


def _compose_product_on_bg(
    background: Image.Image,
    cutout: Image.Image,
    max_width_ratio: float = 0.68,
    max_height_ratio: float = 0.52,
    center_y_ratio: float = 0.54,
) -> Image.Image:
    """Compone el cutout con sombra de contacto y sombra difusa realista sobre el fondo."""
    canvas = background.convert("RGBA")
    cw, ch = canvas.size

    # Escalar cutout preservando aspecto
    target_w = int(cw * max_width_ratio)
    target_h = int(ch * max_height_ratio)
    scale = min(target_w / cutout.width, target_h / cutout.height)
    new_w = max(1, int(cutout.width * scale))
    new_h = max(1, int(cutout.height * scale))
    prod = cutout.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # Ligero realce de contraste/nitidez para que el producto destaque
    rgb_part = ImageEnhance.Contrast(prod.convert("RGB")).enhance(1.06)
    alpha_part = prod.getchannel("A")
    prod = Image.merge("RGBA", (*rgb_part.split(), alpha_part))

    pos_x = (cw - new_w) // 2
    pos_y = int(ch * center_y_ratio) - new_h // 2

    # 1. Sombra de contacto eliptica en la base del producto
    contact_shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cs_draw = ImageDraw.Draw(contact_shadow)
    shadow_w = int(new_w * 0.78)
    shadow_h = max(16, int(new_h * 0.08))
    sx1 = (cw - shadow_w) // 2
    sy1 = pos_y + new_h - shadow_h // 2
    cs_draw.ellipse([sx1, sy1, sx1 + shadow_w, sy1 + shadow_h], fill=(0, 0, 0, 145))
    contact_shadow = contact_shadow.filter(ImageFilter.GaussianBlur(radius=max(10, shadow_h // 2)))
    canvas = Image.alpha_composite(canvas, contact_shadow)

    # 2. Sombra paralela difusa del objeto
    drop_alpha = alpha_part.point(lambda p: int(p * 0.42))
    drop_shadow = Image.new("RGBA", prod.size, (0, 0, 0, 0))
    drop_shadow.putalpha(drop_alpha)
    drop_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    drop_layer.paste(drop_shadow, (pos_x + 12, pos_y + 22))
    drop_layer = drop_layer.filter(ImageFilter.GaussianBlur(radius=24))
    canvas = Image.alpha_composite(canvas, drop_layer)

    # 3. Pegar producto
    canvas.paste(prod, (pos_x, pos_y), prod)
    return canvas


def _overlay_ad_typography(
    image: Image.Image,
    hook: str,
    subheadline: str,
    cta: str,
    price_tag: str | None,
    accent_hex: str,
    logo_path: Path | None = None,
) -> Image.Image:
    """Agrega tipografia publicitaria de alto contraste respetando safe-zones."""
    canvas = image.copy().convert("RGBA")
    w, h = canvas.size
    is_vertical = h > w

    # Scrim degradado superior e inferior para legibilidad
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(scrim)
    top_h = int(h * 0.30)
    bot_h = int(h * 0.28)
    for y in range(top_h):
        alpha = int(175 * (1.0 - y / top_h) ** 1.4)
        s_draw.line([(0, y), (w, y)], fill=(8, 12, 22, alpha))
    for y in range(h - bot_h, h):
        alpha = int(195 * ((y - (h - bot_h)) / bot_h) ** 1.3)
        s_draw.line([(0, y), (w, y)], fill=(8, 12, 22, alpha))
    canvas = Image.alpha_composite(canvas, scrim)

    draw = ImageDraw.Draw(canvas)
    accent_rgb = _hex_to_rgb(accent_hex, (99, 102, 241))

    # Safe zones (Reels/TikTok dejan margen arriba/abajo y derecha)
    top_margin = int(h * (0.11 if is_vertical else 0.07))
    side_margin = int(w * 0.08)
    text_max_w = w - side_margin * 2

    # Logo opcional
    if logo_path and logo_path.exists():
        try:
            with Image.open(logo_path) as lg:
                logo = lg.convert("RGBA")
                logo.thumbnail((150, 64), Image.Resampling.LANCZOS)
                canvas.paste(logo, (side_margin, int(h * 0.04)), logo)
        except Exception as exc:
            logger.warning("No se pudo superponer logo: %s", exc)

    # Hook principal
    hook_font = _load_font(62 if is_vertical else 54, bold=True)
    wrapped_hook = textwrap.wrap(hook.upper(), width=20 if is_vertical else 24)[:3]
    curr_y = top_margin
    for line in wrapped_hook:
        bbox = draw.textbbox((0, 0), line, font=hook_font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        tx = (w - lw) // 2
        draw.text((tx + 2, curr_y + 2), line, font=hook_font, fill=(0, 0, 0, 180))
        draw.text((tx, curr_y), line, font=hook_font, fill=(255, 255, 255, 255))
        curr_y += lh + 10

    # Subheadline
    sub_font = _load_font(32 if is_vertical else 28, bold=False)
    wrapped_sub = textwrap.wrap(subheadline, width=34 if is_vertical else 38)[:2]
    curr_y += 8
    for line in wrapped_sub:
        bbox = draw.textbbox((0, 0), line, font=sub_font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        tx = (w - lw) // 2
        draw.text((tx, curr_y), line, font=sub_font, fill=(226, 232, 240, 240))
        curr_y += lh + 6

    # Badge de precio si existe
    bottom_anchor = int(h * (0.83 if is_vertical else 0.87))
    if price_tag:
        price_font = _load_font(38, bold=True)
        pb = draw.textbbox((0, 0), price_tag, font=price_font)
        pw = (pb[2] - pb[0]) + 44
        ph = (pb[3] - pb[1]) + 24
        px = (w - pw) // 2
        py = bottom_anchor - ph - 76
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=ph // 2, fill=(*accent_rgb, 245))
        draw.text((px + 22, py + 10), price_tag, font=price_font, fill=(255, 255, 255, 255))

    # CTA Pill
    cta_font = _load_font(30, bold=True)
    cb = draw.textbbox((0, 0), cta, font=cta_font)
    cw_box = min(text_max_w, (cb[2] - cb[0]) + 56)
    ch_box = (cb[3] - cb[1]) + 28
    cx = (w - cw_box) // 2
    cy = bottom_anchor - ch_box // 2
    draw.rounded_rectangle([cx, cy, cx + cw_box, cy + ch_box], radius=ch_box // 2, fill=(255, 255, 255, 245))
    draw.text((cx + (cw_box - (cb[2] - cb[0])) // 2, cy + 12), cta, font=cta_font, fill=(15, 23, 42, 255))

    return canvas.convert("RGB")


def generate_creative_images(
    cutout_path: Path,
    strategy: dict[str, Any],
    work_dir: Path,
    price_tag: str | None = None,
    logo_path: Path | None = None,
) -> dict[str, Any]:
    """Genera 3 fondos y 6 piezas estaticas (limpias + con tipografia en 1:1 y 9:16)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    provider = BackgroundProvider()
    cutout = Image.open(cutout_path).convert("RGBA")

    colors = strategy.get("dominant_colors") or ["#0F172A", "#6366F1", "#F8FAFC"]
    accent_hex = colors[1] if len(colors) > 1 else colors[0]
    angles = strategy.get("angles", [])[:3]

    bg_paths: list[Path] = []
    image_paths: list[Path] = []

    # Formatos alternados para cubrir 9:16 y 1:1 (6 imagenes totales)
    specs = [
        (1080, 1920, "9x16"),
        (1080, 1080, "1x1"),
        (1080, 1920, "9x16"),
    ]

    for idx, angle in enumerate(angles):
        w, h, tag = specs[idx % len(specs)]
        bg = provider.generate(
            prompt=angle.get("background_prompt", "Minimalist studio podium, soft light"),
            width=w,
            height=h,
            dominant_colors=colors,
            variant_index=idx,
        )
        bg_file = work_dir / f"bg_{idx + 1}.png"
        bg.save(bg_file, format="PNG")
        bg_paths.append(bg_file)

        composed = _compose_product_on_bg(
            bg,
            cutout,
            max_width_ratio=0.68 if h > w else 0.56,
            max_height_ratio=0.45 if h > w else 0.52,
            center_y_ratio=0.54 if h > w else 0.52,
        )

        # 1) Version limpia (sin texto)
        clean_file = work_dir / f"clean_{idx + 1}_{tag}.png"
        composed.convert("RGB").save(clean_file, format="PNG")
        image_paths.append(clean_file)

        # 2) Version con tipografia lista para pautar
        ad_img = _overlay_ad_typography(
            composed,
            hook=angle.get("hook", "Descubri la diferencia"),
            subheadline=angle.get("subheadline", ""),
            cta=angle.get("cta", "Compra hoy"),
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
