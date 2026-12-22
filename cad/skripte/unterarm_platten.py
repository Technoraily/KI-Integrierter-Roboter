"""Seitenplatten R und L des Unterarms (22.12.2026). Nach unterarm_j4_bauraum.py und unterarm_fuss_j3.py ausführen.

Druck: Innenseite (|y| 25) auf dem Bett. 8 mm dick, |y| 25..33. Unten je 4 x M3 x 10 in den Fuss (r 53,5), oben M3 x 10
seitlich in die Blöcke des J4-Gehäuses (Block |y| 17..25, u 120..142, x bis 36: Einsätze 6,5 tief, frei von Lager A r 21).
Links: Kabelkerbe 12 breit, darüber ein Steg 6 dick (Durchgang 10 x 10 mm, 10-mm-Brücke), 2 Schlitze für einen Kabelbinder.
"""
Y_PL = (25.0, 33.0)
X_VORN = 36.0
X_HINTEN = {1: -12.0, -1: M4[0] + 21.15 + 2.2}           # links neben Motor J4 vorbei
OBEN = {q: [(19, 126), (30, 126), (19, 136.5), (30, 136.5)] for q in (1, -1)}      # x 19: 3,5 mm Wand zum Lager J4
U_KERBE, U_STEG = 60.0, 77.0             # Gutachten R2 B1: Steg 17 hoch, 6 dick


def _yq(s, a, b):
    return sorted((s * a, s * b))


exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schalen_magnete.py", encoding="utf-8").read())
PLATTEN = {}
for s, n in ((1, "Seitenplatte_R"), (-1, "Seitenplatte_L")):
    w0, w1 = W_TASCHE_UA[0] + 0.3, W_TASCHE_UA[1] - 0.3       # 0,15 bis 0,3 mm Luft zu den Flanken
    # Umriss: Ringsektor im Fuss, dann gerade nach oben; links ab u 77 neben dem Motor schmal
    innen = [armpunkt(J3C, R_TASCHE_UA + 0.3, w0 + (w1 - w0) * i / 8.0) for i in range(9)]
    a0, a1 = armpunkt(J3C, 62.0, w0), armpunkt(J3C, 62.0, w1)
    xe = lambda p: p[0]
    v, h = max(a0, a1, key=xe), min(a0, a1, key=xe)
    k = sektor(J3C, R_TASCHE_UA + 0.3, 62.0, w0, w1, *_yq(s, *Y_PL), 8)
    tbm.booleanOperation(k, prisma_xz([(h[0], h[1]), (v[0], v[1]), (X_VORN, Z0 + 66), (X_VORN, Z0 + U_STEG),
                                       (min(h[0] + 4.0, X_HINTEN[s]), Z0 + U_STEG), (h[0], Z0 + 66)], *_yq(s, *Y_PL)), UNION)
    tbm.booleanOperation(k, quader(X_HINTEN[s], X_VORN, *_yq(s, *Y_PL), Z0 + 70.0, Z0 + 142.0), UNION)
    for ww, d in ((w0, 1.0), (w1, -1.0)):                      # innere Ecken 2,5 mm brechen (Druckprüfung: Splitter)
        tbm.booleanOperation(k, prisma_xz([armpunkt(J3C, 46.0, ww - 0.01 * d), armpunkt(J3C, 41.5, ww - 2.0 * d),
                                           armpunkt(J3C, 42.8, ww + 3.6 * d)], *_yq(s, 20.0, 40.0)), DIFF)
    if s < 0:
        tbm.booleanOperation(k, quader(-6.0, 6.0, -40.0, -20.0, Z0 + 30.0, Z0 + U_KERBE), DIFF)
        tbm.booleanOperation(k, quader(-5.0, 5.0, -27.0, -20.0, Z0 + U_KERBE - 1.0, Z0 + U_STEG), DIFF)   # nur unter dem Steg, sonst Kragarm
        # R2 B1: Innenecke zum Motor 3 x 3 schräg; B2: Rille aussen für den Kabelbinder (Kopf innen); B3: Schlitze zur Mitte
        xh = X_HINTEN[-1]
        tbm.booleanOperation(k, prisma_xz([(xh - 3.0, Z0 + U_STEG - 0.5), (xh + 0.5, Z0 + U_STEG - 0.5), (xh + 0.5, Z0 + U_STEG + 3.0),
                                           (xh, Z0 + U_STEG + 3.0), (xh - 3.0, Z0 + U_STEG)], *_yq(s, *Y_PL)), UNION)
        tbm.booleanOperation(k, quader(2.0, 14.0, -40.0, -31.5, Z0 + 83.5, Z0 + 88.5), DIFF)
        for x in (3.0, 13.0):
            tbm.booleanOperation(k, quader(x - 1.0, x + 1.0, -40.0, -20.0, Z0 + 84.0, Z0 + 88.0), DIFF)
    loecher = [armpunkt(J3C, R_SCHR_UA, w) for w in W_SCHR_UA] + [(x, Z0 + u) for x, u in OBEN[s]]
    for x, z in loecher:
        tbm.booleanOperation(k, zyl_y(x, z, *_yq(s, 20.0, 40.0), 1.6), DIFF)
        tbm.booleanOperation(k, zyl_y(x, z, *_yq(s, Y_PL[1] - 3.5, 40.0), 3.1), DIFF)
    magnettaschen(n, k)                            # Halt der Schalen (22.12.2026)
    PLATTEN[n] = (k, loecher, s)

