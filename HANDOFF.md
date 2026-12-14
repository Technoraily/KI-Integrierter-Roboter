# HANDOFF – KI-Integrierter Roboterarm (Stand 14.12.2026, spät; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Säule J2 druckbereit** im Bambu-Projekt `cad/export/stl/Saeule_J2/Schale_J2 Alles sortiert.3mf`: Platten 1–2 PETG weiss, 3 PLA blaugrau, 4 PLA schwarz, 5 Wange L, 6 Wange R. **Rücken und Fuss dort ausgeschaltet (printable=0) – noch NICHT drucken.** STL von Rücken/Fuss im Export-Ordner sind noch die alten (fehlerhaften).
- **Rücken/Fuss, Arbeit am Skript `saeule_j2_schalen.py` (committet, NICHT exportiert):**
  - Fenster als gerade Kästen mit 45°-Dach in Druckrichtung (+x), nahe Fenster zusammengefasst, an offenen Rändern durchgezogen, knapp vor Wänden bis in die Wand verlängert (`teil_frei` → `KAESTEN`, `kaesten_schneiden`).
  - Fugen zu Wangen/Fuss als Ebenen/Kasten statt `dick()`; Fuss-Öffnung hinten mit 45°-Kante.
  - **Fehlersuche mit Zwischenstufen** (`STUFEN` setzen → `_stufe()` legt nach jedem Schritt eine Kopie ab; Export + `druckpruefung.py` je Stufe). Ergebnis: schon Hülle−Innen hatte Klingen an 2 Stellen (Rücken-Front x -42..-40/z 124–130; Fuss-Unterkantenfasen 14°) → **Randleisten** eingebaut (nach `SCHALEN =`).
  - **Skriptfehler behoben:** `r_env` war nach dem Aushöhlen die Schale statt der Hülle → Seitenwand, Abschlusswand und die 2 Boden-Magnetzapfen des Rückens fehlten, Wandzone/Fenster rechneten mit falscher Form. Jetzt überall `env_r`.
  - Letzter Lauf mit Randleisten + env_r-Fix wurde **abgebrochen** (Feierabend) → noch ungeprüft.
- **druckpruefung.py:** dünne Wand zählt nur noch bei fast parallelen Flächen (KEIL_MAX 25°); vorher Fehlalarme an jeder schrägen Kante (Grund für das «im Kreis»). Alte Wange mit 0-mm-Wand wird weiter erkannt. Grosse Netze mit Voxel-Variante. `stl_mindestwand.py` verworfen.
- Bambu (Lauf vor Randleisten): Rücken ohne Stützen ohne Warnung; Fuss 4 kleine «floating regions» an Seitenwand-Streifen y ±34–37 hinten.
## Entscheidungen
- 14.12. Nutzer: Idee 1 (gerade Fenster, keine Überhänge), dann Randleiste; Netz-Reparatur verworfen. PETG weiss.
- 14.12. Claude: Achse J2 128 mm; Kerbe Rücken/Fuss offener Schlitz; Fehlersuche nur über Zwischenstufen, nicht raten.
## Offen
- Stufenlauf wiederholen (STUFEN-Dict, Export nach scratchpad, je Stufe prüfen). Erwartung: Stufe 0 ohne Befund; die Plattenfreischnitte (Zeilen ~149/150, `prisma_xz(einziehen2(um_platte…))` + `dick(Platte)`) erzeugen die echten Stäbe/2–3 Körper → dort gerade schneiden.
- Danach: STL exportieren (saeule_j2_stl.py), druckpruefung «OK» + Bilder, Bambu-Slice, .3mf nachführen (Rücken neu hinlegen, printable=1), Druckeinstellungen.md/Stückliste.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke, Bestand.
## Nächster Schritt
Claude: Stufenlauf mit Randleisten/env_r-Fix, dann Plattenfreischnitte gerade machen bis «OK». Nutzer kann Platten 1–6 schon drucken.
## Dateien
cad/skripte/saeule_j2_schalen.py, saeule_j2.py, saeule_j2_stl.py, druckpruefung.py, projekt_3mf_abgleich.py; cad/export/stl/Saeule_J2/Druckeinstellungen.md.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2, saeule_j2_schalen (+ saeule_j2_stl) in EINEM execute_code (timeout_s 600, `_SK`); Lauf 2–7 min, läuft im Hintergrund weiter. Komponente «_Stufen» in Fusion ist nur Fehlersuche.
