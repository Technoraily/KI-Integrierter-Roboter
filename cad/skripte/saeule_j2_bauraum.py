"""Säule J2 - Bauraummodell (nur Platzhalter, keine Druckteile), Stand 03.12.2026.

Antrieb Variante B (72:1): GT2 20:72 (Motor -> Vorgelegewelle VW), 3M 16:80 (VW -> Zwischenwelle ZW),
5M 18:72, 25 mm breit (ZW -> J2, Scheibe Ø 115 fest am Oberarm).
Anordnung: Motor quer (Welle parallel zu J2) hinten in der Säule, Stufen als Treppe nach oben.
y-Lagen: 5M in der Mitte (Oberarm-Ebene), GT2 und 3M nebeneinander auf der +y-Seite ausserhalb der
Wange, Bremse auf der hinteren Motorwelle (-y-Seite).

Riemen nach Zähnezahl gewählt (Länge im Handel noch prüfen):
5M 410 mm (82 Z), 3M 282 mm (94 Z), GT2 188 mm geschlossen.

Ausführen im Fusion-Python (MCP-Add-in), nach basis_j1.py:
    exec(open(pfad, encoding="utf-8").read())
Masse in mm; x nach vorn, y quer, z nach oben, z = 0 Oberseite Holzplatte, J2-Achse parallel zu y.
"""
import math
import os

_ORDNER = r"C:\Claude\KI-Integrierter Roboter\cad\skripte"
_q = open(os.path.join(_ORDNER, "arm_gestaltung_v4.py"), encoding="utf-8").read()
exec(_q[:_q.index("\n# ---------------------------------------------------------------- Aufräumen")])
_FARBEN_V4.update({"Motor": (38, 38, 40), "Riemen5M": (196, 64, 60), "Riemen3M": (30, 150, 70),
                   "RiemenGT2": (40, 110, 200), "Stahl": (175, 178, 182), "Bremse": (230, 170, 40),
                   "Rot": AKZENT})

# ---------------------------------------------------------------- Parameter (mm)
Z_TELLER = 103.5          # Oberseite J1-Teller (Schnittstelle)
J2 = (0.0, H_SCHULTER)    # (x, z)


def achsabstand(L, d1, d2):
    a, b = (d2 - d1) ** 2 / 4.0, L - math.pi * (d1 + d2) / 2.0
    c = b / 2.0
    for _ in range(60):
        c = (b - a / c) / 2.0
    return c


pd = lambda z, t: z * t / math.pi            # Teilkreisdurchmesser
R5G, R5K = pd(72, 5) / 2, pd(18, 5) / 2
R3G, R3K = pd(80, 3) / 2, pd(16, 3) / 2
R2G, R2K = pd(72, 2) / 2, pd(20, 2) / 2
try:
    VARIANTE
except NameError:
    VARIANTE = "treppe"        # "treppe" (03.12. erste Fassung) oder "gefaltet" (Doppelrad lose auf der J2-Achse)
GEFALTET = VARIANTE.startswith("gefaltet")
INNEN = VARIANTE == "gefaltet_innen"   # Motor innen vorn unter dem Arm, langer GT2-Riemen
MITTE = VARIANTE.startswith("gefaltet_mitte")
# Mitte 70: Welle Z flach (70°), Motor tief (-78, 129); Mitte 50: Welle Z wie bisher (50°), Motor (-104, 149)
MITTE_W, MITTE_MO, MITTE_L = (50.0, (-104.0, 149.0), 326.0) if VARIANTE == "gefaltet_mitte50" else (70.0, (-78.0, 129.0), 310.0)   # Motor liegend in der Mitte unter dem 5M-Riemen, Bremse links (04.12.)
ZWEI = VARIANTE == "gefaltet_zwei"     # nur zwei Achsen: Motor aussen gleichachsig zu Welle Z (04.12.)
HINTEN = VARIANTE == "gefaltet_hinten" or ZWEI   # GT2 aussen, 3M innen (gleiche Ebenen)
L5M, L3M = 410.0, (318.0 if GEFALTET else 282.0)
LGT2 = MITTE_L if MITTE else 258.0 if ZWEI else (280.0 if INNEN else (400.0 if VARIANTE == "gefaltet_hinten" else 188.0))
C3 = achsabstand(L5M, 2 * R5K, 2 * R5G)
C2 = achsabstand(L3M, 2 * R3K, 2 * R3G)
C1 = achsabstand(LGT2, 2 * R2K, 2 * R2G)

