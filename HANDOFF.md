# HANDOFF – KI-Integrierter Roboterarm (Stand 15.12.2026, abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Rücken und Fuss Säule J2 komplett neu** (`cad/skripte/saeule_j2_ruecken_fuss.py`, ersetzt den Teil in `saeule_j2_schalen.py`): V6-Profil gerade in y, Seiten eben, 2,5-mm-Fase oben, Wand 2 mm, Fenster als Kasten mit 45°-Dach nur in der Wandebene (über der echten Öffnung, Höhe begrenzt), Magnetzapfen r 5,8.
  - Rücken: Seiten offen, auf der Seite gedruckt, keine Stützen; Fenster unter Joch-Zapfen mit gerader Decke (Brücke 26 mm).
  - Fuss: Oberseite EINE Ebene (V6 bis x 39,9 verlängert, vorne 45°-Fase, Nase bis 3 mm höher; Oberarm über J2 −50…+90° ≥ 6 mm frei), flach auf der Oberseite gedruckt, keine Stützen.
  - Riemenschutz: Strebe x 28..38 auf der ebenen Fuss-Oberseite (FUSS_OBEN in saeule_j2.py) → neu drucken.
  - Boden: x −100,8..51,25, Mitte |y| 27,5, Magnete Fuss 3 / Rücken 1, Rastrille 0,35 × 1,8. Deckel Rinne: Schürzen 1,6, Nase 0,3 × 1,4, Enden achsparallel.
- Alle 5 STL in `cad/export/stl/Saeule_J2/` exportiert, Druckprüfung «OK» (Boden mit `--stuetzen`).
- **druckpruefung.py:** neu Grossflächen-Prüfung (eben), Schichtprüfung (Inseln = FEHLER, Kragarm/Brücke > 6 mm = HINWEIS, `--stuetzen`), Voxelkanten-Rauschen nur Hinweis. Regel in CLAUDE.md.
- Gutachten Runde 1: Rücken 6, Fuss 5, Boden 8, Deckel 9 → alles korrigiert; **Runde 2 lief** (Protokoll `docs/reviews/2026-12-15-saeule-j2-ruecken-fuss-druckbarkeit.md`).
## Entscheidungen
- 15.12. Nutzer: Grosse Aussenflächen immer ganz eben, darauf drucken (alle Teile). Rücken/Fuss Seiten gerade + Fase oben. Fuss «ganz eben» auf der Oberseite, Nase höher als V6 ok, Riemenschutz neu drucken ok.
## Offen
- Bambu-Projekt `Schale_J2 Alles sortiert.3mf`: Boden, Deckel_Rinne_Boden, Riemenschutz, Schale_Fuss, Schale_Ruecken «Lage anders» → im Slicer neu laden (Nutzer), dann `projekt_3mf_abgleich.py` bis «OK».
- Ältere STL der Säule (Bordscheibe, Kabelkanal + Deckel, Lagerschieber, Motorkeile, Doppelrad) melden in der verschärften Prüfung alte Befunde (dünne Wand/Splitter) → einzeln ansehen, ob echt.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke, Bestand.
## Nächster Schritt
Ergebnis Gutachten Runde 2 einarbeiten; Nutzer lädt die 5 Teile in Bambu neu; danach ältere Befunde prüfen.
## Dateien
cad/skripte/saeule_j2_ruecken_fuss.py, saeule_j2.py, druckpruefung.py, projekt_3mf_abgleich.py; cad/export/stl/Saeule_J2/Druckeinstellungen.md; docs/stuecklisten/saeule-j2.md.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2, saeule_j2_ruecken_fuss in EINEM execute_code (timeout_s 600, `EXPORT_RF`/`EXPORT_ZIEL`), Lauf ca. 3 min (läuft im Hintergrund weiter).
