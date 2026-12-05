"""Echte Schalen der Säule J2 (05.12.2026), aussen genau die freigegebene Form Schulter V6.

Ausführen im Fusion-Python direkt nach saeule_j2.py (gleicher Namensraum: Helfer, Masse, Komponente G).

Teile (PLA weiss, Wand 2 mm, Magnete 6 x 3):
- Schale_Wange_R / _L: Hülle der Wange, innen offen; der Rand sitzt auf dem dunklen Rand der Platte (Platte hat
  an der Innenseite y ±35..37 einen 2-mm-Kragen bis zur Kontur V6 + 1,5, das ist der dunkle Streifen der V6).
  Abnehmen: seitlich (±y). Magnete: Laschen innen über der Plattenaussenseite.
- Schale_Fuss: vorne/unten; hinten und unten offen, wird nach vorne abgezogen. Magnete auf dem Boden.
  Trägt das untere Ende des Riemenschutzes (Magnet).
- Schale_Ruecken: hinten/oben; unten und vorne (hinter dem Fuss) offen. Magnete auf dem Querjoch.
  Wird vor dem Oberarm aufgesetzt (Motor liegt darin).
Die Kerbe zwischen Rücken und Fuss (|y| 29..35, nur von oben in die Tiefe sichtbar) ist unten bis z 128 gefüllt,
weil dort der Kabelweg zur linken Wange durchgeht.
"""
import math

# hohl() und _normale() kommen aus saeule_j2.py (dort für den Kanaldeckel gebraucht)

NAME_SCHALEN = "Saeule_J2_Schalen"
T_SCH = 2.0                                  # Wandstärke
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_SCHALEN:
        root.occurrences.item(i).deleteMe()
KS = komponente(root, NAME_SCHALEN)
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

_v6 = [o for o in root.allOccurrences if o.component.name == "Schulter_V6"][0]
V6 = {b.name: b for b in _v6.bRepBodies}


def schale(env, t, offen):
    k = tbm.copy(env)
    tbm.booleanOperation(k, hohl(env, t, offen), DIFF)
    return k


# ---------------------------------------------------------------- Wangen
WANGEN = {}
for sgn, s_ in ((1, "R"), (-1, "L")):
    env = V6["Wange_Schale_" + s_]
    k = schale(env, T_SCH, lambda n, sg=sgn: n[1] * sg < -0.99)
    WANGEN[s_] = k

# ---------------------------------------------------------------- Säule: Fuss und Rücken (+ Füllung der Kerbe)
env_f = V6["Saeule_Fuss"]
env_r = V6["Saeule_Ruecken"]
fuss = schale(env_f, T_SCH, lambda n: n[2] < -0.99 or n[0] < -0.99)
fuell = quader(-48.0, -30.0, -35.0, 35.0, Z_TELLER + 0.5, 128.0)
tbm.booleanOperation(fuell, tbm.copy(env_f), DIFF)
fuell_i = quader(-46.0, -28.0, -33.0, 33.0, Z_TELLER - 1, 126.0)
r_env = tbm.copy(env_r)
tbm.booleanOperation(r_env, fuell, UNION)
r_inner = hohl(env_r, T_SCH, lambda n: n[2] < -0.99 or n[0] > 0.99)
tbm.booleanOperation(r_inner, fuell_i, UNION)
ruecken = r_env
tbm.booleanOperation(ruecken, r_inner, DIFF)

# Kabeldurchgang zur linken Wange (in der Kerbe, hinter Platte/Wange verdeckt)
tbm.booleanOperation(ruecken, quader(KW_X - RA - 1.0, -37.0, -50.0, -29.0, Z_TELLER - 1, 125.0), DIFF)

def dick(body, d):
    """Körper grob um d (mm) aufgedickt: Vereinigung von 6 verschobenen Kopien (Freischnitt-Werkzeug)."""
    k = tbm.copy(body)
    for v in ((d, 0, 0), (-d, 0, 0), (0, d, 0), (0, -d, 0), (0, 0, d), (0, 0, -d)):
        c = tbm.copy(body)
        m = adsk.core.Matrix3D.create()
        m.translation = V(v[0] * MM, v[1] * MM, v[2] * MM)
        tbm.transform(c, m)
        try:
            tbm.booleanOperation(k, c, UNION)
        except Exception:
            pass
    return k


