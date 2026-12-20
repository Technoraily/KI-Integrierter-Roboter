"""Bedienpult (20.12.2026), Gestaltung nach docs/bilder/pult_entwurf/. Fusion-Python (design, app vorhanden).

Baut die Druckteile flach in Drucklage, exportiert sie nach cad/export/stl/Pult/ und setzt sie als Komponente «Pult»
zusammen (mit vereinfachten Kaufteilen nur zur Ansicht). Masse in mm. Deckkoordinaten: u quer, v nach hinten
(entlang der Schräge), w senkrecht zum Deck (0 = Oberkante Gehäuserand).
Lochmasse der Schalter sind Annahmen, bis die Lochprobe an den gelieferten Teilen geprüft ist.
"""
import adsk.core
import adsk.fusion
import math
import os

design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
B = adsk.fusion.BooleanTypes
ZIEL = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Pult"
P = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
V = lambda x, y, z: adsk.core.Vector3D.create(x, y, z)

W, D, HV, NEIG = 250.0, 160.0, 36.0, math.radians(15.0)
TI, CO, SI = math.tan(NEIG), math.cos(NEIG), math.sin(NEIG)
Y = D * CO                      # Tiefe des Gehäuses
R_GH, WAND = 12.0, 4.0     # Ecke: Deckfalz und Innenraum konzentrisch (sonst dünne Sichel)
DECK = (5.5, W - 5.5, 6.0, D - 6.0)     # u0 u1 v0 v1
W_SITZ, W_DECK = -2.0, 1.0      # Auflage und Oberseite des Decks
TASCHE = 1.2
W_FELD = W_DECK - TASCHE        # Unterseite Farbplatten
D_FELD = 1.8
SCHRIFT = 0.6
SKALA = 0.74      # Fusion-Texthöhe ist die Grossbuchstabenhöhe, der Entwurf meinte die Schriftgrösse
PRUEF = []        # Kästen der Beschriftungen für die Abstandsprüfung
ECKEN = [(11.5, 11.5), (W - 11.5, 11.5), (11.5, D - 11.5), (W - 11.5, D - 11.5)]   # Deckschrauben (u, v)
SAEULEN = [(u, v * CO + 1.2) for u, v in ECKEN]

FELDER = {"Feld_System": (11, 57, 14, 147), "Feld_Fahren": (62, 176, 55, 147),
          "Feld_Programm": (62, 176, 10, 51), "Feld_NotHalt": (182, 239, 14, 147)}
TASTER = [(81, 30, "weiss"), (106, 30, "weiss"), (132, 30, "gelbtaste"), (157, 30, "gruen"), (34, 42, "blau")]
LOECHER = [(u, v, 16.2) for u, v, _ in TASTER] + [(34, 106, 16.2),      # Schlüsselschalter
                                                  (86, 94, 9.5),        # Drehschalter RS26
                                                  (119, 76, 6.2),       # Kippschalter MTS-123
                                                  (154, 94, 7.2),       # Poti WH148
                                                  (210.5, 80, 22.3)]    # Not-Aus LA155A (gemessen 22,2)
OLED = (119.0, 127.0)
OLED_LOCH = [(sx * 11.5, sy * 11.75) for sx in (-1, 1) for sy in (-1, 1)]   # Annahme, am Modul messen


# ---------- Grundkörper ----------
def quader(x0, x1, y0, y1, z0, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0), (x1 - x0) / 10, (y1 - y0) / 10, (z1 - z0) / 10))


def strich(x, y, winkel, lang, breit, z0, z1):
    a = math.radians(winkel)
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        P(x, y, (z0 + z1) / 2), V(math.sin(a), math.cos(a), 0), V(-math.cos(a), math.sin(a), 0), lang / 10, breit / 10, (z1 - z0) / 10))


def zyl(x, y, z0, z1, r, r2=None):
    return tbm.createCylinderOrCone(P(x, y, z0), r / 10, P(x, y, z1), (r if r2 is None else r2) / 10)


def plus(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, B.UnionBooleanType)
    return a


def minus(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, B.DifferenceBooleanType)
    return a


def schnitt(a, b):
    tbm.booleanOperation(a, b, B.IntersectionBooleanType)
    return a


