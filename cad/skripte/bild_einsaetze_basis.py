# Bild: wo die Einschmelzgewinde M3 der Basis J1 hinkommen (Fusion-Python, MCP-Add-in).
#     exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\bild_einsaetze_basis.py", encoding="utf-8").read())
# Baut basis_j1.py neu, rendert jedes Teil mit Einsätzen einzeln (Einsatz orange, Pfeil = Einsteckrichtung)
# nach ZIEL/_roh_<teil>.png und schreibt die Bildpunkte der Pfeilspitzen nach ZIEL/_punkte.json.
# Danach setzt bild_einsaetze_basis_beschriften.py (normales Python, PIL) das Gesamtbild zusammen.
import os, json

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\basis_j1.py", encoding="utf-8").read())
ZIEL = r"C:\Claude\KI-Integrierter Roboter\docs\bauanleitung\quellen\basis_j1\bilder"
_FARBEN_V4.update({"Orange": (255, 112, 0), "Hell": (190, 195, 204)})

# Einsatz: Mündung (mm) und Einsteckrichtung (Einheitsvektor, zeigt IN das Teil)
EINS = {}
for teil, x0, y0, z0, x1, y1, z1 in EINSAETZE:
    if abs(z1 - z0) > 0.1:                          # senkrecht, von oben
        EINS.setdefault(teil, []).append(((x0, y0, max(z0, z1)), (0, 0, -1)))
    elif teil == "Grundplatte":                     # Absatz: von vorne (+x)
        EINS.setdefault(teil, []).append(((max(x0, x1) + 1, y0, z0), (-1, 0, 0)))
    elif teil == "Bock_unten":                      # Spannschraube: von hinten (-x)
        EINS.setdefault(teil, []).append(((min(x0, x1), y0, z0), (1, 0, 0)))
    elif abs(x1 - x0) > 0.1:                        # GT2-Scheibe radial in -x
        EINS.setdefault(teil, []).append(((XZ - 10, y0, z0), (1, 0, 0)))
    else:                                           # GT2-Scheibe radial in +y
        EINS.setdefault(teil, []).append(((x0, 10, z0), (0, -1, 0)))

# Alles ausblenden, eigene Komponente mit Kopien
for o in list(root.occurrences):
    if o.component.name == "Bild_Einsaetze":
        o.deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = False
BILD = komponente(root, "Bild_Einsaetze")
TEILE = {"Grundplatte": fest, "Bock_unten": fest, "Motorkasten": fest, "Scheibe_GT2_80Z": fest}
SUB = {}
for teil in TEILE:
    sub = komponente(BILD, "Bild_" + teil)
    SUB[teil] = sub
    quelle = [b for b in fest.bRepBodies if b.name == teil][0]
    ablegen(sub, teil, tbm.copy(quelle), "Hell")
    for i, ((x, y, z), (dx, dy, dz)) in enumerate(EINS[teil]):
        ablegen(sub, "Einsatz_%d" % i, tbm.createCylinderOrCone(P(x, y, z), 2.6 * MM, P(x + 5 * dx, y + 5 * dy, z + 5 * dz), 2.6 * MM), "Orange")
        sx, sy, sz = x - 4 * dx, y - 4 * dy, z - 4 * dz          # Pfeil vor der Mündung
        ablegen(sub, "Pfeil_Spitze_%d" % i, tbm.createCylinderOrCone(P(sx, sy, sz), 3.2 * MM, P(x - 0.5 * dx, y - 0.5 * dy, z - 0.5 * dz), 0.01 * MM), "Rot")
        ablegen(sub, "Pfeil_Schaft_%d" % i, tbm.createCylinderOrCone(P(x - 22 * dx, y - 22 * dy, z - 22 * dz), 1.2 * MM, P(sx, sy, sz), 1.2 * MM), "Rot")
einfuegen()

CAM = {   # Auge, Ziel (mm)
    "Grundplatte": ((320, -330, 300), (20, -5, 40)),
    "Bock_unten": ((XZ - 260, 300, 230), (XZ, 15, 35)),
    "Motorkasten": ((-90, -200, 420), (-145, 0, 30)),
    "Scheibe_GT2_80Z": ((XZ - 170, 170, 20), (XZ, 0, 52)),
}
vp = app.activeViewport
PUNKTE = {}
for teil in TEILE:
    for t, s_ in SUB.items():
        [o for o in BILD.occurrences if o.component == s_][0].isLightBulbOn = (t == teil)
    auge, ziel = CAM[teil]
    cam = vp.camera
    cam.isFitView = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye, cam.target, cam.upVector = P(*auge), P(*ziel), V(0, 0, 1)
    vp.camera = cam
    cam = vp.camera
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
    w, h = vp.width, vp.height
    vp.saveAsImageFile(os.path.join(ZIEL, "_roh_%s.png" % teil), w, h)
    pk = []
    for (x, y, z), (dx, dy, dz) in EINS[teil]:
        q = vp.modelToViewSpace(P(x - 22 * dx, y - 22 * dy, z - 22 * dz))   # Pfeilende (für die Nummer)
        m = vp.modelToViewSpace(P(x, y, z))
        pk.append(((q.x, q.y), (m.x, m.y)))
    ecken = []                                       # Bildausschnitt: Ecken aller sichtbaren Körper (inkl. Pfeile)
    for b in SUB[teil].bRepBodies:
        bb = b.boundingBox
        for xx in (bb.minPoint.x, bb.maxPoint.x):
            for yy in (bb.minPoint.y, bb.maxPoint.y):
                for zz in (bb.minPoint.z, bb.maxPoint.z):
                    v2 = vp.modelToViewSpace(adsk.core.Point3D.create(xx, yy, zz))
                    ecken.append((v2.x, v2.y))
    PUNKTE[teil] = dict(w=w, h=h, p=pk, box=[min(e[0] for e in ecken), min(e[1] for e in ecken),
                                            max(e[0] for e in ecken), max(e[1] for e in ecken)])
json.dump(PUNKTE, open(os.path.join(ZIEL, "_punkte.json"), "w"))
print({t: len(v["p"]) for t, v in PUNKTE.items()})
