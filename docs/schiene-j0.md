# Schiene J0 mit Werkzeugablage und Waage

Stand 22.12.2026: Form, Holzbrett und Platz **vom Nutzer freigegeben**, alle Druckteile konstruiert, **Gutachten R1 6/10** ([Bericht](reviews/2026-12-23-schiene-j0.md)), noch nichts gedruckt. CAD: `cad/skripte/schiene_j0.py` (Form: `schiene_j0_bauraum.py`). [Stückliste](stuecklisten/schiene-j0.md) · [Druckeinstellungen](../cad/export/stl/Schiene_J0/Druckeinstellungen.md) · [Bohrplan](zeichnungen/Bohrplan_Schiene_J0.pdf)

![Schiene mit Arm](../cad/renders/schiene_j0.png)

## Aufbau

| Teil | Lösung |
|---|---|
| Unterbau | Holzbrett 1520 × 325 × 18 mm, Ansatz 180 × 115 mm für die Waage. Gesamt 1,52 × 0,44 m |
| Führung | 2 × MGN12, 1200 mm, je 2 Wagen MGN12H, Abstand 160 mm. Fahrweg ±500 mm |
| Schlitten | Holzplatte 295 × 190 × 18 mm auf 2 gedruckten Blöcken. Die Basis J1 wird wie heute festgeschraubt |
| Antrieb | NEMA 23, Zahnrad HTD-3M mit 24 Zähnen (72 mm je Umdrehung), Riemen 15 mm. NEMA 17 passt mit Zwischenplatte |
| Riemen | steckt an beiden Schlittenenden in einem gezahnten Schlitz. Gespannt wird rechts mit einer M4-Schraube, Spannweg 8 mm |
| Enden | je ein Endschalter (Klick bei ±501 mm) und ein Gummipuffer (Berührung bei ±503 mm) |
| Kabel | Schleppkette liegt auf der Seite in einer flachen Wanne hinter der hinteren Führung |
| Ablage | 3 Plätze. Die Werkzeugplatte fährt waagrecht ein, **1,5 mm über der Auflage** (geht von 0 bis 2,9 mm, seitlich ±1 mm); zwei Zungen liegen über ihren schrägen Kanten und halten sie unten, wenn der Arm abhebt (23.12.) |
| Waage | Wägezelle 5 kg im Sockel, Teller Ø 100 |

## Tempo

Ziel **1 m/s und 2 m/s²**: 1 Meter in ca. 1,5 s. Gerechnet mit typischen Motordaten (1,9 Nm, 3 A, 36–48 V), 12 kg bewegter Masse, 16 N Reibung (Annahme) und 1,5-facher Reserve. Mit NEMA 17 an 24 V sind es ca. 2,5 s.

- **Grenze ist der Arm:** Bei 2 m/s² mit 1 kg am gestreckten Arm hat J1 noch 1,5-fache Sicherheit, J2 1,34-fache. Bei 3 m/s² hätte J1 keine Reserve mehr. Mit angelegtem Arm oder ohne Last geht mehr.
- Beim Anfahren mit 2 m/s² zieht der Riemen ca. 40 N, zulässig sind 168 N.
- **Aufprall bei vollem Tempo:** ca. 6 J, am Puffer grob 1000 N. Das soll nie vorkommen: immer zuerst langsam referenzieren, Fahrweg in der Steuerung begrenzen, beide Schalter als harte Grenze.

## Geprüft (CAD, 22.12.2026)

- 22 verschiedene Druckteile, je 1 Körper, alle Löcher offen, druckbar ohne Stützen.
- Keine Kollision der festen Teile untereinander und beim Fahren von −500 bis +500 mm.
- Arm holt Werkzeuge aus allen 3 Plätzen: eingefahren, 45 mm abgehoben und 95 mm herausgezogen frei (Schlitten bei +400 bis +500 mm, Kamera zeigt zum Arm). Nur diese Stellungen sind geprüft, nicht die Wege dazwischen.
- Waage: frei, wenn Werkzeug und Teil zusammen mindestens ca. 95 mm lang sind. Kürzer stösst die Handverkleidung an die Ablage.
- Kippen: 15,5 Nm vom gestreckten Arm mit 1 kg. **Brett am Tisch festschrauben oder mit Zwingen halten**, lose ist die Sicherheit nur ca. 1,8, beim schnellen Fahren weniger.

## Zusammenbau in Kürze

1. Mittellinie auf das Brett zeichnen. Hintere Führung genau 80 mm daneben schrauben, vordere mit der Schienenlehre setzen.
2. Wagenblöcke auf die Wagen schrauben (M3 × 8, sie greifen 3 mm: nicht länger). Schlitten von Hand schieben: er muss überall leicht laufen.
3. Riemenhalter und Kettenhalter unter die Schlittenplatte, dann die Platte auf die Blöcke, danach die Basis J1.
4. Zahnrad auf die Motorwelle, Motor in den Bock, Bock und Umlenkung aufs Brett.
5. Riemen links in den Schlitz schieben, um Motor und Umlenkung führen, rechts einschieben, Deckel drauf. Mit der M4-Schraube spannen.
6. Schalter, Kette, Hauben, Ablage und Waage.

## Offen

- Probe drucken geht jetzt (Gutachten R1): Riemenhalter, Deckel, Umlenkrad.
- Aus Gutachten R1 behoben: K1 (Ablage und Werkzeugplatte, im CAD geprüft). **Noch offen:** W1 Holzschraube unter dem Zahnrad, W2 Pufferkraft ist 2400–4000 N statt «grob 1000 N», W3 Endschalter in Fahrtrichtung verstellbar machen, W4 Lagemasse im Bohrplan, W5 Luft am Kettenhalter, W6 Kettenteile erst nach Kauf der Kette, kleine Befunde. Dann Runde 2.
- Am Kaufteil messen: Wägezelle, Kette mit Anschlussstücken, Motorwelle, Gummipuffer, Zahnrad.
- Treiber: externer Treiber oder Steckplatz am Octopus Pro mit 48 V? Vor dem Kauf klären.
- Preise und Lieferung der 1200-mm-Führungen in die Schweiz prüfen. Verzug des Bretts mit der Messuhr messen.
- Kabelweg vom Kettenende zum Kabelausgang der Basis (hinten, M16) am Teil festlegen.
