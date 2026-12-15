"""Rücken und Fuss der Säule J2, NEU gebaut 15.12.2026 (ersetzt den Rücken/Fuss-Teil von saeule_j2_schalen.py).

Ausführen im Fusion-Python nach basis_j1.py, arm_gestaltung_v4.py und saeule_j2.py (gleicher Namensraum).

Warum neu: Die alte Bauweise (V6-Hülle mit 8-mm-Seitenfasen aushöhlen, dann Platten, Kerbe, Fugen und Teile mit
verschobenen Kopien herausschneiden) liess an den Seiten immer wieder Klingen, Stäbe und mehrere Körper stehen. Die
Seitenflächen der V6-Hülle bestehen aus vielen um 3..5° schiefen Teilflächen; jede Platte schnitt sie schräg an.

Bauweise neu (Entscheid Nutzer 15.12.: «Seiten gerade, aber Kante oben leicht schräg»):
- Aussenform = V6-Profil in x/z (um_hinten / um_vorn) gerade in y von -Y_S bis +Y_S (Y_S = 0,4 mm vor der
  Platten-Innenseite). Alle Aussenflächen sind eben. Nur die Kanten oben (Flächen mit Normale z > 0,3) bekommen eine
  ebene 45°-Fase FASE x FASE.
- Wand T_SCH überall gleich dick (hohl(): jede ebene Fläche um T_SCH nach innen, auch die Fasen).
- Rücken: unten, vorne und an den SEITEN offen (Seiten liegen hinter den Platten, wie die frühere Kerbe). An den Seiten
  bleibt nur die Fasenwand als Randleiste. Gedruckt auf der Seite (-y unten): jede Schicht ist der gleiche Wandring,
  keine Überhänge; Fenster bekommen ein 45°-Dach in +y.
- Fuss: unten und hinten offen, Seiten geschlossen (sichtbar unter den Wangen). 15.12. abends (Gutachten R1 Note 5,
  Entscheid Nutzer «ganz eben»): Oberseite EINE Ebene (V6-Oberseite bis x 39,9 verlängert, vorne 45°-Fase statt der
  20°-Nase, Nase dadurch bis 3 mm höher als V6), gedruckt flach auf der Oberseite (Aufbau -z), keine Stützen.
- Fenster nur dort, wo ein Teil näher als seine Luft an die Wand kommt: gerader Kasten durch die ganze Wand, 45°-Dach
  in Aufbaurichtung, nahe Fenster zusammengefasst, an offenen Rändern durchgezogen (keine Stege < 5 mm).
- Magnete 6 x 3: Rücken 2 auf dem Querjoch + 1 auf einer Bodenleiste hinten (Boden x -94/0); Fuss 3 auf dem Boden
  + Gegenmagnet Riemenschutz unter der Oberseite. Zapfen mit 45°-Kiel gegen die Aufbaurichtung, Taschen als Tropfen.
"""
import math, os

NAME_RF = "Saeule_J2_Ruecken_Fuss"
T_SCH = 2.0                        # Wand
FASE = 2.5                         # Fase oben an den Seitenkanten (45°)
Y_S = Y_PLATTE - 0.4               # 34,6: Seitenfläche, 0,4 mm vor der Platte
SP = 0.4                           # Luft Schale - Gerüst (Auflageflächen der Magnete)
F_RAND = 0.6                       # Fenster um so viel grösser
STEG_MIN = 5.0                     # kürzere Stege werden nicht stehen gelassen
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
R2 = 1 / math.sqrt(2)

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_RF:
        root.occurrences.item(i).deleteMe()
KRF = komponente(root, NAME_RF)


# ---------------------------------------------------------------- Hilfen
def _kanten(profil):
    """Kanten des konvexen Profils (x, z): Aussennormale (nx, nz), Abstand d (n.p = d)."""
    cx = sum(p[0] for p in profil) / len(profil)
    cz = sum(p[1] for p in profil) / len(profil)
    out = []
    for i in range(len(profil)):
        a, b = profil[i], profil[(i + 1) % len(profil)]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
        if nx * (a[0] - cx) + nz * (a[1] - cz) < 0:
            nx, nz = -nx, -nz
        out.append(((nx, nz), nx * a[0] + nz * a[1]))
    return out