W_ZW = math.radians(MITTE_W if MITTE else 50.0)                      # ZW hinter J2, 50° aus der Senkrechten nach hinten
ZW = (J2[0] - C3 * math.sin(W_ZW), J2[1] - C3 * math.cos(W_ZW))
if GEFALTET:
    # Doppelrad GT2 Z72 + 3M Z16 dreht lose auf der J2-Achse; 3M und 5M laufen beide J2 <-> ZW.
    VW = J2
    if MITTE:                                   # Motor hinten unten, Richtung aus 2D-Suche (-78, 127)
        _w = math.atan2(MITTE_MO[1] - J2[1], MITTE_MO[0] - J2[0])
        MO = (J2[0] + C1 * math.cos(_w), J2[1] + C1 * math.sin(_w))
    elif ZWEI:                                  # Motor auf der Achse von Welle Z, aussen an der Wange
        MO = ZW
    elif INNEN or HINTEN:                       # Motor innen in der Säule, auf dem Säulenboden
        Z_MO = Z_TELLER + 5.0 + 42.3 / 2   # 5 mm Säulenboden unter dem Motor
        MO = ((-1 if HINTEN else 1) * math.sqrt(C1 ** 2 - (J2[1] - Z_MO) ** 2), Z_MO)
    else:
        W_MO = math.radians(135.0)              # Motor vorn unten, 135° aus der Senkrechten nach vorn
        MO = (J2[0] + C1 * math.sin(W_MO), J2[1] + C1 * math.cos(W_MO))
else:
    X_VW = -118.0                               # VW senkrecht über dem Motor
    VW = (X_VW, ZW[1] + math.sqrt(C2 ** 2 - (X_VW - ZW[0]) ** 2))
    MO = (VW[0], VW[1] - C1)                    # Motor senkrecht unter VW (Spannen: Motor in Langlöchern senkrecht)

K_MOTOR = 42.3
Y_WANGE = 36.0                                   # Aussenseite der Wange (Gestaltung: 32 + 4)
Y_5M = (-12.5, 12.5)                             # Riemenbreite 25
Y_GT2 = (40.0, 50.0)                             # 10 mm
Y_3M = (54.0, 69.0)                              # 15 mm
if HINTEN:                                       # 3M innen, GT2 aussen: Welle Z endet vor der GT2-Ebene
    Y_3M = (40.0, 55.0)
    Y_GT2 = (60.5, 70.5)                         # 3,5 mm Luft hinter dem Wellenende Z (Sicherungsring)
BORD = 1.5
if MITTE:                                            # Motor quer zwischen den Wangen, Flansch nach +y
    # 04.12.: tragende Platten 8 mm (y 35..43), Riemen ausserhalb: GT2 45,5..55,5, 3M 59,5..74,5
    T_PLATTE, Y_PLATTE = 8.0, 35.0
    Y_GT2 = (Y_PLATTE + T_PLATTE + 1.0 + BORD, Y_PLATTE + T_PLATTE + 1.0 + BORD + 10.0)
    Y_3M = (Y_GT2[1] + BORD + 1.0 + BORD, Y_GT2[1] + BORD + 1.0 + BORD + 15.0)
    Y_MOTOR = (Y_PLATTE - 60.0, Y_PLATTE)            # Flansch an der Innenseite der rechten Platte
    Y_BREMSE = (Y_MOTOR[0] - 30.0, Y_MOTOR[0])       # Bremse durch die linke Platte
elif ZWEI:                                             # Motor aussen, Flansch nach innen auf die GT2-Ebene
    Y_MOTOR = (Y_GT2[1] + BORD + 2.0, Y_GT2[1] + BORD + 2.0 + 60.0)
    Y_BREMSE = (Y_MOTOR[1], Y_MOTOR[1] + 30.0)
