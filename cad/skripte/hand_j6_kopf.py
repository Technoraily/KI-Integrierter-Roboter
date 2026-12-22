"""Hand J6, Teil 2: drehender Kopf mit Servo-Riegel und Werkzeugplatte - ENTWURF (22.12.2026). Nach hand_j6.py im selben Namensraum.

Kupplungsfläche w 84, Teller Ø 80. Prinzip: Am Werkzeug sitzt mittig eine M4-Stahlschraube (Kopf zum Roboter). Der Servo (MG90S,
Masse aus der Erinnerung, vor dem Druck messen) schiebt eine Riegelplatte mit Schlüsselloch 5,5 mm unter den Schraubenkopf.
Die Keilfläche (4°) zieht das Werkzeug auf 3 Kugeln und ist selbsthemmend: hält ohne Strom. 3 Magnete zentrieren nur.
  Kopf_J6         Teller, vorn unten drucken. Servo und Riegel werden von hinten eingelegt
  Kopfdeckel_J6   Scheibe zwischen Rad und Kopf, hält Servo und Riegel (Scheibe unten)
  Riegel_J6       Riegelplatte (Vorderseite unten)
  Werkzeugplatte  Gegenstück, 4 x M3 auf r 16 für den Gabelgreifer
"""
WK, RK6, WR0, HUB6 = 84.0, 40.0, 67.2, 5.5             # Kupplungsfläche, Radius, Rückseite Kopf, Riegelhub
KUG6, MAG6, KON6 = (60, 180, 300), (0, 120, 240), [247.5 + 9 * i for i in range(6)]
pol = lambda r, g: (r * math.cos(math.radians(g)), r * math.sin(math.radians(g)))
S_K6 = [(6.0, 20.2), (-12.0, 15.0), (-18.5, 0.0), (-12.0, -15.0), (2.0, -18.5)]     # M3 x 10 ins Rad
SX, SY, SW_ = 10.6, -19.0, (67.3, 79.5)                # Servo: Körper 22,8 x 22,5 x 12,2, Ohren 32,2 lang, Welle längs y. Das innere Ohr 4 mm kürzen: dort fährt der Riegel durch
WX, WW = SX + 6.0, 73.4
servo = hq(SX, SX + 22.8, SY, SY + 22.5, *SW_)
VER(servo, hq(SX - 0.7, SX + 27.5, SY + 15.5, SY + 18.0, *SW_), zq(WX, U5 + WW, SY + 22.4, SY + 26.5, 5.9), zq(WX, U5 + WW, SY + 26.4, SY + 30.0, 2.4))
# Kopf
ko = hu(0, 0, WR0, WK, RK6)
WEG(ko, hq(SX - 0.3, SX + 23.1, SY - 0.3, SY + 22.8, WR0 - 1, 79.6), hq(SX - 5.0, SX + 27.8, SY + 15.2, SY + 18.3, WR0 - 1, 79.6))
WEG(ko, hq(SX - 0.5, SX + 14.0, SY + 22.0, 15.2, WR0 - 1, 79.6))                    # Kurbelraum
WEG(ko, hq(-12.8, 10.4, -7.7, 7.7, WR0 - 1, 79.6), hq(-13.4, 2.4, -9.8, 9.8, WR0 - 1, 76.3), hq(-4.3, 23.6, 7.0, 15.2, 73.8, 79.6), hq(-4.3, 23.6, 7.0, 15.2, WR0 - 1, 79.6))
WEG(ko, hu(0, 0, 70.0, 90.0, 3.9), kon(83.0, 3.9, 84.01, 5.0))
for g in KUG6:
    WEG(ko, hu(*pol(27.0, g), WK - 3.0, WK + 1, 3.1))
for g in MAG6:
    WEG(ko, hu(*pol(27.0, g), WK - 3.1, WK + 1, 3.1))
for g in KON6:
    WEG(ko, hu(*pol(34.5, g), WR0 - 1, WK + 1, 0.9))
WEG(ko, hp([(-9.0, -11.0), (-4.0, -11.0), (-4.0, -7.0), (-9.0, -7.0)], WR0 - 1, 72.0))
WEG(ko, hp([pol(29.5, 243), pol(29.5, 297)] + [pol(36.8, 243 + 6 * i) for i in range(10)], WR0 - 1, 72.0), hq(-7.6, -2.6, -32.0, -7.0, WR0 - 1, 71.0))   # Kabelraum Kontakte
WEG(ko, hu(*pol(33.0, 90), WK - 4.5, WK + 1, 1.55))                                 # Codierstift 3 x 6
for x, y in S_K6:
    WEG(ko, hu(x, y, WR0 - 1, 90.0, 1.7), hu(x, y, 70.4, 90.0, 3.1))
