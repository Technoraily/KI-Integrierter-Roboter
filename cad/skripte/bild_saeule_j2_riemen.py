# Erklärbild Säule J2: Riemen-Treppe (Stand 03.12.2026). Pillow, Masse in mm, Lage aus saeule_j2_bauraum.py.
import math
from PIL import Image, ImageDraw, ImageFont


def achsabstand(L, d1, d2):
    a, b = (d2 - d1) ** 2 / 4.0, L - math.pi * (d1 + d2) / 2.0
    c = b / 2.0
    for _ in range(60):
        c = (b - a / c) / 2.0
    return c


pd = lambda z, t: z * t / math.pi
R5G, R5K, R3G, R3K, R2G, R2K = pd(72, 5) / 2, pd(18, 5) / 2, pd(80, 3) / 2, pd(16, 3) / 2, pd(72, 2) / 2, pd(20, 2) / 2
C3 = achsabstand(410, 2 * R5K, 2 * R5G)
C2 = achsabstand(282, 2 * R3K, 2 * R3G)
C1 = achsabstand(188, 2 * R2K, 2 * R2G)
J2 = (0.0, 200.0)
w = math.radians(50)
ZW = (-C3 * math.sin(w), 200 - C3 * math.cos(w))
VW = (-118.0, ZW[1] + math.sqrt(C2 ** 2 - (-118 - ZW[0]) ** 2))
MO = (-118.0, VW[1] - C1)

S = 2.6
W, H = 2250, 1050
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s)
FB = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s)
OX, OY = 640, 40          # Bildpunkt von x = 0, z = 380  (hinten = links, vorn = rechts)


def p(x, z):
    return OX + x * S, OY + (380 - z) * S


def kreis(x, z, r, fill=None, outline="black", wd=3):
    a, b = p(x - r, z + r), p(x + r, z - r)
    d.ellipse([a, b], fill=fill, outline=outline, width=wd)


def riemen(a, ra, b, rb, farbe, wd):
    (x1, z1), (x2, z2) = a, b
    L = math.hypot(x2 - x1, z2 - z1)
    ux, uz = (x2 - x1) / L, (z2 - z1) / L
    k = (ra - rb) / L
    for s in (1, -1):
        nx, nz = -uz * s, ux * s
        tx = nx * math.sqrt(1 - k * k) + ux * k
        tz = nz * math.sqrt(1 - k * k) + uz * k
        d.line([p(x1 + tx * ra, z1 + tz * ra), p(x2 + tx * rb, z2 + tz * rb)], fill=farbe, width=wd)
    kreis(x1, z1, ra, outline=farbe, wd=wd)
    kreis(x2, z2, rb, outline=farbe, wd=wd)


def t(x, z, s, f=None, farbe="black", anker="la"):
    d.text(p(x, z), s, font=f or F(28), fill=farbe, anchor=anker)


ROT, GRUEN, BLAU, GRAU = (196, 64, 60), (30, 150, 70), (40, 110, 200), (150, 150, 150)

# Basis (Schnitt, vereinfacht)
d.rectangle([p(-72, 103.5), p(72, 91.5)], fill=(90, 92, 96))                   # Teller
d.rectangle([p(-92, 85), p(92, 5)], fill=(60, 62, 66))                         # Sockel
d.rectangle([p(-190, 91), p(-61, 0)], fill=(60, 62, 66))                       # Motorkasten J1 mit Kappe
d.rectangle([p(-190, 91), p(-61, 71)], fill=(225, 225, 220))
d.line([p(-230, 0), p(150, 0)], fill="black", width=3)
t(0, 60, "Basis J1", FB(30), "white", "mm")
t(-125, 40, "Motorkasten J1", F(24), "white", "mm")
d.line([p(-230, 103.5), p(150, 103.5)], fill=GRAU, width=2)
t(-228, 106, "z 103,5 Teller oben", F(22), (90, 90, 90), "lb")
t(-228, 330, "← hinten", FB(26), (90, 90, 90), "lm")
t(150, 330, "vorn →", FB(26), (90, 90, 90), "rm")

# Schwenkbereich Oberarm
for wink, farbe, txt in ((90, GRUEN, "+90° vorn: frei"), (-50, ROT, "−50° hinten: Riemen 5M")):
    a = math.radians(wink)
    x1, z1 = 150 * math.sin(a), 200 + 150 * math.cos(a)
    d.line([p(0, 200), p(x1, z1)], fill=farbe, width=4)
    t(x1, z1 + (8 if wink > 0 else 0), txt, FB(26), farbe, "rb" if wink > 0 else "rb")

