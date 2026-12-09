"""Setzt das Bild «Holzschrauben Basis J1» zusammen (nach bild_holzschrauben_basis.py).

    python cad/skripte/bild_holzschrauben_basis_beschriften.py
Ergebnis: docs/bauanleitung/quellen/basis_j1/bilder/02_holzschrauben.png
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ORDNER = Path(__file__).resolve().parents[2] / "docs" / "bauanleitung" / "quellen" / "basis_j1" / "bilder"
SKAL = 1.25
P = json.loads((ORDNER / "_punkte_h.json").read_text())
F = lambda g, fett=False: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if fett else "C:/Windows/Fonts/segoeui.ttf", g)
WEISS, DUNKEL = (255, 255, 255), (30, 33, 40)
FARBE = {"innen": (255, 112, 0), "aussen": (40, 120, 220), "kasten": (30, 150, 80)}

roh = Image.open(ORDNER / "_roh_h.png").convert("RGB")
x0, y0, x1, y1 = [v / SKAL for v in P["box"]]
r = 70
x0, y0, x1, y1 = max(0, x0 - r), max(0, y0 - 20), min(roh.width, x1 + r), min(roh.height, y1 + 10)
aus = roh.crop((int(x0), int(y0), int(x1), int(y1)))
f = 1050 / aus.height
aus = aus.resize((int(aus.width * f), int(aus.height * f)), Image.LANCZOS)
BW, BH = aus.width + 160, aus.height + 120
feld = Image.new("RGB", (BW, BH), (45, 50, 62))
ox, oy = 80, 60
feld.paste(aus, (ox, oy))
fd = ImageDraw.Draw(feld)
fd.text((BW / 2, 28), "VORNE  (Endschalter)", font=F(30, True), fill=WEISS, anchor="mm")
fd.text((BW / 2, BH - 30), "HINTEN  (Motorkasten, Kabelaustritt)", font=F(30, True), fill=WEISS, anchor="mm")
fd.text((12, BH / 2), "LINKS", font=F(28, True), fill=WEISS, anchor="lm")
fd.text((BW - 12, BH / 2), "RECHTS", font=F(28, True), fill=WEISS, anchor="rm")
mx, my = (P["mitte"][0] / SKAL - x0) * f + ox, (P["mitte"][1] / SKAL - y0) * f + oy
kas = [(px, py) for art, px, py in P["p"] if art == "kasten"]
kx = sum((p[0] / SKAL - x0) * f + ox for p in kas) / 3
ky = sum((p[1] / SKAL - y0) * f + oy for p in kas) / 3
for n, (art, px, py) in enumerate(P["p"], 1):
    sx, sy = (px / SKAL - x0) * f + ox, (py / SKAL - y0) * f + oy
    cx0, cy0 = (kx, ky) if art == "kasten" else (mx, my)
    dx, dy = sx - cx0, sy - cy0
    l = max((dx * dx + dy * dy) ** 0.5, 1)
    ab = 34 if art == "innen" else 40
    cx, cy = sx + dx / l * ab, sy + dy / l * ab
    if art == "kasten":
        cx, cy = sx + dx / l * 44, sy - 38
    fd.line((sx, sy, cx, cy), fill=WEISS, width=3)
    fd.ellipse((sx - 13, sy - 13, sx + 13, sy + 13), outline=FARBE[art], width=5)
    fd.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=FARBE[art], outline=WEISS, width=3)
    fd.text((cx, cy), str(n), font=F(25, True), fill=WEISS, anchor="mm")

TW = 760
bild = Image.new("RGB", (BW + TW + 40, max(BH, 1000) + 140), WEISS)
d = ImageDraw.Draw(bild)
d.text((30, 25), "Basis J1: wohin die 11 Holzschrauben 4,0 × 16 gehören", font=F(46, True), fill=DUNKEL)
d.text((30, 88), "Blick von oben, du stehst hinter dem Motorkasten und schaust nach vorne.", font=F(24), fill=DUNKEL)
bild.paste(feld, (20, 130))
tx, ty = BW + 50, 140
abschn = [
    ("innen", "1–4  Grundplatte innen, Radius 40 mm", ["rund um den Zapfen, zwischen den Rippen", "ZUERST eindrehen: später liegt der", "Drehteller darüber, dann kommst du", "nicht mehr hin"]),
    ("aussen", "5–8  Grundplatte aussen, Radius 70 mm", ["am Rand der Grundplatte", "Nr. 5 vorne rechts liegt unter dem", "Endschalter-Absatz: durch die runde", "Aussparung im Absatz von oben"]),
    ("kasten", "9–11  Motorkasten, im Kastenboden", ["2 ganz hinten (links und rechts),", "1 vorne rechts", "erst wenn der Kasten an der", "Grundplatte anliegt"]),
]
for art, titel, zeilen in abschn:
    d.ellipse((tx, ty + 4, tx + 30, ty + 34), fill=FARBE[art])
    d.text((tx + 44, ty), titel, font=F(28, True), fill=DUNKEL)
    for i, z in enumerate(zeilen):
        d.text((tx + 44, ty + 42 + i * 32), z, font=F(24), fill=DUNKEL)
    ty += 42 + len(zeilen) * 32 + 34
d.text((tx, ty), "So geht es", font=F(28, True), fill=DUNKEL)
for i, z in enumerate(["1  Grundplatte und Kasten hinlegen,", "    alle 11 Löcher (Ø 4,5) anzeichnen", "2  mit Ø 2,5 ca. 12 mm tief vorbohren",
                       "3  Reihenfolge: 1–4, dann 5–8, dann 9–11", "4  nur handfest, nicht überdrehen", "",
                       "Kein Holz in: kleine Löcher Ø 3,1 am Rand", "(Zylinderstifte), Magnettaschen,", "Schlitze (Kabelbinder), Sechskant (Muttern)"]):
    d.text((tx, ty + 42 + i * 32), z, font=F(24), fill=DUNKEL)
ziel = ORDNER / "02_holzschrauben.png"
bild.save(ziel)
print(ziel, len(P["p"]), "Schrauben")
