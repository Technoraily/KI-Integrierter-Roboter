"""3D-Modell der App (app/public/modelle/kira6.json + .bin) aus dem Fusion-Modell (23.12.2026).

Im gemeinsamen Namensraum NACH arm_ansicht.py und schalen_arm.py ausfuehren: nimmt die Koerper aus GLIED und die
Schalen aus SCHALEN in Nullstellung (alle Winkel 0), verschiebt jedes Glied in seinen Gelenkrahmen (Kette wie
software/roboterarm/kinematik.py) und fasst je Glied gleiche Farben zusammen. Masse in mm.
Ohne Werkzeugplatte und Schraubbolzen (gehoeren zum Werkzeug) und ohne Kamera (optional, ragt 73 mm seitlich ab). Danach in app/: node tools/gen_kollision.mjs
"""
import array
import json

_ZIEL = r"C:\Claude\KI-Integrierter Roboter\app\public\modelle\kira6"
_URSPRUNG = {"fest": 0.0, "J1": 0.0, "J2": 200.0, "J3": 400.0, "J4": 400.0, "J5": 655.0, "J6": 727.0}
_WEG = ("Werkzeugplatte", "Bolzen_M4", "Kamera", "Kabelweg_Platzhalter", "Kabelbuendel_Platzhalter", "Schluessel", "Pruef", "_Kontrolle")
_TOL = 0.04                                                        # Netzabweichung 0,4 mm (in cm)


def _rgb(a):
    p = a.appearanceProperties.itemByName("Color") or a.appearanceProperties.itemById("opaque_albedo")
    c = adsk.core.ColorProperty.cast(p).value
    return (c.red, c.green, c.blue)


def _netz(b):
    calc = b.meshManager.createMeshCalculator()
    calc.surfaceTolerance = _TOL
    m = calc.calculate()
    return m.nodeCoordinatesAsFloat, m.nodeIndices


def app_export():
    schalen_eintragen()
    assert sum(len(v) for v in SCHALEN.values()) >= len(SCH), "Schalen fehlen"
    teile, daten, ohne = [], bytearray(), []
    for g, name in enumerate(("fest", "J1", "J2", "J3", "J4", "J5", "J6")):
        nach_farbe = {}
        liste = [(b.name, b, FARBEN[b.entityToken]) for b in GLIED[name]]
        liste += [(n, k, farbe("Anthrazit" if n.startswith("Rand_") else "Weiss")) for n, k in SCHALEN.get(name, {}).items()]
        for n, b, f in liste:
            if any(s in n for s in _WEG):
                continue
            pos, idx = _netz(b)
            if not idx:
                ohne.append(n)
                continue
            p, i, namen = nach_farbe.setdefault(_rgb(f), (array.array("f"), array.array("I"), []))
            versatz = len(p) // 3
            p.extend(v * 10.0 - (_URSPRUNG[name] if j % 3 == 2 else 0.0) for j, v in enumerate(pos))
            i.extend(versatz + q for q in idx)
            namen.append(n)
        for rgb, (p, i, namen) in nach_farbe.items():
            t = {"glied": g, "farbe": list(rgb), "pos": [len(daten), len(p)], "koerper": namen}
            daten += p.tobytes()
            t["idx"] = [len(daten), len(i)]
            daten += i.tobytes()
            teile.append(t)
    meta = {"schema": 1, "quelle": "Fusion, cad/skripte/arm_app_export.py (23.12.2026)", "einheit": "mm",
            "hinweis": "Koordinaten je Glied im Gelenkrahmen nach dem Gelenk (0 = Welt/fest, 1..6 = nach J1..J6), Kette wie kinematik.py",
            "stellung_fusion_grad": [0, 0, 0, 0, 0, 0], "teile": teile}
    with open(_ZIEL + ".bin", "wb") as f:
        f.write(daten)
    with open(_ZIEL + ".json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return {"teile": len(teile), "MB": round(len(daten) / 1e6, 2), "ohne_netz": ohne,
            "dreiecke": sum(t["idx"][1] for t in teile) // 3}
