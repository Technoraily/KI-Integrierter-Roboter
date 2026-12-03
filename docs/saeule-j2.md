# Säule J2 (Schulter V6, Stand 03.12.2026)

CAD: `cad/skripte/saeule_j2.py` (Gerüst, Räder, Wellen, Kabelweg, Magnete; Komponente `Saeule_J2`), `saeule_j2_schalen.py` (Schalen; `Saeule_J2_Schalen`), Form `schulter_v6_gestaltung.py`, Bauraum `saeule_j2_bauraum.py`. Prüfungen: `saeule_j2_ueberhang.py` (Überhang je Teil und Lage), `saeule_j2_stl.py` (Export in Drucklage, Körper gezählt). Stückliste: [stuecklisten/saeule-j2.md](stuecklisten/saeule-j2.md). STL: `cad/export/stl/Saeule_J2/` mit `Druckeinstellungen.md`. Renders: `cad/renders/saeule_j2_*.png`.

Reihenfolge im Fusion-Python: `basis_j1.py`, `arm_gestaltung_v4.py`, dann `saeule_j2.py`, `saeule_j2_schalen.py`, `saeule_j2_ueberhang.py`, `saeule_j2_stl.py`; Testteil `saeule_j2_testteile.py` (PETG-Toleranzstreifen).

**Gutachten:** Runde 1 (03.12.) 5/10, Befunde eingearbeitet (siehe unten «Änderungen nach Gutachten Runde 1»); Runde 2 steht aus.

## Aufbau

- **Antrieb 72:1** in drei Riemenstufen, nur zwei Achsen (J2 und Welle Z):
  - GT2 20:72 (Riemen 326 mm, 10 mm breit) vom Motor auf das **Doppelrad**.
  - 3M 16:80 (318 mm, 15 mm) vom Doppelrad auf die **Scheibe Z80** auf Welle Z.
  - 5M 18:72 (410 mm, 25 mm) vom **Ritzel auf Welle Z** zur Scheibe im Oberarm.
- **Doppelrad** (GT2 Z72 + 3M Z16, ein Druckteil) läuft lose auf der festen J2-Achse:
  - innen auf 2 × 688ZZ unter dem GT2-Kranz,
  - aussen auf einer Gleitbuchse SF-1 0810 im 3M-Teil.
- **Motor** 60 mm, Doppelwelle: liegt quer in der Mitte, innen an die rechte Platte geschraubt, mit **2 Schrauben vorne** (versenkt) in Langlöchern, Weg 2 mm nur weg von J2 (spannt GT2). Die hinteren Flanschlöcher liegen hinter dem Plattenrand, dort liegt der Flansch nur flach auf. Die **Bremse** sitzt auf der hinteren Welle, im Durchgang der linken Platte (Platzhalter, Datenblatt fehlt).
- **Gerüst:**
  - Zwei Platten (8 mm, PETG). Ihr Kragen bildet den dunklen Streifen zwischen Säule und Wange.
  - Der Boden (8 mm, **PETG**) steht mit dem eingeklebten **Zentrierring Ø 65** im Teller und ist mit **4 × M5** angeschraubt. Die Platten stehen auf je 2 Füssen und sind von unten mit M3 verschraubt.
  - Oben hinten verbindet das **Querjoch** die Platten. Es trägt auch den Riemenschutz.
  - Zwischen den Platten gibt es sonst keinen freien Platz für Querverbindungen (Motor, Riemen, Schieber, Arm). Darum zieht die J2-Achse die Platten oben zusammen.
- **Welle Z** (D-Welle Ø 8):
  - Sie läuft in 2 × 608 in **Lagerschiebern**. Nach unten gezogen, spannen sie 3M und 5M zusammen, mit je einer Sechskantschraube **M3 × 20** von unten (Gabelschlüssel 5,5). Weg 2 mm nach oben (Riemen auflegen) und 3,2 mm nach unten (spannen).
  - Das Ritzel 5M (gekauft) sitzt in der Mitte, die Z80 (gedruckt, D-Bohrung) aussen rechts.
