"""Scene ki tasveer: Pollinations (free, bina key) se AI image; na mile to PIL se jungle bana deta hai."""
import io
import random
import time
import urllib.parse

import requests
from PIL import Image, ImageDraw, ImageFilter

from .config import CONFIG


def procedural_jungle(seed: int, w: int, h: int) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    top = (rnd.randint(90, 140), rnd.randint(180, 220), 245)
    bot = (255, rnd.randint(230, 245), rnd.randint(170, 200))
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    sx, sy = rnd.randint(w // 5, w * 4 // 5), rnd.randint(h // 10, h // 4)
    d.ellipse([sx - 70, sy - 70, sx + 70, sy + 70], fill=(255, 240, 150))
    for layer, base in enumerate([0.62, 0.72, 0.84]):
        col = (30 + layer * 25, 110 + layer * 30, 50 + layer * 10)
        pts = [(0, h)]
        for x in range(0, w + 40, 40):
            pts.append((x, int(h * base) + rnd.randint(-45, 45)))
        pts.append((w, h))
        d.polygon(pts, fill=col)
        for _ in range(7):
            x = rnd.randint(0, w); yb = int(h * base) + 20; th = rnd.randint(110, 220)
            d.rectangle([x - 9, yb - th, x + 9, yb + 30], fill=(95, 62, 35))
            for r_, dx, dy in [(75, 0, -th), (55, -45, -th + 40), (55, 45, -th + 40)]:
                d.ellipse([x + dx - r_, yb + dy - r_, x + dx + r_, yb + dy + r_], fill=col)
    return img.filter(ImageFilter.GaussianBlur(1.2))


def get_image(prompt: str, seed: int, out_png: str, offline: bool = False) -> str:
    w, h = CONFIG["width"], CONFIG["height"]
    img = None
    if not offline:
        full = f"{prompt}, {CONFIG['image_style']}"
        url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(full)
               + f"?width={w}&height={h}&seed={seed}&nologo=true&model=flux")
        for i in range(4):
            try:
                r = requests.get(url, timeout=120)
                if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                    img = Image.open(io.BytesIO(r.content)).convert("RGB")
                    break
            except requests.RequestException:
                pass
            time.sleep(6 * (i + 1))
    if img is None:
        print("  image API nahi mili, procedural jungle bana raha hoon")
        img = procedural_jungle(seed, w, h)
    img = img.resize((w, h), Image.LANCZOS)
    img.save(out_png)
    return out_png
