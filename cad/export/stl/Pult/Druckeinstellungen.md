# Bedienpult – Druckeinstellungen (20.12.2026)

BambuLab A1, Düse 0,4, Basis «0.20mm Standard @BBL A1».

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | g ca. | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Lochprobe_Pult.stl` | 1 | PLA (Farbe egal) | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | 30 | nur Grat entfernen, nicht aufbohren (sonst misst man falsch) |

Reihen von hinten (bei den 1-2-3 Markierungslöchern) nach vorn, je links klein bis rechts gross (mm):
Not-Aus 22,0 / 22,3 / 22,6; Taster und Schlüsselschalter 16,0 / 16,2 / 16,4; Drehschalter 9,2 / 9,5 / 9,8;
Poti 7,0 / 7,2 / 7,4; Kippschalter 6,0 / 6,2 / 6,4. Die letzten drei Reihen sind Annahmen (noch an keinem Teil gemessen).
Melden: je Reihe die Spalte (1, 2 oder 3), in der das Teil ohne Gewalt passt.

## Gehäuse und Frontteile (20.12.2026)

**Zuerst die Lochprobe.** Deck und Farbplatten erst drucken, wenn alle Löcher an den echten Schaltern stimmen.

Alle: PLA, 0,20 mm, 4 obere / 4 untere Schichten, Gyroid, **keine Stützen**, kein Brim.

| STL | Stück | Farbe | Wände | Infill | Lage auf dem Bett | Filamentwechsel | Nachbearbeitung |
|---|---|---|---|---|---|---|---|
| `Gehaeuse_Pult.stl` | 1 | grau oder weiss | 3 | 15 % | stehend, Unterkante unten (wie exportiert; Bett-Ausnahme: offener Rahmen) | – | Grate; 8 Einschmelzgewinde M3 (4 oben, 4 unten) |
| `Boden_Pult.stl` | 1 | schwarz | 3 | 15 % | flach, Senkungen unten | – | 4 Gummifüsse aufkleben |
| `Deck_Pult.stl` | 1 | schwarz | 3 | 15 % | flach, Vertiefungen oben | – | Löcher mit Schaber nachziehen |
| `Feld_System.stl` | 1 | grau | 3 | 15 % | flach, Schrift oben | **bei Schicht 10 (Höhe 1,8 mm) auf weiss** | – |
| `Feld_Fahren.stl` | 1 | grau | 3 | 15 % | flach, Schrift oben | bei Schicht 10 auf weiss | – |
| `Feld_Programm.stl` | 1 | grau | 3 | 15 % | flach, Schrift oben | bei Schicht 10 auf weiss | – |
| `Feld_NotHalt.stl` | 1 | **gelb (noch nicht vorhanden)** | 3 | 15 % | flach, Schrift oben | bei Schicht 10 auf schwarz | – |
| `Rahmen_OLED.stl` | 1 | schwarz | 3 | 15 % | flach, Löcher unten | – | – |
| `Streifen_Pult.stl` | 1 | rot | 3 | 15 % | flach | – | in den Falz vorn kleben |

Filamentwechsel in Bambu Studio: nach dem Slicen in der Vorschau den Schichtregler rechts auf Schicht 10 ziehen,
Rechtsklick auf das «+» und «Filamentwechsel» bzw. «Pause» wählen.

Die Druckprüfung meldet bei den vier Feldplatten dünne Stellen nur in der Buchstabenschicht (Striche 0,34 bis
1,2 mm). Das ist die Schrift selbst; in der Bambu-Vorschau prüfen, dass alle Zeichen Bahnen haben.

**Fertiges Bambu-Projekt:** `Pult.3mf` (8 Platten, Einstellungen je Teil, Pause `M400 U1` bei 2,0 mm auf den Schriftplatten). Nach jeder neuen STL neu bauen: `python cad/skripte/pult_3mf.py`. In Bambu Studio geschnitten am 20.12.: zusammen ca. 14,5 h und 453 g.
