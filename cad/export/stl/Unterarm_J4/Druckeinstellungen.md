# Unterarm – Druckeinstellungen (22.12.2026)

**Druckbar (Gutachten R2 8/10):** `Z72_J3_mit_Kabeldose` und `Gelenkscheibe_J3_R`. Restrisiko: Das echte Kabelband ist noch nicht getestet, nur Ersatzkabel.

**NOCH NICHT DRUCKEN:** `Seitenplatte_R` und `Seitenplatte_L`. Ihre oberen Löcher hängen am Gehäuse J4, das noch fehlt.

Skripte `cad/skripte/unterarm_fuss_j3.py` (nach `oberarm_j3.py`), `unterarm_j4_bauraum.py`, `unterarm_platten.py`. Die STL liegen schon in **Drucklage** (Bettseite unten, auf z = 0): im Slicer nicht drehen.
Geprüft am 22.12.2026: je 1 Körper, alle Löcher frei, `druckpruefung.py` OK, Schwenk in 15 Lagen von −113° bis +138° ohne Berührung mit dem Oberarm (ausser den Gummiringen hinter dem Anschlag, gewollt).

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|
| `Z72_J3_mit_Kabeldose.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnfläche (y +14) unten; **Elefantenfuss-Ausgleich 0,15 mm** (Zähne beginnen auf dem Bett) | 10 M3-Einsätze (6 für die Gelenkscheibe, 4 für die Seitenplatte L), 608 in die Nabe |
| `Gelenkscheibe_J3_R.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite (y 14) unten, Fase oben | 4 M3-Einsätze (Seitenplatte R), 608 einpressen |
| `Seitenplatte_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite unten, Senkungen oben | – |
| `Seitenplatte_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine (Steg über der Kerbe: 10-mm-Brücke) | nein | Innenseite unten, Senkungen oben | Schlitzkanten entgraten |

Schrauben für diese vier Teile: 8 × M3 × 10 (Platten an den Fuss), 9 × M3 × 10 (Platten oben ans J4-Gehäuse), 6 × M3 × 20 (Gelenkscheibe).

Gewicht: noch nicht im Slicer ermittelt.
