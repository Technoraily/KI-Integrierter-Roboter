# HANDOFF – KI-Integrierter Roboterarm (Stand 12.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3 Gerüst: Gutachten abgeschlossen 8/10** (R1 6, R2 7, R3 8; docs/reviews/2026-12-10-oberarm-j3.md). R3 eingearbeitet: Montage Achse zuerst, dann Kassette; Flansch r 29,5, vorn flach x 25,5 (stiess an Wangenschale), Schraube 45°; Lochfase; Prüfskript gegen echte Schalen.
  - **Kern J2 = Kassette von aussen** (wie Lenkrad-Wickelfeder): Säulenplatte L Loch Ø 32,5 + 3 Einsätze aussen r 24, Kern mit Flansch (3 × M3 × 12), D-Bohrung auf gefeilter Fläche der J2-Achse (jetzt 129), Nabe L + Gewindestift entfallen, Klemmscheibe links. Grund: Litzen konnten mit Kern im Paket nicht durch den Schlitz.
  - Paket (Z72, Scheibe R, 2 × 608, Rohr, Distanzring 1,8 mit Fett) gerade von oben, bei J2 = +20°; Spiel mit Passscheiben 8 × 12 auf der Kernspitze. Einbau im Prüfskript (Abschnitt 5): frei.
  - Ausserdem: Polster r 53,5, Lippe Dose, 2 Ösen, Passlöcher Ø 3,2, Nockenbahn r 55…61, Motorkabel J3 durch Loch Ø 6 unter dem Querjoch, Montagefolge (Kern J3 vor Platte L anschrauben).
  - Alle Prüfungen frei, 11 Druckteile 1 Körper stützfrei; Säulen-STL Platte_L neu.
- **STL + Druckeinstellungen Oberarm** in cad/export/stl/Oberarm_J3/ (Drucklage, 13 Dateien, je 1 Körper; oberarm_j3_stl.py). Projektseite index.md nachgeführt.
- **Testteil Uhrfeder** gezeichnet (testteil_uhrfeder.py): Grundplatte mit Kern, Dose J2/J3 auf 608, Skala; STL + Druckeinstellungen in cad/export/stl/Testteil_Uhrfeder/. Zuerst drucken.
- **Unterarm 240 mm** umgesetzt (Software, App-Tests 97/97). Z72, Scheibe R, Platte L in PLA, nur Platte R PETG.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
- **Master-Pult 12.12.:** Stückliste docs/stuecklisten/pult.md (ESP32 NodeMCU-32S statt Pico, Pin-Belegung 18 GPIO, Widerstandsleiter Achswahl). AliExpress-Warenkorb gefüllt (19 Pos., 82,89 CHF, nichts bezahlt; Octopus Standardversand). Idee 9 Waage im Arm: docs/offene-ideen.md.
## Entscheidungen
- 12.12. Nutzer: ESP32 (vorhanden) steuert das Pult; Repliken ok, Not-Aus bleibt am Kabel.
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links.
- 10.12. Nutzer: Uhrfeder J2 ok (Kern fest an Säulenplatte L); Unterarm 240 mm; Z72, Scheibe R, Platte L in PLA, nur Platte R PETG.
- Claude: Kern J2 als Kassette von aussen (Stifte verworfen: Litzen nicht montierbar).
## Offen
- Offen aus R3: zweites Testteil (Platte mit Loch + Kassette) nach dem Bandtest; Klemmscheibe links evtl. Stellring.
- App 3D-Modell/Kollisionsboxen noch Unterarm 190.
- Nutzer: Testteil Uhrfeder drucken + Hub/Reibung melden. Claude: Anleitung; Schale mit Buckel.
- Bestand erfragen: KW11, M2 × 12 + Muttern, Kabelbinder, M3 × 12, Passscheiben 8 × 12, O-Ringe 5 × 2 (8 + Reserve), 608, Einsätze, Motor 17CS04A.
- Pult: Kauf am 16.12. durch Nutzer (Preise prüfen), ESP32 für Pult freimachen, Lochprobe drucken, Selbsthaltungs-Schaltplan mit Gutachten, C14-Ausschnitt 59 × 49 im Gehäuse-Skript.
- USB im Band ungeprüft. Bremse J3 nach Rücklauftest.
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Nutzer druckt Testteil Uhrfeder und meldet Hub/Reibung/Litzen. Claude: Bauanleitung Oberarm (Artefakt), danach Schale mit Buckel.
## Dateien
cad/skripte/oberarm_j3.py, kw11_kern_j2.py, oberarm_j3_geruest_pruefung.py, oberarm_j3_ueberhang.py, saeule_j2.py, testteil_uhrfeder.py; docs/oberarm-j3.md, docs/reviews/2026-12-10-oberarm-j3.md.
Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_schalen), oberarm_j3. Jeder execute_code-Aufruf hat eigenen Namensraum: saeule_j2 + schalen + stl in EINEM Aufruf; oberarm: `W2 = 0.0; W3 = 0.0; exec(...)`, Timeout 600.
