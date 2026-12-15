# Druckeinstellungen Säule J2

Stand 15.12.2026 (Rücken und Fuss neu gebaut, Boden und Deckel Rinne angepasst; 13.12. Boden mit Kabelloch; sonst Stand 10.12., Gutachten R2–R4), CAD `cad/skripte/saeule_j2.py` + `saeule_j2_schalen.py` (Wangen) + `saeule_j2_ruecken_fuss.py` (Rücken, Fuss, Boden, Deckel Rinne; eigener Export), übrige Teile Export `saeule_j2_stl.py`. **Die STL liegen schon in Drucklage** (die Seite, die aufs Bett gehört, ist unten). Im Slicer nicht drehen, nur auf dem Bett verteilen. Jedes Teil ist genau 1 Körper (in Fusion und im STL nachgezählt).

Gemeinsam: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI. **Stützen AUS**, ausser in der Tabelle steht etwas anderes. **Kein Brim**, ausser bei den Motorkeilen (Brim 3 mm, kleine Auflage) und der Schale Rücken (Brim 5 mm, steht auf schmalen Rändern). Brücken (Magnettaschen Ø 6,2, Nut des Zentrierrings 3 mm, Einsatzlöcher) brauchen keine Stützen.

**Ordner `_nicht_drucken/`:** nur noch `Uhrfeder_Kern_Basis.stl` (entfällt). **`Boden.stl` ist seit 13.12. neu und druckbar:** keine Uhrfeder-Dose mehr, in der Bodenmitte ein Kabelloch Ø 30 (wie der Hohlzapfen) mit Fase 4 mm, die Rinne beginnt am Loch (Rinnenwände ab r 19, Deckel ab r 19). Das Kabelbündel steigt senkrecht aus dem Hohlzapfen und biegt mit R 20 in die Rinne. Ob das frei verdrillte Bündel ±170° hält, ist noch ungetestet (Teststück folgt, Stückliste Pos. 4.3); der Boden selbst hängt nicht davon ab, nur das Loch müsste bei einem anderen Konzept angepasst werden.

**Warum PETG:** Nur wo es zwingend ist (Regel des Nutzers 07.12.2026: PETG nur bei Wärme oder Kriechen unter Dauerlast, nie wegen der Farbe). Nach der Durchsicht vom 07.12. bleiben 6 Teile, ca. 220 g mit Toleranzstreifen, ohne Boden; der Boden (seit 13.12. druckbar) kommt mit ca. 50 g dazu (Schätzung, Volumen 59,8 cm³ bei 25 % Füllung).
- **Platte_R:** Der Motor ist direkt angeschraubt. Das Motorgehäuse wird 50–70 °C warm, PLA wird ab ca. 55 °C weich (gleicher Grund wie die Motorplatte der Basis).
- **Platte_L:** trägt die Bremse; deren Spule hat bei jeder Bewegung Strom und wird warm. Datenblatt fehlt. Misst die Bremse später dauerhaft unter 45 °C, ginge PLA.
- **Scheibe_3M_Z80:** sitzt mit der D-Bohrung auf der J2-Achse und hält das Schultermoment **dauernd** (Schwerkraft, auch im Stillstand). PLA würde an der D-Fläche kriechen, die Scheibe bekäme Spiel.
- **Motorkeil:** liegt direkt am Bund des warmen Motors.
- **Boden:** trägt das ganze Schultermoment dauernd über die Leisten (7–10 MPa) und liegt nahe am Motor (Gutachten R1 W4).
- **Toleranzstreifen_PETG:** nur damit die PETG-Masse (D-Bohrung, Einsätze) stimmen.

**Auf PLA zurückgestellt (07.12.):** Lagerschieber, Doppelrad, Bordscheibe, Hülsen. Sie sind weg vom Motor, und die Last ist klein: ein 608-Sitz unter ca. 100 N Riemenzug gibt unter 1 MPa. In der Basis tragen der Bock (608 unter Riemenzug) und die Scheibe GT2-80 das Gleiche in PLA. Vorteil: Für PLA sind die Passmasse gemessen (608 liegend Ø 22,20, Buchse Ø 10,10).

