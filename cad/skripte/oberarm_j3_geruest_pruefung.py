"""Prüfung Gerüst Oberarm J3 (nach oberarm_j3.py ausführen, Lage W2 = 0, W3 = 0).

0. Stand: jedes Paar Oberarm / Unterarm-Platzhalter / Kabelkern J2 / Säule J2 auf Überschneidung (> 0,5 mm³).
1. J2-Schwenk -52..+92° (Anschläge; Schritt 5°): alles, was mit dem Oberarm dreht, gegen Säule J2, Schulter V6, Bauraum J2
   und den festen Kabelkern J2.
2. J3-Schwenk -180..+180° (Schritt 5°, an den Grenzen 1°): Unterarm-Platzhalter gegen den Oberarm.
3. Endschalter: Winkelbereiche, in denen die Nocke den Klickpunkt überschreitet.
4. Fest gegen fest (10.12.): Kabelkern J2 mit Endschalter und Zusatzwand gegen die Säule J2 (Platte L mit dem Werkzeug
   aus Aenderung_Saeule_Platte_L ausgeschnitten) und Abstand aller Ecken des Schalters zur Haut der Wangenschale L.
5. Einbau (Gutachten R2 N8, 10.12.): Paket (Z72, Gelenkscheibe R, 2 x 608, Innenrohr, Distanzring) senkrecht von oben 150 mm in die
   Säule senken (Schritt 5 mm), danach die Kern-Kassette J2 von aussen 60 mm axial einschieben. Gegen die Säule ohne
   Teile, die erst danach kommen (Achse, Klemmscheiben, Anschlagschrauben M5 mit Gummiring, Riemen 5M auf der Z72).
Erwartete Berührungen (Riemen auf ihren Rädern) stehen in ERWARTET und werden nicht gemeldet.
"""
import math

root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
SCHNITT = adsk.fusion.BooleanTypes.IntersectionBooleanType
GRENZE = 0.5                                     # mm³


def _occ(name):
    for o in root.allOccurrences:
        if o.component.name == name:
            return o


def _box(b):
    bb = b.boundingBox
    return (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)


def _ueber(a, b):
    return all(a[i] <= b[i + 3] and b[i] <= a[i + 3] for i in range(3))


def _schnitt(a, b):
    x = tbm.copy(a)
    try:
        tbm.booleanOperation(x, tbm.copy(b), SCHNITT)
        bb = x.boundingBox
        if min(bb.maxPoint.x - bb.minPoint.x, bb.maxPoint.y - bb.minPoint.y, bb.maxPoint.z - bb.minPoint.z) < 0.005:
            return 0.0                    # nur Berührfläche (Dicke < 0,05 mm)
        return x.volume * 1000.0
    except Exception:
        return 0.0


ERWARTET = {frozenset(p) for p in (
    ("Riemen_5M_410_J3", "Unterarm_Z72_Kabeldose_Platzhalter"), ("Riemen_5M_410_J3", "Ritzel_5M_Z18_Kauf"),
    ("Riemen_3M_318_J3", "Doppelrad_GT2Z72_3MZ16"), ("Riemen_3M_318_J3", "Scheibe_3M_Z80"),
    ("Riemen_GT2_326_J3", "Doppelrad_GT2Z72_3MZ16"), ("Riemen_GT2_326_J3", "Ritzel_GT2_Z20_J3"),
    ("Z72_J2_mit_Kabeldose", "Riemen_5M_410_25"), ("Z72_J2_mit_Kabeldose", "Riemen_5M"),
    ("Scheibe_3M_Z80", "Welle_Z3_D8x124"),            # Welle als Rundstab gezeichnet, Z80 mit D-Bohrung (wie Säule)
    ("Motorkeil_2_0", "Motor_J3_17CS04A"),            # Quetschrippen 0,3 mm auf dem Bund (Presssitz, wie Säule)
    ("Anschlagschraube_M5_J3_R", "Gummiring_J3_R"), ("Anschlagschraube_M5_J3_L", "Gummiring_J3_L"),   # Ring auf Schraube
    ("Endschalter_J2_Rolle", "Z72_J2_mit_Kabeldose"),                  # Rolle auf der Nocke (Schalten, siehe unten)
    ("Endschalter_J3_Rolle", "Unterarm_Z72_Kabeldose_Platzhalter"),
)}
ANSCHLAG = ("Anschlagschraube_", "Gummiring_")
AUS_FEST = {"Oberarm_Fuss_Scheibe_R", "Oberarm_Fuss_Scheibe_L", "Scheibe_5M_Z72_Oberarm", "Welle_J2_Platzhalter",
            "Oberarm_Platzhalter"}

