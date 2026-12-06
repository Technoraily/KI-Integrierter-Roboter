"""Gabelgreifer V1: Gabelstapler-Spitze für kleine Paletten, auf der Werkzeugseite des Werkzeugwechslers.

Anlass: Test der KI-Schnittstelle (Regal mit Paletten, App «Roboter-Studio»), 06.12.2026.
Befestigung: 4 x M3 x 8 (DIN 912) in die 4 Einschmelzgewinde M3 der Werkzeugseite WF_Werkzeug
(cad/skripte/werkzeugflansch.py: GREIFER_R = 16 mm, Winkel 0/90/180/270; Platten 8 + Spalt 0,4 + 8 mm).
Kein Servo nötig: «Greifen» heisst Einfahren unter die Palette und Anheben (Hub) mit dem Arm.

Koordinaten = Flanschsystem des Arms (Werkzeugachse z aus dem Flansch heraus, Ursprung Flanschmitte),
Zinken auf der Seite +x: Steht der Greifer waagrecht nach vorn, zeigt die Flansch-x-Achse von selbst nach
unten (J4 = J6 = 0); mit Zinken bei -x müsste die Hand um 180° drehen (ausserhalb der Grenzen, geprüft
06.12. mit «erreichbar»). Gedruckt wird mit der Rückseite der Platte auf dem Bett (z nach oben), dann
ist alles stützfrei: Zinken senkrecht, Rippen und Einführschräge zeigen nach oben, Löcher senkrecht.

Körper:
  Gabelgreifer        Druckteil (PLA), genau 1 Körper
  Wechsler_Ansicht    nur Ansicht: Master + Werkzeugseite als Scheibe Ø 70 x 16,4 (gedruckt nach werkzeugflansch.py)
Ausführen im Fusion-Python (MCP-Add-in):  exec(open(pfad, encoding="utf-8").read())
Masse in mm.
"""
import math

import adsk.core
import adsk.fusion

MM = 0.1

# ---------------------------------------------------------------- Masse
# aus werkzeugflansch.py (nicht ändern, ohne dort nachzuführen)
T_WECHSLER = 8.0 + 0.4 + 8.0          # Master + Spalt + Werkzeugseite
D_WECHSLER = 70.0
GREIFER_R, GREIFER_WINKEL = 16.0, (0.0, 90.0, 180.0, 270.0)
D_MITTE = 10.0                        # Kabeldurchgang wie im Wechsler

# Platte (Gabelträger); «unten» = Seite der Zinken = +x im Flanschsystem.
# Gebaut wird gespiegelt um die Achse (x -> -x), damit alle Formeln wie gezeichnet bleiben.
X_UNTEN, X_OBEN = -35.0, 30.0
Y_HALB = 32.0
T_PLATTE = 6.0
D_M3, D_M3_SENK, T_M3_SENK = 3.4, 6.2, 3.3      # Durchgang M3, Senkung für Zylinderkopf DIN 912 (Ø 5,5, k 3)
L_SCHRAUBE = 8.0

# Zinken
ZINKE_Y = 20.0                        # Mitte der Zinken bei y = ±20
ZINKE_B, ZINKE_T, ZINKE_L = 8.0, 6.0, 60.0
SCHRAEGE_L, SCHRAEGE_H = 8.0, 3.0     # Einführschräge oben an der Spitze
RIPPE_B, RIPPE_L = 5.0, 15.0          # Rippe 45° zwischen Platte und Zinke

Z_PLATTE = T_WECHSLER                 # Rückseite der Platte
Z_VORN = Z_PLATTE + T_PLATTE          # Vorderseite, hier beginnen die Zinken
X_ZINKE_OBEN = X_UNTEN + ZINKE_T      # Oberseite der Zinken (tragende Fläche)
# Werkzeugmittelpunkt (TCP) für Paletten: Mitte der tragenden Fläche, halbe Zinkenlänge vor der Platte
TCP = (-X_ZINKE_OBEN, 0.0, Z_VORN + ZINKE_L / 2)

# ---------------------------------------------------------------- Prüfungen
for w in GREIFER_WINKEL:
    hx, hy = GREIFER_R * math.cos(math.radians(w)), GREIFER_R * math.sin(math.radians(w))
    rand = min(X_OBEN - hx, hx - X_UNTEN, Y_HALB - abs(hy))
    assert rand - D_M3_SENK / 2 >= 3.5, "Senkung M3 zu nah am Rand (Winkel %s)" % w
    # Schraubenkopf nicht in Rippe oder Zinke
    assert not (abs(abs(hy) - ZINKE_Y) < ZINKE_B / 2 + D_M3_SENK / 2 and hx - D_M3_SENK / 2 < X_ZINKE_OBEN + RIPPE_L), "Schraube kollidiert mit Rippe (Winkel %s)" % w
assert L_SCHRAUBE - (T_PLATTE - T_M3_SENK) <= 6.0, "Schraube länger als die Bohrung im Wechsler (6 mm)"
assert L_SCHRAUBE - (T_PLATTE - T_M3_SENK) >= 4.5, "Schraube fasst zu wenig im Einschmelzgewinde"
assert ZINKE_Y + ZINKE_B / 2 <= Y_HALB, "Zinke breiter als die Platte"
assert X_UNTEN >= -D_WECHSLER / 2, "Platte steht unten über den Wechsler hinaus"
assert T_M3_SENK <= T_PLATTE - 2.0, "zu wenig Material unter dem Schraubenkopf"

