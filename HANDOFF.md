# HANDOFF – KI-Integrierter Roboterarm (Stand 14.12.2026, 21 Uhr; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Säule J2 druckbereit im Bambu-Projekt** `cad/export/stl/Saeule_J2/Schale_J2 Alles sortiert.3mf` (7 Platten, alle mit Bambu-CLI über MCP fehlerfrei gesliced). Platten 1–2 PETG **weiss** (Entscheid 14.12., keine schwarze Rolle), 3 PLA blaugrau, 4 PLA schwarz, 5 Wange L, 6 Wange R, 7 «Fertig».
- **Wangen R/L repariert (14.12.):** Ursache der offenen Seite beim Slicen: im .3mf steckte das alte Netz (0-mm-Wand). Neu `cad/skripte/projekt_3mf_abgleich.py` (vergleicht .3mf mit STL, ersetzt veraltete Netze, Lage bleibt) – Pflicht nach jedem STL-Export (CLAUDE.md). Plattenfreischnitt und Bremsenfreischnitt jetzt nur bis D_RAND 1,3 mm unter die Haut; Platten R/L dafür an der Kante um je 12 mm³ zurückgeschnitten (alte Körper in Fusion als *_alt_vor_Trim ausgeblendet, deleteMe riss andere Körper mit). Achse J2 1 mm kürzer (128 mm), Wand über der Tasche Ø 18 jetzt ca. 1,9 mm.
- Druckprüfung Wangen: nur noch Befunde an spitzen Ecken (Vorderkante, Rand) – im Querschnitt nachgemessen 2 mm Wand, Fehlalarm der Prüfung. Platten: Befunde (spitze Ecken an Halbkreis-Ausschnitten, Schalterwand-Stege 1,8 × 4,5) waren schon vorher gleich, druckbar.
- **Rücken und Fuss weiter in Reparatur – NICHT drucken** (im .3mf «printable=0» auf Platte 5; Fuss-STL 3 Körper, Rücken Keile/Stäbe an Fenstern; Rücken im .3mf noch altes Netz, Lage anders).
- Nutzer hatte das .3mf um 20:38 aus offenem Bambu-Fenster wieder mit alten Netzen gespeichert → muss Projekt schliessen OHNE Speichern und neu öffnen.
- PETG weiss überall (Säule + Oberarm Platte_R), Bedarf ca. 350 g; im AMS ist kein PETG geladen.
- Oberarm J3 Gerüst 8/10. Basis J1 fertig, läuft. Bambu-MCP im User-Scope (A1 WLAN).
## Entscheidungen
- 14.12. Nutzer: PETG weiss statt schwarz; Druckwerte sparsam; Schalen weiss PLA; Fehler vor dem Druck finden.
- 14.12. Claude: Achse J2 128 mm; Kerbe Rücken/Fuss bleibt offener Schlitz.
## Offen
- Rücken/Fuss: Fensterränder sauber (Weg A stl_mindestwand.py oder Weg B gerade Durchbrüche), Fuss 1 Körper, dann .3mf (Rücken neu hinlegen).
- druckpruefung.py: spitze Ecken nicht als «Stab» melden (Fehlalarme Wangen/Platten).
- Boden: Stützfläche 1739 mm² prüfen. Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke, Bestand.
## Nächster Schritt
Nutzer druckt Platten 1–4 und 6/5 (Wangen). Claude: Rücken und Fuss reparieren, prüfen, ins .3mf.
## Dateien
cad/skripte/saeule_j2_schalen.py, saeule_j2.py, saeule_j2_stl.py, druckpruefung.py, projekt_3mf_abgleich.py; cad/export/stl/Saeule_J2/Druckeinstellungen.md.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2, saeule_j2_schalen (+ saeule_j2_stl) in EINEM execute_code (timeout_s 600, `_SK`); Lauf ca. 3–5 min, läuft im Hintergrund weiter.
