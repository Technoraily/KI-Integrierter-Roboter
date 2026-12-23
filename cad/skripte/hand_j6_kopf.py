"""Hand J6, Teil 2: drehender Kopf mit Servo-Riegel und Werkzeugplatte - ENTWURF (22.12.2026). Nach hand_j6.py im selben Namensraum.

Kupplungsfläche 81 mm vor J5 (Kopf-w 84), Teller Ø 80. Prinzip: Am Werkzeug sitzt mittig eine M4-Stahlschraube (Kopf zum Roboter). Der Servo (MG90S,
Masse aus der Erinnerung, vor dem Druck messen) schiebt eine Riegelplatte mit Schlüsselloch 5,5 mm unter den Schraubenkopf.
Die Keilfläche (4°) zieht das Werkzeug auf 3 Kugeln und ist selbsthemmend: hält ohne Strom. 3 Magnete zentrieren nur.
  Kopf_J6         Teller, vorn unten drucken. Servo und Riegel werden von hinten eingelegt
  Kopfdeckel_J6   Scheibe zwischen Rad und Kopf, hält Servo und Riegel (Scheibe unten)
  Riegel_J6       Riegelplatte (Vorderseite unten)
  Werkzeugplatte  Gegenstück, 4 x M3 auf r 16 für den Gabelgreifer
"""
UK = U5 - 3.0                                           # der Kopf ist in eigenen w-Massen gezeichnet: Kopf-w = Hand-w + 3
ku = lambda x, y, w0, w1, r: zyl_u(x, y, UK + w0, UK + w1, r)
kq = lambda x0, x1, y0, y1, w0, w1: quader_u(x0, x1, y0, y1, UK + w0, UK + w1)
kp = lambda pts, w0, w1: pu(pts, UK + w0, UK + w1)
kk = lambda w0, r0, w1, r1, x=0.0, y=0.0: tbm.createCylinderOrCone(P(x, y, Z0 + UK + w0), r0 * MM, P(x, y, Z0 + UK + w1), r1 * MM)
WK, RK6, WR0, HUB6 = 84.0, 40.0, 67.2, 5.5             # Kupplungsfläche, Radius, Rückseite Kopf, Riegelhub
KUG6, MAG6, KON6 = (60, 180, 300), (0, 120, 240), [247.5 + 9 * i for i in range(6)]
pol = lambda r, g: (r * math.cos(math.radians(g)), r * math.sin(math.radians(g)))
S_K6 = [(4.0, 19.8), (-7.0, 18.5), (-16.5, 12.0), (-16.5, -12.0), (2.0, -18.5)]     # M3 x 10 ins Rad
SX, SY, SW_ = 10.6, -19.0, (67.3, 79.5)                # Servo: Körper 22,8 x 22,5 x 12,2, Ohren 32,2 lang, Welle längs y. Das innere Ohr 4 mm kürzen: dort fährt der Riegel durch
WX, WW = SX + 6.0, 73.4
servo = kq(SX, SX + 22.8, SY, SY + 22.5, *SW_)
VER(servo, kq(SX - 0.7, SX + 27.5, SY + 15.5, SY + 18.0, *SW_), zq(WX, UK + WW, SY + 22.4, SY + 26.5, 5.9), zq(WX, UK + WW, SY + 26.4, SY + 30.0, 2.4))
# Kopf
ZWOELF = [pol(40.7, 30 * i) for i in range(12)]         # 12-Eck passend zum Arm, Ecke bei 0 Grad (Servo-Ohr)
ko = kp(ZWOELF, WR0, WK)
WEG(ko, kq(SX - 0.3, SX + 23.1, SY - 0.3, SY + 22.8, WR0 - 1, 79.6), kq(SX - 5.0, SX + 27.8, SY + 15.2, SY + 18.3, WR0 - 1, 79.6))
WEG(ko, kq(SX - 0.5, SX + 14.0, SY + 22.0, 15.2, WR0 - 1, 79.6))                    # Kurbelraum
WEG(ko, kq(-12.8, 10.4, -7.7, 7.7, WR0 - 1, 79.6), kq(-11.4, 2.4, -9.8, 9.8, WR0 - 1, 76.3), kq(-12.4, -6.2, -1.4, 11.8, WR0 - 1, 76.3), kq(-4.3, 23.6, 7.0, 15.2, 73.8, 79.6), kq(-4.3, 23.6, 7.0, 15.2, WR0 - 1, 79.6))
WEG(ko, ku(0, 0, 70.0, 90.0, 3.9), kk(83.0, 3.9, 84.01, 5.0))
for g in KUG6:
    WEG(ko, ku(*pol(27.0, g), WK - 3.0, WK + 1, 3.1))
