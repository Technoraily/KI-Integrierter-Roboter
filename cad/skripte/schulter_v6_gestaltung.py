"""Gestaltung Schulter V6 (04.12.2026): Motor liegend in der Mitte, Bremse in der linken Wange.

Mechanik: saeule_j2_bauraum.py, Variante "gefaltet_mitte50" (Welle Z 50° hinter J2, Motor (-104, 149)
quer zwischen den Wangen, GT2 326 / 3M 318 / 5M 410, 72:1, Arm -50°..+90°).
Formsprache: nur Bausteine aus arm_gestaltung_v4.py (edelstein_beide, edelstein_seite, kreis2, Kernplatte).
Beide Wangen gleich (rechts Riemen, links Bremse), alles auf dem drehenden Teller.
Ausführen im Fusion-Python nach basis_j1.py und arm_gestaltung_v4.py.
"""
import math

VARIANTE = "gefaltet_mitte50"
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\saeule_j2_bauraum.py", encoding="utf-8").read())

NAME_SCHULTER = "Schulter_V6"
WAND = 2.0
Y_IN = Y_WANGE + 1.0                                   # Innenfläche der Wangen (37)
Y_AUS = 79.0          # freigegeben 76,5 + 2,5 mm für die tragende Platte 8 mm (Entscheid Nutzer 04.12.)
T_KERN = 2.0                                           # Oberarm-Fuss reicht bis y 34


def ring(cx, cz, r_in, n=8):
    """Vieleck mit flacher Unterseite und Inkreis r_in."""
    r = r_in / math.cos(math.pi / n)
    return [(cx + r * math.cos(math.pi / n + 2 * math.pi * i / n), cz + r * math.sin(math.pi / n + 2 * math.pi * i / n))
            for i in range(n)]


def wange_schale(comp, name, umriss, y0, t, richtung, grat=2.5):
    """wie edelstein_seite (V4), aber die Fase zieht unten nicht ein: die Unterkante bleibt senkrecht,
    weil das Rad Z80 nur 5 mm über dem Teller läuft (sonst schneidet die Fase das Rad an)."""
    zu = min(b for _, b in umriss) + 0.5
    pts = [(a, y0, b) for a, b in umriss]
    pts += [(a, y0 + richtung * 0.4 * t, b) for a, b in umriss]
    pts += [(a, y0 + richtung * t, max(b, zu)) for a, b in einziehen2(umriss, 0.5 * t)]
    pts += [(a, y0 + richtung * t, zu) for a, b in umriss if b < zu + 25.0]          # Unterkante aussen
    pts += [(a, y0 + richtung * (t + grat), b) for a, b in _grat_punkte(umriss)]
    return netz(comp, name, pts)


for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name in (NAME_SCHULTER, "Schulter_V5", "Schulter_Deckel"):
        root.occurrences.item(i).deleteMe()
K = komponente(root, NAME_SCHULTER)

# ---------------------------------------------------------------- Säule zwischen den Wangen (2 konvexe Teile)
# Hinten: über Motor (x -125..-83, z 128..170) und Ritzel Z18; Unterseite hinten schräg (schwebt über dem
# J1-Kasten, lehnt sich nicht daran an). Oben ausserhalb r 64 um J2 (Oberarm-Fuss).
# Variante B 04.12.: Rücken über Querjoch erhöht (-92/191, -70/190); vorher (-84/179)
um_hinten = [(-104.0, Z_TELLER + 0.5), (-131.0, 134.0), (-131.0, 170.0), (-121.0, 179.0), (-92.0, 191.0), (-70.0, 190.0),
             (-52.0, 162.0), (-40.0, 130.0), (-40.0, Z_TELLER + 0.5)]
um_vorn = [(-40.5, Z_TELLER + 0.5), (-40.5, 130.0), (30.0, 127.0), (55.0, 118.0), (60.0, Z_TELLER + 0.5)]
edelstein_beide(K, "Saeule_Ruecken", um_hinten, Y_IN, 8.0, 2.5)
edelstein_beide(K, "Saeule_Fuss", um_vorn, Y_IN, 8.0, 2.5)