- **Parkanschlag:** M5 × 16 mit O-Ring 5 × 2 in jeder Platte. Er greift in eine Bogennut der Oberarmscheiben, der Arm schwenkt so von −47,5° bis +92°.
- **Riemenschutz:** Band 1,5 mm über dem 5M-Riemen zwischen den Armscheiben (1,9 mm Luft). Oben ist er mit M3 ins Querjoch geschraubt, unten hält ihn ein Magnet auf der Fuss-Schale.
- **Kabel:**
  - **Kabel-Uhrfeder: reicht nicht** (Gutachten R1 K1, nachgerechnet: höchstens ca. ±97° statt ±170°). **Entscheid Nutzer 03.12.: Schleifring.** Gesucht: Kapsel-Schleifring Körper ≤ Ø 26 × 100 mm (sitzt im Hohlzapfen Ø 30 der Basis), Flansch ≤ Ø 55, ≥ 36 Kreise à 2 A, wenn möglich mit USB-2.0-Kanal. Halterung und Umbau der Dose folgen, sobald das Modell feststeht. Die Uhrfeder-Teile (Kern, Dose) bleiben bis dahin im CAD, **nicht drucken**.
  - Danach läuft das Band in einer **offenen Rinne mit Klipsdeckel** über den Boden, durch die Kerbe der linken Platte und im **Kanal in der linken Wange** hoch bis z 178. Alle Bögen haben R 20.
- **Schalen** (PLA weiss, 2 mm Wand, Magnete 6 × 3): Wange R und L (seitlich ab), Fuss (nach vorn ab), Rücken (nach oben ab). Aussen genau die freigegebene Form V6, ausser der 2 mm flacheren Schräge oben hinten an beiden Wangen (Entscheid Nutzer).

## Montage (Reihenfolge im CAD geprüft)

Alle Einschiebewege wurden im CAD mit verschobenen Teilen geprüft: Platte R mit Motor senkrecht, Platte L seitlich, Welle Z von rechts, J2-Achse von links. Ebenso der Werkzeugweg für die 4 M5 von oben und die Fussschrauben von unten. Nirgends stösst etwas an.