def rund(x0, x1, y0, y1, z0, z1, r):
    """Quader mit runden senkrechten Ecken."""
    k = plus(quader(x0 + r, x1 - r, y0, y1, z0, z1), quader(x0, x1, y0 + r, y1 - r, z0, z1))
    for x in (x0 + r, x1 - r):
        for y in (y0 + r, y1 - r):
            plus(k, zyl(x, y, z0, z1, r))
    return k


def auf_deck(k):
    """Körper aus Deckkoordinaten auf die Schräge legen."""
    m = adsk.core.Matrix3D.create()
    m.setToRotation(NEIG, V(1, 0, 0), P(0, 0, 0))
    t = adsk.core.Matrix3D.create()
    t.translation = V(0, 0, HV / 10)
    m.transformBy(t)
    k = tbm.copy(k)
    tbm.transform(k, m)
    return k


def halbraum_weg(k, punkt, n, rest=600.0):
    """Entfernt alles auf der Seite der Normalen n (im lokalen Koordinatensystem)."""
    l = math.sqrt(sum(c * c for c in n))
    n = [c / l for c in n]
    a = (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)
    e1 = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]]
    l1 = math.sqrt(sum(c * c for c in e1))
    e1 = [c / l1 for c in e1]
    e2 = [n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0]]
    m = [punkt[i] + n[i] * rest / 2 for i in range(3)]
    box = adsk.core.OrientedBoundingBox3D.create(P(*m), V(*e1), V(*e2), rest / 10, rest / 10, rest / 10)
    tbm.booleanOperation(k, tbm.createBox(box), B.DifferenceBooleanType)
    return k


def keilprisma(achse, ecken, a0, a1):
    """Dreiecks-Prisma entlang 'x' (Ecken = (y, z)) oder 'v' (Ecken = (u, w))."""
    k = quader(a0, a1, -100, 300, -100, 200) if achse == "x" else quader(-100, 400, a0, a1, -100, 200)
    cx = sum(e[0] for e in ecken) / 3
    cz = sum(e[1] for e in ecken) / 3
    for i in range(3):
        p, q = ecken[i], ecken[(i + 1) % 3]
        nx, nz = q[1] - p[1], p[0] - q[0]
        if nx * (cx - p[0]) + nz * (cz - p[1]) > 0:
            nx, nz = -nx, -nz
        if achse == "x":
            halbraum_weg(k, (0, p[0], p[1]), (0, nx, nz))
        else:
            halbraum_weg(k, (p[0], 0, p[1]), (nx, 0, nz))
    return k


# ---------- Gehäuse (steht auf der Unterkante, oben und unten offen) ----------
def z_rand(y):
    return HV + y * TI


def z_sitz(y):
    return HV + y * TI + W_SITZ / CO


