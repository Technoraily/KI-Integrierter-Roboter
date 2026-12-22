# HANDOFF – KI-Integrierter Roboterarm (Stand 22.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17), später auf 1000-mm-Schiene. Hobbyarm, Nachbau ohne Fummelei.
## Stand
- **Säule J2:** Nutzer baut sie gerade. Zentrierring gehört in die Nut unten am Säulenboden, nie lose in den Teller (`docs/bauanleitung/zentrierring.md`). Kabelrinnen-Wand am gedruckten Boden ca. 1 cm abgebrochen: weiterverwenden, Kante schleifen.
- **Z72 J2 (Trommel):** druckbereit, Gutachten 8/10. Projekt `Oberarm_J3/Trommel_J2_mit_Uhrfedertest.3mf` (nicht `Trommel_J2.3mf`, dort alter Stand).
- **Uhrfeder-Test** J2 und J3 mit Ersatzkabel bestanden. Beim Einbau J3 das Band auf die Gelenkmitte ausrichten.
- **Bedienpult:** konstruiert, Gutachten 8/10, nichts gedruckt. `cad/export/stl/Pult/Pult.3mf` (8 Platten, Pausen zum Filamentwechsel, ca. 14,5 h / 453 g).
- **Rückenschale J2:** zurückgestellt, Entwurf v2 nicht drucken. Passt nur, wenn Wangen und Rücken gemeinsam neu entstehen (Motorecke ragt über die Wangenlinie).
- Wellen-Zeichnungen fertig (`docs/zeichnungen/`), Wellen noch nicht gekürzt. AliExpress-Warenkorb komplett (`docs/stuecklisten/pult.md`), Nutzer bestellt selbst.
- Bauanleitungen (privat): J2 https://claude.ai/artifact/1gxuNck1goMiMSZqbHDBpY, Oberarm https://claude.ai/artifact/EiDfMxCzk39rWihHccMMhD, Uhrfeder https://claude.ai/artifact/HQG5rFQrvuuWedmPT5Kzmm
- **Unterarm (22.12.):** Fuss J3 (`unterarm_fuss_j3.py`) und Seitenplatten (`unterarm_platten.py`) konstruiert, Gutachten R2 8/10. **Fuss (Z72 J3 + Gelenkscheibe J3 R) druckbereit, Platten warten aufs Gehäuse J4.** Stückliste `unterarm.md`. Getriebe J4 (`unterarm_gehaeuse_j4.py`): 2 Gehäuse, Rad Z64, Zapfen, 2 Exzenter sowie Pendelanschlag ±184° mit KW11 (Klick +180,75°) konstruiert, kollisionsfrei, druckgeprüft; **Gutachten R2 8/10, mit den Platten druckbar**. Auftrag: `docs/arbeitsauftrag-unterarm.md`.
- **Vorderer Unterarm J5 (22.12.):** `unterarm_vorn_j5.py`, 10 STL in `Unterarm_J5/`. Gutachten R1 5/10, danach neu aufgebaut (Motor mittig, Lasche mit Fuss, D-Welle spannt), **R2 8/10; Rad Z60 und Gabeln erst nach der Hand drucken**. Anschlag ±111,5°, Klick 110°. Schnittstelle Hand: Sechskantkegel SW 16, 8° je Seite (y 31..45), M5 × 35 mit 1 Nm, Schultern 1 mm Luft, links Lager 6806, Anschlagstift M5 bei r 29.
- **App (22.12.):** Achstest J1 am Gerät bestanden: Referenzfahrt, Stopp ±168° (5° vor den Anschlägen), Drehrichtung, Schrittprüfung −0,045° (ohne Last). Treiber auf 1/8 Mikroschritt, `$102` = 88,889. Anschlagschutz abschaltbar (`docs/grbl-j1.md`). **M7 «Ausführen» gebaut:** J1 fährt das Programm, J2–J6 nur im 3D-Bild. Rust-, Vitest- und Oberflächentests bestanden, Programm aber nur am nachgebildeten Arduino gefahren, **am Gerät noch nie**.
## Entscheidungen
- 22.12.: J4 = 14,4:1 (GT2 20:72 Riemen 200, 3M 16:64 Riemen 219), Motor hinten links (TH4 195°). Doppelrad der Säule nochmals verwenden. **Nutzlast bleibt 1 kg** (Entscheid Nutzer), J2 dabei 1,38-fach mit echten Unterarm-Massen (Grenze 1,35 in `lastrechnung.py`): Hand leicht halten.
- 22.12.: CLAUDE.md und Gedächtnis gestrafft, Regeln stehen nur noch in CLAUDE.md.
- 20.12.: Alle Druckteile 3 Wände / 15 % Gyroid, auch tragende (ungetestet). Pult 250 × 160 mm, Schrift erhaben, Farbfelder als eigene Platten, Taster Referenz/Speichern/Pause/Start.
- 20.12.: J1 ohne Schleifring und ohne Uhrfeder, Kabel verdrehen sich lose (ältere «Schleifring»-Stellen überholt). Uhrfeder nur J2/J3.
- 19.12.: J2-Achse 128, J3-Achse 133. 16.12.: Octopus Pro F446 erst kaufen, wenn mehr Achsen laufen; Pult-Kabel 2-adrig rot/schwarz.
## Offen
- 4 Fuss-Löcher der gedruckten Platten R/L bohren (`docs/zeichnungen/Bohrplan_Fuss_J2.pdf`), Halt der Einsätze testen.
- Nach dem ersten Lasttest Einsätze und Lagerspiel prüfen (wegen 3 Wände / 15 %).
- Wellen J3: Blatt RA-J2-002 braucht 2 Stück. Greifer-Knopf am Pult: Frage offen.
- Nach Lieferung: Knopf MF-B01, Ritzel messen, OLED-Lochmass, C14 mit Sicherung?, Aderendhülsen 0,5 mm², JST-XH-Belegung prüfen.
- `druckpruefung.py` findet auf 0 auslaufende Keile nicht. Säulenplatten R/L fallen durch (spitze Ecken, Ring 0,95 mm in R): vor einem Neudruck bereinigen. `Kabelkanal_Wange` im Bambu-Projekt neu laden (Lage anders).
- Ungeprüft: Uhrfeder mit echtem 37-adrigem Band (Reibung, Tasche), Toleranzstreifen PETG, Kabelkanal-Rastung, Not-Aus Block 2.
## Nächster Schritt
- **App, zuerst mit dem Nutzer am Gerät (COM10):** App mit `app/fenster-starten.cmd` öffnen. Testprogramm laden, solange der Arm getrennt und das Projekt leer ist: `node tools/testlauf-ganzer-arm.mjs` (aus `app/`, KI-Schnittstelle an). Dann Einrichten (verbinden, Referenzfahrt), Simulieren, Ausführen: zuerst 25 %, dann 100 % (126 s, J1 ±140°). Start drückt der Nutzer. Danach «Letzter Lauf» und Protokoll `arm_*.log` auswerten. Später: Schrittprüfung mit Säule wiederholen, Mikroschritt vor der ersten J2-Fahrt prüfen. MCP-Server `roboter-studio` startet in Claude Code nicht (uv_spawn), Ersatz: `app/tools/mcp-aufruf.mjs`.
- Claude (Auftrag Nutzer: ganzen Arm und danach Schiene J0 ohne Zwischenstopp konstruieren): Hand J6 mit Werkzeugwechsler (darf etwas grösser werden; Entscheid: ein Riemen, Motor oben, NEMA 14 26 mm, Hand 75 mm, J5 +110°/ca. −86°. `hand_j6.py` und `hand_j6_kopf.py`: alle 15 Druckteile gezeichnet und kollisionsfrei, Reserven bei 1 kg erfüllt (J5 1,51), Software und App nachgeführt (`L_HAND` 72, J5 −85°/+110°). Waage kommt in die Werkzeugablage (Entscheid Nutzer). Gutachten R3: Testteile 8/10, ganzer Satz 7/10 bis Kaufteile gemessen und Zugversuch gemacht (`docs/reviews/2026-12-22-hand-j6.md`). **Nächstes: Schalen Oberarm/Unterarm, dann Schiene J0 mit Werkzeugablage und Waage**. Offen: Servo, D2F und Kamera nach dem Kauf messen; 3D-Modell und Kollisionskörper der App zeigen noch die alte Hand) (Antrieb offen, zwei Riemenstufen passen nicht; Pflichtenheft mit Servo-Riegel, Waage, Kamera: `docs/werkzeugwechsler.md`), Schalen, Schiene. Steuerung muss J2 +92 mit J3 ab 128 und J5 über +98 bei Kamera auf der Radseite sperren; KW11 J5 nur beim Referenzieren auswerten (Arm trifft Säulenfuss).
- Z72 J2 + Gelenkscheibe R drucken (Platte 1): Projekt neu öffnen, vorher Abgleich prüfen, Schlitzkanten entgraten.
- Pult: Platte 1 (Lochprobe) und 2 (Lesetest) drucken, passende Spalten melden → Lochmasse in `pult.py`. Gelbes PLA kaufen, AMS lite?
- Später: ESP32-/Platinenhalter nach Messen. Roboter-Studio: nur Debug-.exe (braucht `npm run tauri dev`), Release-Bau angeboten.
## Dateien
Unterarm-Reihenfolge in Fusion: oberarm_j3, unterarm_j4_bauraum, unterarm_fuss_j3, unterarm_platten, unterarm_gehaeuse_j4, unterarm_j5_bauraum, unterarm_vorn_j5. cad/skripte/: pult.py, pult_3mf.py, saeule_j2.py, saeule_j2_ruecken_fuss.py, saeule_j2_ruecken_v2.py, oberarm_j3.py, druckpruefung.py. cad/export/stl/: Saeule_J2/, Oberarm_J3/, Pult/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ schalen, ruecken_fuss) in EINEM execute_code (timeout 600); Namensraum per `builtins._j2ns` behalten.