oa = _occ("Oberarm_J3")
ua = _occ("Unterarm_J3_Fuss_Platzhalter")
kj2 = _occ("Kabelkern_J2_fest")
PRUEF = {b.name: tbm.copy(b) for o in (oa, kj2) for b in o.bRepBodies if b.name.startswith("Pruef_")}
OA_K = [(b.name, tbm.copy(b)) for b in oa.bRepBodies if not b.name.startswith("Pruef_")]
UA_K = [(b.name, tbm.copy(b)) for b in ua.bRepBodies]
FEST = [(b.name, tbm.copy(b)) for b in kj2.bRepBodies if not b.name.startswith("Pruef_")]
_aend = _occ("Aenderung_Saeule_Platte_L")             # Vorschlag Säulenplatte L: Zusatzkörper zählen mit
if _aend:
    FEST += [(b.name, tbm.copy(b)) for b in _aend.bRepBodies if b.name.startswith("Zusatz_")]
for n in ("Saeule_J2", "Schulter_V6", "Saeule_J2_Bauraum_gefaltet_mitte50"):
    o = _occ(n)
    if o:
        FEST += [(b.name, tbm.copy(b)) for b in o.bRepBodies
                 if b.name not in AUS_FEST and not b.name.startswith("Riemenschutz_")]   # V6: nur Formplatzhalter


def paare(a, b, gleich=False):
    erg = []
    bb = [(n, k, _box(k)) for n, k in b]
    for i, (n1, k1) in enumerate(a):
        b1 = _box(k1)
        for j, (n2, k2, b2) in enumerate(bb):
            if gleich and j <= i:
                continue
            if frozenset((n1, n2)) in ERWARTET or not _ueber(b1, b2):
                continue
            v = _schnitt(k1, k2)
            if v > GRENZE:
                erg.append((n1, n2, round(v, 1)))
    return erg


# ---------------------------------------------------------------- 0. Stand
DREHT = OA_K + UA_K
STAND = paare(DREHT, DREHT, True) + paare(DREHT, FEST)

# ---------------------------------------------------------------- 1. J2-Schwenk
m = oa.transform2
W2_IST = math.degrees(math.atan2(m.getCell(0, 2), m.getCell(2, 2)))
FEST_BOX = [(n, k, _box(k)) for n, k in FEST]
J2_KOLL = {}
for w in [-52] + list(range(-50, 91, 5)) + [92]:     # Anschläge -52 / +92 (Software -50..+90)
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(w - W2_IST), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 20.0))
    for n, k in DREHT:
        kc = tbm.copy(k)
        tbm.transform(kc, t)
        bk = _box(kc)
        for fn, fk, fb in FEST_BOX:
            if frozenset((n, fn)) in ERWARTET or not _ueber(bk, fb):
                continue
            v = _schnitt(kc, fk)
            if v > GRENZE:
                J2_KOLL.setdefault((n, fn), []).append((w, round(v)))
J2_ERG = {"%s / %s" % p: (min(x[0] for x in v), max(x[0] for x in v), max(x[1] for x in v)) for p, v in J2_KOLL.items()}

