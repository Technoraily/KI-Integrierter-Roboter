# Testteil Uhrfeder – Druckeinstellungen und Ablauf (10.12.2026)

Skript `cad/skripte/testteil_uhrfeder.py`. Bilder `cad/renders/testteil_uhrfeder.png` (mit Dose J2) und `testteil_uhrfeder_kern.png` (ohne Dose).
Zweck: Kabelband der Uhrfeder J2/J3 in Originalgrösse von Hand drehen, **bevor** Z72 und Kern-Kassette gedruckt werden.

Drucker BambuLab A1, Düse 0,4, Basis «0.20mm Standard @BBL A1». Material PLA (Farbe egal, Testteil). Alle Teile 1 Körper (im STL nachgezählt), ohne Stützen.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Gewicht ca. | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Grundplatte_Kern.stl` | 1 | PLA | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach, Kern nach oben (wie im Modell). Die Rille unten ist 10 mm breit: kurze Brücke | 30 g | Zapfen Ø 7,9: 608 muss leicht saugend aufgehen, sonst Zapfen mit Schleifpapier nacharbeiten |
| `Dose_J2.stl` | 1 | PLA | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | **umgedreht**: Boden (im Modell oben, mit dem Lagerrand) auf dem Bett, Wand nach oben | 22 g | 608 von der offenen Seite in den Sitz Ø 22,2 drücken (bis zum Rand) |
| `Dose_J3.stl` | 1 | PLA | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | wie Dose_J2 | 25 g | wie Dose_J2 |

## Teile dazu
- 1 Kugellager 608 (aus dem Bestand, wird später wieder verwendet).
- Kabelband: zuerst ein Probeband (z. B. 3 Lagen Flachbandkabel oder 13 Litzen 0,25 mm² nebeneinander, mit Kapton- oder Gewebeband zu 16 × 3,6 verbunden). Länge J2 ca. 486 mm, J3 ca. 586 mm, plus je 60 mm für die Enden.
- 2 Kabelbinder 2,5 × 100.

## Ablauf
1. Inneres Bandende in die Tasche des Kerns, die Litzen unten durch die Platte in die Rille, mit dem Kabelbinder durch die 2 Schlitze festbinden (Klemmsteg).
2. Band locker um den Kern wickeln, äusseres Ende durch den Bandaustritt der Dose, mit dem zweiten Kabelbinder an der Öse aussen festbinden.
3. Dose mit dem 608 auf den Zapfen setzen. Das Band so wickeln, dass es bei **Zeiger auf 0°** (langer Strich) halb zwischen Kern und Dose liegt: 0° entspricht im Arm J2 = +20° bzw. der Mitte von J3.
4. **Reibung:** Kofferwaage mit einer Schnur am Zeiger (r ca. 42) einhängen, Kraft beim langsamen Drehen ablesen (Drehmoment = Kraft × 0,042 m). Grenze: unter ca. 5 N (0,2 Nm), das ist weniger als 1 % des Moments am Gelenk (Motor 0,64 Nm × 72).
5. Dose langsam in beide Richtungen drehen, bis das Band am Kern bzw. an der Dosenwand ganz anliegt. Winkel an der Skala ablesen (Striche alle 30°, 0° lang).
6. **Melden:** Hub gesamt in Grad (Ziel J2 ≥ 140° + Reserve, gerechnet ca. 309°; J3 ≥ 245°, gerechnet ca. 379°), ob das Band irgendwo klemmt oder nach oben herausdrückt, wie schwer es dreht, und ob 37 Litzen durch die Tasche passen.
