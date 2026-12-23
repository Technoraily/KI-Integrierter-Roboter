"""Schiene J0 mit Werkzeugablage und Waage: DRUCKTEILE (Form 22.12.2026 vom Nutzer freigegeben).

Eigener Namensraum, NACH schiene_j0_bauraum.py im selben Namensraum (nutzt q, z, h, eck12, plus, minus):
    N = {"ns": builtins._j2ns}; exec(bauraum, N); exec(schiene_j0, N); danach N["stl"]()
Rahmen: x nach vorn, y entlang der Schiene, z = 0 Oberseite Schlittenplatte. Masse in mm.

Antrieb: NEMA 23 (Achse waagrecht), Rad HTD-3M 24 Zaehne, Riemen 15 mm, 1 m/s und 2 m/s2. NEMA 17 passt mit Adapter.
Der Riemen steckt an beiden Enden des Schlittens in einem gezahnten Schlitz. Gespannt wird an der Umlenkung (M4).
Gummipuffer (Mitte x -32, z -34) an beiden Enden treffen den Riemenhalter, 3 mm nach dem Fahrweg.
"""
import os

ZIEL = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Schiene_J0"
SP_Y, HB = 95.0, 36.0                                             # halbe Laenge Schlittenplatte und Bloecke, Hoehe Bloecke
ZB = -(T_SCHLITTEN + HB + WAGEN[2])                               # -67 Oberseite Brett
ZA = ZB + 29.5                                                    # Achse Motor und Umlenkung
YM, YU = -648.0, 625.0                                            # Motorachse, Umlenkachse (621..629)
Z3M, PLD3, TIEF3, RG3 = 24, 0.381, 1.17, 0.95
RP = Z3M * 3.0 / math.pi / 2                                      # Teilkreis 11,46
RA3 = RP - PLD3
XP, ZP = -32.0, -34.0                                             # Mitte Gummipuffer
D = {}                                                            # Name -> [Koerper, Drehachse, Winkel zum Drucken, Farbe]
LOCH = {}                                                         # Name -> Punkte, die leer sein muessen


def zx(y, z_, x0, x1, r):
    return z((x0, y, z_), (x1, y, z_), r)


def zy(x, z_, y0, y1, r):
    return z((x, y0, z_), (x, y1, z_), r)


def zz(x, y, z0, z1, r, r1=None):
    return tbm.createCylinderOrCone(P(x, y, z0), r * MM, P(x, y, z1), (r if r1 is None else r1) * MM)


def spitze(p0, p1, r, auf, kappe=None):
    """Tropfenspitze 45 Grad zu einem waagrechten Loch p0-p1, auf = Druckrichtung (Einheitsvektor), kappe = Dachhoehe."""
    a = [(p1[i] - p0[i]) for i in range(3)]
    l = math.sqrt(sum(v * v for v in a))
    a = [v / l for v in a]
    c = [a[1] * auf[2] - a[2] * auf[1], a[2] * auf[0] - a[0] * auf[2], a[0] * auf[1] - a[1] * auf[0]]
    e = [(auf[i] + c[i]) / math.sqrt(2) for i in range(3)]
    m = [(p0[i] + p1[i]) / 2 + auf[i] * r * math.sqrt(2) / 2 for i in range(3)]
    k = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*m), V(*a), V(*e), l * MM, r * MM, r * MM))
    if kappe:
        g = [(p0[i] + p1[i]) / 2 + auf[i] * (kappe + 50) for i in range(3)]
        tbm.booleanOperation(k, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*g), V(*a), V(*c), 4 * l * MM, 200 * MM, 100 * MM)), DIFF)
    return k


def loch(n, k, p0, p1, r, auf=None, kappe=None):
    minus(k, z(p0, p1, r))
    if auf:
        minus(k, spitze(p0, p1, r, auf, kappe))
    LOCH.setdefault(n, []).extend([tuple(p0[i] + (p1[i] - p0[i]) * t for i in range(3)) for t in (0.1, 0.3, 0.5, 0.7, 0.9)])


def holz(n, k, x, y, z1, d=8.0, r=2.2, rk=4.3):
    """Loch fuer Holzschraube Senkkopf (Standard 4 x 20) von oben, z1 = Oberseite."""
    loch(n, k, (x, y, z1 - d - 1), (x, y, z1 + 0.5), r)
    minus(k, zz(x, y, z1 - (rk - r), z1 + 0.01, r, rk), zz(x, y, z1, z1 + 6, rk))


