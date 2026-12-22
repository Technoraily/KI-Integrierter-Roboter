"""Bohr- und Zuschnittplan der Schiene J0 (PDF und PNG in docs/zeichnungen). Masse wie schiene_j0.py."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

ZIEL = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "zeichnungen")
fig, (a, b) = plt.subplots(2, 1, figsize=(16.5, 11.7), height_ratios=[1.0, 1.15])

# ---------------------------------------------------------------- Brett (y nach rechts, x nach oben)
a.set_title("Brett von oben: Zuschnitt 1520 × 325 × 18 mm, dazu Ansatz 180 × 115 × 18 mm", fontsize=13, loc="left")
a.add_patch(Rectangle((-690, -215), 1520, 325, fc="#f3e6d0", ec="k", lw=1.5))
a.add_patch(Rectangle((650, 110.3), 180, 114.7, fc="#f3e6d0", ec="k", lw=1.5))
for s in (-1, 1):
    a.add_patch(Rectangle((-600, s * 80 - 6), 1200, 12, fc="#9aa3ad", ec="k", lw=.6))
TEILE = [("Motorbock", -684, -46, 76, 63), ("Umlenkbock", 608, -46, 59.5, 68.8), ("Rücken L", 786, -210, 40, 154.8), ("Rücken R", 786, -54.8, 40, 154.8),
         ("Waage", 678.4, 119.4, 113.2, 97.2), ("Kette breit × 3", 30, -213, 560, 114.4), ("Kette schmal × 3", -530, -134, 560, 35.4),
         ("Halter fest", -25, -186, 50, 34), ("Schalter", -595, -57.5, 22.5, 27.5), ("Schalter", 572.5, 30, 22.5, 27.5)]
for n, y, x, l, w in TEILE:
    a.add_patch(Rectangle((y, x), l, w, fc="#d7dde4", ec="#38424d", lw=.8, alpha=.85))
    a.text(y + l / 2, x + w / 2, n, ha="center", va="center", fontsize=7, rotation=90 if l < 80 else 0)
a.plot([-720, 860], [0, 0], "r-.", lw=.8)
a.text(-725, 0, "Mitte\nRiemen", color="r", ha="right", va="center", fontsize=9)
a.plot([0, 0], [-235, 130], "r-.", lw=.8)
a.text(0, 138, "Mitte Fahrweg", color="r", ha="center", fontsize=9)


def mass(ax, p, q_, t, dx=0, dy=0, fs=9):
    ax.annotate("", p, q_, arrowprops=dict(arrowstyle="<->", lw=.8, color="#1f4e79"))
    ax.text((p[0] + q_[0]) / 2 + dx, (p[1] + q_[1]) / 2 + dy, t, color="#1f4e79", fontsize=fs, ha="center", va="center", bbox=dict(fc="w", ec="none", pad=.6))


mass(a, (-690, -245), (830, -245), "1520")
mass(a, (-690, 150), (0, 150), "690")
mass(a, (-600, 60), (-600, 0), "80 bis Mitte Führung", 75)
mass(a, (-690, -165), (-600, -165), "90")
mass(a, (-400, 110), (-400, 0), "110")
mass(a, (-400, -215), (-400, 0), "215")
mass(a, (860, -215), (860, 110), "325")
mass(a, (650, 240), (830, 240), "180")
a.set_xlim(-790, 890); a.set_ylim(-262, 262); a.set_aspect("equal"); a.axis("off")

# ---------------------------------------------------------------- Schlittenplatte
b.set_title("Schlittenplatte von oben: Holz 295 × 190 × 18 mm. 10 Löcher Ø 4,5 durch, von oben Ø 9 × 5,5 tief senken", fontsize=13, loc="left")
b.add_patch(Rectangle((-95, -195), 190, 295, fc="#f3e6d0", ec="k", lw=1.5))
P = [(s * 80, y) for s in (-1, 1) for y in (-65, 0, 65)] + [(-27, s * y) for s in (-1, 1) for y in (52.5, 87.5)]
for x, y in P:
    b.add_patch(Circle((y, x), 4.5, fc="w", ec="k", lw=1)); b.add_patch(Circle((y, x), 2.25, fc="#666", ec="k", lw=.6))
b.plot([-112, 112], [0, 0], "r-.", lw=.8); b.plot([0, 0], [-207, 112], "r-.", lw=.8)
b.text(-116, 0, "Mitte Riemen = Mitte J1", color="r", ha="right", va="center", fontsize=9)
b.text(0, 118, "Mitte (Basis J1 hier ausrichten, vorn = oben)", color="r", ha="center", fontsize=9)
for y, t in ((-65, "65"), (65, "65")):
    mass(b, (0, 92), (y, 92), t)
mass(b, (0, -112), (52.5, -112), "52,5", 0, 0); mass(b, (0, -126), (87.5, -126), "87,5")
mass(b, (0, -112), (-52.5, -112), "52,5", 0, 0); mass(b, (0, -126), (-87.5, -126), "87,5")
mass(b, (120, 0), (120, 80), "80", 9); mass(b, (120, 0), (120, -27), "27", 9); mass(b, (138, 0), (138, -80), "80", 9)
mass(b, (156, 0), (156, 100), "100", 10); mass(b, (156, 0), (156, -195), "195", 10)
mass(b, (-95, -210), (95, -210), "190")
b.text(-345, 60, "Reihenfolge\n1. Hintere Führung genau 80 mm neben der Mittellinie\n    anschrauben (jedes zweite Loch, Holzschraube 3 × 16, Kopf höchstens Ø 6).\n2. Vordere Führung mit der gedruckten Schienenlehre setzen:\n    Lehre am Ende über beide Führungen stecken, schrauben,\n    100 mm weiter schieben.\n3. Übrige Teile auflegen, Löcher durch die Teile vorstechen,\n    3 mm vorbohren (12 mm tief), Holzschrauben 4 × 20 Senkkopf.\n4. Schlittenplatte: Basis J1 auflegen und ihre 8 Löcher übertragen.\n\nAlle Masse in mm. Vor dem Bohren an den gedruckten Teilen prüfen.", fontsize=9, va="center")
b.set_xlim(-350, 185); b.set_ylim(-222, 130); b.set_aspect("equal"); b.axis("off")
fig.tight_layout()
for e in ("pdf", "png"):
    fig.savefig(os.path.join(ZIEL, "Bohrplan_Schiene_J0." + e), dpi=110)