# ---------------------------------------------------------------- 2. J3-Schwenk
p3 = adsk.core.Point3D.create(0, 0, 40.0)
p3.transformBy(oa.transform2)
mu = ua.transform2
W3_IST = math.degrees(math.atan2(mu.getCell(0, 2), mu.getCell(2, 2))) - W2_IST
OA_OHNE = [(n, k, _box(k)) for n, k in OA_K if not n.startswith(("Achse_J3", "Innenrohr_J3", "Distanzring_J3"))]
WINKEL = list(range(-180, 181, 5)) + list(range(-118, -104)) + list(range(130, 142))
J3_KOLL = {}
for psi in sorted(set(WINKEL)):
    t = adsk.core.Matrix3D.create()
    t.setToRotation(math.radians(psi - W3_IST), adsk.core.Vector3D.create(0, 1, 0), p3)
    for n, k in UA_K:
        kc = tbm.copy(k)
        tbm.transform(kc, t)
        bk = _box(kc)
        for on, ok, ob in OA_OHNE:
            if frozenset((n, on)) in ERWARTET or not _ueber(bk, ob):
                continue
            if _schnitt(kc, ok) > GRENZE:
                J3_KOLL.setdefault((n, on), []).append(psi)
_alle = sorted({p for v in J3_KOLL.values() for p in v})
frei_plus = min([p for p in _alle if p >= 0], default=999)
frei_minus = max([p for p in _alle if p <= 0], default=-999)
# ohne Anschlag (Stift und Gummiring): wie viel Luft bleibt hinter dem Anschlag?
_ohne = sorted({p for (a, b), v in J3_KOLL.items() if not (a.startswith(ANSCHLAG) or b.startswith(ANSCHLAG)) for p in v})


# ---------------------------------------------------------------- 3. Endschalter: wo drückt die Nocke über den Klickpunkt?
def _bereiche(liste):
    """[(winkel, gedrückt)] -> Text 'gedrückt a..b, frei c..d'."""
    out, start, zust, letzt = [], None, None, None
    for w, g in liste:
        if g != zust:
            if zust is not None:
                out.append("%s %g..%g" % ("gedrückt" if zust else "frei", start, letzt))
            start, zust = w, g
        letzt = w
    out.append("%s %g..%g" % ("gedrückt" if zust else "frei", start, letzt))
    return ", ".join(out)


SCHALTEN = {}
_nk2 = [k for n, k in OA_K if n == "Z72_J2_mit_Kabeldose"]
if "Pruef_Klickzone_J2" in PRUEF and _nk2:
    _l = []
    for w in [-52] + list(range(-50, -10, 10)) + list(range(-10, 16)) + list(range(20, 91, 10)) + [92]:
        t = adsk.core.Matrix3D.create()
        t.setToRotation(math.radians(w - W2_IST), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 20.0))
        kc = tbm.copy(_nk2[0]); tbm.transform(kc, t)
        _l.append((w, _schnitt(kc, PRUEF["Pruef_Klickzone_J2"]) > 0.05))
    SCHALTEN["J2"] = _bereiche(_l)
_nk3 = [k for n, k in UA_K if n == "Unterarm_Z72_Kabeldose_Platzhalter"]
if "Pruef_Klickzone_J3" in PRUEF and _nk3:
    _l = []
    for psi in [-111] + list(range(-110, -10, 10)) + list(range(-10, 16)) + list(range(20, 131, 10)) + [136]:
        t = adsk.core.Matrix3D.create()
        t.setToRotation(math.radians(psi - W3_IST), adsk.core.Vector3D.create(0, 1, 0), p3)
        kc = tbm.copy(_nk3[0]); tbm.transform(kc, t)
        _l.append((psi, _schnitt(kc, PRUEF["Pruef_Klickzone_J3"]) > 0.05))
    SCHALTEN["J3"] = _bereiche(_l)
