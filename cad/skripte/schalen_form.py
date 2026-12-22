"""Form der Schalen von Oberarm und Unterarm (Entwurf 4, 22.12.2026), Optik wie die Wangen der Schulter V6 (Vorgabe Nutzer).

Idee Nutzer: kleine ebene Flaeche auf der Aussenseite, damit die Schale darauf liegend ohne Stuetzen gedruckt werden kann.
Rundherum grosse Dreiecke bis zum Rand (mindestens 45 Grad zum Bett, wie die Fase an Schale_Fuss), die letzten 2 mm zum Geruest hin schwarz.
Auch die beiden Haelften des Unterarms liegen auf ihrer flachen Aussenflaeche (y 65 / -61,5).
Jede Schale ist die konvexe Huelle ihrer Eckpunkte. Nur Python ohne Zusatzpakete, laeuft in Fusion und ausserhalb.
Rahmen: x vorn, y rechts, z hoch bei gestrecktem Arm; J2 z 200, J3 z 400, J5 z 655 (mm).
"""
import math



def einziehen2(pts, d):
    """wie arm_gestaltung_v4.py: Ecken um d zum Schwerpunkt."""
    cx, cb = sum(a for a, _ in pts) / len(pts), sum(b for _, b in pts) / len(pts)
    out = []
    for a, b in pts:
        l = math.hypot(a - cx, b - cb) or 1.0
        k = max(l - d, 0.15 * l) / l
        out.append((cx + (a - cx) * k, cb + (b - cb) * k))
    return out


def _konvex2(p):
    """Konvexe Huelle in der Ebene, gegen den Uhrzeigersinn."""
    p = sorted(set(p))
    def halb(q):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(c)
        return h[:-1]
    return halb(p) + halb(p[::-1])


def versatz(um, d):
    """Vieleck kantenparallel nach innen, d je Kante (Sutherland-Hodgman)."""
    out = [(-500.0, -500.0), (900.0, -500.0), (900.0, 1500.0), (-500.0, 1500.0)]
    n = len(um)
    for i in range(n):
        (ax, az), (bx, bz) = um[i], um[(i + 1) % n]
        l = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / l, (bx - ax) / l
        f = lambda q: (q[0] - ax) * nx + (q[1] - az) * nz - d[i]
        neu = []
        for k in range(len(out)):
            a, b = out[k], out[(k + 1) % len(out)]
            fa, fb = f(a), f(b)
            if fa >= 0:
                neu.append(a)
            if fa * fb < 0:
                neu.append((a[0] + (b[0] - a[0]) * fa / (fa - fb), a[1] + (b[1] - a[1]) * fa / (fa - fb)))
        out = neu
    return out


def _winkel(p, r):
    """Kleinster Winkel der Facetten zum Druckbett (Deckflaeche unten)."""
    return min(math.degrees(math.acos(min(1.0, abs(e[0][1])))) for e in huelle(p) if abs(e[0][1]) < 0.995)


WINKEL = 45.0      # kleinster Winkel der Facetten zum Druckbett, darunter braucht es Stuetzen


def wange(um, y0, t, r, tief=0.05, hoch=0.22, schief=0.42, start=0, gerade=None, winkel=WINKEL):
    """Schale in der Sprache der Wangen J2, aber auf der Aussenseite druckbar: kleine ebene Deckflaeche, rundherum Dreiecke.
    Rand abwechselnd tief/hoch, Ecken der Deckflaeche abwechselnd nach aussen gezogen (schraege Linien).
    Die Deckflaeche ist so klein, dass jede Facette noch mindestens winkel zum Bett hat. gerade: Kante auf dieser Hoehe z
    bleibt senkrecht (wie die Unterkante der Wangen J2)."""
    um = _konvex2(um)
    n = len(um)
    kn = [(tief if (i + start) % 2 else hoch) * t for i in range(n)]

    def bau(d):
        p = [(a, y0, b) for a, b in um] + [(a, y0 + r * k, b) for (a, b), k in zip(um, kn)]
        dk = [0.0 if gerade is not None and um[i][1] == um[(i + 1) % n][1] == gerade else d for i in range(n)]
        for a, b in versatz(um, dk):
            m = min(range(n), key=lambda q: math.hypot(um[q][0] - a, um[q][1] - b))
            f = schief if (m + start) % 2 and b != gerade else 0.0
            p.append((a + (um[m][0] - a) * f, y0 + r * t, b + (um[m][1] - b) * f))
        return p
    lo, hi = 1.0, 1.0 * t
    for _ in range(14):
        d = (lo + hi) / 2
        lo, hi = (d, hi) if _winkel(bau(d), r) >= winkel else (lo, d)
    return bau(lo)


