import glob
import subprocess
from pathlib import Path


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, cmd[:3]))}... failed:\n{r.stderr[-1500:]}")
    return r


def ffmpeg(args, out):
    """Pehle temp naam (.mp4/.mov ending) mein likho, ffmpeg 0 de to rename."""
    out = Path(out)
    tmp = out.with_name(out.stem + ".tmp" + out.suffix)
    run(["ffmpeg", "-y", "-loglevel", "error", *args, str(tmp)])
    tmp.rename(out)
    return out


def duration(path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/**/NotoSansDevanagari*Bold*.ttf",
    "/usr/share/fonts/**/NotoSansDevanagari*.ttf",
    "/usr/share/fonts/**/Mukta*Bold*.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/**/*Bold*.ttf",
    "/usr/share/fonts/**/*.ttf",
]


def find_font() -> str:
    # Pehle fontconfig se poochho: "mujhe Hindi (Devanagari) wala bold font do"
    try:
        r = subprocess.run(["fc-match", "sans-serif:lang=hi:bold", "-f", "%{file}"],
                           capture_output=True, text=True, timeout=15)
        p = r.stdout.strip()
        if r.returncode == 0 and p and Path(p).exists():
            return p
    except Exception:
        pass
    for pat in _FONT_CANDIDATES:
        hits = sorted(glob.glob(pat, recursive=True))
        if hits:
            return hits[0]
    raise RuntimeError("Koi font nahi mila (apt install fonts-noto-core)")
