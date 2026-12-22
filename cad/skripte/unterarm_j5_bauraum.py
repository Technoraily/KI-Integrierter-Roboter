"""Vorderer Unterarm mit J5 - BAURAUM V2 (22.12.2026, Platzhalter). Nach unterarm_gehaeuse_j4.py im selben Namensraum.

Unterarm 255 mm (Entscheid Nutzer 22.12.2026). Dreht mit J4 (Achse u). J5-Achse quer (y) bei u 255, Motor mittig.
Antrieb 18,75:1 = GT2 16:80 (Riemen 180) + 3M 16:60 (Riemen 207), Raeder rechts (+y), GT2 innen, 3M aussen.
Hand mit GANZEM Werkzeugwechsler (docs/werkzeugwechsler.md): Flansch O 70 ab 45 mm, Wechsler bis 76,4 mm vor J5.
V1 (Motor aussen bei x 46, u 240) verworfen: Hand traf den Motor bei 68 Grad.
"""
M5, ZW5, U5 = (0.0, 202.3), (27.99, 225.06), 255.0     # wie unterarm_vorn_j5.py (Motor mittig, 22.12.2026)
Y5_GT, Y5_3M = (39.0, 49.0), (53.0, 68.0)              # 2,3 mm weiter aussen als V1: Flansch O 70 laeuft daran vorbei
R_HAND, Y_HAND = 28.0, 22.0


def r5(z, t):
    return z * t / 2 / math.pi


def riemen_q(a, ra, b, rb, y0, y1, d):                 # Riemen als volles Trumfeld (konservativ: Huelle beider Raeder)
    um = huelle_xy(kr(a, ra + d, 40) + kr(b, rb + d, 40))
    return prisma_xz([(x, Z0 + u) for x, u in um], y0, y1)


def _eins(k, *w):
    VER(k, *w)
    return k


def zyl_q(x, u, y0, y1, r):                            # Zylinder quer (y) an der Stelle (x, u)
    return zyl_y(x, Z0 + u, *sorted((y0, y1)), r)


B5 = {
    "Flansch_vorn": zyl_u(0, 0, 174.0, 180.0, 24.0),          # 6 mm, Senkkopf M3; Motor beginnt bei 180,35
    "Motor_J5": quader_u(M5[0] - 21.15, M5[0] + 21.15, -9.0, 25.0, M5[1] - 21.15, M5[1] + 21.15),
    "Ritzel_J5": zyl_q(*M5, 33.0, 50.3, 6.5),
    "Doppelrad_J5_GT2": zyl_q(*ZW5, Y5_GT[0] - 1.7, Y5_GT[1], 27.0),
    "Doppelrad_J5_3M": zyl_q(*ZW5, Y5_GT[1], Y5_3M[1], 8.8),
    "Rad_J5_Z60": zyl_q(0, U5, Y5_3M[0] - 1.5, Y5_3M[1], 30.2),
    "Gabel_R": prisma_xz([(-28, Z0 + 176), (34, Z0 + 176), (34, Z0 + 230), (13, Z0 + 268), (-13, Z0 + 268), (-28, Z0 + 230)], 25.0, 33.0),
    "Gabel_L": prisma_xz([(-24, Z0 + 176), (24, Z0 + 176), (20, Z0 + 240), (13, Z0 + 268), (-13, Z0 + 268), (-20, Z0 + 240)], -33.0, -25.0),
    "Riemen_J5_GT2": riemen_q(M5, r5(16, 2), ZW5, r5(80, 2), *Y5_GT, 1.5),
    "Riemen_J5_3M": riemen_q(ZW5, r5(16, 3), (0.0, U5), r5(60, 3), *Y5_3M, 2.4),
    "Hand": zyl_q(0, U5, -Y_HAND, Y_HAND, 16.0)}
# Handkoerper und Wechsler in Nullstellung; werden um J5 geschwenkt. Kamera nur in der ungünstigsten Lage (J6 90 = zur Radseite)
HAND5 = {"Handkoerper": quader_u(-20, 20, -Y_HAND, Y_HAND, U5, U5 + 45),
         "Flansch_Wechsler": zyl_u(0, 0, U5 + 45, U5 + 76.4, 35.0)}
KAMERA5 = {"Kamera_rechts": _eins(quader_u(-14, 14, 36.5, 40.5, U5 + 56, U5 + 112), quader_u(-14, 14, 36.5, 70.5, U5 + 108, U5 + 112)),
           "Kamera_vorn": _eins(quader_u(36.5, 40.5, -14, 14, U5 + 56, U5 + 112), quader_u(36.5, 70.5, -14, 14, U5 + 108, U5 + 112))}