# ---------------------------------------------------------------- Fusion
app = adsk.core.Application.get()
doc = None
for d in app.documents:
    entwurf = adsk.fusion.Design.cast(d.products.itemByProductType("DesignProductType"))
    if d.name.startswith("Gabelgreifer") or (entwurf and any(b.name == "Gabelgreifer" for b in entwurf.rootComponent.bRepBodies)):
        doc = d
if doc is None:
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
doc.activate()
design = adsk.fusion.Design.cast(app.activeProduct)
design.designType = adsk.fusion.DesignTypes.DirectDesignType
root = design.rootComponent
for b in list(root.bRepBodies):
    b.deleteMe()

tb = adsk.fusion.TemporaryBRepManager.get()
P = lambda x, y, z: adsk.core.Point3D.create(x * MM, y * MM, z * MM)
V = lambda x, y, z: adsk.core.Vector3D.create(x, y, z)


def quader(x0, x1, y0, y1, z0, z1):
    box = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                  (x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM)
    return tb.createBox(box)


def zylinder(x, y, z0, z1, d):
    return tb.createCylinderOrCone(P(x, y, z0), d / 2 * MM, P(x, y, z1), d / 2 * MM)


def prisma_xz(punkte_xz, y0, y1):
    """Prisma mit Querschnitt in der x-z-Ebene (Liste (x, z)), von y0 bis y1."""
    skizze = root.sketches.add(root.xZConstructionPlane)
    linien = skizze.sketchCurves.sketchLines
    # Skizze auf xZ: Skizzen-x = Welt-x, Skizzen-y = -Welt-z
    pts = [adsk.core.Point3D.create(x * MM, -z * MM, 0) for x, z in punkte_xz]
    for i in range(len(pts)):
        linien.addByTwoPoints(pts[i], pts[(i + 1) % len(pts)])
    prof = skizze.profiles.item(0)
    ext = root.features.extrudeFeatures
    inp = ext.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    # xZ-Ebene: Normale zeigt nach -y; Abstand von y0 bis y1 über Start-Versatz
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(-y1 * MM))
    inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal((y1 - y0) * MM))
    f = ext.add(inp)
    k = tb.copy(f.bodies.item(0))
    f.bodies.item(0).deleteMe()
    skizze.deleteMe()
    return k


def vereinige(a, b):
    tb.booleanOperation(a, b, adsk.fusion.BooleanTypes.UnionBooleanType)


def abziehen(a, b):
    tb.booleanOperation(a, b, adsk.fusion.BooleanTypes.DifferenceBooleanType)


teil = quader(X_UNTEN, X_OBEN, -Y_HALB, Y_HALB, Z_PLATTE, Z_VORN)
for s in (-1, 1):
    y0, y1 = s * ZINKE_Y - ZINKE_B / 2, s * ZINKE_Y + ZINKE_B / 2
    # Zinke mit Einführschräge oben an der Spitze (Querschnitt in x-z)
    zinke = prisma_xz([(X_UNTEN, Z_VORN - 0.5), (X_UNTEN, Z_VORN + ZINKE_L), (X_ZINKE_OBEN - SCHRAEGE_H, Z_VORN + ZINKE_L),
                       (X_ZINKE_OBEN, Z_VORN + ZINKE_L - SCHRAEGE_L), (X_ZINKE_OBEN, Z_VORN - 0.5)], y0, y1)
    vereinige(teil, zinke)
    # Rippe 45° (überlappt Platte und Zinke, damit sie sicher verschmilzt)
    rippe = prisma_xz([(X_ZINKE_OBEN - 0.5, Z_VORN - 0.5), (X_ZINKE_OBEN + RIPPE_L, Z_VORN - 0.5),
                       (X_ZINKE_OBEN + RIPPE_L, Z_VORN), (X_ZINKE_OBEN, Z_VORN + RIPPE_L), (X_ZINKE_OBEN - 0.5, Z_VORN + RIPPE_L)],
                      s * ZINKE_Y - RIPPE_B / 2, s * ZINKE_Y + RIPPE_B / 2)
    vereinige(teil, rippe)
for w in GREIFER_WINKEL:
    hx, hy = GREIFER_R * math.cos(math.radians(w)), GREIFER_R * math.sin(math.radians(w))
    abziehen(teil, zylinder(hx, hy, Z_PLATTE - 1, Z_VORN + 1, D_M3))
    abziehen(teil, zylinder(hx, hy, Z_VORN - T_M3_SENK, Z_VORN + 1, D_M3_SENK))
abziehen(teil, zylinder(0, 0, Z_PLATTE - 1, Z_VORN + 1, D_MITTE))

# um die z-Achse 180° drehen: Zinken auf +x (Löcher liegen symmetrisch, das Teil bleibt gleich)
drehung = adsk.core.Matrix3D.create()
drehung.setToRotation(math.pi, V(0, 0, 1), P(0, 0, 0))
tb.transform(teil, drehung)
koerper = root.bRepBodies.add(teil)
koerper.name = "Gabelgreifer"
ansicht = root.bRepBodies.add(zylinder(0, 0, 0, T_WECHSLER, D_WECHSLER))
ansicht.name = "Wechsler_Ansicht"

# ---------------------------------------------------------------- Ergebnis
ERGEBNIS = {
    "lumps": koerper.lumps.count,
    "volumen_cm3": round(koerper.volume, 2),
    "bbox_mm": [round(v / MM, 2) for v in (koerper.boundingBox.minPoint.x, koerper.boundingBox.minPoint.y, koerper.boundingBox.minPoint.z,
                                           koerper.boundingBox.maxPoint.x, koerper.boundingBox.maxPoint.y, koerper.boundingBox.maxPoint.z)],
    "tcp_mm": TCP,
}
