"""Prüfung tragendes Gerüst Säule J2 gegen die Hülle Schulter V6 (nach saeule_j2.py ausführen).

AUSSEN: Teile des Gerüsts ausserhalb der Schalen (über dem Teller), mm³ und Lage.
KOLLISION: Überschneidungen Gerüst <-> Bauraum-Mechanik und Gerüst <-> Basis (mm³).
"""
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
B = adsk.fusion.BooleanTypes


def _occ(name):
    for o in root.allOccurrences:
        if o.component.name == name:
            return o


ger, hue, bau, bas = _occ("Saeule_J2"), _occ("Schulter_V6"), _occ(NAME_SAEULE), _occ("Basis_J1")
H = None
for b in hue.bRepBodies:
    if H is None:
        H = tbm.copy(b)
    else:
        tbm.booleanOperation(H, tbm.copy(b), B.UnionBooleanType)
unten = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(adsk.core.Point3D.create(0, 0, (Z_TELLER - 50) * 0.1),
                      adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), 60, 60, 10))


def box(k):
    bb = k.boundingBox
    return [round(v * 10, 1) for v in (bb.minPoint.x, bb.maxPoint.x, bb.minPoint.y, bb.maxPoint.y, bb.minPoint.z, bb.maxPoint.z)]


AUSSEN, KOLLISION = {}, []
for g in ger.bRepBodies:
    x = tbm.copy(g)
    tbm.booleanOperation(x, tbm.copy(H), B.DifferenceBooleanType)
    tbm.booleanOperation(x, tbm.copy(unten), B.DifferenceBooleanType)
    if x.volume > 1e-4:
        AUSSEN[g.name] = [(round(l.volume * 1000), box(l)) for l in x.lumps if l.volume > 1e-5]
    andere = list(bau.bRepBodies) + [b for o in [bas] + list(bas.childOccurrences) for b in o.bRepBodies]
    for a in andere:
        x = tbm.copy(g)
        try:
            tbm.booleanOperation(x, tbm.copy(a), B.IntersectionBooleanType)
            if x.volume > 1e-4:
                KOLLISION.append((g.name, a.name, round(x.volume * 1000), box(x)))
        except Exception:
            pass
(AUSSEN, KOLLISION)
