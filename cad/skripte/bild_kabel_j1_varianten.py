"""Erklärbild: Kabel durch J1 – Verdrillen (heute), Schleifring, Kabel-Uhrfeder (04.12.2026)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 2100, 900
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
def f(s):
    try: return ImageFont.truetype("arial.ttf", s)
    except Exception: return ImageFont.load_default()
F, FB, FS = f(30), f(38), f(24)
GR, DG, GE, RO, BL = (150, 150, 150), (60, 60, 60), (225, 180, 0), (200, 50, 50), (40, 110, 210)
def titel(x, t, farbe):
    d.text((x, 30), t, fill=farbe, font=FB)
# ---- 1 Verdrillen
x0 = 60
titel(x0, "A  heute: verdrillen", RO)
d.rectangle([x0 + 150, 200, x0 + 270, 720], outline=DG, width=4)              # Hohlzapfen
d.text((x0 + 285, 450), "Hohlzapfen J1\n(fest)", fill=DG, font=FS)
for k in range(6):
    pts = []
    for i in range(80):
        z = 200 + 520 * i / 79
        a = 2 * math.pi * 0.95 * i / 79 + k * math.pi / 3
        pts.append((x0 + 210 + 40 * math.sin(a), z))
    d.line(pts, fill=GE, width=4)
d.text((x0, 740), "Kabel drehen sich ±170° auf nur\nca. 10 cm → ca. 1600°/m.\nKabel sind für 180–360°/m gebaut.", fill=RO, font=FS)
d.text((x0, 840), "gratis, aber Kabelbruch", fill=RO, font=F)
# ---- 2 Schleifring
x0 = 760
titel(x0, "B  Schleifring", DG)
d.rectangle([x0 + 150, 200, x0 + 270, 720], outline=DG, width=4)
d.rectangle([x0 + 172, 380, x0 + 248, 560], fill=(200, 200, 200), outline=DG, width=3)
for z in range(395, 550, 18):
    d.line([(x0 + 172, z), (x0 + 248, z)], fill=(190, 130, 40), width=4)
d.line([(x0 + 210, 200), (x0 + 210, 380)], fill=GE, width=10)
d.line([(x0 + 210, 560), (x0 + 210, 720)], fill=GE, width=10)
d.text((x0 + 285, 440), "Schleifkontakte\n(wie Strombügel)", fill=DG, font=FS)
d.text((x0, 740), "dreht beliebig, nichts verdrillt.\n41 Adern inkl. USB: gross, USB\nunsicher, Preis ca. 70–180 USD.", fill=DG, font=FS)
d.text((x0, 840), "gut, aber teuer", fill=DG, font=F)
# ---- 3 Uhrfeder
x0 = 1440
titel(x0, "C  Kabel-Uhrfeder (Empfehlung)", BL)
cx, cy = x0 + 300, 420
d.ellipse([cx - 230, cy - 230, cx + 230, cy + 230], outline=DG, width=5)          # Trommel (dreht mit Säule)
d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(230, 230, 230), outline=DG, width=5)   # Hohlzapfen fest
pts = []
for i in range(300):
    t = i / 299
    a = 2 * math.pi * 1.6 * t
    r = 120 + 95 * t
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
d.line(pts, fill=GE, width=9)
d.text((cx - 80, cy - 20), "Zapfen\n(fest)", fill=DG, font=FS)
d.text((cx + 120, cy - 280), "Trommel dreht\nmit der Säule", fill=DG, font=FS)
d.text((x0, 740), "Flaches Kabelband liegt als Spirale.\nDrehen = Spirale wird enger/weiter,\nKabel biegen sich nur (wie Lenkrad).", fill=BL, font=FS)
d.text((x0, 840), "fast gratis, kein Verdrillen", fill=BL, font=F)
d.text((cx - 200, 660), "von oben", fill=GR, font=FS)
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\erklaerung_kabel_j1.png")
