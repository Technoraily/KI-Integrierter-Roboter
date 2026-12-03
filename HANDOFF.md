# HANDOFF – KI-Integrierter Roboterarm (Stand 03.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, STL ausser Grundplatte/Nabe/Spannring/Schalterhalter). Motorplatte fest, Spannen über Motor (02.12.). Bauanleitung als Artefakt + PDF.
- **Schulter V6 freigegeben** (`schulter_v6_gestaltung.py`, Mechanik `saeule_j2_bauraum.py` VARIANTE `gefaltet_mitte50`): Motor quer in der Mitte (−104/149), Bremse in linker Wange (Platzhalter Ø 40 × 30), Riemen rechts; Doppelrad GT2 Z72 + 3M Z16 lose auf J2-Achse, Welle Z (−62,1/147,9) spannt 3M + 5M; GT2 326 / 3M 318 / 5M 410 (25 mm); 72:1, J2 −50°/+90°. Wangen y ±79.
- **Riemenschutz J2** freigegeben: dunkle Seitenscheiben (24-Eck, r 62,5, drehen mit Arm) + festes Band r 60,3–62 mit 2 Haltern. Vorgabe Oberarm: Fuss als Gabel, Mitte bis r 76 frei (sonst nur bis −42°). Steht in docs/design-vorgabe.md.
- **Gerüst begonnen** (`saeule_j2.py`, Prüfung `saeule_j2_pruefung_huelle.py`): Platten 8 mm (y ±35..43) mit J2-Achse Ø 8 durch beide Platten, Fenster Welle Z, Motor-Langlöcher, Bremsdurchgang; Boden mit Zapfen Ø 65. Nur 0,5-mm-Rand unten + 2 × 17 mm³ in der Schalenkerbe ausserhalb der Hülle.
- **Lochbild Säule↔Teller neu:** 4 × M5 bei (45, ±20), (−50, 20), (−60, −8) (03.12.; basis_j1.py + Docs nachgeführt; Bauanleitung Basis J1 noch NICHT).
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst Nutzer FRAGEN. Gestaltung nur aus Drehteil, nie an festen Unterbau (CLAUDE.md). Mechanik zuerst lösen, dann Schale.
- Wangen +2,5 mm für 8-mm-Platte; Achsen gehen durch beide Platten, Räder sitzen kurz daneben (Nutzer einverstanden).
- Planeten-/Harmonic-Getriebe an J2 zu schwach → Riemen bleibt. Zwei Motoren abgelehnt (zu teuer). Längerer Arm keine Lösung.
- J1 ±170°, Lager 6810ZZ/608ZZ, 3M 318, GT2 240 (Basis). Schalen mit Magneten 6×3.
- Bestand Nutzer: PLA grau/rot/weiss, PETG weiss nur Notfall, Magnete, M3-Einsätze, M5 8–20 mm.
## Offen
- Enge Stellen V6: Welle Z – GT2-Riemen 1,6 mm, Z80 – GT2-Ritzel Z20 1,0 mm (beim Gerüst grosszügiger machen).
- Riemenlängen GT2 326, 3M 318, 5M 410 im Handel prüfen; Bremse ohne Datenblatt.
- Basis: Teile bestellt 27.11.; Passprobe 6810 → Grundplatte/Nabe/Spannring exportieren; KW11 ausmessen → Schalterhalter; Rückmeldung neu gedruckte Motorplatte/Kasten.
- Steckerfeld/Kabelschlaufe ±170° in der Säule. Ab 16.12.: Octopus Pro F446, Pult, Not-Aus-Relais.
- Stufe C Schiene: Idee Nutzer Stromschiene mit Schleifkontakten statt Schleppkette (docs/offene-ideen.md).
## Nächster Schritt
Säule J2: Gerüst, Riemenschutz, Parkanschlag, Räder/Wellen, Kabel-Uhrfeder (Dose r 29–31, z 103,5–124,5, Ausgang −160°) und **Kabelweg als offene Rinne mit Klipsdeckel** (Boden + linke Wange, Bögen R 20) fertig. **Echte Schalen gebaut** (`saeule_j2_schalen.py`, nach saeule_j2.py ausführen): Wange R/L, Fuss, Rücken, PLA 2 mm, je 1 Körper, kollisionsfrei, in V6 (Ausnahme gewollt: Kerbe Rücken/Fuss bis z 128 gefüllt). Platten haben Kragen y ±35..37 (dunkler Streifen). Magnete 6×3: Wangen je 4 (Platte aussen), Fuss 4 + Riemenschutz 1 (Boden), Rücken 2 Boden + 2 Querjoch (Schalenmagnet ragt 1,4 mm in Jochtasche). Entscheid Nutzer 03.12.: Schräge oben hinten an beiden Wangen 2 mm nach aussen (EBENE_SCHIEBEN). M5 Säule–Teller (45,±20), (−50,20), (−60,−8); Spannring-Schrauben M3×12. Motor-Eckfase 3 mm angenommen (nachmessen). Bilder cad/renders/saeule_j2_schalen_*.png.
Weiter: Montageprüfung, Überhang (Schalen nur mit Stützen innen, begründen), Gutachten, Stückliste + Druckeinstellungen, STL; basis_j1.py in Fusion neu laufen lassen (Lochbild); Bauanleitung Basis J1 nachführen. Offen: Kabel J2→Oberarm + Endschalter J2 (mit Oberarm), 3M Z16 Testteil.
## Dateien
cad/skripte/saeule_j2.py, schulter_v6_gestaltung.py, saeule_j2_bauraum.py, saeule_j2_schalen.py, saeule_j2_pruefung_huelle.py, schulter_v5_pruefung.py (Prüfung, NAME_SCHULTER), basis_j1.py, arm_gestaltung_v4.py; docs/design-vorgabe.md, parameter.md; Fusion: gespeichertes Dokument mit Basis_J1, Arm_Gestaltung_V4, Schulter_V6, Saeule_J2, Bauraum (alles per Skript neu erzeugbar)