1. **Vorbereiten:** zuerst den **Toleranzstreifen in PETG** drucken und die Masse bestätigen (608, 688, Buchse, D-Welle, Einsätze). Dann alle Einsätze einschmelzen, Magnete einkleben (Polung!), 608 in die Lagerschieber und 688 ins Doppelrad pressen, Gleitbuchse einkleben, Zentrierring in die Nut des Bodens kleben.
2. **Motor vorbereiten:** GT2-Ritzel **mit der Nabe zum Motor** auf die vordere Welle, so dass der Zahnkranz bei 2,5–12,5 mm vor dem Flansch liegt, Gewindestifte festziehen (später kommt man nicht mehr hin). Die vordere Welle auf **höchstens 21 mm** ab Flansch kürzen (Trennscheibe, entgraten), sonst streift sie die Z80.
3. **Boden auf dem Tisch:** Platte R mit dem Motor (2 × M3 × 10 mit Scheibe in den versenkten Langlöchern, noch locker, Motor ganz nach vorn zu J2) **senkrecht von oben** auf die Füsse setzen und von unten mit 2 × M3 × 8 **mit Scheibe** verschrauben.
4. **Platte L seitlich von aussen** einschieben. Die hintere Motorwelle geht dabei durch den grossen Durchgang. Dann von unten 2 × M3 × 8 mit Scheibe. Erst danach die Bremse von aussen auf die hintere Welle (Halter folgt).
5. **Querjoch** von oben zwischen die Platten, je 1 × M3 × 10 von aussen in die Senkung der Platten.
6. **Säule auf den Teller:** Zentrierring in die Nabe setzen (Kabel durch die Mitte, siehe Schleifring), dann **4 × M5 × 20 von oben**. Das geht nur jetzt: Über zwei der Schrauben liegt später Welle Z.
7. **Lagerschieber** von aussen in die Fenster (die 60°-Flanke verhindert das Durchfallen), Spannschrauben M3 × 20 von unten nur ansetzen, Schieber **ganz oben**.
8. **Oberarm-Paket** (folgt mit dem Oberarm): Scheibe 5M Z72, 5M-Riemen und Riemenschutz **ausserhalb zusammenstecken** (das Band umschliesst die Scheibe auf 232°, zwischen den Platten lässt es sich nicht mehr aufschieben) und als Paket von oben zwischen die Platten setzen. Danach die Seitenscheiben des Oberarms einzeln anschrauben. Vorgabe Oberarm.
9. **J2-Achse von links** durch Nabe L, Platte L, Oberarm, Platte R. Gewindestift M3 × 6 in der Nabe L eindrehen, bis er auf der Achse ansteht (ca. 1 mm versenkt).
10. **Doppelrad** (ohne Riemen) aussen auf die Achse, Anlaufscheibe, Klemmscheibe.
11. **GT2-Riemen:** um das Motorritzel legen und von aussen axial auf die Z72 schieben (das Doppelrad hat aussen keinen Bord). Motor steht dabei ganz vorn.
12. **Welle Z von rechts** einschieben: durch Schieber R, Hülse, Ritzel 5M (5M-Riemen darüber), Hülse, Schieber L; Klemmscheibe links. Die **Z80 mit aufgelegtem 3M-Riemen** aufschieben, das freie Riemenende liegt dabei lose um die Z16; dann den 3M-Riemen axial auf die Z16 schieben (Schieber oben, 2 mm Luft). Klemmscheiben an der Z80. Gewindestifte des 5M-Ritzels auf die Fläche.
13. **Spannen:**
    - Lagerschieber mit den Spannschrauben nach unten ziehen. Das spannt 3M und 5M. **Feinabgleich:** Der rechte Schieber sitzt direkt neben der Z80 und bestimmt vor allem die 3M-Spannung, beide zusammen die 5M-Spannung. Sollwerte nach Frequenz des freien Trums (Handy-App) wie bei J1, Werte folgen mit dem ersten Aufbau.
    - Motor nach hinten (weg von J2) schieben, das spannt GT2. Dann die 2 Motorschrauben anziehen.
14. **Riemenschutz** oben mit M3 × 8 ins Querjoch schrauben. Kabel in Rinne und Wangenkanal legen, Deckel aufklipsen. Parkanschlag-Schrauben mit O-Ring eindrehen.
15. **Schalen** aufsetzen: Fuss nach hinten aufschieben, Rücken von oben, Wangen seitlich. Alle halten mit Magneten.

## Prüfungen (03.12.2026)

| Prüfung | Ergebnis |
|---|---|
| Körper je Teil | jeder Körper der Säule und der Schalen = 1 (lumps), alle 20 STL = 1 zusammenhängender Körper |
| Kollision | nichts überschneidet sich. Erwartet sind nur: Riemen, die an ihren Rädern anliegen, Achsen in ihren Bohrungen, Schalenrand bündig auf dem Kragen (0 mm dick) und Platzhalter des Bauraummodells. |
| In der Form V6 | ja. Fuss und Wangen ganz; Rücken mit gewollter Kerbenfüllung. Sichtbar offen nur der Riemendurchgang zum Arm. |
| Schwenkbereich | −47,5° bis +92° frei (Parkanschlag), nicht verändert |
| Überhang | Druckteile ohne Stützen ausser den Schalen (innen) und den 4 Bodenleisten, begründet in `Druckeinstellungen.md`. Kleine Rest-Überhänge: Tropfenlöcher, 45°-Kegel, Rastnasen, Ring 2,6 mm am Lagerbord der Schieber. |
| Montage | siehe oben, alle Wege frei |