def sechs(m, achse, l, sw, w0=0.0):
    """Sechskantprisma ab Punkt m entlang achse ('x','y','z'), w0 = Winkel einer Ecke."""
    o, r = [], sw / math.sqrt(3)
    for t in (0.0, l):
        for i in range(6):
            a_, b_ = r * math.cos(math.radians(w0 + 60 * i)), r * math.sin(math.radians(w0 + 60 * i))
            o.append({"x": (m[0] + t, m[1] + a_, m[2] + b_), "y": (m[0] + a_, m[1] + t, m[2] + b_), "z": (m[0] + a_, m[1] + b_, m[2] + t)}[achse])
    return h(o)


def prx(pts, x0, x1):
    return h([(x, a_, b_) for a_, b_ in pts for x in (x0, x1)])


def pry(pts, y0, y1):
    return h([(a_, y, b_) for a_, b_ in pts for y in (y0, y1)])


def prz(pts, z0, z1):
    return h([(a_, b_, zz_) for a_, b_ in pts for zz_ in (z0, z1)])


def dreh180(k, x=0.0, y=0.0):
    t, m = tbm.copy(k), adsk.core.Matrix3D.create()
    m.setToRotation(math.pi, V(0, 0, 1), P(x, y, 0))
    tbm.transform(t, m)
    return t


def schieb(k, dx=0.0, dy=0.0, dz=0.0):
    t, m = tbm.copy(k), adsk.core.Matrix3D.create()
    m.translation = V(dx * MM, dy * MM, dz * MM)
    tbm.transform(t, m)
    return t


HOCH, VORN, RECHTS = (0, 0, 1), (1, 0, 0), (0, -1, 0)
# ================================================================ Schlitten
n = "Wagenblock_J0"                                               # 2 Stueck, vorn um 180 Grad gedreht
k = q(-96, -64, -SP_Y, SP_Y, ZB + 13, -18)
for s in (-1, 1):
    minus(k, prz([(-68, s * 95.1), (-63.9, s * 91.0), (-63.9, s * 95.1)], ZB, 0))        # Rampe fuer die Schalterrolle
    for dx in (-10, 10):
        for dy in (-10, 10):
            loch(n, k, (-80 + dx, s * 65 + dy, ZB + 12), (-80 + dx, s * 65 + dy, -17), 1.7)
            minus(k, zz(-80 + dx, s * 65 + dy, ZB + 18, -17, 3.4))
for y in (-65, 0, 65):
    loch(n, k, (-80, y, -46), (-80, y, -17), 2.25)
    minus(k, q(-84.1, -63, y - 3.6, y + 3.6, -29.6, -26.2))
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]

n = "Riemenhalter_J0"                                             # 2 Stueck (gleiches Teil, verschoben)
k = plus(q(-44, -10, 45, 95, -44, -18), q(-12, 8.5, 45, 95, -40, -18))
zl = ZA + RA3                                                     # Zahngrund des oberen Riemenstrangs
minus(k, q(-8, 9, 44, 96, zl - 0.08, zl + 1.33))
for i in range(-8, 9):
    minus(k, zx(70 + 3.0 * i, zl - TIEF3 + RG3, -8, 9, RG3 + 0.07))
for y in (52.5, 87.5):
    loch(n, k, (-27, y, -45), (-27, y, -17), 2.25, VORN)
    minus(k, q(-45, -22.9, y - 3.6, y + 3.6, -29.6, -26.2))
for y in (55, 85):
    loch(n, k, (2.5, y, -34), (9, y, -34), 2.0)
D[n] = [k, (0, 1, 0), -90, "Anthrazit"]

n = "Riemendeckel_J0"
k = q(8.5, 12, 45, 95, -39.8, -18.4)
for y in (55, 85):
    loch(n, k, (8, y, -34), (13, y, -34), 1.7)
D[n] = [k, (0, 1, 0), -90, "Anthrazit"]

