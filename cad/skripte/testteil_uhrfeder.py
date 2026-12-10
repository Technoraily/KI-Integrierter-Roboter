"""Testteil Uhrfeder J2 / J3 (10.12.2026, Gutachten Oberarm R1 W7, R2 N9).

Zweck: Bevor Z72 und Kern gedruckt werden, das Kabelband in Originalgrösse von Hand drehen:
  - läuft das Band (16 x 3,6, Litzen 0,25 mm²) zwischen Kern r 16 und Dose r 37 (J2) bzw. r 40 (J3) ohne zu klemmen?
  - wie viel Hub geht wirklich? (gerechnet praktisch J2 309°, J3 379°; gebraucht 140° / 245°)
  - passen 37 Litzen durch Tasche und Schlitz (r 9..16,5, ±27°)?  Wie gross ist die Reibung?
Teile (alle PLA, flach, ohne Stützen):
  Grundplatte_Kern: Scheibe Ø 100 x 4 mit Kern r 16 x 18 (wie Kabelkern J2: Tasche r 9..16,5, ±27°, durchgehend bis
      unter die Platte), Spitze r 6 und Zapfen Ø 7,9 für ein 608; unten eine Rille für das Bündel und 2 Schlitze für
      einen Kabelbinder (Klemmsteg, N9). Skala oben: Strich alle 30° (0° lang), r 45..49.
  Dose_J2 (r 37) und Dose_J3 (r 40): Becher, Boden oben mit 3 Fenstern (Band beobachten), 608-Sitz Ø 22,2 mit Rand,
      Bandaustritt 12 breit bei 90°, daneben eine Öse für einen Kabelbinder (äusseres Bandende), Zeiger aussen bei 0°.
Lage: Grundplatte z -4..0, Dose darüber (Rand 0,5 über der Platte). Druck: Grundplatte unten flach, Dose mit dem
Boden auf dem Bett (umgedreht). Komponente Testteil_Uhrfeder bei x 400; STL in cad/export/stl/Testteil_Uhrfeder.
Masse aus oberarm_j3.py / kw11_kern_j2.py: R_KERN 16, R_DOSE 37 / R_DOSE_J3 40, B_BAND_AUS 12, R_TASCHE (9, 16,5),
W_TASCHE 27, D_608 22,2.
"""
import math
import os

tbm = adsk.fusion.TemporaryBRepManager.get()
B = adsk.fusion.BooleanTypes
U, D_, S_ = B.UnionBooleanType, B.DifferenceBooleanType, B.IntersectionBooleanType
root = design.rootComponent
M = 0.1
X0 = 400.0                                   # neben dem Roboter
P = lambda x, y, z: adsk.core.Point3D.create((x + X0) * M, y * M, z * M)
ORDNER = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Testteil_Uhrfeder"

R_KERN, R_TASCHE, W_TASCHE, W_TASCHE_MITTE = 16.0, (9.0, 16.5), 27.0, 205.0
R_DOSEN = {"Dose_J2": 37.0, "Dose_J3": 40.0}
B_AUS, W_AUS = 12.0, 90.0
D_608, B_608 = 22.2, 7.0
H_KERN, R_SPITZE, R_ZAPFEN = 18.0, 6.0, 3.95       # Zapfen Ø 7,9 (608 innen Ø 8)
WAND, SPALT = 2.5, 0.5
R_PLATTE, T_PLATTE = 50.0, 4.0


def zyl(x, y, z0, z1, r):
    return tbm.createCylinderOrCone(P(x, y, z0), r * M, P(x, y, z1), r * M)


def prisma(pts, z0, z1):
    """Senkrechtes Prisma über einem konvexen Polygon (x, y)."""
    k = None
    for i in range(1, len(pts) - 1):
        t = _dreieck(pts[0], pts[i], pts[i + 1], z0, z1)
        if k is None:
            k = t
        else:
            tbm.booleanOperation(k, t, U)
    return k