**Änderungen nach Gutachten Runde 1 (03.12., Protokoll `docs/reviews/2026-12-03-saeule-j2.md`):**
- **K1 Uhrfeder** zu kurz → Schleifring (Entscheid Nutzer), Halterung folgt.
- **K2 Schraubenköpfe im GT2-Riemen:** Schraubenköpfe jetzt als Körper geprüft. Motorschrauben vorne und Querjoch-Schrauben 3,5 mm versenkt (M3 × 10), kein Kopf berührt Riemen, Räder oder Schalen (Motor in allen Lagen 0 … −2). Dabei gefunden: Die **hinteren Motorschrauben** lagen hinter dem Plattenrand (nur 2-mm-Kragen) und ausserhalb der Form V6 → entfallen, Motor mit 2 Schrauben vorne.
- **K3 Riemen auflegen:** Doppelrad ohne äussere Borde (GT2 führt das Motorritzel, 3M die Z80), Schieber 2 mm nach oben, neue Reihenfolge (Schritte 10–12).
- **W1:** Motorweg nur noch 0 … −2 (weg von J2); Ritzel Nabe zum Motor, Welle ≤ 21 mm.
- **W2:** Feinabgleich 3M/5M über die zwei Schieber (Schritt 13), keine Spannrolle. Schrägstellung der Welle Z dabei höchstens ca. 0,2° (608 verträgt das, nicht am Datenblatt geprüft).
- **W3:** Bock der Spannschraube 10 mm hoch (σ ca. 6 statt 15 MPa), Schraube M3 × 20.
- **W4:** Boden in PETG, Scheiben unter den Fussschrauben. Die Leisten bleiben 4 mm (dicker geht wegen der Schalenkerbe nicht), Restrisiko im Gutachten R2 bewerten.
- **W5:** Referenzfahrt J2 nur mit reduziertem Strom und Endschalter vor dem Anschlag (Vorgabe Software/Endschalter).
- **W6:** Testteil Toleranzstreifen PETG (`Toleranzstreifen_PETG.stl`) vor allen PETG-Teilen.
- **W7:** Rückenschale mit 3 mm Luft um Motor und Bremse; Haltestrom im Treiber auf 50 % absenken; Motortemperatur nach 60 min Halten messen.
- **W8:** Riemenschutz als Paket mit Scheibe und Riemen (Schritt 8).
- **W9:** Querjoch-Laschen 12 mm breit (4 mm Wand um den Einsatz).
- **Klein:** Anlaufbund Ø 10, Anlaufscheibe 8 × 14 × 0,5, Welle Z links 2 mm Überstand. Aussen an J2 (0,9 mm) und Z80 (0,4 mm) begrenzt die Schale den Überstand: flache Klemmscheiben. Lagerbord des Schiebers bleibt flach 1 mm (Kegel würde das Lager nicht mehr axial halten).

**Im Zuge der Prüfung geändert (03.12. abends):**
- **Platte L:** Der vordere Fuss sitzt jetzt aussen. Vorher lag er innen, und die Platte lag nicht flach auf dem Bett.
- **Zentrierring:** jetzt ein eigenes Teil (eingeklebt), sonst lag der Boden nicht flach.
- **Riemenschutz-Strebe:** so breit wie das Band (±13), vorher hing sie im Druck 4 mm frei.
- **Boden:** Es gab innere Flächen aus dem Zuschnitt, diese sind behoben.
- **Gleitbuchse im Doppelrad:** siehe Lastrechnung.

## Lastrechnung (grob, Handrechnung)

Last: J2 bis 11,8 Nm (1 kg gestreckt), Untersetzung 3,6 · 5 · 4 = 72. Riemenvorspannung angenommen je Trum: GT2 20 N, 3M 50 N, 5M 60 N.