# ================================================================ Motorseite
n = "Motorbock_J0"
k = q(-46, 17, -684, -608, ZB, ZB + 8)
plus(k, prx([(-680, ZB), (-617, ZB), (-617, -7), (-674, -7), (-680, -13)], 11, 17), pry([(-46, ZB), (17, ZB), (17, -18), (11, -18), (-46, -34)], -684, -678))
plus(k, q(-46, -18, -623, -613, ZB, -21), prx([(-684, ZB), (-615, ZB), (-615, -21), (-684, -34)], -46, -40), prx([(-650, ZB + 7), (-615, ZB + 7), (-615, -21), (-621, -21)], -24, -18))
loch(n, k, (10, YM, ZA), (18, YM, ZA), 19.3, HOCH, 22.3)
for s in (-1, 1):
    for t in (-1, 1):
        y, zk = YM + s * 23.57, ZA + t * 23.57
        loch(n, k, (10.5, y, zk), (18, y, zk), 2.75, HOCH, 3.4)
        if t < 0:
            minus(k, q(6.0, 11.01, y - 4.1, y + 4.1, zk - 4.65, ZB + 9))
loch(n, k, (XP, -625, ZP), (XP, -612, ZP), 3.3, HOCH, 4.2)
for x, y in ((-32, -638), (-32, -668), (-4, -616), (-4, -672), (-10, -645)):
    holz(n, k, x, y, ZB + 8)
for x in (-34, 3):
    loch(n, k, (x, -685, -50), (x, -677, -50), 2.0)
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]

n = "Adapter_NEMA17_J0"
k = q(17, 23.5, YM - 29, YM + 29, ZA - 29, ZA + 29)
loch(n, k, (16, YM, ZA), (24, YM, ZA), 11.2)
for s in (-1, 1):
    for t in (-1, 1):
        loch(n, k, (16, YM + s * 15.5, ZA + t * 15.5), (24, YM + s * 15.5, ZA + t * 15.5), 1.7)
        minus(k, zx(YM + s * 15.5, ZA + t * 15.5, 16, 20.2, 3.3))
        loch(n, k, (16, YM + s * 23.57, ZA + t * 23.57), (24, YM + s * 23.57, ZA + t * 23.57), 2.75)
D[n] = [k, (0, 1, 0), 90, "Anthrazit"]


def haube(x0, x1, ya, yr, z1, f, w, dach, inn):
    """Haube, zur Schlittenseite (yr) offen; Fase f an den drei Aussenkanten oben, Wand w. inn = Verlaengerung innen."""
    s = 1 if yr > ya else -1
    def huell(a0, a1, b, c, zu, zo, g):
        return h([(x, y, zu) for x in (a0, a1) for y in (b, c)] + [(x, y, zo - g) for x in (a0, a1) for y in (b, c)] + [(x, y, zo) for x in (a0 + g, a1 - g) for y in (b + s * g, c)])
    g = f - (w + dach - w * math.sqrt(2)) if dach + w > w * math.sqrt(2) else f
    return minus(huell(x0, x1, ya, yr, ZB, z1, f), huell(x0 + w, x1 - w, ya + s * w, yr + s * inn, ZB - 1, z1 - dach, f - (w + dach - w * math.sqrt(2))))


n = "Motorhaube_J0"
k = haube(-62, 104, -688, -610, -2.0, 14.0, 3.0, 3.0, 5.0)
for i in range(8):                                                # Luftschlitze: der Motor wird warm
    minus(k, q(24 + 9 * i, 28 + 9 * i, -690, -684, -58, -24))
for i in range(6):
    minus(k, q(100, 105, -676 + 10 * i, -672 + 10 * i, -58, -24))
for x in (-34, 3):
    loch(n, k, (x, -689, -50), (x, -684, -50), 1.7)
minus(k, q(88, 100, -690, -684, ZB - 1, ZB + 9))                  # Kabel
D[n] = [k, (1, 0, 0), 180, "Anthrazit"]

# ================================================================ Umlenkseite
n = "Umlenkbock_J0"
k = q(-46, 22.8, 608, 667.5, ZB, ZB + 8)
plus(k, q(-21.4, -15.4, 611, 667.5, ZB, -25.4), q(16.8, 22.8, 611, 667.5, ZB, -25.4), q(-21.4, 22.8, 661.5, 667.5, ZB, -25.4))
plus(k, q(-16, -10.4, 611, 663, ZB, ZA - 12.3), q(11.8, 17.5, 611, 663, ZB, ZA - 12.3))
plus(k, q(-46, -20, 613, 623, ZB, -24.5), prx([(667.5, ZB), (615, ZB), (615, -24.5), (621, -24.5), (667.5, -42)], -46, -40), q(-46, -20, 661.5, 667.5, ZB, -42))
minus(k, prx([(663.3, -24.4), (668, -29.1), (668, -24.4)], -50, 30))              # Platz fuer die Fase der Haube
loch(n, k, (0.7, 660, ZA), (0.7, 669, ZA), 2.3, HOCH, 2.9)
loch(n, k, (XP, 612, ZP), (XP, 625, ZP), 3.3, HOCH, 4.2)
for x, y in ((-31, 634), (-31, 654), (0.7, 614.5), (0.7, 651)):
    holz(n, k, x, y, ZB + 8)
