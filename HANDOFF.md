# HANDOFF – KI-Integrierter Roboterarm (Stand 07.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis J1 V2.2** (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, Bauanleitung claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs). **07.12.: KW11 ausgemessen** (Messseite docs/messung-kw11.html = claude.ai/artifact/AcXMZAU8CQL4PKCbSkcpFe): Rolle 0,6 vom Ende, Klick nach 2,5 mm. Schalter nach −y (Rolle auf 0°), z 39,5, Rolle frei r 40,5; Halbmond-Rampen ab r 40 (174–186°, 348–360°); nachgerechnet Klick 8,5° und 178°. Aussparung Ø 9 um Holzschraubenkopf 0 im Absatz. Montageprüfung ok (nur gewollt: Rolle/Hebel an Nabe; alt: Motorkasten × Steckerfeld-Platzhalter 70 mm³). **Schalterhalter.stl exportiert** (1 Körper, nur Brücke M3-Loch).
- Basis noch NICHT als STL: Grundplatte, Nabe_Drehteller, Spannring (warten auf Passprobe 6810; Nabe/Grundplatte im Skript schon mit neuem Nocken/Absatz).
- **Farbe:** Sockelgehäuse + Motorkasten **PLA schwarz** (Nutzer hat PLA schwarz), Farbring rot, Kappe weiss, innen egal.
- **PETG-Regel (Nutzer 07.12.): nur wenn zwingend** (Wärme/Kriechen unter Dauerlast, Grund hinschreiben). Säule J2: PETG nur noch Platte_R, Platte_L, Z80, Motorkeile, Boden, Toleranzstreifen (ca. 220 g + 50 g Boden); Lagerschieber, Doppelrad, Bordscheibe, Hülsen → PLA.
- Säule J2: Gutachten 8/10, 29 STL in cad/export/stl/Saeule_J2/ (_nicht_drucken/: Boden, Uhrfeder_Kern).
- App «Roboter-Studio» (app/, docs/app/planung.md): M0–M6b fertig (Stand 06.12., siehe dort); offen M6c, M7 echter Arm, M8, M9.
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst fragen. Gestaltung nur aus Drehteil. Kabel J1: Schleifring. Sockel schwarz. PETG nur zwingend.
## Offen (Nutzer)
- **H3 messen** (KW11-Hebel ganz durchgedrückt, Rolle über Gehäusekante): muss ≤ ca. 6,2 mm sein, sonst Nockenweg 3,5 mm verkleinern.
- **PETG-Farbe Säule:** weiss (vorhanden, Plattenrand-Streifen weiss) oder schwarz kaufen (CHF 20, dunkle Linie). Sichtbar ist nur der Kragen von Platte R/L. Angebot: Fusion-Render beider Varianten (dabei prüfen, ob Boden sichtbar).
- Passprobe 6810 (Ring mit Magnettaschen jetzt druckbar), GT2 326 × 10, Blechschrauben 2,2×6,5, Gewindestift M3×8, Schleifring wählen, Bremse-Datenblatt, Motor 17HS24-2104D. Ab 16.12.: Octopus Pro F446, Pult.
## Nächster Schritt
Nutzer: H3 + PETG-Farbe melden, Passprobe 6810 drucken/messen → dann Grundplatte, Nabe, Spannring exportieren (basis_j1.py → montage_basis.py, Körper zählen). Säule: Toleranzstreifen + Doppelrad (jetzt PLA) drucken. Danach Schleifring-Halterung, Oberarm. App: M6c / Greif-Kollision.
## Dateien
cad/skripte/basis_j1.py, montage_basis.py; saeule_j2*.py. docs/basis-j1.md, docs/saeule-j2.md, docs/stuecklisten/, docs/messung-kw11.html. Fusion-Dokument «J2 Arm» (Komponenten Basis_J1, Saeule_J2 … per Skript).