UM_OA_R = [(-38, 460), (20, 466), (66, 418), (47, 330), (43, 250), (-73, 275), (-64, 420)]
UM_OA_L = [(-38, 460), (20, 466), (62.5, 420), (28.5, 261), (14, 257), (-49, 280), (-60, 420)]
ZG, ZU = 579.5, 577.5                                                   # Trennfuge J4: Handgabel ab ZG, hintere Schale bis ZU
UM_HG_R = [(-60, ZG), (57, ZG), (61, 640), (30, 692), (-22, 692), (-40, 655)]
UM_HG_L = [(-60, ZG), (47, ZG), (47, 640), (24, 690), (-22, 692), (-40, 655)]


def _u(l):
    return [(x, y, 400.0 + u) for x, y, u in l]


def huelle(p):
    """Konvexe Huelle als Ebenen [(n, d, Eckpunkte)], n nach aussen, |n| = 1, koplanare Dreiecke zusammengefasst."""
    p = sorted(set(tuple(float(a) for a in q) for q in p))
    eb, m = [], len(p)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                a, b, c = p[i], p[j], p[k]
                u, v = [b[t] - a[t] for t in range(3)], [c[t] - a[t] for t in range(3)]
                n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                l = math.sqrt(sum(q * q for q in n))
                if l < 1e-6:
                    continue
                n = [q / l for q in n]
                s = [sum(n[t] * (q[t] - a[t]) for t in range(3)) for q in p]
                if max(s) > 0.02 and min(s) < -0.02:
                    continue
                if max(s) > 0.02:
                    n, s = [-q for q in n], [-q for q in s]
                d = sum(n[t] * a[t] for t in range(3))
                if not any(sum(abs(n[t] - e[0][t]) for t in range(3)) < 0.01 and abs(d - e[1]) < 0.1 for e in eb):
                    eb.append((tuple(n), d, [q for q, w in zip(p, s) if w > -0.02]))
    return eb


_v, _NR, _NL = ZU - 400.0, -7.5, -8.5                                    # Fuge 1 mm, damit die Magnete beide Haelften ganz anziehen
PUNKTE = {
    "Schale_Oberarm_R": wange(UM_OA_R, 45.7, 39.3, 1, hoch=0.40),
    "Schale_Oberarm_L": wange(UM_OA_L, -45.7, 30.0, -1, start=1),
    "Schale_Handgabel_R": wange(UM_HG_R, 36.4, 49.0, 1, tief=0.20, hoch=0.40, schief=0.70, gerade=ZG, winkel=50.0),
    "Schale_Handgabel_L": wange(UM_HG_L, -35.4, 25.0, -1, hoch=0.30, start=1, gerade=ZG),
    # Unterarm: zwei Haelften, Trennung bei y -8 (so streift Motor J3, y ab -5, die linke Haelfte nicht), flache Aussenflaeche y 65 / -61,5, Facetten mindestens 45 Grad
    "Schale_Unterarm_R": _u([(-39.5, _NR, 86), (-39.5, 30, 86), (-35, 45, 86), (1, 45, 86), (38, 8, 86), (38, _NR, 86),
                             (-50, 65, 105), (-2.64, 65, 105), (-57, 65, 128), (12, 65, 122), (-52, 65, _v), (8, 65, _v),
                             (-73.5, _NR, 126), (-73.5, 30, 126), (-73.5, _NR, 150), (-73.5, 36, 150), (-68, _NR, _v), (-68, 30, _v),
                             (50.5, _NR, 122), (50.5, 26.5, 122), (49.5, _NR, _v), (49.5, 23.5, _v)]),
    "Schale_Unterarm_L": _u([(-52.5, _NL, 86), (-52.5, -34, 86), (-49.5, -61.5, 86), (-10, -61.5, 86), (31, -21, 86), (31, _NL, 86),
                             (-58, -61.5, 119), (15, -61.5, 120), (-53, -61.5, _v), (11, -61.5, _v),
                             (-73.5, _NL, 117), (-73.5, -34, 117), (-73.5, _NL, 148), (-73.5, -38, 148), (-68, _NL, _v), (-68, -32, _v),
                             (50.5, _NL, 120), (50.5, -25.9, 120), (49.5, _NL, _v), (49.5, -22.9, _v)]),
}