# ---------------------------------------------------------------- 4. Fest gegen fest, Abstand zur Schalenhaut
_sae = _occ("Saeule_J2")
SAEULE_K = []
for b in _sae.bRepBodies:
    k = tbm.copy(b)
    if b.name == "Platte_L" and _aend:
        for wz in _aend.bRepBodies:
            if wz.name.startswith("Werkzeug_"):
                tbm.booleanOperation(k, tbm.copy(wz), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    SAEULE_K.append((b.name, k))
SCHALTER_K = [(b.name, tbm.copy(b)) for b in kj2.bRepBodies if not b.name.startswith("Pruef_")]
if _aend:
    SCHALTER_K += [(b.name, tbm.copy(b)) for b in _aend.bRepBodies if b.name.startswith("Zusatz_")]
FEST_FEST = paare(SCHALTER_K, SAEULE_K)
# Gutachten R3 Befund 4: Kassette, Schrauben, Klemmscheibe und Bündel J2 auch gegen die echten Schalen der Säule
# (Saeule_J2_Schalen; Schulter_V6 ist nur ein gefüllter Formplatzhalter, dort zählt nur der Hautabstand unten)
_sch = _occ("Saeule_J2_Schalen")
FEST_FEST += paare(SCHALTER_K, [(b.name, tbm.copy(b)) for b in (_sch.bRepBodies if _sch else [])])
HAUT = None
_v6 = _occ("Schulter_V6")
_sl = [b for b in _v6.bRepBodies if b.name == "Wange_Schale_L"] if _v6 else []
if _sl:
    _mm = app.measureManager
    HAUT = 999.0
    _aussen = []                                  # nur die Aussenhaut: die flache Innenseite (Normale +y) zählt nicht
    for f in _sl[0].faces:
        ok, nv = f.evaluator.getNormalAtPoint(f.pointOnFace)
        if nv.y < 0.9:
            _aussen.append(f)
    for n, b in [(b.name, b) for b in kj2.bRepBodies if b.name.startswith("Endschalter_J2")] + \
            ([(b.name, b) for b in _aend.bRepBodies if b.name.startswith("Zusatz_")] if _aend else []):
        for v in b.vertices:
            for f in _aussen:
                d = _mm.measureMinimumDistance(v.geometry, f).value * 10.0
                if d < HAUT:
                    HAUT, HAUT_WO = d, (n, round(v.geometry.x * 10, 1), round(v.geometry.y * 10, 1), round(v.geometry.z * 10, 1))
    HAUT = (round(HAUT, 1), HAUT_WO)
# ---------------------------------------------------------------- 5. Einbau
_spaeter = ("Achse_J2", "Klemmscheibe", "Anlaufscheibe", "Anschlagschraube", "Gummiring", "Riemen_5M", "Riemenschutz")
_saeule_einbau = [(n, k) for n, k in SAEULE_K if not n.startswith(_spaeter)]
_paket = [(b.name, tbm.copy(b)) for b in oa.bRepBodies
          if b.name in ("Z72_J2_mit_Kabeldose", "Gelenkscheibe_J2_R", "Lager_608_L_J2", "Lager_608_R_J2", "Innenrohr_J2",
                        "Distanzring_J2")]
_kass = [(b.name, tbm.copy(b)) for b in kj2.bRepBodies if b.name.startswith(("Kabelkern_J2", "Schraube_M3x12_Kern"))]
EINBAU = {}
for _art, _teile, _wege in (("Paket_runter", _paket, [(0, 0, d) for d in range(5, 151, 5)]),
                            ("Kassette_aussen", _kass, [(0, -d, 0) for d in range(5, 61, 5)])):
    for dx, dy, dz in _wege:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(dx / 10.0, dy / 10.0, dz / 10.0)
        _bew = []
        for n, k in _teile:
            kc = tbm.copy(k)
            tbm.transform(kc, m)
            _bew.append((n, kc))
        for n1, n2, v in paare(_bew, _saeule_einbau):
            EINBAU.setdefault("%s: %s / %s" % (_art, n1, n2), []).append(dz or -dy)
EINBAU = {k: (min(v), max(v)) for k, v in EINBAU.items()}
ERGEBNIS = {"Einbau": EINBAU, "Fest_gegen_fest": FEST_FEST, "Abstand_Haut_mm": HAUT, "Stand": STAND, "J2": J2_ERG, "J3_erste_plus": frei_plus, "J3_erste_minus": frei_minus,
            "J3_ohne_Anschlag_plus": min([p for p in _ohne if p >= 0], default=999),
            "J3_ohne_Anschlag_minus": max([p for p in _ohne if p <= 0], default=-999), "Schalten": SCHALTEN,
            "J3": {"%s / %s" % p: (min(v), max(v), len(v)) for p, v in J3_KOLL.items()}}