for g in MAG6:
    WEG(ko, ku(*pol(27.0, g), WK - 3.1, WK + 1, 3.1))
for g in KON6:
    WEG(ko, ku(*pol(34.5, g), WR0 - 1, WK + 1, 0.9))
WEG(ko, kp([(-9.0, -11.0), (-4.0, -11.0), (-4.0, -7.0), (-9.0, -7.0)], WR0 - 1, 72.0))
_kr = kp([pol(29.5, 243), pol(29.5, 297)] + [pol(36.8, 243 + 6 * i) for i in range(10)], WR0 - 1, 72.0)
WEG(_kr, ku(0, 0, 60.0, 75.0, 29.9))                    # innen als Bogen: der Halbring darunter bleibt auf vollem Material
WEG(ko, _kr, kq(-7.6, -2.6, -32.0, -7.0, WR0 - 1, 71.0))   # Kabelraum Kontakte
WEG(ko, ku(*pol(33.0, 90), WK - 4.5, WK + 1, 1.55))                                 # Codierstift 3 x 6
for x, y in S_K6:
    WEG(ko, ku(x, y, WR0 - 1, 90.0, 1.7), ku(x, y, 71.0, 90.0, 3.1), kk(69.6, 1.7, 71.01, 3.1, x, y))
for g in (97.0, 113.0):                                # Kamerahalter: 2 Einsätze von der Seite in den Rand
    WEG(ko, tbm.createCylinderOrCone(P(*pol(33.5, g), Z0 + UK + 72.5), 2.0 * MM, P(*pol(41.0, g), Z0 + UK + 72.5), 2.0 * MM))
# Nullpunkt J6: halber Ring, die Flanke liegt bei J6 = 0 über dem Schalter (90 Grad). So ist immer klar, auf welcher Seite J6 steht
for d_, h_ in ((0.0, 0.9), (2.0, 1.8), (4.0, 2.6)):
    _hr = ku(0, 0, WR0 - h_, WR0 + 0.1, 29.2)
    WEG(_hr, ku(0, 0, 60.0, 70.0, 27.5), kq(0.0, 40.0, -40.0, 40.0, 60.0, 70.0), kp([(0.1, 0.0)] + [pol(45.0, a) for a in (89.9, 90 + d_ + 0.05)], 60.0, 70.0), kp([(0.1, 0.0)] + [pol(45.0, a) for a in (270.1, 270 - d_ - 0.05)], 60.0, 70.0))
    VER(ko, _hr)
# Deckel
kd = ku(0, 0, 65.4, WR0, 27.0)
for s in (-1, 1):
    for x0, x1 in ((-6.0, 2.0),) if s > 0 else ((-11.0, -8.0), (-2.2, 2.0)):      # Lücke für das Kabel zu den Kontakten
        VER(kd, kq(x0, x1, min(s * 5.9, s * 9.5), max(s * 5.9, s * 9.5), WR0 - 0.1, 76.0))
for x0, x1 in ((-12.2, -10.7), (-7.9, -6.4)):           # zwei Stege halten den Riegelschalter, dazwischen die Anschlüsse
    VER(kd, kq(x0, x1, -1.0, 11.4, WR0 - 0.1, 69.2))
WEG(kd, kq(-10.6, -8.0, -0.5, 11.0, 60.0, 68.0), kq(-9.0, -4.0, 0.0, 3.0, 60.0, 68.0))
for s in (-1, 1):
    WEG(kd, kq(6.6, 8.6, s * 2.9 - 0.8, s * 2.9 + 0.8, 60.0, 68.0))      # Kabelbinder 2,5: Zugentlastung
WEG(kd, ku(0, 0, 60.0, 68.0, 5.8), kq(-7.6, -2.6, -29.0, -10.5, 60.0, 68.0))
for x, y in S_K6:
    WEG(kd, ku(x, y, 60.0, 80.0, 1.7))