# ---------------------------------------------------------------- Wangen: gleicher Umriss beidseitig
um_w = kreis2(*J2, 42.0, 12, 0.0) + ring(*ZW, R3G + 1.0 + 1.3 + WAND + 3.0) + ring(*MO, R_BREMSE + 1.5 + WAND)
# 05.12. (Entscheid Nutzer): schräge Fläche oben hinten an beiden Wangen 2 mm nach aussen (weniger abgeschrägt),
# sonst liegen Z80 und 3M-Riemen nur 0,6..0,7 mm unter der Haut und eine 2-mm-Schale passt nicht.
EBENE_SCHIEBEN = {"Wange_Schale_R": [((-0.5737, 0.4914, 0.6553), 2.0)],
                  "Wange_Schale_L": [((-0.5737, -0.4914, 0.6553), 2.0)]}
for sgn, s_ in ((1, "R"), (-1, "L")):
    kern = [(x, sgn * (Y_IN - T_KERN), z) for x, z in einziehen2(um_w, -1.5)]
    kern += [(x, sgn * Y_IN, z) for x, z in einziehen2(um_w, -1.5)]
    netz(K, "Wange_Kern_" + s_, kern, "Anthrazit")
    wange_schale(K, "Wange_Schale_" + s_, um_w, sgn * Y_IN, Y_AUS - Y_IN, sgn, 2.5)
