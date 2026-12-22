"""Ansicht des ganzen Arms mit Verkleidung (keine Druckteile).

Sortiert die echten Koerper je Gelenk (GLIED). ansicht_bauen(POSE) kopiert sie mit den Schalen aus schalen_arm.py
in die Komponente «Arm_Ansicht» und stellt den Arm in die POSE. Aufruf ueber ansicht_schalen(POSE) in schalen_arm.py. Die Originale bleiben
unveraendert, sie werden nur ausgeblendet. Masse in mm, Rahmen wie oberarm_j3.py (J2 z 200, J3 z 400, J5 z 655).
Laeuft im gemeinsamen Namensraum nach allen anderen Skripten.
"""
import math

POSE = globals().get("POSE", {"J2": 12.0, "J3": 78.0, "J4": 0.0, "J5": 25.0, "J6": 0.0})
Z2, Z3, Z5 = 200.0, 400.0, 655.0

SCHALEN = {"J1": {}, "J2": {}, "J3": {}, "J4": {}, "J5": {}, "J6": {}}      # fuellt schalen_arm.py

# ---------------------------------------------------------------- echte Koerper je Gelenk
_AUS = ("Kabel_Platzhalter", "Schluessel", "Pruef_", "_Kontrolle", "Kopf_Holz", "Steckerfeld")
_occ = {o.component.name: o for o in root.occurrences}
GLIED = {k: [] for k in ("fest", "J1", "J2", "J3", "J4", "J5", "J6")}


def _dazu(ziel, koerper):
    GLIED[ziel] += [b for b in koerper if not any(s in b.name for s in _AUS)]


for c in _occ["Basis_J1"].childOccurrences:
    if c.component.name != "Basis_Testteile":
        _dazu("J1" if "Drehteil" in c.component.name else "fest", c.bRepBodies)
for n in ("Saeule_J2", "Kabelkern_J2_fest"):
    _dazu("J1", _occ[n].bRepBodies)
for b in _occ["Schulter_V6"].bRepBodies:
    _dazu("J2" if b.name.startswith("Oberarm_Fuss") else "J1", [b])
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
        if b.name == "Body1":
            FARBEN[b.entityToken] = farbe("Weiss")                   # Gehaeuse_J4_unten (Name und Farbe gehen beim Einfuegen verloren)
        if b.name.startswith("Riemen_"):
            FARBEN[b.entityToken] = farbe("Anthrazit")               # Riemen sind in echt schwarz


def _dreh(grad, achse, z):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(grad), V(*achse), adsk.core.Point3D.create(0, 0, z * MM))
    return m


def matrizen(p):
    """Lage je Glied: erst das aeusserste Gelenk drehen, dann die inneren."""
    kette = [("J1", (0, 0, 1), 0.0), ("J2", (0, 1, 0), Z2), ("J3", (0, 1, 0), Z3), ("J4", (0, 0, 1), 0.0), ("J5", (0, 1, 0), Z5), ("J6", (0, 0, 1), 0.0)]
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
        for name, quelle, farb in [(b.name, b, FARBEN[b.entityToken]) for b in liste] + [(n, k, farbe("Anthrazit" if n.startswith("Rand_") else "Weiss")) for n, k in SCHALEN.get(g, {}).items()]:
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

