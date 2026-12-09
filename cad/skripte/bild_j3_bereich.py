"""Erklärbild J3-Bereich (PIL): drei Stellungen des Unterarms, dazu was -110° statt -135° praktisch heisst.
Masse wie oberarm_j3_bauraum.py. Ausgabe cad/renders/j3_bereich_erklaerung.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

AUS = r"C:\Claude\KI-Integrierter Roboter\cad\renders\j3_bereich_erklaerung.png"


def achsabstand(L, d1, d2):
    a, b = (d2 - d1) ** 2 / 4.0, L - math.pi * (d1 + d2) / 2.0
    c = b / 2.0
    for _ in range(80):
        c = (b - a / c) / 2.0
    return c


pd = lambda z, t: z * t / math.pi
R5G, R5K = pd(72, 5) / 2, pd(18, 5) / 2
C3 = achsabstand(410, 2 * R5K, 2 * R5G)
C1 = achsabstand(326, 2 * 6.366, 2 * 22.918)
Z3 = (200 - C3 * math.cos(math.radians(-10)), C3 * math.sin(math.radians(-10)))
MO = (200 + C1 * math.cos(math.radians(211)), C1 * math.sin(math.radians(211)))
K = 21.15

W, H = 2400, 1450
img = Image.new("RGB", (W, H), (250, 250, 247))
dr = ImageDraw.Draw(img, "RGBA")
F = ImageFont.truetype("arial.ttf", 30)
FK = ImageFont.truetype("arial.ttf", 25)
FG = ImageFont.truetype("arialbd.ttf", 36)
FB = ImageFont.truetype("arialbd.ttf", 30)
S = 1.75


def hull(pts):
    pts = sorted(set((round(a, 3), round(b, 3)) for a, b in pts))

    def kr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in pts:
        while len(lo) >= 2 and kr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(hi) >= 2 and kr(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


def kr_pts(c, r, n=48):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def panel(ox, oy, psi, titel, farbe, zusatz=None):
    p = lambda a, d: (ox + d * S, oy - a * S)
    # Oberarm-Umriss (Platzhalter Schale): Gelenkscheiben + Motorbuckel
    oa = hull(kr_pts((0, 0), 62.5) + kr_pts((200, 0), 62.5)
              + [(MO[0] + sa * (K + 3), MO[1] + sd * (K + 3)) for sa in (-1, 1) for sd in (-1, 1)])
    dr.polygon([p(*q) for q in oa], fill=(236, 234, 228), outline=(120, 120, 120))
    # Innenteile
    m = [p(MO[0] + sa * K, MO[1] + sd * K) for sa, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    dr.polygon(m, fill=(60, 60, 64))
    rb = hull(kr_pts(Z3, R5K + 3.5) + kr_pts((200, 0), R5G + 3.5))
    dr.polygon([p(*q) for q in rb], outline=(196, 64, 60), width=5)
    x, y = p(*Z3)
    dr.ellipse([x - 16 * S, y - 16 * S, x + 16 * S, y + 16 * S], fill=(150, 150, 155), outline=(60, 60, 60))
    for c in ((0, 0), (200, 0)):
        x, y = p(*c)
        dr.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(80, 80, 80))

    def unterarm(ps, fill, outline, width=4):
        """Unterarm = Gelenkscheibe r 62,5 um J3 + Körper (r 40 bei 70 mm, r 36 bei 175 mm), wie im CAD."""
        c, s = math.cos(math.radians(ps)), math.sin(math.radians(ps))
        h = hull(kr_pts((70, 0), 40) + kr_pts((175, 0), 36))
        dr.polygon([p(200 + u * c - q * s, u * s + q * c) for u, q in h], fill=fill, outline=outline, width=width)
        x, y = p(200, 0)
        dr.ellipse([x - 62.5 * S, y - 62.5 * S, x + 62.5 * S, y + 62.5 * S], fill=fill, outline=outline, width=width)
    if zusatz is not None:
        unterarm(zusatz, (220, 40, 40, 90), (200, 30, 30), 4)
    unterarm(psi, (255, 255, 255, 120), farbe, 5)
    # Innenteile nochmals obenauf (sichtbar unter dem durchscheinenden Unterarm)
    dr.polygon(m, fill=(60, 60, 64, 200))
    dr.polygon([p(*q) for q in rb], outline=(196, 64, 60), width=4)
    x, y = p(*Z3)
    dr.ellipse([x - 16 * S, y - 16 * S, x + 16 * S, y + 16 * S], outline=(60, 60, 60), width=3)
    tx, ty = p(330, 0)
    dr.text((ox, oy - 470 * S + 20), titel, font=FB, fill=farbe, anchor="mm")
    dr.text(p(-12, 75), "J2", font=FK, fill=(60, 60, 60), anchor="lm")
    dr.text(p(200, 70), "J3", font=FK, fill=(60, 60, 60), anchor="lm")


dr.text((40, 25), "J3: Wie weit kann der Unterarm klappen? (Seitenansicht, Oberarm senkrecht, links = hinten, rechts = vorn)",
        font=FG, fill=(20, 20, 20))
panel(420, 1010, 0, "J3 = 0°: gestreckt", (90, 90, 90))
panel(1170, 1010, 135, "J3 = +135°: nach vorn", (40, 130, 40))
panel(1930, 1010, -110, "J3 = -110°: nach hinten", (200, 120, 30), zusatz=-135)
dr.text((1930, 1120), "rot: so läge er bei -135°.\nEr träfe den roten Riemen,\ndie Zwischenwelle und den Motor.",
        font=FK, fill=(190, 30, 30), anchor="ma", align="center")
dr.text((1170, 1120), "Unterarm klappt Richtung Tisch.\nHier ist nichts im Weg.", font=FK, fill=(40, 110, 40),
        anchor="ma", align="center")
dr.text((420, 1120), "Grau = Oberarm mit Motorbuckel\nhinten, schwarz = Motor J3,\nrot = 5M-Riemen, grau rund = Z3",
        font=FK, fill=(60, 60, 60), anchor="ma", align="center")
dr.text((40, 1290), "Was heisst das?  Jede Stelle, die der Arm erreicht, erreicht er mit «Ellbogen oben» (J3 positiv, bis +135°).",
        font=F, fill=(20, 20, 20))
dr.text((40, 1340), "Nur die zweite Haltung «Ellbogen unten» (J3 negativ) fehlt für Punkte näher als 224 mm an der Schulterachse "
        "(bei -135° wären es 150 mm).", font=F, fill=(20, 20, 20))
img.save(AUS)
print(AUS)
