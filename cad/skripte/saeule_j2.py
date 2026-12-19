"""Säule J2, tragendes Gerüst (Stand 05.12.2026, Gutachten R2 eingearbeitet) in der freigegebenen Hülle Schulter V6.

Teile (PETG, tragend): Platte_R / Platte_L (8 mm, y ±35..43), Boden auf dem J1-Teller.
Achsen: J2-Achse Ø 8 fest durch beide Platten (Oberarm dreht auf Lagern darauf, Doppelrad GT2 Z72 + 3M Z16
lose rechts aussen), Welle Z Ø 8 in 608-Lagern in beiden Platten (Lagerschieber zum Spannen von 3M und 5M),
Motor am Innenflansch der rechten Platte in Langlöchern (spannt GT2), Bremse durch die linke Platte.
Prüfung: jedes Teil muss ganz in den Schalen von Schulter V6 liegen (HUELLE_AUSSEN = 0).
Ausführen im Fusion-Python nach basis_j1.py und arm_gestaltung_v4.py.
"""
import math

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schulter_v6_gestaltung.py", encoding="utf-8").read())
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\kw11_kern_j2.py", encoding="utf-8").read())   # Kern J2, Endschalter J2 (10.12.)

NAME_GERUEST = "Saeule_J2"
Z_BODEN = (Z_TELLER, Z_TELLER + 8.0)
D_LAGER = 22.2                       # 608, liegend gedruckt (Toleranztest 18.10.)
M5_SAEULE = [(45.0, 20.0), (45.0, -20.0), (-50.0, 20.0), (-60.0, -8.0)]   # wie basis_j1.py M5_POS (05.12.)
HUB = 3.0                            # Spannweg ±
SPALT_SCHALE = 3.0                   # Platte bleibt 3 mm innerhalb der Schalenkontur (Haut 2 + 1 Luft)


def einheit(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / l, (b[1] - a[1]) / l)


def langloch_y(c, u, r, y0, y1):
    """Langloch senkrecht zu y: Kreis r, um ±HUB in Richtung u verschoben."""
    v = globals().get("VERSATZ", 0.0)
    a = (c[0] + u[0] * (v - HUB), c[1] + u[1] * (v - HUB))
    b = (c[0] + u[0] * (v + HUB), c[1] + u[1] * (v + HUB))
    return prisma_xz(kreis(*a, r, 32) + kreis(*b, r, 32), y0, y1)


def prisma_xy(pts, z0, z1):
    """Konvexes Prisma: Umriss in (x, y), Höhe in z (Umweg über prisma_xz und Drehung)."""
    k = prisma_xz([(x, -y) for x, y in pts], z0, z1)          # (x, z=-y) mit Dicke in y=z
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(90), V(1, 0, 0), P(0, 0, 0))  # (x, y, z) -> (x, -z, y)
    tbm.transform(k, m)
    return k


def prisma_yz_x(pts, x0, x1):
    """Konvexes Prisma: Umriss in (y, z), Dicke in x (prisma_xz mit (-y, z), dann um z um -90° gedreht)."""
    k = prisma_xz([(-y, z) for y, z in pts], x0, x1)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(-90), V(0, 0, 1), P(0, 0, 0))   # (x, y, z) -> (y, -x, z)
    tbm.transform(k, m)
    return k


DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
UNION = adsk.fusion.BooleanTypes.UnionBooleanType

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_GERUEST:
        root.occurrences.item(i).deleteMe()
G = komponente(root, NAME_GERUEST)

U_MO = einheit(MO, J2)               # Spannrichtung Motor (GT2)
HUB_MOTOR = 1.5                      # Gutachten R2 K4: Motorweg +1 .. -2 (Welle <= 21 mm trifft die Z80 nicht mehr)
MO_VERSATZ = -0.5                    # Mitte der Langlöcher 0,5 mm hinter MO. GT2 326 straff bei 0, Auflegen bei +1 (2 mm
                                     # Riemenlänge Luft); GT2 328 straff bei -1. Beide Längen passen.
R_SENK_MOTOR = 3.9                   # Gutachten R2 W-neu 3: Senkung Ø 7,8 (Scheibe DIN 125 M3 aussen Ø 7,0)
um_platte = [(x, max(z, Z_BODEN[1])) for x, z in einziehen2(um_w, SPALT_SCHALE)]


def konvex(pts):
    """Konvexer Hilfskörper (wie netz, aber nicht abgelegt)."""
    k = netz(G, "_tmp", pts)
    _wartend[G.entityToken][1].pop()
    return k


