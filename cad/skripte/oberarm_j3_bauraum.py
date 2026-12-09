"""Oberarm J3 - Bauraummodell (nur Platzhalter, keine Druckteile), Stand 09.12.2026.

Antrieb J3 «gefaltet wie J2» (72:1, gleiche Teile wie J2):
  Motor 17CS04A-170E (40 mm) quer zwischen den Platten, hinten im Oberarm (d < 0)
  -> GT2 20:72 (Riemen 326, 10 mm) auf ein Doppelrad, das lose auf der festen J3-Achse dreht
  -> 3M 16:80 (Riemen 318, 15 mm) vom Doppelrad zur Welle Z3 (608 in Lagerschiebern)
  -> 5M 18:72 (Riemen 410, 25 mm) von Welle Z3 zur Scheibe Z72 am Unterarm-Fuss.
Lage aus der 2D-Suche (scratchpad j3_suche2.py): Welle Z3 5° aus der Armachse (d +7), Motor bei (a 92, d -42),
Unterarm klappt nach vorn (d+) bis +135°, nach hinten bis ca. -115°.

Varianten (OA_VAR):
  "A"  Platten y ±35..43 wie die Säule J2 (Riemen GT2 45,5..55,5 und 3M 59,5..74,5 rechts aussen), Ellbogen ca. ±78.
  "B"  Platten y ±23..33 (Verlängerung der Seitenscheiben), Riemen 35,5..64,5, Ellbogen ca. ±68, Unterarm innen ±21.

Rahmen: Bauteil-Koordinaten bei J2 = 0° (Arm senkrecht): x = d (quer zum Arm, + = vorn), z = 200 + a (a entlang Arm).
Die Komponente dreht um J2 (W2), der Unterarm darin um J3 (W3). Vorzeichen wie kinematik.py (Ry, + = nach vorn).

Ausführen im Fusion-Python (MCP-Add-in):
    OA_VAR = "A"; W2 = 30.0; W3 = 90.0
    exec(open(pfad, encoding="utf-8").read())
"""
import math
import os

_ORDNER = r"C:\Claude\KI-Integrierter Roboter\cad\skripte"
VARIANTE = "gefaltet_mitte50"          # Säulen-Konstanten (Riemen, Radien) wie J2
_q = open(os.path.join(_ORDNER, "saeule_j2_bauraum.py"), encoding="utf-8").read()
exec(_q[:_q.index("NAME_SAEULE =")])
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType

try:
    OA_VAR
except NameError:
    OA_VAR = "A"
try:
    W2
except NameError:
    W2 = 30.0
try:
    W3
except NameError:
    W3 = 90.0

# ---------------------------------------------------------------- Parameter (mm)
J3A = L_OBERARM                                  # 200
if OA_VAR == "A":
    TP, YP = 8.0, 35.0                           # Platte 8 mm, Innenfläche y 35 (wie Säule)
else:
    TP, YP = 10.0, 23.0
YG = (YP + TP + 1.0 + BORD, YP + TP + 1.0 + BORD + 10.0)             # GT2 10 mm
Y3 = (YG[1] + BORD + 1.0 + BORD, YG[1] + BORD + 1.0 + BORD + 15.0)   # 3M 15 mm
Y5 = (-12.5, 12.5)                                                    # 5M 25 mm
YM = (YP - 40.0, YP)                             # Motor 40 mm, Flansch an der Innenseite der rechten Platte
YB = (YM[0] - 30.0, YM[0])                       # Bremse (Annahme Ø 40 x 30, nur Platz)
UA_YI = YP - 2.0                                 # Unterarm-Fuss halbe Breite (2 mm Luft zur Platte)
Y_SEITE = (14.5, UA_YI)                          # Seitenscheiben Unterarm
try:
    PHI3
except NameError:
    PHI3 = -10.0          # Welle Z3: Winkel aus der Armachse (von J3 aus), + = vorn. 2D-Suche 3: J3 plus = 125 - PHI3
