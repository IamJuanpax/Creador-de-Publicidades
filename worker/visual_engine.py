"""Etapa 3: Generacion visual 9:16 anclada a Story Bible con cache de continuidad y fallback."""

import io
import itertools
import logging
import re
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import requests
from PIL import Image, ImageEnhance

import config
from story_presets import get_visual_style

logger = logging.getLogger("adforge.visual_engine")

TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920


def _slug(val: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", val.strip().lower()).strip("_")


def _hex_to_rgb(hex_color: str, default: tuple[int, int, int] = (15, 23, 42)) -> tuple[int, int, int]:
    try:
        cleaned = hex_color.strip().lstrip("#")
        if len(cleaned) == 6:
            return tuple(int(cleaned[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except Exception:
        pass
    return default


def _build_anchored_prompt(
    scene_prompt: str,
    story_bible: dict[str, Any],
    visual_style_id: str,
    scene_type: str = "story_action",
) -> str:
    """Inyecta el ancla estetica y los rasgos de la Story Bible en cada escena."""
    style = get_visual_style(visual_style_id)
    aesthetic = story_bible.get("visual_aesthetic") or style.prompt_anchor

    chars = story_bible.get("characters") or []
    char_summary = "; ".join(
        f"{c.get('name', 'character')}: {c.get('visual_traits', '')}"
        for c in chars[:2]
        if c.get("visual_traits")
    )

    parts = [scene_prompt.strip()]
    if char_summary and not any(c.get("visual_traits", "")[:25].lower() in scene_prompt.lower() for c in chars[:2]):
        parts.append(f"Character continuity reference: {char_summary}.")
    if scene_type == "narrator_cam":
        parts.append("Framing: expressive character looking directly at camera, mouth open speaking, animated hand gestures.")
    else:
        parts.append("Framing: dynamic cinematic action shot showing the story unfolding in motion.")
    parts.append(f"Visual style: {aesthetic}.")
    parts.append("Vertical 9:16 frame, rich lighting, no text, no subtitles, no speech bubbles, no watermark.")
    return " ".join(parts)


class VisualProvider:
    """Proveedor modular: Cloudflare Workers AI -> Hugging Face -> Lienzo atmosferico local."""

    def __init__(self) -> None:
        self._cf_cycle = itertools.cycle(config.CLOUDFLARE_API_TOKENS) if config.CLOUDFLARE_API_TOKENS else None
        self._hf_cycle = itertools.cycle(config.HF_API_TOKENS) if config.HF_API_TOKENS else None

    def generate(self, prompt: str, palette: tuple[str, str, str], seed_idx: int) -> Image.Image:
        if config.CLOUDFLARE_ACCOUNT_ID and self._cf_cycle:
            for _ in range(len(config.CLOUDFLARE_API_TOKENS)):
                token = next(self._cf_cycle)
                img = self._try_cloudflare(prompt, token)
                if img is not None:
                    return img

        if self._hf_cycle:
            for _ in range(len(config.HF_API_TOKENS)):
                token = next(self._hf_cycle)
                img = self._try_huggingface(prompt, token)
                if img is not None:
                    return img

        logger.info("Generando visual atmosferico local (fallback) escena %d", seed_idx + 1)
        return self._generate_cinematic_fallback(palette, seed_idx)

    def _try_cloudflare(self, prompt: str, token: str) -> Image.Image | None:
        url = (
            f"https://api.cloudflare.com/client/v4/accounts/{config.CLOUDFLARE_ACCOUNT_ID}"
            "/ai/run/@cf/black-forest-labs/flux-1-schnell"
        )
        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json={"prompt": prompt, "steps": 4},
                timeout=50,
            )
            if resp.status_code == 200:
                ctype = resp.headers.get("content-type", "")
                if "application/json" in ctype:
                    import base64

                    b64 = resp.json().get("result", {}).get("image")
                    if b64:
                        img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
                        return self._fit_vertical(img)
                else:
                    img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    return self._fit_vertical(img)
            logger.warning("Cloudflare AI status %s: %s", resp.status_code, resp.text[:160])
        except Exception as exc:
            logger.warning("Fallo Cloudflare AI: %s", exc)
        return None

    def _try_huggingface(self, prompt: str, token: str) -> Image.Image | None:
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
                return self._fit_vertical(img)
            logger.warning("HuggingFace status %s: %s", resp.status_code, resp.text[:160])
        except Exception as exc:
            logger.warning("Fallo HuggingFace: %s", exc)
        return None

    def _fit_vertical(self, img: Image.Image) -> Image.Image:
        """Recorta inteligentemente al centro en proporcion 9:16 y escala a 1080x1920."""
        target_ratio = TARGET_WIDTH / TARGET_HEIGHT
        w, h = img.size
        src_ratio = w / h
        if src_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            img = img.crop((left, 0, left + new_w, h))
        elif src_ratio < target_ratio:
            new_h = int(w / target_ratio)
            top = (h - new_h) // 2
            img = img.crop((0, top, w, top + new_h))
        return img.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.Resampling.LANCZOS)

    def _generate_cinematic_fallback(self, palette: tuple[str, str, str], seed_idx: int) -> Image.Image:
        """Genera un fotograma atmosferico cinematografico 9:16 offline con niebla y haz de luz."""
        c1 = np.array(_hex_to_rgb(palette[0]), dtype=np.float32)
        c2 = np.array(_hex_to_rgb(palette[1]), dtype=np.float32)

        y = np.linspace(0.0, 1.0, TARGET_HEIGHT, dtype=np.float32)[:, None]
        x = np.linspace(0.0, 1.0, TARGET_WIDTH, dtype=np.float32)[None, :]

        cx = 0.25 + ((seed_idx * 0.23) % 0.55)
        cy = 0.28 + ((seed_idx * 0.11) % 0.22)
        dist = np.sqrt(((x - cx) * 1.1) ** 2 + ((y - cy) * 0.85) ** 2)
        glow = np.clip(1.0 - dist * 1.15, 0.0, 1.0) ** 2.1

        beam = np.exp(-((((x - cx) * 0.9 + (y - 0.1) * 0.45) * 4.0) ** 2)) * np.clip(1.0 - y * 0.5, 0.0, 1.0)
        horizon = 0.68
        floor = np.clip((y - horizon) / (1.0 - horizon), 0.0, 1.0)

        base = c1 * 0.65 + np.array([8, 10, 18], dtype=np.float32) * 0.35
        rgb = (
            base[None, None, :] * (1.0 - glow[:, :, None] * 0.65)
            + c2[None, None, :] * (glow[:, :, None] * 0.65 + beam[:, :, None] * 0.24)
        )
        rgb = rgb * (1.0 - floor[:, :, None] * 0.68) + (base * 0.45)[None, None, :] * (floor[:, :, None] * 0.68)

        rng = np.random.default_rng(700 + seed_idx)
        grain = rng.normal(0.0, 2.8, (TARGET_HEIGHT, TARGET_WIDTH, 3)).astype(np.float32)
        img = Image.fromarray(np.clip(rgb + grain, 0, 255).astype(np.uint8), mode="RGB")
        return ImageEnhance.Contrast(img).enhance(1.08)


def generate_scene_visuals(
    series_id: str,
    visual_style: str,
    story_bible: dict[str, Any],
    scenes: list[dict[str, Any]],
    work_dir: Path,
) -> list[dict[str, Any]]:
    """Genera o reutiliza visuales 1080x1920 consistentes para cada escena del episodio."""
    work_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = config.SERIES_CACHE_DIR / _slug(series_id)
    cache_dir.mkdir(parents=True, exist_ok=True)

    style = get_visual_style(visual_style)
    provider = VisualProvider()
    enriched: list[dict[str, Any]] = []

    for idx, scene in enumerate(scenes):
        order = int(scene.get("scene_order") or (idx + 1))
        out_path = work_dir / f"scene_{order:02d}.png"
        reuse_key = _slug(scene.get("reuse_scene_key") or "")
        cached_file = (cache_dir / f"{reuse_key}.png") if reuse_key else None

        if cached_file and cached_file.exists():
            shutil.copy2(cached_file, out_path)
            logger.info("Escena %02d reutilizada desde cache de serie (%s)", order, reuse_key)
        else:
            full_prompt = _build_anchored_prompt(
                scene.get("visual_prompt") or "Dark atmospheric cinematic scene",
                story_bible,
                visual_style,
                scene_type=scene.get("scene_type", "story_action"),
            )
            img = provider.generate(full_prompt, style.palette, idx)
            img.save(out_path, format="PNG")
            if cached_file:
                shutil.copy2(out_path, cached_file)
            logger.info("Visual escena %02d generado (%s)", order, out_path.name)

        enriched.append({**scene, "visual_local_path": str(out_path)})

    return enriched
