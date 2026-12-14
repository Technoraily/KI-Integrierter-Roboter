"""Wandprüfung und Splitter-Bereinigung der Säulen-Schalen (14.12.2026).

Anlass: Schale_Ruecken.stl hatte in Bambu Studio offene, nicht abschliessende Wände. Die Freischnitte (Plattenzone, Motor,
Riemen ...) schneiden die 2-mm-Hülle an flachen Winkeln an und lassen nadelspitze Keile und dünne Lippen stehen.

Verfahren (Aufruf aus saeule_j2_schalen.py, vor dem Ablegen):
1. Schale als Netz holen, in 0,25-mm-Voxel füllen.
2. Öffnung mit einer Kugel (Durchmesser D_MIN = 1,6 mm, kleiner als die 2-mm-Wand): was die Kugel nicht ausfüllt, ist
   dünner als D_MIN = Splitter.
3. Splitter in Gruppen zerlegen, je Gruppe schiefe Quader (Hauptachsen) legen, die nur Splitter enthalten, abziehen.
4. Danach nur den grössten Teil behalten, Prüfung wiederholen (Soll: nichts dünner als D_MIN, 1 Körper).
Die Funktion pruefe_duenn() ist auch allein als Wandprüfung vor dem STL-Export brauchbar.
"""
import numpy as np, math

D_MIN = 1.6          # mm: dünnere Wandteile gelten als Splitter
H_VOX = 0.25         # mm


def _netz(body):
    c = body.meshManager.createMeshCalculator()
    c.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
    m = c.calculate()
    X = np.array(m.nodeCoordinatesAsDouble).reshape(-1, 3) * 10.0      # cm -> mm
    T = np.array(m.nodeIndices).reshape(-1, 3)
    return X, T


