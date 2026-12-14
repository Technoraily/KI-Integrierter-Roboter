"""Mindestwandstärke auf einem STL erzwingen (14.12.2026).

Verfahren (morphologisches Öffnen, verbreitet in DfAM-Werkzeugen): Netz in Voxel (H mm) umwandeln, mit einer Kugel
D_MIN öffnen (= überall dort Material behalten, wo eine Kugel D_MIN hineinpasst; dünnere Lippen, Keile, Splitter fallen
weg, scharfe Aussenkanten werden mit D_MIN/2 verrundet), grösstes Teil behalten, Fläche leicht glätten, wieder als STL.

Wofür: Schalen der Säule J2. Freischnitte für Teile, die planmässig durch die V6-Hülle ragen (Motor, Bremse, Riemen,
Ritzel, Boden), streifen die 2-mm-Wand und lassen Keile bis 0,05 mm (JLC3DP: «thin walls», Bambu: offene Wände).

Aufruf:  python stl_mindestwand.py EIN.stl AUS.stl [D_MIN=1.25] [H=0.15]
Danach immer: python druckpruefung.py AUS.stl --png <ordner>
"""
import sys, math
import numpy as np
from scipy import ndimage
from skimage import measure
import druckpruefung as dp


def mindestwand(V, F, d_min=1.25, h=0.15):
    occ, mn = dp.voxel(V, F, h)
    pad = int(math.ceil(d_min / h)) + 2
    occ = np.pad(occ, pad)
    mn = mn - pad * h
    r = d_min / 2 / h
    R = int(math.ceil(r))
    g = np.mgrid[-R:R + 1, -R:R + 1, -R:R + 1]
    ball = (g ** 2).sum(0) <= r * r
    op = ndimage.binary_opening(occ, structure=ball)
    lab, n = ndimage.label(op)
    if n > 1:
        gr = np.bincount(lab.ravel())
        gr[0] = 0
        op = lab == gr.argmax()
    vor, nach = occ.sum() * h ** 3, op.sum() * h ** 3
    f = ndimage.gaussian_filter(op.astype(np.float32), 0.6)
    verts, faces, _, _ = measure.marching_cubes(f, 0.5, spacing=(h, h, h))
    verts = verts + mn
    return verts, faces[:, ::-1], vor, nach, n


def schreibe_stl(pfad, V, F):
    tri = V[F].astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    rec = np.zeros(len(F), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["n"] = n
    rec["v"] = tri.reshape(-1, 9)
    with open(pfad, "wb") as fh:
        fh.write(b"stl_mindestwand.py".ljust(80, b" "))
        fh.write(np.uint32(len(F)).tobytes())
        fh.write(rec.tobytes())


if __name__ == "__main__":
    ein, aus = sys.argv[1], sys.argv[2]
    d_min = float(sys.argv[3]) if len(sys.argv) > 3 else 1.25
    h = float(sys.argv[4]) if len(sys.argv) > 4 else 0.15
    V, F = dp.lade_stl(ein)
    z0 = V[:, 2].min()
    V2, F2, vor, nach, teile = mindestwand(V, F, d_min, h)
    # Bettseite wieder exakt auf z = 0 (Glättung lässt die Unterseite um < h/2 wandern)
    unten = V2[:, 2] < V2[:, 2].min() + 0.6 * h
    V2[unten, 2] = V2[:, 2].min()
    V2[:, 2] += z0 - V2[:, 2].min()
    schreibe_stl(aus, V2, F2)
    print(f"{ein}: Volumen vorher {vor / 1000:.2f} cm³, nachher {nach / 1000:.2f} cm³ (-{(vor - nach) / vor * 100:.1f} %), "
          f"Teile nach dem Öffnen {teile}, {len(F2)} Dreiecke")
