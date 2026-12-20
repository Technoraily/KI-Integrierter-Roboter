# HANDOFF – KI-Integrierter Roboterarm (Stand 20.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- Nutzer baut jetzt die Säule J2. Zentrierring-Frage geklärt: Ring kommt in die Nut unten am **Säulenboden** (nie lose in den Teller, fällt aufs Lager): `docs/bauanleitung/zentrierring.md` + Bild. Spannring der Basis ist montiert.
- Am gedruckten Boden ist ca. 1 cm der rechten Kabelrinnen-Wand am Loch abgebrochen: weiterverwenden, Kante schleifen.
- **Z72 J2 (Trommel) fertig:** Gutachten 8/10 (`docs/reviews/2026-12-20-z72-j2.md`), druckpruefung OK, Projekt `Oberarm_J3/Trommel_J2_mit_Uhrfedertest.3mf` (Platte 3 = Uhrfeder-Test; `Trommel_J2.3mf` hat Bambu am 20.12. mit altem Stand überschrieben); Schlitzkanten entgraten. **Uhrfeder-Schnelltest J2 bestanden** (20.12., 1 Ladekabel 59 statt 49 cm: 17/15 Striche, Soll 5) und **J3 bestanden** (10 Striche je Seite, Soll 9; Mitte vorher versetzt = beim Einbau Band auf Gelenkmitte ausrichten). Anleitung (privat): https://claude.ai/artifact/HQG5rFQrvuuWedmPT5Kzmm. Reibung, 37 Litzen, echtes Band ungeprüft. Projekt 20.12. nachgeführt (Netze, Abgleich OK). **Alle Druckteile neu 3 Wände/15 % Gyroid** (Entscheid Nutzer 20.12., auch tragende; ungetestet): nach erstem Lasttest Einsätze/Lagerspiel prüfen.
- **Rückenschale:** Nutzer findet sie unpassend. Entwurf `Saeule_J2/Schale_Ruecken_v2.stl` (Skript `saeule_j2_ruecken_v2.py`, druckpruefung OK, ohne Gutachten/Montageweg-Prüfung), optisch kaum besser -> nicht drucken. Wirklich passend nur, wenn Wangen + Rücken gemeinsam neu (Motorecke ragt über Wangenlinie).
- Wellen-Zeichnungen für den Maschinisten fertig (`docs/zeichnungen/`); Wellen noch NICHT gekürzt.
- AliExpress-Warenkorb komplett (`docs/stuecklisten/pult.md`), Nutzer bestellt selbst.
- Bauanleitung J2 (privates Artefakt): https://claude.ai/artifact/1gxuNck1goMiMSZqbHDBpY
- 20.12. Liste abgearbeitet: Zentrierring-Text, Pult-Lochprobe (`cad/export/stl/Pult/`) + Frontplatten-Entwurf `docs/bilder/pult_layout.png`, Säulen-Projekt nachgeführt, Bauanleitung Oberarm (privat, https://claude.ai/artifact/EiDfMxCzk39rWihHccMMhD), J3-Fuss-Haut behoben.
- **Bedienpult konstruiert** (20.12.): Gutachten 8/10 (`docs/reviews/2026-12-20-pult-konstruktion.md`), Anzeigefenster danach angefast. Projekt `cad/export/stl/Pult/Pult.3mf` (8 Platten, Pausen zum Filamentwechsel; `cad/skripte/pult_3mf.py`), ca. 14,5 h / 453 g. Nichts gedruckt.
## Entscheidungen
- 20.12. Pult: 250 × 160 mm, Schrift erhaben, Farbfelder als eigene Platten, Taster Referenz/Speichern/Pause/Start. Kein Greifer-Knopf (Frage offen).
- 20.12.: J1 ohne Schleifring und ohne Uhrfeder, Kabel bleiben lose und verdrehen sich (ältere «Schleifring»-Stellen überholt). Uhrfeder nur J2/J3.
- 19.12.: J2-Achse 128, J3-Achse 133. 16.12.: Pult-Schrauben nennt der Nutzer beim Konstruieren; Kabel 2-adrig rot/schwarz. 15.12.: Grosse Aussenflächen eben.
## Offen
- 4 Fuss-Löcher der gedruckten Platten R/L bohren (`docs/zeichnungen/Bohrplan_Fuss_J2.pdf`, CAD-Fehler), Halt der Einsätze testen.
- Wellen J3: Blatt RA-J2-002 braucht 2 Stück.
- Nach Lieferung: Knopf MF-B01, Ritzel messen, OLED-Lochmass, C14 mit Sicherung?, Aderendhülsen 0,5 mm², JST-XH-Belegung prüfen.
- Druckprüfung findet auf 0 auslaufende Keile nicht. Säulenplatten R/L fallen durch (spitze Ecken, Ring 0,95 mm in R): vor einem Neudruck bereinigen. `Kabelkanal_Wange` im Bambu-Projekt neu laden (Lage anders).
- Toleranzstreifen PETG; Kabelkanal-Rastung beim ersten Druck; Uhrfeder mit echtem 37-adrigem Band (Reibung, Tasche), Not-Aus Block 2, J1-Flanke.
## Nächster Schritt
- Z72 J2 + Gelenkscheibe R drucken (Platte 1 in `Trommel_J2_mit_Uhrfedertest.3mf`, Projekt neu öffnen; Bambu hatte den alten Stand zurückgespeichert, 20.12. abends korrigiert: vor dem Druck Abgleich prüfen); Schlitzkanten entgraten.
- Pult: Platte 1 (Lochprobe) und Platte 2 (Lesetest) drucken, passende Spalten melden -> Lochmasse in `pult.py`; gelbes PLA kaufen, AMS lite?
- Später: ESP32-/Platinenhalter nach Messen. Rücken J2 zurückgestellt. Roboter-Studio: nur Debug-.exe (braucht `npm run tauri dev`), Release-Bau angeboten.

## Dateien
cad/skripte/pult.py, saeule_j2.py, saeule_j2_ruecken_fuss.py, saeule_j2_ruecken_v2.py, oberarm_j3.py, druckpruefung.py; cad/export/stl/Saeule_J2/, Oberarm_J3/, Pult/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ schalen, ruecken_fuss) in EINEM execute_code (timeout 600); Namensraum per `builtins._j2ns` behalten.