Farbe: **PETG weiss** (Entscheid Nutzer 14.12.2026, ersetzt «schwarz» vom 03.12./07.12.). Weisses PETG ist vorhanden, keine neue Rolle nötig. Sichtbar ist nur der Plattenrand als schmaler Streifen zwischen Säule und Wange; er ist jetzt weiss wie die Schalen (Vergleichsbild in Fusion angesehen). Die PLA-Teile oben: schwarz oder grau, sie liegen innen.

| Datei | Menge | Material | Wände | oben / unten | Infill | Stützen | Lage (so exportiert) | Nacharbeit |
|---|---|---|---|---|---|---|---|---|
| `Platte_R.stl` | 1 | PETG weiss | 4 | 4 / 4 | 25 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze (Füsse, von unten), 1 M5-Einschmelzmutter (Parkanschlag), 4 Magnete aussen |
| `Platte_L.stl` | 1 | PETG weiss | 4 | 4 / 4 | 25 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze Füsse, 2 Kabelkanal, 1 M5-Einschmelzmutter, 4 Magnete, **3 M3-Einsätze von aussen (oben) bei r 24 für den Flansch der Kern-Kassette J2**. Loch Ø 32,5 für die Kassette (Nabe L entfällt). Aussen mitgedruckt (10.12.): Wand für den Endschalter J2 (Löcher M2 als Tropfen) und Kabelbinder-Öse (Tunneldecke = 4-mm-Brücke), dazu Schalterfenster; alles ohne Stützen |
| `Lagerschieber_R.stl`, `_L.stl` | je 1 | **PLA** schwarz/grau | 4 | 4 / 4 | 25 % Gyroid | keine (Lagerbord: 2,6 mm Ring-Überhang, druckt ohne) | Innenseite unten, Lagersitz unten offen | 608 einpressen (PLA-Standard Ø 22,20), 1 M3-Einsatz in der Lasche |
| `Doppelrad_GT2Z72_3MZ16.stl` | 1 | **PLA** schwarz/grau | 4 | 4 / 4 | 25 % Gyroid | keine | GT2-Seite unten | 2 × 688 von unten einpressen, Gleitbuchse SF-1 0810 oben einkleben |
| `Scheibe_3M_Z80.stl` | 1 | PETG weiss | 4 | 4 / 4 | 25 % Gyroid | keine (Einsatzloch oben als Tropfen) | Seite zur Platte unten | D-Bohrung mit der Welle probieren, Mutter M3 von aussen in den Mutterschlitz schieben (für den Gewindestift M3 × 8) |
| `Bordscheibe_Z80.stl` | 1 | **PLA** schwarz/grau | 3 | 4 / 4 | 15 % Gyroid | keine | Aussenseite unten, Distanzring 0,6 mm oben | 3 Löcher Ø 2,6 für Blechschrauben 2,2 × 6,5; wird erst nach dem 3M-Riemen aufgesetzt |
| `Motorkeil_1_0.stl` … `Motorkeil_4_0.stl` | je 1 (Satz 7 Stück, 1,0 bis 4,0 mm in 0,5-Schritten) | PETG weiss | 3 | 4 / 4 | 15 % Gyroid | keine, **Brim 3 mm** | Kragen unten (wie exportiert) | 3 Quetschrippen innen nicht entgraten; nach dem Spannen den passenden Keil einstecken, 1 Tropfen Sekundenkleber (Montage Schritt 11) |
| `Huelse_WZ_links.stl`, `_rechts.stl` | je 1 | **PLA** schwarz/grau | 3 | – | 15 % Gyroid | keine | stehend | – |
| `Boden.stl` (neu 15.12.: hinten länger bis x −100,8, Mitte breiter |y| 27,5, Magnete verlegt, Rastrille 0,35 tief × 1,8 hoch; 13.12. Kabelloch Ø 30) | 1 | **PETG weiss** (Gutachten R1 W4) | 4 | 4 / 4 | 25 % Gyroid | **ja, nur unter den 4 Leisten hinten** (4 mm hoch): Baum (auto), «nur auf Druckbett», Schwellenwinkel 30° | Unterseite unten | Zentrierring einkleben, 4 Magnete (Fuss 3, Rücken 1) |
| `Zentrierring_D65.stl` (neu exportiert 13.12., Mass gleich) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | flach | in die Nut des Bodens kleben (Sekundenkleber), Rundlauf prüfen |
| `Querjoch.stl` | 1 | PLA grau | 4 | 4 / 4 | 25 % Gyroid | keine | **Oberseite unten** | 3 M3-Einsätze (2 Laschen, 1 oben für den Riemenschutz), 2 Magnete |
| `Riemenschutz.stl` (**neu 15.12.**: Strebe 3 mm weiter hinten, liegt auf der ebenen Fuss-Oberseite; Magnettasche als Tropfen; ein schon gedruckter alter passt NICHT mehr) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | flach (Seite unten) | 1 Magnet unten in der Strebe |
| `_nicht_drucken/Uhrfeder_Kern_Basis.stl` | 0 | – | – | – | – | – | – | **nicht drucken** (Uhrfeder wird durch einen Schleifring ersetzt, Gutachten R1 K1) |
| `Deckel_Rinne_Boden.stl` (neu 15.12.: Schürzen 1,6 dick, Nase 0,3 × 1,4 passend zur neuen Rille, am Plattenende ohne Schürze) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| `Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | geschlossene Seite unten | – |
| `Deckel_Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| `Schale_Wange_R.stl`, `_L.stl` | je 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» **aus** (Magnetzapfen stehen auf der Innenwand) | **offene Innenseite unten** (Aussenfläche oben, bleibt sauber). Nicht umdrehen: flach auf der Aussenfläche liegen dort Flächen 1 bis 4 mm über dem Bett, darunter passt keine Stütze (Bambu: «Überhänge, die nicht gestützt werden konnten») | je 4 Magnete in die Zapfen |
| `Schale_Fuss.stl` (**neu 15.12. abends**: Oberseite eine einzige Ebene, vorne 45°-Fase) | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **keine** (keine Insel, keine Brücke; die vordere Fase steht im Druck 42,6° statt 45°, weil die Oberseite 2,4° geneigt ist: druckt ohne Stützen, Unterseite der Fase evtl. etwas rauer) | **flach auf der Oberseite** (101 × 69 mm auf dem Bett, 26 mm hoch), so in der STL; kein Brim nötig | 4 Magnete: 3 in die Zapfen (zum Boden), 1 Gegenmagnet Riemenschutz (Taschen zeigen im Druck nach oben, von innen einsetzen) |
| `Schale_Ruecken.stl` (**neu 15.12.**) | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **keine** (über dem Riemenschutz-Fenster eine Brücke von ca. 28 mm, die um die Ecke der Rückwand läuft, beidseitig getragen, trägt den Joch-Magnetzapfen; innen evtl. 0,5–1,5 mm Durchhang, nur Optik – in der Bambu-Vorschau ansehen) | **auf der Seite** (die Seite zur Wange R unten, 69 mm hoch), so in der STL. **Brim 5 mm**. Die Druckprüfung meldet als Hinweis, dass die Rückseite grösser ist: Absicht, die Seiten sind offen (hinter den Platten), auf der Rückseite liegend bräuchten die Fenster Stützen | 3 Magnete: 2 in die Zapfen oben (Querjoch), 1 in die Bodenleiste hinten |

