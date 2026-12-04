"""Clips + Hindi awaaz + caption + music -> ek 1080x1920 Short."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .util import duration, ffmpeg, find_font

W, H, FPS = 1080, 1920, 30


def caption_png(text: str, out_png: str) -> str:
    """Transparent 1080x1920 par neeche-beech mein caption (Shorts ke buttons se bachte hue)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fp = find_font()
    size = 74
    while True:
        f = ImageFont.truetype(fp, size)
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= 880 or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if len(lines) <= 3 or size <= 44:
            break
        size -= 6
    lh = int(size * 1.35)
    bh = lh * len(lines) + 50
    y0 = 1330
    d.rounded_rectangle([60, y0, W - 60, y0 + bh], 36, fill=(0, 0, 0, 120))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y0 + 25 + i * lh), ln, font=f, fill=(255, 235, 40), stroke_width=6, stroke_fill=(15, 15, 15))
    im.save(out_png)
    return out_png


def build_shot(clip: str, audio: str, caption: str, out_mp4: str, workdir: str, idx: int, min_len: float = 0.0) -> float:
    cdur = duration(clip)
    adur = duration(audio)
    dur = round(max(cdur, adur + 0.5, min_len), 2)
    extra = max(0.0, dur - cdur)
    png = caption_png(caption, f"{workdir}/cap{idx}.png")
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
          f"tpad=stop_mode=clone:stop_duration={extra:.2f},format=yuv420p[bg];"
          f"[bg][1:v]overlay=0:0:format=auto[v];"
          f"[2:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,apad[a]")
    ffmpeg(["-i", clip, "-i", png, "-i", audio, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
            "-t", f"{dur}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k"], out_mp4)
    return dur


def concat(files: list, out_mp4: str, workdir: str):
    lst = Path(workdir) / "short_list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy"], out_mp4)
    return out_mp4