def tropfen_z(x, y, z0, z1, r, oben):
    """Loch entlang z, im Druck waagrecht: Tropfenspitze zur Druck-Oberseite (oben = +1/-1 in y)."""
    pts = [(x + r * math.cos(2 * math.pi * i / 24), y + r * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    pts.append((x, y + oben * r * math.sqrt(2)))
    return prisma_xy(pts, z0, z1)


# ---------------------------------------------------------------- 1. Lagerschieber Welle Z (beide Seiten gleich)
# Welle Z läuft in 608 in einem Schieber, der in einem Fenster der Platte SENKRECHT gleitet (nach unten = beide
# Riemen 3M und 5M straffer; Abstand zum GT2-Riemen wird dabei grösser). vordere Flanke 60° (Schieber kann nicht nach
# innen durchfallen; hinten gerade, weil dort die Bremse dicht vorbeigeht). Gespannt von unten: Sechskantschraube M3x16 durch Bock an der
# Platten-Aussenseite in Einschmelzgewinde der Lasche am Schieber; Gabelschlüssel 5,5 von hinten.
SB_B, SB_K = 14.6, 18.0              # halbe Breite innen / aussen (Flanke 60°)
SB_Z = (ZW[1] - 19.3, ZW[1] + 14.6)  # Schieber z (nominal)
SB_HOCH, SB_TIEF = 2.0, 3.2          # Spannweg auf / ab (Gutachten R1 K3: 2 mm hoch, damit 3M und 5M ohne Gewalt aufgehen)
LA = (ZW[1] - 19.3, ZW[1] - 9.5)     # Lasche z
BOCK = (LA[0] - 3.9 - 10.0, LA[0] - 3.9)  # Bock z 10 hoch (Gutachten R1 W3: 6 statt 15 MPa); Schraube M3x20 Sechskant, Kopf darunter
y_i, y_c, y_a = Y_PLATTE, Y_PLATTE + 2.1, Y_PLATTE + T_PLATTE   # 35 / 37,1 / 43


def schieber_form(sgn, sp, b, k, z0, z1, y_aus):
    pts = []
    for yy, hw in ((y_i - 1 if sp else y_i, b), (y_c, b), (y_aus, k)):
        for xx in (ZW[0] - b, ZW[0] + hw):           # nur die vordere Flanke 60° (hinten liegt die Bremse)
            for zz in (z0, z1):
                pts.append((xx, sgn * yy, zz))
    return konvex(pts)


# 5. Querverbindung: Suche im CAD (04.12.) ergab zwischen den Platten innerhalb der Schale nur direkt über dem Boden
# freien Platz (sonst Motor, Riemen, Lagerschieber oder Oberarm -50..+90°). Darum: unten Boden mit 2 Füssen je Platte,
# oben die J2-Achse (Distanzhülsen innen bis zu den Armlagern, Klemmscheiben aussen; kein Zuganker, ohne Vorspannung).
QUER = []
# Querjoch hinten oben (04.12.): einziger Platz für eine Verbindung oben liegt hinter dem roten Riemen über dem
# Säulenkörper; trägt zugleich den Riemenschutz. Sichtbar (dunkel) zwischen den Wangen.
JOCH = (-86.0, -75.0, 177.0, 188.0)                  # x0, x1, z0, z1
JOCH_M = ((JOCH[0] + JOCH[1]) / 2, (JOCH[2] + JOCH[3]) / 2)
JOCH = (JOCH[0], JOCH[1], JOCH[2], 187.0)            # 05.12.: oben 1 mm tiefer, aussen gefast (Schale Rücken)
JOCH_LA = (-83.5, -71.5, 170.0, 181.0)                # Laschen an den Platten (x0, x1, z0, z1), |y| 29..35; 12 breit (Gutachten R1 W9: 4 mm Wand um den Einsatz)
JOCH_S = ((JOCH_LA[0] + JOCH_LA[1]) / 2, 175.5)       # Schraube M3 von aussen durch die Platte in die Lasche
# Doppelrad (GT2 Z72 + 3M Z16, ein Druckteil) läuft auf 2 x 688ZZ (8x16x5) auf der festen J2-Achse
Y_DR = (Y_GT2[0] - BORD - 0.2 + 0.0, Y_3M[1])              # 43,8 .. 74,5 (R1: ohne Aussenbord, Platz für Anlauf- und Klemmscheibe vor der Schale)
# Kabelweg (04.12.): J1-Hohlzapfen (Mitte) -> über den Boden nach hinten links -> vor dem vorderen Fuss durch die
# Platte L -> in der linken Wange hoch zur Übergabe an J2 (Übergabe in den Oberarm: mit dem Oberarm festlegen)
KW_X = (-39.0, -20.0)
# 04.12. abends: J1-Kabel als Uhrfeder (Spirale) in einer Dose im Säulenboden statt verdrillt (Entscheid Nutzer, Variante C)
# 05.12.: Dose bis auf den Teller abgesenkt (Boden der Dose = Unterseite Säulenboden), sonst ragt sie aus dem Säulenfuss
UF = dict(r_kern=15.5, r_kern_i=12.75, r_dose=29.0, wand=2.0, band_h=17.0, band_t=3.6, w_aus=-160.0, w_ein=20.0)
UF["z_band"] = Z_TELLER + 3.0                       # Unterkante Band (Dosenboden 2 mm + 1 mm Luft)
UF["z_oben"] = UF["z_band"] + UF["band_h"] + 1.0    # 124,5
_wa = math.radians(UF["w_aus"])
_aus = ((UF["r_dose"] + UF["wand"] + 3.0) * math.cos(_wa), (UF["r_dose"] + UF["wand"] + 3.0) * math.sin(_wa))
# 9. Kabelweg (05.12., Rinne mit Klipsdeckel): Band aus dem Dosenschlitz -> Rinne auf dem Boden (Bogen R 20) -> durch die
# Kerbe der Platte L -> Kanalbogen R 20 in der linken Wange (eigenes Druckteil) -> senkrecht hoch bis z 178.
# Übergabe in den Oberarm wird mit dem Oberarm festgelegt.
KW_RI, KW_W = 5.5, 1.6                 # Rinne innen halbe Breite (Bündel Ø 10 + Luft), Wand
KW_Z = Z_BODEN[1] + 5.0                # Kabelmitte 116,5 (liegt auf dem Boden)
KW_X = -46.5                           # Kreuzung der Platte L (Kanalebene in der Wange)
KW_R = 20.0                            # Biegeradius der Bögen
KW_ZE = 178.0                          # Ende oben in der Wange
_d = (math.cos(_wa), math.sin(_wa))
# 13.12.: keine Uhrfeder-Dose mehr (Kabel frei verdrillt im Hohlzapfen, Entscheid Nutzer 12.12.). Das Bündel steigt durch das Loch
# Ø 30 in der Bodenmitte (wie der Hohlzapfen), biegt mit R 20 (Mittelpunkt z 96,5, 6 mm über dem Spannring) in die Rinne und liegt
# ab r 20 auf Höhe KW_Z. Rinne beginnt am Loch (r 14, vom Loch abgeschnitten); Lochrand oben mit Fase 4 mm für das Bündel.
KW_LOCH_R, KW_FASE = 15.0, 4.0
_E = (14.0 * _d[0], 14.0 * _d[1])


def _bahn_boden(n=24):
    """Mittellinie der Bodenrinne (x, y): gerade aus dem Schlitz, Linksbogen R 20 auf Richtung -y, gerade bis zur Platte."""
    nl = (-_d[1], _d[0])                                  # linke Normale
    if nl[1] > 0:
        nl = (_d[1], -_d[0])
    # Startpunkt des Bogens so, dass er bei x = KW_X auf -y endet
    L = (KW_X + KW_R - KW_R * nl[0] - _E[0]) / _d[0]
    pa = (_E[0] + L * _d[0], _E[1] + L * _d[1])
    c = (pa[0] + KW_R * nl[0], pa[1] + KW_R * nl[1])
    w0 = math.atan2(pa[1] - c[1], pa[0] - c[0])
    w1 = math.pi                                          # Ende links vom Zentrum -> Richtung -y
    pts = [_E] + [(c[0] + KW_R * math.cos(w0 + (w1 - w0) * i / n), c[1] + KW_R * math.sin(w0 + (w1 - w0) * i / n)) for i in range(n + 1)]
    pts.append((KW_X, -Y_PLATTE + 0.4))
    return pts


def _bahn_wange(n=24):
    """Mittellinie des Wangenkanals (y, z) in der Ebene x = KW_X."""
    y0 = -(Y_PLATTE + T_PLATTE + 3.0)                     # Bogen beginnt 3 mm vor der Platte (Bodenkante y -46)
    c = (y0, KW_Z + KW_R)
    pts = [(c[0] - KW_R * math.sin(math.pi / 2 * i / n), c[1] - KW_R * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    pts.append((c[0] - KW_R, KW_ZE))
    return pts


_KB_ZC = KW_Z - KW_R                                    # Mittelpunkt des Einlaufbogens (z 96,5)
_KB_BOGEN = [(KW_R * (1 - math.cos(math.pi / 2 * i / 12)) * _d[0], KW_R * (1 - math.cos(math.pi / 2 * i / 12)) * _d[1],
              _KB_ZC + KW_R * math.sin(math.pi / 2 * i / 12)) for i in range(13)]          # senkrecht aus dem Hohlzapfen bis r 20, waagrecht
KABEL = _KB_BOGEN + [(x, y, KW_Z) for x, y in _bahn_boden()[1:]] + [(KW_X, y, z) for y, z in _bahn_wange()]
# Füsse der Platten (x, Richtung): +1 aussen, -1 innen. Links vorne innen, weil aussen die Kabelkerbe liegt (05.12.)
FUESSE = {"R": [(-77.0, 1), (-47.0, 1)], "L": [(-77.0, 1), (-62.0, 1)]}   # 03.12. abends: L vorne auch aussen (Platte liegt flach auf dem Bett)
SCHIEBER = {}
for sgn, s_ in ((1, "R"), (-1, "L")):
    y0, y1 = sorted((sgn * Y_PLATTE, sgn * (Y_PLATTE + T_PLATTE)))
    k = prisma_xz(um_platte, y0, y1)
    tbm.booleanOperation(k, zyl_y(*J2, y0 - 1, y1 + 1, 4.0 + 0.05), DIFF)          # J2-Achse
    # Fenster Lagerschieber (0,2 Spiel, Flanken 60°, oben/unten Spannweg)
    fen = schieber_form(sgn, True, SB_B + 0.2, SB_K + 0.2 + 0.6, SB_Z[0] - SB_TIEF - 0.2, SB_Z[1] + SB_HOCH + 0.2, y_a + 1)
    tbm.booleanOperation(k, fen, DIFF)
    # Bock für die Spannschraube (Aussenseite)
    bock = quader(ZW[0] - 7, ZW[0] + 7, sgn * (y_a - 1), sgn * (y_a + 11.2), *BOCK)
    tbm.booleanOperation(bock, tropfen_z(ZW[0], sgn * (y_a + 5.6), BOCK[0] - 1, BOCK[1] + 1, 1.7, sgn), DIFF)
    tbm.booleanOperation(k, bock, UNION)
    # 6. Füsse (je 2, innen und aussen 1,5 mm über die Platte hinaus nicht nötig: 11 mm dick nach aussen)
    for xf, ym in FUESSE[s_]:
        fuss = quader(xf - 5.5, xf + 5.5, *sorted((sgn * Y_PLATTE, sgn * (Y_PLATTE + 11.0 * ym))), Z_BODEN[1], Z_BODEN[1] + 10.0)
        tbm.booleanOperation(fuss, tropfen_z(xf, sgn * (Y_PLATTE + 5.5 * ym), Z_BODEN[1] - 1, Z_BODEN[1] + 6.0, 2.0, sgn), DIFF)
        tbm.booleanOperation(k, fuss, UNION)
    if sgn > 0:   # 3. Motorhalter: Bund Ø 22 + 4 x M3 in Langlöchern ±1,5
        HUB, VERSATZ = HUB_MOTOR, MO_VERSATZ
        tbm.booleanOperation(k, langloch_y(MO, U_MO, 12.0, y0 - 1, y1 + 1), DIFF)
        # 03.12. (Gutachten R1 / Nachprüfung): die hinteren Flanschlöcher (x MO-15,5) liegen hinter dem Plattenrand
        # (dort nur der 2-mm-Kragen) und ausserhalb der Form V6 -> Motor mit den 2 vorderen Schrauben, der Flansch liegt
        # hinten flach auf. Vordere Köpfe lagen im GT2-Riemen -> Langloch-Senkung Ø 7,8 x 3,5 (M3 mit Scheibe, Länge
        # nach gemessener Gewindetiefe im Motor). Gegen Wandern: Motorkeil im Langloch Ø 24 (siehe unten).
        for dz in (-15.5, 15.5):
            tbm.booleanOperation(k, langloch_y((MO[0] + 15.5, MO[1] + dz), U_MO, 1.7, y0 - 1, y1 + 1), DIFF)
            tbm.booleanOperation(k, langloch_y((MO[0] + 15.5, MO[1] + dz), U_MO, R_SENK_MOTOR, y1 - 3.5, y1 + 1), DIFF)
        VERSATZ = 0.0
    else:         # 4. Bremse: Durchgang ±1,5 wie der Motor; 2. J2-Achse links mit langem Sitz (10.12.: Achse in der Kern-Kassette)
        HUB, VERSATZ = HUB_MOTOR, MO_VERSATZ
        tbm.booleanOperation(k, langloch_y(MO, U_MO, R_BREMSE + 1.5, y0 - 1, y1 + 1), DIFF)
        VERSATZ = 0.0
        # der Plattenrand um den Motor ist schmaler als das Bremsloch: hinten offen lassen (sonst loser Splitter)
        tbm.booleanOperation(k, quader(-150, MO[0], y0 - 1, y1 + 1, MO[1] - R_BREMSE - 3, MO[1] + R_BREMSE + 3), DIFF)
        # 10.12.: Nabe L entfällt, die Achse J2 sitzt in der D-Bohrung der Kern-Kassette J2 (kw11_kern_j2.py)
    if sgn > 0:   # Anlaufbund aussen für den Innenring des Doppelrad-Lagers (Doppelrad läuft nicht an der Platte)
        tbm.booleanOperation(k, zyl_y(*J2, y_a - 1.0, Y_DR[0], 5.0), UNION)   # Ø 10 (Gutachten R1: Ø 11 streift die Deckscheibe des 688)
        tbm.booleanOperation(k, zyl_y(*J2, y0 - 1, Y_DR[0] + 1, 4.05), DIFF)
    # links: Achse J2 gegen Drehen/Wandern jetzt über die D-Bohrung des Kerns J2 und eine Klemmscheibe (10.12.)
    _pk = (J2[0] + PARK["r"] * math.cos(math.radians(PARK["phi"])), J2[1] + PARK["r"] * math.sin(math.radians(PARK["phi"])))
    tbm.booleanOperation(k, zyl_y(*_pk, y0 - 1, y1 + 1, 3.2), DIFF)                 # Einschmelzmutter M5 (Ø 6,4)
    tbm.booleanOperation(k, zyl_y(*JOCH_S, y0 - 1, y1 + 1, 1.7), DIFF)              # Querjoch, M3 von aussen
    _ya = y1 if sgn > 0 else y0                         # Gutachten R1 K2: Kopf lag im GT2-Riemen -> Senkung Ø 6 x 3,5 (beide Seiten gleich, M3x10)
    tbm.booleanOperation(k, zyl_y(*JOCH_S, _ya - sgn * 3.5, _ya + sgn * 1.0, 3.0), DIFF)
    for qx, qz in QUER:                                 # 5. Querrohre: M3 von aussen
        tbm.booleanOperation(k, zyl_y(qx, qz, y0 - 1, y1 + 1, 1.7), DIFF)
    if sgn < 0:   # Einsätze M3 (Ø 4, 6 tief) für die Laschen des Kabelkanals, von aussen
        for sx, sz in ((-50.3, 172.0), (-36.0, 130.0)):   # 10.12.: untere Lasche unter den Endschalter J2
            tbm.booleanOperation(k, zyl_y(sx, sz, -(y_a + 1.0), -(y_a - 6.0), 2.0), DIFF)
    if sgn < 0:   # 9. Kabelweg: Kerbe unten (32 breit, Stecker passen flach durch); 3,5 mm Steg unter dem Schieberfenster
        tbm.booleanOperation(k, quader(KW_X - 6.5, KW_X + 8.0, y0 - 1, y1 + 1, Z_BODEN[1] - 1, SB_Z[0] - SB_TIEF - 0.2 - 3.5), DIFF)
    # Kragen (05.12.): Innenseite y ±35..37 bis zur Kontur V6 + 1,5 = der dunkle Streifen zwischen Säule und Wange (V6
    # "Wange_Kern"); darauf sitzt der Rand der Wangenschale. Erst über dem Boden; links mit der Kabelkerbe.
    kr = prisma_xz(einziehen2(um_w, -1.5), y0, y0 + 2.0) if sgn > 0 else prisma_xz(einziehen2(um_w, -1.5), y1 - 2.0, y1)
    tbm.booleanOperation(kr, quader(-200, 200, -100, 100, Z_TELLER - 50, Z_BODEN[1]), DIFF)
    tbm.booleanOperation(kr, prisma_xz(um_platte, -100, 100), DIFF)
    if sgn < 0:
        tbm.booleanOperation(kr, quader(KW_X - 6.5, KW_X + 8.0, -100, 100, Z_BODEN[1] - 1, SB_Z[0] - SB_TIEF - 0.2 - 3.5), DIFF)
        # 05.12. (Prüfung Motorweg): Bremse streifte in Lage -1..-2 den Kragen -> Durchgang und hintere Öffnung auch im Kragen
        HUB, VERSATZ = HUB_MOTOR, MO_VERSATZ
        tbm.booleanOperation(kr, langloch_y(MO, U_MO, R_BREMSE + 1.5, y0 - 3, y1 + 3), DIFF)
        VERSATZ = 0.0
        tbm.booleanOperation(kr, quader(-150, MO[0], y0 - 3, y1 + 3, MO[1] - R_BREMSE - 3, MO[1] + R_BREMSE + 3), DIFF)
    tbm.booleanOperation(k, kr, UNION)
    if sgn < 0:   # 10.12.: Kern-Kassette J2 (Uhrfeder, oberarm_j3.py): Loch Ø 32,5, 3 Einsätze M3 von aussen r 24;
        # Endschalter J2 (KW11, Rolle bei 235° r 58): Fenster durch die Platte und Wand aussen (mit der Platte gedruckt)
        tbm.booleanOperation(k, platte_l_j2_werkzeug(J2), DIFF)
        tbm.booleanOperation(k, schalter_wand(J2, W_SCHALTER_J2), UNION)
        tbm.booleanOperation(k, kabelbinder_oese(J2), UNION)            # Zugentlastung Bündel J2 am Schlitz
    # 19.12.: Fuss-Einsätze ZULETZT bohren. Vorher stand das Loch nur im Fussklotz und die Platte füllte es beim
    # Verschmelzen wieder auf (beide Platten ohne Fuss-Löcher gedruckt). Danach Kontrolle: Lochraum muss leer sein.
    for xf, ym in FUESSE[s_]:
        _loch = lambda: tropfen_z(xf, sgn * (Y_PLATTE + 5.5 * ym), Z_BODEN[1] - 1, Z_BODEN[1] + 6.0, 2.0, sgn)
        tbm.booleanOperation(k, _loch(), DIFF)
        _rest = tbm.copy(k)
        tbm.booleanOperation(_rest, _loch(), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        assert _rest.volume < 1e-6, "Platte_%s: Fuss-Loch x %s ist nicht offen" % (s_, xf)
    ablegen(G, "Platte_" + s_, k, "Anthrazit")

    # Schieber
    sch = schieber_form(sgn, False, SB_B, SB_K, SB_Z[0], SB_Z[1], y_a)
    tbm.booleanOperation(sch, zyl_y(*ZW, sgn * (y_i - 1), sgn * (y_i + 7.0), 11.1), DIFF)     # Sitz 608 von innen
    tbm.booleanOperation(sch, zyl_y(*ZW, sgn * (y_i + 6.5), sgn * (y_a + 1), 8.5), DIFF)     # Bord Ø 17
    lasche = quader(ZW[0] - 7, ZW[0] + 7, sgn * (y_a - 1), sgn * (y_a + 11.2), *LA)
    tbm.booleanOperation(sch, lasche, UNION)
    tbm.booleanOperation(sch, tropfen_z(ZW[0], sgn * (y_a + 5.6), LA[0] - 1, LA[0] + 5.7, 2.0, sgn), DIFF)   # Einsatz M3
    tbm.booleanOperation(sch, tropfen_z(ZW[0], sgn * (y_a + 5.6), LA[0], LA[1] + 1, 1.7, sgn), DIFF)
    SCHIEBER[s_] = sch
    ablegen(G, "Lagerschieber_" + s_, sch, "Anthrazit")

for i, (qx, qz) in enumerate(QUER):
    rohr = zyl_y(qx, qz, -Y_PLATTE, Y_PLATTE, 6.0)
    for sg in (1, -1):
        tbm.booleanOperation(rohr, zyl_y(qx, qz, sg * (Y_PLATTE + 1), sg * (Y_PLATTE - 6.0), 2.0), DIFF)   # Einsatz M3
    ablegen(G, "Querrohr_" + ("oben" if i == 0 else "vorn"), rohr, "Anthrazit")

# Parkanschlag: Zylinderschraube M5x16 von aussen, ragt 8 mm nach innen in die Bogennut der Armscheibe, Gummiring
# 5 x 2 (aussen Ø 9) als Puffer. Kaufteile, hier nur zur Prüfung dargestellt.
for sgn, s_ in ((1, "R"), (-1, "L")):
    _pk = (J2[0] + PARK["r"] * math.cos(math.radians(PARK["phi"])), J2[1] + PARK["r"] * math.sin(math.radians(PARK["phi"])))
    st = zyl_y(*_pk, sgn * (Y_PLATTE - 8.0), sgn * (Y_PLATTE + T_PLATTE), 2.5)
    tbm.booleanOperation(st, zyl_y(*_pk, sgn * (Y_PLATTE + T_PLATTE), sgn * (Y_PLATTE + T_PLATTE + 5.0), 4.25), UNION)
    ablegen(G, "Anschlagschraube_M5_" + s_, st, "Stahl")
    ablegen(G, "Gummiring_" + s_, zyl_y(*_pk, sgn * (Y_PLATTE - 7.5), sgn * (Y_PLATTE - 2.5), 4.5), "Riemen5M")

# ---------------------------------------------------------------- 7. Riemenschutz (echte Teile)
# Band r 60,3..62 zwischen den Armscheiben (|y| <= 13), oben hinten Leiste entlang dem Riemen auf das Querjoch,
# vorne Lasche mit Fuss auf dem Boden. Ein Druckteil (Profil in x/z, 26 mm hoch gedruckt), dazu das Querjoch.
_bw = [W_BAND[0] + (W_BAND[1] - W_BAND[0]) * i / 32 for i in range(33)]
band = None
for i in range(32):
    q = [(J2[0] + rr * math.cos(math.radians(w)), J2[1] + rr * math.sin(math.radians(w))) for rr in R_BAND for w in (_bw[i], _bw[i + 1])]
    seg = prisma_xz(q, -13.0, 13.0)
    if band is None:
        band = seg
    else:
        tbm.booleanOperation(band, seg, UNION)
_e = [(J2[0] + rr * math.cos(math.radians(W_BAND[1])), J2[1] + rr * math.sin(math.radians(W_BAND[1]))) for rr in R_BAND]
tbm.booleanOperation(band, prisma_xz(_e + [(JOCH[0], JOCH[3]), (JOCH[1], JOCH[3])], -13.0, 13.0), UNION)   # Leiste
_a = [(J2[0] + rr * math.cos(math.radians(W_BAND[0])), J2[1] + rr * math.sin(math.radians(W_BAND[0]))) for rr in R_BAND]
FUSS_RS = (33.0, 45.0, Z_BODEN[1], Z_BODEN[1] + 7.5)
# 05.12.: unten nur eine kurze Strebe, die mit einem Magneten 6 x 3 auf der Oberseite des Säulenfusses sitzt (kein Bein auf
# dem Boden): so lässt sich die Fuss-Schale zum Warten nach vorn abziehen. Oben verschraubt (M3 ins Querjoch).
# 15.12.2026: Fuss-Schale hat jetzt eine ganz ebene Oberseite (Druck flach darauf), Ebene durch (-40,5/130) und (30/127),
# eben bis x 39,9, dann 45°-Fase (saeule_j2_ruecken_fuss.py). Strebe darum 3 mm nach hinten, ganz auf der Ebene.
RS_AUF = (28.0, 38.0)        # Auflage auf dem Fuss (x von..bis); Magnet bei x 33 (Gegenmagnet unter der Haut)
FUSS_OBEN = lambda x: 127.0 - 3.0 / 70.5 * (x - 30.0)                     # Oberseite Fuss-Schale (eben)
_zf = FUSS_OBEN
# 15.12.: Strebe überdeckt die letzten 4° des Bandes ganz (vorher berührte sie das Band nur an dessen Endfläche:
# messerscharfe Kante, Druckprüfung «Splitter»). Umriss: Band innen bei W0 und W0+4°, Strebe, Band aussen bei W0.
_pk = lambda w, rr: (J2[0] + rr * math.cos(math.radians(w)), J2[1] + rr * math.sin(math.radians(w)))
tbm.booleanOperation(band, prisma_xz([_pk(W_BAND[0], R_BAND[0]), _pk(W_BAND[0] + 4.0, R_BAND[0] + 0.2),
                                      (RS_AUF[1], _zf(RS_AUF[1]) + 6.0), (RS_AUF[1], _zf(RS_AUF[1]) + 0.3),
                                      (RS_AUF[0], _zf(RS_AUF[0]) + 0.3), _pk(W_BAND[0], R_BAND[1])], -13.0, 13.0), UNION)
_mx = (RS_AUF[0] + RS_AUF[1]) / 2
# Magnet: Tasche liegt im Druck waagrecht -> Tropfen mit Spitze zur Druck-Oberseite (+y), wie die M3-Löcher (Gutachten R2 RS1)
tbm.booleanOperation(band, tropfen_z(_mx, 0.0, _zf(_mx) - 1.0, _zf(_mx) + 3.5, 3.1, 1), DIFF)
for (hx, z0, z1) in ((JOCH_M[0], JOCH[3], JOCH[3] + 3.0),):
    tbm.booleanOperation(band, tropfen_z(hx, 0.0, z0 - 1, z1, 1.7, 1), DIFF)                 # M3
    tbm.booleanOperation(band, tropfen_z(hx, 0.0, z1, z1 + 40, 3.3, 1), DIFF)                # Senkung für den Kopf
ablegen(G, "Riemenschutz", band, "Anthrazit")

joch = quader(JOCH[0], JOCH[1], -Y_PLATTE, Y_PLATTE, JOCH[2], JOCH[3])
for sg in (1, -1):
    _f = [(JOCH[0] - 1, sg * 29.0, JOCH[3] + 0.01), (JOCH[0] - 1, sg * 36.0, JOCH[3] - 7.0), (JOCH[0] - 1, sg * 36.0, JOCH[3] + 5)]
    tbm.booleanOperation(joch, prisma_yz_x([(y, z) for _, y, z in _f], JOCH[0] - 1, JOCH[1] + 1), DIFF)    # Fase 6 x 6
    la = quader(JOCH_LA[0], JOCH_LA[1], *sorted((sg * 29.0, sg * Y_PLATTE)), JOCH_LA[2], JOCH[2] + 1.0)
    tbm.booleanOperation(joch, la, UNION)
    # Gutachten R2 Klein: Lasche steht 3,5 mm über das Joch (Druck Oberseite unten = waagrechter Überhang) -> 45°-Konsole
    _ys = sorted((sg * 29.0, sg * Y_PLATTE))
    tbm.booleanOperation(joch, prisma_xz([(JOCH[1] - 0.5, JOCH[2] + 1.0), (JOCH_LA[1], JOCH[2] + 1.0),
                                          (JOCH[1] - 0.5, JOCH[2] + 1.0 + JOCH_LA[1] - JOCH[1] + 0.5)], *_ys), UNION)
    tbm.booleanOperation(joch, zyl_y(*JOCH_S, sg * (Y_PLATTE + 1), sg * (Y_PLATTE - 6.0), 2.0), DIFF)     # Einsätze M3
tbm.booleanOperation(joch, tbm.createCylinderOrCone(P(JOCH_M[0], 0, JOCH[3] + 1), 2.0 * MM, P(JOCH_M[0], 0, JOCH[3] - 6), 2.0 * MM), DIFF)
ablegen(G, "Querjoch", joch, "Anthrazit")

# ---------------------------------------------------------------- 8. Räder und Wellen
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
def kegel_y(x, z, y0, r0, y1, r1):
    return tbm.createCylinderOrCone(P(x, y0, z), r0 * MM, P(x, y1, z), r1 * MM)

def zahnkranz_y(c, y0, y1, zz, teil, pld, tiefe, rg):
    """Gedruckter Zahnkranz (wie basis_j1.zahnscheibe), Achse in y."""
    ra = zz * teil / math.pi / 2 - pld
    k = zyl_y(*c, y0, y1, ra)
    rc = ra - tiefe + rg
    for i in range(zz):
        a = 2 * math.pi * i / zz
        tbm.booleanOperation(k, zyl_y(c[0] + rc * math.cos(a), c[1] + rc * math.sin(a), y0 - 1, y1 + 1, rg), DIFF)
    return k, ra

# Doppelrad: unten (Druckbett) Bord GT2, Zahnkranz GT2 Z72, Kegelbord 45°, Bord 3M, Zahnkranz 3M Z16, Kegelbord 45°
dr, ra72 = zahnkranz_y(J2, Y_GT2[0], Y_GT2[1], 72, 2.0, 0.254, 0.75, 0.6)
tbm.booleanOperation(dr, zyl_y(*J2, Y_DR[0], Y_GT2[0] + 0.01, ra72 + 1.5), UNION)
# Gutachten R1 K3: kein äusserer GT2-Bord (Riemen wird axial von aussen aufgeschoben, Führung durch die Borde des Motorritzels)
z16, ra16 = zahnkranz_y(J2, Y_3M[0], Y_3M[1], 16, 3.0, 0.381, 1.17, 0.95)
tbm.booleanOperation(dr, z16, UNION)
tbm.booleanOperation(dr, zyl_y(*J2, Y_GT2[1] - 0.01, Y_3M[0] + 0.01, ra16 + 1.5), UNION)   # R1: verbindet GT2-Kranz und 3M-Bord (früher über den Kegelbord)
tbm.booleanOperation(dr, zyl_y(*J2, Y_3M[1] - 0.01, Y_DR[1], ra16 - 1.2), UNION)   # R1 K3: kein Aussenbord 3M (Führung durch Z80), nur Nabe für die Buchse
tbm.booleanOperation(dr, zyl_y(*J2, Y_DR[0] - 1, Y_DR[0] + 10.0, 8.1), DIFF)                    # 2 x 688 von unten
tbm.booleanOperation(dr, zyl_y(*J2, Y_DR[0] + 9.99, Y_DR[0] + 10.5, 6.6), DIFF)                 # Schulter Aussenring
tbm.booleanOperation(dr, kegel_y(*J2, Y_DR[0] + 10.49, 6.6, Y_DR[0] + 12.9, 4.2), DIFF)          # Kegel statt Decke
tbm.booleanOperation(dr, zyl_y(*J2, Y_DR[0], Y_DR[1] + 1, 4.2), DIFF)                           # Spiel zur Achse
# 03.12. abends (Lastrechnung): die beiden 688 liegen dicht nebeneinander unter dem GT2-Kranz, der 3M-Riemen zieht 17 mm daneben
# -> Kippmoment, äusseres Lager ca. 740 N > C0 570 N. Darum aussen im 3M-Teil eine Gleitbuchse SF-1 0810 (8 x 10 x 10,
# eingeklebt, Bohrung 10,1): Abstützung an beiden Enden. Wand bis zum Zahngrund 3M ca. 1,0 mm (Testteil Z16!).
GLB = (Y_DR[1] - 10.0, Y_DR[1])
tbm.booleanOperation(dr, zyl_y(*J2, GLB[0], Y_DR[1] + 1, 5.05), DIFF)
ablegen(G, "Doppelrad_GT2Z72_3MZ16", dr, "Grau")
_gl = zyl_y(*J2, GLB[0], GLB[1], 5.0)
tbm.booleanOperation(_gl, zyl_y(*J2, GLB[0] - 1, GLB[1] + 1, 4.0), DIFF)
ablegen(G, "Gleitbuchse_SF1_0810", _gl, "Stahl")
for i in range(2):
    l = zyl_y(*J2, Y_DR[0] + 5.0 * i, Y_DR[0] + 5.0 * i + 5.0, 8.0)
    tbm.booleanOperation(l, zyl_y(*J2, Y_DR[0] - 1, Y_DR[1], 4.0), DIFF)
    ablegen(G, "Lager_688ZZ_%d" % (i + 1), l, "Stahl")

# Achse J2: Silberstahl Ø 8 h6, von der linken Nabe bis hinter das Doppelrad
_aj = (-(Y_PLATTE + T_PLATTE + 8.0), Y_DR[1] + 2.7)   # 14.12.: 1 mm kürzer (128 mm), Schale über der Tasche Ø 18 sonst nur 0,94 mm (druckpruefung.py), jetzt ca. 1,9 mm; 1,1 mm hinter der Klemmscheibe. 10.12.: links bis 0,9 hinter die Klemmscheibe auf dem Flansch des Kerns J2 (Nabe L entfällt); R2 W-neu 6: 2,1 mm hinter der Klemmscheibe (Schale innen Ø 18 getascht, Restwand >= 0,9)
_ac = zyl_y(*J2, _aj[0], _aj[1], 4.0)
# 10.12.: Fläche 0,5 tief, 20 lang am linken Ende (von Hand gefeilt) für die D-Bohrung des Kerns J2 (Kassette)
tbm.booleanOperation(_ac, _block(J2, KASSETTE["w_flach"], KASSETTE["flach"], 5.0, -5.0, 5.0, _aj[0] - 1.0, _aj[0] + 20.0), DIFF)
ablegen(G, "Achse_J2_8x%d" % round(_aj[1] - _aj[0]), _ac, "Stahl")
_an = zyl_y(*J2, Y_DR[1] + 0.1, Y_DR[1] + 0.6, 7.0)                           # R1: Anlaufscheibe 8x14x0,5 (Messing/PTFE)
tbm.booleanOperation(_an, zyl_y(*J2, Y_DR[1], Y_DR[1] + 1, 4.0), DIFF)
ablegen(G, "Anlaufscheibe_8x14x0_5", _an, "Stahl")
for nm, yy in (("Klemmscheibe_J2", Y_DR[1] + 0.6), ):
    ks = zyl_y(*J2, yy, yy + 1.0, 8.0)
    tbm.booleanOperation(ks, zyl_y(*J2, yy - 1, yy + 2, 4.0), DIFF)
    ablegen(G, nm, ks, "Stahl")

# Welle Z: D-Welle Ø 8 (Abflachung 0,5), trägt Ritzel 5M Z18 (gekauft) und Scheibe 3M Z80 (gedruckt, D-Bohrung)
def d_bohrung(c, y0, y1, r=4.1, flach=3.6):
    b = zyl_y(*c, y0, y1, r)
    tbm.booleanOperation(b, quader(c[0] - 6, c[0] + 6, y0 - 1, y1 + 1, c[1] - 6, c[1] + flach), INTER)
    return b
# Gutachten R2 K5: kein äusserer Kegelbord mehr; der Bord ist eine lose Bordscheibe (wie bei gekauften Zahnscheiben),
# die nach dem 3M-Riemen mit 3 Blechschrauben 2,2 x 6,5 in den Speichen aufgesetzt wird. 3M wird parallel auf Z16 und
# Z80 geschoben. Axial hält ein Gewindestift M3 x 8 radial auf die D-Fläche, Gewinde in einer Sechskantmutter M3 im
# Mutterschlitz (R4 K7: ein Einsatz liess sich im Fenster nicht einschmelzen). Schlitz axial von aussen, die Bordscheibe deckt ihn.
Y_Z80 = (Y_3M[0] - BORD, Y_3M[1])
Y_WZ_ENDE = Y_3M[1] + 2.9                                  # Wellenende wie bisher (77,4)
BS = dict(t=1.2, r=39.25, r_s=22.5, w=(0.0, 120.0, 240.0), ring=0.6)   # Bordscheibe Ø 78,5 x 1,2, Schrauben r 22,5 in den Speichen (R3: 3,6 mm Wand); Ring 0,6 innen (3 Schichten) = Riemenspiel (R3 W-neu 10, R4)
z80, ra80 = zahnkranz_y(ZW, Y_3M[0], Y_3M[1], 80, 3.0, 0.381, 1.17, 0.95)
tbm.booleanOperation(z80, zyl_y(*ZW, Y_Z80[0], Y_3M[0] + 0.01, R3G + 1.0), UNION)
tbm.booleanOperation(z80, d_bohrung(ZW, Y_Z80[0] - 1, Y_Z80[1] + 1), DIFF)
for i in range(6):        # Gewicht sparen: 6 Fenster (senkrecht gedruckt, kein Überhang)
    a = 2 * math.pi * (i + 0.5) / 6
    q = [(ZW[0] + rr * math.cos(a + d), ZW[1] + rr * math.sin(a + d)) for rr in (14.0, 28.0) for d in (-0.32, 0.32)]
    tbm.booleanOperation(z80, prisma_xz(q, Y_Z80[0] - 1, Y_Z80[1] + 1), DIFF)
_yg80 = (Y_Z80[0] + Y_Z80[1]) / 2
MS = dict(z0=7.2, z1=9.8, b=2.95, y0=_yg80 - 3.35)        # Mutterschlitz M3 (SW 5,5 x 2,4): Wand 3,6 zur D-Fläche (z 3,6), 3,5 zur Fensterkante (z 13,3)
tbm.booleanOperation(z80, quader(ZW[0] - MS["b"], ZW[0] + MS["b"], MS["y0"], Y_Z80[1] + 1, ZW[1] + MS["z0"], ZW[1] + MS["z1"]), DIFF)
tbm.booleanOperation(z80, tropfen_z(ZW[0], _yg80, ZW[1] + 3.0, ZW[1] + 14.5, 1.7, 1), DIFF)    # Gewindestift M3 x 8 bis ins Fenster (Inbus)
_bs_pos = [(ZW[0] + BS["r_s"] * math.cos(math.radians(w)), ZW[1] + BS["r_s"] * math.sin(math.radians(w))) for w in BS["w"]]
for bx, bz in _bs_pos:
    tbm.booleanOperation(z80, zyl_y(bx, bz, Y_Z80[1] - 7.0, Y_Z80[1] + 1, 0.9), DIFF)        # Kernloch Blechschraube 2,2
ablegen(G, "Scheibe_3M_Z80", z80, "Grau")
_yb = Y_Z80[1] + BS["ring"]                                  # Bordfläche 0,5 mm vor der Z80
bsch = zyl_y(*ZW, _yb, _yb + BS["t"], BS["r"])
_ri = zyl_y(*ZW, Y_Z80[1] + 0.02, _yb + 0.01, BS["r_s"] + 4.5)             # Distanzring r 18..27 liegt auf den Speichen
tbm.booleanOperation(_ri, zyl_y(*ZW, Y_Z80[1] - 1, _yb + 1, BS["r_s"] - 4.5), DIFF)
tbm.booleanOperation(bsch, _ri, UNION)
tbm.booleanOperation(bsch, zyl_y(*ZW, Y_Z80[1] - 1, Y_Z80[1] + 3, 6.0), DIFF)               # Mitte frei (Welle, Hand)
for bx, bz in _bs_pos:
    tbm.booleanOperation(bsch, zyl_y(bx, bz, Y_Z80[1] - 1, Y_Z80[1] + 3, 1.3), DIFF)
ablegen(G, "Bordscheibe_Z80", bsch, "Grau")
for i, (bx, bz) in enumerate(_bs_pos):                       # Köpfe der Blechschrauben (Linsenkopf Ø 4 x 1,6)
    ablegen(G, "Blechschraube_2_2_Kopf_%d" % (i + 1), zyl_y(bx, bz, _yb + BS["t"], _yb + BS["t"] + 1.6, 2.0), "Stahl")
Y_WZ = (-(Y_PLATTE + T_PLATTE + 3.2), Y_WZ_ENDE)       # R1: links 2 mm Überstand für die Klemmscheibe (rechts begrenzt die Schale)
wz = zyl_y(*ZW, *Y_WZ, 4.0)
ablegen(G, "Welle_Z_D8x%d" % round(Y_WZ[1] - Y_WZ[0] + 0.5), wz, "Stahl")
for nm, yy in (("Klemmscheibe_WZ_links", -(Y_PLATTE + T_PLATTE) - 1.2),):   # R2: an der Z80 keine Klemmscheiben mehr (Gewindestift)
    ks = zyl_y(*ZW, yy, yy + 1.0, 8.0)
    tbm.booleanOperation(ks, zyl_y(*ZW, yy - 1, yy + 2, 4.0), DIFF)
    ablegen(G, nm, ks, "Stahl")
# Ritzel 5M Z18 (Kaufteil, Bohrung 8, 2 Gewindestifte auf die Abflachung): Zähne |y| <= 12.5 + Borde, Nabe Ø 20 x 8 links
rz = zyl_y(*ZW, Y_5M[0] - BORD, Y_5M[1] + BORD, R5K + 2.0)
tbm.booleanOperation(rz, zyl_y(*ZW, Y_5M[0] - BORD - 8.0, Y_5M[0] - BORD + 0.01, 10.0), UNION)
tbm.booleanOperation(rz, zyl_y(*ZW, -30, 30, 4.0), DIFF)
ablegen(G, "Ritzel_5M_Z18_Kauf", rz, "Stahl")
# Distanzhülsen zwischen Ritzel und Lager-Innenring (gedruckt, Ø 8,3 / 12)
for nm, ya, yb in (("Huelse_WZ_links", -Y_PLATTE, Y_5M[0] - BORD - 8.0), ("Huelse_WZ_rechts", Y_5M[1] + BORD, Y_PLATTE)):
    h = zyl_y(*ZW, ya + 0.1, yb - 0.1, 6.0)
    tbm.booleanOperation(h, zyl_y(*ZW, ya - 1, yb + 1, 4.15), DIFF)
    ablegen(G, nm, h, "Grau")

# ---------------------------------------------------------------- 9. Kabelweg (Platzhalter Bündel Ø 10)
def stab(a, b, r):
    return tbm.createCylinderOrCone(P(*a), r * MM, P(*b), r * MM)
kab = None
for i in range(len(KABEL) - 1):
    t = stab(KABEL[i], KABEL[i + 1], 5.0)
    if kab is None:
        kab = t
    else:
        tbm.booleanOperation(kab, t, UNION)
    if i > 0:
        tbm.booleanOperation(kab, tbm.createSphere(P(*KABEL[i]), 5.0 * MM), UNION)
ablegen(G, "Kabelbuendel_Platzhalter", kab, "Riemen5M")
# Zugentlastung: das Kabelband ist im Schlitz des Kerns (innen) und im Austrittsschlitz der Dose (aussen) gefasst,
# danach liegen die Litzen unter dem Klipsdeckel der Rinne (keine eigenen Kabelbinder-Böcke mehr seit der Uhrfeder)

# (13.12.: Uhrfeder-Kern und Kabelband-Platzhalter entfallen, Kabel verdrillt im Hohlzapfen)

# Boden: Mittelteil |y| <= 24, hinten unter den Füssen breiter (nur oben 4 mm wegen der Schalenkerbe)
# 15.12.2026 (Rücken/Fuss neu, saeule_j2_ruecken_fuss.py): hinten bis x -100,8 (Magnet für die Leiste des Rückens bei
# x -94, Rückenwand innen bei z 104 auf x -101,3 -> 0,5 Luft), vorn bis x 51,25 (Fuss-Innenkeil 45°; M5-Loch (45, ±20)
# behält 3,5 mm Rand)
# 15.12.2026: Mittelteil |y| <= 27,5 statt 24 (24 kam von den Fasen der alten Schalen; die M5-Löcher (45, ±20) hatten
# nur 1,25 mm Rand, Druckprüfung «Stab»). Fuss innen bei |y| 32,6, Rücken seitlich offen.
kb = prisma_xy([(-100.8, -27.5), (51.25, -27.5), (51.25, 27.5), (-100.8, 27.5)], *Z_BODEN)
tbm.booleanOperation(kb, prisma_xy([(-83.0, -(Y_PLATTE + 11.0)), (-41.0, -(Y_PLATTE + 11.0)),
                                    (-41.0, Y_PLATTE + 11.0), (-83.0, Y_PLATTE + 11.0)],
                                   Z_BODEN[1] - 4.0, Z_BODEN[1]), UNION)
# 03.12. abends: Zentrierzapfen Ø 65 als eigener Ring (Boden liegt sonst nicht flach auf dem Bett), 2 mm tief in einer Nut
# des Bodens, eingeklebt; Nut 0,05 mm radial grösser (Haltesitz Toleranztest)
ZR = dict(r_i=29.5, r_a=32.5, nut=2.0)
_nut = tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 1), (ZR["r_a"] + 0.05) * MM, P(0, 0, Z_TELLER + ZR["nut"]), (ZR["r_a"] + 0.05) * MM)
tbm.booleanOperation(_nut, tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 2), (ZR["r_i"] - 0.05) * MM, P(0, 0, Z_TELLER + ZR["nut"] + 1), (ZR["r_i"] - 0.05) * MM), DIFF)
for x, y in M5_SAEULE:
    tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(x, y, Z_TELLER - 1), 2.75 * MM, P(x, y, Z_BODEN[1] + 1), 2.75 * MM), DIFF)
