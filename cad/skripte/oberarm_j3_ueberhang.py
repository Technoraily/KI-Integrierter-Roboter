"""Überhang- und Körperprüfung Oberarm J3 (neue Druckteile), im Fusion-Python nach oberarm_j3.py ausführen.

Funktionen wie saeule_j2_ueberhang.py (Dreiecksnetz, Flächen nach unten flacher als 45° bzw. 60°, nicht auf dem Bett,
gruppiert in Stellen). Teile, die als Kopie aus der Säule kommen (Lagerschieber, Z80, Doppelrad, Hülsen, Motorkeil),
sind dort schon geprüft und fehlen hier.
Ergebnis: KOERPER[teil] = Anzahl Körper (muss 1 sein); BESTE[teil] = (Richtung unten, Fläche 60°, Fläche 45°, Stellen 60°).
"""
import math, os

_q = open(os.path.join(r"C:\Claude\KI-Integrierter Roboter\cad\skripte", "saeule_j2_ueberhang.py"), encoding="utf-8").read()
exec(_q[:_q.index("ERGEBNIS, ERGEBNIS60 = {}, {}")])

QUELLEN = {"Oberarm_J3": ["Z72_J2_mit_Kabeldose", "Gelenkscheibe_J2_R", "Innenrohr_J2", "Distanzring_J2", "Platte_R",
                          "Platte_L", "Querjoch_Oberarm", "Innenrohr_J3", "Distanzring_J3", "Kabelkern_J3"],
           "Kabelkern_J2_fest": ["Kabelkern_J2"]}
KOERPER, BESTE, ALLE = {}, {}, {}
for occ_name, namen in QUELLEN.items():
    occ = [o for o in design.rootComponent.allOccurrences if o.component.name == occ_name][0]
    koerper = {b.name: b for b in occ.bRepBodies}
    for nm in namen:
        b = koerper[nm]
        KOERPER[nm] = b.lumps.count
        tri = netz_dreiecke(b)
        r60 = {r: pruefe(tri, u, COS60) for r, u in RICHTUNGEN.items()}
        r45 = {r: pruefe(tri, u) for r, u in RICHTUNGEN.items()}
        ALLE[nm] = {r: (r60[r][0], r45[r][0]) for r in RICHTUNGEN}
        rb = min(RICHTUNGEN, key=lambda r: (r45[r][0], r60[r][0]))
        BESTE[nm] = (rb, r60[rb][0], r45[rb][0], r60[rb][1][:6])
ERGEBNIS = {"Koerper": KOERPER, "Beste": BESTE}
