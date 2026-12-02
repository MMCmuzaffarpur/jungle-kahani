"""Ek scene render: Ken-Burns pan + bolta hua (lip-sync) mascot + narration audio -> ek mp4."""
import subprocess

import numpy as np

from .config import CONFIG
from .mascot import Mascot, S
from .tts import ENV_FPS
from .util import duration, ffmpeg

_mascot = None


def mascot_clip(env: np.ndarray, dur: float, out_mov: str):
    global _mascot
    _mascot = _mascot or Mascot()
    n = int(dur * ENV_FPS) + 1
    # halka smoothing, taaki mooh phadphadaye nahi
    sm = np.convolve(env, np.ones(3) / 3, mode="same")
    tmp = out_mov[:-4] + ".tmp.mov"
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{S}x{S}",
         "-r", str(ENV_FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", tmp],
        stdin=subprocess.PIPE)
    for i in range(n):
        v = sm[i] if i < len(sm) else 0.0
        p.stdin.write(_mascot.frame(v, i, ENV_FPS))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("mascot clip fail")
    import os
    os.replace(tmp, out_mov)
    return out_mov


def render_scene(img: str, audio: str, env: np.ndarray, idx: int, out_mp4: str, workdir: str) -> float:
    W, H, fps = CONFIG["width"], CONFIG["height"], CONFIG["fps"]
    dur = round(duration(audio) + 0.5, 2)
    mov = mascot_clip(env, dur, f"{workdir}/m{idx:03d}.mov")
    big_w, big_h = int(W * 1.25), int(H * 1.25)
    direction = idx % 4   # har scene mein alag pan
    fx = ["(iw-ow)*t/{d}", "(iw-ow)*(1-t/{d})", "(iw-ow)/2", "(iw-ow)*t/{d}"][direction].format(d=dur)
    fy = ["(ih-oh)/2", "(ih-oh)*t/{d}", "(ih-oh)*(1-t/{d})", "(ih-oh)*(1-t/{d})"][direction].format(d=dur)
    fc = (
        f"[0:v]scale={big_w}:{big_h},loop=loop=-1:size=1,trim=duration={dur},setpts=PTS-STARTPTS,"
        f"crop={W}:{H}:x='{fx}':y='{fy}',format=yuv420p[bg];"
        f"[1:v]format=argb[m];"
        f"[bg][m]overlay=x=W-w-24:y='H-h+10+7*sin(7*t)':format=auto,"
        f"fade=t=in:d=0.2,fade=t=out:st={dur-0.25}:d=0.25[v];"
        f"[2:a]afade=t=in:d=0.1,apad,atrim=duration={dur},afade=t=out:st={dur-0.25}:d=0.25[a]"
    )
    ffmpeg(["-framerate", str(fps), "-i", img, "-i", mov, "-i", audio,
            "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-r", str(fps),
            "-c:v", "libx264", "-preset", CONFIG["preset"], "-crf", str(CONFIG["crf"]), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", "-t", str(dur)], out_mp4)
    return dur