elif HINTEN:                                         # Motor innen, Flansch zeigt nach aussen auf die GT2-Ebene
    Y_MOTOR = (Y_GT2[0] - BORD - 2.0 - 60.0, Y_GT2[0] - BORD - 2.0)
    Y_BREMSE = (Y_MOTOR[0] - 30.0, Y_MOTOR[0])
elif GEFALTET and not INNEN:                         # Motor aussen, Flansch zeigt nach innen auf die GT2-Ebene
    Y_MOTOR = (Y_GT2[1] + BORD + 2.0, Y_GT2[1] + BORD + 2.0 + 60.0)   # 2 mm Luft zur Bordscheibe Z72
    Y_BREMSE = (Y_MOTOR[1], Y_MOTOR[1] + 30.0)
else:
    Y_MOTOR = (Y_GT2[0] - 2.0 - 60.0, Y_GT2[0] - 2.0)   # Flansch 2 mm vor der GT2-Ebene
    Y_BREMSE = (Y_MOTOR[0] - 30.0, Y_MOTOR[0])          # Annahme Ø 40 × 30, ohne Datenblatt
R_BREMSE = 20.0


# ---------------------------------------------------------------- Hilfen (Temp-BRep)
def zyl_y(x, z, y0, y1, r):
    return tbm.createCylinderOrCone(P(x, y0, z), r * MM, P(x, y1, z), r * MM)


def quader(x0, x1, y0, y1, z0, z1):
    ob = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                                                V(1, 0, 0), V(0, 1, 0),
                                                abs(x1 - x0) * MM, abs(y1 - y0) * MM, abs(z1 - z0) * MM)
    return tbm.createBox(ob)


def _huelle2(pts):
    pts = sorted(set((round(a, 6), round(b, 6)) for a, b in pts))

    def kr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    u, o = [], []
    for p in pts:
        while len(u) >= 2 and kr(u[-2], u[-1], p) <= 0:
            u.pop()
        u.append(p)
    for p in reversed(pts):
        while len(o) >= 2 and kr(o[-2], o[-1], p) <= 0:
            o.pop()
        o.append(p)
    return u[:-1] + o[:-1]


