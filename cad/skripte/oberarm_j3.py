"""Oberarm J3 - tragendes Gerüst (Stand 09.12.2026), Lage aus oberarm_j3_bauraum.py (Entscheide 09.12.2026).

Antrieb J3 wie J2, 72:1, mit denselben Teilen (Kopien der Körper aus der Komponente Saeule_J2):
  Motor 17CS04A-170E hinten im Oberarm -> GT2 20:72 (326) auf das Doppelrad lose auf der festen J3-Achse
  -> 3M 16:80 (318) auf die Welle Z3 (Lagerschieber wie Säule, Schieberichtung genau von J3 weg)
  -> 5M 18:72 (410 x 25) auf die Scheibe Z72 am Unterarm-Fuss.

Gerüst (09.12.2026):
  Oberarm-Fuss an J2: Scheibe 5M Z72 und linke Gelenkscheibe als EIN Druckteil mit Kabeldose (Uhrfeder), rechte
  Gelenkscheibe angeschraubt (6 x M3). Armlager 2 x 608 (rechts aussen in der Scheibe, links in der Nabe der Z72),
  Innenrohr zwischen den Innenringen, Distanzring rechts, Kabelkern links (J2: Kassette von aussen durch die
  Säulenplatte L, 10.12.): Stapel Kern - Lager - Rohr - Lager - Ring - Platte R auf der festen Achse, ohne Vorspannung
  (Achse mit Klemmscheiben gegen Wandern, Spiel mit Passscheiben auf der Kernspitze; kein Zuganker).
  Kabel J2 und J3: flaches Band in einer Uhrfeder in der linken Gelenkscheibe, Kern fest, Dose dreht mit.
  Platten (8 mm, R PETG, L PLA, y +-35..43) innen flach auf den Polstern der Gelenkscheiben (rechts 4, links 3 x M3, r 53,5, Passlöcher Ø 3,2).
  Querjoch zwischen den Platten, J3 wie J2 (Achse 8 x 133, Nabe L mit Gewindestift, Anlaufbund rechts).

Rahmen wie oberarm_j3_bauraum.py: Bauteil-Koordinaten bei J2 = 0: x = d (+ vorn), z = 200 + a, y quer (+ rechts).
Ausführen im Fusion-Python nach basis_j1.py, arm_gestaltung_v4.py, saeule_j2.py (Komponente Saeule_J2 nötig):
    W2 = 0.0; W3 = 0.0; exec(open(pfad, encoding="utf-8").read())
"""
import math
import os

_ORDNER = r"C:\Claude\KI-Integrierter Roboter\cad\skripte"
VARIANTE = "gefaltet_mitte50"
_q = open(os.path.join(_ORDNER, "saeule_j2_bauraum.py"), encoding="utf-8").read()
exec(_q[:_q.index("NAME_SAEULE =")])
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
for _n, _v in (("W2", 0.0), ("W3", 0.0)):
    if _n not in globals():
        globals()[_n] = _v

# ---------------------------------------------------------------- Lage (mm), Entscheid 09.12.2026
J3A = L_OBERARM                                   # 200
YP, TP = Y_PLATTE, T_PLATTE                       # 35, 8 (wie Säule)
PHI3, W_MOTOR = -10.0, 211.0
Z3 = (J3A - C3 * math.cos(math.radians(PHI3)), C3 * math.sin(math.radians(PHI3)))     # (a, d)
C1_J3 = achsabstand(326.0, 2 * R2K, 2 * R2G)
MO3 = (J3A + C1_J3 * math.cos(math.radians(W_MOTOR)), C1_J3 * math.sin(math.radians(W_MOTOR)))


def L(p):
    """(a, d) -> (x, z) im Oberarm-Bauteil."""
    return (p[1], H_SCHULTER + p[0])


J2C, J3C, Z3C, MOC = L((0.0, 0.0)), L((J3A, 0.0)), L(Z3), L(MO3)
Y_DR = (Y_GT2[0] - BORD - 0.2, Y_3M[1])          # Doppelrad 43,8..74,5 wie Säule
R_FUSS = 62.5                                     # Gelenkscheiben (24-Eck, Ecken r 62,5, wie Schulter V6)
# Bogennut J2 im Armrahmen (Stift fest bei 210° in den Säulenplatten): Anschläge J2 -52 / +92 = Software -50..+90
# mit 2° Reserve (Entscheid 06.12.: -50..+90; schulter_v6 hatte noch -47 hinten).
J2_ANSCHLAG = (-52.0, 92.0)
PARK_W = (210.0 + J2_ANSCHLAG[0], 210.0 + J2_ANSCHLAG[1])
PARK_R, PARK_T = 46.0, 6.5

# Stapel auf der J2-Achse (y): Platte L -35 | Kern -35..-14 | 608 -14..-7 | Rohr -7..26 | 608 26..33 | Ring 33..35 | Platte R 35
Y_LAGER_L, Y_LAGER_R = (-14.0, -7.0), (26.0, 33.0)
D_608 = 22.2                                      # liegend gedruckt (Toleranztest 18.10.)
R_ROHR = (4.25, 5.8)                              # Innenrohr / Distanzring 8,5 / 11,6 (nur Innenring; STL: rohre_ringe_stl.py)
R_BOHR = 6.4                                      # freie Bohrung um das Rohr
Y_ZAHN = (-14.0, 14.0)                            # Z72 J2: Zahnbreite 28 (Riemen 25, ohne Bord wie Säule)
Y_SCHEIBE = (14.0, 33.0)                          # Gelenkscheiben |y|, Fase aussen 31..33
# Kabeldose (Uhrfeder) in der linken Gelenkscheibe: Kern fest r 16, Dose r 37, Band 16 hoch (y -17..-33)
R_KERN, R_DOSE, Y_DOSE = 16.0, 37.0, (-16.5, -33.1)
R_POLSTER = (48.0, 59.5)                          # Polster |y| 33..35 für die Platten
R_SCHR_FUSS = 53.5                                # Gutachten R1 K2: Schraubenkreis 55 -> 53,5 (Einsatz ringsum >= 3,5 mm)
R_LOCH_FUSS = 1.6                                 # Gutachten R1 W4: Passloch Ø 3,2 in den Platten (Schraube trägt mit, nicht nur Reibung)
# Hinten (Armrahmen > ca. 95°) liegt bei J2 = -52° die Wange der Säule (Kante oben hinten): dort keine Platte.
W_POLSTER = (40.0, 104.0)
W_SCHRAUBEN_FUSS = (45.0, 62.0, 78.0, 98.0)       # rechts (Gelenkscheibe R)
W_SCHRAUBEN_FUSS_L = (46.0, 61.0, 76.0)           # links nur 3: daneben der Bandaustritt bei 90°
W_BAND_AUS = 90.0                                 # Bandaustritt aus der Dose (zum Arm hin)
D_HAUT = 1.25                                     # dünnste Wand am Ende des Austritts-Schlitzes
B_BAND_AUS = 12.0                                 # Breite Austritt: Bündel aus 37 Litzen ca. Ø 9,5 (kabelkonzept.md)