def ab(nm, werkzeug):
    """SCHALEN[nm] minus Werkzeug; bei Geometriefehler Werkzeug minimal verschieben (0,01..0,03 mm)."""
    for d in (0.0, 0.001, 0.003, -0.002):
        w = tbm.copy(werkzeug)
        if d:
            m = adsk.core.Matrix3D.create()
            m.translation = V(d, d * 0.7, d * 0.4)
            tbm.transform(w, m)
        versuch = tbm.copy(SCHALEN[nm])
        try:
            tbm.booleanOperation(versuch, w, DIFF)
        except Exception:
            continue
        SCHALEN[nm] = versuch
        return
    FEHL.append(nm)


def _b(occname, name):
    o = [o for o in root.allOccurrences if o.component.name == occname][0]
    return [b for b in o.bRepBodies if b.name == name][0]


# ---------------------------------------------------------------- Freischnitt um Platten (+Kragen), Boden, Joch, Teile
FREI = 0.4
FEHL = []
SCHALEN = {"Schale_Wange_R": WANGEN["R"], "Schale_Wange_L": WANGEN["L"], "Schale_Fuss": fuss, "Schale_Ruecken": ruecken}
_pl = {b.name: b for b in G.bRepBodies}
for nm in ("Schale_Fuss", "Schale_Ruecken"):
    for s_, sgn in (("R", 1), ("L", -1)):  # Plattenzone samt Fenster ganz frei, Platten mit Kragen frei
        ab(nm, prisma_xz(einziehen2(um_platte, -FREI), *sorted((sgn * (Y_PLATTE - FREI), sgn * 120.0))))
        ab(nm, dick(_pl["Platte_" + s_], FREI))

_bau = NAME_SAEULE
# Wangen: Rand nicht in die Platte (einziehen2 ist kein exakter Versatz), unten nicht in den J1-Teller (z 103,5)
for s_, sgn in (("R", 1), ("L", -1)):
    ab("Schale_Wange_" + s_, prisma_xz(einziehen2(um_platte, -0.5), *sorted((sgn * (Y_PLATTE - 1), sgn * (Y_PLATTE + T_PLATTE + 0.5)))))
    ab("Schale_Wange_" + s_, quader(-200, 200, -150, 150, Z_TELLER - 20, Z_TELLER + 0.5))
for nm in ("Scheibe_3M_Z80", "Doppelrad_GT2Z72_3MZ16", "Bordscheibe_Z80") + tuple("Blechschraube_2_2_Kopf_%d" % i for i in (1, 2, 3)):
    ab("Schale_Wange_R", dick(_b(NAME_GERUEST, nm), 1.0))