def halbraum_ab(body, n, d):
    """Alles mit n.p > d (mm) wegschneiden (n Einheitsvektor)."""
    S = 100.0
    hilf = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = (n[1] * hilf[2] - n[2] * hilf[1], n[2] * hilf[0] - n[0] * hilf[2], n[0] * hilf[1] - n[1] * hilf[0])
    lu = math.sqrt(sum(a * a for a in u))
    u = tuple(a / lu for a in u)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    q = adsk.core.Point3D.create(n[0] * (d * MM + S / 2), n[1] * (d * MM + S / 2), n[2] * (d * MM + S / 2))
    tbm.booleanOperation(body, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(q, V(*u), V(*v), S, S, S)), DIFF)


def aussen(profil):
    """V6-Profil gerade in y (±Y_S), Kanten oben (Normale z > 0,3) mit ebener 45°-Fase."""
    k = prisma_xz(profil, -Y_S, Y_S)
    for (nx, nz), d in _kanten(profil):
        if nz > 0.3:
            for s in (1, -1):
                halbraum_ab(k, (nx * R2, s * R2, nz * R2), (d + Y_S - FASE) * R2)
    return k


def verdickt(body, d):
    """Körper grob um d aufgedickt (6 verschobene Kopien); NUR zum Finden der Fenster, nie als Schnittwerkzeug."""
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


def dach_kasten(k, auf, dn, flach=False, kd=None, hmax=None):
    """Fenster-Kasten k = [x0, x1, y0, y1, z0, z1] durch die Wand (dünne Richtung dn: 0 x, 1 y, 2 z) mit 45°-Dach in
    Aufbaurichtung auf ('+y' oder '-z'). Das Dach steigt NUR in der Wandebene (15.12. abends, Gutachten: das frühere
    zweite Dach quer zur Wand begrenzte die Höhe, an durchgezogenen Fenstern blieb ein waagrechter Kragarm).
    flach=True: gerade Decke (Brücke, an beiden Enden getragen), z. B. wenn ein Magnetzapfen darüber hängt.
    kd: Fenster vor dem Durchziehen an offenen Kanten; das Walmdach steht über dieser echten Öffnung (sonst sitzt die
    Spitze ausserhalb der Wand und das Dach schneidet bis in den Rand, 15.12.)."""
    x0, x1, y0, y1, z0, z1 = k
    if flach:
        return quader(x0, x1, y0, y1, z0, z1)
    kd = kd or k

    def first(a, b, basis, s):
        """Dachlinie von a nach b über basis, 45°, Höhe höchstens hmax (dann gerade = Brücke zwischen zwei Schrägen)."""
        h = (b - a) / 2 if hmax is None else min((b - a) / 2, max(hmax, 0.0))
        if h <= 0.05:                    # Fenster reicht schon über den Rand hinaus: kein Dach nötig
            return [(a, basis), (b, basis)]
        if h < (b - a) / 2 - 0.01:
            return [(a, basis), (a + h, basis + s * h), (b - h, basis + s * h), (b, basis)]
        return [(a, basis), ((a + b) / 2, basis + s * h), (b, basis)]

    if auf == "+y":
        if dn == 0:      # Wand in der y/z-Ebene: Dach steigt über z
            a, b = max(kd[4], z0), min(kd[5], z1)
            d = [(y, z) for z, y in first(a, b, y1, 1)]
            return prisma_yz_x([(y0, z0), (y1, z0)] + d + [(y1, z1), (y0, z1)], x0, x1)
        a, b = max(kd[0], x0), min(kd[1], x1)
        return prisma_xy([(x0, y0), (x1, y0), (x1, y1)] + first(a, b, y1, 1)[::-1] + [(x0, y1)], z0, z1)
    # auf == "-z": Dach zeigt nach unten (Aufbau von oben nach unten)
    if dn == 0:          # Wand in der y/z-Ebene: Dach über y
        a, b = max(kd[2], y0), min(kd[3], y1)
        return prisma_yz_x([(y0, z1), (y0, z0), (a, z0), ((a + b) / 2, z0 - (b - a) / 2), (b, z0), (y1, z0), (y1, z1)], x0, x1)
    a, b = max(kd[0], x0), min(kd[1], x1)
    return prisma_xz([(x0, z1), (x0, z0), (a, z0), ((a + b) / 2, z0 - (b - a) / 2), (b, z0), (x1, z0), (x1, z1)], y0, y1)


