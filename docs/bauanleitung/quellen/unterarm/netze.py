"""Koerper des Unterarms am Einbauort, ohne Fusion (23.12.2026): Grundlage fuer die Bilder der Bauanleitung.

Lage aus dem App-Modell (app/public/modelle/kira6, grobes Netz, ein Koerper = eine zusammenhaengende Netzinsel),
feine Form aus den STL der Druckteile (gedreht wie in den CAD-Skripten, dann auf die Box des groben Koerpers gelegt).
Rahmen wie die CAD-Skripte: x vorn, y rechts, z hoch, J3 bei z 400. Masse in mm.
"""
import json, os
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

WURZEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
MODELL = os.path.join(WURZEL, "app/public/modelle/kira6")
Z_GLIED = [0.0, 0.0, 200.0, 400.0, 400.0, 655.0, 727.0]


def grobe_koerper():
    meta, roh = json.load(open(MODELL + ".json", encoding="utf-8")), open(MODELL + ".bin", "rb").read()
    aus = {}
    for t in meta["teile"]:
        V = np.frombuffer(roh, "<f4", t["pos"][1], t["pos"][0]).reshape(-1, 3).astype(float)
        F = np.frombuffer(roh, "<u4", t["idx"][1], t["idx"][0]).reshape(-1, 3).astype(int)
        V = V + [0, 0, Z_GLIED[t["glied"]]]
        _, w = np.unique(V.round(2), axis=0, return_inverse=True)
        G = w.reshape(-1)[F]
        n = G.max() + 1
        _, k = connected_components(coo_matrix((np.ones(2 * len(G)), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (n, n)), directed=False)
        je = k[G[:, 0]]
        inseln = sorted((np.flatnonzero(je == i)[0], i) for i in np.unique(je))
        aus[(t["glied"], tuple(t["farbe"]))] = (t["koerper"], [V[F[je == i]] for _, i in inseln])
    return aus


def lade_stl(pfad):
    d = open(pfad, "rb").read()
    a = np.frombuffer(d, np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), int.from_bytes(d[80:84], "little"), 84)
    return a["v"].reshape(-1, 3, 3).astype(float)


# ---------------------------------------------------------------- einfache Koerper (Dreiecke, n x 3 x 3)
def _achse(a):
    return {"x": np.array([1.0, 0, 0]), "y": np.array([0, 1.0, 0]), "z": np.array([0, 0, 1.0])}[a] if isinstance(a, str) else np.asarray(a, float) / np.linalg.norm(a)


