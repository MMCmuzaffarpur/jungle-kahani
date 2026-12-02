"""Background music. assets/music/ mein royalty-free mp3 daalo (Pixabay / YouTube Audio Library);
na ho to ek halki lori-jaisi dhun khud bana deta hai."""
import glob
import random
import wave
from pathlib import Path

import numpy as np

from .util import duration, ffmpeg

ROOT = Path(__file__).resolve().parent.parent


def synth_lullaby(out_wav: str, secs: int = 120, seed: int = 0):
    sr = 22050
    rnd = random.Random(seed)
    scale = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25]  # C major pentatonic
    chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
    out = np.zeros(int(sr * secs))
    beat = 0.5
    for b in range(int(secs / beat)):
        t0 = int(b * beat * sr)
        n = int(0.9 * sr)
        tt = np.arange(n) / sr
        f = rnd.choice(scale) if b % 2 else scale[(b // 2) % len(scale)]
        env = np.exp(-4 * tt)
        note = 0.18 * np.sin(2 * np.pi * f * tt) * env + 0.05 * np.sin(2 * np.pi * 2 * f * tt) * env
        out[t0:t0 + n] += note[: len(out) - t0]
    bar = 4 * beat
    for b in range(int(secs / bar)):
        t0 = int(b * bar * sr); n = int(bar * sr)
        tt = np.arange(n) / sr
        pad = sum(np.sin(2 * np.pi * (f / 2) * tt) for f in chords[b % 4]) * 0.05
        pad *= np.minimum(1, tt * 3) * np.minimum(1, (bar - tt) * 3)
        out[t0:t0 + n] += pad[: len(out) - t0]
    out /= max(1e-6, np.abs(out).max())
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 0.9 * 32767).astype("<i2").tobytes())
    return out_wav


def pick_track(workdir: str) -> str:
    files = glob.glob(str(ROOT / "assets" / "music" / "*.mp3")) + glob.glob(str(ROOT / "assets" / "music" / "*.wav"))
    if files:
        return random.choice(files)
    return synth_lullaby(f"{workdir}/lullaby.wav")


def add_music(video_in: str, music: str, out_mp4: str, vol: float = 0.12):
    """Video copy hota hai (re-encode nahi), sirf audio mix."""
    fc = (f"[1:a]aloop=loop=-1:size=2147483647,volume={vol},afade=t=in:d=2[m];"
          f"[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    ffmpeg(["-i", video_in, "-i", music, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"], out_mp4)
    return out_mp4
