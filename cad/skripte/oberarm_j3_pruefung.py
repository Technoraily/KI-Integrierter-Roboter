"""Prüfung Bauraum Oberarm J3 (nach oberarm_j3_bauraum.py ausführen).

1. J2-Schwenk -50..+90° (Schritt 5°): Oberarm-Körper gegen Säule J2, Schulter V6 und Bauraum J2
   (ohne die Teile, die mit dem Oberarm drehen).
2. J3-Schwenk -180..+180° (Schritt 5°): Unterarm-Fuss und -Platzhalter gegen alle Oberarm-Körper (ohne J3-Achse).
Ergebnis: je Paar die Winkel mit Überschneidung (> 1 mm³) und der freie J3-Bereich um 0°.
Optional LUFT (mm): Oberarm-Körper werden vorher um LUFT aufgedickt (grobe Sicherheitsluft, Kugel-Offset).
"""
import math

root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
SCHNITT = adsk.fusion.BooleanTypes.IntersectionBooleanType
MMc = 0.1
try:
    OA_VAR
except NameError:
    OA_VAR = "A"
try:
    LUFT
except NameError:
    LUFT = 0.0


def _occ(name):
    for o in root.allOccurrences:
        if o.component.name == name:
            return o


def _box(b):
    bb = b.boundingBox
    return (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)


def _ueber(a, b, r=0.0):
    return all(a[i] - r <= b[i + 3] and b[i] - r <= a[i + 3] for i in range(3))


def _schnitt(a, b):
    x = tbm.copy(a)
    try:
        tbm.booleanOperation(x, tbm.copy(b), SCHNITT)
        return x.volume * 1000.0          # mm³
    except Exception:
        return 0.0


oa = _occ("Oberarm_J3_Bauraum_" + OA_VAR)
ua = _occ("Unterarm_J3_Bauraum_" + OA_VAR)
m = oa.transform2
W2_IST = math.degrees(math.atan2(m.getCell(0, 2), m.getCell(2, 2)))
OA_K = [(b.name, tbm.copy(b)) for b in oa.bRepBodies]
UA_K = [(b.name, tbm.copy(b)) for b in ua.bRepBodies]
mu = ua.transform2
W3_IST = math.degrees(math.atan2(mu.getCell(0, 2), mu.getCell(2, 2))) - W2_IST

AUS = {"Oberarm_Fuss_Scheibe_R", "Oberarm_Fuss_Scheibe_L", "Scheibe_5M_Z72_Oberarm", "Welle_J2_Platzhalter"}
FEST = []
for n in ("Saeule_J2", "Schulter_V6", "Saeule_J2_Bauraum_gefaltet_mitte50"):
    o = _occ(n)
    if o:
        FEST += [(b.name, tbm.copy(b)) for b in o.bRepBodies if b.name not in AUS]
FEST_BOX = [(n, k, _box(k)) for n, k in FEST]

# ---------------------------------------------------------------- 1. J2-Schwenk
J2_KOLL = {}
for w in range(-50, 91, 5):
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(w - W2_IST), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 20.0))
    for n, k in OA_K:
        kc = tbm.copy(k)
        tbm.transform(kc, t)
        bk = _box(kc)
        for fn, fk, fb in FEST_BOX:
            if not _ueber(bk, fb, LUFT * MMc):
                continue
            v = _schnitt(kc, fk)
            if v > 1.0:
                J2_KOLL.setdefault((n, fn), []).append((w, round(v)))
J2_ERG = {"%s / %s" % p: (min(x[0] for x in v), max(x[0] for x in v), max(x[1] for x in v)) for p, v in J2_KOLL.items()}

# ---------------------------------------------------------------- 2. J3-Schwenk (im Oberarm-Rahmen, J3 bei W2_IST)
c3 = oa.transform2.copy()
p3 = adsk.core.Point3D.create(0, 0, 40.0)        # J3 im Oberarm-Bauteil (x 0, z 400 mm)
p3.transformBy(c3)
achse = adsk.core.Vector3D.create(0, 1, 0)
J3_KOLL = {}
OA_OHNE = [(n, k, _box(k)) for n, k in OA_K if n not in ("Achse_J3_8",)]
for psi in range(-180, 181, 5):
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(psi - W3_IST), achse, p3)
    for n, k in UA_K:
        kc = tbm.copy(k)
        tbm.transform(kc, t)
        bk = _box(kc)
        for on, ok, ob in OA_OHNE:
            if not _ueber(bk, ob):
                continue
            v = _schnitt(kc, ok)
            if v > 1.0:
                J3_KOLL.setdefault((n, on), []).append(psi)
frei_plus = next((p for p in range(0, 181, 5) if any(p in v for v in J3_KOLL.values())), 999)
frei_minus = next((p for p in range(0, -181, -5) if any(p in v for v in J3_KOLL.values())), -999)
J3_ERG = {"%s / %s" % p: sorted(v) for p, v in J3_KOLL.items()}
ERGEBNIS = {"W2_ist": round(W2_IST, 1), "W3_ist": round(W3_IST, 1), "J2_Kollisionen": J2_ERG,
 "J3_erste_Kollision_plus": frei_plus, "J3_erste_Kollision_minus": frei_minus,
 "J3_Kollisionen": {k: (v[0], v[-1], len(v)) for k, v in J3_ERG.items()}}
