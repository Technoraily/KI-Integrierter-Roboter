"""Pruefungen der Schalen (nach schalen_arm.py im selben Namensraum). Jede Funktion einzeln aufrufbar (Fusion: < 2 min je Aufruf).

p_innen()            Schale gegen alles am eigenen Glied (soll leer sein)
p_riemen()           Schale mit 1,5 mm Luft gegen Riemen und Raeder am eigenen Glied (die Riemen im CAD haben keine Zaehne)
p_loecher()          Magnetplaetze: Tasche offen, Grund da, ringsum alle 5 Grad 3,5 mm Material im Geruest
p_abziehen()         Schale seitlich bis 90 mm abziehen: trifft sie etwas?
p_schwenk(gelenk)    Schalen gegen die Gegenseite, mit Luft (Schale in 6 Richtungen verschoben)
p_fern()             Handgabel-Schalen gegen Oberarm und Schulter bei weit gebeugtem Ellbogen
"""


def _paare(k, liste, ab=0.02):
    return schnitt_mit(k, liste, ab)


def _versch(k, d):
    t, m = tbm.copy(k), adsk.core.Matrix3D.create()
    m.translation = V(*(q * MM for q in d))
    tbm.transform(t, m)
    return t


def _eigen(n):
    g = HALTER[n][0]
    l = [(b.name, b) for b in GLIED[g]] + [(m, k) for m, k in TEIL_S.items() if m != n and HALTER[m][0] == g]
    return l + ([(b.name, b) for b in KABEL_S] if g == "J2" else [])


def p_innen():
    return {n: v for n, k in TEIL_S.items() for v in (_paare(k, _eigen(n)),) if v}


def p_riemen(luft=1.5):
    out = {}
    for n, k in TEIL_S.items():
        l = [(a, b) for a, b in _eigen(n) if any(q in a for q in ("Riemen_", "Rad_", "Doppelrad", "Scheibe_3M", "Bordscheibe", "Ritzel", "Body18"))]
        for d in [(0, 0, 0)] + [tuple(v * luft if i == j else 0 for j in range(3)) for i in range(3) for v in (1, -1)]:
            v = _paare(_versch(k, d), l)
            if v:
                out.setdefault(n, {}).update(v)
    return out


def p_loecher():
    out = {}
    r72 = [(_c(5 * i), _s(5 * i)) for i in range(72)]
    for n, h, s, yf, x, z in ZAPFEN_S:
        hk, sk = koerper(HALTER[n][0], h), TEIL_S[n]
        out["%s %s %.0f/%.0f" % (n[7:], h, x, z)] = (
            not in_k(hk, x, s * (yf - 3.5), z) and in_k(hk, x, s * (yf - 4.6), z),
            sum(not in_k(hk, x + 6.55 * a, s * (yf - t), z + 6.55 * b) for t in (0.4, 2.0, 3.8) for a, b in r72),
            not in_k(sk, x, s * (yf + 1.5), z) and in_k(sk, x, s * (yf + 3.0), z),
            sum(not in_k(sk, x + 4.0 * a, s * (yf + 1.5), z + 4.0 * b) for a, b in r72))
    return {"zahl": len(out), "schlecht": {k: v for k, v in out.items() if v != (True, 0, True, 0)}}


def p_abziehen(wege=(1, 2, 3, 4, 6, 8, 11, 15, 20, 26, 33, 41, 50, 60, 75, 90)):
    out = {}
    for n, k in TEIL_S.items():
        for w in wege:
            v = _paare(_versch(k, (0, HALTER[n][2] * w, 0)), _eigen(n), 0.5)
            if v:
                out["%s %d" % (n, w)] = v
    return out


SCHWENK_PLAN = {"J2": ((-52, -30, 0, 45, 92), ["fest", "J1"], ["J2"], 1.5), "J3": ((-108, -106, -100, -60, 0, 60, 120, 136, 138), ["J2"], ["J3"], 1.0),
                "J4": (tuple(range(0, 360, 15)), ["J3"], ["J4"], 0.8), "J5": ((-87, -60, -30, 0, 30, 60, 90, 112), ["J4"], ["J5", "J6"], 1.0)}


def p_schwenk(gelenk, luft=None, winkel=None):
    ws, innen, aussen, l0 = SCHWENK_PLAN[gelenk]
    luft, out = l0 if luft is None else luft, {}
    ri = [(0, 0, 0)] + ([(luft, 0, 0), (-luft, 0, 0), (0, luft, 0), (0, -luft, 0), (0, 0, luft), (0, 0, -luft)] if luft else [])
    for w in winkel or ws:
        M = matrizen({gelenk: w})

        def lage(gl, sch):
            r_ = []
            for g in gl:
                for nm, b in ([(n, k) for n, k in TEIL_S.items() if HALTER[n][0] == g] if sch else [(b.name, b) for b in GLIED[g]]):
                    t = tbm.copy(b)
                    tbm.transform(t, M[g])
                    r_.append((nm, t))
            return r_
        for a, b in ((innen, lage(aussen, False) + lage(aussen, True)), (aussen, lage(innen, False))):
            for n, k in lage(a, True):
                for d in ri:
                    for nm, v in _paare(_versch(k, d), b).items():
                        out.setdefault("%s: %s x %s" % (gelenk, n, nm), {}).setdefault(w, v)
    return out


def p_fern(j3=(120, 128, 136), j4=tuple(range(0, 360, 20)), luft=1.0):
    """Oberarm (J2 0) steht, Unterarm gebeugt, J4 dreht: Handgabel-Schalen gegen Oberarm samt Schalen und J2-Achse."""
    out = {}
    b = [(x.name, x) for x in GLIED["J2"]] + [(n, k) for n, k in TEIL_S.items() if HALTER[n][0] == "J2"]
    for w in j3:
        for v in j4:
            M = matrizen({"J3": w, "J4": v})
            for n in ("Schale_Handgabel_R", "Schale_Handgabel_L"):
                t = tbm.copy(TEIL_S[n])
                tbm.transform(t, M["J4"])
                for d in ((0, 0, 0), (luft, 0, 0), (-luft, 0, 0), (0, 0, luft), (0, 0, -luft)):
                    for nm, q in _paare(_versch(t, d), b).items():
                        out.setdefault("%s x %s" % (n, nm), {}).setdefault("%d/%d" % (w, v), q[0])
    return out
