"""Prüfung Bauraum Säule J2 (nach saeule_j2_bauraum.py ausführen; NAME_SAEULE wählt die Variante).

1. Kleinster Abstand jedes Bauraum-Teils zur Basis J1 (mm).
2. Schwenkbereich: Oberarm aus dem Gestaltungsmodell V4 um die J2-Achse drehen und Überschneidung
   mit dem Bauraum suchen (Scheibe Z72 und J2-Welle ausgenommen, 5M-Riemen erst ab r 66 um J2,
   weil er die Scheibe im Oberarm-Fuss umschlingt). Ergebnis: erster Winkel mit Berührung.
"""
import math

root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
mm = app.measureManager


def _occ(name):
    for o in root.allOccurrences:
        if o.component.name == name:
            return o


try:
    NAME_SAEULE
except NameError:
    NAME_SAEULE = "Saeule_J2_Bauraum"
sa, ba, oa = _occ(NAME_SAEULE), _occ("Basis_J1"), _occ("Oberarm_J2")
basis = [b for o in [ba] + list(ba.childOccurrences) for b in o.bRepBodies]
ABSTAND = {}
for b in sa.bRepBodies:
    ABSTAND[b.name] = min((round(mm.measureMinimumDistance(b, c).value * 10, 1), c.name) for c in basis)

m = oa.transform2
akt = math.degrees(math.atan2(m.getCell(0, 2), m.getCell(2, 2)))
arm = [tbm.copy(b) for b in oa.bRepBodies]
ziele = []
for b in sa.bRepBodies:
    if b.name in ("Scheibe_5M_Z72_Oberarm", "Welle_J2_Platzhalter"):
        continue
    k = tbm.copy(b)
    if b.name.startswith("Riemen_5M"):
        c = tbm.createCylinderOrCone(adsk.core.Point3D.create(0, -10, 20), 6.6, adsk.core.Point3D.create(0, 10, 20), 6.6)
        tbm.booleanOperation(k, c, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    ziele.append((b.name, k))


def treffer(w):
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(w - akt), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 20))
    namen = set()
    for a in arm:
        ac = tbm.copy(a)
        tbm.transform(ac, t)
        for n, k in ziele:
            x = tbm.copy(k)
            try:
                tbm.booleanOperation(x, ac, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                if x.volume > 0.001:
                    namen.add(n)
            except Exception:
                pass
    return sorted(namen)


GRENZE = {}
for richtung in (-1, 1):
    for w in range(0, 91):
        tr = treffer(richtung * w)
        if tr:
            GRENZE[richtung] = (richtung * w, tr)
            break
    else:
        GRENZE[richtung] = (richtung * 90, ["frei bis 90°"])
(ABSTAND, GRENZE)