# Kabelband (kabelkonzept.md): Litzen 0,25 mm² (Ø 1,2) nebeneinander, 13 je Lage, 3 Lagen = 16 x 3,6 mm.
# J2: 37 Adern (Motoren J3..J6, Endschalter J3..J6, Bremse J3, Greifer, Wechsler, USB 4), J3: 29 Adern.
# Hub der Uhrfeder (Gutachten Säule R1 K1): (2 r_m - r_K - r_D) / t, r_m = sqrt((r_K² + r_D²) / 2); in der Praxis
# ca. 77 % davon (Band braucht Luft). An den Enden geht das Band in ein loses Bündel über (Tasche im Kern, Austritt).
T_BAND = 3.6
R_DOSE_J3, PARK_R_J3 = 40.0, 48.0                 # J3 braucht 245°: grössere Dose; Nut r 43..53, aussen die Nockenbahn
J3_ANSCHLAG = (-106.0, 136.0)                     # Software -105..+135 (22.12.2026, vorher -110: Unterarm-Schale oben zu), frei bis -108 / +138
W_STIFT_J3 = 248.0                                # Anschlagstift J3 hinten unter J3 (vorn der Endschalter, 270° Kabel)
LOCH_MOTORKABEL = (-14.0, 272.0)                  # Durchgang Motorkabel J3 in der Platte L (Arm bei J2 = 0, x / z), unter dem Querjoch
exec(open(os.path.join(_ORDNER, "kw11_kern_j2.py"), encoding="utf-8").read())   # Kern, Schlitz, Endschalter (gemeinsam mit saeule_j2.py)


def hub_grad(rk, rd, t=T_BAND, praxis=0.77):
    rm = math.sqrt((rk * rk + rd * rd) / 2.0)
    return 360.0 * (2 * rm - rk - rd) / t * praxis


def kw11(comp, c, w, name):
    k = _block(c, w, R_ROLLE - KW11["t"] / 2, R_ROLLE + KW11["t"] / 2, -KW11["rolle_ende"],
               KW11["l"] - KW11["rolle_ende"], Y_KANTE, Y_KANTE - KW11["h"])
    ablegen(comp, name + "_KW11", k, "Motor")
    rolle = _radial(c, w, R_ROLLE - KW11["rolle_b"] / 2, R_ROLLE + KW11["rolle_b"] / 2, 0.0,
                    Y_ROLLE - KW11["rolle_r"], KW11["rolle_r"])
    ablegen(comp, name + "_Rolle", rolle, "Stahl")
    # Prüfkörper: Bereich, in dem die Nocke den Schalter über den Klickpunkt drückt (nur für die Prüfung)
    ablegen(comp, "Pruef_Klickzone_" + name.split("_")[-1],
            _block(c, w, R_ROLLE - 1.5, R_ROLLE + 1.5, -0.5, 0.5, Y_ROLLE - KW11["vorlauf"], -YP + 0.2), "Rot")


def nocke(k, c, w_s, tief, hoch):
    """Nockenbahn in der linken Aussenfläche von k: Mulde für Gelenkwinkel tief..0, hoch für 0..hoch (Grad)."""
    # 19.12. Druckprüfung: Mulde bis über den Aussenrand, sonst bleibt ein 1 mm dünner Rand (r 61..62) stehen
    tbm.booleanOperation(k, sektor(c, R_NOCKE[0], R_FUSS + 1.5, w_s + tief, w_s + hoch, -Y_SCHEIBE[1] - 3.0, Y_TIEF,
                                   max(4, int((hoch - tief) / 6.0))), DIFF)
    tbm.booleanOperation(k, sektor(c, *R_NOCKE, w_s + W_RAMPE / 2, w_s + hoch, Y_HOCH, Y_TIEF + 0.01,
                                   max(4, int(hoch / 6.0))), UNION)
    pts = []
    for r in (R_NOCKE[0] - 0.3, R_NOCKE[1] + 0.3):
        for wr, ys in ((w_s - W_RAMPE / 2, (Y_TIEF + 0.01,)), (w_s + W_RAMPE / 2, (Y_TIEF + 0.01, Y_HOCH))):
            x, z = armpunkt(c, r, wr)
            pts += [(x, yy, z) for yy in ys]
    rampe = konvex(OA, pts)
    tbm.booleanOperation(rampe, zyl_y(*c, Y_TIEF + 1.0, Y_HOCH - 1.0, R_NOCKE[1]), INTER)
    tbm.booleanOperation(rampe, zyl_y(*c, Y_TIEF + 2.0, Y_HOCH - 2.0, R_NOCKE[0]), DIFF)
    tbm.booleanOperation(k, rampe, UNION)


def vieleck24(c, r, y0, y1):
    return prisma_xz([armpunkt(c, r, 7.5 + 15.0 * i) for i in range(24)], y0, y1)


def prisma_xy(pts, z0, z1):
    k = prisma_xz([(x, -y) for x, y in pts], z0, z1)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(90), V(1, 0, 0), P(0, 0, 0))
    tbm.transform(k, m)
    return k


def tropfen_z(x, y, z0, z1, r, oben):
    pts = [(x + r * math.cos(2 * math.pi * i / 24), y + r * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    pts.append((x, y + oben * r * math.sqrt(2)))
    return prisma_xy(pts, z0, z1)


def langloch_y(c, u, r, y0, y1, hub, versatz=0.0):
    a = (c[0] + u[0] * (versatz - hub), c[1] + u[1] * (versatz - hub))
    b = (c[0] + u[0] * (versatz + hub), c[1] + u[1] * (versatz + hub))
    return prisma_xz(kreis(*a, r, 32) + kreis(*b, r, 32), y0, y1)


def dreh_versch(winkel, um, nach):
    """Drehung um y (Grad) um um = (x, z), danach Verschiebung um -> nach."""
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(winkel), V(0, 1, 0), P(um[0], 0, um[1]))
    t = adsk.core.Matrix3D.create()
    t.translation = V((nach[0] - um[0]) * MM, 0, (nach[1] - um[1]) * MM)
    m.transformBy(t)
    return m


def punkt2(m, p):
    q = P(p[0], 0, p[1])
    q.transformBy(m)
    return (q.x / MM, q.z / MM)


def polar(v):
    return math.degrees(math.atan2(v[1], v[0]))


def einheit(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / l, (b[1] - a[1]) / l)


# ---------------------------------------------------------------- Säule J2 als Vorlage (gleiche Teile)
_s = [o for o in root.occurrences if o.component.name == "Saeule_J2"]
if not _s:
    raise RuntimeError("Komponente Saeule_J2 fehlt: zuerst saeule_j2.py ausführen")
SAEULE = _s[0].component


KOPIEN = []                                       # Namen der Kopien (Fusion vergibt nach dem Einfügen "BodyNN")


def kopie(name, m=None):
    b = SAEULE.bRepBodies.itemByName(name)
    if b is None:
        raise RuntimeError("Saeule_J2: Körper %s fehlt" % name)
    k = tbm.copy(b)
    if m is not None:
        tbm.transform(k, m)
    return k


def ablegen_kopie(comp, name, k, f):
    KOPIEN.append(name)
    ablegen(comp, name, k, f)


# Welle Z3: Säulen-Welle Z mit Schieber senkrecht (z) -> hier Schieberichtung genau von J3 weg.
U_Z3 = einheit(J3C, Z3C)                          # Spannrichtung (von J3 weg)
T_Z = dreh_versch(-90.0 - polar(U_Z3), ZW, Z3C)   # Säule: Spannen nach -z (Polarwinkel -90°)
T_J = dreh_versch(0.0, J2, J3C)                   # J2 -> J3, reine Verschiebung
U_MO_S = einheit(MO, J2)
U_MO3 = einheit(MOC, J3C)
T_M = dreh_versch(polar(U_MO_S) - polar(U_MO3), MO, MOC)
N_MO3 = (-U_MO3[1], U_MO3[0])
_pz = punkt2(T_Z, (ZW[0], ZW[1] - 10.0))
assert abs(_pz[0] - (Z3C[0] + 10 * U_Z3[0])) < 0.01 and abs(_pz[1] - (Z3C[1] + 10 * U_Z3[1])) < 0.01, "T_Z falsch"

# Schieber-Masse wie saeule_j2.py (Säulenrahmen um ZW)
SB_B, SB_K = 14.6, 18.0
SB_Z = (ZW[1] - 19.3, ZW[1] + 14.6)
SB_HOCH, SB_TIEF = 2.0, 3.2
LA = (ZW[1] - 19.3, ZW[1] - 9.5)
BOCK = (LA[0] - 3.9 - 10.0, LA[0] - 3.9)
y_i, y_c, y_a = YP, YP + 2.1, YP + TP

# ---------------------------------------------------------------- Komponenten
NAME_OA = "Oberarm_J3"
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name in (NAME_OA, "Kabelkern_J2_fest"):
        root.occurrences.item(i).deleteMe()


def komp_dreh(eltern, name, winkel, zx, zz):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(winkel), V(0, 1, 0), P(zx, 0, zz))
    occ = eltern.occurrences.addNewComponent(m)
    occ.component.name = name
    return occ.component