# Oberarm-Fuss (Silhouette)
kreis(0, 200, 62, fill=(238, 238, 238), outline=(190, 190, 190), wd=2)
d.polygon([p(-44, 290), p(44, 290), p(55, 240), p(-55, 240)], fill=(238, 238, 238))
t(0, 278, "Oberarm", F(28), (130, 130, 130), "mm")

# Motor, Bremse, Riemen
d.rectangle([p(MO[0] - 21, MO[1] + 21), p(MO[0] + 21, MO[1] - 21)], fill=(45, 45, 48))
riemen(MO, R2K, VW, R2G, BLAU, 5)
riemen(VW, R3K, ZW, R3G, GRUEN, 7)
riemen(ZW, R5K, J2, R5G, ROT, 11)
for x, z in (J2, ZW, VW, MO):
    kreis(x, z, 3.5, fill="black")
t(MO[0] - 25, MO[1] + 6, "Motor", FB(26), "black", "rb")
t(MO[0] - 25, MO[1] - 2, "Bremse dahinter", F(22), (120, 90, 20), "rt")
t(J2[0] + 6, J2[1] + 6, "J2", FB(32))
t(ZW[0] + 4, ZW[1] - 4, "Z", FB(28))
t(VW[0] - 6, VW[1] + 4, "V", FB(28), anker="rs")

# Masse
t(ZW[0] + 45, 118, "Z80 unten z 108,7", F(22), GRUEN, "lm")

# Legende rechts
LX, LY = 1180, 50
zeilen = [("So kommt die Kraft vom Motor zum Arm:", FB(32), "black"),
          ("", F(12), "black"),
          ("1  Motor dreht schnell, mit wenig Kraft", F(28), "black"),
          ("2  blauer Riemen GT2 (10 mm): 20 → 72 Zähne", F(28), BLAU),
          ("     auf Welle V: 3,6-mal langsamer, 3,6-mal stärker", F(24), BLAU),
          ("3  grüner Riemen 3M (15 mm): 16 → 80 Zähne", F(28), GRUEN),
          ("     auf Welle Z: noch 5-mal langsamer", F(24), GRUEN),
          ("4  roter Riemen 5M (25 mm): 18 → 72 Zähne", F(28), ROT),
          ("     auf die rote Scheibe im Oberarm: noch 4-mal", F(24), ROT),
          ("", F(12), "black"),
          ("Zusammen: 3,6 × 5 × 4 = 72-mal langsamer", FB(28), "black"),
          ("Beispiel: Motor 1 Umdrehung → Arm 5°", F(26), "black"),
          ("(360° geteilt durch 72)", F(24), (90, 90, 90)),
          ("", F(12), "black"),
          ("Riemenlängen (Vorschlag): GT2 188, 3M 282, 5M 410 mm", F(24), (60, 60, 60)),
          ("Spannen: Motor (blau) in Langlöchern; Welle V und", F(24), (60, 60, 60)),
          ("Welle Z brauchen noch eine Spannmöglichkeit (offen)", F(24), (60, 60, 60))]
y = LY
for s, f, c in zeilen:
    d.text((LX, y), s, font=f, fill=c)
    y += f.size + 14

# Kleines Bild: von hinten gesehen (Lage quer)
BX, BY = 1180, y + 25
d.text((BX, BY), "Von hinten gesehen (Riemen nebeneinander):", font=FB(26), fill="black")
by = BY + 50
q = 5.0
def band(y0, y1, farbe, txt):
    x0 = BX + 300 + y0 * q; x1 = BX + 300 + y1 * q
    d.rectangle([x0, by, x1, by + 80], fill=farbe)
    d.text(((x0 + x1) / 2, by + 95), txt, font=F(20), fill=farbe, anchor="mt")
band(-36, -32, (90, 90, 90), "")
band(32, 36, (90, 90, 90), "")
band(-12.5, 12.5, ROT, "5M Mitte")
band(40, 50, BLAU, "GT2")
band(54, 69, GRUEN, "3M")
d.rectangle([BX + 300 - 30 * q, by + 125, BX + 300 + 30 * q, by + 145], outline=(170, 170, 170), width=2)
d.text((BX + 300, by + 150), "Oberarm (zwischen den Wangen)", font=F(20), fill=(130, 130, 130), anchor="mt")
d.text((BX + 300 - 34 * q, by + 95), "Wange", font=F(20), fill=(90, 90, 90), anchor="mt")

img.save("C:/Claude/KI-Integrierter Roboter/cad/renders/saeule_j2_riemen_erklaerung.png")
print("ok", [round(v, 1) for v in ZW + VW + MO])
