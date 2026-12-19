# HANDOFF – KI-Integrierter Roboterarm (Stand 19.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Wellen-Zeichnungen für den Maschinisten fertig** in `docs/zeichnungen/` (A3 2:1 und A4 1:1; Drucker kann vermutlich kein A3): `Wellen_J2.pdf` (J2-Achse 128, Welle Z 124; Prüfblatt 1:1), `Welle_J3_Achse.pdf` (133, rund, ohne Fläche).
- Welle Z3 (Oberarm) = Welle Z: Blatt RA-J2-002, **2 Stück** (auf dem Blatt steht noch Stückzahl 1).
- **Die Wellen (150/200, vorhanden, vermutlich gehärtet) sind noch NICHT gekürzt.**
- `oberarm_j3.py`: J3-Achse jetzt eigenes Teil 133 mm (vorher Kopie der J2-Achse unter altem Namen); in Fusion noch nicht ausgeführt.
- AliExpress-Warenkorb komplett (16.12., 41 Artikel, Säule J2 + Pult). Nutzer setzt Häkchen und bestellt selbst. Liste: `docs/stuecklisten/pult.md`.
- Ritzel HTD-5M 18 Z 25 mm: kein Choice → JN Hardware. SF-1 0810 20 Stk. gratis. Bremse erst mit Doppelwellen-Motor.
- Kabelkanal Wange + Deckel neu (Gutachten 8/10). Bambu-Projekt `Schale_J2 Alles sortiert.3mf`: **Kabelkanal muss der Nutzer neu laden**.
- **Bauanleitung J2 als Artefakt** (19.12., privat): https://claude.ai/artifact/1gxuNck1goMiMSZqbHDBpY; Quelle `docs/bauanleitung/quellen/saeule_j2/`, Bilder neu: `cad/skripte/anleitung_j2_bilder.py` (leeres Fusion-Dokument), dann `anleitung_j2_jpg.py`.
- 19.12.: **Gedruckte Platten R/L ohne die 4 Fuss-Löcher** (CAD-Fehler: Verschmelzen füllte sie). Nutzer bohrt selbst Ø 4,0 × 6 nach `docs/zeichnungen/Bohrplan_Fuss_J2.pdf`, noch nicht gemacht; Halt der Einsätze im gebohrten Loch ungetestet. Skript korrigiert (mit Loch-Kontrolle), `Platte_R/L.stl` neu. 50 J2-Lochstellen geprüft, nur diese 4 fehlten (J3, Basis, Schalen nicht geprüft).
- **Vor einem Neudruck der Platten:** `.3mf` hat noch die alten Netze; `druckpruefung.py` meldet bei beiden Platten Stäbe/dünne Wand (alt wie neu), ungeklärt.
## Entscheidungen
- 19.12.: J2-Achse bleibt 128, J3-Achse 133, sonst nichts ändern.
- 16.12.: Pult-Schrauben nennt der Nutzer erst beim Konstruieren; Kabel nur 2-adrig rot/schwarz; JST-XH erst mit Octopus. Innenteile PLA weiss. 15.12.: Grosse Aussenflächen eben.
## Offen
- Nutzer prüft Bestand Aderendhülsen 0,5 mm².
- Nach Lieferung: Knopf MF-B01 (Madenschraube?), Ritzel messen (Nabe/Borde → Hülsen 1.6), OLED-Lochmass (wohl M2), C14 mit Sicherung?
- Nutzer will später JST-XH-Pins umstecken; Belegung vor dem Anschliessen prüfen.
- Toleranzstreifen PETG: nur D-Loch und 2 Einsätze nötig, Ergebnis offen.
- Kabelkanal: beim ersten Druck Rastung prüfen (W1–W3). Nutzer druckt Fuss zuerst.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke. Octopus Pro später.
## Nächster Schritt (ZUERST in der neuen Session)
Nutzer fragen: Fuss-Löcher gebohrt, halten die Einsätze (M3-Schraube kräftig anziehen)? Dann: bestellt? Wellen beim Maschinisten? Danach Pult ins CAD (vorher Schrauben erfragen) oder Druckteile J2 weiter – Nutzer entscheiden lassen.
## Dateien
docs/zeichnungen/; cad/skripte/zeichnung_wellen_j2.py, zeichnung_welle_j3.py, saeule_j2.py, oberarm_j3.py, druckpruefung.py; docs/stuecklisten/pult.md, saeule-j2.md, oberarm-j3.md; cad/export/stl/Saeule_J2/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_ruecken_fuss) in EINEM execute_code (timeout 600). Globals bleiben NICHT erhalten.