OA = komp_dreh(root, NAME_OA, W2, *J2C)
UA = komp_dreh(OA, "Unterarm_J3_Fuss_Platzhalter", W3, *J3C)
KJ2 = komponente(root, "Kabelkern_J2_fest")


def konvex(comp, pts):
    k = netz(comp, "_tmp", pts)
    _wartend[comp.entityToken][1].pop()
    return k


def schieber_form(sgn, sp, b, kk, z0, z1, y_aus):
    pts = []
    for yy, hw in ((y_i - 1 if sp else y_i, b), (y_c, b), (y_aus, kk)):
        for xx in (ZW[0] - b, ZW[0] + hw):
            for zz in (z0, z1):
                pts.append((xx, sgn * yy, zz))
    return konvex(OA, pts)


# ---------------------------------------------------------------- 1. Fuss J2: Z72 mit Kabeldose, Gelenkscheibe R
def zahnkranz_5m(c, y0, y1, zz):
    """Gedruckte 5M-Scheibe mit U-Lücke wie die gemessene Z90 des J2-Prüfstands (u2 1,143, r 1,60, h 2,16)."""
    ro = zz * 5.0 / math.pi / 2 - 1.143 / 2
    r, h = 1.60, 2.16
    rc = ro - h + r
    k = zyl_y(*c, y0, y1, ro)
    for i in range(zz):
        a = 2 * math.pi * i / zz
        ca, sa = math.cos(a), math.sin(a)
        lu = zyl_y(c[0] + rc * ca, c[1] + rc * sa, y0 - 1, y1 + 1, r)
        q = [(c[0] + rr * ca - t * sa, c[1] + rr * sa + t * ca) for rr in (rc, ro + 1.0) for t in (-r, r)]
        tbm.booleanOperation(lu, prisma_xz(q, y0 - 1, y1 + 1), UNION)
        tbm.booleanOperation(k, lu, DIFF)
    return k, ro


def bogennut(c, s, w0, w1, r=PARK_R):
    """Bogennut für den Anschlag in der Aussenfläche (s = +1 rechts / -1 links), Stift r um c."""
    ya, yb = sorted((s * Y_SCHEIBE[1], s * (Y_SCHEIBE[1] - PARK_T)))
    k = sektor(c, r - 5.0, r + 5.0, w0, w1, ya - (1 if s < 0 else 0), yb + (1 if s > 0 else 0),
               max(14, int(abs(w1 - w0) / 8.0)))
    for w in (w0, w1):
        tbm.booleanOperation(k, zyl_y(*armpunkt(c, r, w), ya - 1, yb + 1, 5.0), UNION)
    return k


def scheibe_aussen(c, s):
    """24-Eck r 62,5 von |y| 14 bis 31, Fase bis 33 (3 mm eingezogen), wie Schulter V6."""
    um = [armpunkt(c, R_FUSS, 7.5 + 15.0 * i) for i in range(24)]
    pts = [(x, s * Y_SCHEIBE[0], z) for x, z in um] + [(x, s * 31.0, z) for x, z in um]
    pts += [(x, s * Y_SCHEIBE[1], z) for x, z in einziehen2(um, 3.0)]
    return konvex(OA, pts)


def polster(c, s, mit_kerbe):
    ya, yb = sorted((s * Y_SCHEIBE[1] - s * 0.01, s * YP))
    k = sektor(c, R_POLSTER[0], R_POLSTER[1], W_POLSTER[0], W_POLSTER[1], ya, yb, 8)
    for w in (W_SCHRAUBEN_FUSS if s > 0 else W_SCHRAUBEN_FUSS_L):   # Einsätze M3 (Ø 4, 6,5 tief), Plattenschrauben
        tbm.booleanOperation(k, zyl_y(*armpunkt(c, R_SCHR_FUSS, w), s * (YP + 1.0), s * (YP - 6.5), 2.0), DIFF)
    return k