def _voxel(X, T, h, rand):
    mn = X.min(0) - rand * h
    N = np.ceil((X.max(0) + rand * h - mn) / h).astype(int) + 1
    Y = X - mn
    cols = []; zs = []
    ex = 1e-5
    for t in T:
        a, b, c = Y[t]
        i0 = int(np.ceil(min(a[0], b[0], c[0]) / h - 0.5)); i1 = int(np.floor(max(a[0], b[0], c[0]) / h - 0.5))
        j0 = int(np.ceil(min(a[1], b[1], c[1]) / h - 0.5)); j1 = int(np.floor(max(a[1], b[1], c[1]) / h - 0.5))
        if i1 < i0 or j1 < j0:
            continue
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-12:
            continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        I = I.ravel(); J = J.ravel()
        px = (I + 0.5) * h + ex; py = (J + 0.5) * h + ex * 1.37
        u = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / d
        v = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / d
        m = (u >= 0) & (v >= 0) & (u + v <= 1)
        if not m.any():
            continue
        cols.append(I[m] * N[1] + J[m]); zs.append(a[2] + u[m] * (b[2] - a[2]) + v[m] * (c[2] - a[2]))
    cols = np.concatenate(cols); zs = np.concatenate(zs)
    o = np.lexsort((zs, cols)); cols = cols[o]; zs = zs[o]
    occ = np.zeros(tuple(N), bool)
    starts = np.flatnonzero(np.r_[True, cols[1:] != cols[:-1]]); ends = np.r_[starts[1:], len(cols)]
    for s, e in zip(starts, ends):
        c = cols[s]; zz = zs[s:e]
        for p in range(0, len(zz) - 1, 2):
            z0 = int(np.ceil(zz[p] / h - 0.5)); z1 = int(np.floor(zz[p + 1] / h - 0.5))
            if z1 >= z0:
                occ[c // N[1], c % N[1], z0:z1 + 1] = True
    return occ, mn


def pruefe_duenn(body, d_min=D_MIN, h=H_VOX):
    """Liefert (occ, mn, dünne Voxel-Indizes, Volumen Körper mm³, Volumen dünn mm³)."""
    X, T = _netz(body)
    R = d_min / 2.0 / h
    occ, mn = _voxel(X, T, h, int(math.ceil(R)) + 3)
    sy, sz = occ.shape[1] * occ.shape[2], occ.shape[2]
    rr = int(math.ceil(R))
    offs = [(i, j, k) for i in range(-rr, rr + 1) for j in range(-rr, rr + 1) for k in range(-rr, rr + 1) if i * i + j * j + k * k <= R * R]
    flat = occ.ravel(); idx = np.flatnonzero(flat)
    E = np.ones(len(idx), bool)
    for (i, j, k) in offs:
        E &= flat[idx + (i * sy + j * sz + k)]
    eidx = idx[E]
    D = np.zeros(flat.shape, bool)
    for (i, j, k) in offs:
        D[eidx + (i * sy + j * sz + k)] = True
    thin = idx[~D[idx]]
    return occ, mn, thin, len(idx) * h ** 3, len(thin) * h ** 3


def _gruppen(P, zelle=1.5):
    """Zusammenhängende Gruppen der dünnen Punkte (Zellenraster, 26er-Nachbarschaft)."""
    cell = np.floor(P / zelle).astype(int)
    u, inv = np.unique(cell, axis=0, return_inverse=True); inv = inv.ravel()
    par = list(range(len(u)))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    dct = {tuple(c): i for i, c in enumerate(u)}
    for i, c in enumerate(u):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    j = dct.get((c[0] + dx, c[1] + dy, c[2] + dz))
                    if j is not None:
                        par[f(i)] = f(j)
    lab = np.array([f(i) for i in inv])
    return [np.flatnonzero(lab == L) for L in np.unique(lab)]


def _kisten(P, OP, h, rand=0.3, tiefe=0):
    """Schiefe Quader (Hauptachsen) um die dünnen Punkte P; teilt, wenn ein Quader zu viel dickes Material enthielte."""
    if len(P) == 0:
        return []
    mu = P.mean(0)
    if len(P) >= 4:
        w, ev = np.linalg.eigh(np.cov((P - mu).T))
        E = ev[:, ::-1]
    else:
        E = np.eye(3)
    if np.linalg.det(E) < 0:
        E[:, 2] *= -1
    q = (P - mu) @ E
    lo = q.min(0) - h / 2 - rand; hi = q.max(0) + h / 2 + rand
    ctr = mu + E @ ((lo + hi) / 2); ext = hi - lo
    # dickes Material im Quader: besetzte Voxel in Quader / dünne Voxel in Quader
    qa = (OP - ctr) @ E
    inn = np.all(np.abs(qa) <= ext / 2, axis=1)
    dick = inn.sum() * h ** 3; duenn = len(P) * h ** 3
    if dick <= 1.6 * duenn + 2.0 or tiefe > 7 or max(ext) < 1.2:
        return [(ctr, E, ext)]
    ax = int(np.argmax(ext)); med = np.median(q[:, ax])
    a = q[:, ax] <= med
    if a.all() or (~a).all():
        return [(ctr, E, ext)]
    return _kisten(P[a], OP, h, rand, tiefe + 1) + _kisten(P[~a], OP, h, rand, tiefe + 1)


def trimmen(nm, d_min=D_MIN, h=H_VOX, min_vol=1.0):
    """Splitter der Schale SCHALEN[nm] wegschneiden. Gibt (dünn vorher, dünn nachher, Körper vorher/nachher, Teile) zurück."""
    occ, mn, thin, vk, vd = pruefe_duenn(SCHALEN[nm], d_min, h)
    flat_idx = np.flatnonzero(occ.ravel())
    sh = occ.shape
    OP = (np.stack(np.unravel_index(flat_idx, sh), 1) + 0.5) * h + mn
    TP = (np.stack(np.unravel_index(thin, sh), 1) + 0.5) * h + mn
    kisten = []
    if len(TP):
        for g in _gruppen(TP):
            if len(g) * h ** 3 < min_vol:
                continue
            kisten += _kisten(TP[g], OP, h)
    n_ok = 0
    for i in range(0, len(kisten), 12):                         # in Paketen vereinigen, dann abziehen
        paket = None
        for (ctr, E, ext) in kisten[i:i + 12]:
            bx = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
                P(float(ctr[0]), float(ctr[1]), float(ctr[2])), V(*[float(t) for t in E[:, 0]]), V(*[float(t) for t in E[:, 1]]),
                float(ext[0]) * MM, float(ext[1]) * MM, float(ext[2]) * MM))
            if paket is None:
                paket = bx
            else:
                try:
                    tbm.booleanOperation(paket, bx, UNION)
                except Exception:
                    ab(nm, bx)
        if paket is not None:
            ab(nm, paket); n_ok += 1
    vor = SCHALEN[nm]
    SCHALEN[nm] = groesster(vor)
    occ2, mn2, thin2, vk2, vd2 = pruefe_duenn(SCHALEN[nm], d_min, h)
    return dict(duenn_vorher=round(vd, 1), duenn_nachher=round(vd2, 1), vol_vorher=round(vk), vol_nachher=round(vk2),
                kisten=len(kisten), teile_vorher=vor.lumps.count)
