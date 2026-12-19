"""Rückenschale J2, ENTWURF v2 (19.12.2026, Wunsch Nutzer: soll zu den Wangen passen). Noch nicht freigegeben.

Ausführen im selben Namensraum NACH saeule_j2_ruecken_fuss.py (nutzt dessen Hilfen). Ersetzt dort nichts.
Aussenform: parallel zu den Wangen (3,5 mm davor, weil Motor und Plattenkanten dort Platz brauchen):
Rückwand x -131, 45°-Fase oben, dann dieselbe Schräge (34,5°) wie die Oberkante der Wangen.
Rückwand breiter (|y| 45) als der Rest: deckt die Plattenkanten bis an die Wangen ab.
Druck: Rückwand flach auf dem Bett (Aufbau +x).
"""
NAME_V2 = "Saeule_J2_Ruecken_v2"
Y_FL = 45.0                        # halbe Breite der Rückwand
X_R = -131.0
# Schräge parallel zur Wangen-Oberkante, so hoch, dass die hintere obere Motorecke (x -125, z 170) 1,5 mm Luft hat
UM_V2 = [(-109.0, Z_TELLER + 0.5), (X_R, 126.0), (X_R, 170.1), (-79.8, 205.4),
         (-52.0, 162.0), (-40.0, 130.0), (-40.0, Z_TELLER + 0.5)]

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_V2:
        root.occurrences.item(i).deleteMe()
KV2 = komponente(root, NAME_V2)

AUS2 = aussen(UM_V2)
r2 = tbm.copy(AUS2)
tbm.booleanOperation(r2, hohl(AUS2, T_SCH, lambda n: n[2] < -0.99 or n[0] > 0.99 or abs(n[1]) > 0.99), DIFF)
tbm.booleanOperation(r2, quader(-50.0, -30.0, -60, 60, Z_TELLER - 10, 132.3), DIFF)
# Rückwand-Flansch: liegt hinter den Plattenkanten (x -129), Ecken 45°
_fl = prisma_yz_x([(-Y_FL, 130.0), (-Y_FL + 4.0, 126.0), (Y_FL - 4.0, 126.0), (Y_FL, 130.0),
                   (Y_FL, 156.1), (Y_FL - 4.0, 160.1), (-Y_FL + 4.0, 160.1), (-Y_FL, 156.1)], X_R, -129.3)
tbm.booleanOperation(r2, _fl, UNION)
# Fenster nur, wo ein Teil näher als seine Luft kommt (bis zum offenen Vorderrand durchgezogen)
KS2 = fenster_suchen("Schale_Ruecken", r2, teile_sammeln(OHNE_R, {"Motor_J2_60": 1.5, "Bremse_Annahme_D40x30": 2.0}),
                     {4: Z_TELLER + 0.5, 1: -40.0, 2: -Y_S, 3: Y_S})
for k, tn, dn, kd in KS2:
    tbm.booleanOperation(r2, quader(*k), DIFF)
# 2-mm-Steg zwischen Riemen- und Riemenschutz-Fenster (Splitter in der Druckprüfung) mit wegschneiden
tbm.booleanOperation(r2, quader(-73.4, -60.0, -14.6, 14.6, 187.0, 190.5), DIFF)
# Bodenleiste mit Magnet (ab Rückwand, damit sie im Druck auf dem Bett beginnt)
_l = prisma_xz([(X_R, Z_AUF), (LEISTE[0], Z_AUF), (LEISTE[0], LEISTE[1]), (X_R, LEISTE[1])], -Y_S, Y_S)
tbm.booleanOperation(_l, tbm.copy(AUS2), INTER)
tbm.booleanOperation(r2, _l, UNION)
for x, y in MAG_RUECKEN_BODEN:
    tbm.booleanOperation(r2, tropfen(x, y, Z_AUF - 1.0, Z_AUF + MAG_T, MAG_R, "+x"), DIFF)
for x, y in MAG_JOCH:
    z0 = JOCH[3] + SP
    zapfen(r2, AUS2, x, y, z0, 210.0, R_ZAPFEN, "-x", (z0 - 1.0, z0 + 1.6, "+x"))

# ---------------------------------------------------------------- Prüfung: Körper, Abstand zu allen Teilen, auch Platten/Wangen
_alle = dict(teile_sammeln(()))
_alle.update({"Saeule_J2/" + p_.name: (p_, 0.0) for p_ in G.bRepBodies if p_.name in ("Platte_R", "Platte_L")})
for o in root.allOccurrences:
    if o.component.name == "Saeule_J2_Schalen":
        for b in o.bRepBodies:
            if b.name.startswith("Schale_Wange"):
                _alle["Schalen/" + b.name] = (b, 0.0)
_koll = []
for tn, (b, luft) in _alle.items():
    c = verdickt(b, 0.2)
    try:
        tbm.booleanOperation(c, tbm.copy(r2), INTER)
        if c.volume * 1000 > 0.01:
            _koll.append((tn, round(c.volume * 1000, 2)))
    except Exception:
        _koll.append((tn, "Prüfung fehlgeschlagen"))
PRUEF_V2 = dict(koerper=r2.lumps.count, teile=[(round(l.volume, 2), [round(v, 1) for v in bb_mm(l)]) for l in r2.lumps], volumen=round(r2.volume, 1), kollision=_koll,
                fenster=[(tn, [round(v, 1) for v in k]) for k, tn, dn, kd in KS2])
ablegen(KV2, "Schale_Ruecken", r2, "Weiss")
einfuegen()


def stl_v2(ziel):
    q = KV2.bRepBodies.item(0)
    k = tbm.copy(q)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(-math.pi / 2, V(0, 1, 0), P(0, 0, 0))          # Rückwand (-x) nach unten
    tbm.transform(k, m)
    bb = k.boundingBox
    t = adsk.core.Matrix3D.create()
    t.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
    tbm.transform(k, t)
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    c.bRepBodies.add(k, bf)
    bf.finishEdit()
    opt = design.exportManager.createSTLExportOptions(c.bRepBodies.item(0), ziel)
    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.isBinaryFormat = True
    design.exportManager.execute(opt)
    occ.deleteMe()
