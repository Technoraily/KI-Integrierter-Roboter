# Bilder für die Bauanleitung Basis J1 (Fusion-Python, MCP-Add-in):
#     exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\anleitung_basis_bilder.py", encoding="utf-8").read())
# Baut zuerst das Modell mit basis_j1.py neu (für die Lage der Einschmelzgewinde), legt die Einsätze als
# Messing-Zylinder in eine Hilfskomponente, rendert jeden Montageschritt (bisher verbaut = grau, neu = orange)
# nach docs/bauanleitung/quellen/basis_j1/bilder/ und entfernt die Hilfskomponente wieder.
# Reihenfolge = docs/basis-j1.md, Abschnitt «Montage» (mit montage_basis.py geprüft).
import os

exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\basis_j1.py", encoding="utf-8").read())

ZIEL = r"C:\Claude\KI-Integrierter Roboter\docs\bauanleitung\quellen\basis_j1\bilder"
os.makedirs(ZIEL, exist_ok=True)

# ---------------------------------------------------------------- Einsätze als Messingzylinder (Ø 5 × 5)
ein = komponente(B, "Anleitung_Einsaetze")
for i, (teil, x0, y0, z0, x1, y1, z1) in enumerate(EINSAETZE):
    if abs(z1 - z0) > 0.1:
        k = zyl(x0, y0, min(z0, z1), max(z0, z1), 2.5)
    elif abs(x1 - x0) > 0.1:
        k = zyl_x(min(x0, x1), max(x0, x1), y0, z0, 2.5)
    else:
        k = zyl_y(x0, min(y0, y1), max(y0, y1), z0, 2.5)
    ablegen(ein, "Einsatz_%s_%d" % (teil, i), k, "Stahl")
einfuegen()

# ---------------------------------------------------------------- Körper sammeln
basis_occ = [o for o in root.occurrences if o.component.name == "Basis_J1"][0]
KOERPER = {}
for i in range(basis_occ.childOccurrences.count):
    c = basis_occ.childOccurrences.item(i)
    for j in range(c.bRepBodies.count):
        KOERPER[c.bRepBodies.item(j).name] = c.bRepBodies.item(j)
EINS = [n for n in KOERPER if n.startswith("Einsatz_")]
arm = [o for o in root.occurrences if o.component.name != "Basis_J1"]   # alles andere (Arm, Säule, Schalen) ausblenden
_arm_vorher = [o.isLightBulbOn for o in arm]
for o in arm:
    o.isLightBulbOn = False

ORIG = {n: (b.appearance, b.opacity, b.isLightBulbOn) for n, b in KOERPER.items()}


def darstellung(name, rgb):
    a = design.appearances.itemByName(name)
    if not a:
        lib = app.materialLibraries.itemByName("Fusion Appearance Library")
        a = design.appearances.addByCopy(lib.appearances.itemByName("Plastic - Matte (White)"), name)
    for i in range(a.appearanceProperties.count):
        p = a.appearanceProperties.item(i)
        if isinstance(p, adsk.core.ColorProperty) and p.value:
            p.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
            break
    return a


GRAU = darstellung("Anl_Basis_Grau", (178, 184, 194))
NEU = darstellung("Anl_Basis_Neu", (255, 112, 0))
DUNKEL = darstellung("Anl_Basis_Riemen", (45, 45, 50))
MESSING = darstellung("Anl_Basis_Messing", (205, 160, 60))
RIEMEN = ["Riemen_3M_318_15", "Riemen_GT2_240_10"]

# Kameras: Auge, Ziel (mm), x nach vorne, z nach oben, Kasten hinten (-x)
CAMS = {
    "hinten": ((-430, -360, 330), (-70, 0, 40)),
    "hinten_flach": ((-430, -330, 170), (-70, 0, 45)),
    "vorne": ((420, 300, 260), (0, 0, 40)),
    "vorne_flach": ((380, -260, 120), (40, 0, 30)),
    "unten": ((160, -230, -260), (0, 0, 50)),
    "oben": ((-300, -300, 420), (-40, 0, 40)),
}

# (Datei, neue Teile, Kamera, nur diese Teile zeigen (None = alles bisherige), durchsichtig)
S = []


def s(datei, neu, cam="hinten", nur=None, glas=()):
    S.append((datei, neu, cam, nur, glas))


KOPF_HOLZ = ["Kopf_Holz_%d" % i for i in range(8)]
KOPF_BOCK = ["Kopf_Bock_%d" % i for i in range(4)]
KOPF_SPANN = ["Kopf_Spannring_%d" % i for i in range(3)]
KOPF_AUFL = ["Kopf_Auflage_%d" % i for i in range(4)]

