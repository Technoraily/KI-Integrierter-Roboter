"""Unterarm J4 - BAURAUM (22.12.2026, Platzhalter, keine Druckteile). Nach oberarm_j3.py im selben Namensraum ausführen.

Rahmen: Unterarm bei J3 = 0 senkrecht: x = d (+ vorn), y quer (+ rechts), u = z - J3 (entlang des Unterarms, J5 bei 255, dieser Bauraum entstand noch mit 240).
J4-Antrieb 14,4:1: Motor 17CS04A -> GT2 20:72 (Doppelrad wie J2/J3) -> 3M 16:64 auf dem Hohlrohr J4 (gebaut: 6806 + 6808).
Reihenfolge entlang u: Seitenplatten 43..128 | Motor 80..120 | Wand A 120..128 | Räder 129..160 | Wand B 161..169 | Drehteil.
"""
U_WAND_A, U_WAND_B = (120.0, 128.0), (161.0, 169.0)
U_MOTOR4 = (80.0, 120.0)
C_3M4, C_GT24 = 43.3, 51.3            # 3M 219 (Z16:64), GT2 200 (Z20:72). GT2 168 (C 33,9) verworfen: in 10 mm Breite nicht gefunden
R_M4 = 42.6
_b = math.degrees(math.acos((C_3M4 ** 2 + R_M4 ** 2 - C_GT24 ** 2) / (2 * C_3M4 * R_M4)))
# Lage des Antriebsblocks um die Unterarm-Achse (0 = vorn, 90 = rechts, 180 = hinten/oben). Suche 22.12.2026 mit 2 mm Luft
# bei J3 -113..+138: 180° stösst ab -100° an Motor J3, mit GT2 200 frei: 195° bis 225° (15°-Raster).
TH4 = 195.0
_w = lambda r, g: (r * math.cos(math.radians(g)), r * math.sin(math.radians(g)))
M4, D4 = _w(R_M4, TH4 + _b / 2), _w(C_3M4, TH4 - _b / 2)       # (x, y)
Z0 = J3C[1]


def zyl_u(x, y, u0, u1, r):
    return tbm.createCylinderOrCone(P(x, y, Z0 + u0), r * MM, P(x, y, Z0 + u1), r * MM)


def quader_u(x0, x1, y0, y1, u0, u1):
    return quader(x0, x1, y0, y1, Z0 + u0, Z0 + u1)


BR = {}
_sekt = [armpunkt(J3C, r, w) for r in (44.0, 61.5) for w in (64.0, 77.0, 90.0, 103.0, 116.0)]
for s, n in ((1, "R"), (-1, "L")):
    _xr = -17.0 if s > 0 else M4[0] + 21.15 + 3.0           # links neben dem Motor vorbei
    _sk = [p for p in _sekt if s > 0 or p[0] > -20.0]
    BR["Seitenplatte_" + n] = prisma_xz(_sk + [(_xr, Z0 + 76), (34.0, Z0 + 80), (_xr, Z0 + 128), (34.0, Z0 + 128)],
                                        *sorted((s * 25.0, s * 33.0)))
