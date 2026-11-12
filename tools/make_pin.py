"""Wzor przypinki 58 mm: plakat bez paska logotypow wpisany w kolo 700x700 px (300 dpi ~ 59 mm).

python tools/make_pin.py  ->  design/pin/przypinka-masska-2026.png (700x700, przezroczyste naroza)
                              design/pin/przypinka-masska-2026-2100.png (3x, do druku)
                              design/pin/przypinka-masska-2026-a4.png (arkusz A4, 300 dpi)
                              oraz to samo z paskiem ORGANIZATOR: przypinka-organizator-masska-2026*.png
                              i ze zlotym kapeluszem i napisem po luku: przypinka-masskowicz-na-medal-2026*.png
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design/source/plakat-2026.jpg"
OUT = ROOT / "design/pin"
POSTER_BOTTOM = 5718          # nizej zaczyna sie pasek z logotypami
POSTER_W_FRAC = 0.64          # szerokosc plakatu / srednica kola
POSTER_TOP_FRAC = 0.100       # gorna krawedz plakatu / srednica kola (napisy musza zmiescic sie w kole)
FONT = ROOT / "tools/fonts/anton-latin-400-normal.woff"
RED = (200, 35, 10)           # czerwien z plakatu
BAND_TOP = 0.85               # gorna krawedz paska z napisem / srednica kola
GOLD_DARK, GOLD_MID, GOLD_LIGHT = (80, 45, 0), (214, 150, 24), (255, 226, 110)
HAT_BOX = (0, 735, 4134, 2950)        # kapelusz na plakacie (px zrodla); "25" i napisy leza poza nim
HAT_SKIP = ((0, 0, 860, 1620), (2900, 0, 4134, 830))   # czerwone napisy przy kapeluszu zostaja
RING_IN = 0.405               # promien wewnetrzny dolnego rantu / srednica kola
SS = 4                        # supersampling dla gladkiej krawedzi


def gold_hat(poster):
    """Zamienia czerwien kapelusza na zloto, zachowujac rastr i czern plakatu."""
    arr = np.asarray(poster).astype(np.float32)
    x0, y0, x1, y1 = HAT_BOX
    reg = arr[y0:y1, x0:x1]
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    w = np.clip((r - np.maximum(g, b) - 15) / 80, 0, 1)
    for sx0, sy0, sx1, sy1 in HAT_SKIP:
        w[max(sy0 - y0, 0):max(sy1 - y0, 0), sx0 - x0:sx1 - x0] = 0
    v = np.clip(r / 255, 0, 1)[..., None]
    lo, mid, hi = (np.array(c, np.float32) for c in (GOLD_DARK, GOLD_MID, GOLD_LIGHT))
    gold = np.where(v < 0.55, lo + (mid - lo) * (v / 0.55), mid + (hi - mid) * ((v - 0.55) / 0.45))
    arr[y0:y1, x0:x1] = reg * (1 - w[..., None]) + gold * w[..., None]
    return Image.fromarray(arr.astype(np.uint8))


def arc_text(canvas, text, big):
    """Czerwony rant na dole kola ze zlotym napisem po luku (litery glowami do srodka)."""
    c = big / 2
    r_in = big * RING_IN
    ring = Image.new("L", (big, big), 0)
    ImageDraw.Draw(ring).pieslice((0, 0, big - 1, big - 1), 90 - 80, 90 + 80, fill=255)
    ImageDraw.Draw(ring).ellipse((c - r_in, c - r_in, c + r_in, c + r_in), fill=0)
    canvas.paste(RED, mask=ring)
    d = ImageDraw.Draw(canvas)
    d.arc((c - r_in, c - r_in, c + r_in, c + r_in), 90 - 80, 90 + 80, fill=GOLD_LIGHT, width=round(big * 0.007))
    font = ImageFont.truetype(str(FONT), round(big * 0.074))
    gap = big * 0.006
    widths = [font.getlength(ch) for ch in text]
    r_base = big * 0.485                      # linia podstawy liter
    span = (sum(widths) + gap * (len(text) - 1)) / r_base
    theta = math.pi / 2 + span / 2            # tekst czytany od lewej do prawej: kat maleje
    for ch, cw in zip(text, widths):
        theta -= cw / 2 / r_base
        if ch != " ":
            glyph = Image.new("RGBA", (round(cw) + 8, round(big * 0.12)), (0, 0, 0, 0))
            ImageDraw.Draw(glyph).text((4, 0), ch, font=font, fill=GOLD_LIGHT)
            bb = glyph.getbbox()
            glyph = glyph.crop((bb[0], 0, bb[2], bb[3]))
            glyph = glyph.rotate(90 - math.degrees(theta), expand=True, resample=Image.BICUBIC)
            rc = r_base - (bb[3] - bb[1]) / 2
            px, py = c + rc * math.cos(theta), c + rc * math.sin(theta)
            canvas.paste(glyph, (round(px - glyph.width / 2), round(py - glyph.height / 2)), glyph)
        theta -= (cw / 2 + gap) / r_base


def pin(size, label=None, medal=None):
    """Zwraca RGBA size x size: plakat na bialym kole; z `label` dolny czerwony pasek z napisem,
    z `medal` zloty kapelusz i napis po luku."""
    big = size * SS
    poster = Image.open(SRC).convert("RGB").crop((0, 0, 4134, POSTER_BOTTOM))
    if medal:
        poster = gold_hat(poster)
    w = round(big * POSTER_W_FRAC)
    h = round(w * poster.height / poster.width)
    poster = poster.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (big, big), "white")
    canvas.paste(poster, ((big - w) // 2, round(big * POSTER_TOP_FRAC)))
    if label:
        d = ImageDraw.Draw(canvas)
        top = round(big * BAND_TOP)
        d.rectangle((0, top - 5 * size // 700 * SS, big, top), fill="white")
        d.rectangle((0, top, big, big), fill=RED)
        font = ImageFont.truetype(str(FONT), round(big * 0.088))
        box = d.textbbox((0, 0), label, font=font)
        tw, th = box[2] - box[0], box[3] - box[1]
        cy = top + (big - top) * 0.44
        d.text(((big - tw) / 2 - box[0], cy - th / 2 - box[1]), label, font=font, fill="white")
    if medal:
        arc_text(canvas, medal, big)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, big - 1, big - 1), fill=255)
    out = canvas.convert("RGBA")
    out.putalpha(mask)
    return out.resize((size, size), Image.LANCZOS)


def sheet(dpi=300, label=None, medal=None):
    """Arkusz A4: 3 x 4 przypinki, kolo 700 px = 59,4 mm, cienka linia ciecia."""
    a4 = (round(210 / 25.4 * dpi), round(297 / 25.4 * dpi))
    page = Image.new("RGB", a4, "white")
    d = 700
    p = pin(d, label, medal)
    cols, rows, gap = 3, 4, 40
    x0 = (a4[0] - (cols * d + (cols - 1) * gap)) // 2
    y0 = (a4[1] - (rows * d + (rows - 1) * gap)) // 2
    dr = ImageDraw.Draw(page)
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * (d + gap), y0 + r * (d + gap)
            page.paste(p, (x, y), p)
            dr.ellipse((x, y, x + d, y + d), outline=(150, 150, 150), width=2)
    return page


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pin(700).save(OUT / "przypinka-masska-2026.png")
    pin(2100).save(OUT / "przypinka-masska-2026-2100.png")
    sheet().save(OUT / "przypinka-masska-2026-a4.png", dpi=(300, 300))
    pin(700, "ORGANIZATOR").save(OUT / "przypinka-organizator-masska-2026.png")
    pin(2100, "ORGANIZATOR").save(OUT / "przypinka-organizator-masska-2026-2100.png")
    sheet(label="ORGANIZATOR").save(OUT / "przypinka-organizator-masska-2026-a4.png", dpi=(300, 300))
    pin(700, medal="MASSKOWICZ NA MEDAL").save(OUT / "przypinka-masskowicz-na-medal-2026.png")
    pin(2100, medal="MASSKOWICZ NA MEDAL").save(OUT / "przypinka-masskowicz-na-medal-2026-2100.png")
    sheet(medal="MASSKOWICZ NA MEDAL").save(OUT / "przypinka-masskowicz-na-medal-2026-a4.png", dpi=(300, 300))
