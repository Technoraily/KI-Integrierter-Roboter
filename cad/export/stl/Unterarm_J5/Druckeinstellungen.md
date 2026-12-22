# Vorderer Unterarm mit J5 – Druckeinstellungen (22.12.2026)

**NOCH NICHT DRUCKEN:** Das Gutachten steht aus, und die Hand (Gegenstück zu `Rad_J5_Z60` und zum Lager 6806) ist noch nicht konstruiert.

Skript `cad/skripte/unterarm_vorn_j5.py`. Die STL liegen in **Drucklage** (Bettseite unten): im Slicer nicht drehen.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|
| `Gabel_J5_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite der Platte unten, Flansch steht | 4 M3-Einsätze in die Säulen, 6804 von innen einlegen |
| `Gabel_J5_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite unten | 6806 von innen einlegen; 2 Löcher Ø 1,7 bleiben ohne Einsatz (M2) |
| `Rad_J5_Z60.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnkranz unten, Nabe oben; Elefantenfuss-Ausgleich 0,15 mm | – |
| `Doppelrad_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | GT2-Seite unten; Elefantenfuss-Ausgleich 0,15 mm | 2 × 688 in die GT2-Seite, Gleitbuchse ins 3M-Ende |
| `Lasche_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite unten | 6804 einlegen |
| `Zapfen_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Bund unten | – |
| `Buchse_J5.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | Nase unten | muss sich von Hand in den Sechskant stecken lassen |
| `Nase_J4.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | liegend, die Rückseite unten | – |

**Druckprüfung:** `Gabel_J5_R`, `Gabel_J5_L`, `Lasche_J5`, `Zapfen_J5`, `Buchse_J5` OK. `Rad_J5_Z60` und `Doppelrad_J5` melden «Wand» (und beim Rad «Splitter»): Das sind die Zähne, gleich breit wie bei den Rädern der Säule. Schichtweise nachgeprüft: beim Rad beginnt kein Material frei in der Luft. `Nase_J4` meldet «Splitter», weil das ganze Teil nur 10 × 10 × 7 mm misst.

**3M-Riemen spannen:** Beide Buchsen haben 0,6 mm Versatz und einen Sechskant. Herausziehen, eine Stellung weiterdrehen, einstecken. Beide immer gleich stellen. Danach den GT2-Riemen am Motor spannen.

Gewicht: gerechnet ca. 110 g zusammen, im Slicer noch nicht ermittelt.
