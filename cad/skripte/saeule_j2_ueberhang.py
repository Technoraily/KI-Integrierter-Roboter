"""Überhangprüfung Säule J2 (Druckteile), im Fusion-Python nach saeule_j2.py / saeule_j2_schalen.py ausführen.

Für jedes Druckteil und jede der 6 Achsrichtungen als «unten»: Dreiecksnetz, Flächen die nach unten zeigen und
flacher als 45° sind (Bambu stützt 45° noch), nicht auf dem Bett.
Zusätzlich (Gutachten R2, Regel CLAUDE.md): ERGEBNIS60 mit Grenze 60° (alles flacher als 60° = Warnung). Gruppiert in zusammenhängende Stellen
(Rasterzellen 2 mm), damit sich Brücken (waagrecht, kurz) von echten Überhängen unterscheiden lassen.
Ergebnis: ERGEBNIS[teil][richtung] = (Fläche mm², [Stellen]) ; Stelle = (mm², waagrecht?, Spannweite mm, Höhe mm, bbox).
"""
import math

QUELLEN = {"Saeule_J2": ["Platte_R", "Platte_L", "Lagerschieber_R", "Lagerschieber_L", "Riemenschutz", "Querjoch",
                         "Doppelrad_GT2Z72_3MZ16", "Scheibe_3M_Z80", "Huelse_WZ_links", "Huelse_WZ_rechts",
                         "Boden", "Bordscheibe_Z80", "Motorkeil_2_0", "Zentrierring_D65", "Deckel_Rinne_Boden", "Kabelkanal_Wange", "Deckel_Kabelkanal_Wange"],
           "Saeule_J2_Schalen": ["Schale_Wange_R", "Schale_Wange_L", "Schale_Fuss", "Schale_Ruecken"]}
RICHTUNGEN = {"-z": (0, 0, -1), "+z": (0, 0, 1), "-x": (-1, 0, 0), "+x": (1, 0, 0), "-y": (0, -1, 0), "+y": (0, 1, 0)}
COS45 = math.cos(math.radians(45))
COS60 = math.cos(math.radians(60))


def netz_dreiecke(body):
    mc = body.meshManager.createMeshCalculator()
    mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh)
    m = mc.calculate()
    c = [v * 10.0 for v in m.nodeCoordinatesAsFloat]          # mm
    idx = m.nodeIndices
    tri = []
    for i in range(0, len(idx), 3):
        a, b, d = idx[i], idx[i + 1], idx[i + 2]
        pa, pb, pd = c[3 * a:3 * a + 3], c[3 * b:3 * b + 3], c[3 * d:3 * d + 3]
        u = [pb[k] - pa[k] for k in range(3)]
        v = [pd[k] - pa[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        l = math.sqrt(sum(x * x for x in n))
        if l < 1e-9:
            continue
        tri.append(((n[0] / l, n[1] / l, n[2] / l), l / 2, pa, pb, pd))
    return tri


def pruefe(tri, unten, grenze=None):
    grenze = COS45 if grenze is None else grenze
    hoehe = lambda p: -(p[0] * unten[0] + p[1] * unten[1] + p[2] * unten[2])
    h0 = min(hoehe(p) for t in tri for p in t[2:])
    zellen = {}
    for n, a, pa, pb, pd in tri:
        d = n[0] * unten[0] + n[1] * unten[1] + n[2] * unten[2]
        if d < grenze:
            continue
        hs = [hoehe(p) - h0 for p in (pa, pb, pd)]
        if max(hs) < 0.15:                                      # liegt auf dem Bett
            continue
        s = [(pa[k] + pb[k] + pd[k]) / 3 for k in range(3)]
        key = tuple(int(math.floor(s[k] / 2.0)) for k in range(3))
        zellen.setdefault(key, []).append((a, d > 0.985, s, min(hs), (pa, pb, pd)))
    # zusammenhängende Zellen
    gesehen, stellen = set(), []
    for k0 in zellen:
        if k0 in gesehen:
            continue
        stapel, grp = [k0], []
        gesehen.add(k0)
        while stapel:
            k = stapel.pop()
            grp.append(k)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        kk = (k[0] + dx, k[1] + dy, k[2] + dz)
                        if kk in zellen and kk not in gesehen:
                            gesehen.add(kk)
                            stapel.append(kk)
        eintr = [e for k in grp for e in zellen[k]]
        fl = sum(e[0] for e in eintr)
        if fl < 1.0:
            continue
        pts = [p for e in eintr for p in e[4]]
        bb = [round(min(p[k] for p in pts), 1) for k in range(3)] + [round(max(p[k] for p in pts), 1) for k in range(3)]
        ausd = sorted(bb[k + 3] - bb[k] for k in range(3) if abs(unten[k]) < 0.5)
        waag = sum(e[0] for e in eintr if e[1]) > 0.9 * fl
        stellen.append((round(fl, 1), waag, round(ausd[0], 1), round(min(e[3] for e in eintr), 1), bb))
    stellen.sort(key=lambda s: -s[0])
    return round(sum(s[0] for s in stellen), 1), stellen


ERGEBNIS, ERGEBNIS60 = {}, {}
for occ_name, namen in QUELLEN.items():
    occ = [o for o in design.rootComponent.allOccurrences if o.component.name == occ_name][0]
    koerper = {b.name: b for b in occ.bRepBodies}
    for nm in namen:
        tri = netz_dreiecke(koerper[nm])
        ERGEBNIS[nm] = {r: pruefe(tri, u) for r, u in RICHTUNGEN.items()}
        ERGEBNIS60[nm] = {r: pruefe(tri, u, COS60) for r, u in RICHTUNGEN.items()}

import json, os
_aus = os.path.join(os.environ.get("TEMP", "."), "saeule_j2_ueberhang.json")
with open(_aus, "w", encoding="utf-8") as f:
    json.dump({"45": ERGEBNIS, "60": ERGEBNIS60}, f)
