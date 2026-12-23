"""Innenrohre und Distanzringe J2 / J3 als STL, ohne Fusion (23.12.2026).

Das gedruckte Innenrohr J2 mit Loch 8,2 ging nicht auf die 8-mm-Achse. Die Teile halten nur die Innenringe auf
Abstand und brauchen keine Zentrierung: Loch 8,5 und an beiden Enden Fase 0,5 (gegen den «Elefantenfuss» der ersten
Schicht). Längen wie in oberarm_j3.py. Teile stehen, Mitte auf x = y = 0, Unterseite z = 0.

    python cad/skripte/rohre_ringe_stl.py
"""
import math, os, struct

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export", "stl", "Oberarm_J3")
D_INNEN, D_AUSSEN, FASE, N = 8.5, 11.6, 0.5, 128
LAENGE = {"Innenrohr_J2": None, "Innenrohr_J3": None, "Distanzring_J2": None,   # None = vom bisherigen STL
          "Distanzring_J3_1.8": 1.8, "Distanzring_J3_2.0": 2.0, "Distanzring_J3_2.2": 2.2}


def hoehe(pfad):
    d = open(pfad, "rb").read()
    z = [struct.unpack_from("<f", d, 84 + 50 * i + 12 + 12 * e + 8)[0]
         for i in range(struct.unpack_from("<I", d, 80)[0]) for e in range(3)]
    return round(max(z) - min(z), 3)


def rohr(h):
    ri, ra = D_INNEN / 2, D_AUSSEN / 2
    profil = [(ri + FASE, 0), (ra, 0), (ra, h), (ri + FASE, h), (ri, h - FASE), (ri, FASE)]

    def p(i, k):
        r, z = profil[k]
        w = 2 * math.pi * (i % N) / N
        return (r * math.cos(w), r * math.sin(w), z)

    for i in range(N):
        for k in range(len(profil)):
            m = (k + 1) % len(profil)
            yield p(i, k), p(i + 1, k), p(i + 1, m)
            yield p(i, k), p(i + 1, m), p(i, m)


for name, h in LAENGE.items():
    pfad = os.path.join(ZIEL, name + ".stl")
    h = h or hoehe(pfad)
    dreiecke = list(rohr(h))
    with open(pfad, "wb") as f:
        f.write(bytes(80) + struct.pack("<I", len(dreiecke)))
        for t in dreiecke:
            f.write(struct.pack("<12fH", 0, 0, 0, *t[0], *t[1], *t[2], 0))
    print("%-20s Loch %.1f, aussen %.1f, Länge %.2f mm" % (name, D_INNEN, D_AUSSEN, h))
