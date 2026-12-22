# Hand J6 mit Werkzeugwechsler – Druckeinstellungen (22.12.2026)

**Noch nicht drucken: Gutachten offen.** Zuerst später ein kurzes Testpaar für den Kegelsechskant (Handkörper / Rad J5) sowie Riegel, Servotasche und Schalter mit den gekauften Teilen.

Skripte `cad/skripte/hand_j6.py` und `hand_j6_kopf.py`. Die STL liegen in **Drucklage** (Bettseite unten): im Slicer nicht drehen.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| `Gabel_J5_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite der Platte unten, Flansch steht | 4 M3-Einsätze in die Säulen, 2 von aussen für die Lasche, 6804 von innen einlegen |
| `Gabel_J5_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenseite unten | 6806 von innen einlegen; 2 Löcher Ø 1,7 bleiben ohne Einsatz (M2) |
| `Handkoerper.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | linke Seite unten, Sechskant steht nach oben | 4 + 4 M3-Einsätze, M5-Mutter von links einlegen und mit einem Tropfen Kleber sichern |
| `Handzapfen_L.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Aussenende unten | – |
| `Lagerkopf_J6.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Vorderseite unten | 2 M3-Einsätze seitlich; 2 × 6803 einlegen |
| `Rad_J6_Z80.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Bordscheibe unten, Hohlwelle steht; Elefantenfuss-Ausgleich 0,15 mm | 5 M3-Einsätze |
| `Klemmring_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | flach | 2 M3-Einsätze seitlich |
| `Distanzhuelse_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | stehend | – |
| `Haltering_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | – |
| `Motorblende_J6.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Vorderseite unten | – |
| `Riemenschutz_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Grundplatte unten | – |
| `Halter_KW11_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | – |
| `Kopf_J6.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Kupplungsfläche unten | 2 M3-Einsätze seitlich; 3 Kugeln, 3 Magnete und Codierstift einkleben |
| `Kopfdeckel_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Scheibe unten | – |
| `Riegel_J6.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | Vorderseite unten | Gleitflächen glätten |
| `Werkzeugplatte.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Kupplungsfläche unten | 4 M3-Einsätze, 3 Magnete; je Werkzeug 1 Stück |
| `Kamerahalter_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | auf der Seite liegend | – |

**Druckprüfung:** OK bei Handkoerper, Motorblende, Kamerahalter, Distanzhuelse. Die übrigen melden «Splitter» oder «Wand» an kleinen Stegen und Zähnen. Schichtweise nachgeprüft: Bei keinem Teil beginnt Material frei in der Luft.

**Montagefolge:**
1. Einsätze und M5-Mutter setzen, Handzapfen L mit 4 × M3 × 16 Senkkopf anschrauben, Motorkabel-Loch entgraten.
2. Hinteres Lager 6803 in den Lagerkopf, Distanzhülse, vorderes Lager. Rad mit Hohlwelle von vorn durchstecken.
3. Haltering und Klemmring von hinten aufschieben, 2 Madenschrauben M3 × 6 in die Löcher der Hohlwelle drehen.
4. Ritzel auf den Motor (Welle auf 15 mm gekürzt, Nabe zum Motor). Motor von hinten, 2 × M3 × 8 lose. Riemen 180 auflegen, spannen, festziehen.
5. Motorblende von hinten und Riemenschutz von vorn, 2 × M3 × 16.
6. Lagerkopf mit 4 × M3 × 12 an den Handkörper. Schalterhalter mit 2 × M3 × 8, Schalter mit 2 × M2 × 10.
7. Kopf: Servo (inneres Ohr 4 mm gekürzt), Riegel und Riegelschalter einlegen, Kabel durch die Hohlwelle, Kopfdeckel, 5 × M3 × 10 von vorn ins Rad.
8. Kamerahalter mit 2 × M3 × 10. Werkzeugplatte: M4-Schraube so einstellen, dass der Riegel auf dem letzten Drittel anzieht.
