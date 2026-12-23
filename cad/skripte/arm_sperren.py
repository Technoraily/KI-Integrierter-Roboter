"""Sperrkarten J2 x J3 und J5 x J6 fuer die App (app/robots/kira6_sperren.json), 23.12.2026.

Im gemeinsamen Namensraum NACH arm_ansicht.py und schalen_arm.py. Rechnet mit den echten Koerpern und Schalen:
  J2 x J3: Unterarm (Glieder J3, J4; J4 in 4 Stellungen) gegen Fuss und Saeule (fest, J1).
           Sockelgehaeuse, Grundplatte und Motorkasten drehen nicht mit: karte_j1() rechnet die obere Grenze je J1.
  J5 x J6: Flansch (Glied J6, auf Wunsch mit Kamera) gegen den Unterarm (J3, J4).
Beruehrungen, die schon in Nullstellung bestehen, zaehlen nicht.
Aufruf: karte_j23(); karte_j1([...]); karte_j56([...]); schreiben().
"""
import json

_ZIEL_SP = r"C:\Claude\KI-Integrierter Roboter\app\robots\kira6_sperren.json"
SP = globals().get("SP", {"j23": [], "j56": []})
SP.setdefault("j1", {})


def _teile(glieder, kamera=False, nur_schalen=False):
    schalen_eintragen()                                            # sonst rechnet die Karte ohne Schalen
    l = []
    for g in glieder:
        l += [(g, b.name, tbm.copy(b)) for b in GLIED[g] if not nur_schalen and (kamera or "Kamera" not in b.name)]
        l += [(g, n, tbm.copy(k)) for n, k in SCHALEN.get(g, {}).items()]
    return l


def _bb(k):
    b = k.boundingBox
    return (b.minPoint.x, b.minPoint.y, b.minPoint.z, b.maxPoint.x, b.maxPoint.y, b.maxPoint.z)


def _trifft(a, b):
    """Ueberschneidung > 1 mm3."""
    if not all(a[2][i] <= b[2][i + 3] and b[2][i] <= a[2][i + 3] for i in range(3)):
        return False
    t = tbm.copy(a[1])
    try:
        tbm.booleanOperation(t, b[1], adsk.fusion.BooleanTypes.IntersectionBooleanType)
    except RuntimeError:
        return False
    return t.lumps.count > 0 and t.volume * 1000.0 > 1.0


def _gelegt(teile, winkel):
    M, out = matrizen(winkel), []
    for g, n, k in teile:
        t = tbm.copy(k)
        tbm.transform(t, M[g])
        out.append(((g, n), t, _bb(t)))
    return out


def _pruefer(bewegt, fest, nullwinkel):
    """Gibt stoesst(winkel) zurueck; Paare, die sich in Nullstellung beruehren, werden ausgelassen."""
    stat = [((g, n), k, _bb(k)) for g, n, k in _gelegt_roh(fest)]
    aus = {(a[0], b[0]) for a in _gelegt(bewegt, nullwinkel) for b in stat if _trifft(a, b)}

    def stoesst(winkel, feste=None):
        s = stat if feste is None else feste
        for a in _gelegt(bewegt, winkel):
            for b in s:
                if (a[0], b[0]) not in aus and _trifft(a, b):
                    return "%s x %s" % (a[0][1], b[0][1])
        return None
    return stoesst


def _gelegt_roh(teile):
    return [(g, n, k) for g, n, k in teile]


def _grenze(stoesst, winkel_fn, start, ende, schritt=6.0):
    """Letzter freie Winkel von start Richtung ende (auf 1 Grad)."""
    v = 1.0 if ende > start else -1.0
    frei, w = start, start
    while (ende - w) * v > 0:
        w = w + v * schritt
        if (w - ende) * v > 0:
            w = ende
        if stoesst(winkel_fn(w)):
            while abs(w - frei) > 1.0:
                m = (w + frei) / 2.0
                if stoesst(winkel_fn(m)):
                    w = m
                else:
                    frei = m
            return round(frei, 1)
        frei = w
    return float(ende)


def karte_j23(j2_werte=None, j4_werte=(0, 90, 180, 270)):
    st = _pruefer(_teile(["J3", "J4"]), _teile(["fest", "J1"]), {})

    def alle(w):
        return next((r for j4 in j4_werte for r in (st(dict(w, J4=j4)),) if r), None)
    for j2 in (j2_werte if j2_werte is not None else range(-50, 91, 5)):
        fn = lambda j3: {"J2": j2, "J3": j3}
        if alle(fn(0.0)):
            SP["j23"].append([j2, None, None, alle(fn(0.0))])
            continue
        hi = _grenze(alle, fn, 0.0, 135.0)
        lo = _grenze(alle, fn, 0.0, -105.0)
        SP["j23"].append([j2, lo, hi, (alle({"J2": j2, "J3": hi + 2}) if hi < 135 else None, alle({"J2": j2, "J3": lo - 2}) if lo > -105 else None)])
    return SP["j23"]


