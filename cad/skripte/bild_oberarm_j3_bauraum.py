"""Erklärbild Oberarm J3 (PIL, ohne Fusion): links Seitenansicht in der Armebene, rechts Breite A/B von vorn.
Masse wie oberarm_j3_bauraum.py (PHI3 -10, Motor 211°, Riemen 326 / 318 / 410). Ausgabe cad/renders/oberarm_j3_entscheid.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

AUS = r"C:\Claude\KI-Integrierter Roboter\cad\renders\oberarm_j3_entscheid.png"


def achsabstand(L, d1, d2):
    a, b = (d2 - d1) ** 2 / 4.0, L - math.pi * (d1 + d2) / 2.0
    c = b / 2.0
    for _ in range(80):
        c = (b - a / c) / 2.0
    return c


pd = lambda z, t: z * t / math.pi
R5G, R5K, R3G, R3K, R2G, R2K = pd(72, 5) / 2, pd(18, 5) / 2, pd(80, 3) / 2, pd(16, 3) / 2, pd(72, 2) / 2, pd(20, 2) / 2
C3 = achsabstand(410, 2 * R5K, 2 * R5G)
C1 = achsabstand(326, 2 * R2K, 2 * R2G)
J2, J3 = (0.0, 0.0), (200.0, 0.0)
PHI3, WM = -10.0, 211.0
Z3 = (200 - C3 * math.cos(math.radians(PHI3)), C3 * math.sin(math.radians(PHI3)))
MO = (200 + C1 * math.cos(math.radians(WM)), C1 * math.sin(math.radians(WM)))
K = 42.3 / 2

W, H = 2400, 1500
img = Image.new("RGB", (W, H), (250, 250, 247))
dr = ImageDraw.Draw(img)
try:
    F = ImageFont.truetype("arial.ttf", 30)
    FK = ImageFont.truetype("arial.ttf", 24)
    FG = ImageFont.truetype("arialbd.ttf", 38)
except OSError:
    F = FK = FG = ImageFont.load_default()

# ---------------------------------------------------------------- links: Seitenansicht (a nach oben, d nach rechts)
S = 2.3
OX, OY = 650, 1290          # Pixel von J2


def p(a, d):
    return (OX + d * S, OY - a * S)


def kreis(c, r, **kw):
    x, y = p(*c)
    dr.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], **kw)


def huelle(c1, r1, c2, r2, farbe, breite=5):
    """Riemen als zwei Kreise + äussere Tangenten."""
    (a1, d1), (a2, d2) = c1, c2
    L = math.hypot(a2 - a1, d2 - d1)
    ua, ud = (a2 - a1) / L, (d2 - d1) / L
    k = (r1 - r2) / L                      # äussere Tangente: Normale n mit n·u = k
    w = math.sqrt(1 - k * k)
    for sg in (-1, 1):
        na, nd = k * ua + sg * w * (-ud), k * ud + sg * w * ua
        dr.line([p(a1 + na * r1, d1 + nd * r1), p(a2 + na * r2, d2 + nd * r2)], fill=farbe, width=breite)
    kreis(c1, r1, outline=farbe, width=breite)
    kreis(c2, r2, outline=farbe, width=breite)


def unterarm(psi, farbe, gestrichelt=False):
    c, s = math.cos(math.radians(psi)), math.sin(math.radians(psi))
    pts = []
    for (u, r) in ((70.0, 40.0), (170.0, 36.0)):
        pass
    um = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        for (u0, r0) in ((70.0, 40.0), (175.0, 36.0)):
            um.append((u0 + r0 * math.cos(t), r0 * math.sin(t)))
    # konvexe Hülle (Monotone Chain)
    um = sorted(set((round(a, 3), round(b, 3)) for a, b in um))

    def kr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in um:
        while len(lo) >= 2 and kr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(um):
        while len(hi) >= 2 and kr(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    h = lo[:-1] + hi[:-1]
    poly = [p(J3[0] + u * c - q * s, J3[1] + u * s + q * c) for u, q in h]
    if gestrichelt:
        for i in range(len(poly)):
            if i % 2 == 0:
                dr.line([poly[i], poly[(i + 1) % len(poly)]], fill=farbe, width=4)
    else:
        dr.polygon(poly, outline=farbe, width=4)


# Unterarm-Endlagen (hinter allem)
unterarm(0.0, (190, 190, 190))
unterarm(135.0, (60, 150, 60))
unterarm(-110.0, (200, 120, 40))
# Naben
kreis(J2, 62.5, outline=(90, 90, 95), width=4)
kreis(J3, 62.5, outline=(90, 90, 95), width=4)
# Riemen
huelle(Z3, R5K, J3, R5G, (196, 64, 60), 7)            # 5M rot
huelle(J3, R3K, Z3, R3G, (30, 150, 70), 4)            # 3M grün
huelle(MO, R2K, J3, R2G, (40, 110, 200), 4)           # GT2 blau
# Motor
x0, y0 = p(MO[0] + K, MO[1] - K)
x1, y1 = p(MO[0] - K, MO[1] + K)
dr.rectangle([x0, y0, x1, y1], fill=(60, 60, 64), outline=(20, 20, 20), width=3)
kreis(Z3, 4.0, fill=(120, 120, 120))
kreis(J3, 4.0, fill=(120, 120, 120))
kreis(J2, 4.0, fill=(120, 120, 120))
kreis(MO, 2.5, fill=(200, 200, 200))
# Achsenlinie
dr.line([p(-20, 0), p(215, 0)], fill=(150, 150, 150), width=2)


def text(xy, t, f=F, farbe=(20, 20, 20), anker="la"):
    dr.text(xy, t, font=f, fill=farbe, anchor=anker)


text((40, 30), "Oberarm J3: Lage des Antriebs (Seitenansicht, Arm senkrecht)", FG)
text(p(0, 70), "J2 (Schulter)", F, anker="lm")
text(p(200, 70), "J3 (Ellbogen)", F, anker="lm")
xm, ym = p(MO[0] - K - 6, MO[1])
text((xm, ym), "Motor J3\n(hinten im Arm)", F, anker="ma")
text(p(Z3[0] - 26, Z3[1] + 44), "Zwischenwelle Z3", F, anker="lm")
gx, gy = p(200 + 205 * math.cos(math.radians(135)), 205 * math.sin(math.radians(135)) + 30)
text((gx, gy), "J3 bis +135°\n(Unterarm nach vorn)", F, (40, 120, 40), "lm")
ox, oy = p(200 + 205 * math.cos(math.radians(-110)), 205 * math.sin(math.radians(-110)))
text((ox + 10, oy + 30), "J3 bis -110°\n(nach hinten)", F, (190, 110, 30), "ma")
text(p(330, -130), "hinten", FK, (120, 120, 120), "lm")
text(p(330, 70), "vorn", FK, (120, 120, 120), "lm")
text((40, 110), "rot = 5M-Riemen (Mitte), grün = 3M, blau = GT2 (beide rechts aussen)", FK)
text((40, H - 60), "Motor 101 mm vor J2, 60 mm hinter der Armachse. Riemen gleich wie bei J2 (GT2 326, 3M 318, 5M 410).", FK)

# ---------------------------------------------------------------- rechts: Schichten quer zum Arm (Schnitt durch J3)
S2 = 4.6
CX = 1900


def balken(y0, y1, zm, h, farbe, rand=(30, 30, 30)):
    dr.rectangle([CX + min(y0, y1) * S2, zm - h, CX + max(y0, y1) * S2, zm + h], fill=farbe, outline=rand, width=2)


def var(zm, yp, tp, titel, unter):
    yg = (yp + tp + 2.5, yp + tp + 12.5)
    y3 = (yg[1] + 4.0, yg[1] + 19.0)
    aussen = y3[1] + 3.5
    balken(-aussen, aussen, zm, 120, (246, 246, 242), (170, 170, 170))       # Schale
    balken(-aussen + 3, -(yp + tp + 1), zm, 55, (225, 225, 220), (150, 150, 150))   # Kabeldose links
    for s in (-1, 1):
        balken(s * yp, s * (yp + tp), zm, 110, (70, 72, 78))                   # Platten Oberarm
    balken(14.5, yp - 2, zm, 100, (150, 150, 155))                             # Unterarm-Fuss
    balken(-yp + 2, -14.5, zm, 100, (150, 150, 155))
    balken(-12.5, 12.5, zm, 95, (196, 64, 60))                                 # 5M
    balken(yg[0], yg[1], zm, 45, (40, 110, 200))                               # GT2
    balken(y3[0], y3[1], zm, 25, (30, 150, 70))                                # 3M
    y = zm - 160
    dr.line([CX - aussen * S2, y, CX + aussen * S2, y], fill=(20, 20, 20), width=3)
    for yy in (-aussen, aussen):
        dr.line([CX + yy * S2, y - 10, CX + yy * S2, y + 10], fill=(20, 20, 20), width=3)
    text((CX, y - 14), "%s: %d mm breit" % (titel, round(2 * aussen)), F, anker="mb")
    text((CX, zm + 135), unter, FK, anker="ma")


text((1450, 30), "Breite am Ellbogen (Schnitt quer zum Arm)", FG)
var(420, 35.0, 8.0, "A wie Schulter", "Unterarm-Fuss 66 mm breit, gleiche Teile wie J2")
var(1050, 23.0, 10.0, "B schmal", "Unterarm-Fuss nur 42 mm breit, eigene Masse")
text((1450, 1290), "links hell = Dose für die Kabel J3,  dunkel = Platten,", FK)
text((1450, 1325), "grau = Unterarm-Fuss, rot = 5M, blau = GT2, grün = 3M.", FK)
text((1450, 1360), "Schulter zum Vergleich: 158 mm breit.", FK)
img.save(AUS)
print(AUS, Z3, MO)