for x in (-34, 8):
    loch(n, k, (x, 660, -52), (x, 669, -52), 2.0)
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]

n = "Umlenkgabel_J0"
k = plus(q(-15, -9.8, YU - 10, YU + 28, ZA - 12, ZA + 12), q(11.2, 16.4, YU - 10, YU + 28, ZA - 12, ZA + 12), q(-15, 16.4, YU + 21.5, YU + 28, ZA - 12, ZA + 12))
plus(k, zx(YU, ZA, -10.5, -9.3, 5.4), zx(YU, ZA, 10.7, 12, 5.4))
loch(n, k, (-16, YU, ZA), (17.4, YU, ZA), 4.05, HOCH, 5.0)
loch(n, k, (0.7, YU + 20, ZA), (0.7, YU + 29, ZA), 2.3, HOCH, 2.9)
minus(k, sechs((0.7, YU + 21.4, ZA), "y", 3.5, 7.2, 30))
D[n] = [k, (1, 0, 0), 0, "Weiss"]

n = "Umlenkrad_3M_Z24"
k = zx(YU, ZA, -9.2, 10.6, RA3)
for i in range(Z3M):
    a = 2 * math.pi * i / Z3M
    rc = RA3 - TIEF3 + RG3
    minus(k, zx(YU + rc * math.cos(a), ZA + rc * math.sin(a), -8.0, 8.0, RG3))
plus(k, zx(YU, ZA, -9.2, -8.0, RP + 1.84), tbm.createCylinderOrCone(P(8.0, YU, ZA), RA3 * MM, P(10.2, YU, ZA), (RP + 1.84) * MM), zx(YU, ZA, 10.2, 10.6, RP + 1.84))
loch(n, k, (-10, YU, ZA), (11, YU, ZA), 7.0)
minus(k, zx(YU, ZA, -10, -4.1, 8.1), zx(YU, ZA, 5.5, 11, 8.1), tbm.createCylinderOrCone(P(-4.11, YU, ZA), 8.1 * MM, P(-3.0, YU, ZA), 7.0 * MM))
D[n] = [k, (0, 1, 0), -90, "Weiss"]

n = "Umlenkhaube_J0"
k = haube(-62, 104, 675.5, 610, -21.0, 10.0, 3.0, 2.4, 5.0)
plus(k, *[prx([(673.5, -42.4), (667.9, -48), (667.9, -56), (673.5, -56)], x - 4.5, x + 4.5) for x in (-34, 8)])   # Abstand zum Bock
for x in (-34, 8):
    loch(n, k, (x, 667, -52), (x, 677, -52), 1.7)
loch(n, k, (0.7, 671, ZA), (0.7, 677, ZA), 4.5, (0, 0, -1), 5.5)   # Zugang zur Spannschraube
D[n] = [k, (1, 0, 0), 180, "Anthrazit"]

# ================================================================ Endschalter (links, rechts um 180 Grad gedreht)
n = "Schalterhalter_J0"
k = plus(q(-57.5, -46, -595, -572.5, ZB, -48), q(-57.5, -30, -595, -572.5, ZB, ZB + 5))
for y in (-588.5, -579.0):
    loch(n, k, (-51.1, y, ZB - 1), (-51.1, y, -47), 1.15)
    minus(k, sechs((-51.1, y, ZB - 1), "z", 16.5, 4.2))
for y in (-589.5, -578.0):
    for x in (-40, -36):
        loch(n, k, (x, y, ZB - 1), (x, y, ZB + 6), 1.9)
    minus(k, q(-40, -36, y - 1.9, y + 1.9, ZB - 1, ZB + 6))
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]