# Deckel
kd = hu(0, 0, 65.4, WR0, 28.5)
for s in (-1, 1):
    VER(kd, hq(-13.0, 2.0, min(s * 5.9, s * 9.5), max(s * 5.9, s * 9.5), WR0 - 0.1, 76.0))
WEG(kd, hu(0, 0, 60.0, 68.0, 5.8), hq(-7.6, -2.6, -29.0, -10.5, 60.0, 68.0))
for x, y in S_K6:
    WEG(kd, hu(x, y, 60.0, 80.0, 1.7))
# Riegel, gezeichnet in Stellung «zu»; auf = +HUB6 in x
ri = hq(-12.4, 4.2, -7.4, 7.4, 76.3, 79.5)
VER(ri, hq(-4.0, 4.2, 7.0, 15.0, 76.3, 79.5), hq(-4.0, 17.6, 11.4, 15.0, 74.2, 79.5))
WEG(ri, hu(-HUB6, 0, 70.0, 85.0, 3.9), hq(-HUB6, 0.0, -2.2, 2.2, 70.0, 85.0), hu(0, 0, 70.0, 85.0, 2.2))
_px = WX - HUB6 / 2
WEG(ri, hq(_px - 1.1, _px + 1.1, 11.0, 13.6, 73.0, 81.0))
_kl = math.tan(math.radians(4.0))                       # Keil: hinten dünner zum Loch hin
WEG(ri, py([(-13.0, U5 + 76.3 + 9.8 * _kl), (-HUB6, U5 + 76.3 + 9.8 * _kl), (4.3, U5 + 76.3), (4.3, U5 + 75.0), (-13.0, U5 + 75.0)], -5.0, 5.0))
# Werkzeugplatte
W0, W1 = WK + 0.4, WK + 8.4
wp = hu(0, 0, W0, W1, RK6)
_vt = 3.0 / math.sin(math.radians(45)) - 0.4
for g in KUG6:
    a_ = math.radians(g)
    _s = _vt * math.sqrt(2) * MM
    WEG(wp, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*pol(27.0, g), Z0 + U5 + W0), V(math.cos(a_), math.sin(a_), 0), V(-math.sin(a_) / math.sqrt(2), math.cos(a_) / math.sqrt(2), 1 / math.sqrt(2)), 10 * MM, _s, _s)))
for g in MAG6:
    WEG(wp, hu(*pol(27.0, g), W0 - 1, W0 + 3.1, 3.1))
for g in KON6:
    x, y = pol(34.5, g)
    WEG(wp, hu(x, y, W0 - 1, W1 + 1, 1.2), hu(x, y, W0 - 1, W0 + 1.3, 2.1), hp([(x + 2.5 * math.cos(math.radians(60 * i)), y + 2.5 * math.sin(math.radians(60 * i))) for i in range(6)], W1 - 1.8, W1 + 1))
WEG(wp, hu(*pol(33.0, 90), W0 - 1, W0 + 3.0, 1.75))
WEG(wp, hu(0, 0, W0 - 1, W1 + 1, 2.1), hp([(4.15 * math.cos(math.radians(60 * i)), 4.15 * math.sin(math.radians(60 * i))) for i in range(6)], W1 - 3.4, W1 + 1))
for g in (0, 90, 180, 270):
    WEG(wp, hu(*pol(16.0, g), W1 - 6.0, W1 + 1, 2.0))
W_SK = 76.45                                            # Unterseite Schraubenkopf M4 (Zylinderkopf Ø 7 x 4)
bolz = _eins(hu(0, 0, W_SK - 4.0, W_SK, 3.5), hu(0, 0, W_SK - 0.1, W1, 2.0))
T6K = {"Kopf_J6": (ko, 180), "Kopfdeckel_J6": (kd, 0), "Riegel_J6": (ri, 180), "Werkzeugplatte": (wp, 0)}
# ---------------- Prüfungen
SCHNITT_FEHLER.clear()


def _dx(k, d):
    m = adsk.core.Matrix3D.create()
    m.translation = V(d * MM, 0, 0)
    q = tbm.copy(k)
    tbm.transform(q, m)
    return q


pin = lambda f: zq(WX - HUB6 / 2 + f, U5 + WW + math.sqrt(16.0 - (f - HUB6 / 2) ** 2), 8.0, 13.4, 1.0)
kugel = [tbm.createSphere(P(*pol(27.0, g), Z0 + U5 + WK), 2.95 * MM) for g in KUG6]
stat = [(n, T6K[n][0]) for n in ("Kopf_J6", "Kopfdeckel_J6", "Werkzeugplatte")] + [("Servo", servo), ("Bolzen", bolz), ("Rad_J6_Z80", r80)]
INNEN_K = {}
for i, (a, ka) in enumerate(stat):
    for b, kb in stat[i + 1:]:
        v = _schnitt(ka, kb, (a, b))
        if v > 0.3:
            INNEN_K[a + " / " + b] = round(v, 1)
