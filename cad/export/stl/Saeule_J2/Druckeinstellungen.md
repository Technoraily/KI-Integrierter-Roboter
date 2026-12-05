# Druckeinstellungen Säule J2

Stand 05.12.2026 (Gutachten R2, R3 und R4 eingearbeitet), CAD `cad/skripte/saeule_j2.py` + `saeule_j2_schalen.py`, Export `saeule_j2_stl.py`. **Die STL liegen schon in Drucklage** (die Seite, die aufs Bett gehört, ist unten). Im Slicer nicht drehen, nur auf dem Bett verteilen. Jedes Teil ist genau 1 Körper (in Fusion und im STL nachgezählt).

Gemeinsam: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI. **Stützen AUS**, ausser in der Tabelle steht etwas anderes. **Kein Brim**, ausser bei den Motorkeilen (Brim 3 mm, kleine Auflage). Brücken (Magnettaschen Ø 6,2, Nut des Zentrierrings 3 mm, Einsatzlöcher) brauchen keine Stützen.

**Ordner `_nicht_drucken/`:** `Boden.stl` (enthält noch die Uhrfeder-Dose, **erst nach der Schleifring-Halterung drucken**, Gutachten R2 W-neu 2) und `Uhrfeder_Kern_Basis.stl` (entfällt, Schleifring statt Uhrfeder).

**Warum PETG:** Nur wo es nötig ist (ca. 255 g PETG grau oder schwarz, neue Rolle; mit Toleranzstreifen, ohne Boden. Der Boden kommt später mit ca. 50 g dazu).
- Die rechte Platte trägt den Motor. Das Motorgehäuse wird 50–70 °C warm, PLA wird ab ca. 55 °C weich.
- Die linke Platte trägt die Bremse, deren Spule im Betrieb dauernd Strom hat.
- Lagerschieber, Doppelrad, Z80 und Hülsen stehen dauernd unter Riemenzug, PLA würde dort kriechen.
- Der Boden trägt das ganze Schultermoment über 4 mm dicke Leisten und liegt nahe am Motor (Gutachten R1 W4).

Farbe: PETG grau oder schwarz (Entscheid 03.12.), damit der Plattenrand zwischen Säule und Wange dunkel ist wie im Entwurf. Weisses PETG ginge technisch auch, dann wird dieser Streifen weiss.

