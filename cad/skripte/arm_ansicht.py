"""Ansicht des ganzen Arms mit Verkleidung (NUR Formvorschau, keine Druckteile).

Kopiert die echten Koerper je Gelenk in die Komponente «Arm_Ansicht», legt um Oberarm und Unterarm
volle Huellkoerper im Stil V4/V6 (Low-Poly) und stellt den Arm in die POSE. Die Originale bleiben
unveraendert, sie werden nur ausgeblendet. Masse in mm, Rahmen wie oberarm_j3.py (J2 z 200, J3 z 400, J5 z 655).
Laeuft im gemeinsamen Namensraum nach allen anderen Skripten.
"""
import math

POSE = globals().get("POSE", {"J2": 12.0, "J3": 78.0, "J4": 0.0, "J5": 25.0, "J6": 0.0})
Z2, Z3, Z5 = 200.0, 400.0, 655.0
_BT = adsk.fusion.BooleanTypes


class _Dummy:                       # netz() sammelt Koerper je Komponente; hier nur die Form holen
    entityToken = "ansicht"


def form(name, punkte):
    k = netz(_Dummy, name, punkte)
    _wartend.pop("ansicht", None)
    return k


def seite(name, umriss, y0, y1, fase, voll=0.6):
    """Seitenschale: Umriss (x, z), senkrechte Wand bis voll * Dicke, dann Fase, ebene Deckflaeche."""
    ym = y0 + (y1 - y0) * voll
    return form(name, [(a, y, b) for a, b in umriss for y in (y0, ym)] + [(a, y1, b) for a, b in einziehen2(umriss, fase)])


def schnitte(name, liste):
    """Schale aus Rechteckschnitten mit gebrochenen Ecken: (z, x0, x1, y0, y1, fase)."""
    pts = []
    for z, a, b, c, d, f in liste:
        pts += [(a + f, c, z), (b - f, c, z), (b, c + f, z), (b, d - f, z), (b - f, d, z), (a + f, d, z), (a, d - f, z), (a, c + f, z)]
    return form(name, pts)


def _zyl(x, z, r, y0, y1):
    return tbm.createCylinderOrCone(adsk.core.Point3D.create(x * MM, y0 * MM, z * MM), r * MM,
                                    adsk.core.Point3D.create(x * MM, y1 * MM, z * MM), r * MM)


# ---------------------------------------------------------------- Schalen (Ruhelage, Arm senkrecht)
_u_r = [(-34, 274), (6, 274), (30, 300), (34, 400), (20, 432), (-14, 434), (-34, 418), (-60, 340), (-60, 300)]
_u_l = [(-30, 274), (22, 274), (44, 296), (34, 400), (20, 432), (-14, 434), (-32, 418), (-42, 340), (-42, 292)]
S2 = {"Schale_Oberarm_R": seite("a", _u_r, 55, 82, 7, 0.75),
      "Schale_Oberarm_L": seite("b", _u_l, -55, -68, 7),
      "Schale_Oberarm_Motor": schnitte("c", [(266, -84, -30, -30, 34, 8), (276, -94, -26, -34, 34.5, 8), (326, -94, -30, -34, 34.5, 8), (337, -84, -40, -28, 32, 8)]),
      "Schale_Oberarm_vorn": schnitte("d", [(272, -30, 40, -34.5, 34.5, 5), (280, -30, 50, -34.5, 34.5, 7), (345, -30, 48, -34.5, 34.5, 7)])}
for _k in ("Schale_Oberarm_Motor", "Schale_Oberarm_vorn"):
    tbm.booleanOperation(S2[_k], _zyl(0, Z3, 65.0, -36, 36), _BT.DifferenceBooleanType)      # Rad J3 dreht hier


def eng(koerper, z, luft, n=8):
    """Enger n-eckiger Schnitt um die Eckpunkte der Koerper, die Hoehe z beruehren."""
    q = [(v.x / MM, v.y / MM) for b in koerper
         if b.boundingBox.minPoint.z / MM <= z + 0.5 and b.boundingBox.maxPoint.z / MM >= z - 0.5
         for v in b.meshManager.displayMeshes.bestMesh.nodeCoordinates]
    ri = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    d = [max(x * c + y * s_ for x, y in q) + luft for c, s_ in ri]
    out = []
    for i in range(n):
        (c1, s1), (c2, s2), d1, d2 = ri[i], ri[(i + 1) % n], d[i], d[(i + 1) % n]
        det = c1 * s2 - s1 * c2
        out.append(((d1 * s2 - d2 * s1) / det, (c1 * d2 - c2 * d1) / det, z))
    return out


_ua = {c.component.name: c.component for o in root.occurrences if o.component.name == "Oberarm_J3" for c in o.component.occurrences}
_gj = [b for b in _ua["Unterarm_J4_Getriebe"].bRepBodies if "Kontrolle" not in b.name and not b.name.startswith("Kopf")]
_pl = list(_ua["Unterarm_Platten"].bRepBodies)
_unten = [(x, y, 466.0) for x, y in ((-26, -37), (32, -37), (39, -30), (39, 30), (32, 37), (-26, 37), (-33, 30), (-33, -30))]
S3 = {"Schale_Unterarm_hinten": form("e", _unten + eng(_gj + _pl, 482.0, 6.0) + eng(_gj, 520.0, 5.0) + eng(_gj, 565.0, 4.0) + eng(_gj, 575.0, 2.5))}
_h_r = [(-24, 582), (34, 582), (59, 606), (59, 646), (30, 686), (-14, 690), (-33, 668), (-33, 612)]
_h_l = [(-26, 582), (28, 582), (36, 600), (32, 676), (14, 690), (-14, 690), (-32, 676), (-35, 600)]
S4 = {"Schale_Handgabel_R": seite("f", _h_r, 34, 80, 9, 0.7),
      "Schale_Handgabel_L": seite("g", _h_l, -33.2, -45, 7),
      "Schale_Unterarm_vorn": schnitte("h", [(580, -36, 40, -33, 33, 9), (597, -35, 38, -33, 33, 8)])}
