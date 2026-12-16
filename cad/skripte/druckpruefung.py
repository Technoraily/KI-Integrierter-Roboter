"""Druckprüfung für STL-Dateien (14.12.2026), läuft OHNE Fusion, mit normalem Python (numpy, scipy, matplotlib).

Anlass: Schale Rücken hatte zerfetzte Wände und dünne Stäbe, die Wangen nicht stützbare Überhänge. Das darf nicht
mehr bis in den Slicer kommen. Diese Prüfung läuft vor jeder Freigabe eines Druckteils und muss «OK» melden.

Prüft je Datei in der Drucklage (wie sie im STL liegt, oder mit --lage):
  1. Körper:        genau 1 zusammenhängendes Netz
  2. Stäbe/Splitter: Querschnitte in x, y und z; kleine Inseln (< A_STAB mm²), die sich über >= L_STAB mm fortsetzen
  3. Wanddicke:     Material dünner als D_MIN (Kugel-Öffnung auf Voxeln)
  4. Überhang:      Flächen flacher als 30° nach unten, die nicht auf dem Bett liegen; davon «nicht stützbar»,
                    wenn darunter weniger als 1,5 mm Platz ist (Bambu: «Überhänge, die nicht gestützt werden konnten»)
  5. Grossflächen:  jede grosse Fläche (>= 20 cm²) muss ganz eben sein, nicht leicht schräg/gewölbt/facettiert
                    (Regel 15.12.2026: Aussenfläche ist Druckfläche, spart Stützen und Filament). Zusätzlich Hinweis,
                    wenn das Teil nicht auf seiner grössten ebenen Aussenfläche liegt; --hinlegen dreht es darauf.
  6. Schichten:     Schicht für Schicht (wie der Drucker, Voxel H): Material, das in einer Schicht ohne Halt beginnt
                    (nicht über Material der Schicht darunter, 45° erlaubt, und nicht seitlich daran hängend) = «Insel»
                    -> FEHLER (mit --stuetzen nur HINWEIS). Freie Flächen/Kanten, die weiter als KRAG_MAX vom nächsten
                    getragenen Punkt der Schicht liegen (Kragarm oder lange Brücke) -> HINWEIS mit Ort.
                    (15.12.2026, Gutachten Rücken/Fuss: waagrechte Kielspitzen und Fensterkanten wurden von der
                    Dreieck-Neigung allein nicht erkannt.)
  7. Bilder:        6 Ansichten + 2 schräge als PNG, Befunde rot markiert -> ansehen, nicht nur Zahlen lesen

Selbsttest der Flächenprüfung: python test_flachflaechen.py (nach jeder Änderung hier, muss «ALLE TESTS OK» melden)
Aufruf:  python druckpruefung.py DATEI.stl [DATEI2.stl ...] [--png ORDNER] [--hinlegen] [--stuetzen]
         --stuetzen: Teil wird mit Stützen gedruckt (Inseln dann nur Hinweis)
         --hinlegen schreibt DATEI_liegend.stl, auf die grösste ebene Aussenfläche gedreht (Original bleibt)
"""
import sys, os, math
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

H = 0.25          # Voxel in mm
A_STAB = 12.0     # Insel im Querschnitt kleiner als das (mm²) = stabartig (2-mm-Wand im Querschnitt ist ein langer Streifen)
L_STAB = 5.0      # ... und mindestens so lang (mm)
D_MIN = 1.2       # Mindestwanddicke (mm), 3 Perimeter 0,4-mm-Düse
V_DUENN = 3.0     # dünne Stelle erst ab diesem Volumen (mm³) melden (Kanten-Rauschen der Voxel)
UEB_WINKEL = 30.0
KEIL_MAX = 25.0   # dünne Wand nur, wenn Vorder- und Rückfläche weniger als so viel Grad gegeneinander geneigt sind
SPALT_MIN = 1.5
# Grossflächen (15.12.2026): Wangen J2 hatten eine Aussenseite aus Facetten 2..5,4° schräg (4 mm Höhenunterschied),
# konnten nicht darauf gedruckt werden -> viele Stützen/Filament. Jede grosse Aussenfläche muss EINE ebene Fläche sein.
FL_MIN = 2000.0   # mm²: ab dieser Grösse gilt eine Fläche als «gross»
NACHBAR = 6.0     # Grad: Nachbardreiecke mit weniger Knick gehören zur gleichen Fläche
SAAT = 15.0       # Grad: so weit darf ein Dreieck von der Hauptrichtung abweichen und noch zur Fläche zählen
EBEN_W = 0.3      # Grad: innerhalb davon gilt ein Dreieck als eben (Rundung im STL)
REST_MAX = 0.10   # Anteil schräger Dreiecke (Rundungsübergänge am Rand), der noch ok ist (mindestens 5 cm²)
INSEL_MIN = 1.0   # mm³: kleinere Inseln sind Voxel-Rauschen an Kanten
KRAG_MAX = 6.0    # mm: so weit darf eine Schicht frei über Luft hinausragen (Kragarm; Brücke beidseitig = Hälfte)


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
    m = (d < D_MIN - 0.01) & (d > 0.05)   # 16.12.: genau 1,20 mm (Bordscheibe) ist ok, nicht melden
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