# ---------------------------------------------------------------- Oberarm-Fuss und Riemenschutz (04.12.)
# Die 5M-Scheibe Z72 (Ø 114,6, ohne Bord; Riemen von den Borden des Z18 geführt) dreht mit dem Arm.
# Seitenscheiben (dunkel, drehen mit): 24-Eck, Inkreis 62 (Ecken 62,5), Freiraum der Säule um J2: r 64,4.
# Riemenschutz (dunkel, fest): Band r 60,3..62 zwischen den Scheiben (y ±13), über der Umschlingung des Riemens,
# gehalten unten vorn auf dem Säulenfuss und oben hinten über eine Leiste aussen am oberen Riementrum.
# Der Oberarm greift wie eine Gabel an die Scheiben (in der Mitte erst ab r 63).
R_FUSS, R_BAND = (62.0, 62.5), (61.3, 62.8)   # Band 1,5 dick, ca. 1,9 mm Luft zum Riemen (04.12.)
# Parkanschlag: Stift fest in den Platten bei Polarwinkel phi (Grad, atan2(z - z_J2, x)), Radius r um J2.
# Anschläge (Stiftmitte am Nutende): hinten J2 = -47° (Parkplatz, Software-Grenze -45°), vorn +92° (Grenze +90°).
PARK = dict(r=46.0, phi=210.0, hinten=-47.0, vorn=92.0, tiefe=6.5)
_oa = [o for o in root.allOccurrences if o.component.name == "Oberarm_J2"][0]
_m = _oa.transform2
AKT_J2 = math.degrees(math.atan2(_m.getCell(0, 2), _m.getCell(2, 2)))     # Lage des Arms im Modell
_a0, _a1 = PARK["phi"] + PARK["hinten"] - AKT_J2, PARK["phi"] + PARK["vorn"] - AKT_J2
_PARK_W = [_a0 + (_a1 - _a0) * i / 28 for i in range(29)]
for sgn, s_ in ((1, "R"), (-1, "L")):
    um = [(J2[0] + R_FUSS[1] * math.cos(math.pi / 24 + i * math.pi / 12),
           J2[1] + R_FUSS[1] * math.sin(math.pi / 24 + i * math.pi / 12)) for i in range(24)]
    pts = [(x, sgn * 14.0, z) for x, z in um] + [(x, sgn * 31.0, z) for x, z in um]
    pts += [(x, sgn * 33.0, z) for x, z in einziehen2(um, 3.0)]
    _sch = netz(K, "Oberarm_Fuss_Scheibe_" + s_, pts, "Anthrazit")
    # Parkanschlag (04.12.): Bogennut aussen in der Scheibe, Stift M5 mit Gummiring in der Platte (saeule_j2.py)
    for _i in range(len(_PARK_W) - 1):
        _w0, _w1 = math.radians(_PARK_W[_i]), math.radians(_PARK_W[_i + 1])
        _q = [(J2[0] + rr * math.cos(w), J2[1] + rr * math.sin(w)) for rr in (PARK["r"] - 5, PARK["r"] + 5) for w in (_w0, _w1)]
        tbm.booleanOperation(_sch, prisma_xz(_q, sgn * (33.0 - PARK["tiefe"]) if sgn > 0 else -34.0,
                                             34.0 if sgn > 0 else -(33.0 - PARK["tiefe"])), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    for _w in (_PARK_W[0], _PARK_W[-1]):
        _c = (J2[0] + PARK["r"] * math.cos(math.radians(_w)), J2[1] + PARK["r"] * math.sin(math.radians(_w)))
        tbm.booleanOperation(_sch, zyl_y(*_c, sgn * (33.0 - PARK["tiefe"]), sgn * 34.0, 5.0), adsk.fusion.BooleanTypes.DifferenceBooleanType)

_th = math.atan2(ZW[1] - J2[1], ZW[0] - J2[0])
_a = math.acos((R5G + 2.0 - (R5K + 2.0)) / C3)
W_BAND = (math.degrees(_th + _a) + 6.0, math.degrees(_th - _a) + 360.0 - 6.0)      # ca. -76° .. 156°
n_seg = 24
for i in range(n_seg):
    w0 = math.radians(W_BAND[0] + (W_BAND[1] - W_BAND[0]) * i / n_seg)
    w1 = math.radians(W_BAND[0] + (W_BAND[1] - W_BAND[0]) * (i + 1) / n_seg)
    q = [(J2[0] + rr * math.cos(w), J2[1] + rr * math.sin(w)) for rr in R_BAND for w in (w0, w1)]
    netz(K, "Riemenschutz_%02d" % i, [(x, yy, z) for x, z in q for yy in (-13.0, 13.0)], "Anthrazit")
# Halter unten vorn: vom Bandende senkrecht auf den Säulenfuss (Oberseite z 127..130)
_wu = math.radians(W_BAND[0])
_pu = (J2[0] + R_BAND[1] * math.cos(_wu), J2[1] + R_BAND[1] * math.sin(_wu))
netz(K, "Riemenschutz_Halter_unten", [(x, yy, z) for x, z in ((_pu[0], _pu[1]), (_pu[0] + 8, _pu[1] + 1),
     (_pu[0] + 8, 126.0), (_pu[0] - 2, 126.0)) for yy in (-13.0, 13.0)], "Anthrazit")
# Halter oben hinten: Leiste 4 mm aussen am oberen Riementrum, vom Bandende hinunter in den Säulenrücken
_pt = (J2[0] + (R5G + 2.0) * math.cos(_th - _a), J2[1] + (R5G + 2.0) * math.sin(_th - _a))      # Tangentenpunkt gross (oberes Trum)
_qt = (ZW[0] + (R5K + 2.0) * math.cos(_th - _a), ZW[1] + (R5K + 2.0) * math.sin(_th - _a))      # Tangentenpunkt klein
_wo = math.radians(W_BAND[1])
_po = (J2[0] + R_BAND[1] * math.cos(_wo), J2[1] + R_BAND[1] * math.sin(_wo))
_n = (math.cos(_th - _a), math.sin(_th - _a))                                       # nach aussen (vom Trum weg)
_l = [(_pt[0] + _n[0] * d0 + (_qt[0] - _pt[0]) * t, _pt[1] + _n[1] * d0 + (_qt[1] - _pt[1]) * t)
      for d0 in (2.5, 6.5) for t in (0.0, 0.55)]
netz(K, "Riemenschutz_Halter_oben", [(x, yy, z) for x, z in _l + [_po, (_po[0] + _n[0] * 4, _po[1] + _n[1] * 4)]
     for yy in (-13.0, 13.0)], "Anthrazit")
einfuegen()

# ---------------------------------------------------------------- Anzeige
for o in root.allOccurrences:
    if o.component.name == "Drehteil_J1":
        for b in o.bRepBodies:
            b.isLightBulbOn = b.name not in ("Schulterhaube", "Wange_L", "Wange_R")
    if o.component.name == "Wangen_Form":
        o.isLightBulbOn = False
for o in root.occurrences:
    if o.component.name.startswith("Saeule_J2"):
        o.isLightBulbOn = False
print("Wangen y ±%.1f (+Grat 2,5), hinten bis x %.1f" % (Y_AUS, min(p[0] for p in um_hinten + um_w)))
