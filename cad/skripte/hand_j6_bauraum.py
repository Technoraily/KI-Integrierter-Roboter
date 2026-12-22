"""Hand J6 - BAURAUM (22.12.2026, Platzhalter, keine Druckteile). Nach unterarm_vorn_j5.py im selben Namensraum.

Variante A (Nutzer 22.12.2026): Motor J6 oben (x-) neben der Achse, ein Riemen GT2 16:80 (180 mm) wie J5 Stufe 1.
w = Abstand vor der J5-Achse (u - 255). J5 positiv = Hand nach unten (x+).
Der Wechsler-Master ist Teil des drehenden Kopfs: Kupplungsfläche bei w 83 = Hand 75 + Master 8.
Motor NEMA 14 nur 26 mm lang (14 Ncm): seine hintere Ecke begrenzt den Schwenk nach oben (Vorschlag aus der Alternativensuche).
"""
C_J6, W_MF, L_M6, DW = 36.08, 48.0, 26.0, 5.0                               # Achsabstand GT2 180 (16:80), Vorderseite Motor
hu = lambda x, y, w0, w1, r: zyl_u(x, y, U5 + w0, U5 + w1, r)
hq = lambda x0, x1, y0, y1, w0, w1: quader_u(x0, x1, y0, y1, U5 + w0, U5 + w1)
hp = lambda pts, w0, w1: pu(pts, U5 + w0, U5 + w1)
B6 = {
    "Motor_J6": hq(-C_J6 - 17.6, -C_J6 + 17.6, -17.6, 17.6, W_MF - L_M6, W_MF),
    "Welle_Ritzel_J6": _eins(hu(-C_J6, 0, W_MF, W_MF + 24.0, 2.5), hu(-C_J6, 0, W_MF + 5.5, W_MF + 18.0, 5.9)),
    "Lager_hinten_6803": hu(0, 0, 21.0 + DW, 26.0 + DW, 13.0),
    "Lager_vorn_6804": hu(0, 0, 40.0 + DW, 47.0 + DW, 16.0),
    "Kern": _eins(zq(0, U5, -24.2, 23.4, 17.0), hq(-17.5, 19.5, -19.5, 19.5, 0.0, W_MF)),
    "Motorplatte": hp(kr((0.0, 0.0), 19.8, 40) + [(-C_J6 + a * 17.6, b * 17.6) for a in (-1, 1) for b in (-1, 1)], W_MF, W_MF + 5.0),
    "Schale_Motor": hq(-C_J6 - 20.1, -17.0, -20.1, 20.1, W_MF - L_M6 - 1.5, W_MF + 18.0),
    "Rad_Z80": hu(0, 0, 49.0 + DW, 60.0 + DW, 26.7),
    "Kopf_hinten": hu(0, 0, 60.5 + DW, 68.0 + DW, 29.0),
    "Kopf_Master": hu(0, 0, 68.0 + DW, 78.0 + DW, 35.0),
    "Werkzeugplatte": hu(0, 0, 78.4 + DW, 86.4 + DW, 35.0)}
# Schale vorn rund, damit der Kopf daran vorbeidreht
WEG(B6["Schale_Motor"], hu(0, 0, 48.0 + DW, 70.0 + DW, 30.0))
fest5 = [(n, k) for n, (k, _r) in T5.items() if n != "Schluessel_J5"] + list(K5.items()) + [(n, G4[n][0]) for n in ("Gehaeuse_J4_oben", "Anschlagbock_J4")]
SCHWENK6 = {}
for n, k in B6.items():
    for vz in (1, -1):
        for g in (*range(30, 60, 5), *range(60, 113, 1)):
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(vz * g), V(0, 1, 0), P(0, 0, Z0 + U5))
            q = tbm.copy(k)
            tbm.transform(q, m)
            tr = [f for f, b in fest5 if not (n == "Kern" and f.startswith("Lager")) and q.boundingBox.intersects(b.boundingBox) and _schnitt(q, b, (n, f)) > 0.5]
            if tr:
                SCHWENK6[(n, vz * g)] = tr[:3]
                break
INNEN6 = {}
_l6 = [(n, k) for n, k in B6.items() if n not in ("Kern", "Motorplatte", "Schale_Motor")]
for i, (a, ka) in enumerate(_l6):
    for b, kb in _l6[i + 1:]:
        if ka.boundingBox.intersects(kb.boundingBox) and _schnitt(ka, kb, (a, b)) > 0.5:
            INNEN6[a + " / " + b] = round(_schnitt(ka, kb, (a, b)))
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Hand_J6_Bauraum":
        OA.occurrences.item(i).deleteMe()
HB6 = komp_dreh(OA, "Hand_J6_Bauraum", 0.0, *J3C)
for n, k in B6.items():
    ablegen(HB6, n, tbm.copy(k), "Motor" if n.startswith("Motor_") else "Stahl" if "Lager" in n or "Welle" in n else "Weiss" if n in ("Kern", "Schale_Motor", "Motorplatte") else "Anthrazit")
einfuegen()
ERGEBNIS_B6 = {"schwenk": {str(k): v for k, v in SCHWENK6.items()}, "innen": INNEN6}
