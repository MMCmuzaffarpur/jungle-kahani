"""Thumbnail 1280x720: chamakdar scene + bada text + mascot. (YouTube limit: 2MB)"""
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .mascot import _draw
from .util import find_font


def make_thumbnail(scene_img: str, text: str, out_jpg: str) -> str:
    im = Image.open(scene_img).convert("RGB").resize((1280, 720))
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Brightness(im).enhance(1.05)
    # neeche gehra gradient taaki text padhne mein aaye
    grad = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(300, 720):
        gd.line([(0, y), (1280, y)], fill=(0, 0, 0, int(190 * (y - 300) / 420)))
    im = Image.alpha_composite(im.convert("RGBA"), grad)
    m = _draw(4, False).resize((420, 420))
    im.alpha_composite(m, (830, 300))
    d = ImageDraw.Draw(im)
    font_path = find_font()
    size = 150
    words = text.strip()
    while size > 60:
        f = ImageFont.truetype(font_path, size)
        if d.textlength(words, font=f) <= 800:
            break
        size -= 8
    f = ImageFont.truetype(font_path, size)
    d.text((40, 470), words, font=f, fill=(255, 235, 40), stroke_width=9, stroke_fill=(20, 20, 20))
    rgb = im.convert("RGB")
    q = 92
    while True:
        rgb.save(out_jpg, quality=q)
        import os
        if os.path.getsize(out_jpg) < 1_900_000 or q < 60:
            break
        q -= 8
    return out_jpg
