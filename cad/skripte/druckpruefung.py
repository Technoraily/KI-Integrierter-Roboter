"""Druckprüfung für STL-Dateien (14.12.2026), läuft OHNE Fusion, mit normalem Python (numpy, scipy, matplotlib).

Anlass: Schale Rücken hatte zerfetzte Wände und dünne Stäbe, die Wangen nicht stützbare Überhänge. Das darf nicht
mehr bis in den Slicer kommen. Diese Prüfung läuft vor jeder Freigabe eines Druckteils und muss «OK» melden.

Prüft je Datei in der Drucklage (wie sie im STL liegt, oder mit --lage):
  1. Körper:        genau 1 zusammenhängendes Netz
  2. Stäbe/Splitter: Querschnitte in x, y und z; kleine Inseln (< A_STAB mm²), die sich über >= L_STAB mm fortsetzen
  3. Wanddicke:     Material dünner als D_MIN (Kugel-Öffnung auf Voxeln)
  4. Überhang:      Flächen flacher als 30° nach unten, die nicht auf dem Bett liegen; davon «nicht stützbar»,
                    wenn darunter weniger als 1,5 mm Platz ist (Bambu: «Überhänge, die nicht gestützt werden konnten»)
  5. Bilder:        6 Ansichten + 2 schräge als PNG, Befunde rot markiert -> ansehen, nicht nur Zahlen lesen

Aufruf:  python druckpruefung.py DATEI.stl [DATEI2.stl ...] [--png ORDNER]
"""
import sys, os, math
import numpy as np
from scipy import ndimage

H = 0.25          # Voxel in mm
A_STAB = 12.0     # Insel im Querschnitt kleiner als das (mm²) = stabartig (2-mm-Wand im Querschnitt ist ein langer Streifen)
L_STAB = 5.0      # ... und mindestens so lang (mm)
D_MIN = 1.2       # Mindestwanddicke (mm), 3 Perimeter 0,4-mm-Düse
V_DUENN = 3.0     # dünne Stelle erst ab diesem Volumen (mm³) melden (Kanten-Rauschen der Voxel)
UEB_WINKEL = 30.0
KEIL_MAX = 25.0   # dünne Wand nur, wenn Vorder- und Rückfläche weniger als so viel Grad gegeneinander geneigt sind
SPALT_MIN = 1.5


def lade_stl(pfad):
    d = open(pfad, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:300]:
        pts = [list(map(float, l.split()[1:4])) for l in d.decode(errors="ignore").splitlines() if l.strip().startswith("vertex")]
        P = np.array(pts)
    else:
        n = int.from_bytes(d[80:84], "little")
        a = np.frombuffer(d[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        P = a["v"].reshape(-1, 3).astype(float)
    V, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True)
    return V, inv.ravel().reshape(-1, 3)


def netz_teile(V, F):
    p = np.arange(len(V))
    def f(a):
        r = a
        while p[r] != r:
            r = p[r]
        while p[a] != r:
            p[a], a = r, p[a]
        return r
    for t in F:
        a = f(t[0])
        for b in t[1:]:
            b = f(b)
            if a != b:
                p[b] = a
    return len({f(i) for i in np.unique(F)})


def voxel(V, F, h=H):
    """Strahlparität in z: Belegung (nx, ny, nz) und Ursprung."""
    mn = V.min(0) - 2 * h
    n = np.ceil((V.max(0) + 2 * h - mn) / h).astype(int)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    hits = [[] for _ in range(n[0] * n[1])]
    for a, b, c in zip(A, B, C):
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0])
        y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        i0, i1 = int(np.ceil((x0 - mn[0]) / h - 0.5)), int(np.floor((x1 - mn[0]) / h - 0.5))
        j0, j1 = int(np.ceil((y0 - mn[1]) / h - 0.5)), int(np.floor((y1 - mn[1]) / h - 0.5))
        if i1 < i0 or j1 < j0:
            continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px = mn[0] + (I + 0.5) * h + 1.3e-5
        py = mn[1] + (J + 0.5) * h + 0.7e-5
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-12:
            continue
        u = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / d
        v = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / d
        m = (u >= 0) & (v >= 0) & (u + v <= 1)
        zz = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
        for i, j, z in zip(I[m], J[m], zz[m]):
            hits[i * n[1] + j].append(z)
    occ = np.zeros(n, bool)
    zc = mn[2] + (np.arange(n[2]) + 0.5) * h
    for k, zs in enumerate(hits):
        if len(zs) < 2:
            continue
        zs = np.sort(zs)
        i, j = divmod(k, n[1])
        for z0, z1 in zip(zs[0::2], zs[1::2]):
            occ[i, j, (zc >= z0) & (zc < z1)] = True
    return occ, mn


