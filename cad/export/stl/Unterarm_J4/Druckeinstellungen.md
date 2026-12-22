# Unterarm – Druckeinstellungen (22.12.2026)

**Druckbar (Gutachten R2 8/10):** `Z72_J3_mit_Kabeldose` und `Gelenkscheibe_J3_R`. Restrisiko: Das echte Kabelband ist noch nicht getestet, nur Ersatzkabel.

**Druckbar seit 22.12.2026 (Gutachten R2 8/10):** Seitenplatten und alle Teile J4. Motorschrauben nach den ersten Betriebsstunden nachziehen.

Skripte `cad/skripte/unterarm_fuss_j3.py` (nach `oberarm_j3.py`), `unterarm_j4_bauraum.py`, `unterarm_platten.py`, `unterarm_gehaeuse_j4.py`. Die STL liegen schon in **Drucklage** (Bettseite unten, auf z = 0): im Slicer nicht drehen.
Geprüft am 22.12.2026: je 1 Körper, alle Löcher frei, `druckpruefung.py` OK, Schwenk in 15 Lagen von −113° bis +138° ohne Berührung mit dem Oberarm (ausser den Gummiringen hinter dem Anschlag, gewollt).

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|
| `Z72_J3_mit_Kabeldose.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnfläche (y +14) unten; **Elefantenfuss-Ausgleich 0,15 mm** (Zähne beginnen auf dem Bett) | 10 M3-Einsätze (6 für die Gelenkscheibe, 4 für die Seitenplatte L), 608 in die Nabe |
| `Gelenkscheibe_J3_R.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite (y 14) unten, Fase oben | 4 M3-Einsätze (Seitenplatte R), 608 einpressen |
| `Seitenplatte_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite unten, Senkungen oben | – |
| `Seitenplatte_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine (Steg über der Kerbe: 10-mm-Brücke) | nein | Innenseite unten, Senkungen oben | Schlitzkanten entgraten |
| `Gehaeuse_J4_unten.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Boden (Motorseite) unten | 8 + 3 M3-Einsätze, 6806 einlegen |
| `Gehaeuse_J4_oben.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Wand B unten, offen nach oben | 4 + 3 + 3 M3-Einsätze (Pfosten, Exzenter, Anschlagbock), 6808 einlegen; 2 Löcher Ø 1,7 bleiben ohne Einsatz (M2 schneidet selbst) |
| `Rad_J4_Z64.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnkranz unten, Zapfen oben; Elefantenfuss-Ausgleich 0,15 mm | 5 M3-Einsätze (Loch bei 250° leer). Zapfen Ø 39,92: muss sich ohne Hammer ins 6808 schieben lassen. Meldung «Wand 1,05 mm» = Zahnbreite 3M, gleich wie beim Z80 der Säule |
| `Zapfen_J4.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | langes dünnes Ende unten | ins Rad stecken |
| `Exzenter_J4.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Scheibe unten | – |
| `Pendel_J4.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | muss sich auf dem Zapfen des Bocks leicht drehen |
| `Anschlagbock_J4.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Deckplatte (Senkungen) unten, Zapfen oben | Zapfen entgraten |

**Neu 22.12.2026, Magnettaschen für die Schalen** (Ø 6,2, 4 mm tief): `Seitenplatte_R` und `Seitenplatte_L` je 3, offen nach oben. Schon gedruckte Teile mit Bohrer Ø 6,2 nachbohren, 4 mm tief am vollen Durchmesser (die Spitze darf tiefer), Plätze in `cad/skripte/schalen_magnete.py`. Einkleben: `Schalen_Arm/Druckeinstellungen.md`.

Schrauben: Stückliste `docs/stuecklisten/unterarm.md`, Abschnitt 3.

**Montagefolge J4:** 1. Einsätze setzen, 6806 ins untere Gehäuse, Ritzel einstellen (Zahnmitte 15,7 mm über der Motorfläche), Motor mit 2 Schrauben lose anschrauben. 2. Unterer Exzenter, Stange, Doppelrad, GT2-Riemen auflegen. 3. Zapfen ins 6806, 6808 aufs Rad schieben, Rad mit dem 3M-Riemen auf den Zapfen stecken. 4. Oberes Gehäuse aufsetzen, 4 × M3 × 20. 5. Oberer Exzenter; beide Exzenter gleich weit drehen und so **zuerst den 3M-Riemen spannen** (je Scheibe passt genau eine Schraube), **danach den GT2-Riemen** am Motor. 6. Pendel, Bock, Schalter, zuletzt die Seitenplatten. Nach bestandener Probe Zapfen und Rad mit 2K-Epoxid verkleben.

Gewicht: noch nicht im Slicer ermittelt.
