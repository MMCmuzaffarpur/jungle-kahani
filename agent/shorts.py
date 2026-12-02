"""Lambi video se vertical (1080x1920) Shorts aur Reels kaatna."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .config import CONFIG
from .util import ffmpeg, find_font


def plan_segments(scenes_t: list, count: int, lo: float, hi: float) -> list:
    """scenes_t: [(start, dur)]. Scene boundaries par kaato (vaakya beech mein na kate)."""
    segs, i = [], 0
    while i < len(scenes_t):
        start, total, j = scenes_t[i][0], 0.0, i
        while j < len(scenes_t) and total + scenes_t[j][1] <= hi:
            total += scenes_t[j][1]
            j += 1
            if total >= lo:
                break
        if j == i:                     # akela scene hi hi se lamba
            total, j = hi, i + 1
        segs.append({"start": start, "dur": min(total, hi), "first": i, "last": j - 1})
        i = j
    if len(segs) <= count:
        return segs
    # poori kahani mein barabar faila kar chuno
    idx = np.linspace(0, len(segs) - 1, count).round().astype(int)
    return [segs[k] for k in sorted(set(idx))]


def banner(title: str, out_png: str):
    im = Image.new("RGBA", (1080, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 10, 1040, 250], 40, fill=(0, 0, 0, 150))
    fp = find_font()
    size = 80
    while size > 40:
        f = ImageFont.truetype(fp, size)
        if d.textlength(title, font=f) <= 920:
            break
        size -= 6
    f = ImageFont.truetype(fp, size)
    w = d.textlength(title, font=f)
    d.text(((1080 - w) / 2, 80), title, font=f, fill=(255, 235, 40), stroke_width=5, stroke_fill=(10, 10, 10))
    im.save(out_png)
    return out_png


def cut_vertical(src: str, seg: dict, title: str, out_mp4: str, workdir: str):
    b = banner(title, f"{workdir}/banner_{abs(hash(out_mp4)) % 10**6}.png")
    fc = ("[0:v]split=2[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3[bg];"
          "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[v1];"
          "[v1][1:v]overlay=0:150,format=yuv420p[o]")
    ffmpeg(["-ss", f"{seg['start']:.2f}", "-t", f"{seg['dur']:.2f}", "-i", src, "-i", b,
            "-filter_complex", fc, "-map", "[o]", "-map", "0:a", "-r", str(CONFIG["fps"]),
            "-c:v", "libx264", "-preset", CONFIG["preset"], "-crf", "23", "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart"], out_mp4)
    return out_mp4