**Stand 15.12.2026 (abends): Rücken und Fuss sind neu gebaut und druckbar** (Druckprüfung mit der neuen Schichtprüfung «OK», keine Stützen, 1 Körper, Wand 2 mm, Seiten eben mit Fase 2,5 mm oben; Fuss flach auf seiner ebenen Oberseite; Gutachten Runde 2: alle druckbar, gesamt 8/10, Protokoll `docs/reviews/2026-12-15-saeule-j2-ruecken-fuss-druckbarkeit.md`). Den Boden mit `druckpruefung.py --stuetzen` prüfen (Leisten bekommen Stützen). **Riemenschutz neu drucken** (Strebe verschoben). Die alten Rücken/Fuss-Dateien nicht mehr verwenden; im Bambu-Projekt die neuen neu laden.

**Stand 14.12.2026, 21 Uhr: Wangen R und L sind druckbar** (Wand ringsum ≥ 1,3 mm; die Druckprüfung meldet nur noch spitze Ecken an der Vorderkante und am Rand, im Querschnitt nachgemessen: Wand 2 mm). Platten R/L an der Kante um je 12 mm³ zurückgeschnitten, damit die Wange Platz hat. (Rücken und Fuss: siehe oben, seit 15.12. neu.)

**Änderung 14.12.2026:** Rücken und Fuss enden an der Fuge zur Wange jetzt mit einer vollen 2-mm-Wand. Vorher schnitt die schräge Wangenfläche die hohle Hülle in nadelspitze Lippen, deshalb schlossen die Wände in Bambu oben nicht.

**Warum die Wangenschalen Stützen brauchen** (Rücken und Fuss seit 15.12. nicht mehr): Sie sind innen hohl und haben grosse Decken (bis 100 mm weit), dazu Magnetzapfen, die von der Decke herunterhängen. In jeder anderen Lage lägen die Stützen auf der sichtbaren Aussenseite. In der gewählten Lage ist die Aussenseite oben, die Stützen stehen nur innen auf dem Bett, und man sieht ihre Spuren nach dem Einbau nicht.

**Warum der Boden Stützen braucht:** Hinten hat er unter den Plattenfüssen 4 Leisten, die 4 mm über der Unterseite beginnen. Darunter liegen im Arm die Ränder der Schalen, darum können sie nicht bis aufs Bett reichen. Die Stütze ist 4 mm hoch und liegt auf einer Fläche, die man nicht sieht (dort sitzen die Köpfe der M3-Schrauben).

**Magnete:** einen Tropfen Sekundenkleber in die Tasche. **Polung vor dem Kleben prüfen:** Gegenstück aufsetzen, die Magnete müssen sich anziehen.

**Zuerst als Testteile drucken** (vor allem anderen):

`Toleranzstreifen_PETG.stl` (PETG weiss, 3 Wände, 4/4, 15 % Gyroid, keine Stützen, flach wie exportiert, ca. 38 g). Vorne von links nach rechts Sitz 608 Ø 22,10 / 22,20 / 22,30, hinten Sitz 688 Ø 16,10 / 16,20 / 16,30 und Gleitbuchse Ø 10,05 / 10,10 / 10,15 (R2: Buchsenlöcher weiter rechts, 3,8 mm Wand zum 688-Loch); rechts die D-Bohrung der Z80 und 2 Löcher für M3-Einschmelzgewinde. Die abgeschrägte Ecke liegt beim kleinsten Mass. Probieren und melden, welches Mass jeweils passt (Lager: stramm eindrücken, hält von selbst). Danach passe ich die Teile an, falls nötig.

`Doppelrad_GT2Z72_3MZ16.stl`:
- 688-Lager einpressen und die Gleitbuchse einkleben. Prüfen, ob die Wand zwischen Buchse und Zahngrund (ca. 1,0 mm) dicht und ganz ist.
- GT2- und 3M-Riemen auflegen und von Hand ziehen: Greifen die 16 Zähne sauber?
