"""STL-Export Oberarm J3 in DRUCKLAGE (10.12.2026, nach Gutachten R3 8/10): Lage aus oberarm_j3_ueberhang.py (BESTE),
jedes Teil gedreht, auf z = 0 gesetzt, vorher Körper gezählt (genau 1). Distanzring J3 als Satz 1,8 / 2,0 / 2,2.
Kopien aus der Säule (Lagerschieber, Z80, Bordscheibe, Doppelrad, Hülsen, Motorkeil) nicht hier: STL im Säulen-Ordner.
Im Fusion-Python nach saeule_j2.py und oberarm_j3.py ausführen (braucht _matrix aus saeule_j2_stl.py nicht: eigene Kopie).
"""
import math, os

ZIEL = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Oberarm_J3"
os.makedirs(ZIEL, exist_ok=True)
LAGE = {"Z72_J2_mit_Kabeldose": "+y", "Gelenkscheibe_J2_R": "-y", "Platte_R": "-y", "Platte_L": "+y",
        "Querjoch_Oberarm": "-y", "Kabelkern_J3": "-y", "Kabelkern_J2": "-y", "Innenrohr_J2": "-y",
        "Innenrohr_J3": "-y", "Distanzring_J2": "-y"}
NAMEN = {"Platte_R": "Platte_R_Oberarm", "Platte_L": "Platte_L_Oberarm"}   # nicht mit den Säulenplatten verwechseln
_tbm = adsk.fusion.TemporaryBRepManager.get()
_root = design.rootComponent
_quellen = {b.name: b for o in _root.allOccurrences if o.component.name in ("Oberarm_J3", "Kabelkern_J2_fest")
            for b in o.bRepBodies}


def _matrix(lage):
    m = adsk.core.Matrix3D.create()
    o = adsk.core.Point3D.create(0, 0, 0)
    if lage == "-y":
        m.setToRotation(math.pi / 2, adsk.core.Vector3D.create(1, 0, 0), o)
    elif lage == "+y":
        m.setToRotation(-math.pi / 2, adsk.core.Vector3D.create(1, 0, 0), o)
    return m


def _ring(dicke):
    k = _tbm.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 0), 0.58, adsk.core.Point3D.create(0, 0, dicke / 10), 0.58)
    _tbm.booleanOperation(k, _tbm.createCylinderOrCone(adsk.core.Point3D.create(0, 0, -0.1), 0.41,
                                                       adsk.core.Point3D.create(0, 0, dicke / 10 + 0.1), 0.41),
                          adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return k


for i in range(_root.occurrences.count - 1, -1, -1):
    if _root.occurrences.item(i).component.name == "_STL_Export_Oberarm":
        _root.occurrences.item(i).deleteMe()
_occ = _root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_occ.component.name = "_STL_Export_Oberarm"
_c = _occ.component
teile = []
for nm, lage in LAGE.items():
    q = _quellen[nm]
    assert q.lumps.count == 1, nm
    k = _tbm.copy(q)
    _tbm.transform(k, _matrix(lage))
    teile.append((NAMEN.get(nm, nm), k))
for d in (1.8, 2.0, 2.2):
    teile.append(("Distanzring_J3_%.1f" % d, _ring(d)))
STL_BERICHT = {}
for nm, k in teile:
    bb = k.boundingBox
    t = adsk.core.Matrix3D.create()
    t.translation = adsk.core.Vector3D.create(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
    _tbm.transform(k, t)
    bf = _c.features.baseFeatures.add()
    bf.startEdit()
    _c.bRepBodies.add(k, bf)
    bf.finishEdit()
    b = _c.bRepBodies.item(_c.bRepBodies.count - 1)
    b.name = nm
    bb = b.boundingBox
    opt = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL, nm + ".stl"))
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.isBinaryFormat = True
    design.exportManager.execute(opt)
    STL_BERICHT[nm] = (b.lumps.count, [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1),
                                        round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], round(b.volume * 1.24, 1))
_occ.isLightBulbOn = False
STL_BERICHT