for f in (0.0, HUB6 / 2, HUB6):
    q = _dx(ri, f)
    for b, kb in stat + [("Pin", pin(f))]:
        v = _schnitt(q, kb, ("Riegel", b))
        if v > 0.3:
            INNEN_K["Riegel +%.1f / %s" % (f, b)] = round(v, 1)
    for b, kb in stat[:2]:
        v = _schnitt(pin(f), kb, ("Pin", b))
        if v > 0.3:
            INNEN_K["Pin +%.1f / %s" % (f, b)] = round(v, 1)
HALT_K = {}                                             # Werkzeug 2 mm nach vorn ziehen: zu = muss sperren, auf = muss frei sein
for n, f in (("zu", 0.0), ("auf", HUB6)):
    q = tbm.copy(bolz)
    m = adsk.core.Matrix3D.create()
    m.translation = V(0, 0, 2.0 * MM)
    tbm.transform(q, m)
    HALT_K[n] = round(_schnitt(q, _dx(ri, f), n), 1)
KUGEL_K = [round(_schnitt(k, wp, "Kugel"), 2) for k in kugel]                        # r 2,95: muss 0 sein
KUGEL_K += [_schnitt(tbm.createSphere(P(*pol(27.0, g), Z0 + U5 + WK), 3.05 * MM), wp, "Kugel") > 0.01 for g in KUG6]     # r 3,05: muss anliegen
LOCH_V.clear()
_lw = lambda x, y, w: (lambda a, r: (x + r * math.cos(a), y + r * math.sin(a), Z0 + U5 + w))
for i, (x, y) in enumerate(S_K6):
    _loch("Kopf_M3_%d" % i, ko, _lw(x, y, 69.0), 1.7, 3.5)
    _loch("Kopf_M3_vorn_%d" % i, ko, _lw(x, y, 81.5), 3.1, 1.2)
    _loch("Rad_Einsatz_%d" % i, r80, _lw(x, y, 62.0), 2.0, 3.0)
for g in KON6:
    _loch("Kontakt_%.1f" % g, ko, _lw(*pol(34.5, g), 80.0), 0.9, 1.2)
    _loch("Kontakt_W_%.1f" % g, wp, _lw(*pol(34.5, g), 88.0), 1.2, 1.2)
for g in (0, 90, 180, 270):
    _loch("Greifer_%d" % g, wp, _lw(*pol(16.0, g), 90.0), 2.0, 3.0)
LOCH_K = {n: v for n, v in LOCH_V.items() if not (v[0] and v[2])}
SCHWENK_K = {}
for n, k in {"Kopf_J6": ko, "Werkzeugplatte": wp}.items():
    for g in (110, 111, -85, -86):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(g), V(0, 1, 0), P(0, 0, Z0 + U5))
        q = tbm.copy(k)
        tbm.transform(q, m)
        tr = [f for f, b in fest6 if q.boundingBox.intersects(b.boundingBox) and _schnitt(q, b, (n, f)) > 0.3]
        if tr:
            SCHWENK_K[n + " %d" % g] = tr
_fest_h = [(n, k) for n, k in (("Lagerkopf_J6", lk), ("Ritzel", K6["Ritzel_J6"]), ("Motor", K6["Motor_J6"]))]
DREH_K = [(n, f) for n, k in (("Kopf_J6", ko), ("Kopfdeckel_J6", kd)) for f, b in _fest_h if _schnitt(hu(0, 0, 65.4 if "deckel" in n else WR0, 80.0, 28.5 if "deckel" in n else RK6), b, (n, f)) > 0.3]
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Hand_J6_Kopf":
        OA.occurrences.item(i).deleteMe()
UK6 = komp_dreh(OA, "Hand_J6_Kopf", 0.0, *J3C)
for n, (k, _r) in T6K.items():
    ablegen(UK6, n, tbm.copy(k), "Weiss" if n == "Kopf_J6" else "Anthrazit")
for n, k in (("Servo_Riegel", servo), ("Bolzen_M4", bolz)):
    ablegen(UK6, n, tbm.copy(k), "Motor" if "Servo" in n else "Stahl")
einfuegen()
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Hand_J6_Kopf":
        root.occurrences.item(i).deleteMe()
_o7 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o7.component.name = "_STL_Hand_J6_Kopf"
_z_alt, ZIEL_UF = ZIEL_UF, os.path.join(os.path.dirname(ZIEL_UF.rstrip("/\\")), "Hand_J6")
stl_ablage(_o7, T6K)
ZIEL_UF = _z_alt
ERGEBNIS_K6 = {"innen": INNEN_K, "halt": HALT_K, "kugel": KUGEL_K, "schwenk": SCHWENK_K, "dreh": DREH_K, "loch": LOCH_K, "fehler": list(SCHNITT_FEHLER), "teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, (k, _r) in T6K.items()}}
