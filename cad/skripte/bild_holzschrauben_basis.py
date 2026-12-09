# Bild: wo die 11 Holzschrauben der Basis J1 hinkommen (Fusion-Python, MCP-Add-in), Draufsicht ohne Perspektive.
#     exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\bild_holzschrauben_basis.py", encoding="utf-8").read())
# Ergebnis: ZIEL/_roh_h.png und ZIEL/_punkte_h.json; danach bild_holzschrauben_basis_beschriften.py (PIL).
import os, json

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\basis_j1.py", encoding="utf-8").read())
ZIEL = r"C:\Claude\KI-Integrierter Roboter\docs\bauanleitung\quellen\basis_j1\bilder"
_FARBEN_V4.update({"Orange": (255, 112, 0), "Hell": (190, 195, 204)})

# Reihenfolge = Einbaureihenfolge: zuerst innen (unter der Nabe), dann aussen, dann Kasten
SCHR = [("innen", x, y, BODEN) for x, y in HOLZ_SCHR[4:]] + [("aussen", x, y, BODEN) for x, y in HOLZ_SCHR[:4]] \
       + [("kasten", x, y, ka["boden"]) for x, y in KASTEN_SCHR]
for o in list(root.occurrences):
    if o.component.name == "Bild_Holz":
        o.deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = False
BILD = komponente(root, "Bild_Holz")
for teil in ("Grundplatte", "Motorkasten"):
    ablegen(BILD, teil, tbm.copy([b for b in fest.bRepBodies if b.name == teil][0]), "Hell")
for i, (art, x, y, z) in enumerate(SCHR):
    ablegen(BILD, "Kopf_%d" % i, zyl(x, y, z, z + 2.5, 4.0), "Orange")
einfuegen()

vp = app.activeViewport
cam = vp.camera
cam.isFitView = False
cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
cam.eye, cam.target, cam.upVector = P(-50, 0, 400), P(-50, 0, 0), V(1, 0, 0)      # oben im Bild = vorne (+x)
vp.camera = cam
cam = vp.camera
cam.isFitView = True
vp.camera = cam
vp.refresh()
w, h = vp.width, vp.height
vp.saveAsImageFile(os.path.join(ZIEL, "_roh_h.png"), w, h)
pk = []
for art, x, y, z in SCHR:
    m = vp.modelToViewSpace(P(x, y, z + 2.5))
    pk.append((art, m.x, m.y))
mitte = vp.modelToViewSpace(P(0, 0, BODEN))
ecken = []
for b in BILD.bRepBodies:
    bb = b.boundingBox
    for xx in (bb.minPoint.x, bb.maxPoint.x):
        for yy in (bb.minPoint.y, bb.maxPoint.y):
            v2 = vp.modelToViewSpace(adsk.core.Point3D.create(xx, yy, bb.maxPoint.z))
            ecken.append((v2.x, v2.y))
json.dump(dict(w=w, h=h, p=pk, mitte=(mitte.x, mitte.y),
               box=[min(e[0] for e in ecken), min(e[1] for e in ecken), max(e[0] for e in ecken), max(e[1] for e in ecken)]),
          open(os.path.join(ZIEL, "_punkte_h.json"), "w"))
[o for o in root.occurrences if o.component.name == "Bild_Holz"][0].deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = o.component.name in ("Basis_J1", "Saeule_J2")
print(len(pk), "Schrauben")