BR["Motor_J4"] = quader_u(M4[0] - 21.15, M4[0] + 21.15, M4[1] - 21.15, M4[1] + 21.15, *U_MOTOR4)
# Platte L: Aussparung rund um den Motor (2 mm Luft), beginnt 4 mm unter dem Motor
tbm.booleanOperation(BR["Seitenplatte_L"], quader_u(M4[0] - 60.0, M4[0] + 23.15, -60.0, M4[1] + 23.15, U_MOTOR4[0] - 4.0, 130.0), DIFF)
BR["Motorritzel_J4"] = zyl_u(*M4, 120.0, 144.0, 8.4)
BR["Doppelrad_GT2_J4"] = zyl_u(*D4, 129.0, 143.0, 24.5)
BR["Doppelrad_3M_J4"] = zyl_u(*D4, 143.0, 160.0, 8.6)
BR["Rad_3M_Z64_J4"] = zyl_u(0, 0, 143.5, 159.5, 33.0)
BR["Rohr_J4"] = zyl_u(0, 0, 120.5, 175.0, 15.0)
BR["Lager_6806_A"], BR["Lager_6806_B"] = zyl_u(0, 0, 120.5, 127.5, 21.0), zyl_u(0, 0, 161.5, 168.5, 21.0)
_um4 = kreis(M4[0], M4[1], 27.0, 8) + kreis(D4[0], D4[1], 27.0, 16) + kreis(0, 0, 36.0, 24)
BR["Gehaeuse_J4"] = prisma_xy(_um4, Z0 + 120.0, Z0 + 169.0)
# Gehäuse: Platz des Motors J3 (samt 2,5 mm Luft) bei J3 = -113° ausnehmen
_m = adsk.core.Matrix3D.create()
_m.setToRotation(math.radians(113.0), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
_mq = [(MOC[0] + (K_MOTOR / 2 + 2.5) * (su * U_MO3[0] + sn * N_MO3[0]), MOC[1] + (K_MOTOR / 2 + 2.5) * (su * U_MO3[1] + sn * N_MO3[1]))
       for su in (-1, 1) for sn in (-1, 1)]
_mk4 = prisma_xz(_mq, YP - 42.5, YP + 1.0)
tbm.transform(_mk4, _m)
tbm.booleanOperation(BR["Gehaeuse_J4"], _mk4, DIFF)
BR["Drehteil_vorn"] = zyl_u(0, 0, 170.0, 240.0, 36.0)

# --- Prüfung 1: Bauteile unter sich (ohne Gehäuse; gewollt: Räder auf Rohr, Ritzel an Motor)
_gewollt = {frozenset(p) for p in (("Rohr_J4", "Rad_3M_Z64_J4"), ("Rohr_J4", "Lager_6806_A"), ("Rohr_J4", "Lager_6806_B"),
                                   ("Rohr_J4", "Drehteil_vorn"))}
_ohne_g = [n for n in BR if n != "Gehaeuse_J4"]


FEHLER_J4 = []


def schnitt(a, b):
    k = tbm.copy(a)
    try:
        if not tbm.booleanOperation(k, b, INTER):
            FEHLER_J4.append("False")
            return 0.0
        return k.volume * 1000.0
    except Exception as ex:
        FEHLER_J4.append(str(ex)[:80])          # Gutachten R2 B4: ein gescheiterter Schnitt gilt nicht als «frei»
        return 0.0


INNEN = [(a, b, round(v, 1)) for i, a in enumerate(_ohne_g) for b in _ohne_g[i + 1:]
         if frozenset((a, b)) not in _gewollt for v in (schnitt(BR[a], BR[b]),) if v > 0.5]
# --- Prüfung 2: J3-Schwenk gegen alle Teile des Oberarms (Komponente OA, bei J2 = 0) und den 5M-Riemen
_fest = [(b.name, tbm.copy(b)) for b in OA.bRepBodies if not b.name.startswith("Pruef_")]
SCHWENK = {}
for w in [-113.0, -111.0] + [float(x) for x in range(-100, 136, 20)] + [130.0, 138.0]:
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(w), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
    for n, k in BR.items():
        q = tbm.copy(k)
        tbm.transform(q, m)
        bb = q.boundingBox
        for fn, f in _fest:
            if bb.intersects(f.boundingBox):
                v = schnitt(q, f)
                if v > 0.5:
                    SCHWENK.setdefault((n, fn), []).append((w, round(v)))
# --- Ablegen
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Unterarm_J4_Bauraum":
        OA.occurrences.item(i).deleteMe()
U4 = komp_dreh(OA, "Unterarm_J4_Bauraum", 0.0, *J3C)
for n, k in BR.items():
    if True:
        ablegen(U4, n, k, "Motor" if n.startswith("Motor_") else "Stahl" if "Lager" in n or "ritzel" in n else
                "Weiss" if n.startswith(("Seiten", "Dreh")) else "Grau")
einfuegen()
ERGEBNIS_J4 = {"Schnittfehler": FEHLER_J4, "M4": [round(v, 1) for v in M4], "D4": [round(v, 1) for v in D4], "innen": INNEN,
               "schwenk": {" / ".join(k): v for k, v in SCHWENK.items()}}
