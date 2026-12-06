"""Erzeugt app/fixtures/kinematik.json aus der Python-Referenz (software/roboterarm).

Python rechnet in Metern und Radiant, die App in mm und Grad. Umgerechnet wird
nur hier (Planung 10.2). Aufruf aus dem Repo-Ordner:
    python app/tools/gen_fixtures.py
"""

import json
import math
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "software"))

from roboterarm import parameter as p  # noqa: E402
from roboterarm.kinematik import loesungen, rueckwaerts, vorwaerts  # noqa: E402

ANZAHL = 1000
SAMEN = 6122026
ZWEIGE = [(s, e, h) for s in (1, -1) for e in (1, -1) for h in (1, -1)]


def grad(q):
    return [math.degrees(w) for w in q]


def matrix_mm(t):
    m = [[float(t[i][j]) for j in range(4)] for i in range(4)]
    for i in range(3):
        m[i][3] *= 1000.0
    return m


def fall(q_rad, art):
    ziel = vorwaerts(q_rad)
    zweige = []
    for schulter, ellbogen, hand in ZWEIGE:
        try:
            qi = rueckwaerts(ziel, ellbogen, hand, schulter)
            zweige.append({"schulter": schulter, "ellbogen": ellbogen, "hand": hand, "q": grad(qi)})
        except ValueError:
            zweige.append({"schulter": schulter, "ellbogen": ellbogen, "hand": hand, "q": None})
    return {
        "art": art,
        "q": grad(q_rad),
        "lage": matrix_mm(ziel),
        "zweige": zweige,
        "anzahl_in_grenzen": len(loesungen(ziel)),
    }


def main():
    zufall = random.Random(SAMEN)
    faelle = []
    for _ in range(ANZAHL):
        q = [math.radians(zufall.uniform(lo, hi)) for lo, hi in p.GELENKBEREICH]
        faelle.append(fall(q, "zufall"))
    # Singuläre Fälle: Handgelenk gestreckt (q5 = 0), Ellbogen gestreckt (q3 = 0),
    # Handgelenkmitte auf der J1-Achse (Nullstellung)
    for q in ([0.3, 0.5, 0.7, 0.4, 0.0, -0.2], [0.2, 0.4, 0.0, 0.1, 0.6, 0.3], [0.0] * 6,
              [1.0, -0.6, 1.2, -1.0, 0.0, 1.5]):
        faelle.append(fall(q, "singulaer"))

    aus = {
        "quelle": "software/roboterarm/kinematik.py",
        "samen": SAMEN,
        "parameter": {
            "masse_mm": {
                "h_schulter": p.H_SCHULTER * 1000,
                "l_oberarm": p.L_OBERARM * 1000,
                "l_unterarm": p.L_UNTERARM * 1000,
                "l_hand": p.L_HAND * 1000,
            },
            "gelenkbereich_grad": [list(b) for b in p.GELENKBEREICH],
            "untersetzung": [a.untersetzung for a in p.ANTRIEBE],
        },
        "faelle": faelle,
        "ausser_reichweite": {
            "lage": [[1, 0, 0, 900.0], [0, 1, 0, 0.0], [0, 0, 1, 200.0], [0, 0, 0, 1]]
        },
    }
    ziel = REPO / "app" / "fixtures" / "kinematik.json"
    ziel.write_text(json.dumps(aus, separators=(",", ":")), encoding="utf-8")
    print(f"{len(faelle)} Fälle -> {ziel.relative_to(REPO)} ({ziel.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