def tropfen(x, y, z0, z1, r, spitze):
    """Zylinder entlang z (Ø 2r) mit 45°-Spitze in Richtung spitze ('+x', '-x', '+y', '-y'): im Druck waagrechte
    Bohrung (Spitze nach oben) oder waagrechter Zapfen (Kiel nach unten)."""
    pts = [(x + r * math.cos(2 * math.pi * i / 32), y + r * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    e = r * math.sqrt(2)
    pts.append({"+x": (x + e, y), "-x": (x - e, y), "+y": (x, y + e), "-y": (x, y - e)}[spitze])
    return prisma_xy(pts, z0, z1)


def bb_mm(b):
    q = b.boundingBox
    return [q.minPoint.x / MM, q.maxPoint.x / MM, q.minPoint.y / MM, q.maxPoint.y / MM, q.minPoint.z / MM, q.maxPoint.z / MM]


LOG = {"Schale_Ruecken": [], "Schale_Fuss": []}


def fenster_suchen(nm, schale, teile, offen):
    """Für jedes Teil: wo es mit seiner Luft die Schale berührt, einen Kasten durch die ganze Wand.
    offen: {Index in (x0, x1, y0, y1, z0, z1): Lage der offenen Kante}."""
    ks = []
    for tn, (b, luft) in teile.items():
        w = verdickt(b, luft)
        try:
            tbm.booleanOperation(w, tbm.copy(schale), INTER)
        except Exception:
            LOG[nm].append(("Prüfung fehlgeschlagen", tn))
            continue
        for l in w.lumps:
            if l.volume * 1000 < 0.05:
                continue
            k = bb_mm(l)
            ext = [k[1] - k[0], k[3] - k[2], k[5] - k[4]]
            dn = ext.index(min(ext))                       # dünne Richtung = quer zur Wand: ganz durch
            k = [k[0] - F_RAND, k[1] + F_RAND, k[2] - F_RAND, k[3] + F_RAND, k[4] - F_RAND, k[5] + F_RAND]
            k[2 * dn] -= 4.0
            k[2 * dn + 1] += 4.0
            ks.append([k, tn, dn, None])
    # nahe Fenster zusammenfassen
    zus = True
    while zus:
        zus = False
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i][0], ks[j][0]
                if all(a[2 * e] - STEG_MIN < b[2 * e + 1] and b[2 * e] - STEG_MIN < a[2 * e + 1] for e in range(3)):
                    k = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5])]
                    vol = lambda q: (q[1] - q[0]) * (q[3] - q[2]) * (q[5] - q[4])
                    ueber = all(a[2 * e] < b[2 * e + 1] and b[2 * e] < a[2 * e + 1] for e in range(3))
                    if not ueber and vol(k) > 1.5 * (vol(a) + vol(b)):   # überlappende immer zusammen (sonst Splitter)
                        continue                   # Zusammenfassen nähme viel Wand dazwischen weg -> getrennt lassen
                    ks[i] = [k, ks[i][1] + "+" + ks[j][1], ks[i][2], None]
                    del ks[j]
                    zus = True
                    break
            if zus:
                break
    # an offenen Kanten durchziehen; das Dach rechnet mit dem Fenster VOR dem Durchziehen (echte Öffnung in der Wand)
    for e in ks:
        e[3] = list(e[0])
    for k, tn, dn, k_d in ks:
        for i_, g in offen.items():
            if i_ % 2 == 0 and k[i_] < g + STEG_MIN:
                k[i_] = g - 20.0
            if i_ % 2 == 1 and k[i_] > g - STEG_MIN:
                k[i_] = g + 20.0
    return ks


def teile_sammeln(ausnahmen, luft_extra=None):
    """Alle Gerüst- und Bauraumteile mit Luft (mm). Platten fehlen absichtlich: Seiten liegen 0,4 mm davor (Bauweise).
    Lagerschieber sitzen in den Platten (Innenseite y ±35): Luft 0,3 (Seite liegt 0,4 davor)."""
    luft = {"Motor_J2_60": 3.0, "Bremse_Annahme_D40x30": 3.0, "Ritzel_5M_Z18": 1.5, "Ritzel_5M_Z18_Kauf": 1.5,
            "Riemen_5M_410_25": 1.5, "Riemenschutz": 0.6, "Lagerschieber_R": 0.3, "Lagerschieber_L": 0.3}
    luft.update(luft_extra or {})
    t = {}
    for o in root.allOccurrences:
        if o.component.name in (NAME_GERUEST, NAME_SAEULE):
            for b in o.bRepBodies:
                if b.name.startswith("Platte_") or b.name in ausnahmen or b.name.endswith("_alt_vor_Trim"):
                    continue
                t[o.component.name + "/" + b.name] = (b, luft.get(b.name, 0.5))
    return t


