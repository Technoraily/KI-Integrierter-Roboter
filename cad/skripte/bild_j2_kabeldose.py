"""Erklärbild Kabeldose J2 (Schnitt aus Fusion + Prinzipskizze). Aufruf in cad/renders: python ../skripte/bild_j2_kabeldose.py j2_schnitt_kabeldose_roh.png j2_kabeldose_erklaerung.png"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

ROH, ZIEL = sys.argv[1], sys.argv[2]
F = r"C:\Windows\Fonts\segoeui.ttf"
FB = r"C:\Windows\Fonts\segoeuib.ttf"
f_titel = ImageFont.truetype(FB, 40)
f = ImageFont.truetype(F, 26)
fb = ImageFont.truetype(FB, 26)
fk = ImageFont.truetype(F, 23)

W, H = 2400, 1150
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((30, 20), "J2-Gelenk: Kabel laufen durch eine «Uhrfeder» im grossen Zahnrad", font=f_titel, fill=(20, 20, 20))

# ---------------- linkes Bild: Schnitt
roh = Image.open(ROH).convert("RGB")
crop = roh.crop((290, 70, 1330, 960))
OX, OY = 470, 110
img.paste(crop, (OX, OY))
d.rectangle((OX, OY, OX + crop.width, OY + crop.height), outline=(120, 120, 120), width=2)


def P(x, y):
    return (x - 290 + OX, y - 70 + OY)


def pfeil(a, b, farbe=(20, 20, 20)):
    d.line((a, b), fill=farbe, width=4)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        d.line((b, (b[0] - 22 * math.cos(ang + s * 0.45), b[1] - 22 * math.sin(ang + s * 0.45))), fill=farbe, width=4)
    d.ellipse((b[0] - 6, b[1] - 6, b[0] + 6, b[1] + 6), fill=farbe)


def etikett(x, y, zeilen, ziel, fett=0):
    for i, z in enumerate(zeilen):
        d.text((x, y + i * 31), z, font=fb if i < fett else f, fill=(20, 20, 20))
    pfeil((x + 400 if x < OX else x - 10, y + 16), ziel)


etikett(20, 170, ["Zahnrad Z72 mit Dose", "dreht mit dem Oberarm"], P(760, 230), 1)
etikett(20, 330, ["Kabelband (gelb)", "rollt sich beim Drehen um"], P(640, 300), 1)
etikett(20, 520, ["Kern (blau)", "steht fest, mit 2 × M3", "an die Säulenplatte L", "geschraubt"], P(650, 455), 1)
etikett(20, 760, ["Säulenplatte L", "steht fest (schon da)"], P(540, 760), 1)

d.text((OX, OY + crop.height + 12), "Schnitt durch die Achse J2, Blick von vorn. Links = Kabelseite, rechts = Riemenseite.",
       font=fk, fill=(60, 60, 60))
# Legende
lx, ly = OX, OY + crop.height + 52
for farbe, text in (((52, 62, 130), "steht fest (Säule)"), ((150, 50, 45), "dreht mit dem Oberarm"),
                    ((215, 165, 50), "Kabelband"), ((165, 165, 165), "Achse, Lager")):
    d.rectangle((lx, ly, lx + 34, ly + 28), fill=farbe, outline=(40, 40, 40))
    d.text((lx + 44, ly - 2), text, font=f, fill=(20, 20, 20))
    lx += 44 + d.textlength(text, font=f) + 40

# ---------------- rechtes Bild: Prinzip (Blick von links in die Dose)
cx, cy, s = 1980, 500, 6.0
X0 = 1560
d.text((X0, 120), "So funktioniert es (von links in die Dose geschaut)", font=fb, fill=(20, 20, 20))


def pt(r, phi_deg):
    p = math.radians(phi_deg)
    return (cx + r * s * math.cos(p), cy - r * s * math.sin(p))


# Dose (Wand r 37..40) und Zahnkranz angedeutet
d.ellipse((cx - 40 * s, cy - 40 * s, cx + 40 * s, cy + 40 * s), fill=(150, 50, 45))
d.ellipse((cx - 37 * s, cy - 37 * s, cx + 37 * s, cy + 37 * s), fill=(245, 236, 228))
# Band: eng um den Kern, Übergang, aussen an der Wand, Ausgang oben (90°)
t = 4.0
pts = []
phi0 = 162.0
for i in range(0, 721):
    th = 5.6 * math.pi * i / 720
    if th <= 3 * math.pi:
        r = 18.0 + t * th / (2 * math.pi)
    elif th <= 3.6 * math.pi:
        u = (th - 3 * math.pi) / (0.6 * math.pi)
        u = u * u * (3 - 2 * u)
        r = 24.0 + (31.0 - 24.0) * u
    else:
        r = 31.0 + t * (th - 3.6 * math.pi) / (2 * math.pi)
    pts.append(pt(r, phi0 + math.degrees(th)))
d.line(pts, fill=(90, 70, 10), width=int(t * s * 0.62) + 4, joint="curve")
d.line(pts, fill=(235, 190, 45), width=int(t * s * 0.62), joint="curve")
aus = [pt(35.0, 90.0), pt(50.0, 90.0)]
d.line(aus, fill=(90, 70, 10), width=int(t * s * 0.62) + 4)
d.line(aus, fill=(235, 190, 45), width=int(t * s * 0.62))
# Kern
d.ellipse((cx - 16 * s, cy - 16 * s, cx + 16 * s, cy + 16 * s), fill=(52, 62, 130))
d.ellipse((cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 4 * s), fill=(165, 165, 165), outline=(60, 60, 60))
for w in (45, 225):
    x, y = pt(10, w)
    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(30, 30, 30))
d.text((cx - 30, cy + 24), "Kern", font=fb, fill="white")
# Drehpfeil an der Dose
bogen = [pt(45, a) for a in range(200, 321, 3)]
d.line(bogen, fill=(150, 50, 45), width=6)
pfeil(bogen[-3], bogen[-1], (150, 50, 45))
d.text((cx - 170, cy + 48 * s), "Dose dreht mit dem Oberarm", font=f, fill=(150, 50, 45))
x, y = pt(50, 90)
d.text((x + 22, y - 4), "Ausgang zum Oberarm", font=f, fill=(20, 20, 20))
d.text((x + 22, y + 26), "(Motor J3, Ellbogen …)", font=f, fill=(20, 20, 20))
x, y = pt(18, 162)
pfeil((X0 + 60, 330), (x - 2, y), (20, 20, 20))
d.text((X0, 250), "Band am Kern", font=f, fill=(20, 20, 20))
d.text((X0, 280), "festgeklemmt", font=f, fill=(20, 20, 20))

# Rechnung
ty = 1000
zeilen = [
    ("Dreht der Oberarm, wickelt sich das Band vom Kern an die Wand und zurück", f),
    ("– wie die Wickelfeder im Lenkrad eines Autos.", f),
    ("Platz: Kern r 16, Dose r 37, Band 16 mm breit, ca. 4 mm dick", f),
    ("→ rechnerisch ca. 360°, praktisch ca. 280°.", fb),
    ("J2 braucht 140° → 2-fache Reserve.", fb),
    ("Gleiche Dose am Ellbogen J3: braucht 245° → knapp.", f),
    ("Darum zuerst ein kleines Testteil drucken und ausprobieren.", f),
]
for i, (z, ft) in enumerate(zeilen):
    d.text((X0 - 40, ty - 120 + i * 33), z, font=ft, fill=(20, 20, 20))

img.save(ZIEL)
print(ZIEL)
