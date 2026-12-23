# Oberarm J3 – Druckeinstellungen (10.12.2026, Gutachten 8/10)

Skript `cad/skripte/oberarm_j3_stl.py` (nach `saeule_j2.py` und `oberarm_j3.py`). Die STL liegen schon in **Drucklage** (Bettseite unten, auf z = 0): im Slicer nicht drehen.
Alle Teile genau 1 Körper (in Fusion und im STL nachgezählt), ohne Stützen geprüft (`oberarm_j3_ueberhang.py`): nur kurze Brücken (Zahnlücken 3 mm, Lochdecken Ø 4, Taschendecke im Kern ca. 8 mm) und Tropfenlöcher mit 45°-Spitze.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.
Material (Entscheid Nutzer 10.12.): **Platte_R_Oberarm in PETG** (Motor J3 sitzt darauf, wird bis ca. 50 °C warm), alles andere **PLA**. Alle Teile 3 Wände, 4/4, 15 % Gyroid (Entscheid Nutzer 20.12.).

**Zuerst** das Testteil Uhrfeder drucken und testen (`cad/export/stl/Testteil_Uhrfeder/`). Z72 und Kassette erst danach, die Dose bestimmt deren Masse.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | g ca. | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Z72_J2_mit_Kabeldose.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnfläche (rechts, y +14) unten; **Elefantenfuss-Ausgleich 0,15 mm** (Zähne beginnen auf dem Bett) | 200 | 9 M3-Einsätze (6 für die Gelenkscheibe R, 3 Polster), 608 in die Nabe |
| `Gelenkscheibe_J2_R.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite unten, Fase oben | 110 | 4 M3-Einsätze (Polster), 608 einpressen |
| `Platte_R_Oberarm.stl` | 1 | **PETG** weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite unten | 80 | 1 M5-Einschmelzmutter (Anschlag J3); Motor J3 mit Motorkeil (Säule) |
| `Platte_L_Oberarm.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Innenseite unten (Schalterwand und 2 Kabelbinder-Ösen oben, Tunneldecke 4-mm-Brücke) | 62 | 3 M3-Einsätze (Kern J3 2, Nabe J3 1), 1 M5-Einschmelzmutter; Loch Ø 6 für das Motorkabel |
| `Querjoch_Oberarm.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | **5 mm** | **stehend** (60 × 20 auf dem Bett, 70 hoch); die 60-mm-Seite in Fahrrichtung des Betts (y) | 35 | 6 M3-Einsätze (3 je Seite) |
| `Kabelkern_J2.stl` (Kassette) | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Flansch aussen unten, Kern oben | 14 | D-Bohrung auf die gefeilte Achse probieren; keine Einsätze (3 × M3 × 12 von aussen in die Säulenplatte L) |
| `Kabelkern_J3.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Plattenseite unten | 8 | – (2 × M3 × 20 in die Platte L) |
| `Innenrohr_J2.stl`, `Innenrohr_J3.stl` | je 1 | PLA weiss | 0,20 | 3 | – | 15 % Gyroid | keine | nein | stehend | je 2 | – |
| `Distanzring_J2.stl` (1,8) | 1 | PLA weiss | 0,20 | 3 | – | 15 % Gyroid | keine | nein | flach | 0,1 | mit Fett an den Innenring des rechten Lagers kleben |
| `Distanzring_J3_1.8/2.0/2.2.stl` | je 1 | PLA weiss | 0,20 | 3 | – | 15 % Gyroid | keine | nein | flach | 0,1 | den mit Spiel ≈ 0 nehmen |

**Neu 22.12.2026, Magnettaschen für die Schalen** (Ø 6,2, 4 mm tief): `Platte_R_Oberarm` 4, `Platte_L_Oberarm` 3, offen nach oben. Schon gedruckte Teile mit Bohrer Ø 6,2 nachbohren, 4 mm tief am vollen Durchmesser (die Spitze darf tiefer), Plätze in `cad/skripte/schalen_magnete.py`. Einkleben: `Schalen_Arm/Druckeinstellungen.md`.

**Geändert 23.12.2026, `Platte_R_Oberarm`, `Platte_L_Oberarm`, `Querjoch_Oberarm`** (nur diese Stände drucken):
- Unterer Plattenrand neu: vorher lief er quer durch die Fuss-Schraubenlöcher.
- Erste Querjoch-Schraube 8 mm verschoben: vorher stand der Spannbock über ihrem Kopf. Ein schon gedrucktes altes Querjoch braucht je Seite 1 neues Loch Ø 4, 6,5 tief, oder wird neu gedruckt.
- Kabelbinder-Ösen der Platte L 8 statt 5 mm breit, die untere sitzt neu auf der anderen Seite des Kabelbündels.
- Druckprüfung: Platte L und Querjoch OK. Platte R meldet bewusst den Anlaufbund am Lager J3 (0,95 mm breit, 0,8 hoch): breiter würde er die Lagerdichtung streifen.

**Kopien aus der Säule** (STL und Einstellungen in `cad/export/stl/Saeule_J2/`, je 1 Stück mehr drucken): Lagerschieber_R und _L, Scheibe_3M_Z80, Bordscheibe_Z80, Doppelrad_GT2Z72_3MZ16, Huelse_WZ_links und _rechts, Motorkeil (Satz).

Filament ca. **PLA 460 g**, **PETG ca. 130 g** (Platte R 80, Z80 45, Motorkeile).
