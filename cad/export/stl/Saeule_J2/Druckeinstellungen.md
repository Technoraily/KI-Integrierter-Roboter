# Druckeinstellungen Säule J2

Stand 13.12.2026 (Boden neu: Kabelloch statt Dose; sonst Stand 10.12., Gutachten R2, R3 und R4 eingearbeitet), CAD `cad/skripte/saeule_j2.py` + `saeule_j2_schalen.py`, Export `saeule_j2_stl.py`. **Die STL liegen schon in Drucklage** (die Seite, die aufs Bett gehört, ist unten). Im Slicer nicht drehen, nur auf dem Bett verteilen. Jedes Teil ist genau 1 Körper (in Fusion und im STL nachgezählt).

Gemeinsam: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI. **Stützen AUS**, ausser in der Tabelle steht etwas anderes. **Kein Brim**, ausser bei den Motorkeilen (Brim 3 mm, kleine Auflage). Brücken (Magnettaschen Ø 6,2, Nut des Zentrierrings 3 mm, Einsatzlöcher) brauchen keine Stützen.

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
| `Boden.stl` (neu 13.12.: Kabelloch Ø 30, Dose entfällt) | 1 | **PETG weiss** (Gutachten R1 W4) | 4 | 4 / 4 | 25 % Gyroid | **ja, nur unter den 4 Leisten hinten** (4 mm hoch): Baum (auto), «nur auf Druckbett», Schwellenwinkel 30° | Unterseite unten | Zentrierring einkleben, 6 Magnete (Fuss 4, Rücken 2) |
| `Zentrierring_D65.stl` (neu exportiert 13.12., Mass gleich) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | flach | in die Nut des Bodens kleben (Sekundenkleber), Rundlauf prüfen |
| `Querjoch.stl` | 1 | PLA grau | 4 | 4 / 4 | 25 % Gyroid | keine | **Oberseite unten** | 3 M3-Einsätze (2 Laschen, 1 oben für den Riemenschutz), 2 Magnete |
| `Riemenschutz.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | flach (Seite unten) | 1 Magnet unten in der Strebe |
| `_nicht_drucken/Uhrfeder_Kern_Basis.stl` | 0 | – | – | – | – | – | – | **nicht drucken** (Uhrfeder wird durch einen Schleifring ersetzt, Gutachten R1 K1) |
| `Deckel_Rinne_Boden.stl` (neu 13.12.: beginnt bei r 19, kürzer) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| `Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | geschlossene Seite unten | – |
| `Deckel_Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| `Schale_Wange_R.stl`, `_L.stl` | je 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» **aus** (Magnetzapfen stehen auf der Innenwand) | **offene Innenseite unten** (Aussenfläche oben, bleibt sauber). Nicht umdrehen: flach auf der Aussenfläche liegen dort Flächen 1 bis 4 mm über dem Bett, darunter passt keine Stütze (Bambu: «Überhänge, die nicht gestützt werden konnten») | je 4 Magnete in die Zapfen |
| `Schale_Fuss.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, wenig (ca. 2 cm²):** Baum (auto), «nur auf Druckbett» aus | gekippt wie im Projekt `Schale_J2 Alles sortiert.3mf` (beste von 60 geprüften Lagen) | 5 Magnete (4 Zapfen, 1 Gegenmagnet Riemenschutz) |
| `Schale_Ruecken.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, ca. 16 cm²:** Baum (auto), «nur auf Druckbett» aus | **flache Rückseite auf dem Bett** (91 mm hoch), so auch in der STL | 4 Magnete |

**Stand 14.12.2026, 21 Uhr: Wangen R und L sind druckbar** (Wand ringsum ≥ 1,3 mm; die Druckprüfung meldet nur noch spitze Ecken an der Vorderkante und am Rand, im Querschnitt nachgemessen: Wand 2 mm). Platten R/L an der Kante um je 12 mm³ zurückgeschnitten, damit die Wange Platz hat. **Rücken und Fuss noch NICHT drucken** (im Bambu-Projekt ausgeschaltet).

**Frühere Warnung (14.12. abends, gilt nur noch für Rücken und Fuss): Die Schalen noch NICHT drucken und nicht bestellen.** Die Druckprüfung (cad/skripte/druckpruefung.py) meldet am Rücken und am Fuss noch Keile unter 1,2 mm an den Öffnungen für Motor, Bremse, Riemen und Boden. Die Wangen sind fast fertig (Boden jetzt 2 mm statt 0,4 mm).

**Änderung 14.12.2026:** Rücken und Fuss enden an der Fuge zur Wange jetzt mit einer vollen 2-mm-Wand. Vorher schnitt die schräge Wangenfläche die hohle Hülle in nadelspitze Lippen, deshalb schlossen die Wände in Bambu oben nicht.

**Warum die Schalen Stützen brauchen:** Sie sind innen hohl und haben grosse Decken (bis 100 mm weit), dazu Magnetzapfen, die von der Decke herunterhängen. In jeder anderen Lage lägen die Stützen auf der sichtbaren Aussenseite. In der gewählten Lage ist die Aussenseite oben, die Stützen stehen nur innen auf dem Bett, und man sieht ihre Spuren nach dem Einbau nicht.

**Warum der Boden Stützen braucht:** Hinten hat er unter den Plattenfüssen 4 Leisten, die 4 mm über der Unterseite beginnen. Darunter liegen im Arm die Ränder der Schalen, darum können sie nicht bis aufs Bett reichen. Die Stütze ist 4 mm hoch und liegt auf einer Fläche, die man nicht sieht (dort sitzen die Köpfe der M3-Schrauben).

**Magnete:** einen Tropfen Sekundenkleber in die Tasche. **Polung vor dem Kleben prüfen:** Gegenstück aufsetzen, die Magnete müssen sich anziehen.

**Zuerst als Testteile drucken** (vor allem anderen):

`Toleranzstreifen_PETG.stl` (PETG weiss, 3 Wände, 4/4, 15 % Gyroid, keine Stützen, flach wie exportiert, ca. 38 g). Vorne von links nach rechts Sitz 608 Ø 22,10 / 22,20 / 22,30, hinten Sitz 688 Ø 16,10 / 16,20 / 16,30 und Gleitbuchse Ø 10,05 / 10,10 / 10,15 (R2: Buchsenlöcher weiter rechts, 3,8 mm Wand zum 688-Loch); rechts die D-Bohrung der Z80 und 2 Löcher für M3-Einschmelzgewinde. Die abgeschrägte Ecke liegt beim kleinsten Mass. Probieren und melden, welches Mass jeweils passt (Lager: stramm eindrücken, hält von selbst). Danach passe ich die Teile an, falls nötig.

`Doppelrad_GT2Z72_3MZ16.stl`:
- 688-Lager einpressen und die Gleitbuchse einkleben. Prüfen, ob die Wand zwischen Buchse und Zahngrund (ca. 1,0 mm) dicht und ganz ist.
- GT2- und 3M-Riemen auflegen und von Hand ziehen: Greifen die 16 Zähne sauber?
