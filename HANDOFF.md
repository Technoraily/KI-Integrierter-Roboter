# HANDOFF – KI-Integrierter Roboterarm (Stand 10.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3: Gerüst fertig und geprüft** (oberarm_j3.py): Z72_J2_mit_Kabeldose + Gelenkscheibe R (2 × 608), Platten PETG 8 mm, Querjoch, Lagerschieber Z3, Motor, J3-Achse, Anschlag J3 M5 bei r 48 / 248° (−111/+136). Unterarm-Fuss nur Platzhalter (Dose r 40, Nut r 48).
- Kabel: Uhrfeder in der linken Gelenkscheibe (Band 16 × 3,6); Hub J2 309° (braucht 140), J3 379° (braucht 245).
- Endschalter J2/J3: KW11 als Öffner aussen an der festen Platte L, Rolle durch Fenster auf Nockenbahn r 55,5…60,5; frei bis +2°, gedrückt ab +3°.
- **10.12. erledigt:**
  - Kollision Endschalter J2 / Kabelkanal_Wange gelöst: untere Kanal-Lasche (und ihr Einsatz) von z 149 auf **z 130**.
  - **Säulenplatte L in saeule_j2.py umgebaut** (J2 war noch nicht gedruckt): Kabelschlitz, 2 Einsätze M3 für Kabelkern J2, Fenster + Wand Endschalter J2 (M2-Löcher als Tropfen), Kabelbinder-Öse r 22. Gemeinsame Masse/Werkzeuge neu in **kw11_kern_j2.py** (von saeule_j2.py und oberarm_j3.py geladen). Vorschlags-Komponente Aenderung_Saeule_Platte_L entfällt.
  - Kabelweg J2: Prüfkörper Kabel_Platzhalter_J2_Saeule vom Kanalende (x −46,5, z 178) zum Schlitz: frei (fest, J2-Schwenk), 5 mm zur Anschlagschraube, 8 mm zur echten Wangenschale. Bild cad/renders/saeule_platte_l_kabel_j2.png.
  - Prüfung erweitert (oberarm_j3_geruest_pruefung.py): fest gegen fest + Abstand zur Aussenhaut: alles frei.
  - Überhang/Körper: neue Datei oberarm_j3_ueberhang.py; alle 11 Oberarm-Druckteile 1 Körper, ohne Stützen (nur kurze Brücken, Tropfen). Säulenplatte L + Kanal ebenso.
  - STL Säule neu exportiert (nur Platte_L, Kabelkanal_Wange geändert, alle 1 Teil, im STL nachgezählt). Druckeinstellungen, Stückliste saeule-j2 (14 Einsätze, KW11, M2 × 12, Kabelbinder), docs nachgeführt.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
## Entscheidungen
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links; J2 noch nicht gedruckt, Platte L frei änderbar.
- Claude: Uhrfeder auch für J2 (Kern fest an Säulenplatte L) – im CAD umgesetzt, **Bestätigung Nutzer offen**.
- Claude: Endschalter axial; Kabel J2 vom Kanalende frei zum Schlitz, Zugentlastung mit Kabelbinder an mitgedruckter Öse.
## Offen
- Nutzer: Uhrfeder J2 bestätigen; Bestand KW11, M2 × 12 + Muttern, Kabelbinder 2,5 mm.
- Idee Nutzer 09.12. (kein Entscheid): Arm länger? Grob: +50 mm (Unterarm 240) geht ohne neue Teile (J2-Sicherheit ca. 1,5); 600 mm wie Arctos zu knapp. Vor Abschluss Oberarm mit Lastrechnung prüfen und Nutzer fragen.
- Testteil Uhrfeder (Kern, Dose, Band); Schale Oberarm mit Buckel; STL Oberarm, Gutachten R1, Stückliste oberarm-j3.md, Druckeinstellungen, Anleitung.
- USB im Band ungeprüft (flaches USB-Kabel vorschlagen). Bremse J3 nach Rücklauftest.
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Stückliste docs/stuecklisten/oberarm-j3.md (Vorlage pruefstand-j2.md, gegen oberarm_j3.py zählen), dann Gutachten R1 Oberarm (unabhängiger Agent).
## Dateien
cad/skripte/oberarm_j3.py, kw11_kern_j2.py, oberarm_j3_geruest_pruefung.py, oberarm_j3_ueberhang.py, saeule_j2.py; docs/oberarm-j3.md.
Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_schalen), oberarm_j3. Jeder execute_code-Aufruf hat eigenen Namensraum: saeule_j2 + schalen + stl in EINEM Aufruf; oberarm: `W2 = 0.0; W3 = 0.0; exec(...)`, Timeout 600.