def fuss(c, mit_bogennut=True, park=PARK_W, r_dose=R_DOSE, park_r=PARK_R, mit_polster=True, nocke_=None):
    """Z72 mit Kabeldose (links) und Gelenkscheibe R; c = Gelenkmitte. Gibt (z72dose, scheibe_r) zurück.
    Polster = Auflage der Platten (nur am Oberarm-Fuss; der Unterarm legt seine eigenen fest).
    nocke_ = (Winkel Rolle im Rahmen des Teils bei Gelenk 0, tief, hoch) für den Endschalter."""
    z72, ro = zahnkranz_5m(c, *Y_ZAHN, 72)
    # Kabeldose: 24-Eck links mit Kegel 60° vom Zahnkranz (Druck: Fläche y +14 auf dem Bett)
    dose = scheibe_aussen(c, -1)
    tbm.booleanOperation(dose, quader(c[0] - 80, c[0] + 80, -14.0 - 9.15, 0.0, c[1] - 80, c[1] + 80), DIFF)
    kegel = tbm.createCylinderOrCone(P(c[0], -14.0 + 0.01, c[1]), ro * MM, P(c[0], -14.0 - 9.15 - 0.01, c[1]), 62.0 * MM)
    tbm.booleanOperation(dose, kegel, UNION)
    tbm.booleanOperation(z72, dose, UNION)
    if mit_polster:
        tbm.booleanOperation(z72, polster(c, -1, True), UNION)
    # innen: Kernraum, Dose, Lager L, Rohrbohrung
    tbm.booleanOperation(z72, zyl_y(*c, -14.0, -40.0, R_KERN + 0.5), DIFF)
    ring = zyl_y(*c, Y_DOSE[0], Y_DOSE[1] - 5.0, r_dose)
    tbm.booleanOperation(z72, ring, DIFF)
    tbm.booleanOperation(z72, zyl_y(*c, Y_LAGER_L[0] - 1.0, Y_LAGER_L[1], D_608 / 2), DIFF)
    tbm.booleanOperation(z72, zyl_y(*c, Y_LAGER_L[1] - 0.01, Y_ZAHN[1] + 1.0, R_BOHR), DIFF)
    # Bandaustritt: Tasche B_BAND_AUS breit von der Dose bis r 61, zur Platte hin offen; Kerbe im Polster
    bx = [armpunkt(c, rr, W_BAND_AUS) for rr in (r_dose - 1.0, 59.6)]   # 19.12.: 61 -> 59,6, aussen bleiben 2,4 mm Wand (vorher 1 mm)
    nrm = (-math.sin(math.radians(W_BAND_AUS)), math.cos(math.radians(W_BAND_AUS)))
    q = [(p[0] + t * nrm[0], p[1] + t * nrm[1]) for p in bx for t in (-B_BAND_AUS / 2, B_BAND_AUS / 2)]
    # Gutachten R1 W1: innen (bis r 48) nur bis y -33,5 offen, erst ab r 48 (Kerbe der Platte) bis zur Platte
    bx2 = [armpunkt(c, rr, W_BAND_AUS) for rr in (47.0, 59.6)]   # 19.12.: ab 47 statt 48 (bündig zum Polster blieb eine Haut)
    q2 = [(p[0] + t * nrm[0], p[1] + t * nrm[1]) for p in bx2 for t in (-B_BAND_AUS / 2, B_BAND_AUS / 2)]
    lippe = zyl_y(*c, -Y_SCHEIBE[1] + 0.01, -YP + 0.5, r_dose + 2.0)          # Lippe r_dose..+2 bis y -34,5
    tbm.booleanOperation(lippe, zyl_y(*c, -Y_SCHEIBE[1] + 1.0, -YP - 1.0, r_dose), DIFF)
    tbm.booleanOperation(z72, lippe, UNION)
    tbm.booleanOperation(z72, prisma_xz(q, -YP - 1.0, -17.0), DIFF)   # 19.12.: durch die Lippe, sonst 1-mm-Steg über der Öffnung
    tbm.booleanOperation(z72, prisma_xz(q2, -YP - 1.0, -17.0), DIFF)
    # 20.12.: Schlitzende r 59,6 schneidet die 30°-Schräge der Dose -> Wand darüber begann mit Dicke 0 (Haut als
    # 12-mm-Brücke). Fenster so weit öffnen, bis die Wand dort D_HAUT dick ist.
    y_haut = -14.0 - (59.6 + D_HAUT - ro) / (62.0 - ro) * 9.15
    q3 = [(p[0] + t * nrm[0], p[1] + t * nrm[1]) for p in (armpunkt(c, rr, W_BAND_AUS) for rr in (59.0, 66.0))
          for t in (-B_BAND_AUS / 2, B_BAND_AUS / 2)]
    tbm.booleanOperation(z72, prisma_xz(q3, y_haut, -17.0), DIFF)
    # Einsätze M3 für die Gelenkscheibe R (6 x r 25, von der Fläche y +14, 6 tief)
    for i in range(6):
        tbm.booleanOperation(z72, zyl_y(*armpunkt(c, 25.0, 30.0 + 60.0 * i), Y_ZAHN[1] + 1.0, Y_ZAHN[1] - 6.0, 2.0), DIFF)
    if mit_bogennut:
        tbm.booleanOperation(z72, bogennut(c, -1, *park, r=park_r), DIFF)
    if nocke_:
        nocke(z72, c, *nocke_)

    sr = scheibe_aussen(c, 1)
    if mit_polster:
        tbm.booleanOperation(sr, polster(c, 1, False), UNION)
    tbm.booleanOperation(sr, zyl_y(*c, Y_LAGER_R[0], Y_SCHEIBE[1] + 3.0, D_608 / 2), DIFF)
    tbm.booleanOperation(sr, zyl_y(*c, Y_SCHEIBE[0] - 1.0, Y_LAGER_R[0] + 0.01, R_BOHR), DIFF)
    for i in range(6):          # M3 x 20 mit Senkung Ø 6,5 x 3,5 von aussen
        p = armpunkt(c, 25.0, 30.0 + 60.0 * i)
        tbm.booleanOperation(sr, zyl_y(*p, Y_SCHEIBE[0] - 1.0, Y_SCHEIBE[1] + 3.0, 1.7), DIFF)
        tbm.booleanOperation(sr, zyl_y(*p, Y_SCHEIBE[1] - 3.5, Y_SCHEIBE[1] + 3.0, 3.25), DIFF)
    if mit_bogennut:
        tbm.booleanOperation(sr, bogennut(c, 1, *park, r=park_r), DIFF)
    return z72, sr


z72, scheibe_r = fuss(J2C, nocke_=(W_SCHALTER_J2, J2_ANSCHLAG[0] - 3.0, J2_ANSCHLAG[1] + 3.0))
ablegen(OA, "Z72_J2_mit_Kabeldose", z72, "Anthrazit")
ablegen(OA, "Gelenkscheibe_J2_R", scheibe_r, "Anthrazit")


def stapel(comp, c, suffix):
    for nm, yy in (("Lager_608_L", Y_LAGER_L), ("Lager_608_R", Y_LAGER_R)):
        l = zyl_y(*c, *yy, 11.0)
        tbm.booleanOperation(l, zyl_y(*c, yy[0] - 1, yy[1] + 1, 4.0), DIFF)
        ablegen(comp, nm + suffix, l, "Stahl")


def rohr_ring(comp, c, suffix):
    # Gutachten R2 N1 (10.12.): Distanzring J2 1,8 dick, vor dem Absenken mit Fett an den Innenring des Lagers R
    # geklebt (0,2 Luft zur Säulenplatte R beim Absenken, blind einlegen entfällt); Spiel mit Passscheiben 8 x 12 x 0,1
    # bzw. 0,2 auf der Spitze der Kern-Kassette (von aussen)
    d_ring = 0.2 if suffix == "_J2" else 0.0
    for nm, yy in (("Innenrohr", (Y_LAGER_L[1], Y_LAGER_R[0])), ("Distanzring", (Y_LAGER_R[1], YP - d_ring))):
        k = zyl_y(*c, yy[0] + 0.02, yy[1] - 0.02, R_ROHR[1])
        tbm.booleanOperation(k, zyl_y(*c, yy[0] - 1, yy[1] + 1, R_ROHR[0]), DIFF)
        ablegen(comp, nm + suffix, k, "Grau")


