# HANDOFF – KI-Integrierter Roboterarm (Stand 14.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Schalen Säule J2 in Reparatur – NOCH NICHT DRUCKEN/BESTELLEN** (Nutzer hatte Wange R bei JLC3DP 9600 Resin hochgeladen: «thin walls»).
  - Neu `cad/skripte/druckpruefung.py` (ohne Fusion, numpy/scipy/matplotlib): Körper, Stäbe/Splitter (Querschnitte), Wanddicke per Strahl (< 1,2 mm), nicht stützbarer Überhang, 8 Ansichten als PNG. Am Testkörper geeicht (Stab, 0,6-Rippe, Keil gefunden; saubere Kiste ohne Befund). Ab jetzt Pflicht vor jeder STL (CLAUDE.md).
  - In `saeule_j2_schalen.py` behoben: Wangenboden 0,4 → 2 mm (Schnitt über J1-Teller z 104), Kerbenfüllung (nur noch Stab-Gerippe) entfernt, Seitenwand Rücken/Fuss als exakt ebenes 2-mm-Band an der Fuge zur Wange (|y| 34,7..36,7), Abschlusswand am Plattenausschnitt, `teil_frei()` (Freischnitt nur bis 1,6 mm unter Haut, sonst «Fenster»). Trim-Stufe (`saeule_j2_schalen_trim.py`, TRIM_AN=False) war falsch und ist aus.
  - Befund: Riemenschutz, Ritzel, Riemen 5M, Motor, Bremse, Boden ragen planmässig DURCH die V6-Hülle → an den Fensterrändern bleiben Keile bis 0,05 mm (Rücken ca. 39 cm² dünn, Fuss ca. 8 cm²). Wangen fast sauber (Reste 0,9–1,15 mm, einige 5-mm²-Stellen 0,33).
  - Ein Versuch «Fenster mit festem Rand» machte es schlimmer (Fuss 4 Körper) → zurückgenommen.
  - Angefangen, nicht getestet: `cad/skripte/stl_mindestwand.py` (STL voxeln 0,15 mm, morphologisch öffnen mit Kugel 1,25 mm, Marching Cubes; scikit-image installiert). Nutzer hat den ersten Lauf abgebrochen (musste in die Schule), nicht abgelehnt.
  - STL im Ordner = aktueller Stand (Rücken neu in Lage «-x», flache Rückseite unten, 91 mm hoch). `Schale_J2 Alles sortiert.3mf` (ungetrackt, gehört Nutzer) hat noch ÄLTERE Schalennetze; Wangen dort richtig gelegt (offene Seite unten, Bambu-Überhangwarnung weg), Rücken gedreht. Nach der Reparatur neu bauen (Skript %TEMP%\s3\build2.py, nicht im Repo).
- **Druckwerte 14.12. vereinheitlicht:** Standard 3 Wände, 4/4, 15 % Gyroid; tragend 4 Wände, 25 %.
- **Bambu-MCP** im User-Scope (A1 per WLAN, nur lesen getestet, KEIN LAN-Only).
- Oberarm J3 Gerüst 8/10, STL in cad/export/stl/Oberarm_J3/. Testteil Uhrfeder gezeichnet (zuerst drucken). Basis J1 fertig, J1 läuft am Gerät (software/j1_einfach.html).
- Boden Säule J2 neu 13.12. (Kabelloch Ø 30). Schleifring entfällt (Verdrilltest offen).
- Master-Pult und J2-Warenkorb siehe docs/stuecklisten/pult.md, saeule-j2.md (nichts bezahlt; Kauf 16.12. durch Nutzer).
## Entscheidungen
- 14.12. Nutzer: Druckwerte sparsam; Schalen nur weiss PLA; Fehler sollen vor dem Druck gefunden werden («nicht mehrmals drucken»).
- 14.12. Claude: Kerbe zwischen Rücken und Fuss bleibt offener Schlitz (~6 mm).
- 12.12. ESP32 steuert Pult. 10.12. Uhrfeder J2, Unterarm 240 mm. 09.12. Variante A 156 mm, 72:1.
## Offen
- Schalen: Fensterränder sauber (Weg A: stl_mindestwand.py testen, Volumenverlust < ~3 %, Magnettaschen Ø 6,2 prüfen, Prüfung «OK», Bilder ansehen; Weg B: Fenster als gerade Durchbrüche senkrecht zur Fläche konstruieren). Bei Weg A gilt CAD ≠ STL – dokumentieren.
- Boden: Stützfläche 1739 mm² bei z 4 mm (mehr als «4 Leisten» in Druckeinstellungen.md) prüfen.
- Nutzer: Testteil Uhrfeder drucken, Nabe + Anschlagring, Not-Aus Block 2 messen, J1-Flanke messen, Bestand (KW11, M3, Passscheiben, Fett).
## Nächster Schritt
Schalen fertig reparieren (siehe Offen, zuerst Rücken), alle 4 durch druckpruefung.py mit «OK», Bilder prüfen, 3mf neu bauen, Druckeinstellungen.md/Stückliste nachführen, dem Nutzer Bilder zeigen. Erst dann drucken/bestellen.
## Dateien
cad/skripte/saeule_j2_schalen.py, saeule_j2_stl.py, druckpruefung.py, stl_mindestwand.py; cad/export/stl/Saeule_J2/Druckeinstellungen.md.
Fusion (Untitled, Assembly): basis_j1, arm_gestaltung_v4, saeule_j2, saeule_j2_schalen in EINEM execute_code (timeout_s 600, Pfadvariable `_SK`, nicht `S`); Lauf ca. 75–120 s.
