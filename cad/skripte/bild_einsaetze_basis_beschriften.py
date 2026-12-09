"""Setzt das Bild «Einschmelzgewinde Basis J1» aus den Fusion-Renders zusammen (nach bild_einsaetze_basis.py).

    python cad/skripte/bild_einsaetze_basis_beschriften.py
Ergebnis: docs/bauanleitung/quellen/basis_j1/bilder/01_einsaetze_teile.png
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ORDNER = Path(__file__).resolve().parents[2] / "docs" / "bauanleitung" / "quellen" / "basis_j1" / "bilder"
SKAL = 1.25            # modelToViewSpace liefert Geräte-Pixel (Windows-Skalierung 125 %), das Bild logische
P = json.loads((ORDNER / "_punkte.json").read_text())
F = lambda g, fett=False: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if fett else "C:/Windows/Fonts/segoeui.ttf", g)
ORANGE, ROT, WEISS, DUNKEL = (255, 112, 0), (200, 40, 40), (255, 255, 255), (30, 33, 40)

TEILE = [  # Teil, Titel, Beschriftungen (Nummernbereich, Text)
    ("Grundplatte", "Grundplatte: 4 Stück",
     ["1–3  oben in den Zapfen, senkrecht (Spannring)", "4  vorne in den Absatz, waagrecht (Schalterhalter)"]),
    ("Bock_unten", "Bock unten: 3 Stück",
     ["5  hinten in den Rücken, waagrecht (Spannschraube)", "6–7  oben auf den Rücken, senkrecht (Bock-Deckel)"]),
    ("Motorkasten", "Motorkasten: 4 Stück",
     ["8–11  oben in die 4 Auflagen, senkrecht (Motorplatte)"]),
    ("Scheibe_GT2_80Z", "GT2-Scheibe 80 Z.: 2 Stück",
     ["12–13  seitlich in die Nabe, 90° versetzt (Madenschrauben)"]),
]
PW, PH, TXT = 940, 560, 110
bild = Image.new("RGB", (2 * PW + 60, 150 + 2 * (PH + TXT + 40)), WEISS)
d = ZD = ImageDraw.Draw(bild)
d.text((30, 25), "Basis J1: wohin die 13 Einschmelzgewinde M3 gehören", font=F(46, True), fill=DUNKEL)
d.text((30, 90), "Orange = Einsatz, roter Pfeil = Richtung, in der er hineingeht. Nabe, Spannring, Bock-Deckel und Schalterhalter haben keine.",
       font=F(24), fill=DUNKEL)
nr = 1
for k, (teil, titel, texte) in enumerate(TEILE):
    info = P[teil]
    roh = Image.open(ORDNER / f"_roh_{teil}.png").convert("RGB")
    x0, y0, x1, y1 = [v / SKAL for v in info["box"]]
    r = 40
    x0, y0, x1, y1 = max(0, x0 - r), max(0, y0 - r), min(roh.width, x1 + r), min(roh.height, y1 + r)
    aus = roh.crop((int(x0), int(y0), int(x1), int(y1)))
    f = min(PW / aus.width, PH / aus.height)
    aus = aus.resize((int(aus.width * f), int(aus.height * f)), Image.LANCZOS)
    feld = Image.new("RGB", (PW, PH), (45, 50, 62))
    ox, oy = (PW - aus.width) // 2, (PH - aus.height) // 2
    feld.paste(aus, (ox, oy))
    fd = ImageDraw.Draw(feld)
    for (q, m) in info["p"]:
        qx, qy = (q[0] / SKAL - x0) * f + ox, (q[1] / SKAL - y0) * f + oy
        mx, my = (m[0] / SKAL - x0) * f + ox, (m[1] / SKAL - y0) * f + oy
        dx, dy = qx - mx, qy - my
        l = max((dx * dx + dy * dy) ** 0.5, 1)
        cx, cy = qx + dx / l * 24, qy + dy / l * 24              # Nummer hinter dem Pfeilende
        cx, cy = min(max(cx, 24), PW - 24), min(max(cy, 24), PH - 24)
        fd.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=ORANGE, outline=WEISS, width=3)
        fd.text((cx, cy), str(nr), font=F(24, True), fill=WEISS, anchor="mm")
        nr += 1
    sx, sy = 20 + (k % 2) * (PW + 20), 150 + (k // 2) * (PH + TXT + 40)
    bild.paste(feld, (sx, sy))
    d.text((sx, sy + PH + 8), titel, font=F(30, True), fill=DUNKEL)
    for i, t in enumerate(texte):
        d.text((sx, sy + PH + 48 + i * 32), t, font=F(24), fill=DUNKEL)
ziel = ORDNER / "01_einsaetze_teile.png"
bild.save(ziel)
print(ziel, nr - 1, "Einsätze")
