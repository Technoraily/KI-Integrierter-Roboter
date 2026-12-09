"""Zeichnet das J2-Schema als PNG, aus denselben Daten wie kicad_j2_schema.py.

Aufruf: python cad/skripte/kicad_j2_bild.py
Ausgabe: docs/schema/verdrahtung-j2.png und verdrahtung-j2.pdf (A3)
Nur Vorschau, kein KiCad-Export (KiCad zeichnet etwas anders). Pillow nötig.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kicad_j2_schema as s  # noqa: E402

SCALE = 6  # Pixel pro mm
W_MM, H_MM = 420, 297  # A3
OUT = s.ROOT / "docs" / "schema" / "verdrahtung-j2.png"


def font(size_mm):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, int(size_mm * SCALE))
        except OSError:
            continue
    return ImageFont.load_default()


def px(x, y):
    return (x * SCALE, y * SCALE)


def main():
    img = Image.new("RGB", (W_MM * SCALE, H_MM * SCALE), "white")
    d = ImageDraw.Draw(img)
    f_small, f_text, f_title = font(1.7), font(2.0), font(3.2)

    d.rectangle([px(5, 5), px(W_MM - 5, H_MM - 5)], outline=(150, 150, 150), width=2)
    d.text(px(10, 10), "J2-Prüfstand: Verdrahtung (Entwurf 2, 09.12.2026)", fill="black", font=f_title)

    # Leitungen
    def line(a, b, col):
        d.line([px(*a), px(*b)], fill=col or (0, 0, 0), width=int(0.5 * SCALE))

    for key, a, b, col in s.WIRES:
        line(s.pin_xy(*a), s.pin_xy(*b), col)
    leit, knoten = s.extra()
    for key, pts, col in leit:
        for i in range(len(pts) - 1):
            line(pts[i], pts[i + 1], col)
    for x, y in knoten:
        d.ellipse([px(x - 0.8, y - 0.8), px(x + 0.8, y + 0.8)], fill="black")

    # Bauteile
    for ref, sym, cx, cy, val in s.PARTS:
        half, left, right, hide = s.SYMBOLS[sym]
        n, pins = s.pin_rows(sym)
        h = n * s.PITCH
        d.rectangle([px(cx - half, cy - h / 2), px(cx + half, cy + h / 2)],
                    fill=(255, 255, 215), outline=(130, 0, 0), width=int(0.4 * SCALE))
        for name, (x, y, ang) in pins.items():
            a = (cx + x, cy - y)
            b = (cx + x + (s.PIN_LEN if ang == 0 else -s.PIN_LEN), cy - y)
            d.line([px(*a), px(*b)], fill=(130, 0, 0), width=int(0.4 * SCALE))
            if hide:
                continue
            tw = d.textlength(name, font=f_small)
            if ang == 0:  # Pin links, Name innen rechts vom Pin
                d.text(px(b[0] + 1, b[1] - 1.0), name, fill="black", font=f_small)
            else:
                d.text((b[0] * SCALE - 1 * SCALE - tw, (b[1] - 1.0) * SCALE), name, fill="black", font=f_small)
        d.text(px(cx - 4, cy - h / 2 - 3.6), ref, fill=(0, 100, 100), font=f_text)
        vy = cy - h / 2 - 7.0 if ref == "S1" else cy + h / 2 + 1.2
        tw = d.textlength(val, font=f_text)
        d.text((cx * SCALE - tw / 2, vy * SCALE), val, fill=(0, 100, 100), font=f_text)

    # Beschriftungen
    for key, x, y, t in s.LABELS:
        big = key.startswith("h")
        d.text(px(x, y - 1.5), t, fill=(0, 0, 150) if big else (60, 60, 60), font=f_text if big else f_small)

    img.save(OUT)
    img.save(OUT.with_suffix(".pdf"), resolution=25.4 * SCALE)
    print("geschrieben:", OUT, img.size)


if __name__ == "__main__":
    main()
