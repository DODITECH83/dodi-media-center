#!/usr/bin/env python3
"""Sostituisce tutta la grafica "Kodi" del sorgente con grafica DoDi Media Center.

Per ogni immagine di branding presente nel sorgente legge la dimensione originale e
disegna al suo posto l'equivalente DMC: cosi' funziona con qualunque versione di Kodi
e non serve caricare decine di file nel repository.

Uso:  python3 branding/apply_branding.py <cartella_kodi>
Richiede Pillow (pip install pillow).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG_TOP = (30, 26, 84)
BG_BOTTOM = (6, 6, 18)
ICON_TOP = (124, 92, 255)
ICON_BOTTOM = (38, 30, 120)
DARK = (12, 10, 32)
NAME = "DoDi Media Center"
AUTHOR = "Adry Doditech"

_fonts = {"bold": None, "regular": None}

_BOLD = ["C:/Windows/Fonts/arialbd.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
_REGULAR = ["C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf"]


def set_font_dir(kodi_dir: Path = None):
    """Sceglie font di sistema puliti (il font NotoSans incluso in Estuary e' decorativo e non va bene)."""
    for key, cands in (("bold", _BOLD), ("regular", _REGULAR)):
        for c in cands:
            if Path(c).exists():
                _fonts[key] = c
                break
    if not _fonts["bold"] or not _fonts["regular"]:
        print("[DMC]   ATTENZIONE: nessun font di sistema trovato, il testo delle immagini usera' il font di Pillow")


def font(size, bold=True):
    size = max(int(size), 6)
    path = _fonts["bold" if bold else "regular"] or _fonts["bold"] or _fonts["regular"]
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def text(d, xy, s, size, fill, anchor="la", bold=True, spacing=0):
    f = font(size, bold)
    if spacing:
        x, y = xy
        for ch in s:
            d.text((x, y), ch, font=f, fill=fill, anchor=anchor)
            x += d.textlength(ch, font=f) + spacing
    else:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)


def vgrad(w, h, top, bottom, alpha=255):
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (alpha,)
        for x in range(w):
            px[x, y] = c
    return img


def rounded_mask(w, h, r, ss=4):
    big = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=r * ss, fill=255)
    return big.resize((w, h), Image.LANCZOS)


def icon(size):
    """Icona DMC quadrata con angoli arrotondati (RGBA)."""
    scale = 4 if size <= 256 else 2
    s = size * scale
    img = vgrad(s, s, ICON_TOP, ICON_BOTTOM)
    img.putalpha(rounded_mask(s, s, int(s * 0.22), ss=2))
    d = ImageDraw.Draw(img)
    label = "DMC" if size >= 40 else "D"
    fs = s * (0.34 if label == "DMC" else 0.62)
    text(d, (s / 2, s / 2), label, fs, (255, 255, 255, 255), anchor="mm")
    return img.resize((size, size), Image.LANCZOS)