# ================================================================ Schleppkette (liegt auf der Seite)
LW = 560.0 / 3
n = "Kettenwanne_breit_J0"                                        # 3 Stueck, y 30..590
D[n] = [minus(q(-213, -98.6, 30, 30 + LW - 0.3, ZB, ZB + 12), q(-210.6, -101, 0, 300, ZB + 1.6, ZB + 20)), (1, 0, 0), 0, "Anthrazit"]
n = "Kettenwanne_schmal_J0"                                       # 3 Stueck, y -530..30
D[n] = [minus(q(-134, -98.6, 30 - LW, 29.7, ZB, ZB + 12), q(-131.6, -101, -300, 100, ZB + 1.6, ZB + 20)), (1, 0, 0), 0, "Anthrazit"]
ZK = ZB + 1.6 + KETTE["b"] / 2


def kettenloecher(n, k, x0, x1, auf):
    for s in (-1, 1):
        for t in (-1, 1):
            ya, yb = sorted((s * 12 - 2.5, s * 12 + 2.5))
            minus(k, q(x0, x1, ya, yb, ZK + t * 6.5 - 2.2, ZK + t * 6.5 + 2.2))
            for y in (ya, yb):
                loch(n, k, (x0, y, ZK + t * 6.5), (x1, y, ZK + t * 6.5), 2.2)


n = "Kettenhalter_fest_J0"
k = plus(q(-186, -181, -25, 25, ZB, ZB + 32), q(-186, -152, -25, 25, ZB, ZB + 5), pry([(-182, ZB + 4), (-169, ZB + 4), (-182, ZB + 17)], -25, -20), pry([(-182, ZB + 4), (-169, ZB + 4), (-182, ZB + 17)], 20, 25))
kettenloecher(n, k, -187, -180, HOCH)
for y in (-13, 13):
    holz(n, k, -160, y, ZB + 5, 5.0)
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]
n = "Kettenhalter_beweglich_J0"
k = plus(q(-107, -102, -25, 25, ZB + 1.8, -18), q(-150, -102, -25, 25, -23, -18), pry([(-106, -22), (-119, -22), (-106, -35)], -25, 25))
kettenloecher(n, k, -108, -101, (0, 0, -1))
for x, y in ((-142, -17), (-142, 17), (-127, -17), (-127, 17)):
    loch(n, k, (x, y, -24), (x, y, -17), 2.2)
    minus(k, zz(x, y, -23.01, -20.9, 4.3, 2.2))
D[n] = [k, (1, 0, 0), 180, "Anthrazit"]

# ================================================================ Lehre fuer den Abstand der Fuehrungen
n = "Schienenlehre_J0"
k = q(-100, 100, 0, 25, ZB + 0.2, ZB + 16)
for s in (-1, 1):
    minus(k, q(s * 80 - 6.1, s * 80 + 6.1, -1, 26, ZB - 1, ZB + 8.3))
D[n] = [k, (1, 0, 0), 180, "Rot"]

# ================================================================ Werkzeugablage
ZT = Z_ABLAGE                                                     # Auflage der Werkzeugplatte
for n, x0, x1, s in (("Ablage_Ruecken_L", -210.0, -55.15, 1), ("Ablage_Ruecken_R", -54.85, 100.0, -1)):
    k = q(x0, x1, 804, 826, ZB, ZT - 10)
    a, i = (x0 + 28, x1 - 11) if s > 0 else (x1 - 28, x0 + 11)
    minus(k, pry([(a, ZB + 14), (i, ZB + 14), (i, 64), (a + s * 24, 64), (a, 34)], 780, 830))
    plus(k, q(x0, x1, 786, 826, ZB, ZB + 14), h([(x, y, zk) for x in (x0, x1) for y, zk in ((790, 78), (790, ZT - 10), (820, ZT - 10), (820, 64), (804, 64))]))
    for xp in PLAETZE:
        for t in (-32, 32):
            if x0 + 8 < xp + t < x1 - 8:
                loch(n, k, (xp + t, 817, ZT - 31), (xp + t, 817, ZT - 9), 2.25, RECHTS)
                minus(k, q(xp + t - 3.6, xp + t + 3.6, 789, 821.1, ZT - 24.6, ZT - 21.2))
    for x in (x0 + 14, (x0 + x1) / 2, x1 - 14):
        loch(n, k, (x, 795, ZB - 1), (x, 795, ZB + 15), 2.2, RECHTS)
        minus(k, zz(x, 795, ZB + 8, ZB + 16, 4.4), spitze((x, 795, ZB + 8), (x, 795, ZB + 16), 4.4, RECHTS))
        minus(k, zz(x, 795, ZB + 5.9, ZB + 8.01, 2.2, 4.4))
    D[n] = [k, (1, 0, 0), -90, "Anthrazit"]