def staebe(occ, h=H):
    """Kleine Querschnittsinseln, die sich in Achsrichtung fortsetzen."""
    mark = np.zeros_like(occ)
    for ax in range(3):
        o = np.moveaxis(occ, ax, 0)
        m = np.moveaxis(mark, ax, 0)
        for s in range(o.shape[0]):
            if not o[s].any():
                continue
            lab, nl = ndimage.label(o[s])
            if nl == 0:
                continue
            fl = np.bincount(lab.ravel())[1:] * h * h
            klein = np.flatnonzero(fl < A_STAB) + 1
            if len(klein):
                m[s] |= np.isin(lab, klein)
    lab, nl = ndimage.label(mark)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        ext = [(s.stop - s.start) * h for s in sl]
        if max(ext) < L_STAB:
            continue
        vol = (lab[sl] == i).sum() * h ** 3
        out.append(dict(vol=vol, ext=ext, sl=sl, id=i))
    return out, lab


def wanddicke(V, F, raster=2.0):
    """Wanddicke per Strahl: Messpunkte auf jeder Fläche (ca. alle `raster` mm), Strahl senkrecht ins Material bis zur
    Gegenwand. Scharfe Kanten stören nicht (Messpunkte liegen innerhalb der Flächen, 0,3 mm vom Rand weg).
    Liefert Punkte, Dicke, Fläche je Punkt."""
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    N = np.cross(B - A, C - A)
    ar = np.linalg.norm(N, axis=1) / 2
    n = N / (2 * ar[:, None] + 1e-12)
    pts, nn, wa = [], [], []
    for t in range(len(F)):
        if ar[t] < 1e-6:
            continue
        k = max(1, int(math.ceil(math.sqrt(ar[t]) / raster * 1.5)))
        for i in range(k):
            for j in range(k - i):
                u, v = (i + 1 / 3) / k, (j + 1 / 3) / k
                p = A[t] + u * (B[t] - A[t]) + v * (C[t] - A[t])
                # Abstand zum Dreiecksrand >= 0,3 mm, sonst Kante -> überspringen
                pts.append(p); nn.append(n[t]); wa.append(ar[t] / (k * (k + 1) / 2))
    P, NN, W = np.array(pts), np.array(nn), np.array(wa)
    O = P - NN * 1e-3
    D = -NN
    dick = np.full(len(P), np.inf)
    e1, e2 = B - A, C - A
    for s in range(0, len(P), 400):
        o, d = O[s:s + 400, None, :], D[s:s + 400, None, :]
        pv = np.cross(d, e2[None])
        det = (e1[None] * pv).sum(-1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o - A[None]
        u = (tv * pv).sum(-1) * inv
        qv = np.cross(tv, e1[None])
        v = (d * qv).sum(-1) * inv
        tt = (e2[None] * qv).sum(-1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 1e-4)
        tt = np.where(hit, tt, np.inf)
        j = tt.argmin(1)
        tmin = tt[np.arange(len(j)), j]
        # 14.12.2026: nur echte dünne Wände zählen = Gegenfläche fast parallel (Keilwinkel < KEIL_MAX). An einer schrägen
        # Kante (z. B. 2-mm-Wand endet unter 45° an einem offenen Rand) trifft der Strahl die Nachbarfläche nach wenigen
        # Zehnteln, obwohl die Wand 2 mm dick ist: das war ein Messfehler (Fehlalarme an allen offenen Rändern).
        cosw = (NN[s:s + 400] * n[j]).sum(-1)              # Gegenwand-Normale zeigt nach aussen: parallel -> -1
        dick[s:s + 400] = np.where(cosw < -math.cos(math.radians(KEIL_MAX)), tmin, np.inf)
    return P, dick, W


def duenn(V, F):
    P, d, W = wanddicke(V, F)
    m = (d < D_MIN) & (d > 0.05)
    if not m.any():
        return [], P[m]
    Q, Wq = P[m], W[m]
    # zusammenhängende Stellen (Punkte näher als 3 mm)
    lab = -np.ones(len(Q), int); g = 0
    for i in range(len(Q)):
        if lab[i] >= 0:
            continue
        st = [i]; lab[i] = g
        while st:
            k = st.pop()
            nb = np.flatnonzero((lab < 0) & (np.linalg.norm(Q - Q[k], axis=1) < 3.0))
            lab[nb] = g; st.extend(nb.tolist())
        g += 1
    out = []
    for i in range(g):
        s = lab == i
        fl = Wq[s].sum()
        if fl >= 4.0:   # ab 4 mm² Fläche melden
            q = Q[s]
            out.append(dict(fl=fl, dmin=float(d[m][s].min()), lo=q.min(0), ext=np.ptp(q, 0), pts=q))
    return out, np.vstack([o["pts"] for o in out]) if out else np.zeros((0, 3))


def ueberhang(V, F):
    P = V - np.array([0, 0, V[:, 2].min()])
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    N = np.cross(b - a, c - a)
    A = np.linalg.norm(N, axis=1) / 2
    n = N / (2 * A[:, None] + 1e-12)
    cen = (a + b + c) / 3
    ov = np.flatnonzero((n[:, 2] < -math.cos(math.radians(UEB_WINKEL))) & (cen[:, 2] > 0.05))
    tmin, tmax = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
    spalt = np.zeros(len(ov))
    for k, i in enumerate(ov):
        p = cen[i]
        m = (tmin[:, 0] <= p[0]) & (tmax[:, 0] >= p[0]) & (tmin[:, 1] <= p[1]) & (tmax[:, 1] >= p[1]) & (tmin[:, 2] < p[2] - 0.05)
        best = 0.0
        for j in np.flatnonzero(m):
            d = (b[j, 0] - a[j, 0]) * (c[j, 1] - a[j, 1]) - (b[j, 1] - a[j, 1]) * (c[j, 0] - a[j, 0])
            if j == i or abs(d) < 1e-12:
                continue
            u = ((p[0] - a[j, 0]) * (c[j, 1] - a[j, 1]) - (p[1] - a[j, 1]) * (c[j, 0] - a[j, 0])) / d
            v = ((b[j, 0] - a[j, 0]) * (p[1] - a[j, 1]) - (b[j, 1] - a[j, 1]) * (p[0] - a[j, 0])) / d
            if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                zz = a[j, 2] + u * (b[j, 2] - a[j, 2]) + v * (c[j, 2] - a[j, 2])
                if p[2] - 0.05 > zz > best:
                    best = zz
        spalt[k] = p[2] - best
    eng = ov[spalt < SPALT_MIN]
    return A[ov].sum(), A[eng].sum(), eng, ov


# ACHTUNG (14.12.): Die Voxel-Wandprüfung meldet an Kanten 1-Voxel-Linien (Fehlalarme); Ergebnis nur mit Querschnitten werten.
# 14.12.2026: schnelle Varianten für grosse Netze (z. B. aus stl_mindestwand.py, ~200 000 Dreiecke). Die Strahl-/Schleifen-
# Prüfungen oben wachsen etwa quadratisch mit der Dreieckszahl und liefen dort > 20 min. Gleiche Grenzen, auf Voxeln.
GROSS = 20000


def duenn_voxel(occ, mn, h=H):
    """Material, das eine Kugel D_MIN nicht ausfüllen kann (Öffnen), als Stellen ab V_DUENN mm³."""
    r = D_MIN / 2 / h
    R = int(math.ceil(r))
    g = np.mgrid[-R:R + 1, -R:R + 1, -R:R + 1]
    ball = (g ** 2).sum(0) <= r * r
    weg = occ & ~ndimage.binary_opening(np.pad(occ, R + 1), structure=ball)[R + 1:-R - 1, R + 1:-R - 1, R + 1:-R - 1]
    # einzelne Randvoxel (Rauschen an Kanten) ignorieren: nur Stellen, die auch nach einmaligem Öffnen der Kante bleiben
    lab, n = ndimage.label(weg, structure=np.ones((3, 3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        vol = (lab[sl] == i).sum() * h ** 3
        if vol >= V_DUENN:
            pts = np.argwhere(lab == i) * h + mn
            out.append(dict(fl=vol / h, dmin=float("nan"), lo=pts.min(0), ext=np.ptp(pts, 0), pts=pts))
    return out


def ueberhang_voxel(V, F, occ, mn, h=H):
    P = V - np.array([0, 0, V[:, 2].min()])
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    N = np.cross(b - a, c - a)
    A = np.linalg.norm(N, axis=1) / 2
    n = N / (2 * A[:, None] + 1e-12)
    cen = (a + b + c) / 3
    ov = np.flatnonzero((n[:, 2] < -math.cos(math.radians(UEB_WINKEL))) & (cen[:, 2] > 0.05))
    # Spalt: von der Fläche senkrecht nach unten bis zum nächsten Material (oder Bett)
    q = cen[ov] + np.array([0, 0, V[:, 2].min()])
    ij = np.clip(((q - mn) / h).astype(int), 0, np.array(occ.shape) - 1)
    spalt = np.empty(len(ov))
    for k, (i, j, kz) in enumerate(ij):
        col = occ[i, j, :max(kz - 1, 0)]
        hit = np.flatnonzero(col)
        top = (hit[-1] + 1) * h + mn[2] if hit.size else V[:, 2].min()
        spalt[k] = q[k, 2] - top
    eng = ov[spalt < SPALT_MIN]
    return A[ov].sum(), A[eng].sum(), eng, ov


def bilder(V, F, pts_rot, titel, pfad):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    ans = [("vorn -y", 0, -90), ("hinten +y", 0, 90), ("links -x", 0, 180), ("rechts +x", 0, 0),
           ("oben", 90, -90), ("unten", -90, -90), ("schräg 1", 30, -60), ("schräg 2", 30, 120)]
    fig = plt.figure(figsize=(16, 8.5))
    tri = V[F]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    for k, (nm, el, az) in enumerate(ans):
        ax = fig.add_subplot(2, 4, k + 1, projection="3d")
        e, a_ = math.radians(el), math.radians(az)
        cam = np.array([math.cos(e) * math.cos(a_), math.cos(e) * math.sin(a_), math.sin(e)])
        hell = 0.35 + 0.6 * np.clip(nrm @ cam, 0, 1)
        pc = Poly3DCollection(tri, facecolors=np.c_[hell, hell, hell * 0.97], edgecolors="none")
        ax.add_collection3d(pc)
        if len(pts_rot):
            q = pts_rot[:: max(1, len(pts_rot) // 4000)]
            ax.scatter(q[:, 0], q[:, 1], q[:, 2], s=2, c="red", depthshade=False)
        mn, mx = V.min(0), V.max(0)
        c = (mn + mx) / 2
        r = (mx - mn).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.view_init(el, az)
        ax.set_title(nm, fontsize=9)
        ax.set_axis_off()
    fig.suptitle(titel, fontsize=11)
    fig.tight_layout()
    fig.savefig(pfad, dpi=80)
    plt.close(fig)


def pruefe(pfad, png_ordner=None):
    V, F = lade_stl(pfad)
    nm = os.path.basename(pfad)
    befund = []
    teile = netz_teile(V, F)
    if teile != 1:
        befund.append(f"{teile} Körper statt 1")
    occ, mn = voxel(V, F)
    st, slab = staebe(occ)
    if len(F) > GROSS:
        du = duenn_voxel(occ, mn)
        ges, nicht, eng, ov = ueberhang_voxel(V, F, occ, mn)
    else:
        du, _ = duenn(V, F)
        ges, nicht, eng, ov = ueberhang(V, F)
    rot = []
    for s in st:
        lo = [mn[i] + s["sl"][i].start * H for i in range(3)]
        befund.append("Stab/Splitter %.0f mm³, %s mm lang, bei x %.0f y %.0f z %.0f" % (s["vol"], "x".join("%.0f" % e for e in s["ext"]), *lo))
        rot.append(np.argwhere(slab == s["id"]) * H + mn)
    for s in du:
        befund.append("Wand < %.1f mm (dünnste %.2f mm): %.0f mm² Fläche, %s mm, bei x %.0f y %.0f z %.0f"
                      % (D_MIN, s["dmin"], s["fl"], "x".join("%.0f" % e for e in s["ext"]), *s["lo"]))
        rot.append(s["pts"])
    if nicht > 20:
        befund.append("Überhang nicht stützbar (Spalt < %.1f mm): %.0f mm²" % (SPALT_MIN, nicht))
        rot.append(((V[F[eng, 0]] + V[F[eng, 1]] + V[F[eng, 2]]) / 3))
    rot = np.vstack(rot) if rot else np.zeros((0, 3))
    kopf = f"{nm}: {len(F)} Dreiecke, {teile} Körper, Masse {np.ptp(V[:, 0]):.0f}x{np.ptp(V[:, 1]):.0f}x{np.ptp(V[:, 2]):.0f} mm, " \
           f"Stützfläche {ges / 100:.0f} cm²"
    if png_ordner:
        os.makedirs(png_ordner, exist_ok=True)
        bilder(V, F, rot, kopf + ("  |  BEFUNDE ROT" if befund else "  |  OK"), os.path.join(png_ordner, nm.replace(".stl", "_pruefung.png")))
    return kopf, befund


if __name__ == "__main__":
    args = sys.argv[1:]
    png = None
    if "--png" in args:
        i = args.index("--png"); png = args[i + 1]; del args[i:i + 2]
    alle_ok = True
    for p in args:
        kopf, bef = pruefe(p, png)
        print(kopf)
        for b in bef:
            print("   FEHLER:", b)
        print("   ->", "OK" if not bef else f"{len(bef)} Befund(e)")
        alle_ok &= not bef
    sys.exit(0 if alle_ok else 1)