def background(w, h):
    img = vgrad(w, h, BG_TOP, BG_BOTTOM).convert("RGB")
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((w * 0.40, -h * 0.45, w * 1.30, h * 0.60), fill=(96, 64, 230))
    glow = glow.filter(ImageFilter.GaussianBlur(max(w, h) // 9))
    return Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)


def wordmark(w, h):
    """Logo orizzontale trasparente: icona + 'DoDi' + 'MEDIA CENTER'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pad = int(h * 0.04)
    ic = icon(h - 2 * pad)
    img.alpha_composite(ic, (pad, pad))
    d = ImageDraw.Draw(img)
    x = h + int(h * 0.06)
    text(d, (x, int(h * 0.50)), "DoDi", h * 0.50, (255, 255, 255, 255), anchor="ls")
    text(d, (x + int(h * 0.02), int(h * 0.88)), "MEDIA CENTER", h * 0.215, (190, 176, 255, 255),
         anchor="ls", bold=False, spacing=max(1, int(h * 0.025)))
    return img


def splash(w, h):
    img = background(w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    isz = int(min(w, h) * 0.30)
    img.alpha_composite(icon(isz), ((w - isz) // 2, int(h * 0.50) - isz // 2 - int(h * 0.06)))
    text(d, (w / 2, h * 0.50 + isz / 2 + h * 0.02), NAME, min(w, h) * 0.075, (255, 255, 255, 255), anchor="mt")
    text(d, (w / 2, h * 0.50 + isz / 2 + h * 0.02 + min(w, h) * 0.105), AUTHOR, min(w, h) * 0.035,
         (190, 176, 255, 255), anchor="mt", bold=False)
    return img


def banner(w, h):
    img = background(w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    isz = int(h * 0.56)
    img.alpha_composite(icon(isz), (int(w * 0.07), (h - isz) // 2))
    x = int(w * 0.07) + isz + int(w * 0.05)
    text(d, (x, h * 0.50), "DoDi", h * 0.20, (255, 255, 255, 255), anchor="ls")
    text(d, (x, h * 0.50 + h * 0.19), "Media Center", h * 0.15, (190, 176, 255, 255), anchor="ls", bold=False)
    return img


def square_card(s):
    img = background(s, s).convert("RGBA")
    d = ImageDraw.Draw(img)
    isz = int(s * 0.42)
    img.alpha_composite(icon(isz), ((s - isz) // 2, int(s * 0.14)))
    text(d, (s / 2, s * 0.66), NAME, s * 0.075, (255, 255, 255, 255), anchor="mt")
    text(d, (s / 2, s * 0.77), AUTHOR, s * 0.04, (190, 176, 255, 255), anchor="mt", bold=False)
    return img


def installer_header(w, h):
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    isz = h - 12
    img.alpha_composite(icon(isz), (w - isz - 8, 6))
    text(d, (8, h * 0.40), "DoDi", h * 0.34, (40, 30, 120, 255), anchor="lm")
    text(d, (8, h * 0.74), "Media Center", h * 0.22, (90, 80, 160, 255), anchor="lm", bold=False)
    return img


def installer_welcome(w, h):
    img = vgrad(w, h, (52, 38, 150), (10, 8, 40))
    d = ImageDraw.Draw(img)
    isz = int(w * 0.62)
    img.alpha_composite(icon(isz), ((w - isz) // 2, int(h * 0.10)))
    text(d, (w / 2, h * 0.50), "DoDi", w * 0.22, (255, 255, 255, 255), anchor="mt")
    text(d, (w / 2, h * 0.50 + w * 0.26), "Media Center", w * 0.13, (200, 188, 255, 255), anchor="mt", bold=False)
    text(d, (w / 2, h * 0.93), AUTHOR, w * 0.085, (170, 156, 240, 255), anchor="mm", bold=False)
    return img


def save(img, path: Path, orig_mode: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()
    keeps_alpha = orig_mode in ("RGBA", "LA") and ext == ".png"
    if keeps_alpha:
        img.save(path)
        return
    flat = Image.new("RGB", img.size, DARK)
    flat.paste(img.convert("RGBA"), mask=img.convert("RGBA").split()[3])
    if ext in (".jpg", ".jpeg"):
        flat.save(path, quality=88)
    elif ext == ".bmp":
        flat.save(path, format="BMP")
    else:
        flat.save(path)


def render_for(path: Path, kodi: Path):
    name = path.name.lower()
    rel = path.relative_to(kodi).as_posix()
    try:
        im = Image.open(path)
        w, h = im.size
        mode = im.mode
    except Exception:
        return False
    if name == "vendor_logo.png":
        out = wordmark(w, h)
    elif name == "header.bmp":
        out = installer_header(w, h)
    elif name == "welcome-left.bmp":
        out = installer_welcome(w, h)
    elif name in ("splash.jpg", "applaunch_screen.png") or name.startswith("splashscreen"):
        out = splash(w, h)
    elif "kodilove" in rel:
        out = square_card(w)
    elif w == h:
        out = icon(w)
    else:
        out = banner(w, h)
    save(out, path, mode)
    return True


def targets(kodi: Path):
    fixed = [
        "media/vendor_logo.png", "media/vendor_icon.png", "media/splash.jpg",
        "media/applaunch_screen.png", "media/banner.png",
        "media/qr/kodilove/qr-logo.png", "media/qr/kodilove/qr-popcorn.jpg",
        "tools/android/packaging/media/drawable-xhdpi/banner.png",
        "tools/android/packaging/media/playstore.png",
        "tools/windows/packaging/uwp/media/banner310x150.png",
        "tools/windows/packaging/uwp/media/SplashScreen.scale-200.png",
        "tools/windows/packaging/media/installer/header.bmp",
        "tools/windows/packaging/media/installer/welcome-left.bmp",
    ]
    found = [kodi / f for f in fixed if (kodi / f).exists()]
    for pattern in ("media/icon*.png", "tools/android/packaging/media/*/ic_launcher.png",
                    "tools/windows/packaging/uwp/media/icon*.png", "tools/Linux/packaging/media/icon*.png",
                    "tools/webOS/packaging/icon*.png"):
        found += sorted(kodi.glob(pattern))
    return found


def apply(kodi: Path):
    set_font_dir(kodi)
    n = 0
    for p in targets(kodi):
        if render_for(p, kodi):
            n += 1
    ico = kodi / "tools/windows/packaging/media/application.ico"
    if ico.exists():
        icon(256).save(ico, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
        n += 1
    print(f"[DMC] Grafica sostituita: {n} file")
    return n


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    apply(Path(sys.argv[1]).resolve())