n = "Ablage_Gabel"                                                # 3 Stueck
xp = PLAETZE[1]
k = plus(prz([(xp - 47, 712), (xp - 36, 692), (xp + 36, 692), (xp + 47, 712), (xp + 47, 800), (xp - 47, 800)], ZT - 10, ZT), q(xp - 47, xp + 47, 799, 826, ZT - 10, ZT))
minus(k, zz(xp, Y_ABLAGE, 0, 200, 30.0), q(xp - 30, xp + 30, 600, Y_ABLAGE, 0, 200))
plus(k, q(xp - 47, xp + 47, 777, 792, ZT - 1, ZT + 7))             # Anschlag hinten
for s in (-1, 1):
    X = lambda v: xp + s * v
    plus(k, prz([(X(42), 720), (X(45), 712), (X(47), 712), (X(47), 780), (X(42), 780)], ZT - 1, ZT + 7))
    # Zunge (23.12., Gutachten K1): Unterseite 45°, 2,9 mm über der Schräge der Werkzeugplatte, Oberseite 6,5 (< 7: der
    # Kopf der Hand liegt darüber). Vorn (y 721) als Einlauf zur Wand hin schmal.
    plus(k, h([(X(a_), y, ZT + b_) for y in (727, 749) for a_, b_ in ((43, 6.5), (38.2, 6.5), (38.2, 5.3), (43, 0.5))] + [(X(43), 721, ZT + 6.5), (X(42.2), 721, ZT + 6.5), (X(42.2), 721, ZT + 1.3), (X(43), 721, ZT + 0.5)]))
# Einlauf in der Höhe: Vorderkante 2 x 2 gefast, die Werkzeugplatte darf bis 1,5 mm zu tief ankommen
minus(k, h([(x, y, z) for x in (xp - 48, xp + 48) for y, z in ((691.0, ZT + 0.5), (694.5, ZT + 0.5), (691.0, ZT - 3.0))]))
for t in (-32, 32):
    loch(n, k, (xp + t, 817, ZT - 11), (xp + t, 817, ZT + 1), 2.25)
    minus(k, zz(xp + t, 817, ZT - 4.4, ZT + 1, 3.8))
D[n] = [k, (1, 0, 0), 0, "Weiss"]

# ================================================================ Waage (Waegezelle 80 x 12,7 x 12,7, am Kaufteil messen)
wx, wy = WAAGE
n = "Waage_Boden"
k = plus(q(119.4, 216.6, 678.4, 791.6, ZB, ZB + 5), q(86, 121, 702, 768, ZB, ZB + 5), q(wx - 10, wx + 10, 748, 777, ZB + 4, ZB + 12), q(wx - 6, wx + 6, 695, 705, ZB + 4, ZB + 11.3))
for y in (755, 770):
    loch(n, k, (wx, y, ZB - 1), (wx, y, ZB + 13), 2.75)
    minus(k, zz(wx, y, ZB - 1, ZB + 5.2, 4.7))
for x, y in ((95, 710), (95, 760), (129, 688), (129, 782), (207, 688), (207, 782)):
    holz(n, k, x, y, ZB + 5, 5.0)
for s, xa_, xb_ in ((-1, 119.4, 130), (1, 206, 216.6)):
    plus(k, q(xa_, xb_, wy - 6, wy + 6, ZB + 4, ZB + 18))
    x = xa_ if s < 0 else xb_
    loch(n, k, (x + s * 0.5, wy, ZB + 12), (x - s * 7, wy, ZB + 12), 2.0)
D[n] = [k, (1, 0, 0), 0, "Anthrazit"]
n = "Waage_Haube"
k = kante(wx - 52, wx + 52, wy - 60, wy + 60, ZB, ZB + 30, 8)
minus(k, h([(x, y, zk) for x in (wx - 49, wx + 49) for y in (wy - 57, wy + 57) for zk in (ZB - 1, ZB + 20.4)] + [(x, y, ZB + 27.4) for x in (wx - 42, wx + 42) for y in (wy - 50, wy + 50)]))
minus(k, q(wx - 11, wx + 11, 689, 726, ZB + 20, ZB + 31), q(115, 120, 701.4, 768.6, ZB - 1, ZB + 5.4), q(180, 190, 790, 796, ZB - 1, ZB + 6))
for x0, x1 in ((115, 120), (216, 221)):
    loch(n, k, (x0, wy, ZB + 12), (x1, wy, ZB + 12), 1.7)