def kabelkern(c, w):
    """Kern der Uhrfeder: Spitze r 6 drückt nur auf den Innenring des Lagers L. Tasche (r 9..16, aussen offen): dort
    endet das Band, die Litzen gehen als Bündel nach aussen. J3: an die Platte L geschraubt (vor dem Aufsetzen der
    Platte). J2 (Kassette): von aussen durch die Säulenplatte L gesteckt, Flansch aussen, Tasche durchgehend."""
    k = zyl_y(*c, Y_LAGER_L[0] - 0.6, -YP + 0.01, R_KERN)
    tbm.booleanOperation(k, zyl_y(*c, Y_LAGER_L[0] - 0.01, Y_LAGER_L[0] - 0.6, 6.0), UNION)
    if w.get("kassette"):
        ka = KASSETTE
        ya = -(YP + TP) - ka["t_flansch"]
        tbm.booleanOperation(k, zyl_y(*c, -YP + 0.02, -(YP + TP), R_KERN), UNION)              # Zapfen im Loch der Platte
        fl = zyl_y(*c, -(YP + TP) + 0.01, ya, ka["r_flansch"])
        tbm.booleanOperation(fl, sektor(c, 10.0, ka["r_flansch"] + 1.0, ka["frei"][0], ka["frei"][1], ya - 1, -(YP + TP) + 1, 8), DIFF)
        tbm.booleanOperation(fl, quader(c[0] + ka["x_vorn"], c[0] + 60, ya - 1, -(YP + TP) + 1, c[1] - 60, c[1] + 60), DIFF)
        tbm.booleanOperation(k, fl, UNION)
        tbm.booleanOperation(k, zyl_y(*c, -(YP + TP) - 0.01, ya, R_KERN), UNION)              # Kern auch beim Bündel bis aussen
        for ws in w["schrauben"]:      # M3 x 12 von aussen, Kopf liegt auf dem Flansch
            tbm.booleanOperation(k, zyl_y(*armpunkt(c, ka["r_schr"], ws), -(YP + TP) + 1, ya - 1, 1.7), DIFF)
        tbm.booleanOperation(k, zyl_y(*c, Y_LAGER_L[0] + 1, ya - 1, 4.2), DIFF)        # 23.12.: 8,4 statt 8,2 (druckt zu eng)
        # D-Bohrung: Fläche bei w_flach im Abstand 3,6 (Achse 0,5 tief abgefeilt), im Zapfen und Flansch (y -35..-49)
        tbm.booleanOperation(k, _block(c, ka["w_flach"], ka["flach"] + 0.1, 4.6, -4.6, 4.6, -YP, ya), UNION)     # Fläche 3,7
        tbm.booleanOperation(k, kegel_y(*c, ya - 0.01, 4.71, ya + 0.5, 4.2), DIFF)           # Fase 0,5 an der Druckbett-Seite
        tasche_y = (ya - 1.0, Y_DOSE[0])
    else:
        tbm.booleanOperation(k, zyl_y(*c, Y_LAGER_L[0] + 1, -YP - 1, 4.25), DIFF)      # 23.12.: 8,5 wie die Innenrohre
        tbm.booleanOperation(k, kegel_y(*c, -YP - 0.01, 4.77, -YP + 0.51, 4.25), DIFF)        # Fase 0,5 an der Druckbett-Seite
        for ws in w["schrauben"]:   # 2 x M3 x 20 von der Spitze in Einsätze der Platte L, Senkung Ø 6,5 x 6
            p = armpunkt(c, 10.0, ws)
            tbm.booleanOperation(k, zyl_y(*p, Y_LAGER_L[0], -YP - 1, 1.7), DIFF)
            tbm.booleanOperation(k, zyl_y(*p, Y_LAGER_L[0] + 1, Y_LAGER_L[0] - 6.6, 3.25), DIFF)
        tasche_y = (-YP - 1.0, Y_DOSE[0])
    tbm.booleanOperation(k, sektor(c, R_TASCHE[0], R_TASCHE[1] + 1.0, w["tasche"] - W_TASCHE, w["tasche"] + W_TASCHE,
                                   *tasche_y, 6), DIFF)
    return k


stapel(OA, J2C, "_J2")
rohr_ring(OA, J2C, "_J2")
ablegen(KJ2, "Kabelkern_J2", kabelkern(J2C, W_KERN_J2), "Grau")
_ya = -(YP + TP) - KASSETTE["t_flansch"]       # Klemmscheibe 8 aussen auf dem Flansch hält die Achse J2 gegen Wandern
_ks = zyl_y(*J2C, _ya - 0.1, _ya - 1.1, 8.0)
tbm.booleanOperation(_ks, zyl_y(*J2C, _ya, _ya - 2, 4.0), DIFF)
ablegen(KJ2, "Klemmscheibe_J2_L", _ks, "Stahl")
for _ws in W_KERN_J2["schrauben"]:
    _p = armpunkt(J2C, KASSETTE["r_schr"], _ws)
    _sk = zyl_y(*_p, _ya, -(YP + TP) + 6.0, 1.5)
    tbm.booleanOperation(_sk, zyl_y(*_p, _ya - 0.01, _ya - 3.0, 2.75), UNION)
    ablegen(KJ2, "Schraube_M3x12_Kern_J2_%d" % int(_ws), _sk, "Stahl")
kw11(KJ2, J2C, W_SCHALTER_J2, "Endschalter_J2")         # fest an der Säulenplatte L (Fenster und Wand in saeule_j2.py)
# 10.12.: Bündel J2 vom oberen Ende des Wangenkanals (x -46,5, y -66, z 178) zum Schlitz: flach (10 x 4,8) aussen auf
# der Platte L von r 15 bis r 30, durch den Schlitz (r 12..16) bis an den Kern, dazwischen rund Ø 10 (Prüfkörper)
_kb = _block(J2C, W_KERN_J2["tasche"], 12.0, 15.8, -4.0, 4.0, -YP - 0.5, -(YP + TP) - 0.2)            # im Schlitz
tbm.booleanOperation(_kb, _block(J2C, W_KERN_J2["tasche"], 12.0, 30.0, -5.0, 5.0, -(YP + TP) - 0.2, -(YP + TP) - 4.8), UNION)
_q2 = armpunkt(J2C, 27.0, W_KERN_J2["tasche"])
tbm.booleanOperation(_kb, tbm.createCylinderOrCone(P(_q2[0], -(YP + TP) - 4.0, _q2[1]), 5.0 * MM, P(-46.5, -66.0, 184.0), 5.0 * MM), UNION)
tbm.booleanOperation(_kb, tbm.createSphere(P(-46.5, -66.0, 184.0), 5.0 * MM), UNION)
tbm.booleanOperation(_kb, tbm.createCylinderOrCone(P(-46.5, -66.0, 178.5), 5.0 * MM, P(-46.5, -66.0, 184.0), 5.0 * MM), UNION)
ablegen(KJ2, "Kabel_Platzhalter_J2_Saeule", _kb, "Rot")