| Stelle | Rechnung | Ergebnis |
|---|---|---|
| **Doppelrad-Lager (vorher)** | Moment am Doppelrad 11,8 / 20 = 0,59 Nm. 3M-Zug 0,59 / 7,64 mm = 77 N + 2 × 50 = 177 N, 17 mm neben dem Lagerpaar (Abstand 5 mm). | äusseres 688: **ca. 740 N > C0 ≈ 570 N**, zu viel |
| **Doppelrad mit Gleitbuchse (jetzt)** | gleiche Kräfte, abgestützt bei y 47 (688) und y 70,5 (Buchse) | Buchse ca. 160 N (Flächenpressung 2 MPa, zulässig ca. 80), 688 ca. 80 N |
| J2-Achse Ø 8 | 5M-Zug 206 + 120 N + Arm 30 N mittig zwischen den Platten (78 mm): M = 6,8 Nm; W = 50 mm³ | **σ ≈ 135 MPa** (Silberstahl, Streckgrenze ≥ 400 MPa) |
| J2-Achse aussen | Doppelrad 240 N, ca. 20 mm neben Platte R | σ ≈ 95 MPa, Durchbiegung < 0,03 mm |
| Platte, Achsloch | ca. 420 N auf Ø 8 × 9 mm (Platte + Bund) | 5,6 MPa (PETG, weit unter der Grenze) |
| Welle Z, Lager 608 | Z80 aussen 25 mm über dem rechten Lager, 3M 177 N + 5M 330 N | rechter Schieber ca. 400 N (608 C0 1,37 kN) |
| Spannschraube Schieber | senkrechter Anteil der Riemenzüge auf den rechten Schieber | ca. 260 N auf M3-Einsatz (Ausreissen ca. 500–1000 N) |
| Gleitbuchse, Wand | 1,0 mm PETG zwischen Buchse und Zahngrund | **Testteil** (Doppelrad zuerst drucken) |
| Parkanschlag | ca. 100 N auf M5, 6 mm Hebel (Arm liegt auf, Strom aus) | 87 MPa (8.8: 640 MPa) |
| Anschlag mit vollem Strom (Fehlerfall, Gutachten R1 W5) | 0,64 Nm × 72 × 0,65…0,9 = 30–41 Nm, zwei Stifte r 46 | 330–450 N je Stift, 370–500 MPa: hält 8.8 knapp. **Darum Referenzfahrt nur mit reduziertem Strom**, Endschalter vor dem Anschlag |
| Bock Spannschraube (R1 W3) | 260 N, 5,6 mm Hebel, Querschnitt 14 × 10 | ca. 6 MPa (PETG, Schichtfuge) |

## Offen

- **Schleifring J1:** Modell wählen (Nutzer prüft Preise), dann Halterung im Hohlzapfen und Umbau der Dose.
- **Gutachten Runde 2.**
- **Bremse:** Datenblatt fehlt, darum gibt es noch keinen Halter. Lösen von Hand und Strom bei 24 V sind ebenfalls offen.
- **Kaufteile messen:**
  - 5M-Ritzel: Nabe und Borde, danach evtl. die Hülsen anpassen.
  - Motor: Eckfase und Länge der hinteren Welle; vordere Welle auf ≤ 21 mm kürzen.
  - Toleranzstreifen PETG: beste Masse für 608, 688, Buchse, D-Welle, Einsätze.
  - GT2-Riemen 326: Ist die Länge erhältlich?
- **Mit dem Oberarm festlegen:**
  - Seitenscheiben einzeln anschraubbar (wegen des Riemenschutzes).
  - Gabel-Fuss innen bis 76 mm um J2 offen.
  - Bogennut für den Parkanschlag.
  - Kabelübergabe in den Arm und Endschalter J2.
- **Optik:** entschieden 03.12.: PETG grau oder schwarz (neue Rolle), damit der Plattenrand dunkel bleibt.
