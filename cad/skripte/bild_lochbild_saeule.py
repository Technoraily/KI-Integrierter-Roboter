"""Erklärbild: Lochbild Säule <-> Teller von oben, Schalenumriss Schulter V6 auf Tellerhöhe (z 110).
Punkte aus Fusion (pointContainment der V6-Schalen), Datei als Argument."""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

pts = [tuple(map(int, l.split())) for l in open(sys.argv[1]) if l.strip()]
S = 3.2
W, H = 1500, 700
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
cx, cy = 560, 380
P = lambda x, y: (cx + x * S, cy - y * S)        # x nach rechts = vorn, y nach oben = links
d.text((20, 15), "Von oben: wo die Säule auf dem Teller festgeschraubt wird", font=F, fill="black")
r = 72
d.polygon([P(r * math.cos(math.pi / 12 + i * math.pi / 6), r * math.sin(math.pi / 12 + i * math.pi / 6)) for i in range(12)],
          fill=(72, 74, 78))
for x, y in pts:
    d.rectangle([P(x - 1, y + 1), P(x + 1, y - 1)], fill=(236, 234, 228))
d.text(P(-128, 70), "weisse Schale (Form V6)", font=f, fill="black")
d.text(P(60, -62), "Teller", font=f, fill="white")
for a in (45, 135, 225, 315):
    x, y = 60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a))
    d.ellipse([P(x - 4.5, y + 4.5), P(x + 4.5, y - 4.5)], outline=(220, 40, 40), width=5)
for x, y in ((45, 20), (45, -20), (-50, 20), (-50, -20)):
    d.ellipse([P(x - 4.5, y + 4.5), P(x + 4.5, y - 4.5)], outline=(30, 170, 60), width=5)
d.text(P(-135, -85), "vorn ist rechts", font=f, fill="black")
tx = 1010
d.text((tx, 120), "Rot = Schrauben heute (Kreis Ø 120)", font=F, fill=(200, 40, 40))
d.text((tx, 155), "Die zwei vorderen liegen ausserhalb\nder Schale. Dort müsste ein Fuss\nder Säule sichtbar herausstehen.\nDie zwei hinteren sind unter den\nSeitenplatten schwer erreichbar.", font=f, fill="black")
d.text((tx, 330), "Grün = Vorschlag", font=F, fill=(30, 140, 50))
d.text((tx, 365), "Alle vier unter der Schale,\nvon oben mit dem Schlüssel\nerreichbar. Nur der Teller ändert\nsich – er ist noch nicht gedruckt.", font=f, fill="black")
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\lochbild_saeule_teller.png")