# ---------------------------------------------------------------- 2. Platten
_polster_pkt = [armpunkt(J2C, 61.0, W_POLSTER[0] + (W_POLSTER[1] - W_POLSTER[0]) * i / 8) for i in range(9)]
_z3_pkt = [punkt2(T_Z, (ZW[0] + dx, ZW[1] + dz)) for dx, dz in ((-23, -27), (23, -27), (-23, 21), (23, 21), (-9, -35), (9, -35))]
J3_STIFT = armpunkt(J3C, PARK_R_J3, W_STIFT_J3)    # Endanschlag J3 (M5 mit Gummiring wie J2), Nut im Unterarm-Fuss
_j3_pkt = kreis(*J3C, 26.0, 32) + kreis(*J3_STIFT, 7.5, 16)
_joch = [L((a, d)) for a in (76.0, 100.0) for d in (-27.0, 37.0)]
_motor = [(MOC[0] + su * 25.0 * U_MO3[0] + sn * 25.0 * N_MO3[0], MOC[1] + su * 25.0 * U_MO3[1] + sn * 25.0 * N_MO3[1])
          for su in (-1, 1) for sn in (-1, 1)]
QUERJOCH = (78.0, 98.0, -25.0, 35.0)               # a0, a1, d0, d1
# 23.12.: erste Schraube -16 -> -8, der Spannbock stand über ihrem Kopf (nicht montierbar)
QJ_SCHRAUBEN = [L((88.0, -8.0)), L((88.0, 8.0)), L((88.0, 27.0))]


def ring8(cx, cz, r_in, n=8):
    """wie ring() in schulter_v6_gestaltung.py (Vieleck mit Inkreis r_in)."""
    r = r_in / math.cos(math.pi / n)
    return [(cx + r * math.cos(math.pi / n + 2 * math.pi * i / n), cz + r * math.sin(math.pi / n + 2 * math.pi * i / n))
            for i in range(n)]


# Umriss Wange/Säulenplatte (um_w aus schulter_v6_gestaltung.py) + Kragen 1,5 + Luft 2, in der hinteren Endlage im Armrahmen
_um_w = kreis2(*J2, 42.0, 12, 0.0) + ring8(*ZW, R3G + 1.0 + 1.3 + 2.0 + 3.0) + ring8(*MO, R_BREMSE + 1.5 + 2.0)
_m_hinten = dreh_versch(-J2_ANSCHLAG[0], J2, J2C)
SAEULE_HINTEN = [punkt2(_m_hinten, p) for p in einziehen2(_um_w, -3.5)]
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schalen_magnete.py", encoding="utf-8").read())
PLATTEN = {}
for s, s_ in ((1, "R"), (-1, "L")):
    y0, y1 = sorted((s * YP, s * (YP + TP)))
    # links: Umriss um das Schalterfenster J3 erweitert (ringsum >= 4 mm Material)
    _sch_pkt = [_rt(J3C, W_SCHALTER_J3, r, t) for r in (48.0, R_WAND[1] + 4.0) for t in (T_FENSTER[0] - 5.0, T_FENSTER[1] + 5.0)]
    # 23.12.: ohne innere Punkte lief die untere Hüllkante als Sehne durch die Fuss-Schraubenlöcher (Loch 45° fehlte
    # ganz). Aussenecken als Kreise r 3 (spitze Ecken fielen in der Druckprüfung durch), >= 4 mm um die Senkungen;
    # innen berühren die Kreise r 47,5 von aussen, dazwischen schneidet der Kreis unten den Bogen.
    _rund = [p for r, w in ((50.5, 40.4), (58.0, 40.0), (50.5, 103.0), (58.0, 104.0))
             for p in kreis(*armpunkt(J2C, r, w), 3.0, 24)]
    _motor_rund = [p for su in (-1, 1) for sn in (-1, 1) for p in kreis(
        MOC[0] + 22.0 * (su * U_MO3[0] + sn * N_MO3[0]), MOC[1] + 22.0 * (su * U_MO3[1] + sn * N_MO3[1]), 3.0, 24)]
    pts = _polster_pkt[1:-1] + _rund + _z3_pkt + _j3_pkt + _joch + (_motor_rund if s > 0 else _sch_pkt)
    k = prisma_xz(pts, y0, y1)
    tbm.booleanOperation(k, zyl_y(*J2C, y0 - 1, y1 + 1, 47.5), DIFF)
    tbm.booleanOperation(k, prisma_xz(SAEULE_HINTEN, y0 - 1, y1 + 1), DIFF)
    # J3-Achse; rechts Anlaufbund für den Innenring des Doppelrad-Lagers, links Nabe mit Gewindestift (wie Säule)
    tbm.booleanOperation(k, zyl_y(*J3C, y0 - 1, y1 + 1, 4.05), DIFF)
    if s > 0:
        tbm.booleanOperation(k, zyl_y(*J3C, y_a - 1.0, Y_DR[0], 5.0), UNION)
        tbm.booleanOperation(k, zyl_y(*J3C, y0 - 1, Y_DR[0] + 1, 4.05), DIFF)
    else:
        nabe = zyl_y(*J3C, -(y_a + 12.0), -y_a + 1.0, 11.0)
        tbm.booleanOperation(nabe, zyl_y(*J3C, -(y_a + 13.0), -y_a + 1, 4.05), DIFF)
        tbm.booleanOperation(k, nabe, UNION)
        _yg = -(y_a + 6.0)
        tbm.booleanOperation(k, tropfen_z(J3C[0], _yg, J3C[1] + 5.3, J3C[1] + 11.5, 2.0, -1), DIFF)
        tbm.booleanOperation(k, tropfen_z(J3C[0], _yg, J3C[1] + 3.0, J3C[1] + 6.0, 1.7, -1), DIFF)
        for w in W_KERN_J3["schrauben"]:            # Einsätze M3 für den Kabelkern J3 (von innen)
            tbm.booleanOperation(k, zyl_y(*armpunkt(J3C, 10.0, w), -YP + 1.0, -YP - 6.5, 2.0), DIFF)
        # Kabelschlitz vor der Tasche des Kerns J3 (unter J3, Kabel kommen aussen auf der Platte von J2 her)
        tbm.booleanOperation(k, schlitz_platte(J3C, W_KERN_J3, y0 - 1, y1 + 1), DIFF)
        # Endschalter J3: Fenster für Rolle und Gehäuse, Wand aussen
        tbm.booleanOperation(k, schalter_wand(J3C, W_SCHALTER_J3), UNION)
        tbm.booleanOperation(k, schalter_fenster(J3C, W_SCHALTER_J3), DIFF)
        # Gutachten R1 W2: Zugentlastung mit Kabelbinder am Bandaustritt J2 (r 70 über der Kerbe) und am Schlitz J3
        tbm.booleanOperation(k, kabelbinder_oese(J2C, W_BAND_AUS, 70.0, (-13.0, -5.0)), UNION)
        tbm.booleanOperation(k, kabelbinder_oese(J3C, W_KERN_J3["tasche"], 24.0, (6.5, 14.5)), UNION)
        # Gutachten R1 klein 8: Durchgang Motorkabel J3 (Ø 6, senkrecht gedruckt, keine Brücke), unter dem Querjoch
        tbm.booleanOperation(k, zyl_y(*LOCH_MOTORKABEL, y0 - 1, y1 + 1, 3.0), DIFF)
        # Bandkerbe am Fuss J2 (B_BAND_AUS breit, von r 46 bis 63)
        bx = [armpunkt(J2C, rr, W_BAND_AUS) for rr in (46.0, 63.0)]
        q = [(p[0] + t, p[1]) for p in bx for t in (-B_BAND_AUS / 2, B_BAND_AUS / 2)]
        tbm.booleanOperation(k, prisma_xz(q, y0 - 1, y1 + 1), DIFF)
    tbm.booleanOperation(k, zyl_y(*J3_STIFT, y0 - 1, y1 + 1, 3.2), DIFF)     # Einschmelzmutter M5 (Ø 6,4)
    # Lagerschieber-Fenster und Spannbock (Säulengeometrie, gedreht)
    fen = schieber_form(s, True, SB_B + 0.2, SB_K + 0.2 + 0.6, SB_Z[0] - SB_TIEF - 0.2, SB_Z[1] + SB_HOCH + 0.2, y_a + 1)
    tbm.transform(fen, T_Z)
    tbm.booleanOperation(k, fen, DIFF)
    bock = quader(ZW[0] - 7, ZW[0] + 7, s * (y_a - 1), s * (y_a + 11.2), *BOCK)
    tbm.booleanOperation(bock, tropfen_z(ZW[0], s * (y_a + 5.6), BOCK[0] - 1, BOCK[1] + 1, 1.7, s), DIFF)
    tbm.transform(bock, T_Z)
    tbm.booleanOperation(k, bock, UNION)
    # Schrauben: Querjoch (3) und Fuss (4), M3 mit Senkung Ø 6,2 x 3,5 aussen
    _ya = y1 if s > 0 else y0
    _fp = [armpunkt(J2C, R_SCHR_FUSS, w) for w in (W_SCHRAUBEN_FUSS if s > 0 else W_SCHRAUBEN_FUSS_L)]
    for p in QJ_SCHRAUBEN + _fp:
        tbm.booleanOperation(k, zyl_y(*p, y0 - 1, y1 + 1, R_LOCH_FUSS if p in _fp else 1.7), DIFF)
        tbm.booleanOperation(k, zyl_y(*p, _ya - s * 3.5, _ya + s * 1.0, 3.1), DIFF)
    if s > 0:   # Motor: Bund Ø 22 im Langloch Ø 24, 4 Schrauben in Langlöchern (+-1,5 entlang der Spannrichtung)
        tbm.booleanOperation(k, langloch_y(MOC, U_MO3, 12.0, y0 - 1, y1 + 1, 1.5, -0.5), DIFF)
        for su in (-1, 1):
            for sn in (-1, 1):
                p = (MOC[0] + 15.5 * (su * U_MO3[0] + sn * N_MO3[0]), MOC[1] + 15.5 * (su * U_MO3[1] + sn * N_MO3[1]))
                tbm.booleanOperation(k, langloch_y(p, U_MO3, 1.7, y0 - 1, y1 + 1, 1.5, -0.5), DIFF)
                tbm.booleanOperation(k, langloch_y(p, U_MO3, 3.9, y1 - 3.5, y1 + 1, 1.5, -0.5), DIFF)
    magnettaschen("Platte_" + s_, k)               # Halt der Schalen (22.12.2026)
    PLATTEN[s_] = k
    ablegen(OA, "Platte_" + s_, k, "Anthrazit")

