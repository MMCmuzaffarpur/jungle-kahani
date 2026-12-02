"""Hindi voice-over (edge-tts, free) + mouth-sync ke liye awaaz ka volume envelope."""
import asyncio
import subprocess

import numpy as np

from .util import duration, ffmpeg

ENV_FPS = 15


def speak(text: str, voice: str, rate: str, out_mp3: str):
    try:
        import edge_tts

        async def go():
            await edge_tts.Communicate(text, voice, rate=rate).save(out_mp3)

        asyncio.run(go())
        if duration(out_mp3) < 1:
            raise RuntimeError("edge-tts ne khaali audio diya")
    except Exception as e:  # fallback: Google TTS
        print(f"  edge-tts fail ({e}); gTTS try kar raha hoon")
        from gtts import gTTS

        gTTS(text=text, lang="hi", slow=False).save(out_mp3)
    return out_mp3


def fake_speak(text: str, out_wav: str):
    """Offline test: boli jaisa awaaz-numa tone (syllable jaisi dhadkan), taaki lip-sync dikhe."""
    sr = 22050
    secs = max(3.0, len(text.split()) * 0.38)
    t = np.linspace(0, secs, int(sr * secs), endpoint=False)
    rng = np.random.default_rng(len(text))
    gate = (np.sin(2 * np.pi * (3.5 + 1.5 * rng.random()) * t) > -0.2).astype(float)
    gate *= (np.sin(2 * np.pi * 0.35 * t) > -0.7)  # beech-beech mein ruk-ruk ke
    sig = 0.3 * np.sin(2 * np.pi * 180 * t) * gate
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((sig * 32767).astype("<i2").tobytes())
    return out_wav


def envelope(audio_path: str) -> np.ndarray:
    """Har 1/15 sec ka loudness (0..1)."""
    sr = 8000
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(audio_path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    hop = sr // ENV_FPS
    n = len(x) // hop
    if n == 0:
        return np.zeros(1)
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    ref = np.percentile(rms, 95) or 1.0
    return np.clip(rms / ref, 0, 1.2)