def _dreieck(a, b, c, z0, z1):
    # Dreiecksprisma als Schnitt von 3 grossen Quadern (Halbräume)
    k = quader_um(-200, 200, -200, 200, z0, z1)
    for p, q in ((a, b), (b, c), (c, a)):
        tbm.booleanOperation(k, halbraum(p, q, (a, b, c), z0, z1), S_)
    return k


def quader_um(x0, x1, y0, y1, z0, z1):
    ob = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                                                adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                                                (x1 - x0) * M, (y1 - y0) * M, (z1 - z0) * M)
    return tbm.createBox(ob)


def halbraum(p, q, tri, z0, z1):
    """Quader auf der Seite der Kante p-q, auf der das Dreieck liegt."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    l = math.hypot(dx, dy)
    ux, uy = dx / l, dy / l
    nx, ny = -uy, ux
    cx = sum(t[0] for t in tri) / 3.0
    cy = sum(t[1] for t in tri) / 3.0
    if (cx - p[0]) * nx + (cy - p[1]) * ny < 0:
        nx, ny = -nx, -ny
    g = 400.0
    mx, my = (p[0] + q[0]) / 2 + nx * g / 2, (p[1] + q[1]) / 2 + ny * g / 2
    ob = adsk.core.OrientedBoundingBox3D.create(P(mx, my, (z0 + z1) / 2), adsk.core.Vector3D.create(ux, uy, 0),
                                                adsk.core.Vector3D.create(nx, ny, 0), g * M, g * M, (z1 - z0) * M)
    return tbm.createBox(ob)


def pol(r, w):
    return (r * math.cos(math.radians(w)), r * math.sin(math.radians(w)))


def sektor(r0, r1, w0, w1, z0, z1, n=6):
    k = None
    for i in range(n):
        a0, a1 = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n
        t = prisma([pol(r0, a0), pol(r1, a0), pol(r1, a1), pol(r0, a1)], z0, z1)
        if k is None:
            k = t
        else:
            tbm.booleanOperation(k, t, U)
    return k


def block(w, r0, r1, t0, t1, z0, z1):
    """Quader in radialer Richtung w: r0..r1, quer t0..t1."""
    u, n = pol(1, w), pol(1, w + 90)
    pts = [(u[0] * r + n[0] * t, u[1] * r + n[1] * t) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
    return prisma(pts, z0, z1)


# ---------------------------------------------------------------- Grundplatte mit Kern
gp = zyl(0, 0, -T_PLATTE, 0.0, R_PLATTE)
tbm.booleanOperation(gp, zyl(0, 0, -0.01, H_KERN, R_KERN), U)
tbm.booleanOperation(gp, zyl(0, 0, H_KERN - 0.01, H_KERN + SPALT + 0.6, R_SPITZE), U)   # Spitze: nur Innenring 608
tbm.booleanOperation(gp, zyl(0, 0, H_KERN + SPALT + 0.5, H_KERN + SPALT + 0.6 + B_608 - 0.5, R_ZAPFEN), U)
# Tasche wie Kabelkern J2, durchgehend durch Kern und Platte (Litzen gehen unten hinaus)
tbm.booleanOperation(gp, sektor(R_TASCHE[0], R_TASCHE[1] + 1.0, W_TASCHE_MITTE - W_TASCHE, W_TASCHE_MITTE + W_TASCHE,
                                -T_PLATTE - 1, H_KERN + 0.01), D_)
# Rille unten für das Bündel (10 breit, 2,5 tief) radial nach aussen, Kabelbinder-Schlitze 3 x 1,6 beidseits bei r 30
tbm.booleanOperation(gp, block(W_TASCHE_MITTE, 9.0, R_PLATTE + 1, -5.0, 5.0, -T_PLATTE - 1, -T_PLATTE + 2.5), D_)
for t in (-7.0, 7.0):
    tbm.booleanOperation(gp, block(W_TASCHE_MITTE, 28.5, 31.5, t - 0.8, t + 0.8, -T_PLATTE - 1, 1), D_)
# Skala: Strich alle 30°, 0,6 tief, 1 breit (0° lang)
for w in range(0, 360, 30):
    r0 = 44.0 if w == 0 else 46.0
    tbm.booleanOperation(gp, block(w, r0, 49.0, -0.5, 0.5, -0.6, 1.0), D_)

# ---------------------------------------------------------------- Dosen
dosen = {}
z_boden = H_KERN + SPALT + 0.1                        # Unterseite Boden (Hohlraum 0,5 .. 18,6)
z_l0 = H_KERN + SPALT + 0.6 - 0.1                     # Unterkante Lager (Innenring liegt auf der Spitze)
z_oben = z_l0 + B_608 + 1.0                           # Boden so dick wie das Lager + Rand: oben flach (Druck: Bett)
for name, rd in R_DOSEN.items():
    d = zyl(0, 0, SPALT, z_oben, rd + WAND)
    tbm.booleanOperation(d, zyl(0, 0, SPALT - 1, z_boden, rd), D_)
    # Sitz 608 Ø 22,2 von unten, oben Rand 1 mm (Innenring frei bis r 9,5)
    tbm.booleanOperation(d, zyl(0, 0, z_l0 - 1, z_l0 + B_608, D_608 / 2), D_)
    tbm.booleanOperation(d, zyl(0, 0, z_l0, z_l0 + B_608 + 2, 9.5), D_)
    # 3 Fenster im Boden (Band beobachten), Speichen 30° breit
    for w0 in (15.0, 135.0, 255.0):
        tbm.booleanOperation(d, sektor(D_608 / 2 + 4.5, rd - 3.0, w0, w0 + 90.0, z_boden - 1, z_oben + 1, 9), D_)
    # Bandaustritt bei 90°, vom Rand bis 1 mm unter den Boden offen
    tbm.booleanOperation(d, block(W_AUS, rd - 1.0, rd + WAND + 1.0, -B_AUS / 2, B_AUS / 2, SPALT - 1, z_boden - 1.0), D_)
    # Öse aussen neben dem Austritt (äusseres Bandende mit Kabelbinder an die Wand), Tunnel 4 x 1,8 senkrecht
    oe = block(W_AUS, rd - 3.0, rd + WAND + 4.0, B_AUS / 2 + 1.0, B_AUS / 2 + 8.0, SPALT, z_oben)
    tbm.booleanOperation(oe, zyl(0, 0, SPALT - 1, z_boden, rd), D_)              # bis in die Wand, Hohlraum frei
    tbm.booleanOperation(oe, block(W_AUS, rd + WAND + 0.6, rd + WAND + 2.4, B_AUS / 2 + 2.5, B_AUS / 2 + 6.5,
                                   SPALT - 1, z_oben + 1), D_)
    tbm.booleanOperation(d, oe, U)
    # Zeiger aussen bei 0°: Rippe 1,5 breit, 2,5 vor der Wand, auf ganzer Höhe
    tbm.booleanOperation(d, block(0.0, rd + WAND - 0.5, rd + WAND + 2.5, -0.75, 0.75, SPALT, z_oben), U)
    dosen[name] = d

# ---------------------------------------------------------------- ablegen und STL
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Testteil_Uhrfeder":
        root.occurrences.item(i).deleteMe()
occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
comp = occ.component
comp.name = "Testteil_Uhrfeder"
bf = comp.features.baseFeatures.add()
bf.startEdit()
teile = [("Grundplatte_Kern", gp)] + list(dosen.items())
for n, k in teile:
    comp.bRepBodies.add(k, bf)
bf.finishEdit()
for b, (n, k) in zip(comp.bRepBodies, teile):
    b.name = n
os.makedirs(ORDNER, exist_ok=True)
BERICHT = {}
for b in comp.bRepBodies:
    BERICHT[b.name] = b.lumps.count if hasattr(b, "lumps") else None
    opt = design.exportManager.createSTLExportOptions(b, os.path.join(ORDNER, b.name + ".stl"))
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    design.exportManager.execute(opt)
comp.bRepBodies.itemByName("Dose_J3").isLightBulbOn = False     # zur Ansicht ausblenden (gleicher Platz wie J2), erst nach dem Export
BERICHT
