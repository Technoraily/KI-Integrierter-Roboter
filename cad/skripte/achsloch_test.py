"""Testteil Achsloch: welches gedruckte Loch passt auf die 8-mm-Achse? Ohne Fusion (23.12.2026).

Anlass: Innenrohr J2 mit Loch 8,2 ging nicht auf die Achse. Streifen 88 x 37 x 10, Löcher senkrecht gedruckt wie in den
echten Teilen, Fase 0,5 an der Bettseite (gegen den Elefantenfuss):
  vorn    runde Löcher 8,1 .. 8,6
  hinten  D-Löcher 8,1 .. 8,6 für die D-Welle (Abflachung 0,5), Fläche bei 3,5 + (D - 8) / 2 ab Mitte
Die Zahl zwischen den Reihen gilt für beide Löcher. Schreibt STL und Bambu-Projekt (Platte 1 PLA, Platte 2 PETG).

    python cad/skripte/achsloch_test.py
"""
import math, os, struct, sys

HIER = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HIER, "..", ".."))
sys.path.insert(0, HIER)

ZIEL = "cad/export/stl/Toleranztest/"
MASSE = [8.1, 8.2, 8.3, 8.4, 8.5, 8.6]
FASE, H, H_ZAHL = 0.5, 10, 10.6
BL = 14                                   # Feld je Loch 14 x 14 mm (mindestens 5,4 mm zwischen den Löchern)
X0, Y_RUND, Y_ZAHL, Y_D = 2, 1, 16, 22    # linker Rand; Beginn Reihe rund, Zahlen, Reihe D
B, T = 2 * X0 + BL * len(MASSE), Y_D + BL + 1
ZIFFER = {"1": "010 010 010 010 010", "2": "111 001 111 100 111", "3": "111 001 111 001 111", "4": "101 101 111 001 001",
          "5": "111 100 111 001 111", "6": "111 100 111 101 111", "8": "111 101 111 101 111"}

dreiecke = []


def viereck(a, b, c, d):
    dreiecke.extend([(a, b, c), (a, c, d)])


def radius(w, r, flach):
    """Abstand Mitte - Lochwand in Richtung w; flach = Abstand der D-Fläche (oben, +y) oder None."""
    s = math.sin(w)
    return min(r, flach / s) if flach and s > 1e-9 else r


def ring(cx, cy, innen, z, oben):
    """Fläche zwischen Lochrand und Feldrand; der Feldrand hat alle Rasterpunkte (keine offenen Kanten zum Nachbarfeld)."""
    h = BL // 2
    aussen = ([(h, i) for i in range(-h, h)] + [(-i, h) for i in range(-h, h)] + [(-h, -i) for i in range(-h, h)]
              + [(i, -h) for i in range(-h, h)])
    wink = lambda p: math.atan2(p[1], p[0]) % (2 * math.pi)
    A = sorted((wink(p), (cx + p[0], cy + p[1], z)) for p in aussen)
    I = sorted((wink(p), (cx + p[0], cy + p[1], z)) for p in innen)
    i = j = 0
    while i < len(I) or j < len(A):
        wi = I[i + 1][0] if i + 1 < len(I) else 2 * math.pi + I[0][0]
        wa = A[j + 1][0] if j + 1 < len(A) else 2 * math.pi + A[0][0]
        pi, pa = I[i % len(I)][1], A[j % len(A)][1]
        if j >= len(A) or (i < len(I) and wi <= wa):
            t, i = (pi, pa, I[(i + 1) % len(I)][1]), i + 1
        else:
            t, j = (pi, pa, A[(j + 1) % len(A)][1]), j + 1
        dreiecke.append(t if oben else (t[0], t[2], t[1]))