| Datei | Menge | Material | Wände | oben / unten | Infill | Stützen | Lage (so exportiert) | Nacharbeit |
|---|---|---|---|---|---|---|---|---|
| `Platte_R.stl` | 1 | PETG dunkel | 5 | 5 / 5 | 40 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze (Füsse, von unten), 1 M5-Einschmelzmutter (Parkanschlag), 4 Magnete aussen |
| `Platte_L.stl` | 1 | PETG dunkel | 5 | 5 / 5 | 40 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze Füsse, 2 Kabelkanal, 1 Nabe (Gewindestift), 1 M5-Einschmelzmutter, 4 Magnete |
| `Lagerschieber_R.stl`, `_L.stl` | je 1 | PETG dunkel | 6 | 5 / 5 | 60 % Gyroid | keine (Lagerbord: 2,6 mm Ring-Überhang, druckt ohne) | Innenseite unten, Lagersitz unten offen | 608 einpressen (Mass aus dem Toleranzstreifen), 1 M3-Einsatz in der Lasche |
| `Doppelrad_GT2Z72_3MZ16.stl` | 1 | PETG dunkel | 4 | 5 / 5 | 40 % Gyroid | keine | GT2-Seite unten | 2 × 688 von unten einpressen, Gleitbuchse SF-1 0810 oben einkleben |
| `Scheibe_3M_Z80.stl` | 1 | PETG dunkel | 4 | 5 / 5 | 40 % Gyroid | keine (Einsatzloch oben als Tropfen) | Seite zur Platte unten | D-Bohrung mit der Welle probieren, Mutter M3 von aussen in den Mutterschlitz schieben (für den Gewindestift M3 × 8) |
| `Bordscheibe_Z80.stl` | 1 | PETG dunkel | 3 | 4 / 4 (ganz voll) | 100 % | keine | Aussenseite unten, Distanzring 0,6 mm oben | 3 Löcher Ø 2,6 für Blechschrauben 2,2 × 6,5; wird erst nach dem 3M-Riemen aufgesetzt |
| `Motorkeil_1_0.stl` … `Motorkeil_4_0.stl` | je 1 (Satz 7 Stück, 1,0 bis 4,0 mm in 0,5-Schritten) | PETG dunkel | 3 | 4 / 4 | 100 % | keine, **Brim 3 mm** | Kragen unten (wie exportiert) | 3 Quetschrippen innen nicht entgraten; nach dem Spannen den passenden Keil einstecken, 1 Tropfen Sekundenkleber (Montage Schritt 11) |
| `Huelse_WZ_links.stl`, `_rechts.stl` | je 1 | PETG dunkel | 3 | – | 100 % | keine | stehend | – |
| `_nicht_drucken/Boden.stl` (**erst nach Schleifring-Halterung**) | 1 | **PETG dunkel** (Gutachten R1 W4) | 5 | 5 / 5 | 40 % Gyroid | **ja, nur unter den 4 Leisten hinten** (4 mm hoch): Baum (auto), «nur auf Druckbett», Schwellenwinkel 30° | Unterseite unten | Zentrierring einkleben, 6 Magnete (Fuss 4, Rücken 2) |
| `Zentrierring_D65.stl` | 1 | PLA grau | 4 | 4 / 4 | 100 % | keine | flach | in die Nut des Bodens kleben (Sekundenkleber), Rundlauf prüfen |
| `Querjoch.stl` | 1 | PLA grau | 4 | 5 / 5 | 40 % Gyroid | keine | **Oberseite unten** | 3 M3-Einsätze (2 Laschen, 1 oben für den Riemenschutz), 2 Magnete |
| `Riemenschutz.stl` | 1 | PLA grau | 3 | 4 / 4 | 20 % Gyroid | keine | flach (Seite unten) | 1 Magnet unten in der Strebe |
| `_nicht_drucken/Uhrfeder_Kern_Basis.stl` | 0 | – | – | – | – | – | – | **nicht drucken** (Uhrfeder wird durch einen Schleifring ersetzt, Gutachten R1 K1) |
| `Deckel_Rinne_Boden.stl` | 1 | PLA grau | 3 | 4 / 4 | 100 % | keine | Deckelfläche unten | – |
| `Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 20 % Gyroid | keine | geschlossene Seite unten | – |
| `Deckel_Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 100 % | keine | Deckelfläche unten | – |
| `Schale_Wange_R.stl`, `_L.stl` | je 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» | **offene Innenseite unten** (Aussenfläche oben, bleibt sauber) | je 4 Magnete in die Zapfen |
| `Schale_Fuss.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» | offene Rückseite unten | 5 Magnete (4 Zapfen, 1 Gegenmagnet Riemenschutz) |
| `Schale_Ruecken.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, wenig:** Baum (auto), «nur auf Druckbett» (ca. 8 cm², 3 mm hoch, an den Plattenausschnitten) | auf der Seite liegend (diese Seite ist später von der Wange verdeckt) | 4 Magnete |

**Warum die Schalen Stützen brauchen:** Sie sind innen hohl und haben grosse Decken (bis 100 mm weit), dazu Magnetzapfen, die von der Decke herunterhängen. In jeder anderen Lage lägen die Stützen auf der sichtbaren Aussenseite. In der gewählten Lage ist die Aussenseite oben, die Stützen stehen nur innen auf dem Bett, und man sieht ihre Spuren nach dem Einbau nicht.

**Warum der Boden Stützen braucht:** Hinten hat er unter den Plattenfüssen 4 Leisten, die 4 mm über der Unterseite beginnen. Darunter liegen im Arm die Ränder der Schalen, darum können sie nicht bis aufs Bett reichen. Die Stütze ist 4 mm hoch und liegt auf einer Fläche, die man nicht sieht (dort sitzen die Köpfe der M3-Schrauben).

**Magnete:** einen Tropfen Sekundenkleber in die Tasche. **Polung vor dem Kleben prüfen:** Gegenstück aufsetzen, die Magnete müssen sich anziehen.

**Zuerst als Testteile drucken** (vor allem anderen):

`Toleranzstreifen_PETG.stl` (PETG dunkel, 3 Wände, 4/4, 100 %, keine Stützen, flach wie exportiert, ca. 38 g). Vorne von links nach rechts Sitz 608 Ø 22,10 / 22,20 / 22,30, hinten Sitz 688 Ø 16,10 / 16,20 / 16,30 und Gleitbuchse Ø 10,05 / 10,10 / 10,15 (R2: Buchsenlöcher weiter rechts, 3,8 mm Wand zum 688-Loch); rechts die D-Bohrung der Z80 und 2 Löcher für M3-Einschmelzgewinde. Die abgeschrägte Ecke liegt beim kleinsten Mass. Probieren und melden, welches Mass jeweils passt (Lager: stramm eindrücken, hält von selbst). Danach passe ich die Teile an, falls nötig.

`Doppelrad_GT2Z72_3MZ16.stl`:
- 688-Lager einpressen und die Gleitbuchse einkleben. Prüfen, ob die Wand zwischen Buchse und Zahngrund (ca. 1,0 mm) dicht und ganz ist.
- GT2- und 3M-Riemen auflegen und von Hand ziehen: Greifen die 16 Zähne sauber?