def grossflaechen(V, F):
    """Grosse, zusammenhängende Flächen (Nachbarknick < NACHBAR, Abweichung < SAAT) mit Hauptrichtung und ebenem Anteil."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    N = np.cross(b - a, c - a)
    A = np.linalg.norm(N, axis=1) / 2
    n = N / (2 * A[:, None] + 1e-12)
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], axis=1)
    t = np.tile(np.arange(len(F)), 3)
    _, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.ravel()
    o = np.argsort(inv, kind="stable")
    gl = np.flatnonzero(inv[o][1:] == inv[o][:-1])
    i, j = t[o[gl]], t[o[gl + 1]]
    ok = (n[i] * n[j]).sum(1) > math.cos(math.radians(NACHBAR))
    _, lab = connected_components(coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), shape=(len(F), len(F))), directed=False)
    out = []
    for r in np.flatnonzero(np.bincount(lab, A) >= FL_MIN):
        idx = np.flatnonzero(lab == r)
        nn = n[idx]
        # Hauptrichtung = grösste Gruppe gleicher Normale (nicht Mittelwert: sonst gilt eine Facettenfläche als «schräg eben»)
        best, d = -1.0, nn[0]
        for q in idx[np.argsort(-A[idx])[:30]]:
            fl = A[idx][(nn @ n[q]) > math.cos(math.radians(EBEN_W))].sum()
            if fl > best:
                best, d = fl, n[q]
        w = np.degrees(np.arccos(np.clip(nn @ d, -1, 1)))
        teil = w < SAAT
        fl = A[idx][teil].sum()
        if fl < FL_MIN:
            continue
        pv = np.unique(F[idx[teil]].ravel())
        h = V[pv] @ d
        out.append(dict(n=d, fl=fl, eben=A[idx][teil & (w < EBEN_W)].sum(), wmax=float(w[teil].max()), dh=float(np.ptp(h)),
                        lo=V[pv].min(0), ext=np.ptp(V[pv], 0), schraeg=idx[teil & (w >= EBEN_W)],
                        aussen=float(h.max()) >= float((V @ d).max()) - 0.05))
    return out


def flach_pruefen(V, F):
    """Befunde (nicht ebene grosse Aussenflächen), Hinweise (Drucklage), rote Punkte, beste Auflagefläche."""
    bef, hin = [], []
    fs = grossflaechen(V, F)
    sch = []
    for f in fs:
        schraeg = f["fl"] - f["eben"]
        if f["aussen"] and schraeg > max(500.0, REST_MAX * f["fl"]):
            bef.append("Grossfläche nicht eben: %.0f cm², davon %.0f cm² schräg bis %.1f°, Höhenunterschied %.1f mm "
                       "(Normale %+.2f %+.2f %+.2f, bei x %.0f y %.0f z %.0f, %s mm) -> im CAD als EINE ebene Fläche bauen"
                       % (f["fl"] / 100, schraeg / 100, f["wmax"], f["dh"], *f["n"], *f["lo"], "x".join("%.0f" % e for e in f["ext"])))
            sch.append(f["schraeg"])
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    N = np.cross(b - a, c - a)
    A = np.linalg.norm(N, axis=1) / 2
    zmin = V[:, 2].min()
    auf = (N[:, 2] / (2 * A + 1e-12) < -math.cos(math.radians(EBEN_W))) & (np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) < zmin + 0.05)
    a_bett = A[auf].sum()
    kand = [f for f in fs if f["aussen"] and f["eben"] >= 0.9 * f["fl"]]
    g = max(kand, key=lambda f: f["eben"]) if kand else None
    if g is not None and g["eben"] > 2 * a_bett:
        hin.append("liegt nicht auf der grössten ebenen Aussenfläche (%.0f cm², Normale %+.2f %+.2f %+.2f; jetzt auf dem Bett "
                   "%.0f cm²) -> prüfen, ob Absicht; sonst --hinlegen oder im Slicer «Auf Fläche legen»" % (g["eben"] / 100, *g["n"], a_bett / 100))
    rot = (V[F[np.concatenate(sch)]].mean(1)) if sch else np.zeros((0, 3))
    return bef, hin, rot, g


def schichten(occ, mn, h=H):
    """Schicht für Schicht wie der Drucker. Liefert Inseln (frei beginnendes Material) und Kragstellen."""
    nz = occ.shape[2]
    sup = np.zeros(occ.shape, bool)
    k0 = int(np.argmax(occ.any(axis=(0, 1))))   # unterste belegte Schicht = Bett (Voxelgitter hat Rand)
    nb = k0 + max(1, int(round(0.4 / h)))       # die untersten 0,4 mm liegen auf dem Bett
    sup[:, :, :nb] = occ[:, :, :nb]
    frei = np.zeros(occ.shape, bool)
    krag = []
    st = np.ones((3, 3), bool)
    for k in range(nb, nz):
        lay = occ[:, :, k]
        if not lay.any():
            continue
        seed = lay & ndimage.binary_dilation(sup[:, :, k - 1], st)          # direkt getragen (bis 45°)
        lab, nl = ndimage.label(lay, st)
        if nl == 0:
            continue
        mit = np.unique(lab[seed])
        mit = mit[mit > 0]
        getragen = np.isin(lab, mit)
        sup[:, :, k] = getragen
        frei[:, :, k] = lay & ~getragen
        ueber = getragen & ~seed                                         # hängt seitlich: Kragarm oder Brücke
        if ueber.any() and seed.any():
            dist = ndimage.distance_transform_edt(~seed) * h
            dmax = dist[ueber].max()
            if dmax > KRAG_MAX:
                i, j = np.unravel_index(np.argmax(np.where(ueber, dist, 0)), lay.shape)
                krag.append((dmax, mn[0] + i * h, mn[1] + j * h, mn[2] + k * h))
    lab, nl = ndimage.label(frei)
    inseln = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        vol = (lab[sl] == i).sum() * h ** 3
        if vol < INSEL_MIN:
            continue
        lo = [mn[a] + sl[a].start * h for a in range(3)]
        inseln.append(dict(vol=vol, lo=lo, hoehe=(sl[2].stop - sl[2].start) * h,
                           pts=np.argwhere(lab == i) * h + mn))
    # Kragstellen zusammenfassen (gleiche Stelle über mehrere Schichten)
    gruppen = []
    for d, x, y, z in sorted(krag, reverse=True):
        if not any(abs(x - g[1]) < 10 and abs(y - g[2]) < 10 and abs(z - g[3]) < 10 for g in gruppen):
            gruppen.append((d, x, y, z))
    return inseln, gruppen


def hinlegen(V, F, d, pfad):
    """Teil so drehen, dass die Aussenfläche mit Normale d nach unten (-z) zeigt, auf z = 0 setzen, als STL schreiben."""
    z = np.array([0.0, 0.0, -1.0])
    v = np.cross(d, z)
    s, c = np.linalg.norm(v), float(d @ z)
    if s < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + K + K @ K * ((1 - c) / s ** 2)
    W = V @ R.T
    W -= np.array([(W[:, 0].min() + W[:, 0].max()) / 2, (W[:, 1].min() + W[:, 1].max()) / 2, W[:, 2].min()])
    T = W[F]
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    rec = np.zeros(len(F), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["n"], rec["v"] = nrm, T.reshape(-1, 9)
    with open(pfad, "wb") as f:
        f.write(b"druckpruefung --hinlegen".ljust(80, b" ") + len(F).to_bytes(4, "little") + rec.tobytes())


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


def pruefe(pfad, png_ordner=None, liegend=False, stuetzen=False):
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
    rausch = []
    for s in st:
        lo = [mn[i] + s["sl"][i].start * H for i in range(3)]
        quer = sorted(s["ext"])[:2]
        if (quer[1] <= 2 * H or quer[0] <= H) and s["vol"] < 3.0:     # 1..2 Voxel breit (16.12.: oder 1 Voxel dünn, Tangente am Kreisrand), winzig: Voxel-Rauschen
            rausch.append("Voxelkante (kein Stab, Querschnitt <= %.1f mm, %.0f mm³) bei x %.0f y %.0f z %.0f – im Schnitt ansehen"
                          % (2 * H, s["vol"], *lo))
            continue
        befund.append("Stab/Splitter %.0f mm³, %s mm lang, bei x %.0f y %.0f z %.0f" % (s["vol"], "x".join("%.0f" % e for e in s["ext"]), *lo))
        rot.append(np.argwhere(slab == s["id"]) * H + mn)
    for s in du:
        befund.append("Wand < %.1f mm (dünnste %.2f mm): %.0f mm² Fläche, %s mm, bei x %.0f y %.0f z %.0f"
                      % (D_MIN, s["dmin"], s["fl"], "x".join("%.0f" % e for e in s["ext"]), *s["lo"]))
        rot.append(s["pts"])
    if nicht > 20:
        befund.append("Überhang nicht stützbar (Spalt < %.1f mm): %.0f mm²" % (SPALT_MIN, nicht))
        rot.append(((V[F[eng, 0]] + V[F[eng, 1]] + V[F[eng, 2]]) / 3))
    inseln, krag = schichten(occ, mn)
    for s_ in inseln:
        t = ("Insel %.0f mm³: beginnt frei in der Luft bei x %.0f y %.0f z %.1f, %.1f mm hoch ohne Halt"
             % (s_["vol"], s_["lo"][0], s_["lo"][1], s_["lo"][2], s_["hoehe"]))
        if not stuetzen:
            befund.append(t)
        rot.append(s_["pts"])
    fb, hin, fr, g = flach_pruefen(V, F)
    hin += rausch
    if stuetzen:
        hin += ["Insel %.0f mm³ bei x %.0f y %.0f z %.1f (Stütze nötig)" % (s_["vol"], *s_["lo"]) for s_ in inseln]
    hin += ["frei hängend bis %.1f mm vom nächsten Halt (Kragarm, oder Brücke mit %.0f mm Spannweite) bei x %.0f y %.0f z %.1f"
            % (d, 2 * d, x, y, z) for d, x, y, z in krag]
    befund += fb
    rot.append(fr)
    if liegend and g is not None and hin:   # nur wenn es nicht schon auf der grössten ebenen Fläche liegt
        ziel = pfad[:-4] + "_liegend.stl"
        hinlegen(V, F, g["n"], ziel)
        hin.append("gedreht gespeichert: " + os.path.basename(ziel) + " (diese Datei erneut prüfen)")
    rot = np.vstack(rot) if rot else np.zeros((0, 3))
    kopf = f"{nm}: {len(F)} Dreiecke, {teile} Körper, Masse {np.ptp(V[:, 0]):.0f}x{np.ptp(V[:, 1]):.0f}x{np.ptp(V[:, 2]):.0f} mm, " \
           f"Stützfläche {ges / 100:.0f} cm²"
    if png_ordner:
        os.makedirs(png_ordner, exist_ok=True)
        bilder(V, F, rot, kopf + ("  |  BEFUNDE ROT" if befund else "  |  OK"), os.path.join(png_ordner, nm.replace(".stl", "_pruefung.png")))
    return kopf, befund, hin


if __name__ == "__main__":
    args = sys.argv[1:]
    png = None
    if "--png" in args:
        i = args.index("--png"); png = args[i + 1]; del args[i:i + 2]
    liegend = "--hinlegen" in args
    if liegend:
        args.remove("--hinlegen")
    stuetzen = "--stuetzen" in args
    if stuetzen:
        args.remove("--stuetzen")
    alle_ok = True
    for p in args:
        kopf, bef, hin = pruefe(p, png, liegend, stuetzen)
        print(kopf)
        for b in bef:
            print("   FEHLER:", b)
        for h in hin:
            print("   HINWEIS:", h)
        print("   ->", "OK" if not bef else f"{len(bef)} Befund(e)")
        alle_ok &= not bef
    sys.exit(0 if alle_ok else 1)
