"""PETG-Toleranzstreifen für die Säule J2 (Gutachten R1 W6, 03.12.2026).

Die Passmasse in parameter.md sind in PLA gemessen; die tragenden Teile der Säule werden in PETG gedruckt.
Vor Platten, Schiebern, Doppelrad und Z80 diesen Streifen in PETG drucken und probieren:
  Reihe vorne (grosse Löcher, links -> rechts): Sitz 608  Ø 22,10 / 22,20 / 22,30
  Reihe hinten:  Sitz 688  Ø 16,10 / 16,20 / 16,30,  Gleitbuchse SF-1 0810  Ø 10,05 / 10,10 / 10,15
  rechts vorne: D-Bohrung der Z80 (Ø 8,2, Abflachung 3,6 ab Mitte) und 2 Löcher Ø 4,0 x 6 für M3-Einschmelzgewinde
Die abgeschrägte Ecke liegt beim kleinsten Mass. Flach gedruckt (Löcher senkrecht, wie die echten Sitze).
Im Fusion-Python ausführen; erzeugt die Komponente Testteil_PETG und die STL im STL-Ordner der Säule.
"""
import os
tbm = adsk.fusion.TemporaryBRepManager.get()
B = adsk.fusion.BooleanTypes
root = design.rootComponent
M = 0.1
P = lambda x, y, z: adsk.core.Point3D.create(x * M, y * M, z * M)
DICKE = 8.0
L, Bt = 110.0, 54.0


def zyl(x, y, z0, z1, r):
    return tbm.createCylinderOrCone(P(x, y, z0), r * M, P(x, y, z1), r * M)


def quader(x0, x1, y0, y1, z0, z1):
    ob = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                                                adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                                                (x1 - x0) * M, (y1 - y0) * M, (z1 - z0) * M)
    return tbm.createBox(ob)


k = quader(0, L, 0, Bt, 0, DICKE)
# Ecke beim kleinsten Mass abschrägen (Erkennung)
ecke = quader(-6, 6, -6, 6, -1, DICKE + 1)
m = adsk.core.Matrix3D.create()
m.setToRotation(0.7853981634, adsk.core.Vector3D.create(0, 0, 1), P(0, 0, 0))
tbm.transform(ecke, m)
tbm.booleanOperation(k, ecke, B.DifferenceBooleanType)
LOECHER = [(15, 15, 22.10), (46, 15, 22.20), (77, 15, 22.30),
           (12, 42, 16.10), (32, 42, 16.20), (52, 42, 16.30),
           (69, 42, 10.05), (83, 42, 10.10), (97, 42, 10.15)]   # R2: 3,8 mm Wand zum 688-Loch (vorher 0,8)
for x, y, d in LOECHER:
    tbm.booleanOperation(k, zyl(x, y, -1, DICKE + 1, d / 2), B.DifferenceBooleanType)
# D-Bohrung wie Scheibe_3M_Z80 (r 4,1, Abflachung 3,6 ab Mitte)
db = zyl(98, 10, -1, DICKE + 1, 4.1)
tbm.booleanOperation(db, quader(92, 104, 10 - 6, 10 + 3.6, -2, DICKE + 2), B.IntersectionBooleanType)
tbm.booleanOperation(k, db, B.DifferenceBooleanType)
for x in (92.0, 104.0):
    tbm.booleanOperation(k, zyl(x, 25, DICKE - 6.0, DICKE + 1, 2.0), B.DifferenceBooleanType)

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Testteil_PETG":
        root.occurrences.item(i).deleteMe()
occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
occ.component.name = "Testteil_PETG"
bf = occ.component.features.baseFeatures.add()
bf.startEdit()
occ.component.bRepBodies.add(k, bf)
bf.finishEdit()
body = occ.component.bRepBodies.item(0)
body.name = "Toleranzstreifen_PETG"
assert body.lumps.count == 1
ziel = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Saeule_J2\Toleranzstreifen_PETG.stl"
opt = design.exportManager.createSTLExportOptions(body, ziel)
opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
design.exportManager.execute(opt)
occ.isLightBulbOn = False
TEST_BERICHT = (body.lumps.count, round(body.volume * 1000 / 1000, 1))
