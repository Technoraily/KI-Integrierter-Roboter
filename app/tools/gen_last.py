"""Erzeugt app/robots/kira6_last.json und app/fixtures/last.json aus der Python-Referenz (software/roboterarm).

Massen und Antriebe aus parameter.py (Meter -> mm), Testfälle mit lastrechnung.gelenkmomente (1 kg Nutzlast).
Aufruf aus dem Repo-Ordner:
    python app/tools/gen_last.py
"""

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "software"))

from roboterarm import parameter as p  # noqa: E402
from roboterarm.lastrechnung import gelenkmomente  # noqa: E402

FAELLE = ([0, 0, 0, 0, 0, 0], [0, 90, 0, 0, 0, 0], [0, 45, 90, 0, -45, 0], [10, 30, 60, 20, 60, 30])


def _mm(v):
    return [round(x * 1000.0, 6) if x else 0 for x in v]


profil = {
    "antriebe": [{"name": a.name, "untersetzung": a.untersetzung, "motormoment_nm": a.motormoment,
                  "wirkungsgrad": a.wirkungsgrad} for a in p.ANTRIEBE],
    "massen": [{"name": m.name, "glied": m.glied, "ort_mm": _mm(m.ort), "kg": m.kg} for m in p.MASSEN],
    "ort_nutzlast_mm": [round(x * 1000.0, 6) for x in p.ORT_NUTZLAST],
}
(REPO / "app" / "robots" / "kira6_last.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")

faelle = [{"q": q, "m": [round(float(x), 6) for x in gelenkmomente([math.radians(w) for w in q], 1.0)]}
          for q in FAELLE]
(REPO / "app" / "fixtures" / "last.json").write_text(json.dumps(faelle), encoding="utf-8")
print("kira6_last.json und last.json neu erzeugt")
