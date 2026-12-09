# Bild: wo die Muttern der Basis J1 hinkommen (Fusion-Python, MCP-Add-in), Gegenstück zu bild_einsaetze_basis.py.
#     exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\bild_muttern_basis.py", encoding="utf-8").read())
# Rendert Grundplatte (4 × M3), Nabe (4 × M5) und Schalterhalter (2 × M2) von unten, Mutter orange, Pfeil = Einlegerichtung.
# Ergebnis: ZIEL/_roh_m_<teil>.png und ZIEL/_punkte_m.json; danach bild_muttern_basis_beschriften.py (PIL).
import os, json

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\basis_j1.py", encoding="utf-8").read())
ZIEL = r"C:\Claude\KI-Integrierter Roboter\docs\bauanleitung\quellen\basis_j1\bilder"
_FARBEN_V4.update({"Orange": (255, 112, 0), "Hell": (190, 195, 204)})

# Teil: (Komponente, [(x, y, z_unten, z_oben, Eckmass-Radius)]) - Muttern alle von unten eingelegt
MUT = {
    "Grundplatte": (fest, [(x, y, 0.2, 2.6, 3.15) for x, y in BOCK_SCHR]),                       # M3, 2,4 hoch
    "Nabe_Drehteller": (dreh, [(x, y, fz0, fz0 + 4.7, 4.6) for x, y in M5_POS]),               # M5, 4,7 hoch
    "Schalterhalter": (fest, [(x, y, HALTER["z0"], HALTER["z0"] + 1.6, 2.3) for x, y in SW_SCHR]),  # M2, 1,6 hoch
}
for o in list(root.occurrences):
    if o.component.name == "Bild_Muttern":
        o.deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = False
BILD = komponente(root, "Bild_Muttern")
SUB = {}
for teil, (comp, liste) in MUT.items():
    sub = komponente(BILD, "BildM_" + teil)
    SUB[teil] = sub
    ablegen(sub, teil, tbm.copy([b for b in comp.bRepBodies if b.name == teil][0]), "Hell")
    for i, (x, y, z0, z1, r) in enumerate(liste):
        ablegen(sub, "Mutter_%d" % i, prisma([(x + u, y + v) for u, v in vieleck(r, 6)], z0, z1), "Orange")
        ablegen(sub, "Pfeil_Spitze_%d" % i, tbm.createCylinderOrCone(P(x, y, z0 - 6), 3.2 * MM, P(x, y, z0 - 0.5), 0.01 * MM), "Rot")
        ablegen(sub, "Pfeil_Schaft_%d" % i, tbm.createCylinderOrCone(P(x, y, z0 - 24), 1.2 * MM, P(x, y, z0 - 6), 1.2 * MM), "Rot")
einfuegen()

CAM = {   # Auge, Ziel, oben-Vektor (mm) - alle von unten
    "Grundplatte": ((-330, -260, -260), (-50, 0, 0), (0, 0, 1)),
    "Nabe_Drehteller": ((0.5, 0, -300), (0, 0, 80), (1, 0, 0)),           # senkrecht von unten, ohne Perspektive: sonst verdeckt das Rohr eine Mutter
    "Schalterhalter": ((150, -130, -60), (57, -9, 33), (0, 0, 1)),
}
vp = app.activeViewport
PUNKTE = {}
for teil, (comp, liste) in MUT.items():
    for t, s_ in SUB.items():
        [o for o in BILD.occurrences if o.component == s_][0].isLightBulbOn = (t == teil)
    auge, ziel, oben = CAM[teil]
    cam = vp.camera
    cam.isFitView = False
    cam.cameraType = (adsk.core.CameraTypes.OrthographicCameraType if teil == "Nabe_Drehteller"
                      else adsk.core.CameraTypes.PerspectiveCameraType)
    cam.eye, cam.target, cam.upVector = P(*auge), P(*ziel), V(*oben)
    vp.camera = cam
    cam = vp.camera
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
    w, h = vp.width, vp.height
    vp.saveAsImageFile(os.path.join(ZIEL, "_roh_m_%s.png" % teil), w, h)
    pk = []
    for (x, y, z0, z1, r) in liste:
        q = vp.modelToViewSpace(P(x, y, z0 - 24))
        m = vp.modelToViewSpace(P(x, y, z0))
        pk.append(((q.x, q.y), (m.x, m.y)))
    ecken = []
    for b in SUB[teil].bRepBodies:
        bb = b.boundingBox
        for xx in (bb.minPoint.x, bb.maxPoint.x):
            for yy in (bb.minPoint.y, bb.maxPoint.y):
                for zz in (bb.minPoint.z, bb.maxPoint.z):
                    v2 = vp.modelToViewSpace(adsk.core.Point3D.create(xx, yy, zz))
                    ecken.append((v2.x, v2.y))
    PUNKTE[teil] = dict(w=w, h=h, p=pk, box=[min(e[0] for e in ecken), min(e[1] for e in ecken),
                                            max(e[0] for e in ecken), max(e[1] for e in ecken)])
json.dump(PUNKTE, open(os.path.join(ZIEL, "_punkte_m.json"), "w"))
BILD_OCC = [o for o in root.occurrences if o.component.name == "Bild_Muttern"][0]
BILD_OCC.deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = o.component.name in ("Basis_J1", "Saeule_J2")
print({t: len(v["p"]) for t, v in PUNKTE.items()})
