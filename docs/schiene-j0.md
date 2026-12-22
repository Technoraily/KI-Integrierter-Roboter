# Schiene J0 mit Werkzeugablage und Waage

Stand 22.12.2026: **Form, Holzbrett und Platz vom Nutzer freigegeben, Druckteile in Arbeit.** CAD: `cad/skripte/schiene_j0_bauraum.py`. Kette: [schiene-kabelfuehrung.md](schiene-kabelfuehrung.md).

## Aufbau (Vorschlag)

| Teil | Vorschlag | Grund |
|---|---|---|
| Unterbau | Holzbrett 18 mm, 1340 × 325 mm, dazu ein Ansatz 180 × 440 mm für Ablage und Waage | günstiger als zwei Aluprofile, alles lässt sich mit Holzschrauben befestigen. **Abweichung vom Konzept 3.7 (Aluprofile), Entscheid Nutzer offen** |
| Führung | 2 × MGN12, 1200 mm, je 2 Wagen MGN12H, Abstand der Führungen 160 mm | 1200 mm reichen für 1000 mm Weg: Wagen aussen bei ±587,7 mm |
| Schlitten | Holzplatte 18 mm, 295 × 210 mm, auf 2 gedruckten Blöcken 22 mm | die Basis J1 wird wie heute mit Holzschrauben befestigt und bleibt unverändert |
| Antrieb | NEMA 17 40 mm am linken Ende, Ritzel GT2 20 Zähne, offener Riemen 10 mm, 3 m | wie im Konzept |
| Kabel | Schleppkette innen 15 × 20 mm, liegt auf der Seite in einer Rinne unter dem hinteren Überhang der Basis | nur 35 mm Höhe nötig, von vorn nicht zu sehen |
| Ablage | 3 Plätze, Abstand 100 mm, offene Gabeln zum Arm hin | Werkzeugplatte Ø 80 liegt auf dem Rand, der Arm fährt seitlich ein und hebt ab |
| Waage | Teller Ø 100 rechts vorn, Wägezelle mit HX711 im Sockel | Entscheid Nutzer 22.12.2026: Waage in der Ablage statt im Arm |

Gesamtlänge ca. **1,52 m**, Breite 0,33 m (am rechten Ende 0,44 m).

## Gerechnet (Massen geschätzt)

- Bewegte Masse ca. 12 kg. Kippmoment des gestreckten Arms mit 1 kg: 15,5 Nm, das sind ca. 48 N je Wagen, dazu ca. 29 N Gewicht.
- Antrieb bei 1 m/s² und 16 N Reibung (Annahme): 28 N am Riemen, 0,18 Nm am Motor, 1,6-fache Sicherheit. Höchstens 44 N, das ist die Grenze für GT2 10 mm.
- 200 mm/s brauchen 5 Umdrehungen je Sekunde, 1000 mm dauern gut 5 s.
- Steht das Brett lose auf dem Tisch, ist die Sicherheit gegen Kippen nach vorn nur ca. 1,8 (ohne Schwung). **Brett am Tisch festschrauben oder mit Zwingen halten.**
- Erreichbarkeit mit der Hand nach unten gerechnet: alle 3 Plätze und die Waage gehen mit dem Schlitten bei +350 bis +500 mm (`kinematik.py`). Kollisionen noch nicht geprüft.

## Offen

- Freigabe von Form und Holzbrett, Platz auf dem Tisch (1,52 m).
- Preis und Lieferbarkeit der 1200-mm-Führungen in die Schweiz (Suchergebnis: ca. 16 USD je Führung mit 2 Wagen, nicht geprüft).
- Kette, Wägezelle und Motor am gekauften Teil messen. Verzug des Bretts mit der Messuhr prüfen.
