# HANDOFF – KI-Integrierter Roboterarm (Stand 15.12.2026, Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Rücken und Fuss Säule J2 neu und druckbar** (`cad/skripte/saeule_j2_ruecken_fuss.py`, ersetzt den Teil in `saeule_j2_schalen.py`), Gutachten Runde 2: gesamt 8/10 (Fuss 9, Rücken 8, Riemenschutz 8, Boden 8, Deckel 9), Protokoll `docs/reviews/2026-12-15-saeule-j2-ruecken-fuss-druckbarkeit.md`.
  - Fuss: Oberseite EINE Ebene (vorne 45°-Fase), flach darauf gedruckt, ohne Stützen; Oberarm über J2 −50…+90° ≥ 6 mm frei.
  - Rücken: offenes Profil, auf der Seite gedruckt (2-mm-Rand + Brim 5 mm) – **Nutzer hat entschieden: so lassen** (auf der Rückseite bräuchte er 101-mm-Brücke/Stützen).
  - Riemenschutz neu (Strebe auf ebener Fuss-Oberseite, Magnettasche als Tropfen) → neu drucken. Boden/Deckel Rinne angepasst.
- 5 STL exportiert, Druckprüfung «OK» (Boden mit `--stuetzen`). Bambu-Projekt `Schale_J2 Alles sortiert.3mf` nachgeführt (Netze getauscht, Fuss/Rücken druckbar markiert, Stützen aus, Rücken Brim 5), Abgleich «OK», Nutzer: sliced richtig.
- **druckpruefung.py:** Grossflächen eben, Schichtprüfung (Inseln/Kragarm), Voxelkanten nur Hinweis. **Selbsttest `cad/skripte/test_flachflaechen.py`** (Testplatten + Wangen J2 als Negativbeispiel) → «ALLE TESTS OK».
- **CLAUDE.md:** neuer Ablauf für Druckteile (Drucklage zuerst, nie «fertig» vor allen Prüfungen, Ursache statt Flicken, Selbsttest).
## Entscheidungen
- 15.12.: Grosse Aussenflächen immer ganz eben, darauf drucken. Fuss flach auf Oberseite, Nase bis 3 mm höher ok, Riemenschutz neu drucken ok. Rücken auf der Seite lassen.
## Offen
- Nutzer druckt: zuerst Fuss (prüft Magnettaschen Ø 6,2 und Sitz), dann Rest. Ungeprüft: Rastrille Boden 0,35 mm, Magnethaltekraft, Durchhang Brücke Rücken (nur Optik), Boden-Vorschau Stützen in Zentrierring-Rille.
- Gedruckte Wangen-Schalen J2: nicht eben (58 cm² bis 5,4°) + Insel 18 mm – nur neu bauen, wenn Nutzer will.
- Ältere STL (Bordscheibe, Kabelkanal + Deckel, Lagerschieber, Motorkeile, Doppelrad, Wangen-Platten 1,0-mm-Stellen) melden Befunde in der verschärften Prüfung → einzeln ansehen, ob echt.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke, Bestand.
## Nächster Schritt
Rückmeldung vom Fuss-Druck abwarten; sonst ältere Befunde der Säulenteile prüfen.
## Dateien
cad/skripte/saeule_j2_ruecken_fuss.py, saeule_j2.py, druckpruefung.py, test_flachflaechen.py, projekt_3mf_abgleich.py; cad/export/stl/Saeule_J2/ (Druckeinstellungen.md, Schale_J2 Alles sortiert.3mf); docs/stuecklisten/saeule-j2.md.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2, saeule_j2_ruecken_fuss in EINEM execute_code (timeout_s 600, `EXPORT_RF`/`EXPORT_ZIEL`), Lauf ca. 2–3 min. Bei leerem Fusion zuerst Design-Dokument anlegen.
