# HANDOFF – KI-Integrierter Roboterarm (Stand 06.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, Bauanleitung Artefakt claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs + PDF).
- **Säule J2: Gutachten R2 6, R3 7, R4 (Ausnahme, Schlussrunde) 7 → «nach K7/W-neu 11: 8/10», alles eingearbeitet (8 nicht nochmals begutachtet), Gerüst baubar** (docs/saeule-j2.md «Änderungen nach Runde 2/3/4», Montage 16 Schritte; Stückliste und Druckeinstellungen nachgeführt). Neu: Motorweg +1…−2 (GT2 326 × 10 gewählt), Motorkeil-Satz 1,0–4,0 mit Quetschrippen (Schritt 11, vor der Z80), Z80 ohne Aussenbord + Bordscheibe mit 0,6-Ring und 3 Blechschrauben 2,2×6,5, Gewindestift M3×8 in Mutter M3 im Mutterschlitz der Z80 (R4, Inbus langer Schenkel durchs Fenster), Senkung Ø 7,8, Rippen am Boden, Achse J2 133 mm + Schalentasche, Joch-Konsole, Toleranzstreifen-Löcher verschoben, Überhangprüfung auch 60°. Selbst gefunden: Bremse streifte bei −1…−2 Kragen Platte L und Wangenschale L → freigeschnitten.
- Geprüft in Fusion: alle Körper 1 Lump, 29 STL je 1 Körper (nachgezählt), Motorlagen +1/0/−1/−2 kollisionsfrei, Schalen-Restwand ≥ 0,9 (J2-Tasche) / ≥ 1,4 (Bordscheibe).
- STL in cad/export/stl/Saeule_J2/; **_nicht_drucken/**: Boden (Uhrfeder-Dose noch drin) und Uhrfeder_Kern.
- Artefakt «Grösse des Roboterarms» (Massstabsbild mit Alltagsgegenständen): claude.ai/artifact/6EVDH3W5QjSDbEShYwxzbk
- **Steuer-App (06.12.):** Planung docs/app/planung.md (Tauri 2 + Svelte 5 + three.js, Ablauf Einrichten→Aufbauen→Programmieren→Simulieren→Ausführen, v0.1 nur Simulation, M0–M9). Gutachten R1 7, **R2 8/10 → fertig**, Restmängel in V1.1 eingearbeitet (docs/reviews/2026-12-06-app-planung.md). **J2 −50…+90° entschieden** (parameter.py/.md nachgeführt, Tests ok). **M0 begonnen:** app/ (Vite + Svelte 5 + three.js), Start app/starten.cmd → Browser; 3D-Arm mit Gelenkreglern, Flanschlage = Python geprüft. **M1 fertig:** src/core/kinematics/kinematik.ts = Python (npm test, 11 Tests, 1004 Fälle × 8 Zweige). Rust installiert, VS-C++-Workload wurde installiert (06.12.), src-tauri angelegt, erster Tauri-Bau noch offen. Offen 16.4: Name, Lizenz, Sprachen, Werkzeug-Controller.
- Werkzeug: Prism-Downloadmanager als MCP global eingerichtet (05.12.); Octopus-Pro-Handbuch lokal in Downloads/Documents (nicht im Repo).
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst Nutzer FRAGEN. Gestaltung nur aus Drehteil. Mechanik zuerst.
- Kabel J1: Schleifring statt Uhrfeder (03.12.). PETG grau/schwarz für tragende Teile. Prüfverfahren Säule J2 abgeschlossen (3 Runden + Ausnahme R4 auf Wunsch Nutzer).
## Offen (Nutzer)
- GT2 326 × 10 mm gefunden (Nutzer bestellt bald, noch nicht bestellt); Blechschrauben 2,2×6,5 und Gewindestift M3×8 kaufen (nicht vorhanden); Mutter M3 da; Motorschrauben M3×8 Standard; GT2 320/330 vorhanden passen nicht
- Schleifring wählen (Anforderungen in docs/saeule-j2.md «Offen»: Flansch an Säule, Verdrehsicherung mit Spiel, AWG 26, USB nur mit Spezifikation; Variante Treiber auf Drehseite vor Kauf besprechen).
- Bremse ohne Datenblatt (Platzhalter Ø 40×30); 5M-Ritzel messen; Motor Eckfase/hintere Welle.
- Oberarm-Vorgaben (Seitenscheiben einzeln, Riemenschutz-Paket, Gabel innen bis r 76 frei, Bogennut, Kabelübergabe, Endschalter). Basis: Passprobe 6810, KW11. Ab 16.12.: Octopus Pro F446, Pult. Stufe C: Stromschiene.
## Nächster Schritt
Nutzer bestellt bald (Motor 17HS24-2104D, GT2 326, Kleinteile, PETG) und druckt **Toleranzstreifen_PETG** und **Doppelrad** (PETG) und meldet Masse; danach Platten, Schieber, Joch, Hülsen, Z80, Bordscheibe, Keile. Parallel: Schleifring-Modell → Halterung + Boden umbauen. Dann Oberarm konstruieren. App: Tauri-Fenster bauen (`npm run tauri dev` in app/, Rest M0), dann M2 (3D-Ansicht und Jog, kartesisch mit IK).
## Dateien
cad/skripte/saeule_j2.py → saeule_j2_schalen.py → saeule_j2_ueberhang.py → saeule_j2_stl.py; saeule_j2_testteile.py (vorher basis_j1.py, arm_gestaltung_v4.py). docs/saeule-j2.md, stuecklisten/saeule-j2.md, reviews/2026-12-03-saeule-j2.md. Fusion: Basis_J1, Schulter_V6, Saeule_J2, Saeule_J2_Schalen, Testteil_PETG (per Skript).
