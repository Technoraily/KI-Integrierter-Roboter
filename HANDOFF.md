# HANDOFF – KI-Integrierter Roboterarm (Stand 10.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3: Gerüst geprüft, Gutachten R1 6/10 eingearbeitet, Runde 2 läuft** (docs/reviews/2026-12-10-oberarm-j3.md).
  - K1: Kabelkern J2 nicht mehr verschraubt, sondern 2 Zylinderstifte 3 × 8 in die Säulenplatte L (Loch Ø 3,2 × 3); Paket (Z72, Scheibe R, 2 × 608, Rohr, Kern) wird ausserhalb montiert und 1,5 mm rechts versetzt von oben eingesetzt (als Bewegung geprüft, frei). Parkanschlag M5 und KW11 J2 erst danach. Scheibe R ausserhalb anziehen (später kein Zugang).
  - K2 Polsterschrauben r 53,5; W1 Lippe an der Dose; W2 2 Kabelbinder-Ösen Oberarm-Platte L; W3 Distanzringe 1,8/2,0/2,2; W4 Passlöcher Ø 3,2; W6 Montagefolge in oberarm-j3.md und saeule-j2.md; Nockenbahn r 55…61.
  - Nach Umbau: alles frei, Schalter frei bis +2° / gedrückt ab +3°, 11 Druckteile 1 Körper stützfrei; Säulen-STL neu (Platte_L).
- Säulenplatte L in saeule_j2.py (Schlitz, Stiftlöcher Kern J2, Fenster + Wand KW11 J2, Öse); gemeinsame Masse in kw11_kern_j2.py.
- **Unterarm 240 mm (Entscheid Nutzer 10.12.)**: Reichweite 500 mm; parameter.py, parameter.md, App-Profil, Testdaten (gen_last.py neu), App-Tests 97/97.
- Stückliste docs/stuecklisten/oberarm-j3.md erstellt und nach Gutachten nachgeführt.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
## Entscheidungen
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links.
- 10.12. Nutzer: Uhrfeder J2 ok (Kern fest an Säulenplatte L); Unterarm 240 mm.
- Claude: Kern J2 auf Stiften statt Schrauben (Montage von oben).
## Offen
- **Nutzer (Gutachten W5):** Z72, Gelenkscheibe R, Platte L in PLA statt PETG (nur Platte R PETG wegen Motorwärme)?
- Gutachten R2 abwarten, Befunde einarbeiten (max. 3 Runden, ab 8 fertig).
- Kabelweg Motor J3 + Endschalter J3; App 3D-Modell/Kollisionsboxen noch Unterarm 190.
- Testteil Uhrfeder (Kern, Dose, Band 486/586 mm, Schlitz für 37 Litzen); Schale Oberarm mit Buckel; STL Oberarm, Druckeinstellungen, Anleitung.
- Bestand erfragen: KW11, M2 × 12 + Muttern, Kabelbinder, Zylinderstifte 3 × 8, O-Ringe 5 × 2, 608, Einsätze, Motor 17CS04A.
- USB im Band ungeprüft. Bremse J3 nach Rücklauftest.
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Gutachten R2 Oberarm auswerten und einarbeiten; dann STL Oberarm + Druckeinstellungen, Testteil Uhrfeder.
## Dateien
cad/skripte/oberarm_j3.py, kw11_kern_j2.py, oberarm_j3_geruest_pruefung.py, oberarm_j3_ueberhang.py, saeule_j2.py; docs/oberarm-j3.md, docs/reviews/2026-12-10-oberarm-j3.md.
Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_schalen), oberarm_j3. Jeder execute_code-Aufruf hat eigenen Namensraum: saeule_j2 + schalen + stl in EINEM Aufruf; oberarm: `W2 = 0.0; W3 = 0.0; exec(...)`, Timeout 600.