def dreh(p, a, profil, n=64):
    """Drehkoerper: profil = geschlossene Folge (Hoehe entlang a, Radius), p = Fusspunkt."""
    a = _achse(a)
    u = np.cross(a, [0, 0, 1.0] if abs(a[2]) < 0.9 else [1.0, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    w = 2 * np.pi * np.arange(n + 1) / n
    pkt = np.array([[np.asarray(p, float) + h * a + r * (np.cos(t) * u + np.sin(t) * v) for t in w] for h, r in profil])
    T = []
    for i in range(len(profil)):
        A, B = pkt[i], pkt[(i + 1) % len(profil)]
        for k in range(n):
            T += [(A[k], A[k + 1], B[k + 1]), (A[k], B[k + 1], B[k])]
    T = np.array(T)
    T = T[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9]
    vol = np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum()
    return T if vol > 0 else T[:, ::-1]


zyl = lambda p, a, l, r, n=64: dreh(p, a, [(0, 0), (l, 0), (l, r), (0, r)], n)
ring = lambda p, a, l, ra, ri: dreh(p, a, [(0, ri), (l, ri), (l, ra), (0, ra)])


def lager(p, a, b, ra, ri):
    """Kugellager: Aussenring, Innenring, Deckscheibe 0,5 vertieft."""
    d = ra - ri
    i, o, t = ri + 0.22 * d, ra - 0.22 * d, 0.5
    return dreh(p, a, [(0, ri), (b, ri), (b, i), (b - t, i), (b - t, o), (b, o), (b, ra), (0, ra), (0, o), (t, o), (t, i), (0, i)])


KOPF = {2: (1.9, 2.0, 0.75), 3: (2.75, 3.0, 1.25), 5: (4.25, 5.0, 2.0)}      # Zylinderkopf ISO 4762: Radius, Hoehe, halbe SW


def schraube(p, a, l, m=3):
    """Zylinderkopf: p = Auflage unter dem Kopf, a = Richtung des Gewindes."""
    rk, hk, s = KOPF[m]
    return np.concatenate([dreh(p, a, [(-hk * 0.45, 0), (l, 0), (l, m / 2), (0, m / 2), (0, rk), (-hk, rk), (-hk, s * 1.12), (-hk * 0.45, s * 1.12)], 36)])


def senk(p, a, l, m=3):
    """Senkkopf 90 Grad: p = Mitte der Kopfoberseite."""
    return dreh(p, a, [(0.9, 0), (l, 0), (l, m / 2), (1.7, m / 2), (0.2, m), (0, m), (0, 1.1), (0.9, 1.1)], 36)


einsatz = lambda p, a: dreh(p, a, [(0, 1.3), (5, 1.3), (5, 2.5), (0, 2.5)], 32)           # p = Muendung, a = ins Teil hinein
magnet = lambda p, a: zyl(p, a, 3, 3, 40)


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    P = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([P[[f[a], f[b], f[c]]] for f in F for a, b, c in ((0, 1, 2), (0, 2, 3))])


def huelle(pts):
    pts = sorted(set(map(tuple, np.round(pts, 5))))
    def halb(q):
        o = []
        for p in q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(p)
        return o[:-1]
    return np.array(halb(pts) + halb(pts[::-1]))


def riemen(a, ra, b, rb, h0, h1, t, raum):
    """Riemen um zwei Kreise in der Ebene (p, q); raum(p, q, h) -> xyz."""
    w = 2 * np.pi * np.arange(96) / 96
    kr = lambda c, r: np.c_[c[0] + r * np.cos(w), c[1] + r * np.sin(w)]
    aussen, innen = huelle(np.r_[kr(a, ra + t), kr(b, rb + t)]), huelle(np.r_[kr(a, ra), kr(b, rb)])
    n = min(len(aussen), len(innen))
    assert len(aussen) == len(innen), (len(aussen), len(innen))
    k = np.argmin(np.linalg.norm(innen - aussen[0], axis=1))
    innen = np.roll(innen, -k, 0)
    T = []
    for i in range(n):
        j = (i + 1) % n
        A0, A1, B0, B1 = aussen[i], aussen[j], innen[i], innen[j]
        q = lambda P, h: np.array(raum(P[0], P[1], h), float)
        for w4 in ((q(A0, h0), q(A1, h0), q(A1, h1), q(A0, h1)), (q(B1, h0), q(B0, h0), q(B0, h1), q(B1, h1)),
                   (q(A0, h1), q(A1, h1), q(B1, h1), q(B0, h1)), (q(A1, h0), q(A0, h0), q(B0, h0), q(B1, h0))):
            T += [(w4[0], w4[1], w4[2]), (w4[0], w4[2], w4[3])]
    T = np.array(T)
    vol = np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum()
    return T if vol > 0 else T[:, ::-1]


def motor(p, a, laenge, bund, welle):
    """NEMA 17: p = Mitte der Flanschflaeche, a = Richtung der Welle (y oder z)."""
    h, f = 21.15, 3.5
    ecke = np.array([(h, -h + f), (h, h - f), (h - f, h), (-h + f, h), (-h, h - f), (-h, -h + f), (-h + f, -h), (h - f, -h)])
    p = np.array(p, float)
    q = (lambda u, v, w: p + [u, v, w]) if a == "z" else (lambda u, v, w: p + [u, w, v])
    T = []
    for i in range(8):
        A, B = ecke[i], ecke[(i + 1) % 8]
        c = [q(*A, -laenge), q(*B, -laenge), q(*B, 0), q(*A, 0)]
        T += [(c[0], c[1], c[2]), (c[0], c[2], c[3]), (q(0, 0, 0), c[3], c[2]), (q(0, 0, -laenge), c[1], c[0])]
    T = np.array(T)
    if np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0:
        T = T[:, ::-1]
    return np.concatenate([T, zyl(p, a, bund, 11, 48), zyl(p, a, welle, 2.5, 32)])
