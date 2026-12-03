# HANDOFF – KI-Integrierter Roboterarm (Stand 03.12.2026 Feierabend spät; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, Bauanleitung Artefakt claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs + PDF, neues Lochbild Säule drin).
- **Säule J2** (docs/saeule-j2.md, Stückliste, 20 STL + Toleranzstreifen_PETG in cad/export/stl/Saeule_J2/): **Gutachten R1 5/10**, Befunde eingearbeitet (Abschnitt «Änderungen nach Gutachten Runde 1»): Köpfe als Körper geprüft und versenkt, Motor nur 2 Schrauben vorne (hintere lagen hinter Plattenrand), Motorweg 0…−2, Doppelrad ohne Aussenborde, Schieber +2 mm, Bock 10 mm (M3×20), Joch-Laschen 12 mm, Boden PETG, Rückenschale 3 mm Luft um Motor, Anlaufscheibe, neue Montage 15 Schritte. Alles 1 Körper, kollisionsfrei, STL neu exportiert.
- **Gutachten R2 lief beim Feierabend noch** (Hintergrund-Agent) → Ergebnis wird an docs/reviews/2026-12-03-saeule-j2.md als «## Runde 2» angehängt; falls dort fehlt: R2 neu starten.
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst Nutzer FRAGEN. Gestaltung nur aus Drehteil (CLAUDE.md). Mechanik zuerst.
- **Kabel J1: Schleifring statt Uhrfeder** (Entscheid 03.12., Uhrfeder reicht nur ±97°). Uhrfeder_Kern NICHT drucken.
- PETG grau/schwarz (neue Rolle) für Platten, Schieber, Räder, Hülsen, Boden, Testteil (~290 g). Vorhanden: 608, GT2 Z20 (Prüfstand), Gewindestift M3×6, M3×16 Sechskant (zu kurz, M3×20 nötig).
- W2 (3M/5M auf einer Welle) ohne Spannrolle: Feinabgleich über die 2 Schieber.
## Offen
- Nutzer sucht **Schleifring**: Kapsel, Körper ≤ Ø26 × 100 (im Hohlzapfen Ø30, Fenster unten z 5,5–16, Zapfen oben z 87), Flansch ≤ Ø55, ≥36 Kreise à 2 A, möglichst USB 2.0 → dann Halterung + Dose umbauen.
- GT2 326 im Handel?; Bremse ohne Datenblatt; 5M-Ritzel messen; Motor Eckfase/hintere Welle, vordere Welle ≤21 mm kürzen.
- Hintere Motor-Flanschecke: Plattenmaterial knapp (Rand x ≈ −117…−122) – Gutachter R2 bewertet.
- Vorgaben Oberarm: Seitenscheiben einzeln anschraubbar, Riemenschutz als Paket, Gabel innen bis r 76 frei, Bogennut Parkanschlag, Kabelübergabe, Endschalter J2 vor Anschlag (Referenzfahrt reduziert).
- Basis: Passprobe 6810; KW11 ausmessen. Ab 16.12.: Octopus Pro F446, Pult. Stufe C: Stromschiene.
## Nächster Schritt
Gutachten R2 lesen und einarbeiten (max. Runde 3); Schleifring-Modell vom Nutzer → Halterung. Erst danach drucken (zuerst Toleranzstreifen PETG + Doppelrad) und bestellen.
## Dateien
cad/skripte/saeule_j2.py → saeule_j2_schalen.py → saeule_j2_ueberhang.py → saeule_j2_stl.py; saeule_j2_testteile.py; schulter_v6_gestaltung.py, saeule_j2_bauraum.py; docs/saeule-j2.md, stuecklisten/saeule-j2.md, reviews/2026-12-03-saeule-j2.md. Fusion: Basis_J1, Schulter_V6, Saeule_J2, Saeule_J2_Schalen, Testteil_PETG (per Skript erzeugbar).
