# HANDOFF – KI-Integrierter Roboterarm (Stand 08.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis J1 V2.2** (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Bauanleitung claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs). Alle Kaufteile da und geprüft. Alle STL aus dem Ordner Basis_J1 sind gedruckt; fehlen als STL: **Grundplatte, Nabe_Drehteller, Spannring**.
- **Passprobe 6810:** Sitz Ø 65,2 ok. Zapfen Ø 49,9 viel zu lose (kam als 49,55) → welle 50,25; neue Zapfenprobe exportiert, Nutzer druckt. Probefehler (Magnet-Buckel im Sitz, Zapfen 2 mm zu hoch) behoben.
- Gemessen: H3 = 6,0 ok; GT2-20 Gesamt 19 / Nabe 7 passt; Welle auf 72 gekürzt. Schalter auf Halter: Seite ohne Sechsecke, Lasche oben → Rolle unten links.
- Säule J2: Gutachten 8/10, STL in cad/export/stl/Saeule_J2/. PETG nur Platte_R/L, Z80, Motorkeile, Boden, Toleranzstreifen.
- Arduino Uno (kein CH340): **GRBL 1.1h geflasht**, Z-Motor mit 24 V läuft ($102=3200, $112=60, $122=0.5; 480 U/min war viel zu schnell). Sonst Werkswerte.
- App «Roboter-Studio» (app/, docs/app/planung.md): M0–M6b fertig; offen M6c, M7, M8, M9.
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst fragen. Gestaltung nur aus Drehteil. Kabel J1: Schleifring. Sockel schwarz. PETG nur zwingend.
## Offen
- **3M-16-Ritzel aus J2 ist länger (29) als im CAD (ca. 20).** Lösung nur auf Papier, **in CAD prüfen:** Ritzel Nabe oben, Distanzring_unten bleibt, GT2-80 0,5 höher, Distanzring_oben 2,5→2,0 schleifen, 3M-Zähne der Nabe 1,7 tiefer (Z3 17,8–33,8, NABE z0 ca. 15,3). D-Flächen der Welle neu festlegen. Nutzer: noch nicht schleifen/feilen.
- Nutzer: neue Zapfenprobe testen (Einsätze, Lager, Spannring), Magnete im Probering; PETG-Farbe Säule (weiss oder schwarz CHF 20).
- Säule: GT2 326 × 10, Blechschrauben 2,2×6,5, Gewindestift M3×8, Schleifring wählen, Bremse-Datenblatt, Motor 17HS24-2104D.
- Einkauf: ab 16.12. Octopus Pro F446 + Pult; **nächste Bestellung: C14-Einbaubuchse mit Sicherungshalter und Netzschalter** (Ausschnitt EG-Gehäuse dann anpassen).
## Nächster Schritt
3M-Ritzel-Lösung in Fusion prüfen und ins Skript übernehmen; nach bestandener Zapfenprobe Grundplatte, Nabe, Spannring exportieren (basis_j1.py → montage_basis.py, Körper zählen, Überhang prüfen). Danach Schleifring-Halterung, Oberarm.
## Dateien
cad/skripte/basis_j1.py, montage_basis.py; saeule_j2*.py. docs/basis-j1.md, docs/saeule-j2.md, docs/stuecklisten/. Fusion: Basis_J1/Saeule_J2 entstehen per Skript (Dokument «J2 Arm»; am 08.12. war «J1 base Stand» offen, unverändert).
