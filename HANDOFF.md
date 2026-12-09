# HANDOFF – KI-Integrierter Roboterarm (Stand 09.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3 (09.12.): Bauraum fertig, Entscheide Nutzer:** Variante A (Platten ±35…43 wie Säule, gleiche Teile wie J2, 72:1, Ellbogen 156 mm), J3 −110…+135 (Software/App angepasst, Tests grün), Motor-Buckel hinten (Motor a 100,7 / d −59,7), Welle Z3 a 120,1 / d −14,1, Kabel J3 als Uhrfeder-Dose links. Doku docs/oberarm-j3.md.
- Prüfung: J2-Schwenk −50…+90 frei; J3 frei −114…+137 (Berührung −115 Motor, +138 5M-Riemen). Lastrechnung J2 Sicherheit 1,7, J3 2,4.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu (61°-Schräge, kein Überhang) – Nutzer druckt neu.
- Not-Aus Block 1 eingebaut, Block 2 → A0-Reset (ungetestet). App «Roboter-Studio» M0–M6b fertig.
## Entscheidungen
- J3 gefaltet wie J2; Unterarm-Fuss = Gabel, Mitte frei bis r 76, Seitenscheiben ±14,5…33 r 62,5, Hülle nahe J3 ≤ r 40 (s 70)/r 36 (s 170), kein Rucksack hinter J3.
- Oberarm-Fuss J2: Seitenscheiben innen (±14,5…33) mit 2 × 608 (Armlager), Platten erst ab r 50 (vorn) / r 55 (hinten) um J2, verschraubt im freien Sektor vorn.
## Offen
- Oberarm-Teile konstruieren: Z72 J2 + Seitenscheiben + Bogennut Parkanschlag, Platten, Lagerschieber Z3, Motorflansch, Querverbindungen, Endanschläge J3, Endschalter J2/J3, Kabelübergabe J2, Uhrfeder-Dose J3, Schale mit Buckel; dann Gutachten, Stückliste, STL.
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen (≥ 20,5 mm), Not-Aus Block 2 messen, Sperrholz 400×300×18 kaufen.
## Nächster Schritt
oberarm_j3.py: Oberarm-Fuss J2 (Z72 mit Armlagern, Seitenscheiben, Verbindung zu den Platten) und Platten mit Lagerschieber/Motor.
## Dateien
cad/skripte/oberarm_j3_bauraum.py, oberarm_j3_pruefung.py, bild_oberarm_j3_bauraum.py, bild_j3_bereich.py; docs/oberarm-j3.md. Fusion (Untitled): basis_j1, saeule_j2, schulter_v6, saeule_j2_bauraum gefaltet_mitte50, oberarm_j3_bauraum.