SCHNITT_FEHLER.clear()
INNEN5 = {}
_l5 = list(B5.items())
for i, (a, ka) in enumerate(_l5):
    for b, kb in _l5[i + 1:]:
        if a.startswith("Doppelrad") and b.startswith("Doppelrad") or "Flansch" in a and "Gabel" in b or {a, b} in (
                {"Ritzel_J5", "Riemen_J5_GT2"}, {"Doppelrad_J5_GT2", "Riemen_J5_GT2"}, {"Doppelrad_J5_3M", "Riemen_J5_3M"}, {"Rad_J5_Z60", "Riemen_J5_3M"}):
            continue
        v = _schnitt(ka, kb, (a, b)) if ka.boundingBox.intersects(kb.boundingBox) else 0.0
        if v > 0.5:
            INNEN5[a + " / " + b] = round(v)
# Schwenk J5: Hand mit Wechsler gegen alles, was am Unterarm fest ist (auch J4-Gehaeuse, J4 = 0/90/180/270 ueber Drehung der Hand)
def schwenk5(koerper, fest):
    aus = {}
    for n, k in koerper.items():
        for vz in (1, -1):
            for w in (*range(0, 97, 8), *range(100, 119, 2)):
                m = adsk.core.Matrix3D.create()
                m.setToRotation(math.radians(vz * w), V(0, 1, 0), P(0, 0, Z0 + U5))
                q = tbm.copy(k)
                tbm.transform(q, m)
                tr = [f for f, g in fest if q.boundingBox.intersects(g.boundingBox) and _schnitt(q, g, (n, f)) > 0.5]
                if tr:
                    aus[(n, vz * w)] = tr
                    break
    return aus


def _abstand(b):                                       # groesster Abstand eines Koerpers von der J4-Achse, an den Kanten abgetastet
    w = 0.0
    for v_ in b.vertices:
        w = max(w, math.hypot(v_.geometry.x / MM, v_.geometry.y / MM))
    for e_ in b.edges:
        ok, t0, t1 = e_.evaluator.getParameterExtents()
        for i_ in range(25):
            ok, q_ = e_.evaluator.getPointAtParameter(t0 + (t1 - t0) * (0.001 + 0.998 * i_ / 24))
            w = max(w, math.hypot(q_.x / MM, q_.y / MM))
    return w


SCHWENK5 = schwenk5({**HAND5, **KAMERA5}, [(n, k) for n, k in B5.items() if n != "Hand"])
UMKREISE5 = {n: round(_abstand(k), 1) for n, k in B5.items()}
UMKREIS5 = max(UMKREISE5.values())
# Hüllzylinder der J4-Drehung gegen Oberarm und Säule, J3 bis zum Anschlag, J2 geneigt
_hz = zyl_u(0, 0, 176.0, 285.0, UMKREIS5 + 2.0)
_fo = [("OA:" + b.name, b) for b in OA.bRepBodies if not b.name.startswith("Pruef_")]
_fs = [(o.component.name + ":" + b.name, b) for o in root.occurrences if o.component.name in ("Saeule_J2", "Schulter_V6", "Basis_fest", "Basis_Schalen") for b in o.component.bRepBodies]
HUELLE5 = {}
for w3 in (-111.0, -100.0, -90.0, 0.0, 90.0, 100.0, 110.0, 120.0, 128.0, 136.0):
    m3 = adsk.core.Matrix3D.create()
    m3.setToRotation(math.radians(w3), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
    q3 = tbm.copy(_hz)
    tbm.transform(q3, m3)
    tr = [n for n, f in _fo if q3.boundingBox.intersects(f.boundingBox) and _schnitt(q3, f, n) > 0.5]
    if tr:
        HUELLE5[("Oberarm", w3)] = tr[:4]
    for w2 in (-52.0, 0.0, 92.0):
        m2 = adsk.core.Matrix3D.create()
        m2.setToRotation(math.radians(w2), V(0, 1, 0), P(J2C[0], 0, J2C[1]))
        q = tbm.copy(q3)
        tbm.transform(q, m2)
        tr = [n for n, f in _fs if q.boundingBox.intersects(f.boundingBox) and _schnitt(q, f, n) > 0.5]
        if tr:
            HUELLE5[("Säule/Basis", w2, w3)] = tr[:3]
ERGEBNIS_J5 = {"innen": INNEN5, "schwenk": SCHWENK5, "umkreis": UMKREISE5, "schnittfehler": SCHNITT_FEHLER, "huelle": HUELLE5}
