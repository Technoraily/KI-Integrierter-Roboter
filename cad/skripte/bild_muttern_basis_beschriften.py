"""Setzt das Bild «Muttern Basis J1» aus den Fusion-Renders zusammen (nach bild_muttern_basis.py).

    python cad/skripte/bild_muttern_basis_beschriften.py
Ergebnis: docs/bauanleitung/quellen/basis_j1/bilder/01_muttern_teile.png
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ORDNER = Path(__file__).resolve().parents[2] / "docs" / "bauanleitung" / "quellen" / "basis_j1" / "bilder"
SKAL = 1.25            # modelToViewSpace liefert Geräte-Pixel (Windows-Skalierung 125 %), das Bild logische
P = json.loads((ORDNER / "_punkte_m.json").read_text())
F = lambda g, fett=False: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if fett else "C:/Windows/Fonts/segoeui.ttf", g)
ORANGE, WEISS, DUNKEL = (255, 112, 0), (255, 255, 255), (30, 33, 40)

TEILE = [
    ("Grundplatte", "Grundplatte, von unten: 4 × Mutter M3",
     ["1–4  in der Lasche hinten (zwischen Zapfen und Kasten)", "halten den Bock (4 × M3 × 10, Schritt 3)", "Tropfen Sekundenkleber am Rand"]),
    ("Nabe_Drehteller", "Nabe, Teller von unten: 4 × Mutter M5",
     ["5–8  unten im Teller, ausserhalb des Rohrs", "halten später die Säule (4 × M5 × 20)", "festkleben, sonst drückt die Schraube sie heraus"]),
    ("Schalterhalter", "Schalterhalter, von unten: 2 × Mutter M2",
     ["9–10  unten im Halter, unter dem Endschalter", "halten den Endschalter (2 × M2 × 12, Schritt 11)", "einlegen, kein Kleber nötig"]),
]
PW, PH, TXT = 940, 560, 140
bild = Image.new("RGB", (2 * PW + 60, 150 + 2 * (PH + TXT + 30)), WEISS)
d = ImageDraw.Draw(bild)
d.text((30, 25), "Basis J1: wohin die 10 Muttern gehören", font=F(46, True), fill=DUNKEL)
d.text((30, 90), "Alle Muttern kommen von UNTEN in eine Sechskanttasche. Orange = Mutter, roter Pfeil = Richtung zum Einlegen.",
       font=F(24), fill=DUNKEL)
nr = 1
for k, (teil, titel, texte) in enumerate(TEILE):
    info = P[teil]
    roh = Image.open(ORDNER / f"_roh_m_{teil}.png").convert("RGB")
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
    mx_, my_ = PW / 2, PH / 2
    for (q, m) in info["p"]:
        qx, qy = (q[0] / SKAL - x0) * f + ox, (q[1] / SKAL - y0) * f + oy
        mx, my = (m[0] / SKAL - x0) * f + ox, (m[1] / SKAL - y0) * f + oy
        dx, dy = qx - mx, qy - my
        l = (dx * dx + dy * dy) ** 0.5
        if l < 5:                                      # Blick genau entlang des Pfeils: Nummer nach aussen neben die Mutter
            dx, dy = mx - mx_, my - my_
            l = max((dx * dx + dy * dy) ** 0.5, 1)
            cx, cy = mx + dx / l * 48, my + dy / l * 48
        else:
            cx, cy = qx + dx / l * 24, qy + dy / l * 24
        cx, cy = min(max(cx, 24), PW - 24), min(max(cy, 24), PH - 24)
        fd.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=ORANGE, outline=WEISS, width=3)
        fd.text((cx, cy), str(nr), font=F(24, True), fill=WEISS, anchor="mm")
        nr += 1
    sx, sy = 20 + (k % 2) * (PW + 20), 150 + (k // 2) * (PH + TXT + 30)
    bild.paste(feld, (sx, sy))
    d.text((sx, sy + PH + 8), titel, font=F(30, True), fill=DUNKEL)
    for i, t in enumerate(texte):
        d.text((sx, sy + PH + 48 + i * 30), t, font=F(24), fill=DUNKEL)
# 4. Feld: so legt man eine Mutter ein
sx, sy = 20 + PW + 20, 150 + PH + TXT + 30
d.rounded_rectangle((sx, sy, sx + PW, sy + PH), 12, fill=(242, 244, 247), outline=(221, 226, 233), width=2)
d.text((sx + 30, sy + 25), "So geht es leicht", font=F(34, True), fill=DUNKEL)
tipps = ["1  Teil umdrehen, die Sechskanttasche zeigt nach oben.",
         "2  Mutter mit der Spitzzange gerade auf die Tasche setzen,",
         "    Kanten der Mutter wie die Kanten der Tasche drehen.",
         "3  Mit dem Daumen hineindrücken, bis sie bündig ist.",
         "4  Klemmt sie: Schraube von der anderen Seite durchstecken,",
         "    Mutter aufdrehen und mit der Schraube hineinziehen.",
         "5  Kleber nur an den Rand, nie ins Gewinde.",
         "    10 min trocknen lassen, bevor eine Schraube hineingeht."]
for i, t in enumerate(tipps):
    d.text((sx + 30, sy + 90 + i * 42), t, font=F(26), fill=DUNKEL)
ziel = ORDNER / "01_muttern_teile.png"
bild.save(ziel)
print(ziel, nr - 1, "Muttern")