def gehaeuse():
    umriss = lambda z0, z1: rund(0, W, 0, Y, z0, z1, R_GH)
    k = minus(umriss(0, 120), rund(WAND, W - WAND, WAND, Y - WAND, -1, 121, R_GH - WAND))
    # Auflageleisten fürs Deck: Unterseite steiler als 45°, ohne Stützen
    ya, yb = WAND - 0.2, 10.0
    leisten = keilprisma("x", [(ya, z_sitz(ya)), (yb, z_sitz(yb)), (ya, z_sitz(ya) - 9.0)], -1, W + 1)
    ya, yb = Y - WAND + 0.2, Y - 10.0
    plus(leisten, keilprisma("x", [(ya, z_sitz(ya)), (yb, z_sitz(yb)), (ya, z_sitz(ya) - 9.0)], -1, W + 1))
    for ua, ub in ((WAND - 0.2, 10.0), (W - WAND + 0.2, W - 10.0)):
        plus(leisten, auf_deck(keilprisma("v", [(ua, W_SITZ), (ub, W_SITZ), (ua, W_SITZ - 10.0)], 3, D - 3)))
    plus(k, schnitt(leisten, umriss(0, 120)))
    # Ecksäulen für Einsätze oben und unten
    for x, y in SAEULEN:
        plus(k, zyl(x, y, 0, 120, 8.0))
    # Oberseite schräg abschneiden, dann Deckfalz
    minus(k, auf_deck(quader(-50, W + 50, -60, D + 60, 0, 200)))
    u0, u1, v0, v1 = DECK
    minus(k, auf_deck(rund(u0 - 0.3, u1 + 0.3, v0 - 0.3, v1 + 0.3, W_SITZ, 30, R_GH - (u0 - 0.3))))
    for u, v in ECKEN:
        minus(k, auf_deck(zyl(u, v, W_SITZ - 9.0, 1.0, 2.0)))       # Einsatz M3 oben
    for x, y in SAEULEN:
        minus(k, zyl(x, y, -1, 11.0, 2.0))                          # Einsatz M3 unten
    # Rückwand: GX16 (Tropfen) und Durchlass für den USB-Stecker
    gx = tbm.createCylinderOrCone(P(65, Y - 9, 30), 0.81, P(65, Y + 1, 30), 0.81)
    dach = quader(65 - 6, 65 + 6, Y - 9, Y + 1, 30 - 6, 30 + 6)
    halbraum_weg(dach, (65, 0, 30.15 + 8.1 * math.sqrt(2)), (1, 0, 1))
    halbraum_weg(dach, (65, 0, 30.15 + 8.1 * math.sqrt(2)), (-1, 0, 1))
    halbraum_weg(dach, (65, 0, 30), (0, 0, -1))
    halbraum_weg(dach, (65 + 5.0, 0, 30), (1, 0, 0))
    halbraum_weg(dach, (65 - 5.0, 0, 30), (-1, 0, 0))
    minus(k, gx, dach)
    minus(k, quader(95 - 6.5, 95 + 6.5, Y - 9, Y + 1, 25.5, 34.5))
    minus(k, quader(50, 200, -1, 1.2, 14, 20))                       # Falz für den Akzentstreifen
    return k


def boden():
    """Drucklage: Unterseite auf dem Bett (z 0..4)."""
    k = rund(2.5, W - 2.5, 2.5, Y - 2.5, 0, 4, R_GH - 2.5)
    for x, y in SAEULEN:
        minus(k, zyl(x, y, -1, 5, 1.7), zyl(x, y, -1, 2.0, 3.3))
    for x in range(45, 166, 20):                                    # Schlitze für Kabelbinder (ESP32, ULN2003)
        for y in (45, 75, 105):
            minus(k, quader(x - 1.6, x + 1.6, y - 3, y + 3, -1, 5))
    # Stütze unters Deck neben dem Not-Aus (Oberseite in der Deckschräge, 0,2 mm Luft)
    stuetze = zyl(176, 80 * CO, 3.9, 120, 4.5)
    oben = auf_deck(quader(-10, 300, -10, 200, W_SITZ - 0.2, 150))
    m = adsk.core.Matrix3D.create()
    m.translation = V(0, 0, 0.4)                   # Boden liegt 4 mm unter dem Gehäuse
    tbm.transform(oben, m)
    minus(stuetze, oben, quader(160, 195, 0, 160, z_sitz(80 * CO + 4.5) + 4 - 1.2, 200))   # Spitze kappen
    plus(k, stuetze)
    return k


def oled_ausschnitt(k):
    """Glastasche; die vier Schraubenlöcher sind zu ihr hin offen (sonst 0,8-mm-Stege)."""
    ou, ov = OLED
    minus(k, quader(ou - 13.8, ou + 13.8, ov - 10, ov + 10, -1, 10))
    minus(k, quader(ou - 6.5, ou + 6.5, ov + 9, ov + 13.0, -1, 10))      # Stiftleiste (Lage am Modul prüfen)
    for du, dv in OLED_LOCH:
        minus(k, zyl(ou + du, ov + dv, -1, 10, 1.15),
              quader(ou + du - 1.15, ou + du + 1.15, min(ov + dv, ov + dv * 0.7), max(ov + dv, ov + dv * 0.7), -1, 10))