try:
    W_MOTOR
except NameError:
    W_MOTOR = 211.0       # Richtung J3 -> Motor (Grad; 180 = zurück zu J2, > 180 = hinten d-)
Z3 = (J3A - C3 * math.cos(math.radians(PHI3)), C3 * math.sin(math.radians(PHI3)))     # (a, d)
L_GT2_J3 = 326.0                                 # wie J2
C1_J3 = achsabstand(L_GT2_J3, 2 * R2K, 2 * R2G)
MO3 = (J3A + C1_J3 * math.cos(math.radians(W_MOTOR)), C1_J3 * math.sin(math.radians(W_MOTOR)))
J3P = (J3A, 0.0)
R_SEITE = 62.5                                   # Seitenscheiben Unterarm (wie Oberarm-Fuss)
R_MITTE_FREI = 76.0                              # Unterarm-Fuss: Mitte |y| < 14,5 frei bis r 76 (wie J2)
UA_H = (40.0, 36.0)                              # Unterarm halbe Tiefe bei s 70 / s 170 (V4: r3 50 Nabe, 36 hinten)


def L(p):
    """(a, d) -> (x, z) im Oberarm-Bauteil."""
    return (p[1], H_SCHULTER + p[0])


def kreis_ad(p, r, n=48):
    return kreis(*L(p), r, n)


NAME_OA = "Oberarm_J3_Bauraum_" + OA_VAR
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name.startswith("Oberarm_J3_Bauraum"):
        root.occurrences.item(i).deleteMe()


def komp_dreh(eltern, name, winkel, zx, zz):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(winkel), V(0, 1, 0), P(zx, 0, zz))
    occ = eltern.occurrences.addNewComponent(m)
    occ.component.name = name
    return occ.component


OA = komp_dreh(root, NAME_OA, W2, 0.0, H_SCHULTER)
UA = komp_dreh(OA, "Unterarm_J3_Bauraum_" + OA_VAR, W3, *L(J3P))

# ---------------------------------------------------------------- Oberarm: Platten (nur Umriss-Platzhalter)
_pl = (kreis_ad(J3P, 30.0, 32) + kreis_ad(Z3, 26.0, 32)
       + [L((MO3[0] + sa * 25.0, MO3[1] + sd * 25.0)) for sa in (-1, 1) for sd in (-1, 1)]
       + [L((58.0, -6.0)), L((58.0, 30.0))])
ablegen(OA, "Platte_R", prisma_xz(_pl, YP, YP + TP), "Anthrazit")
ablegen(OA, "Platte_L", prisma_xz(_pl, -YP - TP, -YP), "Anthrazit")
# Fussbock: Verbindung Seitenscheiben J2 (|y| 14..33, r 62,5) -> Platten; nur im freien Sektor vorn
_fb = [L((52.0, -6.0)), L((52.0, 30.0)), L((80.0, -14.0)), L((80.0, 34.0))]
ablegen(OA, "Fussbock_R", prisma_xz(_fb, 14.5, YP + TP), "Anthrazit")
ablegen(OA, "Fussbock_L", prisma_xz(_fb, -YP - TP, -14.5), "Anthrazit")

# ---------------------------------------------------------------- J3-Achse, Doppelrad
ablegen(OA, "Achse_J3_8", zyl_y(*L(J3P), -YP - TP - 3.0, Y3[1] + 3.0, 4.0), "Stahl")
dr = zyl_y(*L(J3P), YG[0] - BORD, YG[1] + BORD, R2G + BORD)
tbm.booleanOperation(dr, zyl_y(*L(J3P), YG[1] + BORD - 0.01, Y3[1] + BORD, R3K + BORD), UNION)
ablegen(OA, "Doppelrad_GT2Z72_3MZ16", dr, "Grau")

