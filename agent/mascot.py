"""Chintu Bandar: cartoon mascot. Mouth 5 level (awaaz ke volume se), aankh jhapakna, sab cache hote hain."""
import numpy as np
from PIL import Image, ImageDraw

S = 400          # final size
SS = 2           # supersampling


def _draw(mouth: int, blink: bool) -> Image.Image:
    W = S * SS
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = W / 400
    c = lambda v: int(v * k)
    brown, light, dark = (150, 92, 48), (245, 205, 150), (60, 35, 20)
    # kaan
    for x in (60, 340):
        d.ellipse([c(x - 50), c(110), c(x + 50), c(210)], fill=brown, outline=dark, width=c(5))
        d.ellipse([c(x - 28), c(135), c(x + 28), c(190)], fill=light)
    # sar
    d.ellipse([c(60), c(40), c(340), c(330)], fill=brown, outline=dark, width=c(6))
    # chehra
    d.ellipse([c(95), c(120), c(305), c(320)], fill=light)
    d.ellipse([c(105), c(100), c(205), c(190)], fill=light)
    d.ellipse([c(195), c(100), c(295), c(190)], fill=light)
    # aankhein
    for x in (155, 245):
        if blink:
            d.arc([c(x - 24), c(140), c(x + 24), c(175)], 200, 340, fill=dark, width=c(6))
        else:
            d.ellipse([c(x - 22), c(125), c(x + 22), c(180)], fill="white", outline=dark, width=c(4))
            d.ellipse([c(x - 11), c(140), c(x + 11), c(170)], fill=dark)
            d.ellipse([c(x - 5), c(144), c(x + 3), c(153)], fill="white")
    # naak
    d.ellipse([c(180), c(190), c(220), c(220)], fill=(120, 70, 50))
    # muh
    cx, cy = 200, 255
    heights = [4, 14, 28, 42, 56]
    h = heights[mouth]
    if mouth == 0:
        d.arc([c(cx - 40), c(cy - 20), c(cx + 40), c(cy + 20)], 20, 160, fill=dark, width=c(6))
    else:
        w = 34 + mouth * 3
        d.ellipse([c(cx - w), c(cy - h // 2), c(cx + w), c(cy + h // 2 + 6)], fill=(110, 30, 40), outline=dark, width=c(5))
        if mouth >= 2:
            d.ellipse([c(cx - 18), c(cy + h // 2 - 12), c(cx + 18), c(cy + h // 2 + 4)], fill=(235, 110, 120))
    # gaal
    for x in (125, 275):
        d.ellipse([c(x - 18), c(228), c(x + 18), c(256)], fill=(255, 170, 160, 170))
    # topi (jungle explorer)
    d.pieslice([c(90), c(10), c(310), c(150)], 180, 360, fill=(70, 150, 60), outline=dark, width=c(5))
    d.rectangle([c(70), c(80), c(330), c(98)], fill=(55, 120, 50), outline=dark, width=c(4))
    return im.resize((S, S), Image.LANCZOS)


class Mascot:
    def __init__(self):
        self.cache = {(m, b): np.asarray(_draw(m, b)) for m in range(5) for b in (False, True)}

    def frame(self, env_value: float, i: int, fps: int = 15) -> bytes:
        level = int(np.clip(env_value * 3.6, 0, 4))
        blink = (i % (fps * 4)) in (0, 1)          # ~4 sec mein ek baar palak
        return self.cache[(level, blink)].tobytes()
