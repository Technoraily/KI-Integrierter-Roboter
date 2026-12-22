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
| `Riemenschutz_J6.stl` | 1 | PLA rot | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Grundplatte unten | – |
| `Halter_KW11_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | – |
| `Kopf_J6.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Kupplungsfläche unten | 2 M3-Einsätze seitlich; 3 Kugeln, 3 Magnete und Codierstift einkleben |
| `Kopfdeckel_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Scheibe unten | – |
| `Riegel_J6.stl` | 1 | **PETG** (Dauerdruck des Schraubenkopfs, PLA kriecht) | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | 3 mm | Vorderseite unten | Gleitflächen glätten |
| `Werkzeugplatte.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Kupplungsfläche unten | 4 M3-Einsätze, 3 Magnete; je Werkzeug 1 Stück |
| `Kamerahalter_J6.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | auf der Seite liegend | – |

**Druckprüfung:** OK bei Handkoerper, Motorblende, Kamerahalter, Distanzhuelse. Die übrigen melden «Splitter» oder «Wand» an kleinen Stegen und Zähnen. Schichtweise nachgeprüft: Bei keinem Teil beginnt Material frei in der Luft.

**Montagefolge:**
1. Einsätze setzen. Handkörper: Haut vor dem M5-Loch durchstechen, M5-Mutter von links bis zum Anschlag einlegen, 1 Tropfen Kleber. Handzapfen L mit 4 × M3 × 16 Senkkopf.
2. Lagerkopf: vorderes Lager 6803, Distanzhülse, hinteres Lager und Haltering von hinten einlegen. Schalterhalter mit 2 × M3 × 8 **Senkkopf**, Schalter mit 2 × M2 × 10.
3. Klemmring mit 2 Madenschrauben (noch nicht vorstehend) in den Handkörper legen, Nase nach vorn. Lagerkopf mit 4 × M3 × 12 anschrauben, solange das Rad noch fehlt.
4. Hohlwelle mit Rad von vorn durch beide Lager in den Klemmring stecken. Durch die zwei Löcher seitlich am Handkörper die Madenschrauben in die Löcher der Welle drehen (Inbus 1,5).
5. Ritzel auf den Motor (Welle auf 15 mm gekürzt, Nabe zum Motor). Riemen 180 auf das Rad legen, Motor von hinten einsetzen, Riemen über das Ritzel, 2 × M3 × 6 mit Scheibe lose, spannen, festziehen.
6. Motorblende von hinten, Riemenschutz von vorn, 2 × M3 × 16.
7. Hand in die Gabel R stecken, dann Gabel L aufsetzen und Rad J5 mit **M5 × 40** montieren (siehe `Unterarm_J5/Druckeinstellungen.md`).
8. Servo: inneres Ohr 4 mm kürzen. Einarmigen Hebel 4 mm neben der Mitte Ø 1,6 bohren, M2 × 8 von der Riegelseite eindrehen, Kopf absägen: Das ist der Mitnehmerstift.
9. Kopf: Servo, gefetteten Riegel und Riegelschalter von hinten einlegen, Kabel durch die Hohlwelle, am Kopfdeckel mit Kabelbinder sichern. Kopf so aufsetzen, dass die Flanke des Halbrings über dem Schalter liegt (= J6 auf 0), 5 × M3 × 10 von vorn.
10. Hinter dem Zapfen L eine Kabelschlaufe lassen, die ±180° aushält, dort zweite Zugentlastung.
11. Kamerahalter mit 2 × M3 × 10. Werkzeugplatte: M4 × 16 auf 14,5 mm kürzen, so weit eindrehen, dass der Riegel auf den letzten 2 mm anzieht, Mutter mit Schraubensicherung.

**Vor dem Ernstfall:** Riegel und Kopf als Testteil drucken und mit einer Waage ziehen (Ziel mindestens 80 N Klemmkraft, Halt mindestens 200 N).