for sgn, s_ in ((1, "R"), (-1, "L")):   # Schrauben M3 x 10 mit Scheibe von unten in die Füsse der Platten (R2: 5,5 mm im Einsatz)
    for xf, ym in FUESSE[s_]:
        tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(xf, sgn * (Y_PLATTE + 5.5 * ym), Z_TELLER - 1), 1.7 * MM,
                                                          P(xf, sgn * (Y_PLATTE + 5.5 * ym), Z_BODEN[1] + 1), 1.7 * MM), DIFF)
# Gutachten R2 W-neu 5: Rippe auf der Leiste (x -81..-73, |y| 24..34,8, 10 hoch) macht die 4-mm-Leiste zum T-Träger;
# 0,2 mm Luft zur Platteninnenseite (Platte L wird seitlich eingeschoben).
for sg in (1, -1):
    tbm.booleanOperation(kb, quader(-81.0, -73.0, *sorted((sg * 23.0, sg * (Y_PLATTE - 0.2))), Z_BODEN[1] - 0.5, Z_BODEN[1] + 10.0), UNION)
# in der Schalenkerbe nichts sichtbar lassen: Boden über z 104 auf das Innere der Schalen V6 beschneiden
_v6 = [o for o in root.allOccurrences if o.component.name == "Schulter_V6"][0]
_H = None
for _b in _v6.bRepBodies:
    if _H is None:
        _H = tbm.copy(_b)
    else:
        tbm.booleanOperation(_H, tbm.copy(_b), UNION)