# Riegel, gezeichnet in Stellung «zu»; auf = +HUB6 in x
ri = kq(-12.4, 4.2, -7.4, 7.4, 76.3, 79.5)
VER(ri, kq(-4.0, 4.2, 7.0, 15.0, 76.3, 79.5), kq(-4.0, 17.6, 11.4, 15.0, 74.2, 79.5))
WEG(ri, ku(-HUB6, 0, 70.0, 85.0, 3.9), kq(-HUB6, 0.0, -2.2, 2.2, 70.0, 85.0), ku(0, 0, 70.0, 85.0, 2.2))
_px = WX - HUB6 / 2
WEG(ri, kq(_px - 1.1, _px + 1.1, 11.0, 13.6, 73.0, 81.0))
_kl = math.tan(math.radians(4.0))                       # Keil: hinten dünner zum Loch hin
WEG(ri, py([(-13.0, UK + 76.3 + 9.8 * _kl), (-HUB6, UK + 76.3 + 9.8 * _kl), (4.3, UK + 76.3), (4.3, UK + 75.0), (-13.0, UK + 75.0)], -5.0, 5.0))
for s in (-1, 1):                                       # Rampe hinten am linken Ende: drückt den Schalter ab ca. 2 mm vor «zu»
    WEG(ri, py([(-12.5, UK + 76.2), (-11.0, UK + 76.2), (-12.5, UK + 77.7)], *sorted((s * 5.0, s * 8.0))))
# Werkzeugplatte
W0, W1 = WK + 0.4, WK + 7.4
wp = kp(ZWOELF, W0, W1)
VER(wp, kq(-40.7, 40.7, -16.0, 16.0, W0, W1))           # 23.12. (Gutachten Schiene K1): an +-x gerade Flügel, 32 mm lang
_vt = 3.0 / math.sin(math.radians(45)) - 0.4
for g in KUG6:
    a_ = math.radians(g)
    _s = _vt * math.sqrt(2) * MM
    WEG(wp, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*pol(27.0, g), Z0 + UK + W0), V(math.cos(a_), math.sin(a_), 0), V(-math.sin(a_) / math.sqrt(2), math.cos(a_) / math.sqrt(2), 1 / math.sqrt(2)), 10 * MM, _s, _s)))
for g in MAG6:
    WEG(wp, ku(*pol(27.0, g), W0 - 1, W0 + 3.1, 3.1))
for g in KON6:
    x, y = pol(34.5, g)
    WEG(wp, ku(x, y, W0 - 1, W1 + 1, 1.2), ku(x, y, W0 - 1, W0 + 1.3, 2.1), kp([(x + 2.5 * math.cos(math.radians(60 * i)), y + 2.5 * math.sin(math.radians(60 * i))) for i in range(6)], W1 - 1.8, W1 + 1))
WEG(wp, ku(*pol(33.0, 90), W0 - 1, W0 + 3.0, 1.75))
WEG(wp, ku(0, 0, W0 - 1, W1 + 1, 2.1), kp([(4.15 * math.cos(math.radians(60 * i)), 4.15 * math.sin(math.radians(60 * i))) for i in range(6)], W1 - 3.4, W1 + 1))
for g in (0, 90, 180, 270):
    WEG(wp, ku(*pol(16.0, g), W1 - 5.8, W1 + 1, 2.0))
for s in (-1, 1):                                       # Nut fuer die Werkzeugablage (schiene_j0.py): haelt das Werkzeug beim Abheben unten
    # 23.12.: statt Nut (Lippe lief auf 0 aus, Höhenfenster < 1 mm) eine 45°-Schräge zur Kupplungsseite: z über der
    # Werkzeugseite = 3,6 - (|x| - 37). Die Zungen der Ablage liegen parallel darüber (Luft 2,9 mm in der Höhe).
    WEG(wp, py([(s * 37.0, UK + W1 - 3.6), (s * 42.0, UK + W1 + 1.4), (s * 42.0, UK + W0 - 1.0), (s * 37.0, UK + W0 - 1.0)], -25.0, 25.0))