# Querjoch: Block zwischen den Platten, je 3 Einsätze M3 (Ø 4, 6,5 tief) von beiden Seiten
qj = prisma_xz([L((a, d)) for a in QUERJOCH[:2] for d in QUERJOCH[2:]], -YP, YP)
for p in QJ_SCHRAUBEN:
    for s in (1, -1):
        tbm.booleanOperation(qj, zyl_y(*p, s * (YP + 1.0), s * (YP - 6.5), 2.0), DIFF)
ablegen(OA, "Querjoch_Oberarm", qj, "Anthrazit")

# ---------------------------------------------------------------- 3. J3-Antrieb: Kopien der Säulenteile
for nm in ("Lagerschieber_R", "Lagerschieber_L", "Scheibe_3M_Z80", "Bordscheibe_Z80", "Blechschraube_2_2_Kopf_1",
           "Blechschraube_2_2_Kopf_2", "Blechschraube_2_2_Kopf_3", "Welle_Z_D8x124", "Klemmscheibe_WZ_links",
           "Ritzel_5M_Z18_Kauf", "Huelse_WZ_links", "Huelse_WZ_rechts"):
    ablegen_kopie(OA, nm.replace("Welle_Z_", "Welle_Z3_").replace("_WZ_", "_WZ3_"), kopie(nm, T_Z),
                  "Stahl" if nm.startswith(("Welle", "Klemm", "Ritzel", "Blech")) else "Grau")
for nm in ("Doppelrad_GT2Z72_3MZ16", "Gleitbuchse_SF1_0810", "Lager_688ZZ_1", "Lager_688ZZ_2",
           "Anlaufscheibe_8x14x0_5", "Klemmscheibe_J2"):
    ablegen_kopie(OA, nm.replace("J2", "J3"), kopie(nm, T_J), "Grau" if nm.startswith("Doppel") else "Stahl")
# J3-Achse eigenes Teil (nicht Kopie J2): rund, Nabe L bündig (y -55), 1,9 hinter der Klemmscheibe (Zeichnung RA-J3-001)
ablegen(OA, "Achse_J3_8x133", zyl_y(*J3C, -(y_a + 12.0), -(y_a + 12.0) + 133.0, 4.0), "Stahl")
ablegen_kopie(OA, "Motorkeil_2_0", kopie("Motorkeil_2_0", T_M), "Grau")

# Motor 17CS04A-170E (40 mm, Welle 24 mm), Ritzel GT2 Z20 (Zahnkranz 10,5..20,5 ab Flansch wie Säule)
_mk = [(MOC[0] + K_MOTOR / 2 * (su * U_MO3[0] + sn * N_MO3[0]), MOC[1] + K_MOTOR / 2 * (su * U_MO3[1] + sn * N_MO3[1]))
       for su in (-1, 1) for sn in (-1, 1)]
mot = prisma_xz(_mk, YP - 40.0, YP)
tbm.booleanOperation(mot, zyl_y(*MOC, YP - 0.01, YP + 2.0, 11.0), UNION)
ablegen(OA, "Motor_J3_17CS04A", mot, "Motor")
ablegen(OA, "Motorwelle_J3", zyl_y(*MOC, YP + 2.0, YP + 24.0, 2.5), "Stahl")
_rz = zyl_y(*MOC, Y_GT2[0] - BORD, Y_GT2[1] + BORD, R2K + 2.0)
tbm.booleanOperation(_rz, zyl_y(*MOC, Y_GT2[0] - BORD - 7.0, Y_GT2[0] - BORD + 0.01, 7.0), UNION)
tbm.booleanOperation(_rz, zyl_y(*MOC, YP, YP + 30.0, 2.5), DIFF)
ablegen(OA, "Ritzel_GT2_Z20_J3", _rz, "Stahl")