tbm.booleanOperation(_H, quader(-200, 200, -200, 200, Z_TELLER - 10, Z_TELLER + 1.0), UNION)   # 03.12. abends: +1,0 statt +0,5 (deckungsgleich mit der Unterkante V6 gab innere Flächen)
tbm.booleanOperation(kb, _H, adsk.fusion.BooleanTypes.IntersectionBooleanType)

# Kabelloch Ø 30 in der Bodenmitte (Rinne und Wände werden unten nach dem Zusammenbau geschnitten, siehe 9b)

# ---------------------------------------------------------------- 9b. Kabelrinne mit Klipsdeckel (05.12.)
def _normalen(pts):
    nn = []
    for i in range(len(pts)):
        p0, p1 = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        l = math.hypot(tx, ty)
        nn.append((-ty / l, tx / l))
    return nn


def _streifen(pts, a, b):
    """Vierecke zwischen den Abständen a..b links der Bahn (pts in einer Ebene, 2D)."""
    nn = _normalen(pts)
    q = lambda i, d: (pts[i][0] + d * nn[i][0], pts[i][1] + d * nn[i][1])
    return [[q(i, a), q(i + 1, a), q(i + 1, b), q(i, b)] for i in range(len(pts) - 1)]


def _koerper(quads, f, u0, u1):
    k = None
    for qd in quads:
        t = f(qd, u0, u1)
        if k is None:
            k = t
        else:
            tbm.booleanOperation(k, t, UNION)
    return k