def deck():
    """Drucklage flach: z = w - W_SITZ (0..3)."""
    u0, u1, v0, v1 = DECK
    k = rund(u0, u1, v0, v1, 0, W_DECK - W_SITZ, R_GH - u0)
    zf = W_FELD - W_SITZ
    for a0, a1, b0, b1 in FELDER.values():
        minus(k, rund(a0 - 0.2, a1 + 0.2, b0 - 0.2, b1 + 0.2, zf, 10, 6.2))
    for u, v, d in LOECHER:
        minus(k, zyl(u, v, -1, 10, d / 2))
    oled_ausschnitt(k)
    for u, v in ECKEN:
        minus(k, zyl(u, v, -1, 10, 1.7))
    return k


# ---------- Schrift ----------
def schrift(texte):
    """texte: (Text, u, v, Höhe) -> ein Körper je Buchstabe, z 1,8..2,4."""
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    koerper = []
    for t, u, v, h in texte:
        sk = comp.sketches.add(comp.xYConstructionPlane)
        h = max(h * SKALA, 2.8)
        inp = sk.sketchTexts.createInput2(t, h / 10)
        inp.setAsMultiLine(P(u - 30, v - h, 0), P(u + 30, v + h, 0),
                           adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                           adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        inp.fontName = "Arial"    # Bahnschrift (variable Schrift) lässt sich nicht extrudieren
        inp.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = sk.sketchTexts.add(inp)
        ext = comp.features.extrudeFeatures.createInput(st, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        ext.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(D_FELD / 10))
        ext.setDistanceExtent(False, adsk.core.ValueInput.createByReal(SCHRIFT / 10))
        f = comp.features.extrudeFeatures.add(ext)
        neu = [tbm.copy(b) for b in f.bodies]
        bb = [b.boundingBox for b in neu]
        PRUEF.append((t, min(c.minPoint.x for c in bb) * 10, max(c.maxPoint.x for c in bb) * 10,
                      min(c.minPoint.y for c in bb) * 10, max(c.maxPoint.y for c in bb) * 10))
        koerper += neu
    occ.deleteMe()
    return koerper


def ring(u, v, r, breit):
    return minus(zyl(u, v, D_FELD, D_FELD + SCHRIFT, r + breit / 2), zyl(u, v, D_FELD - 1, D_FELD + 2, r - breit / 2))


def linie(u, v, winkel, r1, r2):
    a = math.radians(winkel)
    r = (r1 + r2) / 2
    return strich(u + r * math.sin(a), v + r * math.cos(a), winkel, r2 - r1, 0.9, D_FELD, D_FELD + SCHRIFT)


def feldplatte(name):
    """Drucklage flach: Platte z 0..1,8, Schrift 1,8..2,4 (dort Filamentwechsel)."""
    a0, a1, b0, b1 = FELDER[name]
    k = rund(a0, a1, b0, b1, 0, D_FELD, 6)
    texte, extra = [], []
    if name == "Feld_System":
        texte = [("SYSTEM", 34, 140, 5), ("AUS", 20, 127, 4), ("EIN", 48, 127, 4), ("SCHLÜSSEL", 34, 90, 4.2),
                 ("QUITTIEREN", 34, 26, 4.2)]
    elif name == "Feld_Fahren":
        texte = [("FAHREN", 80, 140, 5), ("ACHSE", 86, 66, 4.5), ("JOG", 119, 62, 4.5), ("TEMPO", 154, 66, 4.5),
                 ("MIN", 138, 77, 4), ("MAX", 169, 77, 4)]
        for i in range(7):                       # RS26: 30° je Raste
            a = math.radians(-90 + 30 * i)
            texte.append((str(i + 1), 86 + 20 * math.sin(a), 94 + 20 * math.cos(a), 4.8))
        for i in range(21):
            extra.append(linie(154, 94, -135 + 13.5 * i, 15.8, 17.4 if i % 5 else 19.0))
        extra += [quader(106.0, 111.0, 75.5, 76.5, D_FELD, D_FELD + SCHRIFT),          # Minus
                  quader(127.0, 132.0, 75.5, 76.5, D_FELD, D_FELD + SCHRIFT),          # Plus
                  quader(129.0, 130.0, 73.5, 78.5, D_FELD, D_FELD + SCHRIFT)]
    elif name == "Feld_Programm":
        texte = [("PROGRAMM", 119, 46.5, 4)]
        texte += [(t, u, 15.5, 3.8) for u, t in ((81, "REFERENZ"), (106, "SPEICHERN"), (132, "PAUSE"), (157, "START"))]
    else:
        texte = [("NOT-HALT", 210.5, 130, 8.2)]
        extra = [ring(210.5, 80, 25.0, 1.2)]
    plus(k, *(schrift(texte) + extra))
    for u, v, d in LOECHER:
        minus(k, zyl(u, v, -1, 10, d / 2))
    ou, ov = OLED
    if name == "Feld_Fahren":
        oled_ausschnitt(k)
    return k


def rahmen():
    ou, ov = OLED
    k = rund(ou - 19, ou + 19, ov - 15.5, ov + 15.5, 0, 4.0, 3)
    minus(k, quader(ou - 11.5, ou + 11.5, ov - 6.5, ov + 6.5, -1, 10))
    # Fenster ringsum 45° angefast (3 mm), damit der Rand die Anzeige bei schrägem Blick nicht verdeckt
    fase = quader(ou - 15, ou + 15, ov - 10, ov + 10, 1.0, 4.5)
    for sx, sy, halb in ((1, 0, 11.5), (-1, 0, 11.5), (0, 1, 6.5), (0, -1, 6.5)):
        halbraum_weg(fase, (ou + sx * halb, ov + sy * halb, 1.0), (sx, sy, -1))
    minus(k, fase)
    for du, dv in OLED_LOCH:
        minus(k, zyl(ou + du, ov + dv, -1, 3.4, 0.85))           # M2 selbstschneidend
    return k


def streifen():
    return quader(50.2, 199.8, 0.2, 5.8, 0, 2.2)


# ---------- bauen ----------
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name.startswith("Pult"):
        root.occurrences.item(i).deleteMe()

TEILE = {"Gehaeuse_Pult": gehaeuse(), "Boden_Pult": boden(), "Deck_Pult": deck(), "Rahmen_OLED": rahmen(),
         "Streifen_Pult": streifen()}
for n in FELDER:
    TEILE[n] = feldplatte(n)


def pruefe_schrift():
    """Jeder Text: >= 2 mm zum Feldrand, >= 1,5 mm zu Bedienteilen und zu anderen Texten."""
    teile = [(u, v, 10.0) for u, v, _ in TASTER] + [(34, 106, 11.0), (86, 94, 12.5), (154, 94, 12.5),
                                                    (119, 76, 6.5), (210.5, 80, 19.3)]
    ou, ov = OLED
    teile_k = [(ou - 19, ou + 19, ov - 15.5, ov + 15.5)]
    fehler = []
    for i, (t, x0, x1, y0, y1) in enumerate(PRUEF):
        a0, a1, b0, b1 = next(f for f in FELDER.values() if f[0] <= (x0 + x1) / 2 <= f[1] and f[2] <= (y0 + y1) / 2 <= f[3])
        rand = min(x0 - a0, a1 - x1, y0 - b0, b1 - y1)
        if rand < 2.0:
            fehler.append("%s: %.1f mm zum Feldrand" % (t, rand))
        for u, v, r in teile:
            d = math.hypot(u - min(max(u, x0), x1), v - min(max(v, y0), y1)) - r
            if d < 1.5:
                fehler.append("%s: %.1f mm zum Bedienteil bei (%g, %g)" % (t, d, u, v))
        for c0, c1, d0, d1 in teile_k + [(p[1], p[2], p[3], p[4]) for p in PRUEF[i + 1:]]:
            d = max(c0 - x1, x0 - c1, d0 - y1, y0 - d1)
            if d < 1.5:
                fehler.append("%s: %.1f mm zu Nachbar bei u %.0f v %.0f" % (t, d, c0, d0))
    print("Schriftpruefung:", "OK (%d Texte)" % len(PRUEF) if not fehler else fehler)


pruefe_schrift()


def komponente(name, liste):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    bf = occ.component.features.baseFeatures.add()
    bf.startEdit()
    for k, _ in liste:
        occ.component.bRepBodies.add(k, bf)
    bf.finishEdit()
    for i, (_, n) in enumerate(liste):
        occ.component.bRepBodies.item(i).name = n
    return occ


druck = komponente("Pult_Druckteile", [(k, n) for n, k in TEILE.items()])
os.makedirs(ZIEL, exist_ok=True)
for b in druck.component.bRepBodies:
    opt = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL, b.name + ".stl"))
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.isBinaryFormat = True
    design.exportManager.execute(opt)
    print("%-16s Koerper %d  %.1f cm3" % (b.name, b.lumps.count, b.volume))