s("00_alles", [], "hinten", nur=[n for n in KOERPER if not n.startswith(("Einsatz_", "Passprobe", "Spannring_fuer", "Steckerfeld", "Kabelweg"))])
s("01_einsaetze", EINS, "oben",
  nur=["Grundplatte", "Bock_unten", "Motorkasten", "Scheibe_GT2_80Z"] + EINS)
s("02_grundplatte_kasten", ["Grundplatte", "Motorkasten"] + KOPF_HOLZ, "hinten")
s("03_bock_unten", ["Bock_unten", "Lager_608_unten", "Kopf_Spannschraube"] + KOPF_BOCK, "hinten_flach")
s("04_lager_unten_in_nabe", ["Lager_6810_unten"], "unten", nur=["Nabe_Drehteller", "Lager_6810_unten"])
s("05_nabe_riemen_3m", ["Nabe_Drehteller", "Lager_6810_unten", "Riemen_3M_318_15"], "hinten")
s("06_lager_oben_spannring", ["Lager_6810_oben", "O_Ring_50x1_5", "Spannring"] + KOPF_SPANN, "vorne", glas=("Nabe_Drehteller",))
s("07_bock_deckel", ["Bock_Deckel", "Lager_608_oben"], "hinten_flach", glas=("Nabe_Drehteller", "Motorkasten"))
s("08_welle_scheiben", ["Distanzring_oben", "Scheibe_GT2_80Z", "Ritzel_3M_16Z", "Distanzring_unten", "Welle_8x72"], "hinten_flach",
  glas=("Nabe_Drehteller", "Bock_Deckel", "Bock_unten", "Motorkasten"))
s("09_stufe2_spannen", ["Kopf_Spannschraube"], "hinten", glas=("Nabe_Drehteller",))
s("10_motor_gt2", ["Motor_J1_17CS04A", "Motorplatte", "Ritzel_GT2_20Z", "Riemen_GT2_240_10"] + KOPF_AUFL, "hinten")
s("11_endschalter", ["Schalterhalter", "Endschalter_J1_KW11", "Endschalter_Rolle", "Kopf_Halterschraube"], "vorne_flach",
  glas=("Nabe_Drehteller",))
s("12a_gehaeuse", ["Sockelgehaeuse_links", "Sockelgehaeuse_rechts"], "vorne")
s("12b_farbring", ["Farbring_J1_links", "Farbring_J1_rechts"], "vorne")
s("12c_kastenkappe", ["Kastenkappe"], "hinten")

log = []
platz = []
vp = app.activeViewport
for datei, neu, cam, nur, glas in S:
    neu = [n for n in neu if n in KOERPER]
    sichtbar = set(nur) if nur is not None else set(platz) | set(neu)
    if nur is None and datei.startswith("09"):
        sichtbar = set(platz)
    for n, b in KOERPER.items():
        b.isLightBulbOn = n in sichtbar
        b.opacity = 0.3 if n in glas else 1.0
        if n in neu:
            b.appearance = NEU
        elif n in RIEMEN:
            b.appearance = DUNKEL
        elif n.startswith("Einsatz_"):
            b.appearance = MESSING
        else:
            b.appearance = GRAU
    auge, ziel = CAMS[cam]
    c = vp.camera
    c.isSmoothTransition = False
    c.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    c.target = adsk.core.Point3D.create(*(v * MM for v in ziel))
    c.eye = adsk.core.Point3D.create(*(v * MM for v in auge))
    c.upVector = adsk.core.Vector3D.create(0, 0, 1)
    vp.camera = c
    vp.fit()
    vp.refresh()
    ok = vp.saveAsImageFile(os.path.join(ZIEL, datei + ".png"), 1600, 1100)
    log.append("%s %s neu=%d" % (datei, ok, len(neu)))
    if nur is None:
        platz += [n for n in neu if n not in platz]

# ---------------------------------------------------------------- zurücksetzen
for n, b in KOERPER.items():
    if n in ORIG:
        a, op, v = ORIG[n]
        b.appearance, b.opacity, b.isLightBulbOn = a, op, v
for i in range(basis_occ.childOccurrences.count):
    c = basis_occ.childOccurrences.item(i)
    if c.component.name == "Anleitung_Einsaetze":
        c.deleteMe()
        break
for o, v in zip(arm, _arm_vorher):
    o.isLightBulbOn = v
"\n".join(log)