# Riemen (Kaufteile)
ablegen(OA, "Riemen_GT2_326_J3", riemen(MOC, R2K, J3C, R2G, *Y_GT2, 1.5), "RiemenGT2")
ablegen(OA, "Riemen_3M_318_J3", riemen(J3C, R3K, Z3C, R3G, *Y_3M, 2.4), "Riemen3M")
ablegen(OA, "Riemen_5M_410_J3", riemen(Z3C, R5K, J3C, R5G, *Y_5M, 3.5), "Riemen5M")

# ---------------------------------------------------------------- 4. J3: Stapel und Kern wie J2; Unterarm-Fuss als Platzhalter
stapel(UA, J3C, "_J3")
rohr_ring(OA, J3C, "_J3")
ablegen(OA, "Kabelkern_J3", kabelkern(J3C, W_KERN_J3), "Grau")
# Anschlag J3: Zylinderschraube M5 x 16 von aussen in Einschmelzmutter, 8 mm nach innen in die Bogennut des
# Unterarm-Fusses, Gummiring 5 x 2 als Puffer (wie J2 in saeule_j2.py)
for s, s_ in ((1, "R"), (-1, "L")):
    st = zyl_y(*J3_STIFT, s * (YP - 8.0), s * (YP + TP), 2.5)
    tbm.booleanOperation(st, zyl_y(*J3_STIFT, s * (YP + TP), s * (YP + TP + 5.0), 4.25), UNION)
    ablegen(OA, "Anschlagschraube_M5_J3_" + s_, st, "Stahl")
    ablegen(OA, "Gummiring_J3_" + s_, zyl_y(*J3_STIFT, s * (YP - 7.5), s * (YP - 2.5), 4.5), "Riemen5M")

# Kabel (Platzhalter für die Prüfung): Bündel aus dem Bandaustritt J2 in der Tasche nach aussen (r 38..58), erst
# ausserhalb der Säule (r 48) durch die Kerbe der Platte L, aussen auf der Platte L zum Schlitz unter J3 (10 x 10)
def _kab(r0, r1):
    return [(p[0] + t, p[1]) for p in (armpunkt(J2C, rr, W_BAND_AUS) for rr in (r0, r1)) for t in (-5.0, 5.0)]


_kb = prisma_xz(_kab(38.0, 58.0), -Y_SCHEIBE[1] - 0.4, -18.0)           # Gutachten R1 W1: innen nur bis y -33,4
tbm.booleanOperation(_kb, prisma_xz(_kab(48.0, 58.0), -(YP + TP + 0.2), -Y_SCHEIBE[1] - 0.39), UNION)
ablegen(OA, "Kabel_Platzhalter_Austritt_J2", _kb, "RiemenGT2")
ablegen(OA, "Kabel_Platzhalter_Platte_L",
        prisma_xz([(t, zz) for t in (-5.0, 5.0) for zz in (J2C[1] + 48.0, J3C[1] - R_SCHLITZ[0] - 0.5)],
                  -(YP + TP + 10.2), -(YP + TP + 0.2)), "RiemenGT2")

# Gutachten R1 klein 8 (10.12.): Motorkabel J3 (4 Adern, Ø 5) vom hinteren Motordeckel innen schräg unter dem Querjoch
# durch zum Loch Ø 6 in der Platte L (x -14 / z 272), aussen kurz hoch und über der Öse r 70 ins Bündel (x 0). Der Stecker
# (JST-PH am Motor) wird erst nach dem Durchfädeln aufgesteckt. Endschalter J3 liegt schon aussen: 2 Adern direkt ins Bündel.
_mk = [(MOC[0], -7.6, MOC[1]), (MOC[0], -12.0, MOC[1]), (-35.0, -25.0, 276.0),
       (LOCH_MOTORKABEL[0], -31.0, LOCH_MOTORKABEL[1]), (LOCH_MOTORKABEL[0], -(YP + TP) - 3.0, LOCH_MOTORKABEL[1]),
       (LOCH_MOTORKABEL[0], -(YP + TP) - 3.0, 280.0), (-6.0, -(YP + TP) - 3.0, 282.0)]
_kb = tbm.createSphere(P(*_mk[0]), 2.5 * MM)
for _a, _b in zip(_mk, _mk[1:]):
    tbm.booleanOperation(_kb, tbm.createCylinderOrCone(P(*_a), 2.5 * MM, P(*_b), 2.5 * MM), UNION)
    tbm.booleanOperation(_kb, tbm.createSphere(P(*_b), 2.5 * MM), UNION)
ablegen(OA, "Kabel_Platzhalter_Motor_J3", _kb, "RiemenGT2")

kw11(OA, J3C, W_SCHALTER_J3, "Endschalter_J3")
_u72, _usr = fuss(J3C, True, (W_STIFT_J3 + J3_ANSCHLAG[0], W_STIFT_J3 + J3_ANSCHLAG[1]), R_DOSE_J3, PARK_R_J3,
                  mit_polster=False, nocke_=(W_SCHALTER_J3, J3_ANSCHLAG[0] - 3.0, J3_ANSCHLAG[1] + 3.0))
ablegen(UA, "Unterarm_Z72_Kabeldose_Platzhalter", _u72, "Rot")
ablegen(UA, "Unterarm_Scheibe_R_Platzhalter", _usr, "Anthrazit")
_ua = kreis(*L((J3A + 70.0, 0.0)), 40.0, 32) + kreis(*L((J3A + 170.0, 0.0)), 36.0, 32)
for s in (-1, 1):
    k = prisma_xz(_ua, *(sorted((s * 14.5, s * 33.0))))
    tbm.booleanOperation(k, zyl_y(*J3C, -40, 40, R_FUSS + 0.5), DIFF)
    ablegen(UA, "Unterarm_Wange_" + ("R" if s > 0 else "L"), k, "Weiss")
k = prisma_xz(_ua, -14.5, 14.5)
tbm.booleanOperation(k, zyl_y(*J3C, -16.0, 16.0, 76.0), DIFF)
ablegen(UA, "Unterarm_Mitte", k, "Weiss")

# 10.12.: Schlitz, Einsätze, Fenster und Schalterwand J2 sind jetzt in saeule_j2.py (Platte_L); alten Vorschlag entfernen
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Aenderung_Saeule_Platte_L":
        root.occurrences.item(i).deleteMe()

einfuegen()
_ohne = [b for b in OA.bRepBodies if b.name.startswith("Body")]
for b, nm in zip(_ohne, KOPIEN):
    b.name = nm
ERGEBNIS = ("Oberarm J3: Z3 (%.1f, %.1f), Motor (%.1f, %.1f), Drehung Schieber %.1f°, Motor %.1f°; "
            "Uhrfeder praktisch J2 %.0f° (braucht 140), J3 %.0f° (braucht 245)" %
            (Z3C[0], Z3C[1], MOC[0], MOC[1], -90.0 - polar(U_Z3), polar(U_MO_S) - polar(U_MO3),
             hub_grad(R_KERN, R_DOSE), hub_grad(R_KERN, R_DOSE_J3)))
ERGEBNIS