# ---------- Zusammenbau mit Ansichtsteilen ----------
def heben(k, dz):
    k = tbm.copy(k)
    m = adsk.core.Matrix3D.create()
    m.translation = V(0, 0, dz / 10)
    tbm.transform(k, m)
    return k


bau = []          # (Körper, Name, Farbe)
def dazu(k, name, farbe, schraeg=True):
    bau.append((auf_deck(k) if schraeg else k, name, farbe))


dazu(TEILE["Gehaeuse_Pult"], "Gehaeuse", "hell", False)
dazu(heben(TEILE["Boden_Pult"], -4), "Boden", "dunkel", False)
dazu(heben(TEILE["Deck_Pult"], W_SITZ), "Deck", "dunkel")
st = tbm.copy(TEILE["Streifen_Pult"])
m = adsk.core.Matrix3D.create()
m.setToRotation(math.pi / 2, V(1, 0, 0), P(0, 0, 0))     # flach -> an die Vorderwand
t = adsk.core.Matrix3D.create()
t.translation = V(0, 1.2 / 10, 14.0 / 10)
m.transformBy(t)
tbm.transform(st, m)
dazu(st, "Streifen", "rot", False)

# Farbplatten: Platte und Schrift getrennt färben
for n in FELDER:
    voll = heben(TEILE[n], W_FELD)
    oben = schnitt(tbm.copy(voll), quader(-10, 300, -10, 200, W_FELD + D_FELD, 20))
    unten = schnitt(voll, quader(-10, 300, -10, 200, -10, W_FELD + D_FELD))
    gelb = n == "Feld_NotHalt"
    dazu(unten, n, "gelb" if gelb else "feld")
    dazu(oben, n + "_Schrift", "schwarz" if gelb else "weiss")
