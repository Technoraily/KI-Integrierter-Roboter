# HANDOFF – KI-Integrierter Roboterarm (Stand 02.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Optik in der Formsprache des Arctos-Arms (eigenes Design, keine Arctos-Dateien/Masse). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- Gestaltung V4 akzeptiert (cad/skripte/arm_gestaltung_v4.py, FUSS = "B"). J2-Endstufe 5M 18:72 mit 25-mm-Riemen, Scheibe Ø 115.
- **Basis mit J1 V2.2** (cad/skripte/basis_j1.py, Montageprüfung montage_basis.py, Gutachten 8/10: docs/reviews/2026-11-26-basis-j1.md; docs/basis-j1.md; Stückliste docs/stuecklisten/basis-j1.md). Masse dem Nutzer erklärt: Reichweite 450 mm ab J1-Achse, Teller ca. Ø 144, Gehäuseloch Ø 88 nur für das Nabenrohr.
- 02.12. **Motorplatte-Fix:** STL hatte 3 Körper (Langlöcher y ±52 schnitten mit Magnet-Aussparung und Fase 2 Streifen ab). Neu: Platte fest (4 runde Löcher y ±50,5), Spannen über den Motor in Langlöchern (3,5 vor / 5,5 zurück), alle Stege >= 3,6 mm, Kasten mit kleinen Böcken (60°-Keil) für die Einsätze. Platte + Kasten je 1 Körper, Montageprüfung ok. Nutzer druckt beide neu, **Stützen AUS**. Neue Regel in CLAUDE.md: vor jedem Export Körper zählen.
- **Bauanleitung Basis J1:** Klick-Anleitung als privates Claude-Artefakt (Link im Claude-Gedächtnis), dazu PDF docs/bauanleitung/Bauanleitung_Basis_J1.pdf. Bilder: cad/skripte/anleitung_basis_bilder.py (Fusion), Text/PDF: docs/bauanleitung/quellen/basis_j1/pdf_erzeugen.py. Nutzer will Anleitungen als Artefakt zum Klicken, **ohne Animationen**, nicht als PDF.
- STL exportiert (cad/export/stl/Basis_J1/, Druckeinstellungen.md), ausser Grundplatte, Nabe, Spannring (nach Passprobe 6810) und Schalterhalter (nach Ausmessen KW11).
## Entscheidungen
- J1 ±170°, kein Schleifring, Anschlag ±173°, Referenz Halbmond-Flanke bei 0°, Motorstrom J1 1,0 A. Lager 6810ZZ/608ZZ, O-Ring OD 52 × 1,5, 3M 318 mm, GT2 240 mm.
- GT2 (Stufe 1) wird über den Motor in Langlöchern gespannt, Motorplatte fest (02.12.).
- Schalen mit Magneten 6×3; Holzplatte mit Schraubzwingen am Regal (sonst kippt der Arm).
- Bambu-Profil des Nutzers stützt freie Keile ab 55° nicht (getestet); Nutzer hatte Stützen (Baum auto) an, «Brücken nicht stützen» ist bei ihm aus.
- Bestand Nutzer: PLA grau/rot/weiss, PETG weiss nur Notfall, 120 Magnete, M3-Einsätze, M5 8–20 mm, Schraubzwingen.
## Offen
- Rückmeldung zu neu gedruckter Motorplatte und Motorkasten.
- Frage an Nutzer: alte PDF-Anleitung behalten oder löschen? Acrobat hing (RGBA-Bilder); Prozesse auf Wunsch beendet, Ursache in Acrobat unklar.
- Basis-Teile bestellt 27.11., Lieferung offen. Passprobe 6810 drucken/melden → Grundplatte/Nabe/Spannring exportieren; KW11 ausmessen → Schalterhalter; danach Bilder, PDF, Artefakt nachführen.
- Steckerfeld mit der Säule (Platzhalter ragt 0,4 mm in den +y-Auflagekeil, Montageprüfung meldet 9 mm³); Kabelschlaufe ±170° in der Säule.
- J1-Test mit ESP32 + Shield (FluidNC, Vref ca. 1,41 V, Endschalter NC an GPIO). Ab 16.12.: Octopus Pro F446 und Pult-Teile, Relais-Schaltung Not-Aus.
- Früher offen: Gutachten 3.9 Runde 3, Rücklauf ohne Netzteil, Rücklauf J3, Aufprallenergie, 70er-GT2-Scheibe J3.
## Nächster Schritt
Säule mit Schulter J2 konstruieren (Antrieb Variante B, Bremse hinter Motor, Feder-Bauraum, Parkanschlag), auf die Schnittstelle 120 mm / Ø 65 der Basis.
## Dateien
cad/skripte/basis_j1.py, montage_basis.py, anleitung_basis_bilder.py, arm_gestaltung_v4.py; docs/basis-j1.md, docs/stuecklisten/basis-j1.md, cad/export/stl/Basis_J1/Druckeinstellungen.md; Fusion: aktives Dokument mit Komponenten Basis_J1 und Arm_Gestaltung_V4 (per Skript neu erzeugbar)
