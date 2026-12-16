# HANDOFF – KI-Integrierter Roboterarm (Stand 16.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **16.12.: Farbe** – alle bisher «PLA grau» Teile (Säule J2 innen, Oberarm J3 innen) jetzt **PLA weiss** (Nutzer hat am meisten Weiss). Nachgeführt in Druckeinstellungen Säule/Oberarm, Stücklisten Säule J2 + Oberarm J3, Druckliste. Oberarm-Teile «PLA schwarz» (Z72, Gelenkscheibe, Platte L) bleiben schwarz.
- **16.12.: Ältere Säulen-STL nachgeprüft.** Echt nur Kabelkanal Wange + Deckel → neu (Laschen 3 mm höher, Rastrille 0,4 × 1,8, Nase 0,45 × 1,4 mit Stufe), Druckprüfung OK, keine Kollision, Gutachten R2 8/10. Rest = Messfehler oder gewollt (Protokoll `docs/reviews/2026-12-16-kabelkanal-wange-j2.md`).
- **druckpruefung.py:** 1,20 mm nicht mehr gemeldet, 1-Voxel-Splitter am Kreisrand = Hinweis. Selbsttest «ALLE TESTS OK».
- **projekt_3mf_abgleich.py:** vergleicht jetzt auch Punkte (drehungsunabhängig), erkennt kleine Formänderungen.
- Bambu-Projekt `Schale_J2 Alles sortiert.3mf`: Deckel ersetzt; **Kabelkanal muss der Nutzer neu laden** (3 mm höher, «Lage anders»).
- 15.12.: Rücken/Fuss Säule J2 neu und druckbar (Gutachten 8/10), Flächenprüfung in druckpruefung.py.
## Entscheidungen
- 16.12.: Innenteile PLA weiss statt grau/schwarz. Lagerbord Lagerschieber 1,0 und Z16-Wand 0,9–1,0 bleiben (kein Platz / bekannt).
- 15.12.: Grosse Aussenflächen eben; Rücken auf der Seite gedruckt.
## Offen
- AliExpress-Warenkorb günstiger machen (Choice-Versand): Chrome-Erweiterung war nicht verbunden → Nutzer verbindet; Änderungen erst nach Zustimmung.
- Kabelkanal: beim ersten Druck Rastung prüfen (R2-Wünsche W1–W3 im Protokoll).
- Nutzer druckt: Fuss zuerst (Magnettaschen Ø 6,2), dann Rest. Ungeprüft: Rastrille Boden, Magnethaltekraft, Brücke Rücken.
- Wangen-Schalen J2 (gedruckt) nicht eben – nur neu bauen, wenn Nutzer will.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke, Bestand.
## Nächster Schritt
AliExpress-Warenkorb, sobald Chrome verbunden; sonst Rückmeldung Fuss-Druck.
## Dateien
cad/skripte/saeule_j2.py (Kabelkanal ca. Z. 586–606), saeule_j2_ruecken_fuss.py, druckpruefung.py, test_flachflaechen.py, projekt_3mf_abgleich.py; cad/export/stl/Saeule_J2/ (Druckeinstellungen.md, .3mf); docs/stuecklisten/saeule-j2.md.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_ruecken_fuss) in EINEM execute_code (timeout 600, ca. 30–100 s). Globals bleiben zwischen Aufrufen NICHT erhalten.