# ---- Prüfungen
LOCH_PL = {}
for n, (k, loecher, s) in PLATTEN.items():
    for i, (x, z) in enumerate(loecher):
        ri = [(math.cos(math.pi * j / 12), math.sin(math.pi * j / 12)) for j in range(24)]
        frei = all(PUNKT(k, x + 1.4 * c, s * y, z + 1.4 * d) for y in (25.5, 28.5) for c, d in ri) and \
            all(PUNKT(k, x + 2.9 * c, s * 31.0, z + 2.9 * d) for c, d in ri)
        r = 1.7                                     # kleinste Wand ab Lochrand Ø 3,2 bei |y| 28,8
        while r < 12 and not any(PUNKT(k, x + r * c, s * 28.8, z + r * d) for c, d in ri):
            r += 0.1
        LOCH_PL["%s %d" % (n[-1], i)] = (frei, round(r - 1.6, 1))
SCHNITT_FEHLER.clear()
SCHWENK_PL = {}
_f3 = [(b.name, b) for b in OA.bRepBodies if not b.name.startswith("Pruef_")]
for w in (-113.0, -112.0, -111.0, -100.0, -80.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0, 110.0, 125.0, 136.0, 138.0):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(w), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
    for n, (k, _l, s) in PLATTEN.items():
        q = tbm.copy(k)
        tbm.transform(q, m)
        for fn, f in _f3:
            if q.boundingBox.intersects(f.boundingBox):
                v = _schnitt(q, f, (n, fn, w))
                if v > 0.5:
                    SCHWENK_PL.setdefault(n + " / " + fn, []).append((w, round(v, 1)))
_nb = [("Z72", uf_z72), ("ScheibeR", uf_r)] + [(n, BR[n]) for n in ("Motor_J4", "Motorritzel_J4", "Doppelrad_GT2_J4", "Doppelrad_3M_J4", "Rad_3M_Z64_J4", "Rohr_J4", "Lager_6806_A")]
INNEN_PL = {n + " / " + bn: round(v, 1) for n, (k, _l, s) in PLATTEN.items() for bn, b in _nb
            for v in (_schnitt(k, b, (n, bn)),) if v > 0.5}

# ---- Ablegen und STL
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Unterarm_Platten":
        OA.occurrences.item(i).deleteMe()
UPL = komp_dreh(OA, "Unterarm_Platten", 0.0, *J3C)
for n, (k, _l, s) in PLATTEN.items():
    ablegen(UPL, n, tbm.copy(k), "Weiss")
einfuegen()
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Unterarm_Platten":
        root.occurrences.item(i).deleteMe()
_o2 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o2.component.name = "_STL_Unterarm_Platten"
BERICHT_PL = {}
for n, (k, _l, s) in PLATTEN.items():
    q = tbm.copy(k)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(90.0 * s), V(1, 0, 0), P(0, 0, 0))
    tbm.transform(q, m)
    bb = q.boundingBox
    t = adsk.core.Matrix3D.create()
    t.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
    tbm.transform(q, t)
    bf = _o2.component.features.baseFeatures.add()
    bf.startEdit()
    _o2.component.bRepBodies.add(q, bf)
    bf.finishEdit()
    b = _o2.component.bRepBodies.item(_o2.component.bRepBodies.count - 1)
    b.name = n
    o = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL_UF, n + ".stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    o.isBinaryFormat = True
    design.exportManager.execute(o)
    bb = b.boundingBox
    BERICHT_PL[n] = (b.lumps.count, [round(10 * (getattr(bb.maxPoint, c) - getattr(bb.minPoint, c)), 1) for c in "xyz"], round(b.volume * 1.24))
_o2.isLightBulbOn = False
ERGEBNIS_PL = {"Loecher (frei, Wand mm)": LOCH_PL, "Schwenk": SCHWENK_PL, "Nachbarn": INNEN_PL, "Schnittfehler": list(SCHNITT_FEHLER), "Koerper/Masse/g voll": BERICHT_PL}
