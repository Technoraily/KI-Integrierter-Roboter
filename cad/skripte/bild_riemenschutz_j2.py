"""Erklärbild: Riemenschutz um die 5M-Scheibe J2 (Seitenansicht, Masse aus saeule_j2_bauraum.py, Variante mitte50)."""
import math
from PIL import Image, ImageDraw, ImageFont

J2, ZW = (0.0, 200.0), (-62.1, 147.9)
R, r = 57.3 + 2.0, 14.3 + 2.0          # Riemen aussen
S, W, H = 3.6, 1500, 760
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)


def P(x, z, ox):
    return (ox + x * S, 640 - (z - 110) * S)


def bogen(c, rr, a0, a1, n=60):
    return [(c[0] + rr * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + rr * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def szene(ox, titel, schutz):
    d.text((ox - 240, 20), titel, font=F, fill="black")
    d.polygon([P(x, z, ox) for x, z in [(-110, 110), (60, 110), (55, 128), (30, 127), (-40, 130), (-52, 162), (-84, 179), (-121, 179), (-131, 170), (-131, 134), (-104, 110)]],
              fill=(236, 234, 228), outline=(150, 150, 150))
    d.text(P(-118, 128, ox), "Säule", font=f, fill="black")
    um = [(J2[0] + 62.1 * math.cos(math.radians(15 + 30 * i)), J2[1] + 62.1 * math.sin(math.radians(15 + 30 * i))) for i in range(12)]
    d.polygon([P(x, z, ox) for x, z in um], fill=(72, 74, 78))
    d.text(P(-30, 250, ox), "dunkle Seitenscheibe\n(dreht mit dem Arm)", font=f, fill="black")
    th = math.degrees(math.atan2(ZW[1] - J2[1], ZW[0] - J2[0]))
    a = math.degrees(math.acos((R - r) / math.hypot(ZW[0] - J2[0], ZW[1] - J2[1])))
    t1, t2 = th + a, th - a
    oben = bogen(J2, R, t2, t1 - 360 if t1 > t2 else t1)
    for p1, p2 in ((J2, ZW),):
        pass
    pa = (J2[0] + R * math.cos(math.radians(t1)), J2[1] + R * math.sin(math.radians(t1)))
    pb = (J2[0] + R * math.cos(math.radians(t2)), J2[1] + R * math.sin(math.radians(t2)))
    qa = (ZW[0] + r * math.cos(math.radians(t1)), ZW[1] + r * math.sin(math.radians(t1)))
    qb = (ZW[0] + r * math.cos(math.radians(t2)), ZW[1] + r * math.sin(math.radians(t2)))
    rie = bogen(J2, R, t1, t2 + 360)            # Umschlingung 244° auf der von Welle Z abgewandten Seite
    d.line([P(x, z, ox) for x, z in rie], fill=(20, 20, 20), width=7)
    d.line([P(*pa, ox), P(*qa, ox)], fill=(20, 20, 20), width=7)
    d.line([P(*pb, ox), P(*qb, ox)], fill=(20, 20, 20), width=7)
    d.ellipse([P(ZW[0] - r, ZW[1] + r, ox), P(ZW[0] + r, ZW[1] - r, ox)], outline=(20, 20, 20), width=5)
    d.text(P(-95, 150, ox), "Welle Z", font=f, fill="black")
    if schutz:
        band = bogen(J2, 61.5, t1 + 6, t2 + 360 - 6)
        d.line([P(x, z, ox) for x, z in band], fill=(196, 64, 60), width=14)
        d.text(P(40, 270, ox), "Riemenschutz\n(fest, dunkel)", font=f, fill=(196, 64, 60))
    else:
        d.text(P(40, 270, ox), "Riemen sichtbar\n(schwarz) zwischen\nden Scheiben", font=f, fill="black")
    d.text(P(-140, 108, ox), "vorn →", font=f, fill="black")


szene(420, "Heute: Riemen vorn sichtbar", False)
szene(1150, "Vorschlag: fester Riemenschutz", True)
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\erklaerung_riemenschutz_j2.png")