def prisma_xz(pts, y0, y1):
    """Konvexes Prisma: Umriss in (x, z), Dicke in y."""
    h = _huelle2(pts)
    xs = [p[0] for p in h]; zs = [p[1] for p in h]
    k = quader(min(xs) - 1, max(xs) + 1, y0, y1, min(zs) - 1, max(zs) + 1)
    S = 4 * max(max(xs) - min(xs), max(zs) - min(zs)) + 50
    for i in range(len(h)):
        (ax, az), (bx, bz) = h[i], h[(i + 1) % len(h)]
        l = math.hypot(bx - ax, bz - az)
        if l < 1e-6:
            continue
        nx, nz = (bz - az) / l, -(bx - ax) / l
        mx, mz = (ax + bx) / 2 + nx * S / 2, (az + bz) / 2 + nz * S / 2
        ob = adsk.core.OrientedBoundingBox3D.create(P(mx, (y0 + y1) / 2, mz), V(nx, 0, nz), V(0, 1, 0),
                                                    S * MM, (y1 - y0 + 10) * MM, S * MM)
        tbm.booleanOperation(k, tbm.createBox(ob), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return k


def kreis(x, z, r, n=48):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def riemen(a, ra, b, rb, y0, y1, t=2.0):
    k = prisma_xz(kreis(*a, ra + t) + kreis(*b, rb + t), y0, y1)
    tbm.booleanOperation(k, prisma_xz(kreis(*a, ra) + kreis(*b, rb), y0 - 1, y1 + 1),
                         adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return k


def ablegen(comp, name, k, f):
    _wartend.setdefault(comp.entityToken, (comp, []))[1].append((name, k, f))


NAME_SAEULE = "Saeule_J2_Bauraum" + ("_" + VARIANTE if GEFALTET else "")
# ---------------------------------------------------------------- Aufräumen, Komponente
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_SAEULE:
        root.occurrences.item(i).deleteMe()
S = komponente(root, NAME_SAEULE)

# ---------------------------------------------------------------- Stufe 3: 5M 18:72 (Mitte)
ablegen(S, "Scheibe_5M_Z72_Oberarm", zyl_y(*J2, Y_5M[0] - BORD, Y_5M[1] + BORD, R5G), "Rot")
ablegen(S, "Ritzel_5M_Z18", zyl_y(*ZW, Y_5M[0] - BORD, Y_5M[1] + BORD, R5K + 2), "Stahl")
ablegen(S, "Riemen_5M_410_25", riemen(J2, R5G, ZW, R5K, *Y_5M), "Riemen5M")
ablegen(S, "Welle_ZW_8", zyl_y(*ZW, -Y_WANGE, Y_3M[1] + 2, 4.0), "Stahl")
ablegen(S, "Welle_J2_Platzhalter", zyl_y(*J2, -Y_WANGE, Y_WANGE, 6.0), "Stahl")

# ---------------------------------------------------------------- Stufe 2: 3M 16:80 (+y aussen)
ablegen(S, "Scheibe_3M_Z80", zyl_y(*ZW, Y_3M[0] - BORD, Y_3M[1] + BORD, R3G + 1), "Stahl")
ablegen(S, "Ritzel_3M_Z16", zyl_y(*VW, Y_3M[0] - BORD, Y_3M[1] + BORD, R3K + 2), "Stahl")
ablegen(S, "Riemen_3M_%d_15" % L3M, riemen(VW, R3K, ZW, R3G, *Y_3M), "Riemen3M")
ablegen(S, "Achse_J2_aussen_fest" if GEFALTET else "Welle_VW_8", zyl_y(*VW, Y_WANGE, max(Y_3M[1], Y_GT2[1]) + (BORD if MITTE else 3), 4.0), "Stahl")

# ---------------------------------------------------------------- Stufe 1: GT2 20:72 (+y, innen)
ablegen(S, "Scheibe_GT2_Z72", zyl_y(*VW, Y_GT2[0] - BORD, Y_GT2[1] + BORD, R2G + 1), "Stahl")
ablegen(S, "Ritzel_GT2_Z20", zyl_y(*MO, Y_GT2[0] - BORD, Y_GT2[1] + BORD, R2K + 2), "Stahl")
ablegen(S, "Riemen_GT2_%d_10" % LGT2, riemen(MO, R2K, VW, R2G, *Y_GT2), "RiemenGT2")

# ---------------------------------------------------------------- Motor 60 mm, Bremse (Annahme)
h = K_MOTOR / 2
# Gehäuse mit Eckfasen 3 mm (typisch NEMA 17, am echten Motor nachmessen; die Schale Rücken braucht >= 3 mm)
_f3 = 3.0
ablegen(S, "Motor_J2_60", prisma_xz([(MO[0] + sx * h, MO[1] + sz * (h - _f3)) for sx in (-1, 1) for sz in (-1, 1)] +
                                    [(MO[0] + sx * (h - _f3), MO[1] + sz * h) for sx in (-1, 1) for sz in (-1, 1)],
                                    Y_MOTOR[0], Y_MOTOR[1]), "Motor")
ablegen(S, "Bremse_Annahme_D40x30", zyl_y(*MO, Y_BREMSE[0], Y_BREMSE[1], R_BREMSE), "Bremse")

einfuegen()
print("Riemen GT2 %d: C1 %.1f mm, Soll (Achsabstand 5M) %.1f mm" % (LGT2, C1, C3))
print("C3 5M = %.1f, C2 3M = %.1f, C1 GT2 = %.1f" % (C3, C2, C1))
print("ZW = (%.1f, %.1f), VW = (%.1f, %.1f), Motor = (%.1f, %.1f)" % (ZW + VW + MO))
print("Unterkante Z80: z %.1f, Motor unten: z %.1f, oben: z %.1f" % (ZW[1] - R3G - 1, MO[1] - h, MO[1] + h))