def zapfen(schale, aus, x, y, z0, z1, r, kiel, tasche):
    """Magnetzapfen r von z0 bis z1 (in der Aussenform aus), 45°-Kiel; Tasche (z_a, z_b, spitze) Ø 6,2."""
    zp = tropfen(x, y, z0, z1, r, kiel)
    tbm.booleanOperation(zp, tbm.copy(aus), INTER)
    tbm.booleanOperation(schale, zp, UNION)
    if tasche:
        tbm.booleanOperation(schale, tropfen(x, y, tasche[0], tasche[1], MAG_R, tasche[2]), DIFF)


# ================================================================ Rücken (Druck: -y unten, Aufbau +y)
AUS_R = aussen(um_hinten)
ruecken = tbm.copy(AUS_R)
tbm.booleanOperation(ruecken, hohl(AUS_R, T_SCH, lambda n: n[2] < -0.99 or n[0] > 0.99 or abs(n[1]) > 0.99), DIFF)
# Boden, Rinnendeckel und Kabel liegen unter der vorderen Unterkante (Deckel bis z 124,3, Wandende bis 124,3 hinunter):
# statt Fenster die Unterkante vorne gerade auf z 124,8 anheben (ebener Schnitt, Wandende bleibt >= 5 mm hoch)
ab_unten = quader(-50.0, -30.0, -60, 60, Z_TELLER - 10, 124.8)
tbm.booleanOperation(ruecken, ab_unten, DIFF)
OHNE_R = ("Boden", "Deckel_Rinne_Boden", "Kabelbuendel_Platzhalter")
KS_R = fenster_suchen("Schale_Ruecken", ruecken, teile_sammeln(OHNE_R),
                      {4: Z_TELLER + 0.5, 1: -40.0, 2: -Y_S, 3: Y_S})
R_ZAPFEN = 5.8                     # Magnetzapfen (Tropfenspitze der Tasche 4,4 -> 1,4 mm Wand; Gutachten R1: r 5 gab 0,62)
for k, tn, dn, kd in KS_R:
    # hängt ein Joch-Magnetzapfen (mit Kiel) über dem Fenster, gerade Decke unter ihm (Gutachten R1: Kiel begann in der Luft)
    _fl = any(k[0] - R_ZAPFEN < x < k[1] + R_ZAPFEN and k[3] - 1.0 < y - R_ZAPFEN * 1.415 < k[3] + (k[1] - k[0]) / 2 + 1.0
              for x, y in MAG_JOCH)
    if _fl:
        k[3] = min(k[3], min(y for x, y in MAG_JOCH if k[0] - R_ZAPFEN < x < k[1] + R_ZAPFEN and y > k[3] - 1.0) - R_ZAPFEN * 1.415 - 0.4)
    # Dach höchstens bis 4 mm unter die Seitenfase (sonst bleibt am Rand nur ein Splitter, 15.12.)
    tbm.booleanOperation(ruecken, dach_kasten(k, "+y", dn, flach=_fl, kd=kd, hmax=Y_S - FASE - 4.0 - k[3]), DIFF)
    LOG["Schale_Ruecken"].append(("Fenster", tn, [round(v, 1) for v in k], "flach" if _fl else "Dach"))
# Vordere Unterkante: nach dem Anheben (z 124,8) lief die Schrägwand unter dem Ritzelfenster als Keil aus (Druckprüfung:
# Wand 0,25 mm, Stäbe). Darum dort eine volle Leiste x -44..-40, z 124,8..132 über die ganze Breite (im Druck 2,5D).
_v = quader(-44.0, -40.0, -Y_S, Y_S, 124.8, 132.0)
tbm.booleanOperation(_v, tbm.copy(AUS_R), INTER)
tbm.booleanOperation(ruecken, _v, UNION)
# Bodenleiste hinten (ganze Breite, im Druck eine Wandscheibe): liegt mit SP Luft auf dem Boden, Magnet bei (-94, 0)
Z_AUF = Z_BODEN[1] + SP
LEISTE = (-87.4, Z_AUF + 5.5)                                    # vordere Kante x, Oberkante z
_l = prisma_xz([(-125.0, Z_AUF), (LEISTE[0], Z_AUF), (LEISTE[0], LEISTE[1]), (-125.0, LEISTE[1])], -Y_S, Y_S)
tbm.booleanOperation(_l, tbm.copy(AUS_R), INTER)
tbm.booleanOperation(ruecken, _l, UNION)
for x, y in MAG_RUECKEN_BODEN:
    tbm.booleanOperation(ruecken, tropfen(x, y, Z_AUF - 1.0, Z_AUF + MAG_T, MAG_R, "+y"), DIFF)