D[n] = [k, (1, 0, 0), 180, "Anthrazit"]
n = "Waage_Teller"
k = plus(eck12(wx, wy, 50, ZB + 33, ZB + 39, 50), q(wx - 8, wx + 8, 692.5, 722.5, ZB + 24.7, ZB + 34))
for y in (700, 715):
    loch(n, k, (wx, y, ZB + 24), (wx, y, ZB + 40), 2.25)
    minus(k, zz(wx, y, ZB + 34.6, ZB + 40, 3.8))
D[n] = [k, (1, 0, 0), 180, "Weiss"]

# ================================================================ Kaufteile und Holz (nur Ansicht und Kollision)
KAUF = [("Brett", q(-215, 110, -690, 830, ZB - 18, ZB), "Holz"), ("Brett_Ansatz", q(110.3, 225, 650, 830, ZB - 18, ZB), "Holz"),
        ("Motor_NEMA23", q(17, 93, YM - 28.2, YM + 28.2, ZA - 28.2, ZA + 28.2), "Motor"),
        ("Motorrad_3M_Z24", plus(zx(YM, ZA, -9.5, 8.5, 14.0), zx(YM, ZA, 8.5, 15.5, 9.0)), "Alu"),
        ("Achse_Umlenkung", zx(YU, ZA, -14.9, 16.3, 4.0), "Stahl"),
        ("Gummipuffer_L", zy(XP, ZP, -613, -598, 10.0), "Riemen"), ("Gummipuffer_R", zy(XP, ZP, 598, 613, 10.0), "Riemen"),
        ("Waegezelle", q(wx - 6.35, wx + 6.35, 695, 775, ZB + 12, ZB + 24.7), "Alu")]
for s, nm in ((-1, "hinten"), (1, "vorn")):
    KAUF.append(("Fuehrung_" + nm, q(s * 80 - 6, s * 80 + 6, -600, 600, ZB, ZB + 8), "Stahl"))
for nm, zk in (("oben", 1), ("unten", -1)):
    za, zb_ = sorted((ZA + zk * RA3, ZA + zk * (RA3 + 1.23)))
    KAUF.append(("Riemen_" + nm, q(-7.5, 7.5, YM, YU, za, zb_), "Riemen"))
_sch = plus(q(-57.5, -48, -593.6, -573.7, -48, -41.6), zz(-65.15, -593, -47, -42.6, 2.35))
KAUF += [("KW11_L", _sch, "Motor"), ("KW11_R", dreh180(_sch), "Motor")]
SCHL = [("Wagen_%d%d" % (s, t), q(s * 80 - 13.5, s * 80 + 13.5, t * 65 - 22.7, t * 65 + 22.7, ZB + 3, ZB + 13), "Stahl") for s in (-1, 1) for t in (-1, 1)]
pl = q(-195, 100, -SP_Y, SP_Y, -18, 0)
PLATTE_LOECHER = [(s * 80, y) for s in (-1, 1) for y in (-65, 0, 65)] + [(-27, s * y) for s in (-1, 1) for y in (52.5, 87.5)]
for x, y in PLATTE_LOECHER:
    minus(pl, zz(x, y, -19, 1, 2.25), zz(x, y, -5.5, 1, 4.6))
SCHL.append(("Schlittenplatte", pl, "Anthrazit"))


def lage():
    """Alle Teile in Einbaulage: fest [(Name, Koerper, Farbe)], schlitten (bei Y0 = 0)."""
    g = lambda n: D[n][0]
    fest = [(n, g(n), D[n][3]) for n in ("Motorbock_J0", "Motorhaube_J0", "Umlenkbock_J0", "Umlenkgabel_J0", "Umlenkrad_3M_Z24", "Umlenkhaube_J0", "Kettenhalter_fest_J0", "Ablage_Ruecken_L", "Ablage_Ruecken_R", "Waage_Boden", "Waage_Haube", "Waage_Teller")]
    fest += [("Schalterhalter_J0_L", g("Schalterhalter_J0"), "Anthrazit"), ("Schalterhalter_J0_R", dreh180(g("Schalterhalter_J0")), "Anthrazit")]
    fest += [("Kettenwanne_breit_%d" % i, schieb(g("Kettenwanne_breit_J0"), 0, i * LW), "Anthrazit") for i in range(3)]
    fest += [("Kettenwanne_schmal_%d" % i, schieb(g("Kettenwanne_schmal_J0"), 0, -i * LW), "Anthrazit") for i in range(3)]
    fest += [("Ablage_Gabel_%d" % (i + 1), schieb(g("Ablage_Gabel"), x - PLAETZE[1]), "Weiss") for i, x in enumerate(PLAETZE)]
    schl = [("Wagenblock_hinten", g("Wagenblock_J0"), "Anthrazit"), ("Wagenblock_vorn", dreh180(g("Wagenblock_J0")), "Anthrazit"), ("Kettenhalter_beweglich_J0", g("Kettenhalter_beweglich_J0"), "Anthrazit")]
    for s in (-1, 1):
        dy = 0.0 if s > 0 else -140.0
        schl += [("Riemenhalter_%d" % s, schieb(g("Riemenhalter_J0"), 0, dy), "Anthrazit"), ("Riemendeckel_%d" % s, schieb(g("Riemendeckel_J0"), 0, dy), "Anthrazit")]
    return fest + KAUF, schl + SCHL