# R3 (05.12.): Bordscheibe und Schraubenköpfe drehen mit der Z80 -> ganzer Drehbereich 1 mm frei (Ring r 19..26, Scheibe r 40,3)
_y1 = _yb + BS["t"]
_rg = tbm.createCylinderOrCone(P(ZW[0], _y1 - 0.1, ZW[1]), (BS["r_s"] + 3.5) * MM, P(ZW[0], _y1 + 1.6 + 1.0, ZW[1]), (BS["r_s"] + 3.5) * MM)
tbm.booleanOperation(_rg, tbm.createCylinderOrCone(P(ZW[0], _y1 - 1, ZW[1]), (BS["r_s"] - 3.5) * MM, P(ZW[0], _y1 + 4, ZW[1]), (BS["r_s"] - 3.5) * MM), DIFF)
ab("Schale_Wange_R", _rg)
ab("Schale_Wange_R", tbm.createCylinderOrCone(P(ZW[0], _yb - 0.5, ZW[1]), (BS["r"] + 1.0) * MM, P(ZW[0], _y1 + 1.0, ZW[1]), (BS["r"] + 1.0) * MM))
# Gutachten R2 W-neu 6: Tasche Ø 18 innen für Klemmscheibe und Ende der J2-Achse (Achse 1,5 mm länger)
ab("Schale_Wange_R", tbm.createCylinderOrCone(P(J2[0], Y_DR[1], J2[1]), 9.0 * MM, P(J2[0], _aj[1] + 0.2, J2[1]), 9.0 * MM))
ab("Schale_Wange_R", dick(_b(_bau, "Riemen_3M_318_15"), 0.5))
# Fuss: hinten unter z 126 offen (dort liegt die Kerbenfüllung des Rückens davor), Boden frei
ab("Schale_Fuss", quader(-60, -30, -50, 50, Z_TELLER - 1, 126.0))
ab("Schale_Fuss", dick(_b(NAME_GERUEST, "Boden"), 0.4))
ab("Schale_Fuss", dick(_b(NAME_GERUEST, "Zentrierring_D65"), 0.4))
# Rücken: Riemenschutz-Leiste, 5M-Ritzel und -Riemen (läuft), Boden, Motor, Bremse frei
ab("Schale_Ruecken", dick(_b(NAME_GERUEST, "Riemenschutz"), 0.6))
ab("Schale_Ruecken", dick(_b(NAME_GERUEST, "Ritzel_5M_Z18_Kauf"), 1.5))
ab("Schale_Ruecken", dick(_b(_bau, "Riemen_5M_410_25"), 1.5))
ab("Schale_Ruecken", dick(_b(NAME_GERUEST, "Boden"), 0.4))
ab("Schale_Ruecken", dick(_b(_bau, "Motor_J2_60"), 3.0))              # Gutachten R1 W7: 3 mm Luft um den warmen Motor
ab("Schale_Ruecken", dick(_b(_bau, "Bremse_Annahme_D40x30"), 3.0))
# 05.12. (Prüfung Motorweg +1 .. -2): Bremse in allen Lagen 0,5 mm frei von der Wangenschale L
for _dp in (-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0):
    _k = dick(_b(_bau, "Bremse_Annahme_D40x30"), 0.5)
    _m = adsk.core.Matrix3D.create(); _m.translation = V(U_MO[0] * _dp * MM, 0, U_MO[1] * _dp * MM)
    tbm.transform(_k, _m)
    ab("Schale_Wange_L", _k)

# Fugen zwischen den Schalen (0,3 mm): Säulenschalen enden an der Wange, Fuss endet vor dem Rücken
for nm in ("Schale_Fuss", "Schale_Ruecken"):
    for s_ in ("R", "L"):
        ab(nm, dick(V6["Wange_Schale_" + s_], 0.3))
ab("Schale_Fuss", quader(-60, -39.7, -50, 50, 120.0, 200))

# ---------------------------------------------------------------- Magnet-Zapfen (Ø 10) mit Tasche Ø 6,2 x 3,2 am Ende
def zyl(p0, p1, r):
    return tbm.createCylinderOrCone(P(*p0), r * MM, P(*p1), r * MM)


def zapfen(nm, env, p0, p1, r, tasche_bis):
    """Zapfen von p0 (Kontaktfläche + 0,4) Richtung p1, innerhalb der Hülle env; Magnettasche von p0 bis tasche_bis."""
    z = zyl(p0, p1, r)
    tbm.booleanOperation(z, tbm.copy(env), INTER)
    versuch = tbm.copy(SCHALEN[nm])
    tbm.booleanOperation(versuch, z, UNION)
    tbm.booleanOperation(versuch, zyl(p0, tasche_bis, MAG_R), DIFF)
    SCHALEN[nm] = versuch


SP = 0.4                                                   # Luft Schale - Gerüst
for s_, sgn in (("R", 1), ("L", -1)):
    y0 = sgn * (Y_PLATTE + T_PLATTE + SP)
    for x, z in MAG_WANGE[s_]:
        zapfen("Schale_Wange_" + s_, V6["Wange_Schale_" + s_], (x, y0, z), (x, sgn * 95.0, z), 5.0, (x, y0 + sgn * MAG_T, z))
