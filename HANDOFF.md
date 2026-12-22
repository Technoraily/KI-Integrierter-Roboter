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
- **Vorderer Unterarm J5 (22.12.):** `unterarm_vorn_j5.py`, 10 STL in `Unterarm_J5/`, Gutachten R2 8/10. Bereich mit neuer Hand −85°/+110°. Schnittstelle Hand: Sechskantkegel SW 16, M5 × 40 mit 1 Nm.
- **Hand J6 mit Werkzeugwechsler (22.12.):** `hand_j6.py`, `hand_j6_kopf.py`, 15 Druckteile, Reserven bei 1 kg erfüllt (J5 1,51). Gutachten R3: Testteile 8/10, ganzer Satz 7/10 bis Kaufteile gemessen und Zugversuch gemacht (`docs/reviews/2026-12-22-hand-j6.md`).
- **Ansicht ganzer Arm (22.12.):** `arm_ansicht.py` erzeugt in Fusion «Arm_Ansicht» (Pose einstellbar, Kopien der echten Teile). Schalen an Oberarm und Unterarm sind nur Formvorschau. **Rückmeldung des Nutzers zur Form steht aus** (schlanker? mehr Rot?).
- **App (22.12.):** Achstest J1 am Gerät bestanden: Referenzfahrt, Stopp ±168° (5° vor den Anschlägen), Drehrichtung, Schrittprüfung −0,045° (ohne Last). Treiber auf 1/8 Mikroschritt, `$102` = 88,889. Anschlagschutz abschaltbar (`docs/grbl-j1.md`). **M7 «Ausführen» gebaut:** J1 fährt das Programm, J2–J6 nur im 3D-Bild. **Testprogramm am Gerät bestanden** (126 s, J1 ±140°, Abweichung danach −0,011°, ohne Säule), ebenso Pause, Weiter und Not-Halt. J6 auf ±175° begrenzt. **M8 Einstieg gebaut** (Assistent mit 9 Schritten, Beispiel, erste Aufgabe, Taste `?`, hell/dunkel, Einfach/Erweitert), **Assistent und Beispielprogramm am Gerät bestanden** (100 s, Abweichung −0,090°). Beim Schliessen bremst die App J1 und gibt COM10 frei (`app/tools/schliessen-test.mjs`, am Gerät im Stand bestanden, während der Fahrt nur simuliert; vorher einmal hängen geblieben, Ursache unbekannt, Notausstieg nach 5 s eingebaut). Oberfläche: Symbole statt Erklärtext, keine Not-Aus-Hinweise (Wunsch Nutzer).
## Entscheidungen
- 22.12.: J4 = 14,4:1 (GT2 20:72 Riemen 200, 3M 16:64 Riemen 219), Motor hinten links (TH4 195°). Doppelrad der Säule nochmals verwenden. **Nutzlast bleibt 1 kg** (Entscheid Nutzer), J2 dabei 1,40-fach mit echten Unterarm-Massen (Grenze 1,35 in `lastrechnung.py`): Hand leicht halten. Waage kommt in die Werkzeugablage der Schiene, nicht in den Arm.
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
- **App:** wartet auf die Freigabe der Schalen; danach mit der anderen Sitzung absprechen, Fusion nur lesen: Netze aus «Arm_Ansicht» (Gruppen fest, J1 bis J6) → `app/public/modelle/kira6.*`, `gen_kollision.mjs`, gesperrte Stellungen eintragen. Am Gerät offen: Schrittprüfung mit Säule, Mikroschritt vor der ersten J2-Fahrt. MCP-Brücke `roboter-studio` wird von Windows blockiert (Smart App Control, nicht umgehen), Ersatz: `app/tools/mcp-aufruf.mjs`. Testprogramm: `app/tools/testlauf-ganzer-arm.mjs` (App offen, Arm getrennt, Projekt leer).
- Claude (Auftrag Nutzer: ganzen Arm und danach Schiene J0 ohne Zwischenstopp konstruieren): zuerst Antwort zur Form abholen, dann **Schalen Oberarm/Unterarm als Druckteile**, danach Schiene J0 mit Werkzeugablage und Waage, am Schluss Gesamtprüfung und `bom.md`. Bei den Schalen lösen: Schale Motor J3 trifft Säulenrücken bei J2 −50°, Schalen treffen sich bei J3 ab −100° und ab +115°, Handgabel R streift Kopf bei J5 +110°, Motor J4 schaut links durch.
- Steuerung offen: J2 × J3 sperren (vorläufig: J2 50–80 frei bis J3 +138, J2 85 nur bis +115; Karte neu nach den Schalen); J5 × J6 fehlt J6 135–165 (sonst −87…+112 frei); KW11 J5 nur beim Referenzieren auswerten. 3D-Modell und Kollisionskörper der App zeigen noch die alte Hand. Nach dem Kauf Servo MG90S, D2F, Ritzel, Kamera messen.
- Z72 J2 + Gelenkscheibe R drucken (Platte 1): Projekt neu öffnen, vorher Abgleich prüfen, Schlitzkanten entgraten.
- Pult: Platte 1 (Lochprobe) und 2 (Lesetest) drucken, passende Spalten melden → Lochmasse in `pult.py`. Gelbes PLA kaufen, AMS lite?
- Später: ESP32-/Platinenhalter nach Messen. Roboter-Studio: nur Debug-.exe (braucht `npm run tauri dev`), Release-Bau angeboten.
## Dateien
Unterarm-Reihenfolge in Fusion: oberarm_j3, unterarm_j4_bauraum, unterarm_fuss_j3, unterarm_platten, unterarm_gehaeuse_j4, unterarm_j5_bauraum, unterarm_vorn_j5, hand_j6_bauraum, hand_j6, hand_j6_kopf, arm_ansicht. cad/skripte/: pult.py, pult_3mf.py, saeule_j2.py, saeule_j2_ruecken_fuss.py, saeule_j2_ruecken_v2.py, oberarm_j3.py, druckpruefung.py. cad/export/stl/: Saeule_J2/, Oberarm_J3/, Pult/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ schalen, ruecken_fuss) in EINEM execute_code (timeout 600); Namensraum per `builtins._j2ns` behalten. Dokument «Untitled» ist nicht gespeichert, alles aus den Skripten neu erzeugbar.
