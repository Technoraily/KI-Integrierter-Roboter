"""Schiene J0 mit Werkzeugablage und Waage - BAURAUM und Form (22.12.2026), noch KEINE Druckteile.

Laeuft in einem EIGENEN Namensraum (nichts im gemeinsamen Namensraum ueberschreiben):
    N = {"ns": builtins._j2ns}; exec(compile(open(pfad, encoding="utf-8").read(), pfad, "exec"), N)
Rahmen wie der Arm: x nach vorn, y entlang der Schiene, z = 0 Oberseite Schlitten (dort steht die Basis J1). Masse in mm.

Aufbau: Holzbrett 18 mm, 2 Linearfuehrungen MGN12 x 1200 mit je 2 Wagen MGN12H, Schlittenplatte Holz 18 mm (die Basis
wird wie heute mit Holzschrauben befestigt, sie bleibt unveraendert), Motor am linken Ende, offener Riemen GT2 10 mm.
Schleppkette liegt auf der Seite unter dem hinteren Ueberhang der Basis. Ablage und Waage am rechten Ende.
"""
import math

ns = globals()["ns"]
adsk, tbm, P, V, MM, design, app = (ns[k] for k in ("adsk", "tbm", "P", "V", "MM", "design", "app"))
root = design.rootComponent
huelle_, ebenen_ = ns["FORM_S"]["huelle"], ns["ebenen_koerper"]
UNION, DIFF, SCHNITT = (getattr(adsk.fusion.BooleanTypes, n + "BooleanType") for n in ("Union", "Difference", "Intersection"))

# ---------------------------------------------------------------- Masse
WEG_J0 = 1000.0
L_FUEHRUNG, SPUR, WAGEN = 1200.0, 160.0, (27.0, 45.4, 13.0)       # Wagen MGN12H: Breite, Laenge, Hoehe ueber Brett
A_WAGEN = 130.0                                                   # Abstand der Wagen je Fuehrung: 500 + 65 + 22,7 = 587,7 < 600
T_BRETT, T_SCHLITTEN, H_BLOCK = 18.0, 18.0, 22.0
ZB = -(T_SCHLITTEN + H_BLOCK + WAGEN[2])                          # Oberseite Brett
Z_ACHSE = ZB + 24.0                                               # Motor- und Umlenkachse
R_RITZEL = 20 * 2 / math.pi / 2
BRETT = (-215.0, 110.0, -690.0, 650.0)
ABLAGE = (-215.0, 225.0, 650.5, 830.0)
PLAETZE, Y_ABLAGE, Z_ABLAGE = (-155.0, -55.0, 45.0), 735.0, 110.0
WAAGE = (168.0, 735.0)
KETTE = dict(h=23.0, b=28.0, r=28.0, x=-209.0)                    # Annahme Kette innen 15 x 20, am gekauften Teil messen
Y0 = globals().get("Y0", 0.0)                                     # Lage des Schlittens


def q(x0, x1, y0, y1, z0, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0), (x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM))


def z(a, b, r):
    return tbm.createCylinderOrCone(P(*a), r * MM, P(*b), r * MM)


def h(pts):
    m = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
    return ebenen_([(e[0], e[1]) for e in huelle_(pts)], 2500.0, m)


def kante(x0, x1, y0, y1, z0, z1, f, unten=False):
    """Kasten mit 45-Grad-Fase f an der Oberseite, wie die Kappen der Basis."""
    return h([(x, y, z0) for x in (x0, x1) for y in (y0, y1)] + [(x, y, z1 - f) for x in (x0, x1) for y in (y0, y1)] + [(x, y, z1) for x in (x0 + f, x1 - f) for y in (y0 + f, y1 - f)])


def eck12(cx, cy, r, z0, z1, r1=None):
    c = lambda rr, zz: [(cx + rr * math.cos(math.radians(30 * i)), cy + rr * math.sin(math.radians(30 * i)), zz) for i in range(12)]
    return h(c(r, z0) + c(r1 or r, z1))


def plus(k, *t):
    for b in t:
        tbm.booleanOperation(k, b, UNION)
    return k


def minus(k, *t):
    for b in t:
        tbm.booleanOperation(k, b, DIFF)
    return k


T = []                                                            # (Name, Koerper, Farbe)
# ---------------------------------------------------------------- fester Teil
T.append(("Brett", q(*BRETT, ZB - T_BRETT, ZB), "Holz"))
for s, n in ((-1, "hinten"), (1, "vorn")):
    T.append(("Fuehrung_" + n, q(s * SPUR / 2 - 6, s * SPUR / 2 + 6, -L_FUEHRUNG / 2, L_FUEHRUNG / 2, ZB, ZB + 8), "Stahl"))