# ---------------------------------------------------------------- Welle Z3 mit Z80 (3M) und Z18 (5M)
ablegen(OA, "Welle_Z3_8", zyl_y(*L(Z3), -YP - TP - 3.2, Y3[1] + 2.9, 4.0), "Stahl")
ablegen(OA, "Scheibe_3M_Z80", zyl_y(*L(Z3), Y3[0] - BORD, Y3[1], R3G + BORD), "Grau")
ablegen(OA, "Ritzel_5M_Z18", zyl_y(*L(Z3), Y5[0] - BORD - 1.0, Y5[1] + BORD + 1.0, R5K + 2.0), "Stahl")
for s in (-1, 1):   # Lagerschieber mit 608 (Fenster in der Platte), aussen Bock
    ablegen(OA, "Lagerschieber_" + ("R" if s > 0 else "L"),
            prisma_xz(kreis_ad(Z3, 18.0, 24), *(sorted((s * (YP - 1.0), s * (YP + TP))))), "Grau")

# ---------------------------------------------------------------- Motor, Ritzel, Bremse
_mo = [L((MO3[0] + sa * K_MOTOR / 2, MO3[1] + sd * K_MOTOR / 2)) for sa in (-1, 1) for sd in (-1, 1)]
ablegen(OA, "Motor_J3_40", prisma_xz(_mo, *YM), "Motor")
ablegen(OA, "Motorwelle_5", zyl_y(*L(MO3), YP, YG[1] + 1.5, 2.5), "Stahl")
ablegen(OA, "Ritzel_GT2_Z20", zyl_y(*L(MO3), YG[0] - BORD, YG[1] + BORD, R2K + 2.0), "Stahl")
ablegen(OA, "Bremse_Annahme_D40x30", zyl_y(*L(MO3), *YB, R_BREMSE), "Bremse")

# ---------------------------------------------------------------- Riemen
ablegen(OA, "Riemen_GT2_326_10", riemen(L(MO3), R2K, L(J3P), R2G, *YG, 1.5), "RiemenGT2")
ablegen(OA, "Riemen_3M_318_15", riemen(L(J3P), R3K, L(Z3), R3G, *Y3, 2.4), "Riemen3M")
ablegen(OA, "Riemen_5M_410_25", riemen(L(Z3), R5K, L(J3P), R5G, *Y5, 3.5), "Riemen5M")

# ---------------------------------------------------------------- Unterarm-Fuss (dreht um J3)
ablegen(UA, "Scheibe_5M_Z72_Unterarm", zyl_y(*L(J3P), Y5[0] - BORD, Y5[1] + BORD, R5G + BORD), "Rot")
_n24 = [L((J3P[0] + R_SEITE * math.cos(2 * math.pi * (i + 0.5) / 24), R_SEITE * math.sin(2 * math.pi * (i + 0.5) / 24)))
        for i in range(24)]
ablegen(UA, "Seitenscheibe_R", prisma_xz(_n24, *Y_SEITE), "Anthrazit")
ablegen(UA, "Seitenscheibe_L", prisma_xz(_n24, -Y_SEITE[1], -Y_SEITE[0]), "Anthrazit")
_ua = kreis_ad((J3A + 70.0, 0.0), UA_H[0], 32) + kreis_ad((J3A + 170.0, 0.0), UA_H[1], 32)
for s in (-1, 1):
    k = prisma_xz(_ua, *(sorted((s * 14.5, s * UA_YI))))
    ablegen(UA, "Unterarm_Wange_" + ("R" if s > 0 else "L"), k, "Weiss")
k = prisma_xz(_ua, -14.5, 14.5)
tbm.booleanOperation(k, zyl_y(*L(J3P), -16.0, 16.0, R_MITTE_FREI), DIFF)
ablegen(UA, "Unterarm_Mitte", k, "Weiss")

einfuegen()
"Oberarm J3 Bauraum %s: Z3 (a %.1f, d %.1f), Motor (a %.1f, d %.1f), C1 %.1f, Breite rechts %.1f" % (
    OA_VAR, Z3[0], Z3[1], MO3[0], MO3[1], C1_J3, Y3[1] + BORD)
