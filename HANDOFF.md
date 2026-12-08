# HANDOFF – KI-Integrierter Roboterarm (Stand 08.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis J1 V2.2** (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Bauanleitung claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs, Stand 08.12.). Alle Kaufteile da. **Alle STL exportiert**; neu: Grundplatte, Nabe_Drehteller, Spannring, Distanzring_oben (2,0).
- **Passprobe 6810 bestanden:** Sitz Ø 65,2, Zapfen Ø 50,25. 3M-16-Ritzel (29 lang) eingearbeitet und im CAD geprüft (nur die gewollten Überschneidungen).
- Gemessen: H3 = 6,0 ok; GT2-20 Gesamt 19 / Nabe 7 passt; Welle auf 72 gekürzt. Schalter auf Halter: Seite ohne Sechsecke, Lasche oben → Rolle unten links.
- Säule J2: Gutachten 8/10, STL in cad/export/stl/Saeule_J2/. PETG nur Platte_R/L, Z80, Motorkeile, Boden, Toleranzstreifen.
- Arduino Uno (kein CH340): **GRBL 1.1h geflasht**, Z-Motor mit 24 V läuft ($102=3200, $112=60, $122=0.5; 480 U/min war viel zu schnell). Sonst Werkswerte.
- App «Roboter-Studio» (app/, docs/app/planung.md): M0–M6b fertig; offen M6c, M7, M8, M9.
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst fragen. Gestaltung nur aus Drehteil. Kabel J1: Schleifring. Sockel schwarz. PETG nur zwingend.
## Offen
- D-Flächen der Welle: GT2 Mitte 42,5 mm vom unteren Ende; 3M-Nabe 28–39 mm, durchs Gewindeloch anzeichnen.
- Nutzer: 4 neue Teile drucken (Druckeinstellungen.md im STL-Ordner; **Stützen aus**, sonst setzt Bambu Bäume an die Nabe; Nabe jetzt 4 Wände, 20 %); PETG-Farbe Säule (weiss oder schwarz CHF 20). Kabelfenster der Grundplatte: 24-mm-Brücke, Durchhang nach dem Druck ansehen.
- Säule: GT2 326 × 10, Blechschrauben 2,2×6,5, Gewindestift M3×8, Schleifring wählen, Bremse-Datenblatt, Motor 17HS24-2104D.
- Einkauf: ab 16.12. Octopus Pro F446 + Pult; **nächste Bestellung: C14-Einbaubuchse mit Sicherungshalter und Netzschalter** (Ausschnitt EG-Gehäuse dann anpassen).
## Nächster Schritt
Rückmeldung zum Druck Grundplatte/Nabe abwarten, Basis montieren. Konstruktion: Schleifring-Halterung, Oberarm.
## Dateien
cad/skripte/basis_j1.py, montage_basis.py; saeule_j2*.py. docs/basis-j1.md, docs/saeule-j2.md, docs/stuecklisten/. Fusion: Basis_J1/Saeule_J2 entstehen per Skript (am 08.12. in einem ungespeicherten «Untitled» gebaut; muss nicht gespeichert werden, basis_j1.py erzeugt alles neu).
