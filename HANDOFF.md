# HANDOFF – KI-Integrierter Roboterarm (Stand 09.12.2026 nachts; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3 (09.12.): Gerüst fertig und geprüft** (oberarm_j3.py): Z72_J2_mit_Kabeldose + Gelenkscheibe R (2 × 608, Stapel Platte–Kern–608–Rohr–608–Ring–Platte), Platten PETG 8 mm (links 3, rechts 4 M3 an Polstern r 55, hinten ausgeschnitten wegen Säulenwange bei J2 −52°), Querjoch, Lagerschieber Z3, Motor, J3-Achse, Anschlag J3 M5 r 50/295° (−111/+136), Unterarm-Fuss-Platzhalter (Dose r 41, Nut r 50).
- Kabel: Uhrfeder in linker Gelenkscheibe, Band aus Litzen 16 × 3,6 (3 Lagen); Hub praktisch J2 309° (braucht 140), J3 404° (braucht 245). Bandende in Kern-Tasche, Bündel durch Plattenschlitz; Austritt 90° durch Kerbe 12 breit ab r 48, aussen auf Platte L zu J3. Bild j2_kabeldose_erklaerung.png.
- Prüfung (oberarm_j3_geruest_pruefung.py): Stand ohne Überschneidung, J2 −52…+92 frei, J3: Anschlag greift zuerst (−112/+137), übrige Teile ab −113/+138.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
## Entscheidungen
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links.
- Claude: Uhrfeder auch für J2 (in Z72-Dose, Kern fest an Säulenplatte L) – **Nutzer muss noch zustimmen**.
## Offen
- **Frage an Nutzer (gestellt, Bild gesendet):** Säulenplatte L schon gedruckt? Vorschlag: 2 Einsätze M3 r 10 (115/295°) + Schlitz r 11,5…16,5 bei 205° ±27° (Komponente Aenderung_Saeule_Platte_L, liegt ganz im Vollmaterial). Danach saeule_j2.py ändern + Wangenkanal (endet z 178) verlängern.
- Testteil Uhrfeder; Endschalter J2/J3; Schale mit Buckel; Überhang/Körper, STL, Gutachten, Stückliste, Druckeinstellungen, Anleitung.
- USB im Band ungeprüft (flaches USB-Kabel vorschlagen).
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Endschalter J2/J3 in oberarm_j3.py, dann Überhang-/Körperprüfung der Druckteile, Stückliste, Gutachten R1.
## Dateien
cad/skripte/oberarm_j3.py, oberarm_j3_geruest_pruefung.py (vorher _bauraum/_pruefung); docs/oberarm-j3.md; Renders oberarm_j3_geruest_*.png, j2_kabeldose_erklaerung.png. Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2_bauraum gefaltet_mitte50, saeule_j2, schulter_v6, oberarm_j3.
