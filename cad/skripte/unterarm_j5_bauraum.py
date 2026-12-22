"""NICHT VERWENDEN: Handprüfung ohne Werkzeugflansch; mit Ø 70 bei 60 mm schwenkt J5 nur bis 68° (gerechnet 22.12.2026).

Vorderer Unterarm mit J5 - BAURAUM (22.12.2026, Platzhalter). Nach unterarm_gehaeuse_j4.py im selben Namensraum.

Dreht mit J4 (Achse u). J5-Achse quer (y) bei u 240. Antrieb 16,88:1 = GT2 16:72 (Riemen 250) + 3M 16:60 (Riemen 207),
Doppelrad der Säule zum dritten Mal. Räder rechts (+y) neben der Gabelplatte R: GT2 innen, 3M aussen. Platte R (|y| 25..33) trägt Motor, Zwischenwelle, J5-Lager.
Verworfen: 3M innen / GT2 aussen, Motor aussen (Umkreis um J4 94,5 mm statt ca. 73).
"""
M5, ZW5, U5 = (46.4, 199.9), (-31.4, 213.7), 240.0
Y5_GT, Y5_3M = (36.7, 46.7), (50.7, 65.7)
R_HAND, Y_HAND = 28.0, 22.0


def zyl_q(x, u, y0, y1, r):                            # Zylinder quer (y) an der Stelle (x, u)
    return zyl_y(x, Z0 + u, *sorted((y0, y1)), r)


B5 = {
    "Flansch_vorn": zyl_u(0, 0, 174.0, 182.0, 24.0),
    "Motor_J5": quader_u(M5[0] - 21.15, M5[0] + 21.15, -9.0, 25.0, M5[1] - 21.15, M5[1] + 21.15),
    "Ritzel_J5": zyl_q(*M5, 33.0, 48.0, 6.5),
    "Doppelrad_J5_GT2": zyl_q(*ZW5, Y5_GT[0] - 1.7, Y5_GT[1], 24.5),
    "Doppelrad_J5_3M": zyl_q(*ZW5, Y5_GT[1], Y5_3M[1], 8.8),
    "Rad_J5_Z60": zyl_q(0, U5, Y5_3M[0] - 1.5, Y5_3M[1], 30.2),
    "Gabel_R": prisma_xz([(-42, Z0 + 180), (67, Z0 + 180), (67, Z0 + 221), (14, Z0 + 256), (-14, Z0 + 256), (-42, Z0 + 230)], 25.0, 33.0),
    "Gabel_L": prisma_xz([(-24, Z0 + 176), (24, Z0 + 176), (20, Z0 + 240), (12, Z0 + 256), (-12, Z0 + 256), (-20, Z0 + 240)], -33.0, -25.0),
    "Hand": zyl_q(0, U5, -Y_HAND, Y_HAND, R_HAND)}
INNEN5 = {}
_l5 = list(B5.items())
for i, (a, ka) in enumerate(_l5):
    for b, kb in _l5[i + 1:]:
        if a.startswith("Doppelrad") and b.startswith("Doppelrad") or "Flansch" in a and "Gabel" in b:
            continue
        v = _schnitt(ka, kb, (a, b)) if ka.boundingBox.intersects(kb.boundingBox) else 0.0
        if v > 0.5:
            INNEN5[a + " / " + b] = round(v)
UMKREIS5 = round(max(math.hypot(M5[0] + 21.15, 25.0), math.hypot(67, 33), math.hypot(ZW5[0] - 24.5, Y5_GT[1]), math.hypot(30.2, Y5_3M[1])), 1)
# Hüllzylinder der J4-Drehung gegen Oberarm und Säule, J3 bis zum Anschlag, J2 geneigt
_hz = zyl_u(0, 0, 176.0, 262.0, UMKREIS5 + 2.0)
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
ERGEBNIS_J5 = {"innen": INNEN5, "umkreis": UMKREIS5, "huelle": HUELLE5}
