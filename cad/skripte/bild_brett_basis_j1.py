"""Bild «Lage der Basis J1 auf dem Holzbrett 400 x 300 mm» (Draufsicht, vorne oben).

    python cad/skripte/bild_brett_basis_j1.py
Umriss der Grundplatte und des Motorkastens: bilder/_umriss_basis_unten.json (Unterseite aus Fusion, basis_j1.py).
Ergebnis: docs/bauanleitung/quellen/basis_j1/bilder/00_brett_lage.png
Masse in mm; x nach vorn (Bild: oben), y nach links (Bild: links), Nullpunkt = J1-Achse.
"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ORDNER = Path(__file__).resolve().parents[2] / "docs" / "bauanleitung" / "quellen" / "basis_j1" / "bilder"
U = json.loads((ORDNER / "_umriss_basis_unten.json").read_text())
F = lambda g, fett=False: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if fett else "C:/Windows/Fonts/segoeui.ttf", g)

BRETT_L, BRETT_B = 400.0, 300.0          # Länge (x) und Breite (y)
HINTEN = 20.0                            # Abstand Kastenrückwand (x -190) zur Hinterkante
X_HINT = -190.0 - HINTEN                 # Brett-Hinterkante in x
X_VORN = X_HINT + BRETT_L                # +190
S = 2.0                                  # Pixel pro mm
BW, BH = 1600, 1180
bg, tinte = (255, 255, 255), (30, 33, 40)
img = Image.new("RGB", (BW, BH), bg)
d = ImageDraw.Draw(img)
CX, TOP = 480, 190                       # Bildpunkt der J1-Achse (x), Oberkante Brett (y)
def P(x, y):
    return (CX - y * S, TOP + (X_VORN - x) * S)

# Brett
bl, bo = P(0, BRETT_B / 2)[0], P(X_VORN, 0)[1]
br, bu = P(0, -BRETT_B / 2)[0], P(X_HINT, 0)[1]
d.rectangle((bl, bo, br, bu), fill=(222, 190, 140), outline=(120, 85, 40), width=4)

def kette(loop):
    seg = [list(e) for e in loop["edges"]]
    pts = seg.pop(0)
    while seg:
        end = pts[-1]
        best = min(seg, key=lambda s: min(math.dist(end, s[0]), math.dist(end, s[-1])))
        if math.dist(end, best[-1]) < math.dist(end, best[0]):
            best = best[::-1]
        pts += best
        seg.remove(next(s for s in seg if s == best or s[::-1] == best))
    return pts

for nm, farbe in (("Motorkasten", (120, 175, 140)), ("Grundplatte", (170, 180, 195))):
    for lp in U[nm]:
        if lp["outer"]:
            d.polygon([P(x, y) for x, y in kette(lp)], fill=farbe, outline=tinte)
            d.line([P(x, y) for x, y in kette(lp)] + [P(*kette(lp)[0])], fill=tinte, width=3)
# Löcher der Grundplatte (Umriss)
for lp in U["Grundplatte"]:
    if not lp["outer"]:
        for e in lp["edges"]:
            d.line([P(x, y) for x, y in e], fill=(90, 95, 105), width=1)

# Holzschrauben
def polar(r, w):
    return r * math.cos(math.radians(w)), r * math.sin(math.radians(w))
INNEN = [polar(40, 67.5 + 90 * k) for k in range(4)]
AUSSEN = [polar(70, w) for w in (340.0, 112.5, 225.0, 315.0)]
KASTEN = [(-180.0, 35.0), (-180.0, -35.0), (-125.0, -45.0)]
def punkt(xy, farbe, r=9):
    cx, cy = P(*xy)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=farbe, outline=tinte, width=2)
for p in INNEN: punkt(p, (255, 112, 0))
for p in AUSSEN: punkt(p, (40, 120, 220))
for p in KASTEN: punkt(p, (30, 150, 80))

# Achse
ax, ay = P(0, 0)
d.line((ax - 18, ay, ax + 18, ay), fill=(200, 0, 0), width=3)
d.line((ax, ay - 18, ax, ay + 18), fill=(200, 0, 0), width=3)
d.text((ax + 24, ay - 34), "J1-Achse", font=F(22, True), fill=(200, 0, 0))

# Schraubzwingen (Vorschlag): an den Seitenkanten vorne
for sx in (1, -1):
    cx, cy = P(120, sx * (BRETT_B / 2 - 3))
    d.rectangle((cx - 30 if sx > 0 else cx - 6, cy - 22, cx + 6 if sx > 0 else cx + 30, cy + 22), fill=(90, 90, 100), outline=tinte, width=2)

# Masslinien (alle ausserhalb des Bretts)
def strecke(p0, p1, text, senkrecht=False, versatz=0):
    (x0, y0), (x1, y1) = p0, p1
    d.line((x0, y0, x1, y1), fill=tinte, width=2)
    for (x, y) in ((x0, y0), (x1, y1)):
        if senkrecht:
            d.line((x - 9, y, x + 9, y), fill=tinte, width=2)
        else:
            d.line((x, y - 9, x, y + 9), fill=tinte, width=2)
    tx, ty = (x0 + x1) / 2, (y0 + y1) / 2
    if senkrecht:
        d.text((tx + 14 + versatz, ty), text, font=F(24, True), fill=tinte, anchor="lm")
    else:
        d.text((tx, ty - 18 - versatz), text, font=F(24, True), fill=tinte, anchor="mm")

def xs(y):          # Bild-x zu y (mm)
    return P(0, y)[0]
def ys(x):          # Bild-y zu x (mm)
    return P(x, 0)[1]

# oben: Seitenabstände der Grundplatte und Gesamtbreite
yo = bo - 34
strecke((xs(150), yo), (xs(85), yo), "65")
strecke((xs(85), yo), (xs(-85), yo), "170 (Grundplatte)")
strecke((xs(-85), yo), (xs(-150), yo), "65")
strecke((xs(150), yo - 52), (xs(-150), yo - 52), "Brett 300 mm")
# unten: Seitenabstände des Motorkastens
yu = bu + 34
strecke((xs(150), yu), (xs(59), yu), "91")
strecke((xs(59), yu), (xs(-59), yu), "118 (Kasten)")
strecke((xs(-59), yu), (xs(-150), yu), "91")
# links: Abstände der J1-Achse zu Vorder- und Hinterkante
xl = bl - 78
strecke((xl, ys(X_VORN)), (xl, ys(0)), "190", senkrecht=True, versatz=-62)
strecke((xl, ys(0)), (xl, ys(X_HINT)), "210", senkrecht=True, versatz=-62)
strecke((xl - 56, ys(X_VORN)), (xl - 56, ys(X_HINT)), "", senkrecht=True)
_t = Image.new("RGBA", (200, 40), (255, 255, 255, 0))
ImageDraw.Draw(_t).text((100, 20), "Brett 400 mm", font=F(24, True), fill=tinte, anchor="mm")
_t = _t.rotate(90, expand=True)
img.paste(_t, (int(xl - 56 - 20 + 28 * 0), int((ys(X_VORN) + ys(X_HINT)) / 2 - 100)), _t)
# rechts: Ränder vorne und hinten
xr = br + 96
strecke((xr, ys(X_VORN)), (xr, ys(85)), "vorne 105", senkrecht=True)
strecke((xr, ys(-190)), (xr, ys(X_HINT)), "hinten 20", senkrecht=True)
d.line((br, ys(85), xr, ys(85)), fill=(150, 150, 150), width=1)
d.line((br, ys(-190), xr, ys(-190)), fill=(150, 150, 150), width=1)

# Beschriftung
d.text((CX, 34), "VORNE  (der Arm zeigt hierhin)", font=F(32, True), fill=tinte, anchor="mm")
d.text((1010, 150), "Draufsicht auf das Brett 400 × 300 mm, Masse in mm", font=F(22), fill=(90, 95, 105))
d.text((CX, bu + 100), "HINTEN  (Motorkasten, Kabelaustritt)", font=F(32, True), fill=tinte, anchor="mm")
d.text((P(-125, 0)[0], P(-125, 0)[1] + 60), "Motorkasten", font=F(24, True), fill=(20, 90, 50), anchor="mm")
d.text((P(103, 0)[0], P(103, 0)[1]), "Grundplatte", font=F(24, True), fill=(60, 70, 90), anchor="mm")
d.text((P(30, 90)[0] - 4, P(30, 90)[1] - 10), "Kabelfenster", font=F(20, True), fill=(60, 70, 90), anchor="rm")
d.text((P(30, 90)[0] - 4, P(30, 90)[1] + 14), "(Kabel nach links)", font=F(18), fill=(60, 70, 90), anchor="rm")
for sx in (1, -1):
    cx, cy = P(120, sx * (BRETT_B / 2 - 3))
    d.text((cx - 40 if sx > 0 else cx + 40, cy + 38), "Zwinge", font=F(20), fill=(60, 60, 70), anchor="mm")

# Legende rechts
LX = 1010
d.text((LX, 190), "So legst du die Basis auf:", font=F(32, True), fill=tinte)
zeilen = [
    ("1", "Brett mit der langen Seite (400 mm)"), ("", "in Richtung des Arms."),
    ("2", "J1-Achse (rotes Kreuz): 210 mm von der"), ("", "Hinterkante, 190 mm von der Vorderkante,"), ("", "150 mm von jeder Seite."),
    ("3", "Rückwand des Motorkastens 20 mm vor der"), ("", "Hinterkante (Platz für die Kabel-"), ("", "verschraubung M16 am Kabelaustritt)."),
    ("4", "Vorne bleiben 105 mm Brett frei."), ("", "Das hilft gegen Kippen."),
    ("5", "Brett mit 2 Schraubzwingen am Regal"), ("", "oder Tisch festmachen (Vorschlag: vorne"), ("", "an den Seitenkanten)."),
]
y = 250
for n, t in zeilen:
    if n:
        d.text((LX, y), n + ".", font=F(26, True), fill=tinte)
    d.text((LX + 38, y), t, font=F(26), fill=tinte)
    y += 38
y += 24
d.text((LX, y), "Holzschrauben (Loch Ø 4,5 mm):", font=F(28, True), fill=tinte); y += 46
for farbe, t in (((255, 112, 0), "4 innen (r 40): unter der Nabe, zuerst"),
                 ((40, 120, 220), "4 aussen (r 70)"),
                 ((30, 150, 80), "3 im Motorkasten")):
    d.ellipse((LX, y + 4, LX + 20, y + 24), fill=farbe, outline=tinte, width=2)
    d.text((LX + 38, y), t, font=F(26), fill=tinte)
    y += 40
img.save(ORDNER / "00_brett_lage.png")
print(ORDNER / "00_brett_lage.png")