RA = KW_RI + KW_W                       # Aussenkante Wand 7,1
Z_RW = KW_Z + KW_RI + 0.5               # Oberkante Rinnenwand 122
_bb = _bahn_boden()
for sd in (1, -1):
    tbm.booleanOperation(kb, _koerper(_streifen(_bb, sd * KW_RI, sd * RA), prisma_xy, Z_BODEN[1] - 0.5, Z_RW), UNION)
    # Rastrille (15.12.2026: 0,35 tief statt 0,6 -> Wand 1,25 statt 1,0; 1,6 hoch statt 1,0 -> die kleine Decke hat
    # 1,8 mm Platz darunter; z Z_RW-3,4 .. -1,6). Deckelnase dazu 0,3 tief und 1,4 hoch (siehe Deckel).
    tbm.booleanOperation(kb, _koerper(_streifen(_bb, sd * (RA - 0.35), sd * (RA + 1)), prisma_xy, Z_RW - 3.4, Z_RW - 1.6), DIFF)
# 15.12.2026 (Druckprüfung: Splitter 3 mm³ am Rinnenende vor der Platte L): Rille auf den letzten 7 mm (y < -27) weglassen
RILLE_ENDE = quader(-60.0, -33.0, -60.0, -27.0, Z_BODEN[1] - 0.5, Z_RW)
for sd in (1, -1):
    _w = _koerper(_streifen(_bb, sd * KW_RI, sd * RA), prisma_xy, Z_BODEN[1] - 0.5, Z_RW)
    tbm.booleanOperation(_w, tbm.copy(RILLE_ENDE), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    tbm.booleanOperation(kb, _w, UNION)
tbm.booleanOperation(kb, _koerper(_streifen(_bb, -RA, RA), prisma_xy, Z_BODEN[1] - 4.0, Z_BODEN[1]), UNION)    # Boden unter der Rinne
tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 1), KW_LOCH_R * MM, P(0, 0, Z_RW + 3), KW_LOCH_R * MM), DIFF)   # Kabelloch Ø 30
tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(0, 0, Z_BODEN[1] - KW_FASE), KW_LOCH_R * MM, P(0, 0, Z_BODEN[1]),
                                                  (KW_LOCH_R + KW_FASE) * MM), DIFF)                                             # Fase 45° am Lochrand oben