ym, yu = BRETT[2] + 48.0, BRETT[3] - 25.0
T += [("Motor_J0", q(10, 50, ym - 21, ym + 21, Z_ACHSE - 21, Z_ACHSE + 21), "Motor"),
      ("Ritzel_J0", z((-6, ym, Z_ACHSE), (8, ym, Z_ACHSE), 8.0), "Alu"), ("Umlenkrolle", z((-6, yu, Z_ACHSE), (6, yu, Z_ACHSE), 8.0), "Alu")]
for n, zz in (("oben", Z_ACHSE + R_RITZEL), ("unten", Z_ACHSE - R_RITZEL)):
    T.append(("Riemen_" + n, q(-5, 5, ym, yu, zz - 0.8, zz + 0.8), "Riemen"))
mk = kante(-62, 104, BRETT[2] + 2, -609, ZB, -2.0, 14.0)          # Motorhaube, vorn offen fuer den Riemen
minus(mk, q(-59, 101, BRETT[2] + 5, -600, ZB - 1, -5.0 - 14.0))
T.append(("Motorhaube_J0", mk, "Anthrazit"))
T.append(("Streifen_Motorhaube", q(-62.5, 104.5, BRETT[2] + 1.5, -609, ZB + 30, ZB + 33), "Rot"))
uk = kante(-62, 104, 609, BRETT[3] - 2, ZB, -20.0, 10.0)
minus(uk, q(-59, 101, 600, BRETT[3] - 5, ZB - 1, -33.0))
T.append(("Umlenkhaube_J0", uk, "Anthrazit"))
for yy, n in ((-592.0, "links"), (592.0, "rechts")):
    T.append(("Endschalter_J0_" + n, q(-60, -40, yy - 5, yy + 5, ZB, ZB + 16), "Rot"))
# Schleppkette auf der Seite: festes Ende in der Mitte, Bogen wandert halb so schnell wie der Schlitten
K = KETTE
a = (WEG_J0 / 2 + Y0) / 2 + 10.0
xa, xi = K["x"], K["x"] + 2 * K["r"] + K["h"]                      # Aussenkanten der zwei Straenge
T.append(("Kette_fest", q(xa, xa + K["h"], 0.0, a, ZB + 1, ZB + 1 + K["b"]), "Riemen"))
T.append(("Kette_beweglich", q(xi - K["h"] + K["h"], xi + K["h"], Y0, a, ZB + 1, ZB + 1 + K["b"]), "Riemen"))
cx = (xa + xi + K["h"]) / 2
ro = (xi + K["h"] - xa) / 2
bo = minus(z((cx, a, ZB + 1), (cx, a, ZB + 1 + K["b"]), ro), z((cx, a, ZB), (cx, a, ZB + 40), ro - K["h"]), q(cx - 100, cx + 100, a - 100, a, ZB, ZB + 40))
T.append(("Kette_Bogen", bo, "Riemen"))
T.append(("Kettenrinne", minus(q(xa - 4, xi + K["h"] + 4, -20, 590, ZB, ZB + 12), q(xa - 1, xi + K["h"] + 1, -17, 587, ZB + 1, ZB + 20)), "Anthrazit"))
# ---------------------------------------------------------------- Schlitten
for s in (-1, 1):
    for t in (-1, 1):
        x, y = s * SPUR / 2, Y0 + t * A_WAGEN / 2
        T.append(("Wagen_%d%d" % (s, t), q(x - WAGEN[0] / 2, x + WAGEN[0] / 2, y - WAGEN[1] / 2, y + WAGEN[1] / 2, ZB + 3, ZB + WAGEN[2]), "Stahl"))
    T.append(("Wagenblock_%d" % s, q(s * SPUR / 2 - 16, s * SPUR / 2 + 16, Y0 - 95, Y0 + 95, ZB + WAGEN[2], -T_SCHLITTEN), "Anthrazit"))
