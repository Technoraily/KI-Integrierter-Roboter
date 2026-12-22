"""Unterarm-Fuss an J3 - ECHTE Druckteile (22.12.2026). Nach oberarm_j3.py im selben Namensraum ausführen.

Zwei Teile wie der Oberarm-Fuss an J2 (gleiche Funktion fuss()), aber Dose r 40, Nut r 48 und ohne Polster:
  Z72_J3_mit_Kabeldose  (Druck: Fläche y +14 auf dem Bett)
  Gelenkscheibe_J3_R    (Druck: Fläche y +14 auf dem Bett)
Die Seitenplatten des Unterarms (8 mm, |y| 25..33) liegen bündig versenkt in einer Tasche im freien vorderen Sektor:
Bogennut und Nockenbahn enden passend zum Anschlag J3 −106°/+136° (Winkel stehen im Skript). Je Seite 4 x M3 in Einsätze Ø 4 x 6,5.
"""
W_TASCHE_UA = (60.5, 119.5)               # Rand der Seitenplatte neben den Schrauben >= 3,5 mm
R_TASCHE_UA = 43.0
W_SCHR_UA = (66.6, 77.3, 102.7, 113.4)      # innen 3,7 mm Wand zum Kabelschlitz (vorher 3,4)
R_SCHR_UA = 53.5
Y_GRUND_UA = 25.0
W3S = (W_STIFT_J3 + J3_ANSCHLAG[0], W_STIFT_J3 + J3_ANSCHLAG[1])

uf_z72, uf_r = fuss(J3C, True, W3S, R_DOSE_J3, PARK_R_J3, mit_polster=False,
                    nocke_=(W_SCHALTER_J3, J3_ANSCHLAG[0] - 6.0, J3_ANSCHLAG[1] + 3.0))
for s, k in ((-1, uf_z72), (1, uf_r)):
    tbm.booleanOperation(k, sektor(J3C, R_TASCHE_UA, R_FUSS + 2.0, *W_TASCHE_UA,
                                   *sorted((s * Y_GRUND_UA, s * (YP + 3.0))), 8), DIFF)
    for w in W_SCHR_UA:                         # zuletzt gebohrt, nach allen Verschmelzungen
        tbm.booleanOperation(k, zyl_y(*armpunkt(J3C, R_SCHR_UA, w), s * (Y_GRUND_UA + 1.0), s * (Y_GRUND_UA - 6.5), 2.0), DIFF)

# Druckprüfung 22.12.: aussen am Bandaustritt blieb unter der Tasche ein Steg 12 x 2 x 4 mm -> Austritt nach aussen offen
_x0, _z0 = J3C
tbm.booleanOperation(uf_z72, quader(_x0 - B_BAND_AUS / 2, _x0 + B_BAND_AUS / 2, -YP - 1.0, -17.0, _z0 + 58.0, _z0 + 68.0), DIFF)

# Der Rand auf dem 60°-Kegel lief unter der Tasche scharf aus (Splitter an den Ecken des Austritts). Eine ebene Abflachung
# bei 59,3 mm statt Stufen: Übergang zum Rand ca. 160°, keine senkrechten Kanten (zwei Fassungen mit Stufen fielen durch).
tbm.booleanOperation(uf_z72, quader(_x0 - 40.0, _x0 + 40.0, -YP - 1.0, -18.9, _z0 + 59.3, _z0 + 70.0), DIFF)