tbm.booleanOperation(kb, tbm.createCylinderOrCone(P(0, 0, Z_BODEN[1] - 0.01), (KW_LOCH_R + KW_FASE) * MM, P(0, 0, Z_RW + 3),
                                                  (KW_LOCH_R + KW_FASE) * MM), DIFF)   # Rinnenwände beginnen erst bei r 19 (sonst hängen sie über der Fase)
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
_kb0 = tbm.copy(kb)
tbm.booleanOperation(kb, _nut, DIFF)
ablegen(G, "Boden", kb, "Anthrazit")
# Ring: unten voller Kreis (in den Teller), oben nur dort in der Nut, wo Boden ist (sonst ragt er in die Fuss-Schale)
zr = tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 6.0), ZR["r_a"] * MM, P(0, 0, Z_TELLER), ZR["r_a"] * MM)
_zo = tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 0.01), ZR["r_a"] * MM, P(0, 0, Z_TELLER + ZR["nut"] - 0.2), ZR["r_a"] * MM)
tbm.booleanOperation(_zo, _kb0, INTER)
tbm.booleanOperation(zr, _zo, UNION)
tbm.booleanOperation(zr, tbm.createCylinderOrCone(P(0, 0, Z_TELLER - 7), ZR["r_i"] * MM, P(0, 0, Z_TELLER + 3), ZR["r_i"] * MM), DIFF)
ablegen(G, "Zentrierring_D65", zr, "Anthrazit")