ou, ov = OLED
dazu(heben(TEILE["Rahmen_OLED"], W_FELD + D_FELD), "Rahmen", "schwarz")
dazu(quader(ou - 13, ou + 13, ov - 9, ov + 9, W_DECK - 1.5, W_DECK + 0.3), "Anzeige", "display")

w0 = W_FELD + D_FELD
for u, v, f in TASTER:
    dazu(minus(zyl(u, v, w0, w0 + 3, 10.0, 9.4), zyl(u, v, w0 + 1, w0 + 4, 7.8)), "K_Blende", "chrom")
    dazu(zyl(u, v, w0, w0 + 6, 7.5, 6.8), "K_Kappe", f)
for u, v in ((86, 94), (154, 94)):
    dazu(zyl(u, v, w0, w0 + 1.5, 12.5), "K_Scheibe", "chrom")
    dazu(zyl(u, v, w0 + 1.5, w0 + 16.5, 11.5, 10.8), "K_Knopf", "schwarz")
    a = -60 if u == 86 else -27
    dazu(strich(u + 5 * math.sin(math.radians(a)), v + 5 * math.cos(math.radians(a)), a, 8, 1.5, w0 + 16.5, w0 + 17), "K_Zeiger", "weiss")
dazu(zyl(119, 76, w0, w0 + 4, 6.5), "K_Mutter", "chrom")
dazu(tbm.createCylinderOrCone(P(119, 76, w0 + 3), 0.17, P(119, 76, w0 + 18), 0.29), "K_Hebel", "chrom")
dazu(zyl(34, 106, w0, w0 + 3, 11.0, 10.2), "K_Schloss", "chrom")
dazu(zyl(34, 106, w0 + 3, w0 + 8, 8.4), "K_Zylinder", "chrom")
dazu(strich(34, 106, -35, 4, 1.6, w0 + 8, w0 + 14), "K_Bart", "chrom")
dazu(strich(34, 106, -35, 12, 2.6, w0 + 14, w0 + 24), "K_Griff", "schwarz")
dazu(zyl(210.5, 80, w0, w0 + 6, 16.5), "K_NotAusRing", "schwarz")
dazu(zyl(210.5, 80, w0 + 6, w0 + 17, 10.5), "K_NotAusSchaft", "rot")
dazu(plus(zyl(210.5, 80, w0 + 17, w0 + 25, 19.3), zyl(210.5, 80, w0 + 25, w0 + 28, 19.3, 13.0)), "K_Pilz", "rot")
for u, v in ECKEN:
    dazu(minus(zyl(u, v, W_DECK, W_DECK + 1.6, 2.8, 2.2), zyl(u, v, W_DECK + 0.6, W_DECK + 3, 1.3)), "K_Schraube", "chrom")