# Querjoch: Zapfen Ø 10 von 0,4 über dem Joch bis in die Decke, Tasche 1,6 tief (Magnet ragt 1,4 in die Jochtasche)
for x, y in MAG_JOCH:
    z0 = JOCH[3] + SP
    zapfen(ruecken, AUS_R, x, y, z0, 200.0, R_ZAPFEN, "-y", (z0 - 1.0, z0 + 1.6, "+y"))

# ================================================================ Fuss (Druck: Oberseite unten, Aufbau -z)
X_F0 = -40.0 + 0.3                                               # Fuge 0,3 zum Rücken (Rücken vorne offen bei x -40)
# Profil: V6-Oberseite als EINE Ebene bis zur 45°-Fase x + z = C_FASE; C_FASE so, dass innen (Wand 2) über der vorderen
# Oberkante des Bodens (51,25 + SP / Z_BODEN + SP) Platz bleibt. Dann die V6-Front bis unten.
C_FASE = 51.25 + SP + Z_BODEN[1] + SP + T_SCH * math.sqrt(2) + 0.1
_xa = (C_FASE - FUSS_OBEN(0.0)) / (1.0 - 3.0 / 70.5)            # Ebene trifft Fase: x + FUSS_OBEN(x) = C_FASE
_fr = ((55.0, 118.0), (60.0, Z_TELLER + 0.5))                    # V6-Front (Gerade)
_t = (C_FASE - _fr[0][0] - _fr[0][1]) / ((_fr[1][0] - _fr[0][0]) + (_fr[1][1] - _fr[0][1]))
_xb, _zb = _fr[0][0] + _t * (_fr[1][0] - _fr[0][0]), _fr[0][1] + _t * (_fr[1][1] - _fr[0][1])
UM_FUSS = [(-40.5, Z_TELLER + 0.5), (-40.5, FUSS_OBEN(-40.5)), (_xa, FUSS_OBEN(_xa)), (_xb, _zb), _fr[1]]
AUS_F = aussen(UM_FUSS)
halbraum_ab(AUS_F, (-1.0, 0.0, 0.0), -X_F0)
fuss = tbm.copy(AUS_F)
INN_F = hohl(AUS_F, T_SCH, lambda n: n[2] < -0.99 or n[0] < -0.99)
tbm.booleanOperation(fuss, INN_F, DIFF)
# Riemenschutz: die Strebe liegt absichtlich 0,3 mm über der Fuss-Oberseite (Magnet) -> Luft 0,2, kein Fenster
KS_F = fenster_suchen("Schale_Fuss", fuss, teile_sammeln((), {"Riemenschutz": 0.2}), {4: Z_TELLER + 0.5, 0: X_F0})
for k, tn, dn, kd in KS_F:
    tbm.booleanOperation(fuss, dach_kasten(k, "-z", dn, kd=kd), DIFF)
    LOG["Schale_Fuss"].append(("Fenster", tn, [round(v, 1) for v in k]))
# Magnetzapfen zum Boden: senkrecht, im Druck wachsen sie von der Oberseite nach oben (keine Überhänge)
for x, y in MAG_FUSS:
    zapfen(fuss, AUS_F, x, y, Z_AUF, 140.0, R_ZAPFEN, "-x", (Z_AUF - 1.0, Z_AUF + MAG_T, "+x"))
# Gegenmagnet Riemenschutz: Buckel unter der Oberseite, Tasche nach unten offen, 3,0 unter aussen (Haut darüber 3,0 - Ebene)
_mx = (RS_AUF[0] + RS_AUF[1]) / 2
_zo = FUSS_OBEN(_mx)
_tt = 3.0
zapfen(fuss, AUS_F, _mx, 0.0, _zo - _tt - MAG_T, 140.0, 6.0, "-x", (_zo - _tt - MAG_T - 1.0, _zo - _tt, "+x"))

