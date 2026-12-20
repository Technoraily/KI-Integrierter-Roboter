"""Lochprobe fürs Bedienpult (20.12.2026): 3 mm Platte, je Bedienteil 3 Lochgrössen (links klein, rechts gross).

Zweck: vor dem Gehäuse die Montagelöcher an den echten Teilen prüfen (docs/stuecklisten/pult.md, Abschnitt 7).
Reihen von hinten (bei den 1-2-3 Markierungslöchern) nach vorn: Not-Aus, 16-mm-Taster/Schlüssel, Drehschalter RS26,
Poti WH148, Kippschalter MTS. Masse RS26/Poti/Kippschalter sind Annahmen, noch an keinem Teil gemessen.
Ausführen im Fusion-Python (design vorhanden). Schreibt cad/export/stl/Pult/Lochprobe_Pult.stl.
"""
import adsk.core
import adsk.fusion
import os

ZIEL = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Pult"
B, H, T = 96.0, 122.0, 3.0
REIHEN = [(94.0, (22.0, 22.3, 22.6)),   # Not-Aus
          (65.0, (16.0, 16.2, 16.4)),   # Leuchttaster, Schlüsselschalter
          (44.0, (9.2, 9.5, 9.8)),      # Drehschalter RS26 (Gewinde M9, Annahme)
          (28.0, (7.0, 7.2, 7.4)),      # Poti WH148 (Gewinde M7, Annahme)
          (13.0, (6.0, 6.2, 6.4))]      # Kippschalter MTS (Gewinde M6, Annahme)
SPALTEN = (18.0, 48.0, 78.0)

tbm = adsk.fusion.TemporaryBRepManager.get()
P = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
box = adsk.core.OrientedBoundingBox3D.create(P(B / 2, H / 2, T / 2), adsk.core.Vector3D.create(1, 0, 0),
                                             adsk.core.Vector3D.create(0, 1, 0), B / 10, H / 10, T / 10)
k = tbm.createBox(box)


def loch(x, y, d):
    tbm.booleanOperation(k, tbm.createCylinderOrCone(P(x, y, -1), d / 20, P(x, y, T + 1), d / 20),
                         adsk.fusion.BooleanTypes.DifferenceBooleanType)


for y, ds in REIHEN:
    for x, d in zip(SPALTEN, ds):
        loch(x, y, d)
for n, x in enumerate(SPALTEN, 1):      # 1, 2, 3 kleine Löcher = Spalte
    for i in range(n):
        loch(x + (i - (n - 1) / 2) * 4.0, 115.0, 2.0)

root = design.rootComponent
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Pult_Lochprobe":
        root.occurrences.item(i).deleteMe()
comp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
comp.name = "Pult_Lochprobe"
bf = comp.features.baseFeatures.add()
bf.startEdit()
comp.bRepBodies.add(k, bf)
bf.finishEdit()
body = comp.bRepBodies.item(0)
body.name = "Lochprobe_Pult"
assert body.lumps.count == 1
os.makedirs(ZIEL, exist_ok=True)
opt = design.exportManager.createSTLExportOptions(body, os.path.join(ZIEL, "Lochprobe_Pult.stl"))
opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
opt.isBinaryFormat = True
design.exportManager.execute(opt)
print("Lochprobe: %d Koerper, %.1f cm3" % (body.lumps.count, body.volume))
