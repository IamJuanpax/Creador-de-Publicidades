"""Etapa 2: Generacion de voz en off con marcas de palabra exactas y envolvente 30fps."""

import asyncio
import logging
import math
import subprocess
import wave
from pathlib import Path
from typing import Any

import config

logger = logging.getLogger("adforge.voice_engine")

FPS = 30


def _measure_audio_duration(audio_path: Path) -> float:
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
    return 4.0


def _generate_windows_sapi_wav(text: str, out_wav: Path) -> bool:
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
    sample_rate = 22050
    num_samples = max(sample_rate, int(sample_rate * max(2.5, duration_sec)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * num_samples)
    return out_wav


async def _synthesize_edge_tts_with_words(text: str, voice: str, out_mp3: Path) -> list[dict[str, Any]]:
    """Sintetiza MP3 con edge-tts y captura WordBoundary exactos en segundos."""
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+8%")
    word_events: list[dict[str, Any]] = []

    with open(out_mp3, "wb") as audio_file:
        async for chunk in communicate.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_file.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_sec = float(chunk.get("offset", 0)) / 10_000_000.0
                dur_sec = max(0.08, float(chunk.get("duration", 0)) / 10_000_000.0)
                word = str(chunk.get("text", "")).strip()
                if word:
                    word_events.append(
                        {
                            "text": word,
                            "startSec": round(start_sec, 3),
                            "endSec": round(start_sec + dur_sec, 3),
                        }
                    )
    return word_events


def _group_word_subtitles(
    word_events: list[dict[str, Any]],
    fallback_text: str,
    duration_sec: float,
    max_words: int = 3,
) -> list[dict[str, Any]]:
    """Agrupa palabras en bloques de 2-3 palabras sincronizadas con tiempos reales."""
    if word_events:
        grouped: list[dict[str, Any]] = []
        for i in range(0, len(word_events), max_words):
            slice_w = word_events[i : i + max_words]
            grouped.append(
                {
                    "text": " ".join(w["text"] for w in slice_w),
                    "startSec": slice_w[0]["startSec"],
                    "endSec": max(slice_w[-1]["endSec"], slice_w[0]["startSec"] + 0.25),
                }
            )
        return grouped

    # Fallback proporcional si no hay WordBoundary
    words = [w for w in fallback_text.strip().split() if w]
    if not words:
        return []
    chunks = [" ".join(words[i : i + max_words]) for i in range(0, len(words), max_words)]
    total_chars = sum(len(c) for c in chunks) or 1
    result: list[dict[str, Any]] = []
    cursor = 0.0
    for idx, ch in enumerate(chunks):
        share = (len(ch) / total_chars) * duration_sec
        end = duration_sec if idx == len(chunks) - 1 else min(duration_sec, cursor + share)
        result.append({"text": ch, "startSec": round(cursor, 3), "endSec": round(max(cursor + 0.25, end), 3)})
        cursor = end
    return result


def _build_speech_envelope(
    word_events: list[dict[str, Any]],
    total_duration_sec: float,
) -> list[float]:
    """Genera una envolvente 0.0..1.0 a 30fps para animar el personaje al ritmo de la voz."""
    total_frames = max(60, int(round(total_duration_sec * FPS)))
    envelope: list[float] = []
    for f in range(total_frames):
        t = f / float(FPS)
        if word_events:
            active = any(w["startSec"] <= t <= (w["endSec"] + 0.05) for w in word_events)
            # Oscilacion silabica suave mientras habla
            val = (0.65 + 0.35 * abs(math.sin(f * 0.85))) if active else 0.0
        else:
            val = 0.5 + 0.35 * abs(math.sin(f * 0.7)) if t < max(0.5, total_duration_sec - 0.3) else 0.0
        envelope.append(round(val, 2))
    return envelope


def generate_scene_voices(
    scenes: list[dict[str, Any]],
    work_dir: Path,
    voice_id: str | None = None,
) -> list[dict[str, Any]]:
    """Genera el audio por escena con edge-tts, subtitulos exactos y envolvente 30fps."""
    voice = voice_id or config.DEFAULT_VOICE
    work_dir.mkdir(parents=True, exist_ok=True)
    enriched: list[dict[str, Any]] = []

    for idx, scene in enumerate(scenes, start=1):
        order = int(scene.get("scene_order") or idx)
        text = (scene.get("narration_text") or "").strip()
        est_dur = float(scene.get("estimated_duration_sec") or max(3.0, math.ceil(len(text.split()) / 2.8)))

        mp3_path = work_dir / f"scene_{order:02d}.mp3"
        wav_path = work_dir / f"scene_{order:02d}.wav"
        audio_path: Path | None = None
        word_events: list[dict[str, Any]] = []

        if text:
            try:
                word_events = asyncio.run(_synthesize_edge_tts_with_words(text, voice, mp3_path))
                if mp3_path.exists() and mp3_path.stat().st_size > 500:
                    audio_path = mp3_path
            except Exception as exc:
                logger.warning("edge-tts fallo en escena %d (%s). Probando fallback local.", order, exc)

        if audio_path is None and text:
            if _generate_windows_sapi_wav(text, wav_path):
                audio_path = wav_path

        if audio_path is None:
            audio_path = _generate_timed_silent_wav(est_dur, wav_path)

        real_duration = _measure_audio_duration(audio_path)
        scene_duration = round(max(2.4, real_duration + 0.18), 2)
        subtitles = _group_word_subtitles(word_events, text, real_duration, max_words=3)
        speech_envelope = _build_speech_envelope(word_events, scene_duration)

        logger.info("Voz escena %02d lista (%s, %.2fs, %d palabras)", order, audio_path.name, scene_duration, len(word_events))
        enriched.append(
            {
                **scene,
                "scene_order": order,
                "audio_local_path": str(audio_path),
                "actual_duration_sec": scene_duration,
                "subtitles": subtitles,
                "speech_envelope": speech_envelope,
            }
        )

    return enriched
