# Druckeinstellungen Säule J2

Stand 03.12.2026, CAD `cad/skripte/saeule_j2.py` + `saeule_j2_schalen.py`, Export `saeule_j2_stl.py`. **Die STL liegen schon in Drucklage** (die Seite, die aufs Bett gehört, ist unten). Im Slicer nicht drehen, nur auf dem Bett verteilen. Jedes Teil ist genau 1 Körper (in Fusion und im STL nachgezählt).

Gemeinsam: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI. **Stützen AUS**, ausser in der Tabelle steht etwas anderes. Brücken (Magnettaschen Ø 6,2, Nut des Zentrierrings 3 mm, Einsatzlöcher) brauchen keine Stützen.

**Warum PETG:** Nur wo es nötig ist (PETG weiss, Vorrat 1 kg, ca. 210 g gebraucht).
- Die rechte Platte trägt den Motor. Das Motorgehäuse wird 50–70 °C warm, PLA wird ab ca. 55 °C weich.
- Die linke Platte trägt die Bremse, deren Spule im Betrieb dauernd Strom hat.
- Lagerschieber, Doppelrad, Z80 und Hülsen stehen dauernd unter Riemenzug, PLA würde dort kriechen.

Hinweis zur Farbe: Im Entwurf sind die Platten dunkel, ihr Rand ist zwischen Säule und Wange als Streifen sichtbar. Mit PETG weiss wird dieser Streifen weiss. Wer es wie im Entwurf will, nimmt PETG grau oder schwarz (Rolle ca. CHF 20, siehe Stückliste).

| Datei | Menge | Material | Wände | oben / unten | Infill | Stützen | Lage (so exportiert) | Nacharbeit |
|---|---|---|---|---|---|---|---|---|
| `Platte_R.stl` | 1 | PETG weiss | 5 | 5 / 5 | 40 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze (Füsse, von unten), 1 M5-Einschmelzmutter (Parkanschlag), 4 Magnete aussen |
| `Platte_L.stl` | 1 | PETG weiss | 5 | 5 / 5 | 40 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze Füsse, 2 Kabelkanal, 1 Nabe (Gewindestift), 1 M5-Einschmelzmutter, 4 Magnete |
| `Lagerschieber_R.stl`, `_L.stl` | je 1 | PETG weiss | 6 | 5 / 5 | 60 % Gyroid | keine (Lagerbord: 2,6 mm Ring-Überhang, druckt ohne) | Innenseite unten, Lagersitz unten offen | 608 einpressen (Ø 22,20 liegend), 1 M3-Einsatz in der Lasche |
| `Doppelrad_GT2Z72_3MZ16.stl` | 1 | PETG weiss | 4 | 5 / 5 | 40 % Gyroid | keine | GT2-Seite unten | 2 × 688 von unten einpressen, Gleitbuchse SF-1 0810 oben einkleben |
| `Scheibe_3M_Z80.stl` | 1 | PETG weiss | 4 | 5 / 5 | 40 % Gyroid | keine | Seite zur Platte unten | D-Bohrung mit der Welle probieren |
| `Huelse_WZ_links.stl`, `_rechts.stl` | je 1 | PETG weiss | 3 | – | 100 % | keine | stehend | – |
| `Boden.stl` | 1 | PLA grau | 5 | 5 / 5 | 40 % Gyroid | **ja, nur unter den 4 Leisten hinten** (4 mm hoch): Baum (auto), «nur auf Druckbett», Schwellenwinkel 30° | Unterseite unten | Zentrierring einkleben, 6 Magnete (Fuss 4, Rücken 2) |
| `Zentrierring_D65.stl` | 1 | PLA grau | 4 | 4 / 4 | 100 % | keine | flach | in die Nut des Bodens kleben (Sekundenkleber), Rundlauf prüfen |
| `Querjoch.stl` | 1 | PLA grau | 4 | 5 / 5 | 40 % Gyroid | keine | **Oberseite unten** | 3 M3-Einsätze (2 Laschen, 1 oben für den Riemenschutz), 2 Magnete |
| `Riemenschutz.stl` | 1 | PLA grau | 3 | 4 / 4 | 20 % Gyroid | keine | flach (Seite unten) | 1 Magnet unten in der Strebe |
| `Uhrfeder_Kern_Basis.stl` | 1 | PLA grau | 3 | 4 / 4 | 20 % Gyroid | keine | Flansch unten | – |
| `Deckel_Rinne_Boden.stl` | 1 | PLA grau | 3 | 4 / 4 | 100 % | keine | Deckelfläche unten | – |
| `Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 20 % Gyroid | keine | geschlossene Seite unten | – |
| `Deckel_Kabelkanal_Wange.stl` | 1 | PLA grau | 3 | 4 / 4 | 100 % | keine | Deckelfläche unten | – |
| `Schale_Wange_R.stl`, `_L.stl` | je 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» | **offene Innenseite unten** (Aussenfläche oben, bleibt sauber) | je 4 Magnete in die Zapfen |
| `Schale_Fuss.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, nur innen:** Baum (auto), «nur auf Druckbett» | offene Rückseite unten | 5 Magnete (4 Zapfen, 1 Gegenmagnet Riemenschutz) |
| `Schale_Ruecken.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | **ja, wenig:** Baum (auto), «nur auf Druckbett» (ca. 8 cm², 3 mm hoch, an den Plattenausschnitten) | auf der Seite liegend (diese Seite ist später von der Wange verdeckt) | 4 Magnete |

**Warum die Schalen Stützen brauchen:** Sie sind innen hohl und haben grosse Decken (bis 100 mm weit), dazu Magnetzapfen, die von der Decke herunterhängen. In jeder anderen Lage lägen die Stützen auf der sichtbaren Aussenseite. In der gewählten Lage ist die Aussenseite oben, die Stützen stehen nur innen auf dem Bett, und man sieht ihre Spuren nach dem Einbau nicht.

**Warum der Boden Stützen braucht:** Hinten hat er unter den Plattenfüssen 4 Leisten, die 4 mm über der Unterseite beginnen. Darunter liegen im Arm die Ränder der Schalen, darum können sie nicht bis aufs Bett reichen. Die Stütze ist 4 mm hoch und liegt auf einer Fläche, die man nicht sieht (dort sitzen die Köpfe der M3-Schrauben).

**Magnete:** einen Tropfen Sekundenkleber in die Tasche. **Polung vor dem Kleben prüfen:** Gegenstück aufsetzen, die Magnete müssen sich anziehen.

**Zuerst als Testteil drucken** (vor allem anderen): `Doppelrad_GT2Z72_3MZ16.stl`.
- 688-Lager einpressen und die Gleitbuchse einkleben. Prüfen, ob die Wand zwischen Buchse und Zahngrund (ca. 1,0 mm) dicht und ganz ist.
- GT2- und 3M-Riemen auflegen und von Hand ziehen: Greifen die 16 Zähne sauber?