def loch(cx, cy, d, flach):
    winkel = {2 * math.pi * k / 128 for k in range(128)}
    if flach:                              # Ecken der D-Form genau treffen
        for f, r in ((flach, d / 2), (flach + FASE, d / 2 + FASE)):
            winkel |= {math.asin(f / r), math.pi - math.asin(f / r)}
    winkel = sorted(winkel)
    kante = lambda a: [(radius(w, d / 2 + a, flach and flach + a) * math.cos(w),
                        radius(w, d / 2 + a, flach and flach + a) * math.sin(w)) for w in winkel]
    weit, eng = kante(FASE), kante(0.0)
    ring(cx, cy, weit, 0, False)
    ring(cx, cy, eng, H, True)
    for (k0, z0), (k1, z1) in (((weit, 0), (eng, FASE)), ((eng, FASE), (eng, H))):
        for i in range(len(winkel)):
            m = (i + 1) % len(winkel)
            p = lambda k, n, z: (cx + k[n][0], cy + k[n][1], z)
            viereck(p(k0, m, z0), p(k0, i, z0), p(k1, i, z1), p(k1, m, z1))


belegt, hoch = set(), set()
for n, d in enumerate(MASSE):
    x = X0 + n * BL
    for y, flach in ((Y_RUND, None), (Y_D, 3.5 + (d - 8) / 2)):
        loch(x + BL / 2, y + BL / 2, d, flach)
        belegt |= {(x + i, y + j) for i in range(BL) for j in range(BL)}
    ganz, rest = ("%.1f" % d).split(".")
    for ziffer, dx in ((ganz, 2), (rest, 8)):
        for zeile, muster in enumerate(ZIFFER[ziffer].split()):
            hoch |= {(x + dx + s, Y_ZAHL + 4 - zeile) for s in range(3) if muster[s] == "1"}
    hoch.add((x + 6, Y_ZAHL))              # Komma

for i in range(B):
    for j in range(T):
        if (i, j) in belegt:
            continue
        z = H_ZAHL if (i, j) in hoch else H
        viereck((i, j, z), (i + 1, j, z), (i + 1, j + 1, z), (i, j + 1, z))
        viereck((i, j, 0), (i, j + 1, 0), (i + 1, j + 1, 0), (i + 1, j, 0))
for i, j in hoch:                          # Seiten der Zahlen
    for (di, dj), a, b in (((0, -1), (i, j), (i + 1, j)), ((1, 0), (i + 1, j), (i + 1, j + 1)),
                           ((0, 1), (i + 1, j + 1), (i, j + 1)), ((-1, 0), (i, j + 1), (i, j))):
        if (i + di, j + dj) not in hoch:
            viereck((*a, H), (*b, H), (*b, H_ZAHL), (*a, H_ZAHL))
rand = ([((i, 0), (i + 1, 0)) for i in range(B)] + [((B, j), (B, j + 1)) for j in range(T)]
        + [((i + 1, T), (i, T)) for i in range(B)] + [((0, j + 1), (0, j)) for j in range(T)])
for a, b in rand:
    viereck((*a, 0), (*b, 0), (*b, H), (*a, H))

# Netz muss dicht sein: jede Kante genau zweimal, je einmal in jeder Richtung
kanten = {}
schl = lambda p: tuple(round(c, 5) for c in p)
for t in dreiecke:
    for e in range(3):
        k = (schl(t[e]), schl(t[(e + 1) % 3]))
        kanten[k] = kanten.get(k, 0) + 1
offen = [k for k, n in kanten.items() if n != 1 or kanten.get((k[1], k[0])) != 1]
assert not offen, ("Netz nicht dicht", len(offen), offen[:3])

with open(ZIEL + "Achsloch_Test.stl", "wb") as f:
    f.write(bytes(80) + struct.pack("<I", len(dreiecke)))
    for t in dreiecke:
        f.write(struct.pack("<12fH", 0, 0, 0, *t[0], *t[1], *t[2], 0))
print("Achsloch_Test.stl: %d x %d x %.1f mm, %d Dreiecke, Netz dicht" % (B, T, H_ZAHL, len(dreiecke)))

from rest_j2_j3_3mf import PETG, WEISS, baue
baue(ZIEL + "Achsloch_Test.3mf", [("1 Achsloch-Test PLA weiss", WEISS, [(ZIEL, "Achsloch_Test", 0, 128, 128)]),
                                  ("2 Achsloch-Test PETG weiss", PETG, [(ZIEL, "Achsloch_Test", 0, 128, 128)])])
