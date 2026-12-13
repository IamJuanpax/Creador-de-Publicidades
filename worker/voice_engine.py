"""Etapa 2: Generacion de voz en off (edge-tts gratuito con fallback local) y tiempos de subtitulos."""

import asyncio
import logging
import math
import subprocess
import wave
from pathlib import Path
from typing import Any

import config

logger = logging.getLogger("adforge.voice_engine")


def _measure_audio_duration(audio_path: Path) -> float:
    """Devuelve la duracion real en segundos de un archivo MP3 o WAV."""
    suffix = audio_path.suffix.lower()
    if suffix == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                if rate > 0:
                    return round(frames / float(rate), 2)
        except Exception:
            pass
    try:
        from mutagen import File as MutagenFile

        mf = MutagenFile(str(audio_path))
        if mf is not None and mf.info is not None and getattr(mf.info, "length", 0) > 0:
            return round(float(mf.info.length), 2)
    except Exception as exc:
        logger.warning("No se pudo medir duracion con mutagen (%s): %s", audio_path.name, exc)
    return 4.5


def _generate_windows_sapi_wav(text: str, out_wav: Path) -> bool:
    """Fallback offline usando Windows System.Speech.Synthesis (100% local)."""
    safe_text = text.replace("'", "''").replace('"', " ")
    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.SetOutputToWaveFile('{str(out_wav)}'); "
        f"$s.Speak('{safe_text}'); "
        "$s.Dispose();"
    )
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=25,
        )
        return proc.returncode == 0 and out_wav.exists() and out_wav.stat().st_size > 1000
    except Exception as exc:
        logger.warning("Fallback SAPI fallo: %s", exc)
        return False


def _generate_timed_silent_wav(duration_sec: float, out_wav: Path) -> Path:
    """Ultimo respaldo deterministico: genera un WAV silencioso con duracion exacta."""
    sample_rate = 22050
    num_samples = max(sample_rate, int(sample_rate * max(2.5, duration_sec)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * num_samples)
    return out_wav


async def _synthesize_edge_tts(text: str, voice: str, out_mp3: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+4%")
    await communicate.save(str(out_mp3))


def build_subtitle_chunks(text: str, duration_sec: float, max_words: int = 4) -> list[dict[str, Any]]:
    """Divide la narracion en bloques de 3-4 palabras sincronizados proporcionalmente a la duracion."""
    words = [w for w in text.strip().split() if w]
    if not words:
        return []

    chunks_text: list[str] = []
    for i in range(0, len(words), max_words):
        chunks_text.append(" ".join(words[i : i + max_words]))

    total_chars = sum(len(c) for c in chunks_text) or 1
    result: list[dict[str, Any]] = []
    cursor = 0.0
    for idx, chunk in enumerate(chunks_text):
        share = (len(chunk) / total_chars) * duration_sec
        end = duration_sec if idx == len(chunks_text) - 1 else min(duration_sec, cursor + share)
        result.append(
            {
                "text": chunk,
                "startSec": round(cursor, 3),
                "endSec": round(max(cursor + 0.25, end), 3),
            }
        )
        cursor = end
    return result


def generate_scene_voices(
    scenes: list[dict[str, Any]],
    work_dir: Path,
    voice_id: str | None = None,
) -> list[dict[str, Any]]:
    """Genera el audio de narracion para cada escena y devuelve rutas, duracion real y subtitulos."""
    voice = voice_id or config.DEFAULT_VOICE
    work_dir.mkdir(parents=True, exist_ok=True)
    enriched: list[dict[str, Any]] = []

    for idx, scene in enumerate(scenes, start=1):
        order = int(scene.get("scene_order") or idx)
        text = (scene.get("narration_text") or "").strip()
        est_dur = float(scene.get("estimated_duration_sec") or max(3.5, math.ceil(len(text.split()) / 2.5)))

        mp3_path = work_dir / f"scene_{order:02d}.mp3"
        wav_path = work_dir / f"scene_{order:02d}.wav"
        audio_path: Path | None = None

        # 1. Proveedor principal gratuito: edge-tts (voces neurales de Microsoft)
        if text:
            try:
                asyncio.run(_synthesize_edge_tts(text, voice, mp3_path))
                if mp3_path.exists() and mp3_path.stat().st_size > 500:
                    audio_path = mp3_path
            except Exception as exc:
                logger.warning("edge-tts fallo en escena %d (%s). Probando fallback local.", order, exc)

        # 2. Fallback local: Windows SAPI
        if audio_path is None and text:
            if _generate_windows_sapi_wav(text, wav_path):
                audio_path = wav_path

        # 3. Ultimo respaldo offline: WAV temporizado
        if audio_path is None:
            audio_path = _generate_timed_silent_wav(est_dur, wav_path)

        real_duration = _measure_audio_duration(audio_path)
        # Anadir 0.25s de respiracion natural entre escenas
        scene_duration = round(max(2.5, real_duration + 0.25), 2)
        subtitles = build_subtitle_chunks(text, real_duration)

        logger.info("Voz escena %02d lista (%s, %.2fs)", order, audio_path.name, scene_duration)
        enriched.append(
            {
                **scene,
                "scene_order": order,
                "audio_local_path": str(audio_path),
                "actual_duration_sec": scene_duration,
                "subtitles": subtitles,
            }
        )

    return enriched
