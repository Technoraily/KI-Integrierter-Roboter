# Bilder für die Bauanleitung Oberarm J3 (Fusion-Python). Voraussetzung: Komponenten Saeule_J2, Oberarm_J3 und
# Kabelkern_J2_fest im offenen Dokument. Kopiert je Schritt die Körper in die Hilfskomponente «Anleitung_OA»
# (orange = neu, seitlich herausgezogen; grau = schon da), rendert nach %TEMP%\anleitung_oa und räumt wieder auf.
import math, os, tempfile

ZIEL = os.path.join(tempfile.gettempdir(), "anleitung_oa")
os.makedirs(ZIEL, exist_ok=True)
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()

quellen = {}
for o in root.allOccurrences:
    if o.component.name in ("Oberarm_J3", "Kabelkern_J2_fest", "Saeule_J2"):
        for b in o.bRepBodies:
            quellen[(o.component.name, b.name)] = tbm.copy(b)


def teil(name):
    for k in ("Oberarm_J3", "Kabelkern_J2_fest", "Saeule_J2"):
        if (k, name) in quellen:
            return quellen[(k, name)]
    raise KeyError(name)


def farbe(name, rgb):
    a = design.appearances.itemByName(name)
    if a is None:
        lib = app.materialLibraries.itemByName("Fusion Appearance Library") or app.materialLibraries.itemByName("Fusion 360 Appearance Library")
        a = design.appearances.addByCopy(lib.appearances.itemByName("Paint - Enamel Glossy (Yellow)"), name)
    p = adsk.core.ColorProperty.cast(a.appearanceProperties.itemByName("Color"))
    p.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
    return a


ORANGE, GRAU = farbe("AnlNeu", (235, 125, 30)), farbe("AnlAlt", (175, 178, 184))

PAKET = ["Z72_J2_mit_Kabeldose", "Lager_608_L_J2", "Innenrohr_J2", "Gelenkscheibe_J2_R", "Lager_608_R_J2", "Distanzring_J2"]
J3R = ["Motor_J3_17CS04A", "Motorwelle_J3", "Ritzel_GT2_Z20_J3", "Motorkeil_2_0", "Lagerschieber_R", "Welle_Z3_D8x124",
       "Scheibe_3M_Z80", "Bordscheibe_Z80", "Ritzel_5M_Z18_Kauf", "Huelse_WZ3_links", "Huelse_WZ3_rechts",
       "Klemmscheibe_WZ3_links", "Achse_J3_8x133", "Doppelrad_GT2Z72_3MZ16", "Gleitbuchse_SF1_0810", "Lager_688ZZ_1",
       "Lager_688ZZ_2", "Anlaufscheibe_8x14x0_5", "Klemmscheibe_J3", "Riemen_GT2_326_J3", "Riemen_3M_318_J3"]

# Schritt: (Datei, schon da, neu {Name: (dx, dy, dz) in mm}, Blickrichtung)
SCHRITTE = [
    ("1_druckteile", [], {"Z72_J2_mit_Kabeldose": (0, -60, 0), "Gelenkscheibe_J2_R": (0, 60, 0), "Platte_R": (0, 130, 0),
                          "Platte_L": (0, -130, 0), "Querjoch_Oberarm": (0, 0, 60)}, (1.0, -0.8, 0.5)),
    ("2_paket", ["Z72_J2_mit_Kabeldose"], {"Lager_608_L_J2": (0, -55, 0), "Innenrohr_J2": (0, 45, 0),
                                           "Gelenkscheibe_J2_R": (0, 90, 0), "Lager_608_R_J2": (0, 130, 0),
                                           "Distanzring_J2": (0, 155, 0)}, (1.0, -0.45, 0.35)),
    ("3_in_die_saeule", ["Platte_R@S", "Platte_L@S", "Querjoch@S"], {n: (0, 0, 150) for n in PAKET}, (-1.0, -0.9, 0.6)),
    ("4_achse_kassette", ["Platte_R@S", "Platte_L@S"] + PAKET, {"Achse_J2_8x128": (0, -110, 0),
                                                                "Kabelkern_J2": (0, -75, 0),
                                                                "Klemmscheibe_J2_L": (0, -140, 0)}, (0.5, -1.0, 0.4)),
    ("5_antrieb_j3", ["Platte_R"], {n: (0, -70, 0) for n in J3R}, (0.7, -1.0, 0.35)),
    ("6_querjoch_platte_r", PAKET + ["Platte_R"] + J3R, {"Querjoch_Oberarm": (0, -90, 0)}, (0.7, -1.0, 0.35)),
    ("7_platte_l", PAKET + ["Platte_R", "Querjoch_Oberarm"] + J3R,
     {"Platte_L": (0, -110, 0), "Kabelkern_J3": (0, -60, 0), "Riemen_5M_410_J3": (0, 0, 0),
      "Endschalter_J3_KW11": (0, -150, 0)}, (0.8, -1.0, 0.45)),
]


def saeulenteil(name):
    return quellen[("Saeule_J2", name[:-2])] if name.endswith("@S") else teil(name)


for o in root.occurrences:
    o.isLightBulbOn = False
for datei, alt, neu, blick in SCHRITTE:
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = "Anleitung_OA"
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    liste = [(n, (0, 0, 0), GRAU) for n in alt if n not in neu] + [(n, v, ORANGE) for n, v in neu.items()]
    for n, v, _ in liste:
        k = tbm.copy(saeulenteil(n))
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(v[0] / 10.0, v[1] / 10.0, v[2] / 10.0)
        tbm.transform(k, m)
        comp.bRepBodies.add(k, bf)
    bf.finishEdit()
    for i, (_, _, f) in enumerate(liste):
        comp.bRepBodies.item(i).appearance = f
    vp = app.activeViewport
    c = occ.boundingBox
    z = adsk.core.Point3D.create((c.minPoint.x + c.maxPoint.x) / 2, (c.minPoint.y + c.maxPoint.y) / 2,
                                 (c.minPoint.z + c.maxPoint.z) / 2)
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    cam.target = z
    cam.eye = adsk.core.Point3D.create(z.x + 60 * blick[0], z.y + 60 * blick[1], z.z + 60 * blick[2])
    cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
    cam.isSmoothTransition = False
    vp.camera = cam
    vp.fit()
    adsk.doEvents()
    vp.refresh()
    opt = adsk.core.SaveImageFileOptions.create(os.path.join(ZIEL, datei + ".png"))
    opt.width, opt.height, opt.isBackgroundTransparent, opt.isAntiAliased = 1400, 1000, True, True
    vp.saveAsImageFileWithOptions(opt)
    occ.deleteMe()
print(ZIEL, len(SCHRITTE))
