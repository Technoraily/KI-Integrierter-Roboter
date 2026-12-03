# HANDOFF – KI-Integrierter Roboterarm (Stand 03.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, STL ausser Grundplatte/Nabe/Spannring/Schalterhalter). Neues Lochbild Säule (45,±20),(−50,20),(−60,−8) jetzt auch in Fusion, Bildern, PDF und Artefakt-Anleitung; Spannring-Schrauben später M3×12 (Uhrfederkern).
- **Säule J2 konstruiert und geprüft** (docs/saeule-j2.md, Stückliste docs/stuecklisten/saeule-j2.md, 20 STL in Drucklage cad/export/stl/Saeule_J2/ + Druckeinstellungen.md): Form V6, Gerüst (Platten PETG, Boden PLA + eingeklebter Zentrierring Ø 65), Lagerschieber Welle Z, Doppelrad (2×688 + Gleitbuchse SF-1 0810 wegen Kippmoment), Riemenschutz, Parkanschlag, Kabel-Uhrfeder + Rinne/Wangenkanal mit Klipsdeckel, 4 Schalen mit 34 Magneten.
- Prüfungen 03.12.: Kollision ok, Montagewege ok (Platte R+Motor senkrecht, Platte L seitlich, Welle Z rechts, J2-Achse links, M5 von oben VOR Welle Z), Überhang (saeule_j2_ueberhang.py) ok, Stützen nur Schalen innen + 4 Bodenleisten (begründet), STL je 1 Körper, Lastrechnung in saeule-j2.md.
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst Nutzer FRAGEN. Gestaltung nur aus Drehteil (CLAUDE.md). Mechanik zuerst, dann Schale.
- Wangen +2,5 mm (8-mm-Platte); Schräge oben hinten 2 mm flacher; Achsen durch beide Platten; Kabel J1 als Uhrfeder; Kabelweg offene Rinne mit Klipsdeckel.
- Riemen bleibt (Planeten/Harmonic zu schwach), kein zweiter Motor, Arm nicht länger.
- PETG (grau/schwarz, neue Rolle) nur wo nötig (Motorwärme, Bremse, Dauerzug): Platten, Schieber, Räder, Hülsen (~210 g).
## Offen
- **Gutachten Säule J2 Runde 1 abgebrochen (Limit)**: neu starten → docs/reviews/2026-12-03-saeule-j2.md, Befunde einarbeiten (max. 3 Runden). Vorher nicht drucken ausser Testteil Doppelrad.
- Entscheide 03.12.: PETG grau/schwarz kaufen (alle PETG-Teile); da: GT2 Z20 (vom Prüfstand), 608 (2), M3×16 Sechskant, Gewindestift M3×6 (passt, sitzt 1 mm versenkt).
- Bremse ohne Datenblatt (kein Halter); GT2 326 im Handel?; 5M-Ritzel nach Lieferung messen (Hülsen); Motor Eckfase/hintere Welle messen.
- Vorgaben Oberarm: Seitenscheiben einzeln anschraubbar (Riemenschutz vorher über Scheibe Z72), Gabel innen bis r 76 frei, Bogennut Parkanschlag, Kabelübergabe, Endschalter J2.
- Basis: Passprobe 6810 → Grundplatte/Nabe/Spannring exportieren; KW11 ausmessen. Ab 16.12.: Octopus Pro F446, Pult. Stufe C: Stromschiene (docs/offene-ideen.md).
## Nächster Schritt
Gutachten Säule J2 (unabhängiger Agent, nur Dateien lesen, kein Fusion) laufen lassen und einarbeiten; danach Oberarm J2/J3 konstruieren.
## Dateien
cad/skripte/saeule_j2.py → saeule_j2_schalen.py → saeule_j2_ueberhang.py → saeule_j2_stl.py (nach basis_j1.py/arm_gestaltung_v4.py); schulter_v6_gestaltung.py, saeule_j2_bauraum.py; anleitung_basis_bilder.py; docs/saeule-j2.md, design-vorgabe.md, parameter.md. Fusion: Dokument mit Basis_J1, Schulter_V6, Saeule_J2, Saeule_J2_Schalen (per Skript erzeugbar). Artefakt Bauanleitung Basis J1: claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs
