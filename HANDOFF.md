# HANDOFF – KI-Integrierter Roboterarm (Stand 23.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17), später auf 1000-mm-Schiene. Hobbyarm, Nachbau ohne Fummelei.
## Stand
- **Druck (23.12.):** Säulen- und Trommel-Projekt gedruckt. Restteile: `Oberarm_J3/Rest_J2_J3.3mf` (nachgeführt, **neu öffnen**). Innenrohr-Loch 8,5 und weitere Kern-Bohrungen (andere Sitzung).
- **Oberarm-Platten bereinigt (23.12.):** Unterrand lief durch die Fuss-Schraubenlöcher; Spannbock stand über der 1. Querjoch-Schraube (−16 → −8). Ein altes gedrucktes Querjoch braucht je Seite 1 Loch Ø 4 × 6,5. L und Querjoch Prüfung OK, R meldet nur den Anlaufbund (0,95, gewollt). J2/J3 frei, Schalen passen.
- **Säule J2:** Nutzer baut sie, will probeweise zusammenstecken. Zentrierring gehört in die Nut unten am Säulenboden, nie lose in den Teller (`docs/bauanleitung/zentrierring.md`). Kabelrinnen-Wand am gedruckten Boden ca. 1 cm abgebrochen: weiterverwenden, Kante schleifen.
- **Z72 J2 (Trommel):** druckbereit, Gutachten 8/10. Projekt `Oberarm_J3/Trommel_J2_mit_Uhrfedertest.3mf` (nicht `Trommel_J2.3mf`, dort alter Stand).
- **Uhrfeder-Test** J2 und J3 mit Ersatzkabel bestanden. Beim Einbau J3 das Band auf die Gelenkmitte ausrichten.
- **Bedienpult:** konstruiert, Gutachten 8/10, nichts gedruckt. `cad/export/stl/Pult/Pult.3mf` (8 Platten, Pausen zum Filamentwechsel, ca. 14,5 h / 453 g).
- **Rückenschale J2:** zurückgestellt, Entwurf v2 nicht drucken. Passt nur, wenn Wangen und Rücken gemeinsam neu entstehen (Motorecke ragt über die Wangenlinie). Wellen-Zeichnungen fertig (`docs/zeichnungen/`), Wellen noch nicht gekürzt. AliExpress-Warenkorb komplett (`docs/stuecklisten/pult.md`), Nutzer bestellt selbst.
- Bauanleitungen (privat): **Säule J2 und Oberarm in einem** (23.12., 1–19 bis Ellbogen) https://claude.ai/artifact/1gxuNck1goMiMSZqbHDBpY, Uhrfeder https://claude.ai/artifact/HQG5rFQrvuuWedmPT5Kzmm. Unterarm, Hand, Arm-Schalen, Pult, Schiene: keine.
- **Unterarm (22.12.):** Fuss J3 (`unterarm_fuss_j3.py`) und Seitenplatten (`unterarm_platten.py`) konstruiert, Gutachten R2 8/10. **Fuss (Z72 J3 + Gelenkscheibe J3 R) druckbereit, Platten warten aufs Gehäuse J4.** Stückliste `unterarm.md`. Getriebe J4 (`unterarm_gehaeuse_j4.py`): 2 Gehäuse, Rad Z64, Zapfen, 2 Exzenter sowie Pendelanschlag ±184° mit KW11 (Klick +180,75°) konstruiert, kollisionsfrei, druckgeprüft; **Gutachten R2 8/10, mit den Platten druckbar**. Auftrag: `docs/arbeitsauftrag-unterarm.md`.
- **Vorderer Unterarm J5 (22.12.):** `unterarm_vorn_j5.py`, 10 STL in `Unterarm_J5/`, Gutachten R2 8/10. Bereich mit neuer Hand −85°/+110°. Schnittstelle Hand: Sechskantkegel SW 16, M5 × 40 mit 1 Nm.
- **Hand J6 mit Werkzeugwechsler (22.12.):** `hand_j6.py`, `hand_j6_kopf.py`, 15 Druckteile, Reserven bei 1 kg erfüllt (J5 1,51). Gutachten R3: Testteile 8/10, ganzer Satz 7/10 bis Kaufteile gemessen und Zugversuch gemacht (`docs/reviews/2026-12-22-hand-j6.md`).
- **Schalen Oberarm/Unterarm/Handgabel (22.12.):** Form 4 und J3 hinten −105° **vom Nutzer freigegeben**, als 6 Druckteile gebaut (`schalen_form.py`, `schalen_arm.py`, Prüfungen `schalen_arm_pruefung.py`, Plätze `schalen_magnete.py`). Alle liegen auf einer kleinen flachen Aussenfläche, keine Stützen, 344 g. Druckprüfung 6 × OK, Magnetlöcher 19 × OK, seitlich abziehbar, Schwenk J2 bis J5 und gebeugter Arm frei (J4 0,8 mm Luft, sonst 1 mm). Rand schwarz per Filamentwechsel. **Gutachten R2 8/10, druckbar, zuerst Probe `Schale_Handgabel_L`.** Ungeprüft: Magnetkraft, Verzug.
- **App (22.12.):** Achstest J1, M7 «Ausführen» (nur J1), M8 Einstieg und Testprogramm am Gerät bestanden (Details `docs/grbl-j1.md`). Oberfläche: Symbole statt Erklärtext.
- **App-3D-Modell (23.12.):** echter Arm aus Fusion (`cad/skripte/arm_app_export.py`, ohne Werkzeugplatte und Kamera), Kollisionskörper neu, 103 Tests grün, im Browser angesehen (nicht im Tauri-Fenster). Demo-Werkzeugständer 260/200.
- **Schiene J0 (23.12.):** Gutachten R1 **6/10**. K1 behoben (Werkzeugplatte mit Flügeln und 45°-Kante, neue `Ablage_Gabel`; Fenster 0…+2,9 mm, im CAD geprüft, nicht neu begutachtet). Probedruck Riemenhalter, Deckel, Umlenkrad möglich.
## Entscheidungen
- 22.12.: J4 = 14,4:1 (GT2 20:72 Riemen 200, 3M 16:64 Riemen 219), Motor hinten links (TH4 195°). Doppelrad der Säule nochmals verwenden. **Nutzlast bleibt 1 kg** (Entscheid Nutzer), J2 dabei 1,36-fach mit echten Massen von Unterarm und Schalen (Grenze 1,35 in `lastrechnung.py`): Hand leicht halten. Waage kommt in die Werkzeugablage der Schiene, nicht in den Arm.
- 22.12.: CLAUDE.md und Gedächtnis gestrafft, Regeln stehen nur noch in CLAUDE.md.
- 20.12.: Alle Druckteile 3 Wände / 15 % Gyroid, auch tragende (ungetestet). Pult 250 × 160 mm, Schrift erhaben, Farbfelder als eigene Platten, Taster Referenz/Speichern/Pause/Start.
- 20.12.: J1 ohne Schleifring und ohne Uhrfeder, Kabel verdrehen sich lose (ältere «Schleifring»-Stellen überholt). Uhrfeder nur J2/J3.
- 19.12.: J2-Achse 128, J3-Achse 133. 16.12.: Octopus Pro F446 erst kaufen, wenn mehr Achsen laufen; Pult-Kabel 2-adrig rot/schwarz.
## Offen
- 4 Fuss-Löcher der gedruckten Platten R/L bohren (`docs/zeichnungen/Bohrplan_Fuss_J2.pdf`), Halt der Einsätze testen.
- Schiene Gutachten: W1 (Holzschraube unter Zahnrad), W2 (Puffer 2400–4000 N), W3 (Endschalter in y verstellbar), W4 (Lagemasse Bohrplan), W5 (Kettenhalter-Luft), W6 (Kettenteile erst nach Kauf), kleine; dann Runde 2. Bis dahin Schiene und `Werkzeugplatte` nicht drucken/bestellen.
- Kamera ragt 73 mm seitlich ab: stösst in der Simulation bei Pick&Place an den Tisch. Vor dem Kauf Lage prüfen.
- Nach erstem Lasttest Einsätze und Lagerspiel prüfen. Wellen J3: Blatt RA-J2-002 2 Stück. Greifer-Knopf am Pult offen.
- Nach Lieferung: Knopf MF-B01, Ritzel, OLED, C14, Aderendhülsen, JST-XH, Servo MG90S, D2F, Kamera messen.
- Säulenplatten R/L fallen in der Druckprüfung durch (schon gedruckt). Uhrfeder 37-adrig, PETG-Streifen, Kabelkanal, Not-Aus Block 2 ungeprüft.
## Nächster Schritt
- Schiene: Befunde W1–W6 beheben, Gutachten R2.
- App: Kollisionskarten J2 × J3 (auch J2 80–90) und J5 × J6 (auch J6 135–165) rechnen und sperren. Am Gerät: Schrittprüfung mit Säule, Mikroschritt vor der ersten J2-Fahrt. MCP-Brücke `roboter-studio` blockiert Windows, Ersatz `app/tools/mcp-aufruf.mjs`.
- Pult: Platte 1 und 2 drucken. Später ESP32-Halter, Release-Bau der App.
## Dateien
Unterarm-Reihenfolge in Fusion: oberarm_j3, unterarm_j4_bauraum, unterarm_fuss_j3, unterarm_platten, unterarm_gehaeuse_j4, unterarm_j5_bauraum, unterarm_vorn_j5, hand_j6_bauraum, hand_j6, hand_j6_kopf, arm_ansicht, schalen_arm, schalen_arm_pruefung. cad/skripte/: pult.py, pult_3mf.py, saeule_j2.py, saeule_j2_ruecken_fuss.py, saeule_j2_ruecken_v2.py, oberarm_j3.py, druckpruefung.py. cad/export/stl/: Saeule_J2/, Oberarm_J3/, Pult/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ schalen, ruecken_fuss) in EINEM execute_code (timeout 600); Namensraum per `builtins._j2ns` behalten. Dokument «Untitled» ist nicht gespeichert, alles aus den Skripten neu erzeugbar.
