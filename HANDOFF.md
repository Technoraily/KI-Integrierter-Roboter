# HANDOFF – KI-Integrierter Roboterarm (Stand 03.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, STL ausser Grundplatte/Nabe/Spannring/Schalterhalter). Motorplatte fest, Spannen über Motor (02.12.). Bauanleitung als Artefakt + PDF.
- **Schulter V6 freigegeben** (`schulter_v6_gestaltung.py`, Mechanik `saeule_j2_bauraum.py` VARIANTE `gefaltet_mitte50`): Motor quer in der Mitte (−104/149), Bremse in linker Wange (Platzhalter Ø 40 × 30), Riemen rechts; Doppelrad GT2 Z72 + 3M Z16 lose auf J2-Achse, Welle Z (−62,1/147,9) spannt 3M + 5M; GT2 326 / 3M 318 / 5M 410 (25 mm); 72:1, J2 −50°/+90°. Wangen y ±79.
- **Riemenschutz J2** freigegeben: dunkle Seitenscheiben (24-Eck, r 62,5, drehen mit Arm) + festes Band r 60,3–62 mit 2 Haltern. Vorgabe Oberarm: Fuss als Gabel, Mitte bis r 76 frei (sonst nur bis −42°). Steht in docs/design-vorgabe.md.
- **Gerüst begonnen** (`saeule_j2.py`, Prüfung `saeule_j2_pruefung_huelle.py`): Platten 8 mm (y ±35..43) mit J2-Achse Ø 8 durch beide Platten, Fenster Welle Z, Motor-Langlöcher, Bremsdurchgang; Boden mit Zapfen Ø 65. Nur 0,5-mm-Rand unten + 2 × 17 mm³ in der Schalenkerbe ausserhalb der Hülle.
- **Lochbild Säule↔Teller neu:** 4 × M5 bei (45, ±20) / (−50, ±20) (basis_j1.py + Docs nachgeführt; Bauanleitung Basis J1 noch NICHT).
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
Gerüst Säule J2, Punkte 1–6 zusammen (Nutzer: «Mach alles das was zusammen gehört»): Lagerschieber Welle Z (608, Stellschraube je Seite), Sitz J2-Achse (lang, evtl. Ø 10), Motorhalter, Bremshalter, Querverbindungen, Platten↔Boden verschrauben. Danach Riemenschutz als echtes Teil, Parkanschlag −45° (TPU), Doppelrad/Räder, echte Schalen mit Magneten, Kabelweg; dann Montage, Körper zählen, Überhang, Gutachten, Stückliste; Bauanleitung Basis J1 aufs neue Lochbild.
## Dateien
cad/skripte/saeule_j2.py, schulter_v6_gestaltung.py, saeule_j2_bauraum.py, saeule_j2_pruefung_huelle.py, schulter_v5_pruefung.py (Prüfung, NAME_SCHULTER), basis_j1.py, arm_gestaltung_v4.py; docs/design-vorgabe.md, parameter.md; Fusion: gespeichertes Dokument mit Basis_J1, Arm_Gestaltung_V4, Schulter_V6, Saeule_J2, Bauraum (alles per Skript neu erzeugbar)