# ---- Prüfungen
PUNKT = lambda k, x, y, z: k.pointContainment(P(x, y, z)) == adsk.fusion.PointContainment.PointOutsidePointContainment
LOCH = {}
for n, s, k in (("L", -1, uf_z72), ("R", 1, uf_r)):
    for w in W_SCHR_UA:
        x, z = armpunkt(J3C, R_SCHR_UA, w)
        frei = all(PUNKT(k, x + dx, s * yy, z + dz) for yy in (19.0, 22.0, 24.9) for dx, dz in ((0, 0), (1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8)))
        wand = [not PUNKT(k, x + 5.4 * math.cos(a), s * 22.0, z + 5.4 * math.sin(a)) for a in [math.pi * i / 8 for i in range(16)]]
        LOCH["%s %.1f" % (n, w)] = (frei, "%d/16" % sum(wand))
    for i in range(6):
        x, z = armpunkt(J3C, 25.0, 30.0 + 60.0 * i)
        LOCH["%s r25 %d" % (n, i)] = PUNKT(k, x, 10.0 if n == "L" else 20.0, z)


SCHNITT_FEHLER = []                         # Gutachten R1 W2: ein gescheiterter Schnitt darf nie als «frei» gelten


def _schnitt(a, b, wo):
    k = tbm.copy(a)
    try:
        if not tbm.booleanOperation(k, b, INTER):
            SCHNITT_FEHLER.append((wo, "False"))
            return 0.0
        return k.volume * 1000.0
    except Exception as ex:
        SCHNITT_FEHLER.append((wo, str(ex)[:80]))
        return 0.0


_aus = ("Riemen_5M_410_J3", "Endschalter_J3_Rolle")   # gewollt: Riemen auf Rad, Rolle auf Nocke
_f2 = [(b.name, b) for b in OA.bRepBodies if not b.name.startswith("Pruef_") and b.name not in _aus]
SCHWENK_UF = {}
for w in (-108.0, -107.0, -106.0, -90.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0, 120.0, 135.0, 136.0, 137.0, 138.0):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(w), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
    for n, k in (("Z72", uf_z72), ("ScheibeR", uf_r)):
        q = tbm.copy(k)
        tbm.transform(q, m)
        for fn, f in _f2:
            if q.boundingBox.intersects(f.boundingBox):
                v = _schnitt(q, f, (n, fn, w))
                if v > 0.5:
                    SCHWENK_UF.setdefault(n + " / " + fn, []).append((w, round(v, 1)))

# ---- Ablegen und STL in Drucklage
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Unterarm_Fuss_J3":
        OA.occurrences.item(i).deleteMe()
UF = komp_dreh(OA, "Unterarm_Fuss_J3", 0.0, *J3C)
TEILE_UF = {"Z72_J3_mit_Kabeldose": (uf_z72, -90.0), "Gelenkscheibe_J3_R": (uf_r, 90.0)}
BERICHT_UF = {}
for n, (k, w) in TEILE_UF.items():
    ablegen(UF, n, tbm.copy(k), "Anthrazit")
einfuegen()
ZIEL_UF = r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Unterarm_J4"
os.makedirs(ZIEL_UF, exist_ok=True)
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Unterarm":
        root.occurrences.item(i).deleteMe()
_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_occ.component.name = "_STL_Unterarm"
for n, (k, w) in TEILE_UF.items():
    q = tbm.copy(k)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(w), V(1, 0, 0), P(0, 0, 0))
    tbm.transform(q, m)
    bb = q.boundingBox
    t = adsk.core.Matrix3D.create()
    t.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
    tbm.transform(q, t)
    bf = _occ.component.features.baseFeatures.add()
    bf.startEdit()
    _occ.component.bRepBodies.add(q, bf)
    bf.finishEdit()
    b = _occ.component.bRepBodies.item(_occ.component.bRepBodies.count - 1)
    b.name = n
    o = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL_UF, n + ".stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    o.isBinaryFormat = True
    design.exportManager.execute(o)
    bb = b.boundingBox
    BERICHT_UF[n] = (b.lumps.count, [round(10 * (getattr(bb.maxPoint, c) - getattr(bb.minPoint, c)), 1) for c in "xyz"], round(b.volume * 1.24))
_occ.isLightBulbOn = False
ERGEBNIS_UF = {"Loecher": LOCH, "Schwenk": SCHWENK_UF, "Schnittfehler": SCHNITT_FEHLER, "Koerper/Masse/g voll": BERICHT_UF}