# Deckel Bodenrinne: Platte 1,6 über den Wänden, Schürzen aussen mit Rastnase (0,5) in die Rille; an der Dose gekürzt
# 15.12.2026 (Druckprüfung: Schürze 1,2 mm gemessen 0,8): Schürzen 1,6 dick (RA + 0,2 .. RA + 1,8)
# Schürzen und Nasen nur auf dem Bahnstück mit Rille und ausserhalb r 21 (Loch r 19): aus einer gekürzten Bahn gebaut,
# damit sie rechtwinklig enden (15.12.: schräg abgeschnittene Enden gaben Splitter in der Druckprüfung)
_ok = [i for i, (x, y) in enumerate(_bb) if math.hypot(x, y) >= 21.0 and not (-60.0 <= x <= -33.0 and y < -27.0)]
assert _ok == list(range(_ok[0], _ok[-1] + 1)), "Bahnstück des Deckels nicht zusammenhängend"
_bd = _bb[_ok[0]:_ok[-1] + 1]
_r1 = math.hypot(*_bd[0])          # das erste Stück der Bahn läuft gerade radial vom Loch weg: Anfang auf r 21,5 vorziehen
_bd = [(_bd[0][0] * 21.5 / _r1, _bd[0][1] * 21.5 / _r1)] + _bd
# Deckelplatte und Schürzen auf der ganzen Bahn bis zur Platte L (dort endet die Bahn genau in -y, Ende achsparallel);
# am Loch beginnen sie gerade bei x = -23,5 (achsparallel; schräge Enden gaben in der Druckprüfung Splitter, 15.12.).
# Die Nasen nur dort, wo der Boden eine Rille hat (_bd).
_bp = [_bd[0]] + _bb[1:]
dk = _koerper(_streifen(_bp, -(RA + 1.8), RA + 1.8), prisma_xy, Z_RW + 0.2, Z_RW + 1.8)
for sd in (1, -1):
    tbm.booleanOperation(dk, _koerper(_streifen(_bp, sd * (RA + 0.2), sd * (RA + 1.8)), prisma_xy, Z_RW - 3.2, Z_RW + 0.3), UNION)
    # Rastnase 0,3 tief (Rille 0,35), 1,4 hoch (Rille 1,8 hoch, z Z_RW-3,4 .. -1,6; 0,2 Spiel oben/unten)
    tbm.booleanOperation(dk, _koerper(_streifen(_bd, sd * (RA - 0.3), sd * (RA + 0.3)), prisma_xy, Z_RW - 3.2, Z_RW - 1.8), UNION)
tbm.booleanOperation(dk, quader(-23.5, 10.0, -40.0, 20.0, Z_RW - 10, Z_RW + 10), DIFF)
# Ecke aussen am Loch (höchster y-Punkt, 70°-Spitze, Druckprüfung «Splitter»): zu einem achsparallelen Klotz auffüllen,
# nur nach aussen (die Innenseite der Schürze bleibt unverändert)
_yt = max(v.y for v in [dk.boundingBox.maxPoint]) / MM
_kl = quader(-27.2, -23.5, -0.5, _yt, Z_RW - 3.2, Z_RW + 1.8)   # endet, wo die Schürzen-Aussenseite y -0,5 erreicht
tbm.booleanOperation(dk, _kl, UNION)
tbm.booleanOperation(dk, tbm.createCylinderOrCone(P(0, 0, Z_BODEN[1]), 19.0 * MM, P(0, 0, Z_RW + 3), 19.0 * MM), DIFF)   # Deckel beginnt bei r 19 (über dem Loch bleibt das Bündel frei)
ablegen(G, "Deckel_Rinne_Boden", dk, "Grau")


def tropfen_y(x, z, y0, y1, r, dx):
    """Loch entlang y, im Druck waagrecht (Kanal liegt mit der x-Seite auf dem Bett): Spitze nach dx."""
    pts = [(x + r * math.cos(2 * math.pi * i / 24), z + r * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    return prisma_xz(pts + [(x + dx * r * 1.414, z)], y0, y1)


# Kanal in der linken Wange (eigenes Druckteil, liegt mit der Seite x = XA auf dem Bett): Ebene x = KW_X, Bogen R 20,
# Seite -x geschlossen, Seite +x offen mit Klipsdeckel; Steg zur Platte mit 2 Laschen M3 (Einsätze in der Platte L)
_bw2 = _bahn_wange()
XA, XB = KW_X - RA, KW_X + KW_RI
kw = _koerper(_streifen(_bw2, -RA, RA), prisma_yz_x, XA, XB)
tbm.booleanOperation(kw, _koerper(_streifen(_bw2, -KW_RI, KW_RI), prisma_yz_x, XA + KW_W, XB + 1), DIFF)
for sd in (1, -1):        # Rastrillen aussen an den Wänden (y/z-Seiten), 1 mm unter der Deckelfläche
    tbm.booleanOperation(kw, _koerper(_streifen(_bw2, sd * (RA - 0.4), sd * (RA + 1)), prisma_yz_x, XB - 3.4, XB - 1.6), DIFF)   # 16.12.: 0,4 tief (Wand 1,2 statt 1,0), 1,8 hoch auf Schichtgrenzen 9,2..11,0 im Druck (Gutachten R1)
_y0 = -(Y_PLATTE + T_PLATTE)
tbm.booleanOperation(kw, prisma_yz_x([(_y0 - 0.2, 124.0), (_y0 - 0.2, 176.0), (-60.0, 176.0), (-60.0, 140.0)], XA, XA + KW_W), UNION)   # Steg
KW_LA = [(-50.3, 172.0, (XA, -44.0, 168.0, 176.0)), (-36.0, 130.0, (XA, -30.0, 126.0, 134.0))]   # Schraube (x, z), Lasche; 10.12.: untere von z 149 auf 130 (Endschalter J2, über dem Klipsdeckel); 16.12.: Laschen 3 mm höher (im Druck), über dem Tropfenloch 3,9 statt 0,9 mm Material
for sx, sz, (lx0, lx1, lz0, lz1) in KW_LA:
    tbm.booleanOperation(kw, quader(lx0, lx1, _y0 - 6.0, _y0 - 0.2, lz0, lz1), UNION)
    tbm.booleanOperation(kw, tropfen_y(sx, sz, _y0 - 7.0, _y0 + 1.0, 1.7, 1), DIFF)
ablegen(G, "Kabelkanal_Wange", kw, "Grau")
dkw = _koerper(_streifen(_bw2, -(RA + 1.4), RA + 1.4), prisma_yz_x, XB + 0.2, XB + 1.8)
for sd in (1, -1):
    tbm.booleanOperation(dkw, _koerper(_streifen(_bw2, sd * (RA + 0.2), sd * (RA + 1.4)), prisma_yz_x, XB - 3.2, XB + 0.3), UNION)   # 16.12.: Schürze bis zur Nase
    tbm.booleanOperation(dkw, _koerper(_streifen(_bw2, sd * (RA - 0.25), sd * (RA + 0.3)), prisma_yz_x, XB - 3.0, XB - 1.8), UNION)   # 16.12.: Nase 0,45 x 1,4 (Rille 0,4 x 1,8, 0,15 / 0,2 Luft)
    tbm.booleanOperation(dkw, _koerper(_streifen(_bw2, sd * (RA - 0.05), sd * (RA + 0.3)), prisma_yz_x, XB - 3.2, XB - 2.99), UNION)   # 16.12. Gutachten R1: Einführstufe 0,2 x 0,2 vorn an der Nase
def _normale(f):
    ok, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
    l = math.sqrt(n.x ** 2 + n.y ** 2 + n.z ** 2)
    return (n.x / l, n.y / l, n.z / l), f.pointOnFace


def hohl(body, t, offen):
    """Innenkörper einer konvexen Hülle: jede ebene Fläche um t nach innen; Flächen mit offen(n) bleiben offen."""
    bb = body.boundingBox
    c = adsk.core.Point3D.create((bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2, (bb.minPoint.z + bb.maxPoint.z) / 2)
    inner = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        c, V(1, 0, 0), V(0, 1, 0), bb.maxPoint.x - bb.minPoint.x + 2, bb.maxPoint.y - bb.minPoint.y + 2, bb.maxPoint.z - bb.minPoint.z + 2))
    S = 100.0                                                       # cm
    for f in body.faces:
        n, p = _normale(f)
        if offen(n):
            continue
        hilf = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        u = (n[1] * hilf[2] - n[2] * hilf[1], n[2] * hilf[0] - n[0] * hilf[2], n[0] * hilf[1] - n[1] * hilf[0])
        lu = math.sqrt(sum(a * a for a in u)); u = tuple(a / lu for a in u)
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        q = adsk.core.Point3D.create(p.x - n[0] * t * MM + n[0] * S / 2, p.y - n[1] * t * MM + n[1] * S / 2, p.z - n[2] * t * MM + n[2] * S / 2)
        for zug in (0.0, 0.002, 0.01):
            try:
                versuch = tbm.copy(inner)
                q2 = adsk.core.Point3D.create(q.x + n[0] * zug, q.y + n[1] * zug, q.z + n[2] * zug)
                tbm.booleanOperation(versuch, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(q2, V(*u), V(*v), S, S, S)), DIFF)
                inner = versuch
                break
            except Exception:
                continue
    return inner