def in_k(k, p):
    return k.pointContainment(P(*p)) != adsk.fusion.PointContainment.PointOutsidePointContainment


def pruef_teile():
    return {n: (v[0].lumps.count, round(v[0].volume * 1000), [round((getattr(v[0].boundingBox.maxPoint, a) - getattr(v[0].boundingBox.minPoint, a)) * 10, 1) for a in "xyz"]) for n, v in D.items()}


def pruef_loecher():
    return {n: [tuple(round(c, 1) for c in p) for p in l if in_k(D[n][0], p)] for n, l in LOCH.items() if any(in_k(D[n][0], p) for p in l)}


def schnitte(la, lb, ab=0.5):
    o = {}
    for na, a, _ in la:
        for nb, b, _ in lb:
            if na != nb and a.boundingBox.intersects(b.boundingBox):
                t = tbm.copy(a)
                try:
                    tbm.booleanOperation(t, b, SCHNITT)
                    v = t.volume * 1000 if t.lumps.count else 0
                except RuntimeError:
                    v = 0
                if v > ab:
                    bb = t.boundingBox
                    o[na + " x " + nb] = (round(v, 1), [round(getattr(getattr(bb, m), a_) * 10, 1) for a_ in "xyz" for m in ("minPoint", "maxPoint")])
    return o


def pruef_fest():
    f, s = lage()
    o = {}
    for l in (f, s):
        for i in range(len(l)):
            o.update(schnitte([l[i]], l[i + 1:]))
    return o


def pruef_fahrt(ys=(-500, -400, -200, 0, 200, 400, 500)):
    f, s = lage()
    f = [t for t in f if not t[0].startswith(("Riemen_", "Gummi"))]
    return {y: v for y in ys for v in (schnitte([(n, schieb(k, 0, y), c) for n, k, c in s], f),) if v}


def zeigen(y0=0.0):
    for i in range(root.occurrences.count - 1, -1, -1):
        if root.occurrences.item(i).component.name in ("Schiene_J0", "Schiene_J0_Bauraum"):
            root.occurrences.item(i).deleteMe()
    c = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    c.name = "Schiene_J0"
    f, s = lage()
    l = f + [(n, schieb(k, 0, y0), a) for n, k, a in s]
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    for n, k, a in l:
        c.bRepBodies.add(k, bf)
    bf.finishEdit()
    for i, (n, k, a) in enumerate(l):
        c.bRepBodies.item(i).name = n
        c.bRepBodies.item(i).appearance = ns["farbe"](a)
    return len(l)


def stl():
    os.makedirs(ZIEL, exist_ok=True)
    for i in range(root.occurrences.count - 1, -1, -1):
        if root.occurrences.item(i).component.name == "_STL_Schiene_J0":
            root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = "_STL_Schiene_J0"
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    for n, (k, achse, w, f) in D.items():
        t, m = tbm.copy(k), adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(w), V(*achse), P(0, 0, 0))
        tbm.transform(t, m)
        bb = t.boundingBox
        m = adsk.core.Matrix3D.create()
        m.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
        tbm.transform(t, m)
        c.bRepBodies.add(t, bf)
    bf.finishEdit()
    for i, n in enumerate(D):
        b = c.bRepBodies.item(i)
        b.name = n
        o = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL, n + ".stl"))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        design.exportManager.execute(o)
    occ.isLightBulbOn = False
    return len(D)