W_SK = 76.45                                            # Unterseite Schraubenkopf M4 (Zylinderkopf Ø 7 x 4)
bolz = _eins(ku(0, 0, W_SK - 4.0, W_SK, 3.5), ku(0, 0, W_SK - 0.1, W1, 2.0))
# Kamerahalter, gezeichnet bei 0 Grad, dann auf 105 Grad gedreht; Neigung 20 Grad zum Werkzeug hin
C2, S2 = math.cos(math.radians(20)), math.sin(math.radians(20))
kh = py([(38.0, UK + 67.3), (45.5, UK + 67.3), (45.5, UK + 80.0), (38.0, UK + 80.0)], -14.0, 14.0)
VER(kh, py([(41.2, UK + 67.3), (45.5, UK + 67.3), (45.5, UK + 99.0), (41.2, UK + 97.0)], -14.0, 14.0))
_kp = lambda a, b: (41.2 + a * C2 - b * S2, UK + 97.0 + a * S2 + b * C2)       # a entlang der Platte, b normal dazu
VER(kh, py([_kp(0.0, 0.0), _kp(31.0, 0.0), _kp(31.0, -4.0), _kp(1.0, -4.0)], -14.0, 14.0))
WEG(kh, kq(30.0, 39.5, -15.0, 15.0, 60.0, 81.0))        # neben der Werkzeugplatte 1,9 mm Luft zum Andocken
VER(kh, kq(39.5, 42.0, -10.0, 10.0, 67.3, 80.0))
_kz = lambda a, y, r: tbm.createCylinderOrCone(P(_kp(a, -6.0)[0], y, Z0 + _kp(a, -6.0)[1]), r * MM, P(_kp(a, 3.0)[0], y, Z0 + _kp(a, 3.0)[1]), r * MM)
for a in (14.0, 26.5):
    for y in (-10.5, 10.5):
        WEG(kh, _kz(a, y, 1.1))
WEG(kh, _kz(17.0, 0.0, 5.0))
for g in (-8.0, 8.0):
    WEG(kh, tbm.createCylinderOrCone(P(*pol(36.0, g), Z0 + UK + 72.5), 1.7 * MM, P(*pol(50.0, g), Z0 + UK + 72.5), 1.7 * MM),
        tbm.createCylinderOrCone(P(*pol(43.6, g), Z0 + UK + 72.5), 3.2 * MM, P(*pol(50.0, g), Z0 + UK + 72.5), 3.2 * MM))
KH_FLACH = kh
kh = dreh_u(kh, 105)
schalter_r = kq(-12.2, -6.4, -1.2, 11.6, 69.3, 75.6)
taster = kq(-10.1, -8.5, 5.4, 7.0, 75.6, 76.25)         # gedrückt; frei steht er ca. 0,7 mm höher (Annahme D2F, messen)
T6K = {"Kopf_J6": (ko, 180), "Kopfdeckel_J6": (kd, 0), "Riegel_J6": (ri, 180), "Werkzeugplatte": (wp, 0)}
# ---------------- Prüfungen
SCHNITT_FEHLER.clear()


def _dx(k, d):
    m = adsk.core.Matrix3D.create()
    m.translation = V(d * MM, 0, 0)
    q = tbm.copy(k)
    tbm.transform(q, m)
    return q


pin = lambda f: zq(WX - HUB6 / 2 + f, UK + WW + math.sqrt(16.0 - (f - HUB6 / 2) ** 2), 8.0, 13.4, 1.0)
kugel = [tbm.createSphere(P(*pol(27.0, g), Z0 + UK + WK), 2.95 * MM) for g in KUG6]
stat = [(n, T6K[n][0]) for n in ("Kopf_J6", "Kopfdeckel_J6", "Werkzeugplatte")] + [("Kamerahalter", kh)] + [("Servo", servo), ("Bolzen", bolz), ("Rad_J6_Z80", r80), ("Riegelschalter", schalter_r)]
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
TASTER_K = {f: any(PUNKT(_dx(ri, f), x, y, Z0 + UK + 76.35) is False for x in (-10.0, -9.3, -8.6) for y in (5.5, 6.2, 6.9)) for f in (0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, HUB6)}      # True = Riegel steht über dem Taster
HALT_K = {}                                             # Werkzeug 2 mm nach vorn ziehen: zu = muss sperren, auf = muss frei sein
for n, f in (("zu", 0.0), ("auf", HUB6)):
    q = tbm.copy(bolz)
    m = adsk.core.Matrix3D.create()
    m.translation = V(0, 0, 2.0 * MM)
    tbm.transform(q, m)
    HALT_K[n] = round(_schnitt(q, _dx(ri, f), n), 1)
