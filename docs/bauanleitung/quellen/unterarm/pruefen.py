"""Prueft die Szenen der Bauanleitung Unterarm (ohne Fusion, ca. 10 s):
1. Liegt jedes feine Teil deckungsgleich auf dem Koerper im App-Modell (nicht gespiegelt oder verdreht)?
2. Laesst sich der Unterarm gerade auf die Achse J3 schieben, und danach die Oberarm-Platte L, wenn beide Anschlagschrauben
   M5 mit O-Ringen schon eingesetzt sind? Gegenprobe J3 = 180 Grad muss Zusammenstoesse melden.

    python pruefen.py <ordner fuer szenen.*>
"""
import os, sys
_hier = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _hier)
__file__ = os.path.join(_hier, "szenen.py")
exec(open(__file__, encoding="utf-8").read())
from scipy.spatial import cKDTree


def punkte(T, ab, hoechstens=60000):
    r = np.random.default_rng(1)
    n = np.minimum(np.ceil(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2 / ab).astype(int), hoechstens)
    i = np.repeat(np.arange(len(T)), n)
    a, b = r.random((2, len(i)))
    m = a + b > 1
    a[m], b[m] = 1 - a[m], 1 - b[m]
    return T[i, 0] + a[:, None] * (T[i, 1] - T[i, 0]) + b[:, None] * (T[i, 2] - T[i, 0])


schlecht = []
PAAR = {"Z72_J3": "Z72_J3_mit_Kabeldose", "Gehaeuse_unten": "Body1", "Gehaeuse_oben": "Gehaeuse_J4_oben", "Rad_J4": "Rad_J4_Z64",
        "Exzenter_unten": "Exzenter_J4", "Bock_J4": "Anschlagbock_J4", "Doppelrad_J4": "Body18", "Rad_J5": "Rad_J5_Z60",
        "Buchse_innen": "Buchse_J5_innen", "Buchse_aussen": "Buchse_J5_aussen"}
for n in ("Gelenkscheibe_J3_R", "Seitenplatte_R", "Seitenplatte_L", "Zapfen_J4", "Pendel_J4", "Doppelrad_J5", "Lasche_J5", "Zapfen_J5"):
    PAAR[n] = n
for n, z in PAAR.items():
    d = cKDTree(punkte(K[n], 0.3)).query(punkte(grob[z], 1.5))[0]
    if d.max() > 1.3:
        schlecht.append("Lage %s: %.1f mm" % (n, d.max()))
print("Lage:", len(PAAR), "Teile verglichen")

Z = 0.5
zelle = lambda P: (np.round(P[:, 0] / Z).astype(int) + 2000) * 10000 + np.round(P[:, 2] / Z).astype(int)


def saeulen(P, s):                                           # je Spalte (x, z) der Punkt, der am weitesten nach s reicht
    c = zelle(P)
    o = np.argsort(c)
    u, i = np.unique(c[o], return_index=True)
    return u, s * np.maximum.reduceat(s * P[o, 1], i)


RECHTS = {"Platte_R": K["Platte_R"], "Schraube_R": insel([-22.2, 27.0, 351.2], [-13.7, 48.0, 359.7]), "O-Ringe_R": grob["Gummiring_J3_R"],
          "Motor_J3": grob["Motor_J3_17CS04A"], "Oberarm": np.concatenate([insel([-25.0, -35.0, 278.0], [35.0, 35.0, 298.0]),
                                                                          insel([-18.0, -46.2, 316.2], [-10.1, 77.4, 324.1])])}
LINKS = {"Platte_L": K["Platte_L"], "Schraube_L": insel([-22.2, -48.0, 351.2], [-13.7, -27.0, 359.7]), "O-Ringe_L": grob["Gummiring_J3_L"]}
arm_ = {k: punkte(K[k], 0.12) for n in FUSS + J4F + PL for k in G.get(n, [n]) if k != "Distanzring_J3"}
for w in (-20, 0, 15, 60, 100, 180):
    a = math.radians(w)
    stoesse = []
    for s, fest in ((1, RECHTS), (-1, LINKS)):
        F = {n: saeulen(punkte(T, 0.12), -s) for n, T in fest.items()}
        for k, P in arm_.items():
            x, z = P[:, 0], P[:, 2] - 400
            u1, y1 = saeulen(np.c_[x * math.cos(a) + z * math.sin(a), P[:, 1], 400 - x * math.sin(a) + z * math.cos(a)], s)
            for n, (u2, y2) in F.items():
                _, i, j = np.intersect1d(u1, u2, return_indices=True)
                if len(i) and (s * (y1[i] - y2[j])).max() > 0.4:
                    stoesse.append("%s/%s" % (k, n))
    print("J3 %4d:" % w, "frei" if not stoesse else "%d Zusammenstoesse" % len(stoesse), "(Gegenprobe)" if w == 180 else "")
    if bool(stoesse) != (w == 180):
        schlecht.append("Aufschieben J3 %d: %s" % (w, stoesse[:4]))
print("OK" if not schlecht else "FEHLER " + "; ".join(schlecht))
sys.exit(bool(schlecht))
