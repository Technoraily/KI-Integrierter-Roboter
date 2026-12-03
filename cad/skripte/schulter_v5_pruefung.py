"""Prüfung Gestaltung Schulter V5 (nach schulter_v5_gestaltung.py ausführen).

1. Mechanik in der Schale: Anteil jedes Bauraum-Teils innerhalb der Schalen (100 = ganz innen).
2. Oberarm (Gestaltung V4) von -50° bis +90° gegen alle V5-Körper.
3. Kleinster Abstand der V5-Körper zum festen Unterbau (Basis ohne den drehenden Teller).
4. Wanddicke: kleinster Abstand Teil -> Schalenoberfläche wird nicht gerechnet (Gestaltung).
"""
import math

root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
mm = app.measureManager
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
SCHNITT = adsk.fusion.BooleanTypes.IntersectionBooleanType


def _occ(name):
    for o in root.allOccurrences:
        if o.component.name == name:
            return o


try:
    NAME_SCHULTER
except NameError:
    NAME_SCHULTER = "Schulter_V5"
v5 = _occ(NAME_SCHULTER)
sa = _occ(NAME_SAEULE)
schalen = [b for b in v5.bRepBodies]
huelle = tbm.copy(schalen[0])
for b in schalen[1:]:
    tbm.booleanOperation(huelle, tbm.copy(b), UNION)

INNEN = {}
for b in sa.bRepBodies:
    x = tbm.copy(b)
    try:
        tbm.booleanOperation(x, tbm.copy(huelle), SCHNITT)
        INNEN[b.name] = round(x.volume / b.volume * 100)
    except Exception:
        INNEN[b.name] = 0

oa = _occ("Oberarm_J2")
m = oa.transform2
akt = math.degrees(math.atan2(m.getCell(0, 2), m.getCell(2, 2)))
arm = [tbm.copy(b) for b in oa.bRepBodies]
ARM = {}
for w in range(-50, 91, 5):
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(w - akt), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 20))
    for a in arm:
        ac = tbm.copy(a)
        tbm.transform(ac, t)
        for s in schalen:
            x = tbm.copy(s)
            try:
                tbm.booleanOperation(x, ac, SCHNITT)
                if x.volume > 0.001:
                    ARM.setdefault(s.name, []).append(w)
            except Exception:
                pass
ARM = {n: (min(v), max(v)) for n, v in ARM.items()}

ba = _occ("Basis_J1")
fest = [b for o in [ba] + list(ba.childOccurrences) for b in o.bRepBodies if b.name != "Nabe_Drehteller"]
UNTERBAU = {s.name: min((round(mm.measureMinimumDistance(s, c).value * 10, 1), c.name) for c in fest) for s in schalen}
(INNEN, ARM, UNTERBAU)
