"""Baut Oberarm_J3/Rest_J2_J3.3mf (A1): die noch nicht gedruckten J2/J3-Teile, Einstellungen je Teil.
Druckerprofil und Filamentplätze aus dem Säulen-Projekt. Aufruf: python cad/skripte/rest_j2_j3_3mf.py
Andere Projekte: baue(ziel, platten) importieren (z. B. achsloch_test.py)."""
import json, re, sys, zipfile
sys.path.insert(0, "cad/skripte")
import druckpruefung as dp
import numpy as np

S, O = "cad/export/stl/Saeule_J2/", "cad/export/stl/Oberarm_J3/"
VORLAGE, ZIEL = S + "Schale_J2 Alles sortiert.3mf", O + "Rest_J2_J3.3mf"
WEISS, PETG = 3, 4
# (Plattenname, Filament, [(Ordner, STL, Brim mm, x, y)])
PLATTEN = [
    ("1 Kerne und Ringe, PLA weiss", WEISS, [(O, "Kabelkern_J2", 0, 70, 80), (O, "Kabelkern_J3", 0, 160, 80),
        (O, "Innenrohr_J3", 0, 60, 170), (O, "Distanzring_J2", 0, 100, 170), (O, "Distanzring_J3_1.8", 0, 130, 170),
        (O, "Distanzring_J3_2.0", 0, 160, 170), (O, "Distanzring_J3_2.2", 0, 190, 170)]),
    ("2 Querjoch Oberarm stehend, PLA weiss", WEISS, [(O, "Querjoch_Oberarm", 5, 128, 128)]),
    ("3 Antrieb J3, PLA weiss", WEISS, [(S, "Doppelrad_GT2Z72_3MZ16", 0, 75, 90), (S, "Bordscheibe_Z80", 0, 180, 90),
        (S, "Lagerschieber_R", 0, 60, 190), (S, "Lagerschieber_L", 0, 120, 190),
        (S, "Huelse_WZ_links", 0, 170, 190), (S, "Huelse_WZ_rechts", 0, 200, 190)]),
    ("4 Scheibe 3M Z80, PETG", PETG, [(S, "Scheibe_3M_Z80", 0, 128, 128)]),
    ("5 NUR falls Kanal 20,6 hoch: Kabelkanal_Wange", WEISS, [(S, "Kabelkanal_Wange", 0, 128, 128)]),
]


def baue(ZIEL, PLATTEN):
    z = zipfile.ZipFile(VORLAGE)
    d = {n: z.read(n) for n in ("[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model", "Metadata/project_settings.config")}
    d["_rels/.rels"] = re.sub(rb'<Relationship [^>]*thumbnail[^>]*/>|<Relationship Target="/Metadata/[^>]*/>', b"", d["_rels/.rels"])
    model = d["3D/3dmodel.model"].decode()
    model = re.sub(r"<resources>.*</resources>", "<resources>\n </resources>", model, flags=re.S)
    model = re.sub(r"<build([^>]*)>.*</build>", r"<build\1>\n </build>", model, flags=re.S)
    model = re.sub(r'\s*<metadata name="Thumbnail[^<]*</metadata>|(?<=DesignerUserId">)\d+', "", model)

    objs, items, ocfg, platten, oid = "", "", "", "", 0
    for nr, (pname, fil, teile) in enumerate(PLATTEN):
        ox, oy = (nr % 3) * 307.2, -(nr // 3) * 307.2
        inst, boxen = "", []
        for ordner, stl, brim, x, y in teile:
            oid += 1
            V, F = dp.lade_stl(ordner + stl + ".stl")
            V = V - [(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, V[:, 2].min()]
            lo, hi = V.min(0)[:2] + (x, y) - brim, V.max(0)[:2] + (x, y) + brim
            assert lo.min() >= 2 and hi.max() <= 254, (stl, lo, hi)
            assert all(np.any(lo >= h) or np.any(hi <= l) for l, h in boxen), ("Teile überlappen", stl)
            boxen.append((lo, hi))
            objs += ('  <object id="%d" type="model">\n   <mesh>\n    <vertices>\n' % oid
                     + "".join('     <vertex x="%.7g" y="%.7g" z="%.7g"/>\n' % tuple(v) for v in V)
                     + "    </vertices>\n    <triangles>\n"
                     + "".join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(t) for t in F)
                     + "    </triangles>\n   </mesh>\n  </object>\n")
            items += '  <item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0" printable="1"/>\n' % (oid, x + ox, y + oy)
            werte = {"name": stl + ".stl", "extruder": fil, "wall_loops": 3, "top_shell_layers": 4, "bottom_shell_layers": 4,
                     "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid", "enable_support": 0,
                     "brim_type": "outer_only" if brim else "no_brim", "brim_width": brim}
            ocfg += ('<object id="%d">' % oid + "".join('<metadata key="%s" value="%s"/>' % kv for kv in werte.items())
                     + '<part id="1" subtype="normal_part"><metadata key="name" value="%s.stl"/>'
                       '<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/></part></object>' % stl)
            inst += ('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/>'
                     '<metadata key="identify_id" value="%d"/></model_instance>' % (oid, 100 + oid))
        platten += ('<plate><metadata key="plater_id" value="%d"/><metadata key="plater_name" value="%s"/>'
                    '<metadata key="locked" value="false"/>%s</plate>' % (nr + 1, pname, inst))

    p = json.loads(d["Metadata/project_settings.config"])
    p.update({"wall_loops": "3", "top_shell_layers": "4", "bottom_shell_layers": "4", "sparse_infill_density": "15%",
              "sparse_infill_pattern": "gyroid", "enable_support": "0", "brim_type": "no_brim"})
    d["3D/3dmodel.model"] = model.replace("</resources>", objs + " </resources>").replace("</build>", items + " </build>").encode()
    d["Metadata/model_settings.config"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>' + ocfg + platten + "</config>").encode()
    d["Metadata/project_settings.config"] = json.dumps(p, indent=4).encode()
    with zipfile.ZipFile(ZIEL, "w", zipfile.ZIP_DEFLATED) as zo:
        for n, v in d.items():
            zo.writestr(n, v)
    print("%s: %d Platten, %d Teile" % (ZIEL, len(PLATTEN), oid))


if __name__ == "__main__":
    baue(ZIEL, PLATTEN)
