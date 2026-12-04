"""Scene ki tasveer: Pollinations (gen.pollinations.ai, API key chahiye) se AI image;
na mile to PIL se jungle bana deta hai. Fail hone ki wajah log mein likhi aati hai."""
import io
import os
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


def _pollinations(prompt: str, seed: int, w: int, h: int):
    key = os.environ.get("POLLINATIONS_API_KEY", "").strip()
    model = os.environ.get("IMAGE_MODEL", "flux")
    url = ("https://gen.pollinations.ai/image/" + urllib.parse.quote(prompt)
           + f"?model={model}&width={w}&height={h}&seed={seed}")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    for i in range(3):
        try:
            r = requests.get(url, headers=headers, timeout=150)
        except requests.RequestException as e:
            print(f"  image request error: {e}")
            time.sleep(5 * (i + 1))
            continue
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            return Image.open(io.BytesIO(r.content)).convert("RGB")
        print(f"  image API {r.status_code}: {r.text[:160]!r}")
        if r.status_code in (401, 402, 403):   # key/credit ki dikkat, retry bekar
            break
        time.sleep(6 * (i + 1))
    return None


def get_image(prompt: str, seed: int, out_png: str, offline: bool = False, size=None, strict: bool = False) -> str:
    """size=(w,h) vertical Shorts ke liye. strict=True: AI image na mile to error (kharab video upload na ho)."""
    w, h = size or (CONFIG["width"], CONFIG["height"])
    img = None
    if not offline:
        img = _pollinations(f"{prompt}, {CONFIG['image_style']}", seed, w, h)
    if img is None and strict and not offline:
        raise RuntimeError("AI image nahi mili (POLLINATIONS_API_KEY check karo)")
    if img is None:
        print("  AI image nahi mili, procedural jungle bana raha hoon")
        img = procedural_jungle(seed, w, h)
    img = img.resize((w, h), Image.LANCZOS)
    img.save(out_png)
    return out_png
