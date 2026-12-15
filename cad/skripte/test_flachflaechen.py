"""Selbsttest für die Prüfung «grosse Aussenflächen ganz eben» in druckpruefung.py (15.12.2026).

Anlass: Die Wangen-Schalen J2 hatten eine leicht schräge/facettierte Aussenfläche (bis 5,4°) und liessen sich
darum nicht flach auf der grossen Fläche drucken. Dieser Test beweist, dass die Prüfung solche Flächen findet und
saubere Flächen durchlässt. Laufen lassen nach JEDER Änderung an druckpruefung.py und vor neuen Wangen/Schalen:

    python cad/skripte/test_flachflaechen.py            (Ende «ALLE TESTS OK», sonst Exit 1)
    python cad/skripte/test_flachflaechen.py --stl a.stl b.stl   (zusätzlich eigene Teile, nur Bericht)

Testplatten 130 x 110 mm (Grösse einer Wange), 4 mm dick, Oberseite = grosse Aussenfläche:
  eben, ganz schräg (eine Ebene, 3°), Knick 1°, Knick 0,5°, leicht gewölbt (R 3000 mm), 3 Facetten à 2°,
  eben mit 45°-Fase am Rand, und eine ebene Platte hochkant aufs Bett gestellt (Hinweis Drucklage).
Dazu die echten Wangen-Schalen J2 (Stand Druck 12/2026), die NICHT eben sind und darum auffallen müssen.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import druckpruefung as dp  # noqa: E402

L, B, D = 130.0, 110.0, 4.0
STL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export", "stl")


def platte(f, xs=None, ys=None):
    """Geschlossener Körper: Unterseite z = 0 eben, Oberseite z = f(x, y), senkrechte Seiten."""
    xs = np.linspace(0, L, 27) if xs is None else np.unique(np.asarray(xs, float))
    ys = np.linspace(0, B, 23) if ys is None else np.unique(np.asarray(ys, float))
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = np.vectorize(f)(X, Y)
    oben = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    unten = np.c_[X.ravel(), Y.ravel(), np.zeros(nx * ny)]
    V = np.r_[oben, unten]
    o = nx * ny
    idx = lambda i, j: i * ny + j  # noqa: E731
    F = []
    for i in range(nx - 1):
        for j in range(ny - 1):
            a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            F += [(a, b, c), (a, c, d)]                       # oben (Normale +z)
            F += [(a + o, c + o, b + o), (a + o, d + o, c + o)]  # unten (Normale -z)
    rand = [idx(i, 0) for i in range(nx)] + [idx(nx - 1, j) for j in range(1, ny)] + \
           [idx(i, ny - 1) for i in range(nx - 2, -1, -1)] + [idx(0, j) for j in range(ny - 2, 0, -1)]
    for k in range(len(rand)):
        p, q = rand[k], rand[(k + 1) % len(rand)]
        F += [(p, p + o, q + o), (p, q + o, q)]
    V, F = np.asarray(V, float), np.asarray(F, int)
    # Seitenwände nach aussen drehen (Volumen positiv)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    if np.einsum("ij,ij->i", a, np.cross(b - a, c - a)).sum() < 0:
        F = F[:, ::-1]
    return V, F


def drehen_hochkant(V, F):
    """Platte auf die lange Kante stellen (grosse Fläche senkrecht)."""
    R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    W = V @ R.T
    return W - [0, 0, W[:, 2].min()], F


def fase(x, y, s=3.0):
    r = min(x, y, L - x, B - y)
    return D - max(0.0, s - r)


KNICK = lambda w: (lambda x, y: D + max(0.0, x - L / 2) * math.tan(math.radians(w)))  # noqa: E731
R_W = 3000.0
FALLE = [
    # Name, Körper, erwartet «nicht eben»?, erwartet Hinweis Drucklage?
    ("eben", platte(lambda x, y: D), False, False),
    ("ganz schräg, eine Ebene 3°", platte(lambda x, y: D + x * math.tan(math.radians(3))), False, None),
    ("Knick 1° in der Mitte", platte(KNICK(1.0), xs=list(np.linspace(0, L, 27)) + [L / 2]), True, None),
    ("Knick 0,5° in der Mitte", platte(KNICK(0.5), xs=list(np.linspace(0, L, 27)) + [L / 2]), True, None),
    ("leicht gewölbt R 3000", platte(lambda x, y: D + 2 + math.sqrt(R_W ** 2 - (x - L / 2) ** 2) - R_W,
                                     xs=np.linspace(0, L, 61)), True, None),
    ("3 Facetten à 2°", platte(lambda x, y: D + 3 + min(0, (x - L / 3) * math.tan(math.radians(2)),
                                                       -(x - 2 * L / 3) * math.tan(math.radians(2))),
                               xs=list(np.linspace(0, L, 27)) + [L / 3, 2 * L / 3]), True, None),
    ("eben mit 45°-Fase 3 mm", platte(fase, xs=list(np.linspace(0, L, 27)) + [3, L - 3],
                                      ys=list(np.linspace(0, B, 23)) + [3, B - 3]), False, False),
    ("eben, aber hochkant aufs Bett gestellt", drehen_hochkant(*platte(lambda x, y: D)), False, True),
]
WANGEN = ["Saeule_J2/Schale_Wange_L.stl", "Saeule_J2/Schale_Wange_R.stl"]


def bericht(name, V, F):
    bef, hin, _, g = dp.flach_pruefen(V, F)
    lage = [h for h in hin if "grössten ebenen" in h]
    return bef, lage, g


def main():
    fehler = 0
    print("Testplatten (künstlich, bekanntes Ergebnis):")
    for name, (V, F), soll_bef, soll_lage in FALLE:
        bef, lage, _ = bericht(name, V, F)
        ok = (bool(bef) == soll_bef) and (soll_lage is None or bool(lage) == soll_lage)
        fehler += not ok
        print(f"  {'OK ' if ok else 'XX '} {name:40s} -> {'NICHT EBEN' if bef else 'eben':10s}"
              f"{'  + Hinweis Drucklage' if lage else ''}   (erwartet: {'nicht eben' if soll_bef else 'eben'}"
              f"{'' if soll_lage is None else (', Hinweis' if soll_lage else ', kein Hinweis')})")
        for b in bef:
            print("       " + b[:150])
    print("Echte Wangen-Schalen J2 (Druck 12/2026, schräge Aussenfläche – muss auffallen):")
    for w in WANGEN:
        p = os.path.join(STL_DIR, w)
        if not os.path.exists(p):
            print(f"  --  {w} fehlt, übersprungen")
            continue
        V, F = dp.lade_stl(p)
        bef, lage, _ = bericht(w, V, F)
        ok = bool(bef)
        fehler += not ok
        print(f"  {'OK ' if ok else 'XX '} {os.path.basename(w):40s} -> {'NICHT EBEN (richtig erkannt)' if bef else 'eben – Prüfung zu lasch!'}")
        for b in bef:
            print("       " + b[:150])
    if "--stl" in sys.argv:
        print("Eigene Teile:")
        for p in sys.argv[sys.argv.index("--stl") + 1:]:
            V, F = dp.lade_stl(p)
            bef, lage, g = bericht(p, V, F)
            print(f"  {os.path.basename(p):40s} -> {'NICHT EBEN' if bef else 'eben'}"
                  + (f", grösste ebene Aussenfläche {g['eben'] / 100:.0f} cm²" if g else ""))
            for b in bef + lage:
                print("       " + b[:150])
    print("ALLE TESTS OK" if fehler == 0 else f"{fehler} TEST(S) FALSCH – Prüfung druckpruefung.py korrigieren")
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
