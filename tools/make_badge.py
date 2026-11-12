"""Karta identyfikatora ORGANIZATOR 90 x 55 mm, pozioma (holder 55 x 90 mm ulozony poziomo) z logo z czerwonym kapeluszem.

python tools/make_badge.py  ->  design/badge/karta-organizator-masska-2026.png     (1063x650, 300 dpi, rozmiar karty)
                                design/badge/karta-organizator-masska-2026-spad.png (ze spadem 1,5 mm)
                                design/badge/karty-organizator-masska-2026-a4.png / .pdf (arkusz A4 poziomy 3 x 3 ze znacznikami ciecia)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
HAT = ROOT / "design/youtube/avatar-kapelusz.png"      # czerwony melonik ze swieczkami 25 (800 x 800, bialy podklad)
POSTER = ROOT / "design/source/plakat-2026.jpg"
FONT = ROOT / "tools/fonts/anton-latin-400-normal.woff"
OUT = ROOT / "design/badge"

DPI = 300
MM = DPI / 25.4
W, H = round(90 * MM), round(55 * MM)     # 1063 x 650 px
BLEED = round(1.5 * MM)
RED = (200, 35, 10)
INK = (20, 20, 20)
GREY = (90, 90, 90)


def fit_width(img, width):
    return img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)


def hat_logo(width):
    """Melonik z poprzedniego avatara; dol (twarz) rozplywa sie w biel, zeby nie bylo twardego ciecia."""
    a = Image.open(HAT).convert("RGB")
    a = a.crop((30, 10, 770, 800))
    fade = Image.new("L", a.size, 255)
    d = ImageDraw.Draw(fade)
    fade_h = 90
    for i in range(fade_h):
        d.line((0, a.height - fade_h + i, a.width, a.height - fade_h + i), fill=round(255 * (1 - i / fade_h)))
    a = Image.composite(a, Image.new("RGB", a.size, "white"), fade)
    return fit_width(a, width)


def masska_lettering(width):
    """Napis MASSKA wyciety z plakatu w pelnej rozdzielczosci."""
    return fit_width(Image.open(POSTER).convert("RGB").crop((2600, 168, 4070, 604)), width)


def badge(bleed=0):
    """Przod karty: logo z melonikiem po lewej, MASSKA i data po prawej, na dole czerwony pasek
    ORGANIZATOR (siega w spad)."""
    cw, ch = W + 2 * bleed, H + 2 * bleed
    card = Image.new("RGB", (cw, ch), "white")
    d = ImageDraw.Draw(card)
    band_h = 118
    band_top = bleed + H - band_h
    area_top, area_h = bleed + 18, band_top - bleed - 18 - 8
    hat = hat_logo(round(area_h * 740 / 790))
    card.paste(hat, (bleed + 36, area_top))
    text_x = bleed + 36 + hat.width + 22
    text_w = bleed + W - 36 - text_x
    word = masska_lettering(text_w)
    small = ImageFont.truetype(str(FONT), 36)
    lines = ["SOPOT", "13, 15–18 LISTOPADA 2026"]
    gap, line_h = 28, 44
    block = word.height + gap + line_h * len(lines)
    y = area_top + (area_h - block) // 2
    card.paste(word, (text_x, y))
    y += word.height + gap
    for line in lines:
        box = d.textbbox((0, 0), line, font=small)
        d.text((text_x + (text_w - (box[2] - box[0])) / 2 - box[0], y - box[1]), line, font=small, fill=GREY)
        y += line_h
    d.rectangle((0, band_top, cw, ch), fill=RED)
    big = ImageFont.truetype(str(FONT), 82)
    box = d.textbbox((0, 0), "ORGANIZATOR", font=big)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text((bleed + (W - tw) / 2 - box[0], band_top + band_h / 2 - th / 2 - box[1]), "ORGANIZATOR", font=big, fill="white")
    return card


def sheet():
    """A4 poziomy: 3 x 3 karty w odstepach 6 mm, ze spadem i znacznikami ciecia w rogach kazdej karty."""
    a4 = (round(297 * MM), round(210 * MM))
    page = Image.new("RGB", a4, "white")
    gap = round(6 * MM)
    cols = rows = 3
    x0 = (a4[0] - (cols * W + (cols - 1) * gap)) // 2
    y0 = (a4[1] - (rows * H + (rows - 1) * gap)) // 2
    card = badge(BLEED)
    d = ImageDraw.Draw(page)
    off, ln = BLEED + 6, 22
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * (W + gap), y0 + r * (H + gap)
            page.paste(card, (x - BLEED, y - BLEED))
            for cx in (x, x + W):
                for cy in (y, y + H):
                    sx = -1 if cx == x else 1
                    sy = -1 if cy == y else 1
                    d.line((cx + sx * off, cy, cx + sx * (off + ln), cy), fill="black", width=2)
                    d.line((cx, cy + sy * off, cx, cy + sy * (off + ln)), fill="black", width=2)
    return page


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    badge().save(OUT / "karta-organizator-masska-2026.png", dpi=(DPI, DPI))
    badge(BLEED).save(OUT / "karta-organizator-masska-2026-spad.png", dpi=(DPI, DPI))
    s = sheet()
    s.save(OUT / "karty-organizator-masska-2026-a4.png", dpi=(DPI, DPI))
    s.save(OUT / "karty-organizator-masska-2026-a4.pdf", resolution=DPI)