SCHALEN_RF = {"Schale_Ruecken": ruecken, "Schale_Fuss": fuss}
LAGE_RF = {"Schale_Ruecken": "-y", "Schale_Fuss": "oben"}     # Fuss: ebene Oberseite aufs Bett

# ---------------------------------------------------------------- Prüfung im CAD: Körper, Abstand zu allen Teilen
PRUEF_RF = {}
for nm, k in SCHALEN_RF.items():
    st = {"Körper": k.lumps.count, "Hüllen": sum(l.shells.count for l in k.lumps), "Volumen cm3": round(k.volume, 1)}
    beruehrt = []
    _alle = dict(teile_sammeln(()))
    _alle.update({"Saeule_J2/" + p_.name: (p_, 0.0) for p_ in G.bRepBodies if p_.name in ("Platte_R", "Platte_L")})
    for tn, (b, luft) in _alle.items():
        c = verdickt(b, 0.25)                      # mindestens 0,25 mm Luft zu jedem Teil
        try:
            tbm.booleanOperation(c, tbm.copy(k), INTER)
            if c.volume * 1000 > 0.01:
                beruehrt.append((tn, round(c.volume * 1000, 2)))
        except Exception:
            beruehrt.append((tn, "Prüfung fehlgeschlagen"))
    st["Kollision"] = beruehrt
    PRUEF_RF[nm] = st

for nm, k in SCHALEN_RF.items():
    ablegen(KRF, nm, k, "Weiss")
einfuegen()
for b, nm in zip(list(KRF.bRepBodies), list(SCHALEN_RF)):
    b.name = nm
    b.appearance = farbe("Weiss")


# ---------------------------------------------------------------- STL-Export in Drucklage (nur wenn EXPORT_RF = True)
def stl_export(ziel=r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Saeule_J2", namen=None):
    os.makedirs(ziel, exist_ok=True)
    for i in range(root.occurrences.count - 1, -1, -1):
        if root.occurrences.item(i).component.name == "_STL_Export_RF":
            root.occurrences.item(i).deleteMe()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "_STL_Export_RF"
    c = occ.component
    quellen = {b.name: b for b in KRF.bRepBodies}
    # 15.12.: Boden (Magnete, Länge, Breite, Rille), Deckel (Nase, Enden) und Riemenschutz (Strebe auf der ebenen
    # Fuss-Oberseite) geändert -> hier mit exportieren (Lage wie saeule_j2_stl.py)
    for nm in ("Boden", "Deckel_Rinne_Boden", "Riemenschutz"):
        quellen[nm] = [b for b in G.bRepBodies if b.name == nm][0]
    lage = dict(LAGE_RF, Boden="-z", Deckel_Rinne_Boden="+z", Riemenschutz="-y")
    bericht = {}
    o = P(0, 0, 0)
    for nm in (namen or list(lage)):
        q = quellen[nm]
        assert q.lumps.count == 1, nm
        k = tbm.copy(q)
        m = adsk.core.Matrix3D.create()
        if lage[nm] == "+z":
            m.setToRotation(math.pi, V(1, 0, 0), o)
        elif lage[nm] == "-y":
            m.setToRotation(math.pi / 2, V(1, 0, 0), o)
        elif lage[nm] == "-x":
            m.setToRotation(-math.pi / 2, V(0, 1, 0), o)
        elif lage[nm] == "oben":          # ebene Oberseite des Fusses (Normale (3/70,5, 0, 1)) genau aufs Bett
            m.setToRotateTo(V(3.0 / 70.5, 0, 1), V(0, 0, -1), V(0, 1, 0))
        tbm.transform(k, m)
        bb = k.boundingBox
        t = adsk.core.Matrix3D.create()
        t.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
        tbm.transform(k, t)
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        c.bRepBodies.add(k, bf)
        bf.finishEdit()
        b = c.bRepBodies.item(c.bRepBodies.count - 1)
        b.name = nm
        opt = design.exportManager.createSTLExportOptions(b, os.path.join(ziel, nm + ".stl"))
        opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opt.isBinaryFormat = True
        design.exportManager.execute(opt)
        bb = b.boundingBox
        bericht[nm] = (b.lumps.count, [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1),
                                       round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], round(q.volume, 1))
    occ.deleteMe()
    return bericht


if globals().get("EXPORT_RF"):
    STL_RF = stl_export(globals().get("EXPORT_ZIEL", r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Saeule_J2"))
