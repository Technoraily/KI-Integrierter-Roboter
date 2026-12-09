# HANDOFF – KI-Integrierter Roboterarm (Stand 09.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3: Gerüst fertig und geprüft** (oberarm_j3.py):
  - Z72_J2_mit_Kabeldose + Gelenkscheibe R (2 × 608; Stapel Platte–Kern–608–Rohr–608–Ring–Platte), Platten PETG 8 mm (links 3, rechts 4 M3 an Polstern r 55, hinten ausgeschnitten wegen Säulenwange bei J2 −52°), Querjoch, Lagerschieber Z3, Motor, J3-Achse.
  - Anschlag J3: M5 + Gummiring bei r 48 / **248°** (neu, vorher 295°), −111/+136. Unterarm-Fuss-Platzhalter: Dose r **40**, Nut r 48 (43…53).
- Kabel: Uhrfeder in der linken Gelenkscheibe, Band aus Litzen 16 × 3,6 (3 Lagen); Hub praktisch J2 309° (braucht 140), J3 379° (braucht 245). Bild j2_kabeldose_erklaerung.png.
- **Endschalter J2/J3 (neu, Entwurf):** KW11 als Öffner aussen an der festen Platte L, Rolle durch ein Fenster auf eine Nockenbahn (r 55,5…60,5) in der linken Fläche der drehenden Scheibe. Hoch y −34,3 = gedrückt (> 0°), Mulde y −30,5 = frei, Rampe 9°. Wand 3,6 mm mit der Platte gedruckt, 2 × M2 × 12.
  - Funktionen in oberarm_j3.py: kw11(), schalter_fenster(), schalter_wand(), nocke() über fuss(nocke_=…). J3-Rolle bei 280° (Oberarm-Rahmen), J2-Rolle bei 235° (Säulenrahmen, im Vorschlag Aenderung_Saeule_Platte_L: Werkzeug + Zusatz_Schalterwand_J2).
  - Prüfung: J2 und J3 frei bis +2°, gedrückt ab +3°; Stand ohne Überschneidung; J3-Anschlag greift zuerst (−112/+137); alle Teile 1 Körper.
  - **Problem J2:** KW11 und Wand überschneiden den **Kabelkanal_Wange** der Säule (35 / 86 mm³). Der Kanal (saeule_j2.py Z. 572ff, Ebene x −46,5, endet z 178, Laschen M3 bei (−50,3/172) und (−36/149)) läuft genau bei 210…235° r 58…62 hoch. Die Prüfung vergleicht fest gegen fest noch nicht (nur von Hand geprüft).
  - In der V6-Wangenschale (Vollkörper-Platzhalter) liegen Schalter J2 ganz innen; Abstand zur Haut noch nicht gemessen.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
## Entscheidungen
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links.
- Claude: Uhrfeder auch für J2 (Kern fest an Säulenplatte L) – **Nutzer muss noch zustimmen**.
- Claude: Endschalter axial (radial ging nicht: Unterarm-Schwenk, Welle Z3, Säulenplatte fehlt vorn).
- 09.12. Nutzer: HANDOFF.md darf jetzt **40 Zeilen** haben (CLAUDE.md angepasst).
## Offen
- **Antwort Nutzer 09.12.: von J2 ist noch nichts gedruckt (nur J1)** → Säulenplatte L frei änderbar: 2 Einsätze M3 r 10 (115/295°), Schlitz r 11,5…16,5 bei 205° ±27°, Fenster + Wand Endschalter J2 direkt in saeule_j2.py einbauen, STL neu.
- Endschalter J2 gegen Kabelkanal: Kanal verlegen (muss sowieso bis zum Schlitz verlängert werden) oder Schalter verschieben (255° hat nur 48 % Platte). Prüfung um «fest gegen fest» (Schalter/Wand gegen Säule) und Abstand zur Schalenhaut erweitern.
- Testteil Uhrfeder; Schale mit Buckel; Überhang/Körper, STL, Gutachten R1, Stückliste (inkl. KW11, M2 × 12, Muttern), Druckeinstellungen, Anleitung.
- Idee Nutzer 09.12. (kein Entscheid): Arm länger? Grob geschätzt: +50 mm (z.B. Unterarm 240) geht ohne neue Teile (J2-Sicherheit ca. 1,5), 600 mm wie Arctos zu knapp (ca. 1,25, J2 bräuchte mehr Untersetzung). Vor dem Abschluss des Oberarms mit der Lastrechnung prüfen und den Nutzer fragen.
- USB im Band ungeprüft (flaches USB-Kabel vorschlagen).
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Kollision Endschalter J2 / Kabelkanal_Wange lösen, dann Überhang-/Körperprüfung der Druckteile, Stückliste, Gutachten R1.
## Dateien
cad/skripte/oberarm_j3.py, oberarm_j3_geruest_pruefung.py, saeule_j2.py; docs/oberarm-j3.md; Renders oberarm_j3_geruest_*.png, oberarm_j3_endschalter_j2/j3.png, j2_kabeldose_erklaerung.png.
Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2_bauraum gefaltet_mitte50, saeule_j2, schulter_v6, oberarm_j3. Start oberarm_j3.py: `W2 = 0.0; W3 = 0.0; exec(...)`, Timeout 600; Hilfsfunktionen in eigenem Aufruf: Kopf von saeule_j2_bauraum.py bis "NAME_SAEULE =" ausführen.
