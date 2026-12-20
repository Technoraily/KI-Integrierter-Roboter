"""Baut cad/export/stl/Pult/Pult.3mf (Bambu-Studio-Projekt, A1) aus den Pult-STL, mit Plattenaufteilung,
Einstellungen je Teil und Pause zum Filamentwechsel auf den Schriftplatten. Aufruf: python cad/skripte/pult_3mf.py
Vorlage für die Drucker-Einstellungen ist ein vorhandenes Bambu-Projekt."""
import io, json, math, re, sys, zipfile
sys.path.insert(0, "cad/skripte")
import druckpruefung as dp
import numpy as np

VORLAGE = "cad/export/stl/Oberarm_J3/Trommel_J2_mit_Uhrfedertest.3mf"
ORDNER = "cad/export/stl/Pult/"
FARBEN = ["#000000", "#8E9089", "#FFFFFF", "#C52C18", "#F2C200"]     # 1 schwarz, 2 grau, 3 weiss, 4 rot, 5 gelb
# (Plattenname, Pause für den Filamentwechsel, [(STL, Filament, Wände, Infill, x, y)])
PLATTEN = [
    ("0 Zuerst: Lochprobe", False, [("Lochprobe_Pult", 2, 3, 15, 128, 128)]),
    ("1 Lesetest Programm grau, Pause: weiss", True, [("Feld_Programm", 2, 3, 15, 128, 128)]),
    ("2 Felder grau, Pause: weiss", True, [("Feld_System", 2, 3, 15, 60, 128), ("Feld_Fahren", 2, 3, 15, 170, 128)]),
    ("3 NotHalt gelb, Pause: schwarz", True, [("Feld_NotHalt", 5, 3, 15, 128, 128)]),
    ("4 Deck und Rahmen schwarz", False, [("Deck_Pult", 1, 4, 25, 128, 100), ("Rahmen_OLED", 1, 3, 15, 128, 215)]),
    ("5 Boden schwarz", False, [("Boden_Pult", 1, 3, 15, 128, 128)]),
    ("6 Gehaeuse weiss", False, [("Gehaeuse_Pult", 3, 3, 15, 128, 128)]),
    ("7 Streifen rot", False, [("Streifen_Pult", 4, 3, 15, 128, 128)]),
]

z = zipfile.ZipFile(VORLAGE)
d = {n: z.read(n) for n in z.namelist()}
model = d["3D/3dmodel.model"].decode()
model = re.sub(r"<resources>.*</resources>", "<resources>\n </resources>", model, flags=re.S)
model = re.sub(r"<build([^>]*)>.*</build>", r"<build\1>\n </build>", model, flags=re.S)

spalten = math.ceil(math.sqrt(len(PLATTEN)))
objs, items, ocfg, platten, pausen, oid = "", "", "", "", "", 0
for nr, (pname, pause, teile) in enumerate(PLATTEN):
    ox, oy = (nr % spalten) * 307.2, -(nr // spalten) * 307.2
    inst, boxen = "", []
    for stl, fil, waende, infill, x, y in teile:
        oid += 1
        V, F = dp.lade_stl(ORDNER + stl + ".stl")
        V = V - [(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, V[:, 2].min()]
        lo, hi = V.min(0)[:2] + (x, y), V.max(0)[:2] + (x, y)
        assert lo.min() >= 2.5 and hi.max() <= 253.5, (stl, lo, hi)
        assert all(np.any(lo >= h) or np.any(hi <= l) for l, h in boxen), ("Teile überlappen", stl)
        boxen.append((lo, hi))
        objs += ('  <object id="%d" type="model">\n   <mesh>\n    <vertices>\n' % oid
                 + "".join('     <vertex x="%.7g" y="%.7g" z="%.7g"/>\n' % tuple(v) for v in V)
                 + "    </vertices>\n    <triangles>\n"
                 + "".join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(t) for t in F)
                 + "    </triangles>\n   </mesh>\n  </object>\n")
        items += '  <item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0" printable="1"/>\n' % (oid, x + ox, y + oy)
        werte = {"name": stl + ".stl", "extruder": fil, "wall_loops": waende, "top_shell_layers": 4, "bottom_shell_layers": 4,
                 "sparse_infill_density": "%d%%" % infill, "sparse_infill_pattern": "gyroid", "enable_support": 0, "brim_type": "no_brim"}
        ocfg += ('<object id="%d">' % oid + "".join('<metadata key="%s" value="%s"/>' % kv for kv in werte.items())
                 + '<part id="1" subtype="normal_part"><metadata key="name" value="%s.stl"/>'
                   '<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/></part></object>' % stl)
        inst += ('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/>'
                 '<metadata key="identify_id" value="%d"/></model_instance>' % (oid, 100 + oid))
    platten += ('<plate><metadata key="plater_id" value="%d"/><metadata key="plater_name" value="%s"/>'
                '<metadata key="locked" value="false"/>%s</plate>' % (nr + 1, pname, inst))
    if pause:       # erste Schriftschicht endet bei z = 2,0 (Platte 1,8 mm)
        pausen += ('<plate>\n<plate_info id="%d"/>\n<layer top_z="2" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>\n'
                   '<mode value="SingleExtruder"/>\n</plate>\n' % (nr + 1))

p = json.loads(d["Metadata/project_settings.config"])
for k, v in p.items():
    if k.startswith("filament_") and isinstance(v, list) and len(v) == 5:
        v[3] = v[0]                               # Platz 4 war PETG, jetzt PLA rot
for k in ("nozzle_temperature", "nozzle_temperature_initial_layer", "textured_plate_temp", "textured_plate_temp_initial_layer",
          "fan_max_speed", "fan_min_speed", "slow_down_layer_time", "pressure_advance", "temperature_vitrification"):
    if isinstance(p.get(k), list) and len(p[k]) == 5:
        p[k][3] = p[k][0]
p.update({"filament_colour": FARBEN, "wall_loops": "3", "top_shell_layers": "4", "bottom_shell_layers": "4",
          "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid", "enable_support": "0",
          "brim_type": "no_brim", "enable_prime_tower": "0"})

assert "<resources>" in model and "</build>" in model
d["3D/3dmodel.model"] = model.replace("</resources>", objs + " </resources>").replace("</build>", items + " </build>").encode()
d["Metadata/model_settings.config"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>' + ocfg + platten + "</config>").encode()
d["Metadata/project_settings.config"] = json.dumps(p, indent=4).encode()
d["Metadata/custom_gcode_per_layer.xml"] = ('<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n'
                                            + pausen + "</custom_gcodes_per_layer>\n").encode()
with zipfile.ZipFile(ORDNER + "Pult.3mf", "w", zipfile.ZIP_DEFLATED) as zo:
    for n, v in d.items():
        zo.writestr(n, v)
print("Pult.3mf: %d Platten, %d Teile" % (len(PLATTEN), oid))
