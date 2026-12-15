"""STL-Export Säule J2 in DRUCKLAGE (03.12. abends2026): jedes Teil so gedreht, dass die gewählte Seite unten liegt
(Ergebnis der Überhangprüfung saeule_j2_ueberhang.py), auf z = 0 gesetzt. Vorher Körper zählen (genau 1).
Im Fusion-Python nach saeule_j2.py und saeule_j2_schalen.py ausführen.
"""
import math, os

ZIEL = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Saeule_J2"
os.makedirs(ZIEL, exist_ok=True)
# Teil: Richtung, die auf dem Bett liegt (Normale der Bettseite)
LAGE = {"Platte_R": "-y", "Platte_L": "+y", "Lagerschieber_R": "-y", "Lagerschieber_L": "+y", "Riemenschutz": "-y",
        "Querjoch": "+z", "Doppelrad_GT2Z72_3MZ16": "-y", "Scheibe_3M_Z80": "-y", "Huelse_WZ_links": "-y",
        "Huelse_WZ_rechts": "-y", "Boden": "-z", "Bordscheibe_Z80": "+y", "Zentrierring_D65": "-z",
        "Deckel_Rinne_Boden": "+z", "Kabelkanal_Wange": "-x", "Deckel_Kabelkanal_Wange": "+x",
        "Schale_Wange_R": "-y", "Schale_Wange_L": "+y"}
# 15.12.2026: Schale_Fuss und Schale_Ruecken kommen aus saeule_j2_ruecken_fuss.py (eigener Export stl_export(), Rücken auf
# der Seite, Fuss auf dem hinteren Rand). Hier NICHT mehr exportieren, sonst überschreibt die alte Form die neue.
# Nach dem Export MUSS cad/skripte/druckpruefung.py für jede neue STL «OK» melden (Körper, Stäbe, Wand >= 1,2, Überhang)
_tbm = adsk.fusion.TemporaryBRepManager.get()
_root = design.rootComponent
_quellen = {b.name: b for o in _root.allOccurrences if o.component.name in ("Saeule_J2", "Saeule_J2_Schalen") for b in o.bRepBodies}


def _matrix(lage):
    """Drehung, die die Bettseite nach -z bringt."""
    m = adsk.core.Matrix3D.create()
    ax = {"x": adsk.core.Vector3D.create(0, 1, 0), "y": adsk.core.Vector3D.create(1, 0, 0)}
    o = adsk.core.Point3D.create(0, 0, 0)
    if lage == "-z":
        pass
    elif lage == "+z":
        m.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), o)
    elif lage == "-y":
        m.setToRotation(math.pi / 2, ax["y"], o)      # -y -> -z (um x)
    elif lage == "+y":
        m.setToRotation(-math.pi / 2, ax["y"], o)     # +y -> -z (um x)
    elif lage == "-x":
        m.setToRotation(-math.pi / 2, ax["x"], o)     # -x -> -z (um y)
    elif lage == "+x":
        m.setToRotation(math.pi / 2, ax["x"], o)      # +x -> -z (um y)
    return m


for i in range(_root.occurrences.count - 1, -1, -1):
    if _root.occurrences.item(i).component.name == "_STL_Export":
        _root.occurrences.item(i).deleteMe()
_occ = _root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_occ.component.name = "_STL_Export"
_c = _occ.component
STL_BERICHT = {}
for nm, lage in LAGE.items():
    q = _quellen[nm]
    assert q.lumps.count == 1, nm
    k = _tbm.copy(q)
    _tbm.transform(k, _matrix(lage))
    bb = k.boundingBox
    t = adsk.core.Matrix3D.create()
    t.translation = adsk.core.Vector3D.create(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
    _tbm.transform(k, t)
    bf = _c.features.baseFeatures.add()
    bf.startEdit()
    b = _c.bRepBodies.add(k, bf)
    bf.finishEdit()
    b = _c.bRepBodies.item(_c.bRepBodies.count - 1)
    b.name = nm
    bb = b.boundingBox
    opt = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL, nm + ".stl"))
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.isBinaryFormat = True
    design.exportManager.execute(opt)
    STL_BERICHT[nm] = (b.lumps.count, [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1),
                                        round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], round(q.volume * 1000 / 1000, 1))
# Gutachten R2 W-neu 3: Satz Motorkeile (Lücke 1,0 .. 4,0 mm), Kragen auf dem Bett
for g in KEILE:
    nm = "Motorkeil_%.1f" % g
    k = motorkeil(g)
    _tbm.transform(k, _matrix("+y"))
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
    assert b.lumps.count == 1, nm
    opt = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL, nm.replace(".", "_") + ".stl"))
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.isBinaryFormat = True
    design.exportManager.execute(opt)
    bb = b.boundingBox
    STL_BERICHT[nm] = (b.lumps.count, [round((bb.maxPoint.x - bb.minPoint.x) * 10, 1), round((bb.maxPoint.y - bb.minPoint.y) * 10, 1),
                                        round((bb.maxPoint.z - bb.minPoint.z) * 10, 1)], round(b.volume, 2))
# 13.12.: Boden liegt wieder im Hauptordner (Kabelloch Ø 30 statt Uhrfeder-Dose, Schleifring entfällt)
_occ.deleteMe()