def karte_j1(j2_werte, j1_schritt=5, j3_von=60.0, j3_schritt=2.5, j4_werte=(0, 90, 180, 270), nur_schalen=False):
    """Hoechstes freies J3 je J2 und J1. Sockelgehaeuse, Grundplatte und Motorkasten drehen nicht mit, hinten beim
    Motorkasten ist es viel enger als vorn. Statt den Arm um J1 zu drehen, werden die festen Teile um -J1 gedreht
    (gleiches Ergebnis, viel schneller). Unter j3_von ist alles frei (schlechtester Wert ueber J1: 68,5 bei J2 90).
    nur_schalen=True rechnet nur die Schalen nach und behaelt sonst den kleineren vorhandenen Wert."""
    j1_werte = list(range(-170, 171, j1_schritt))
    bewegt, feste = _teile(["J3", "J4"], nur_schalen=nur_schalen), {}
    for j1 in j1_werte:
        m, l = _dreh(-j1, (0, 0, 1), 0.0), []
        for g, n, k in _teile(["fest"]):
            t = tbm.copy(k)
            tbm.transform(t, m)
            l.append(((g, n), t, _bb(t)))
        feste[j1] = l
    for j2 in j2_werte:
        hi, offen, j3 = {}, set(j1_werte), j3_von
        while offen and j3 <= 135.0:
            for j4 in j4_werte:
                teile = _gelegt(bewegt, {"J2": j2, "J3": j3, "J4": j4})
                for j1 in sorted(offen):
                    if any(_trifft(a, b) for a in teile for b in feste[j1]):
                        hi[j1] = j3 - j3_schritt
                        offen.discard(j1)
            j3 += j3_schritt
        neu = [hi.get(j1, 135.0) for j1 in j1_werte]
        SP["j1"][j2] = [min(a, b) for a, b in zip(neu, SP["j1"][j2])] if nur_schalen else neu
    return {j2: SP["j1"][j2] for j2 in j2_werte}


def karte_j56(j5_werte, schritt=5, kamera=False, j4_werte=(0,), merken=True, nur_schalen=False):
    """Je J5 die gesperrten J6-Bereiche [von, bis] (inklusive Rasterwerte)."""
    bewegt, fest, out = _teile(["J6"], kamera), _teile(["J3", "J4"], nur_schalen=nur_schalen), []
    null = {(a[0], b[0]) for a in _gelegt(bewegt, {}) for b in _gelegt(fest, {}) if _trifft(a, b)}
    for j5 in j5_werte:
        treffer = {}
        for j4 in j4_werte:
            stat = _gelegt(fest, {"J4": j4})
            for j6 in range(-175, 176, schritt):
                for a in _gelegt(bewegt, {"J4": j4, "J5": j5, "J6": j6}):
                    for b in stat:
                        if j6 not in treffer and (a[0], b[0]) not in null and _trifft(a, b):
                            treffer[j6] = "%s x %s" % (a[0][1], b[0][1])
        gesperrt = []
        for j6 in sorted(treffer):
            if gesperrt and gesperrt[-1][1] == j6 - schritt:
                gesperrt[-1][1] = j6
            else:
                gesperrt.append([j6, j6])
        out.append([j5, gesperrt, sorted(set(treffer.values()))])
    if merken:
        SP["j56"] += out
    return out


def schreiben():
    """Karte fuer die App: hoechstes freies J3 je J2 (Zeile) und J1 (Spalte). J5 x J6 ist frei und braucht keine Karte."""
    j2 = sorted(SP["j1"])
    n = len(SP["j1"][j2[0]])
    assert all(len(SP["j1"][w]) == n for w in j2) and all(v == 135.0 for v in SP["j1"][j2[0]]), "kleinstes J2 muss ganz frei sein"
    schritt = 340 // (n - 1)
    zeilen = ",\n  ".join(json.dumps(SP["j1"][w]) for w in j2)
    with open(_ZIEL_SP, "w", encoding="utf-8", newline="\n") as f:
        f.write('{\n "quelle": "cad/skripte/arm_sperren.py (Fusion, echte Koerper mit Schalen, ohne Reserve)",\n "j1": %s,\n "j2": %s,\n "j3_max": [\n  %s\n ]\n}\n'
                % (json.dumps(list(range(-170, 171, schritt))), json.dumps(j2), zeilen))
    return len(j2), n