for x, y in MAG_FUSS:
    z0 = Z_BODEN[1] + SP
    zapfen("Schale_Fuss", env_f, (x, y, z0), (x, y, 140.0), 5.0, (x, y, z0 + MAG_T))
for x, y in MAG_RUECKEN_BODEN:
    z0 = Z_BODEN[1] + SP
    zapfen("Schale_Ruecken", r_env, (x, y, z0), (x, y, 127.0), 5.0, (x, y, z0 + MAG_T))
for x, y in MAG_JOCH:                                      # Schalenmagnet ragt 1,4 mm in die Jochtasche (zentriert)
    z0 = JOCH[3] + SP
    zapfen("Schale_Ruecken", env_r, (x, y, z0), (x, y, 200.0), 5.0, (x, y, z0 + 1.6))
# Gegenmagnet zum Riemenschutz (x 36 auf der Fuss-Oberseite): Buckel unter der Haut, Tasche bis 2 mm unter aussen
_mx = (RS_AUF[0] + RS_AUF[1]) / 2
_zo = 127.0 + (118.0 - 127.0) * (_mx - 30.0) / 25.0
zapfen("Schale_Fuss", env_f, (_mx, 0.0, _zo - 2.2 - MAG_T), (_mx, 0.0, 140.0), 4.2, (_mx, 0.0, _zo - 2.2))
# die Zapfen dürfen nichts berühren (Werkzeug-Freischnitte nochmals)
ab("Schale_Ruecken", dick(_b(NAME_GERUEST, "Querjoch"), 0.4))
ab("Schale_Ruecken", dick(SCHALEN["Schale_Fuss"], 0.3))

# Sichtprüfung: was die Freischnitte von der äusseren 0,3-mm-Haut wegnehmen, wäre von aussen ein Loch
SICHT = {}
for nm, env, offen in (("Schale_Wange_R", V6["Wange_Schale_R"], lambda n: n[1] < -0.99),
                       ("Schale_Wange_L", V6["Wange_Schale_L"], lambda n: n[1] > 0.99),
                       ("Schale_Fuss", env_f, lambda n: n[2] < -0.99 or n[0] < -0.99),
                       ("Schale_Ruecken", env_r, lambda n: n[2] < -0.99 or n[0] > 0.99)):
    haut = tbm.copy(env)
    tbm.booleanOperation(haut, hohl(env, 0.3, offen), DIFF)
    tbm.booleanOperation(haut, quader(-200, 200, -150, 150, Z_TELLER - 20, Z_TELLER + 1.0), DIFF)   # Unterkante egal
    try:
        tbm.booleanOperation(haut, tbm.copy(SCHALEN[nm]), DIFF)
    except Exception:
        SICHT[nm] = "Prüfung fehlgeschlagen"
        continue
    SICHT[nm] = [(round(l.volume * 1000, 1), [round(v * 10, 1) for v in (l.boundingBox.minPoint.x, l.boundingBox.maxPoint.x,
                  l.boundingBox.minPoint.y, l.boundingBox.maxPoint.y, l.boundingBox.minPoint.z, l.boundingBox.maxPoint.z)])
                 for l in haut.lumps if l.volume * 1000 > 0.5]

def groesster(k):
    """Nur den grössten Teil behalten: Splitter, die die Freischnitte am Plattenrand übrig lassen (liegen unter der Wange)."""
    if k.lumps.count <= 1:
        return k
    return tbm.copy(max(k.lumps, key=lambda l: l.volume))


for nm in list(SCHALEN):
    SCHALEN[nm] = groesster(SCHALEN[nm])
for nm, k in SCHALEN.items():
    ablegen(KS, nm, k, "Weiss")
einfuegen()
for b, nm in zip(list(KS.bRepBodies), list(SCHALEN)):   # Namen gehen beim Einfügen teils verloren ("BodyN")
    b.name = nm
    b.appearance = farbe("Weiss")                         # geht beim Einfügen teils verloren
for o in root.allOccurrences:
    if o.component.name == "Schulter_V6":
        o.isLightBulbOn = False
