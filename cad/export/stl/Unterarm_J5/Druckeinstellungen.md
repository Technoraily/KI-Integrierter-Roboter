# Vorderer Unterarm mit J5 – Druckeinstellungen (22.12.2026)

**Gutachten R2 8/10 (22.12.2026), trotzdem noch warten:** `Rad_J5_Z60` darf erst nach der Konstruktion der Hand gedruckt werden (Kegelsechskant, zuerst als kurzes Testpaar). Auch die Gabeln besser erst dann, weil die Hand sie noch ändern könnte.

Skript `cad/skripte/unterarm_vorn_j5.py`. Die STL liegen in **Drucklage** (Bettseite unten): im Slicer nicht drehen.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|
| `Gabel_J5_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite der Platte unten, Flansch steht | 4 M3-Einsätze in die Säulen, 2 von aussen für die Lasche, 6804 von innen einlegen |
| `Gabel_J5_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite unten | 6806 von innen einlegen; 2 Löcher Ø 1,7 bleiben ohne Einsatz (M2) |
| `Rad_J5_Z60.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Zahnkranz unten, Nabe oben; Elefantenfuss-Ausgleich 0,15 mm | – |
| `Doppelrad_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | GT2-Seite unten; Elefantenfuss-Ausgleich 0,15 mm | 2 × 688 in die GT2-Seite, Gleitbuchse ins 3M-Ende |
| `Lasche_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite unten, Fuss steht | 1 M3-Einsatz seitlich, 6804 einlegen |
| `Zapfen_J5.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Bund unten | – |
| `Buchse_J5_innen.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | Nase unten | muss sich in der Gabel von Hand drehen lassen |
| `Buchse_J5_aussen.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | Bund unten | muss sich in der Lasche von Hand drehen lassen |
| `Schluessel_J5.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Griff unten | Werkzeug zum Spannen |
| `Nase_J4.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | liegend, die Rückseite unten | – |

**Druckprüfung:** `Gabel_J5_R`, `Gabel_J5_L`, `Lasche_J5`, `Zapfen_J5`, `Schluessel_J5` OK. `Rad_J5_Z60` und `Doppelrad_J5` melden «Wand» (und beim Rad «Splitter»): Das sind die Zähne, gleich breit wie bei den Rädern der Säule. Schichtweise nachgeprüft: beim Rad beginnt kein Material frei in der Luft. `Nase_J4` und die zwei Buchsen melden «Splitter», weil sie sehr klein sind; auch dort beginnt nichts frei.

**Neu 22.12.2026, Magnettaschen für die Schalen** (Ø 6,2, 4 mm tief): `Gabel_J5_R` 2, `Gabel_J5_L` 3, `Lasche_J5` 1. Sie liegen auf der Bettseite, die Decke ist eine 6-mm-Brücke: Rand entgraten und den Magneten vor dem Kleben probieren. Schon gedruckte Teile mit Bohrer Ø 6,2 nachbohren, 4 mm tief am vollen Durchmesser (die Spitze darf tiefer), Plätze in `cad/skripte/schalen_magnete.py`. Einkleben: `Schalen_Arm/Druckeinstellungen.md`.

**Montagefolge J5:**
1. Einsätze und Lager setzen. Nase in den Flansch stecken, M3 × 6 Senkkopf.
2. Gabel R mit 5 Senkschrauben ans Rad J4 schrauben, Kabel durch das Loch ziehen.
3. Ritzel auf den Motor, Motor von links einschieben, 3 Schrauben lose.
4. Hand in das Lager R stecken, Gabel L mit dem 6806 darüber, 4 × M3 × 10 von aussen.
5. Innere Buchse mit Sekundenkleber auf die D-Welle kleben, das Wellenende 0,8 mm innerhalb der Buchse, von aussen in die Gabel stecken. **Welle in die lockerste Stellung drehen** (Zwischenwelle am nächsten bei J5), Drehrichtung «straff» anzeichnen. Doppelrad mit GT2-Riemen, dann Rad Z60 mit 3M-Riemen aufschieben.
6. Anlaufscheibe, äussere Buchse in die Lasche, Lasche aufsetzen, 2 Senkschrauben **lose**, Zapfen, M5 × 40 **nur mit ca. 1 Nm** anziehen (kurzer Inbus, zwei Finger; der Kegel sprengt sonst die Nabe), dann die 2 Senkschrauben anziehen.
7. **Zuerst den 3M-Riemen spannen:** Welle mit dem Schlüssel drehen, solange der GT2-Riemen noch lose ist, Madenschraube nur leicht anziehen. **Danach den GT2-Riemen** am Motor spannen.
8. Schalter und Kabelbinder zuletzt.

Gewicht: gerechnet ca. 110 g zusammen, im Slicer noch nicht ermittelt.