for x, r in ((65, 9.5), (95, 6.0)):
    hinten = minus(tbm.createCylinderOrCone(P(x, Y - 0.1, 30), r / 10, P(x, Y + 4, 30), r / 10),
                   tbm.createCylinderOrCone(P(x, Y - 1, 30), r * 0.6 / 10, P(x, Y + 5, 30), r * 0.6 / 10))
    dazu(hinten, "K_Anschluss", "chrom", False)

FARBEN = {"hell": (200, 203, 208), "dunkel": (32, 34, 39), "feld": (68, 73, 82), "gelb": (240, 185, 10),
          "gelbtaste": (250, 205, 40), "rot": (200, 25, 30), "blau": (25, 90, 200), "gruen": (35, 160, 75),
          "weiss": (240, 240, 236), "schwarz": (16, 16, 18), "chrom": (175, 180, 188), "display": (30, 110, 180)}


def farbe(name):
    a = design.appearances.itemByName("Pult_" + name)
    if a is None:
        lib = app.materialLibraries.itemByName("Fusion Appearance Library") or app.materialLibraries.itemByName("Fusion 360 Appearance Library")
        a = design.appearances.addByCopy(lib.appearances.itemByName("Paint - Enamel Glossy (Yellow)"), "Pult_" + name)
    adsk.core.ColorProperty.cast(a.appearanceProperties.itemByName("Color")).value = adsk.core.Color.create(*FARBEN[name], 255)
    return a


zusammen = komponente("Pult", [(k, n) for k, n, _ in bau])
koerper = zusammen.component.bRepBodies
for i, (_, _, f) in enumerate(bau):
    koerper.item(i).appearance = farbe(f)

# Kollision: gedruckte Teile untereinander
druckk = [b for b in koerper if not b.name.startswith("K_") and b.name != "Anzeige"]
for i, a in enumerate(druckk):
    for b in druckk[i + 1:]:
        s = tbm.copy(a)
        tbm.booleanOperation(s, tbm.copy(b), B.IntersectionBooleanType)
        if s.faces.count and s.volume > 0.005:
            print("KOLLISION", a.name, b.name, "%.3f cm3" % s.volume)

# Ansichten
for o in root.occurrences:
    o.isLightBulbOn = o.component.name == "Pult"
vp = app.activeViewport
ziel = P(W / 2, Y / 2, 40)
for name, r, oben in (("schraeg", (-0.55, -1.0, 0.85), (0, 0, 1)), ("oben", (0, -SI, CO), (0, CO, SI)),
                      ("hinten", (0.6, 1.0, 0.6), (0, 0, 1)), ("seite", (1, 0, 0), (0, 0, 1))):
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    cam.target = ziel
    cam.eye = adsk.core.Point3D.create(ziel.x + 90 * r[0], ziel.y + 90 * r[1], ziel.z + 90 * r[2])
    cam.upVector = V(*oben)
    cam.isSmoothTransition = False
    vp.camera = cam
    vp.fit()
    adsk.doEvents()
    vp.refresh()
    opt = adsk.core.SaveImageFileOptions.create(r"C:\Claude\KI-Integrierter Roboter\docs\bilder\pult_fusion_%s.png" % name)
    opt.width, opt.height, opt.isBackgroundTransparent, opt.isAntiAliased = 1500, 1050, True, True
    vp.saveAsImageFileWithOptions(opt)
