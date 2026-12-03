"""Säule J2, tragendes Gerüst (1. Stand 04.12.2026) in der freigegebenen Hülle Schulter V6.

Teile (PETG, tragend): Platte_R / Platte_L (8 mm, y ±35..43), Boden auf dem J1-Teller.
Achsen: J2-Achse Ø 8 fest durch beide Platten (Oberarm dreht auf Lagern darauf, Doppelrad GT2 Z72 + 3M Z16
lose rechts aussen), Welle Z Ø 8 in 608-Lagern in beiden Platten (Lagerschieber zum Spannen von 3M und 5M),
Motor am Innenflansch der rechten Platte in Langlöchern (spannt GT2), Bremse durch die linke Platte.
Prüfung: jedes Teil muss ganz in den Schalen von Schulter V6 liegen (HUELLE_AUSSEN = 0).
Ausführen im Fusion-Python nach basis_j1.py und arm_gestaltung_v4.py.
"""
import math

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schulter_v6_gestaltung.py", encoding="utf-8").read())

NAME_GERUEST = "Saeule_J2"
Z_BODEN = (Z_TELLER, Z_TELLER + 8.0)
D_LAGER = 22.2                       # 608, liegend gedruckt (Toleranztest 18.10.)
M5_SAEULE = [(45.0, 20.0), (45.0, -20.0), (-50.0, 20.0), (-50.0, -20.0)]   # wie basis_j1.py M5_POS (04.12.)
HUB = 3.0                            # Spannweg ±
SPALT_SCHALE = 3.0                   # Platte bleibt 3 mm innerhalb der Schalenkontur (Haut 2 + 1 Luft)


def einheit(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / l, (b[1] - a[1]) / l)


def langloch_y(c, u, r, y0, y1):
    """Langloch senkrecht zu y: Kreis r, um ±HUB in Richtung u verschoben."""
    a = (c[0] - u[0] * HUB, c[1] - u[1] * HUB)
    b = (c[0] + u[0] * HUB, c[1] + u[1] * HUB)
    return prisma_xz(kreis(*a, r, 32) + kreis(*b, r, 32), y0, y1)


def prisma_xy(pts, z0, z1):
    """Konvexes Prisma: Umriss in (x, y), Höhe in z (Umweg über prisma_xz und Drehung)."""
    k = prisma_xz([(x, -y) for x, y in pts], z0, z1)          # (x, z=-y) mit Dicke in y=z
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(90), V(1, 0, 0), P(0, 0, 0))  # (x, y, z) -> (x, -z, y)
    tbm.transform(k, m)
    return k


DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
UNION = adsk.fusion.BooleanTypes.UnionBooleanType

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_GERUEST:
        root.occurrences.item(i).deleteMe()
G = komponente(root, NAME_GERUEST)

U_ZW = einheit(ZW, J2)               # Spannrichtung Welle Z (zur J2-Achse hin)
U_MO = einheit(MO, J2)               # Spannrichtung Motor
um_platte = [(x, max(z, Z_BODEN[1])) for x, z in einziehen2(um_w, SPALT_SCHALE)]

for sgn, s_ in ((1, "R"), (-1, "L")):
    y0, y1 = sorted((sgn * Y_PLATTE, sgn * (Y_PLATTE + T_PLATTE)))
    k = prisma_xz(um_platte, y0, y1)
    tbm.booleanOperation(k, zyl_y(*J2, y0 - 1, y1 + 1, 4.0 + 0.05), DIFF)          # J2-Achse, Presssitz
    tbm.booleanOperation(k, langloch_y(ZW, U_ZW, 14.0, y0 - 1, y1 + 1), DIFF)       # Fenster Lagerschieber Z
    if sgn > 0:
        tbm.booleanOperation(k, langloch_y(MO, U_MO, 12.0, y0 - 1, y1 + 1), DIFF)   # Motorbund Ø 22 + Ritzel
        for dx in (-15.5, 15.5):
            for dz in (-15.5, 15.5):
                tbm.booleanOperation(k, langloch_y((MO[0] + dx, MO[1] + dz), U_MO, 1.7, y0 - 1, y1 + 1), DIFF)
    else:
        tbm.booleanOperation(k, langloch_y(MO, U_MO, R_BREMSE + 1.5, y0 - 1, y1 + 1), DIFF)   # Bremse
    ablegen(G, "Platte_" + s_, k, "Anthrazit")

# Boden: auf dem Teller, ganz unter der Schale (Fasen der V6-Schalen lassen unten nur |y| <= 24 vorn frei).
# Mittelteil vorn/hinten |y| <= 24, hinten unter den Plattenfüssen breiter bis |y| 43 (dort liegt die Wange).
kb = prisma_xy([(-95.0, -24.0), (55.0, -24.0), (55.0, 24.0), (-95.0, 24.0)], *Z_BODEN)
# breiter Teil nur oben (4 mm), weil die Schalen unten zwischen Säulenkörper und Wange eine Kerbe haben
tbm.booleanOperation(kb, prisma_xy([(-88.0, -(Y_PLATTE + T_PLATTE)), (-46.0, -(Y_PLATTE + T_PLATTE)),
                                    (-46.0, Y_PLATTE + T_PLATTE), (-88.0, Y_PLATTE + T_PLATTE)],
                                   Z_BODEN[1] - 4.0, Z_BODEN[1]), UNION)
zapfen = tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 6.0), 32.5 * MM, P(0, 0, Z_TELLER), 32.5 * MM)
tbm.booleanOperation(kb, zapfen, UNION)
tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 7), 29.0 * MM, P(0, 0, Z_BODEN[1] + 1), 29.0 * MM), DIFF)
for x, y in M5_SAEULE:
    tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(x, y, Z_TELLER - 1), 2.75 * MM, P(x, y, Z_BODEN[1] + 1), 2.75 * MM), DIFF)
ablegen(G, "Boden", kb, "Anthrazit")
einfuegen()
print("Platte y %.1f..%.1f, Boden z %.1f..%.1f" % (Y_PLATTE, Y_PLATTE + T_PLATTE, Z_BODEN[0], Z_BODEN[1]))