T.append(("Riemenklemme_J0", q(-16, 16, Y0 - 25, Y0 + 25, Z_ACHSE + 1.0, -T_SCHLITTEN), "Anthrazit"))
T.append(("Schlittenplatte", q(-195, 100, Y0 - 105, Y0 + 105, -T_SCHLITTEN, 0), "Anthrazit"))        # Holz, schwarz gestrichen
# ---------------------------------------------------------------- Ablage und Waage
T.append(("Brett_Ablage", q(*ABLAGE, ZB - T_BRETT, ZB), "Holz"))
bk = h([(x, y, ZB) for x in (-210, 100) for y in (786, 826)] + [(x, y, Z_ABLAGE - 30) for x in (-210, 100) for y in (790, 822)] + [(x, y, Z_ABLAGE + 8) for x in (-198, 88) for y in (796, 814)])
minus(bk, h([(x, y, zz) for x, zz in ((-180, ZB + 14), (70, ZB + 14), (-180, Z_ABLAGE - 50), (70, Z_ABLAGE - 50), (-150, Z_ABLAGE - 26), (40, Z_ABLAGE - 26)) for y in (780, 830)]))
T.append(("Ablage_Ruecken", bk, "Anthrazit"))
for i, x in enumerate(PLAETZE):
    g = h([(x + a_, b_, zz) for a_, b_ in ((-47, 800), (47, 800), (-47, 712), (47, 712), (-36, 692), (36, 692)) for zz in (Z_ABLAGE - 8, Z_ABLAGE)])
    minus(g, z((x, Y_ABLAGE, 0), (x, Y_ABLAGE, 200), 30.0), q(x - 30, x + 30, 600, Y_ABLAGE, 0, 200))
    for s in (-1, 1):                                             # Rand, der das Werkzeug seitlich fuehrt
        plus(g, q(*sorted((x + s * 42.0, x + s * 47.0)), 714, 800, Z_ABLAGE - 1, Z_ABLAGE + 4))
    T.append(("Ablage_Platz_%d" % (i + 1), g, "Weiss"))
    T.append(("Werkzeugplatte_%d" % (i + 1), eck12(x, Y_ABLAGE, 40.7, Z_ABLAGE, Z_ABLAGE + 7), "Anthrazit"))
x = PLAETZE[0]                                                    # Beispielwerkzeuge, nur Ansicht
T.append(("Greifer_Koerper", kante(x - 27, x + 27, Y_ABLAGE - 20, Y_ABLAGE + 20, 55, Z_ABLAGE, 4), "Weiss"))
for s in (-1, 1):
    T.append(("Greifer_Finger_%d" % s, q(*sorted((x + s * 14, x + s * 22)), Y_ABLAGE - 8, Y_ABLAGE + 8, 5, 56), "Rot"))
x = PLAETZE[1]
T.append(("Gabel_Platte", q(x - 26, x + 26, Y_ABLAGE - 26, Y_ABLAGE + 26, 96, Z_ABLAGE), "Weiss"))
for s in (-1, 1):
    T.append(("Gabel_Zinke_%d" % s, q(*sorted((x + s * 12, x + s * 20)), Y_ABLAGE + 12, Y_ABLAGE + 18, 20, 97), "Rot"))
x = PLAETZE[2]
T.append(("Stift_Halter", z((x, Y_ABLAGE, 60), (x, Y_ABLAGE, Z_ABLAGE), 15.0), "Weiss"))
T.append(("Stift", z((x, Y_ABLAGE, 20), (x, Y_ABLAGE, 61), 5.0), "Rot"))
wx, wy = WAAGE
T.append(("Waage_Sockel", kante(wx - 52, wx + 52, wy - 60, wy + 60, ZB, ZB + 30, 8), "Anthrazit"))
T.append(("Waage_Ring", eck12(wx, wy, 47, ZB + 30.5, ZB + 33), "Rot"))
T.append(("Waage_Teller", eck12(wx, wy, 50, ZB + 33, ZB + 39, 47), "Weiss"))

# ---------------------------------------------------------------- einfuegen
ns["_FARBEN_V4"].update({"Holz": (196, 164, 116)})
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Schiene_J0_Bauraum":
        root.occurrences.item(i).deleteMe()
S0 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
S0.name = "Schiene_J0_Bauraum"
_bf = S0.features.baseFeatures.add()
_bf.startEdit()
for _n, _k, _f in T:
    S0.bRepBodies.add(_k, _bf)
_bf.finishEdit()
for _i, (_n, _k, _f) in enumerate(T):
    S0.bRepBodies.item(_i).name = _n
    S0.bRepBodies.item(_i).appearance = ns["farbe"](_f)
ERGEBNIS = {"koerper": len(T), "brett_oben": ZB, "gesamt_laenge": ABLAGE[3] - BRETT[2], "breite": ABLAGE[1] - BRETT[0]}