KUGEL_K = [round(_schnitt(k, wp, "Kugel"), 2) for k in kugel]                        # r 2,95: muss 0 sein
KUGEL_K += [_schnitt(tbm.createSphere(P(*pol(27.0, g), Z0 + UK + WK), 3.05 * MM), wp, "Kugel") > 0.01 for g in KUG6]     # r 3,05: muss anliegen
LOCH_V.clear()
_lw = lambda x, y, w: (lambda a, r: (x + r * math.cos(a), y + r * math.sin(a), Z0 + UK + w))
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
_fest_h = [(n, k) for n, k in (("Lagerkopf_J6", lk), ("Ritzel", K6["Ritzel_J6"]), ("Motor", K6["Motor_J6"]), ("Riemenschutz", rs), ("Halter_KW11", hs), ("Schalter_J6", K6["Schalter_J6"]), ("Blende", mb))]
_kh_ring = kq(-60.0, 60.0, -60.0, 60.0, 67.3, 81.0)      # Kreisbahn des Kamerahalters
DREH_K = [("Kamerahalter", f) for f, b in _fest_h if _schnitt(_kh_ring, b, f) > 0.3] + [(n, f) for n, k in (("Kopf_J6", ko), ("Kopfdeckel_J6", kd)) for f, b in _fest_h if _schnitt(ku(0, 0, 65.4 if "deckel" in n else WR0, 80.0, 27.0 if "deckel" in n else 40.7), b, (n, f)) > 0.3]
_nr = ku(0, 0, WR0 - 2.6, WR0, 29.2)                    # Kreisbahn des Nockens: nur die Rolle darf darin liegen
WEG(_nr, ku(0, 0, 60.0, 70.0, 27.5))
NOCKEN_K = [f for f, b in _fest_h + [("Rad", r80), ("Kopfdeckel", kd), ("Rolle", K6["Rolle_J6"])] if _schnitt(_nr, b, f) > 0.05]
KAMERA_K = {}
for g6 in range(0, 360, 45):                            # freier Schwenk J5 je Stellung J6 mit Kamerahalter
    for vz in (1, -1):
        for g in range(60, 112, 5):
            q = dreh_u(kh, g6)
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(vz * g), V(0, 1, 0), P(0, 0, Z0 + U5))
            tbm.transform(q, m)
            if any(q.boundingBox.intersects(b.boundingBox) and _schnitt(q, b, ("Kamera", f)) > 0.3 for f, b in fest6):
                KAMERA_K["J6 %d, J5" % g6 + (" +" if vz > 0 else " -")] = g
                break
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Hand_J6_Kopf":
        OA.occurrences.item(i).deleteMe()
UK6 = komp_dreh(OA, "Hand_J6_Kopf", 0.0, *J3C)
for n, (k, _r) in T6K.items():
    ablegen(UK6, n, tbm.copy(k), "Weiss" if n == "Kopf_J6" else "Anthrazit")
for n, k in (("Servo_Riegel", servo), ("Bolzen_M4", bolz), ("Riegelschalter", schalter_r), ("Kamerahalter_J6", kh)):
    ablegen(UK6, n, tbm.copy(k), "Motor" if "Servo" in n else "Stahl")
einfuegen()
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Hand_J6_Kopf":
        root.occurrences.item(i).deleteMe()
_o7 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o7.component.name = "_STL_Hand_J6_Kopf"
_z_alt, ZIEL_UF = ZIEL_UF, os.path.join(os.path.dirname(ZIEL_UF.rstrip("/\\")), "Hand_J6")
stl_ablage(_o7, {**T6K, "Kamerahalter_J6": (KH_FLACH, 90)})
ZIEL_UF = _z_alt
ERGEBNIS_K6 = {"innen": INNEN_K, "halt": HALT_K, "taster": TASTER_K, "kugel": KUGEL_K, "schwenk": SCHWENK_K, "dreh": DREH_K, "nocken": NOCKEN_K, "kamera": KAMERA_K, "loch": LOCH_K, "fehler": list(SCHNITT_FEHLER), "teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, (k, _r) in T6K.items()}}