SCHALEN = {"J2": S2, "J3": S3, "J4": S4, "J5": {}, "J6": {}}

# ---------------------------------------------------------------- echte Koerper je Gelenk
_AUS = ("Kabel_Platzhalter", "Pruef_", "_Kontrolle", "Kopf_Holz", "Steckerfeld")
_occ = {o.component.name: o for o in root.occurrences}
GLIED = {k: [] for k in ("fest", "J2", "J3", "J4", "J5", "J6")}


def _dazu(ziel, koerper):
    GLIED[ziel] += [b for b in koerper if not any(s in b.name for s in _AUS)]


for c in _occ["Basis_J1"].childOccurrences:
    if c.component.name != "Basis_Testteile":
        _dazu("fest", c.bRepBodies)
for n in ("Saeule_J2", "Kabelkern_J2_fest"):
    _dazu("fest", _occ[n].bRepBodies)
for b in _occ["Schulter_V6"].bRepBodies:
    _dazu("J2" if b.name.startswith("Oberarm_Fuss") else "fest", [b])
_dazu("J2", _occ["Oberarm_J3"].bRepBodies)
_ch = {c.component.name: c for c in _occ["Oberarm_J3"].childOccurrences}
for n in ("Unterarm_Fuss_J3", "Unterarm_Platten"):
    _dazu("J3", _ch[n].bRepBodies)
for b in _ch["Unterarm_J4_Getriebe"].bRepBodies:
    _dazu("J4" if b.name in ("Rad_J4_Z64", "Zapfen_J4") else "J3", [b])
_dazu("J4", _ch["Unterarm_vorn_J5"].bRepBodies)
GLIED["J5"] += [b for b in GLIED["J4"] if b.name in ("Rad_J5_Z60", "Handzapfen_R", "Handzapfen_L")]
GLIED["J4"] = [b for b in GLIED["J4"] if b.name not in ("Rad_J5_Z60", "Handzapfen_R", "Handzapfen_L")]
for b in _ch["Hand_J6"].bRepBodies:
    _dazu("J6" if b.name in ("Rad_J6_Z80", "Klemmring_J6") else "J5", [b])
_dazu("J6", _ch["Hand_J6_Kopf"].bRepBodies)


FARBEN = {}
for _l in GLIED.values():
    for b in _l:
        _q = b.nativeObject or b
        FARBEN[b.entityToken] = design.appearances.itemByName(_q.appearance.name) or farbe("Anthrazit")
        if b.name.startswith("Riemen_"):
            FARBEN[b.entityToken] = farbe("Anthrazit")               # Riemen sind in echt schwarz


def _dreh(grad, achse, z):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(grad), V(*achse), adsk.core.Point3D.create(0, 0, z * MM))
    return m


def matrizen(p):
    """Lage je Glied: erst das aeusserste Gelenk drehen, dann die inneren."""
    kette = [("J2", (0, 1, 0), Z2), ("J3", (0, 1, 0), Z3), ("J4", (0, 0, 1), 0.0), ("J5", (0, 1, 0), Z5), ("J6", (0, 0, 1), 0.0)]
    out, vor = {"fest": adsk.core.Matrix3D.create()}, adsk.core.Matrix3D.create()
    for n, a, z in kette:
        m = _dreh(p.get(n, 0.0), a, z)
        m.transformBy(vor)
        out[n] = vor = m.copy()
    return out


def ansicht_bauen(p):
    for i in range(root.occurrences.count - 1, -1, -1):
        if root.occurrences.item(i).component.name == "Arm_Ansicht":
            root.occurrences.item(i).deleteMe()                      # nur die eigene Ansicht
    G = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    G.component.name = "Arm_Ansicht"
    M = matrizen(p)
    for g, liste in GLIED.items():
        c = G.component.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
        c.name = "Ansicht_" + g
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        namen = []
        for name, quelle, farb in [(b.name, b, FARBEN[b.entityToken]) for b in liste] + [(n, k, farbe("Weiss")) for n, k in SCHALEN.get(g, {}).items()]:
            t = tbm.copy(quelle)
            tbm.transform(t, M[g])
            c.bRepBodies.add(t, bf)
            namen.append((name, farb))
        bf.finishEdit()
        assert c.bRepBodies.count == len(namen), "Koerperzahl " + g
        for i, (name, farb) in enumerate(namen):                     # erst jetzt: Namen/Farben an Kopien gehen im Edit verloren
            c.bRepBodies.item(i).name = name
            c.bRepBodies.item(i).appearance = farb
    for o in root.occurrences:
        o.isLightBulbOn = o.component.name == "Arm_Ansicht"
    return G


ansicht_bauen(POSE)
