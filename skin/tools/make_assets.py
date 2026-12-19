#!/usr/bin/env python3
"""Genera le texture di base della skin DoDi e gli asset di branding provvisori.

Uso:  python3 skin/tools/make_assets.py
Richiede Pillow (pip install pillow). Sostituisci gli output con grafica definitiva quando vuoi.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parents[1]          # skin/
SKIN = BASE / "skin.dodi"
MEDIA = SKIN / "media"
RES = SKIN / "resources"
BRAND = BASE.parent / "branding"
SS = 4  # supersampling per bordi morbidi

for d in (MEDIA, RES, BRAND):
    d.mkdir(parents=True, exist_ok=True)


def rounded_mask(w, h, r):
    big = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=r * SS, fill=255)
    return big.resize((w, h), Image.LANCZOS)


def white_shape(w, h, r):
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    img.putalpha(rounded_mask(w, h, r))
    return img


def vertical_gradient(w, h, top, bottom):
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(4))
        for x in range(w):
            px[x, y] = col
    return img


def load_font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def background(w=1920, h=1080):
    img = vertical_gradient(w, h, (22, 20, 56, 255), (5, 5, 14, 255)).convert("RGB")
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((w * 0.45, -h * 0.35, w * 1.25, h * 0.55), fill=(90, 60, 220))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    return Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)


def icon(size, text="DMC", radius_ratio=0.22):
    grad = vertical_gradient(size, size, (124, 92, 255, 255), (38, 30, 120, 255))
    mask = rounded_mask(size, size, int(size * radius_ratio))
    grad.putalpha(mask)
    d = ImageDraw.Draw(grad)
    d.text((size / 2, size / 2), text, font=load_font(int(size * 0.34)), fill=(255, 255, 255, 255), anchor="mm")
    return grad


# --- Texture della skin ---
Image.new("RGBA", (4, 4), (255, 255, 255, 255)).save(MEDIA / "white.png")
white_shape(260, 390, 22).save(MEDIA / "card_mask.png")      # maschera locandine
white_shape(100, 100, 50).save(MEDIA / "pill.png")           # evidenziazione menu
vertical_gradient(16, 512, (0, 0, 0, 90), (0, 0, 0, 235)).save(MEDIA / "gradient_dark.png")
bg = background()
bg.save(MEDIA / "background.jpg", quality=86)
bg.save(RES / "fanart.jpg", quality=86)

# --- Icona addon e asset di branding provvisori ---
icon(512).save(RES / "icon.png")
icon(512).save(BRAND / "dmc_icon_512.png")

banner = Image.new("RGBA", (320, 180), (14, 12, 36, 255))
b_icon = icon(120).convert("RGBA")
banner.alpha_composite(b_icon, (28, 30))
ImageDraw.Draw(banner).text((165, 90), "DoDi\nMedia Center", font=load_font(26),
                            fill=(255, 255, 255, 255), anchor="lm", spacing=6)
banner.save(BRAND / "dmc_banner_320x180.png")   # banner Android TV / Google TV / Fire TV

print("Asset generati in", MEDIA, RES, "e", BRAND)