# Deckel unten in die Wangenschale L einpassen (Schale 2 mm + 0,4 mm Luft); sonst ragt er durch die Haut
_v6o = [o for o in root.allOccurrences if o.component.name == "Schulter_V6"][0]
_innen = hohl([b for b in _v6o.bRepBodies if b.name == "Wange_Schale_L"][0], 2.4, lambda n: n[1] > 0.99)
tbm.booleanOperation(_innen, quader(-200, 200, -37.5, 50, 0, 400), UNION)
tbm.booleanOperation(dkw, _innen, adsk.fusion.BooleanTypes.IntersectionBooleanType)
ablegen(G, "Deckel_Kabelkanal_Wange", dkw, "Grau")
BODEN_K = kb
# ---------------------------------------------------------------- Magnete 6 x 3 für die Schalen (05.12.)
# Stellen im CAD gesucht (Zapfen Ø 10 + 1 mm Luft frei von Riemen, Rädern, Motor, Bremse, Kabel, Armscheiben).
# Taschen Ø 6,2, je ein Magnet im Gerüst und einer in der Schale (Polung beim Einkleben prüfen!).
MAG_R, MAG_T = 3.1, 3.2
MAG_WANGE = {"R": [(-71.0, 194.0), (-29.0, 224.0), (31.0, 194.0), (1.0, 158.0)],
             "L": [(-71.0, 194.0), (-29.0, 224.0), (31.0, 194.0), (1.0, 158.0)]}   # (x, z) auf Plattenaussenseite
# 15.12.2026 (Rücken/Fuss neu): Fuss 3 Magnete (48/0 entfällt: Boden vorne kürzer; -36/16 -> -34/16, sonst 0,6 mm Wand
# zur Druckfläche), Rücken 1 Magnet unter seiner Bodenleiste hinten (die alten lagen genau in der Fuge Rücken/Fuss)
MAG_FUSS = [(36.0, 16.0), (36.0, -16.0), (-34.0, 16.0)]                                                 # (x, y) auf dem Boden
MAG_RUECKEN_BODEN = [(-94.0, 0.0)]
MAG_JOCH = [(-80.5, 22.0), (-80.5, -22.0)]                       # (x, y) auf dem Querjoch; Tasche 4,6 tief (Schalenmagnet ragt 1,4 hinein)
_q = {nm: (lst, i) for lst in [l for _, l in _wartend.values()] for i, (nm, _k, _f) in enumerate(lst)}


def _tasche(name, werkzeug):
    lst, i = _q[name]
    nm, k, f = lst[i]
    tbm.booleanOperation(k, werkzeug, DIFF)


for s_, sgn in (("R", 1), ("L", -1)):
    for x, z in MAG_WANGE[s_]:
        y0 = sgn * (Y_PLATTE + T_PLATTE)
        _tasche("Platte_" + s_, tbm.createCylinderOrCone(P(x, y0 - sgn * MAG_T, z), MAG_R * MM, P(x, y0 + sgn * 1.0, z), MAG_R * MM))
for x, y in MAG_FUSS + MAG_RUECKEN_BODEN:
    _tasche("Boden", tbm.createCylinderOrCone(P(x, y, Z_BODEN[1] - MAG_T), MAG_R * MM, P(x, y, Z_BODEN[1] + 1.0), MAG_R * MM))
for x, y in MAG_JOCH:
    _tasche("Querjoch", tbm.createCylinderOrCone(P(x, y, JOCH[3] - 4.6), 3.3 * MM, P(x, y, JOCH[3] + 1.0), 3.3 * MM))

# ---------------------------------------------------------------- Motorkeil (Gutachten R2 W-neu 3)
# Hält die GT2-Spannung formschlüssig: nach dem Spannen von aussen in die Lücke zwischen Zentrierbund Ø 22 und Langloch
# Ø 24 auf der Seite zu J2 stecken. Lücke = 2 - p (p = Motorlage +1 .. -2) -> Satz 1,0 .. 4,0 in 0,5-Schritten.
# Bogen ±22° um die Richtung zu J2 (R3; Schrauben-Senkungen liegen bei ±45°), Kragen 1 mm aussen auf der Platte.
def motorkeil(g, p=None):
    p = 2.0 - g if p is None else p
    c = (MO[0] + U_MO[0] * p, MO[1] + U_MO[1] * p)
    w0 = math.atan2(U_MO[1], U_MO[0])
    def bogen(r0, r1, y0, y1, dw=math.radians(22)):     # R3 W-neu 8: ±22° passt zwischen die GT2-Trums
        k = None
        for i in range(6):
            a0, a1 = w0 - dw + 2 * dw * i / 6, w0 - dw + 2 * dw * (i + 1) / 6
            q = [(c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)) for rr in (r0, r1) for a in (a0, a1)]
            t = prisma_xz(q, y0, y1)
            if k is None:
                k = t
            else:
                tbm.booleanOperation(k, t, UNION)
        return k
    k = bogen(11.1, 11.0 + g + 2.0, Y_PLATTE + 0.3, Y_PLATTE + T_PLATTE + 0.01)
    _w = (MO[0] + U_MO[0] * (MO_VERSATZ + HUB_MOTOR), MO[1] + U_MO[1] * (MO_VERSATZ + HUB_MOTOR))   # Langlochende zu J2
    tbm.booleanOperation(k, zyl_y(*_w, Y_PLATTE, Y_PLATTE + T_PLATTE + 1, 12.0 - 0.1), INTER)      # folgt der Lochwand
    tbm.booleanOperation(k, bogen(11.1, 11.0 + g + 1.5, Y_PLATTE + T_PLATTE, Y_PLATTE + T_PLATTE + 1.0), UNION)
    # R3 W-neu 7: 3 Quetschrippen (0,4 mm) innen auf Höhe des Bundes: nehmen das Spiel der 0,5-mm-Stufen auf (Presssitz)
    for dw in (-14.0, 0.0, 14.0):
        a = w0 + math.radians(dw)
        q = [(c[0] + rr * math.cos(a + d), c[1] + rr * math.sin(a + d)) for rr in (10.7, 11.3) for d in (-0.035, 0.035)]
        tbm.booleanOperation(k, prisma_xz(q, Y_PLATTE + 0.3, Y_PLATTE + 2.8), UNION)
    return k
KEILE = [1.0 + 0.5 * i for i in range(7)]                    # Lücke = 2 - p
ablegen(G, "Motorkeil_2_0", motorkeil(2.0, 0.0), "Grau")

einfuegen()
print("Schieber z %.1f..%.1f, Lasche %.1f..%.1f, Bock %.1f..%.1f, Fenster unten %.1f" % (SB_Z + LA + BOCK + (SB_Z[0] - SB_TIEF,)))
