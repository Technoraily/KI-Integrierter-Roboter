# Säule J2 (Schulter V6, Stand 05.12.2026)

CAD: `cad/skripte/saeule_j2.py` (Gerüst, Räder, Wellen, Kabelweg, Magnete; Komponente `Saeule_J2`), `saeule_j2_schalen.py` (Schalen; `Saeule_J2_Schalen`), Form `schulter_v6_gestaltung.py`, Bauraum `saeule_j2_bauraum.py`. Prüfungen: `saeule_j2_ueberhang.py` (Überhang je Teil und Lage), `saeule_j2_stl.py` (Export in Drucklage, Körper gezählt). Stückliste: [stuecklisten/saeule-j2.md](stuecklisten/saeule-j2.md). STL: `cad/export/stl/Saeule_J2/` mit `Druckeinstellungen.md`. Renders: `cad/renders/saeule_j2_*.png`.

Reihenfolge im Fusion-Python: `basis_j1.py`, `arm_gestaltung_v4.py`, dann `saeule_j2.py`, `saeule_j2_schalen.py`, `saeule_j2_ueberhang.py`, `saeule_j2_stl.py`; Testteil `saeule_j2_testteile.py` (PETG-Toleranzstreifen).

**Gutachten:** Runde 1 (03.12.) 5/10, Runde 2 (03.12.) 6/10, Runde 3 (05.12.) 7/10, **Runde 4 (05.12., ausnahmsweise Schlussrunde) 7/10 mit der Aussage «nach K7 und W-neu 11: 8/10 ohne weitere Runde»**. Alles eingearbeitet (siehe unten «Änderungen nach Gutachten Runde 1 / 2 / 3 / 4»).

## Aufbau

- **Antrieb 72:1** in drei Riemenstufen, nur zwei Achsen (J2 und Welle Z):
  - GT2 20:72 (Riemen 326 oder 328 mm, 10 mm breit) vom Motor auf das **Doppelrad**.
  - 3M 16:80 (318 mm, 15 mm) vom Doppelrad auf die **Scheibe Z80** auf Welle Z.
  - 5M 18:72 (410 mm, 25 mm) vom **Ritzel auf Welle Z** zur Scheibe im Oberarm.
- **Doppelrad** (GT2 Z72 + 3M Z16, ein Druckteil) läuft lose auf der festen J2-Achse:
  - innen auf 2 × 688ZZ unter dem GT2-Kranz,
  - aussen auf einer Gleitbuchse SF-1 0810 im 3M-Teil.
- **Motor** 60 mm, Doppelwelle: liegt quer in der Mitte, innen an die rechte Platte geschraubt, mit **2 Schrauben vorne** (versenkt) in Langlöchern, Weg **+1 … −2 mm** (+ = zu J2 hin; spannt GT2). Nach dem Spannen hält ein gedruckter **Motorkeil** im Langloch die Lage formschlüssig. Die hinteren Flanschlöcher liegen hinter dem Plattenrand, dort liegt der Flansch nur flach auf. Die **Bremse** sitzt auf der hinteren Welle, im Durchgang der linken Platte (Platzhalter, Datenblatt fehlt).
- **Gerüst:**
  - Zwei Platten (8 mm, PETG). Ihr Kragen bildet den dunklen Streifen zwischen Säule und Wange.
  - Der Boden (8 mm, **PETG**) steht mit dem eingeklebten **Zentrierring Ø 65** im Teller und ist mit **4 × M5** angeschraubt. Die Platten stehen auf je 2 Füssen und sind von unten mit M3 verschraubt.
  - Oben hinten verbindet das **Querjoch** die Platten. Es trägt auch den Riemenschutz.
  - Zwischen den Platten gibt es sonst keinen freien Platz für Querverbindungen (Motor, Riemen, Schieber, Arm). Darum zieht die J2-Achse die Platten oben zusammen.
- **Welle Z** (D-Welle Ø 8):
  - Sie läuft in 2 × 608 in **Lagerschiebern**. Nach unten gezogen, spannen sie 3M und 5M zusammen, mit je einer Sechskantschraube **M3 × 20** von unten (Gabelschlüssel 5,5). Weg 2 mm nach oben (Riemen auflegen) und 3,2 mm nach unten (spannen).
  - Das Ritzel 5M (gekauft) sitzt in der Mitte, die Z80 (gedruckt, D-Bohrung, Gewindestift auf die Fläche) aussen rechts. Ihr äusserer Bord ist eine **lose Bordscheibe** (3 Blechschrauben), damit der 3M-Riemen von aussen aufgeschoben werden kann.
- **Parkanschlag:** M5 × 16 mit O-Ring 5 × 2 in jeder Platte. Er greift in eine Bogennut der Oberarmscheiben, der Arm schwenkt so von −47,5° bis +92°.
- **Riemenschutz:** Band 1,5 mm über dem 5M-Riemen zwischen den Armscheiben (1,9 mm Luft). Oben ist er mit M3 ins Querjoch geschraubt, unten hält ihn ein Magnet auf der Fuss-Schale.
- **Kabel:**
  - **Kabel-Uhrfeder: reicht nicht** (Gutachten R1 K1, nachgerechnet: höchstens ca. ±97° statt ±170°). **Entscheid Nutzer 03.12.: Schleifring.** Gesucht: Kapsel-Schleifring Körper ≤ Ø 26 × 100 mm (sitzt im Hohlzapfen Ø 30 der Basis), Flansch ≤ Ø 55, ≥ 36 Kreise à 2 A, wenn möglich mit USB-2.0-Kanal. Halterung und Umbau der Dose folgen, sobald das Modell feststeht. Die Uhrfeder-Teile (Kern, Dose) bleiben bis dahin im CAD, **nicht drucken**.
  - Danach läuft das Band in einer **offenen Rinne mit Klipsdeckel** über den Boden, durch die Kerbe der linken Platte und im **Kanal in der linken Wange** hoch bis z 178. Alle Bögen haben R 20.
- **Schalen** (PLA weiss, 2 mm Wand, Magnete 6 × 3): Wange R und L (seitlich ab), Fuss (nach vorn ab), Rücken (nach oben ab). Aussen genau die freigegebene Form V6, ausser der 2 mm flacheren Schräge oben hinten an beiden Wangen (Entscheid Nutzer). **Rücken und Fuss seit 15.12.2026 neu** (`saeule_j2_ruecken_fuss.py`): Seiten ganz eben mit 2,5-mm-Fase oben, gleichmässige 2-mm-Wand, ohne Stützen druckbar. Der Fuss hat eine einzige ebene Oberseite (vorne 45°-Fase statt der 20°-Nase, dort bis 3 mm höher als V6; Oberarm über J2 −50…+90° mindestens 6 mm frei) und wird flach darauf gedruckt; der Riemenschutz liegt mit seiner Strebe darauf. Fuss mit 3 Magneten zum Boden und 1 zum Riemenschutz, Rücken mit 2 Magneten zum Querjoch und 1 in der Bodenleiste hinten.

## Montage (Reihenfolge im CAD geprüft)

Alle Einschiebewege wurden im CAD mit verschobenen Teilen geprüft: Platte R mit Motor senkrecht, Platte L seitlich, Welle Z von rechts, J2-Achse von links. Ebenso der Werkzeugweg für die 4 M5 von oben und die Fussschrauben von unten. Nirgends stösst etwas an. Motor und Bremse sind in den Lagen +1, 0, −1 und −2 mm frei (05.12.).

1. **Vorbereiten:** zuerst den **Toleranzstreifen in PETG** drucken und die Masse bestätigen (für die PETG-Teile wichtig: D-Welle und Einsätze; 608, 688 und Buchse sitzen seit 07.12. in PLA-Teilen). Dann alle Einsätze einschmelzen, Magnete einkleben (Polung!), 608 in die Lagerschieber und 688 ins Doppelrad pressen, Gleitbuchse einkleben, Zentrierring in die Nut des Bodens kleben.
2. **Motor vorbereiten:**
   - **Gewindetiefe** in den Flanschlöchern messen (Messschieber-Tiefenmass). Bei 4,5 mm M3 × 8 nehmen, bei 6 mm oder mehr M3 × 10.
   - Die vordere Welle auf **höchstens 21 mm** ab Flansch kürzen (Trennscheibe, entgraten).
   - GT2-Ritzel **mit der Nabe zum Motor** aufsetzen: Zahnkranz **10,5–20,5 mm ab Motorflansch** (= 2,5–12,5 mm ab Aussenseite der Platte). Gewindestifte festziehen, später kommt man nicht mehr hin.
3. **Boden auf dem Tisch:** Platte R mit dem Motor (2 Schrauben aus Schritt 2 mit Scheibe in den versenkten Langlöchern, noch locker, Motor **ganz nach vorn zu J2**, Lage +1) **senkrecht von oben** auf die Füsse setzen und von unten mit 2 × M3 × 10 **mit Scheibe** verschrauben.
4. **Platte L seitlich von aussen** einschieben. Die hintere Motorwelle geht dabei durch den grossen Durchgang. Dann von unten 2 × M3 × 10 mit Scheibe. Erst danach die Bremse von aussen auf die hintere Welle (Halter folgt).
5. **Querjoch** von oben zwischen die Platten, je 1 × M3 × 10 von aussen in die Senkung der Platten.
6. **Säule auf den Teller:** Zentrierring in die Nabe setzen (Kabel durch die Mitte, siehe Schleifring), dann **4 × M5 × 20 von oben**. Das geht nur jetzt: Über zwei der Schrauben liegt später Welle Z.
7. **Lagerschieber** von aussen in die Fenster (die 60°-Flanke verhindert das Durchfallen), Spannschrauben M3 × 20 von unten nur ansetzen, Schieber **ganz oben**.
8. **Oberarm-Paket** (Gutachten Oberarm R1 K1, im CAD als Bewegung geprüft 10.12.): **ausserhalb der Säule** vormontieren:
   - Z72 mit Kabeldose: 608 in die Nabe, 5M-Riemen und Riemenschutz auf den Zahnkranz (das Band umschliesst die Scheibe auf 232°, zwischen den Platten lässt es sich nicht mehr aufschieben).
   - Innenrohr einlegen, Gelenkscheibe R mit dem zweiten 608 aufsetzen. Die 6 × M3 × 20 **erst handfest**, dann einen Ø-8-Stab (oder die J2-Achse) durch beide Lager stecken, damit die Lager fluchten, und dann über Kreuz anziehen (Gutachten W3). **Später kommt man nicht mehr an diese Schrauben** (sie liegen hinter der Säulenplatte R).
   - Uhrfeder-Band in die Dose legen (aussen durch den Bandaustritt, innen lose; Testteil Uhrfeder), Distanzring J2 (1,8) mit etwas Fett an den Innenring des rechten Lagers kleben.
   - Arm auf **J2 = +20°** (Mitte des Bereichs −52…+92) stellen: Marke auf der Z72 zur Marke der Säulenplatte L. Paket **gerade von oben** zwischen die Platten senken (im CAD als Bewegung geprüft: frei, 0,2 mm Luft am Distanzring).
   - Die **Anschlagschrauben M5** (Parkanschlag) und der **Endschalter J2** (KW11 durch das Fenster von aussen, 2 × M2 × 12) kommen erst jetzt, vorher stehen sie im Weg.
9. **J2-Achse von links durch das noch leere Loch Ø 32,5** (Gutachten Oberarm R3: durch die D-Bohrung der Kassette passt das runde Achsende nicht): durch beide Armlager, Distanzring und Platte R, rechts Klemmscheibe. Die gefeilte Fläche links auf **25°** drehen (zeigt nach oben vorn, weg vom Kabelkanal).
9a. **Kern-Kassette J2 von aussen** (wie die Wickelfeder im Auto-Lenkrad): Litzen seitlich in die offene Tasche legen, Kassette mit der D-Bohrung über das gefeilte Achsende schieben, durch das Loch in die Dose, inneres Bandende in die Tasche, 3 × M3 × 12 anziehen. Die Tasche zeigt dann von selbst zum Kabelkanal (205°). Links Klemmscheibe auf den Flansch (sitzt auf der Fläche, greift nur ca. 300°: 2 Reserven bereithalten).
   - **Spiel vorher rechnen**, weil man Spitze und Ring nicht sieht: Innenabstand der Säulenplatten (Soll 70,0) und Paketlänge (Distanzring bis Innenring links) mit dem Messschieber messen. Ist das Spiel über 0,2 mm: Kassette abziehen (Achse bleibt drin), Passscheibe 8 × 12 × 0,1 oder 0,2 auf die Kernspitze. Ist es negativ: Kernspitze (0,6 hoch) abschleifen.
10. **Doppelrad** (ohne Riemen) aussen auf die Achse. **Anlaufscheibe und Klemmscheibe noch nicht** (der 3M-Riemen muss darüber).
11. **GT2-Riemen:** um das Motorritzel legen und von aussen axial auf die Z72 schieben (das Doppelrad hat aussen keinen Bord). Motor steht dabei ganz vorn (+1): mit 326 bleiben 2 mm Riemenlänge Luft, mit 328 4 mm.
    - **Gleich jetzt spannen** (Gutachten R3 K6: ab Schritt 12 deckt die Z80 die Motorschrauben und den Keil zu): Motor nach hinten (weg von J2) schieben, die 2 Motorschrauben anziehen.
    - **Motorkeil:** Auf der Seite zu J2 bleibt zwischen dem runden Bund des Motors (Ø 22) und dem Langloch eine Lücke (1 bis 4 mm). Den dicksten Keil aus dem Satz nehmen, der mit leichtem Druck hineingeht (3 Quetschrippen innen nehmen bis 0,4 mm Spiel auf), mit der Spitze voran von aussen einstecken, bis der Kragen auf der Platte aufliegt, einen Tropfen Sekundenkleber an den Kragen. So kann der Motor nicht mehr zu J2 wandern, auch wenn die Schrauben nachlassen.
12. **Welle Z von rechts** einschieben: durch Schieber R, Hülse, Ritzel 5M (5M-Riemen darüber), Hülse, Schieber L; Klemmscheibe links. Vorher an der Z80 eine **Mutter M3** von aussen in den Mutterschlitz schieben (über der D-Fläche). **Z80 ohne Riemen** aufschieben (Innenbord zur Platte), so drehen, dass das Fenster mit dem Gewindeloch oben ist, und den Gewindestift **M3 × 8** durch dieses Fenster in die Mutter auf die D-Fläche drehen. Inbus 1,5: kurzer Schenkel im Loch, der lange Schenkel zeigt durch das Fenster nach aussen (die Bordscheibe ist noch nicht drauf), so stört die Länge des kurzen Schenkels nicht. Gewindestifte des 5M-Ritzels auf die Fläche.
13. **3M-Riemen** (Schieber ganz oben): **gleichzeitig und parallel** von aussen auf Z16 und Z80 schieben (keine Bordscheibe im Weg, kein Schrägzug). Dann die **Bordscheibe** auf die Z80 setzen, 3 × Blechschraube 2,2 × 6,5. Danach an der J2-Achse **Anlaufscheibe und Klemmscheibe** aufsetzen.
14. **Spannen:**
    - Lagerschieber mit den Spannschrauben nach unten ziehen. Das spannt 3M und 5M. **Feinabgleich:** Der rechte Schieber sitzt direkt neben der Z80 und bestimmt vor allem die 3M-Spannung, beide zusammen die 5M-Spannung. **Grenze: Höhenunterschied der beiden Schieber höchstens 0,3 mm** (= ⅔ Umdrehung M3; schräg stehende Welle Z ca. 0,4°). Reicht das nicht, passen die Riemenlängen schlecht zusammen: anderen 3M-Riemen nehmen. Sollwerte nach Frequenz des freien Trums (Handy-App) wie bei J1, Werte folgen mit dem ersten Aufbau.
    - GT2 ist schon in Schritt 11 gespannt. **Wartung:** Zum Nachspannen des GT2 müssen Bordscheibe, 3M-Riemen und Z80 wieder ab (Schritte 13 → 12 rückwärts).
15. **Riemenschutz** oben mit M3 × 8 ins Querjoch schrauben. Kabel in Rinne und Wangenkanal legen, Deckel aufklipsen. Parkanschlag-Schrauben mit O-Ring eindrehen.
16. **Schalen** aufsetzen: Fuss nach hinten aufschieben, Rücken von oben, Wangen seitlich. Alle halten mit Magneten.

## Prüfungen (03.12.2026)

| Prüfung | Ergebnis |
|---|---|
| Körper je Teil | jeder Körper der Säule und der Schalen = 1 (lumps), alle 29 STL (21 Teile, 7 Motorkeile, Testteil; davon 2 in `_nicht_drucken/`) = je 1 zusammenhängender Körper (05.12. nachgezählt) |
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

**Änderungen nach Gutachten Runde 2 (05.12., Protokoll `docs/reviews/2026-12-03-saeule-j2.md`, Abschnitt Runde 2):**
- **K4 GT2 ohne Spielraum:** Motorweg jetzt **+1 … −2 mm** (`HUB_MOTOR` 1,5, `MO_VERSATZ` −0,5). Mit 326 straff bei 0 und Auflegen bei +1 (2 mm Luft), mit 328 straff bei −1. Die gekürzte Welle (≤ 21 mm, Ende y 56) bleibt in allen Lagen vor der Z80 (ab y 58). Im CAD geprüft: Motor, Bremse und Ritzel in +1 / 0 / −1 / −2 ohne Berührung, Motor zum 5M-Ritzel 4,4 mm.
- **Dabei gefunden (nicht im Gutachten):** Die Bremse streifte schon im alten Weg (−1 … −2) den Kragen der Platte L und die Wangenschale L. Jetzt Durchgang und hintere Öffnung auch im Kragen, Wangenschale L innen 0,5 mm frei um die Bremse in allen Lagen. Die Haut der Schale bleibt aussen ganz (geprüft, Restwand dort ca. 1,2 mm; die Bremse ist noch ein Platzhalter Ø 40 × 30).
- **K5 3M auflegen:** Z80 ohne äusseren Kegelbord, dafür **Bordscheibe_Z80** (PLA seit 07.12., Ø 78,5 × 1,2, 3 Blechschrauben 2,2 × 6,5 in den Speichen bei r 21). 3M wird parallel auf Z16 und Z80 geschoben (Schritt 13).
- **W-neu 2 Boden:** erledigt am 13.12.: Schleifring entfällt, `Boden.stl` ist ohne Dose neu (Kabelloch Ø 30, Fase 4 mm, Rinne ab r 14, Wände ab r 19) und liegt im Hauptordner. Nur `Uhrfeder_Kern_Basis.stl` bleibt in `_nicht_drucken/`.
- **W-neu 3 Motor:** Senkung Ø 7,8; Schraubenlänge nach gemessener Gewindetiefe (M3 × 8 oder × 10); **Motorkeil** als Satz 1,0 … 4,0 mm (formschlüssig gegen Wandern). Keil im CAD in Lage 0 kollisionsfrei (0,3 mm zum Motor, 1,8 mm zum GT2-Riemen, 2,7 mm zum Ritzel). Zwischen Senkung und Schieberfenster bleiben in Lage +1 ca. 6,7 mm (die Fensterseite zum Motor ist gerade, nicht schräg; Gutachten R3 korrigiert).
- **W-neu 4:** Ritzellage ab Motorflansch angegeben (Schritt 2).
- **W-neu 5 Boden-Leisten:** Rippe 8 × 10 mm auf jeder Leiste (x −81 … −73, |y| 23 … 34,8), 0,2 mm Luft zur Platte. Ohne Querschraube: Am gleichen Ort sitzt aussen der Fuss mit seinem senkrechten Einsatz, eine Querschraube hätte ihn gekreuzt. Fussschrauben jetzt M3 × 10.
- **W-neu 6 axiale Sicherung:** Z80 mit Gewindestift M3 × 6 radial auf die D-Fläche (Einsatz, Tropfenloch), Klemmscheiben an der Z80 entfallen. J2-Achse 1,2 mm länger (133,2 mm, bestellen 133), die Wangenschale R ist innen Ø 18 getascht (Restwand mindestens 0,9 mm, geprüft); hinter der Klemmscheibe stehen jetzt 2,1 mm Welle.
- **W1 Grenze Feinabgleich:** Schieber höchstens 0,3 mm Höhenunterschied (Schritt 14).
- **W7 Wärme:** Grenzwert Innenfläche der PLA-Rückenschale **höchstens 50 °C** nach 60 min Halten. Liegt sie darüber: Rückenschale in PETG oder Lüftungsschlitze in der Kerbe.
- **Klein:** Toleranzstreifen Buchsenlöcher auf x 69 / 83 / 97 (3,8 mm Wand). Querjoch: 45°-Konsole unter der Lasche (Überhangprüfung: Stelle weg). Überhangprüfung meldet jetzt auch alles flacher als 60° (`ERGEBNIS60`). Kommentare (`Y_DR`, Fussschrauben, Kopfdatum) und `parameter.md`-Lochbild korrigiert. Herkunft der 100 N beim Parkanschlag in der Lastrechnung.
- Die Klemmscheibe Z80 innen entfällt ganz, damit auch ihr Konflikt mit dem GT2-Riemen.
- **Noch offen aus R2:** Einsatzlöcher Querjoch rund (Ø 4, unkritisch); Schleifring-Anforderungen W-neu 1 (siehe Offen).

**Änderungen nach Gutachten Runde 3 (05.12., 7/10, letzte Runde):**
- **K6 Reihenfolge:** GT2 spannen, Motorschrauben anziehen und Keil setzen direkt nach dem Auflegen (Schritt 11), weil die Z80 danach Schrauben und Keil verdeckt. Wartungshinweis in Schritt 14.
- **W-neu 7 Keil hält nicht spielfrei:** 3 **Quetschrippen** (0,4 mm) innen auf Höhe des Bundes, dazu ein Tropfen Sekundenkleber. Quetschrippen sind bei gedruckten Presssitzen üblich und nehmen das Spiel der 0,5-mm-Stufen auf.
- **W-neu 8 Keil streift die GT2-Trums:** Bogen ±22° statt ±30°. Im CAD in Lage 0: Keilkörper 2,7 mm zum Ritzel, 3,3 mm zum Riemen; beim Einstecken zählt der Kragen: mindestens 1,4 mm zu den Zahnspitzen (Gutachten R4 gerechnet).
- **W-neu 9 Gewindestift Z80 greift zu wenig:** Einsatz sitzt tiefer (bis r 7), Gewindestift **M3 × 8** (ca. 4,5 mm im Einsatz).
- **W-neu 10 Riemen ohne Spiel zwischen den Borden:** Bordscheibe mit 0,5-mm-Distanzring auf den Speichen (jetzt 15,55 mm Platz für 15 mm). Bordscheibe wird mit der Aussenseite auf dem Bett gedruckt. Die Wangenschale R ist im ganzen Drehbereich von Bordscheibe und Schraubenköpfen 1 mm frei, Restwand der Schale dort mindestens 1,4 mm (geprüft).
- **Klein:** Anlaufscheibe zusammen mit der Klemmscheibe (Schritt 13); Blechschrauben auf r 22,5 (3,6 mm Wand); Einsatzloch der Nabe L als Tropfen; Brim-Angabe in den Druckeinstellungen; Achslänge überall 133 mm; Prüftabelle; Rippe 7–10 MPa; Abstand Senkung–Fenster 6,7 mm.
- **Geprüft nach dem Einarbeiten (Fusion):** alle Körper 1 Lump, alle 29 STL je 1 Körper, Motor/Bremse/Ritzel in Lage +1 / 0 / −1 / −2 ohne Berührung, neue Teile ohne Kollision, Überhänge neu nur 45°-Tropfen.

**Änderungen nach Gutachten Runde 4 (05.12., ausnahmsweise Schlussrunde, 7/10, «nach K7/W-neu 11: 8/10»):**
- **K7 Einsatz in der Z80 nicht einschmelzbar** (Loch zeigt ins Fenster, Lötkolben hat nur 13 mm Platz): jetzt **Sechskantmutter M3 im Mutterschlitz**, axial von aussen eingeschoben (wie bei vielen gedruckten Riemenscheiben). Schlitz z 7,2 … 9,8 über der Welle: 3,6 mm Wand zur D-Fläche, 3,5 mm zur Fensterkante. Die Bordscheibe deckt den Schlitz ab. Gewindestift M3 × 8 greift über die ganze Mutter (2,4 mm). Ein Einsatz weniger.
- **W-neu 11 Inbus passt nicht durch das Fenster:** Der Schlüssel wird umgekehrt gehalten: kurzer Schenkel im Loch, langer Schenkel axial durch das Fenster nach aussen (vor der Bordscheibe). Der Knick liegt dann bei r ca. 25, innerhalb des Fensters (r 14 … 28).
- **Klein:** «Spitze voran» beim Keil; Keil-Lastrechnung ±22° (ca. 7 MPa); Kragenabstand beim Einstecken genannt; Distanzring 0,6 mm (3 Schichten statt 0,48); Kommentare im Skript; Kopfzeilen und PETG-Absatz in Stückliste/Druckeinstellungen.
- **Geprüft (Fusion):** alle Körper 1 Lump, alle STL je 1 Körper, Schale 1,0 mm frei zur Bordscheibe.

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
| Gleitbuchse, Wand | 1,0 mm PLA (seit 07.12., vorher PETG) zwischen Buchse und Zahngrund | **Testteil** (Doppelrad zuerst drucken) |
| Parkanschlag | Herkunft der 100 N (R2): Armmoment in Parklage 11,8 Nm · cos 47,5° = 8,0 Nm, auf 2 Stifte r 46 mm = 87 N je Stift, aufgerundet 100 N. Arm liegt auf, Strom aus, Getriebe-Reibung nicht abgezogen. M5, 6 mm Hebel | 87 MPa (8.8: 640 MPa) |
| Anschlag mit vollem Strom (Fehlerfall, Gutachten R1 W5) | 0,64 Nm × 72 × 0,65…0,9 = 30–41 Nm, zwei Stifte r 46 | 330–450 N je Stift, 370–500 MPa: hält 8.8 knapp. **Darum Referenzfahrt nur mit reduziertem Strom**, Endschalter vor dem Anschlag |
| Bock Spannschraube (R1 W3) | 260 N, 5,6 mm Hebel, Querschnitt 14 × 10 | ca. 6 MPa (PETG, Schichtfuge) |
| Boden-Leiste mit Rippe (R2 W-neu 5) | Zug hintere Fussschraube ca. 195 N; Leiste 4 mm + Rippe 10 mm (T-Querschnitt, |y| 24 … 35) statt 4-mm-Platte | Widerstandsmoment ca. 4- bis 10-mal grösser, Spannung grob 7–10 MPa statt 20–30 (Gutachten R3 nachgerechnet; PETG vertretbar, volle Last nur gestreckt mit Nutzlast) |
| Motorkeil (R2 W-neu 3) | Riemenzug im Fehlerfall ca. 120 N auf den Bund Ø 22 × 2 mm, Bogen ±22° (ca. 8,5 mm Anlage) | ca. 7 MPa Flächenpressung (PETG) |

## Offen

- **Schleifring J1:** Modell wählen (Nutzer prüft Preise), dann Halterung im Hohlzapfen und Umbau der Dose. Anforderungen ergänzt (Gutachten R2 W-neu 1):
  - **Flansch an der drehenden Säule** (Boden) festschrauben; die andere Seite im festen Hohlzapfen nur mit **Verdrehsicherung mit Spiel** (Lasche in Schlitz, ca. 0,5 mm), nie beidseitig starr.
  - Litzen AWG 26 (bei 2 A üblich), Länge beider Seiten notieren, Zugentlastung beidseitig.
  - Freie Länge im Hohlzapfen unten mit `basis_j1.py` nachmessen, wenn das Modell feststeht.
  - USB 2.0 nur mit ausgewiesener USB-Spezifikation des Rings.
  - **Vor dem Kauf besprechen:** Variante Treiber auf der Drehseite (durch den Ring nur 24 V/GND je 2–3 Ringe und Bus/USB, 8–12 Kreise statt 36; weniger Störquellen für die Treiber-Diagnose). Hängt am Kabelkonzept.
  - Umbau danach: Dose und Schlitz aus dem Boden, Flanschsitz mit Lochkreis, Verdrehsicherung in der Basis, Rinnenanfang anpassen, Boden neu exportieren.
- **Gutachten Runde 3** (letzte).
- **Bremse:** Datenblatt fehlt, darum gibt es noch keinen Halter. Lösen von Hand und Strom bei 24 V sind ebenfalls offen.
- **Kaufteile messen:**
  - 5M-Ritzel: Nabe und Borde, danach evtl. die Hülsen anpassen.
  - Motor: Eckfase und Länge der hinteren Welle; vordere Welle auf ≤ 21 mm kürzen.
  - Toleranzstreifen PETG: beste Masse für 608, 688, Buchse, D-Welle, Einsätze.
  - GT2-Riemen: 326 oder 328 in 10 mm Breite erhältlich? Gewindetiefe im Motorflansch.
- **Mit dem Oberarm festlegen:**
  - Seitenscheiben einzeln anschraubbar (wegen des Riemenschutzes).
  - Gabel-Fuss innen bis 76 mm um J2 offen.
  - Bogennut für den Parkanschlag.
  - ~~Kabelübergabe in den Arm und Endschalter J2~~ erledigt 10.12. (`oberarm-j3.md`): Platte L hat jetzt das Loch Ø 32,5 und 3 Einsätze (von aussen) für die Kern-Kassette J2 (Uhrfeder, seit Gutachten Oberarm R2; Nabe L entfällt), Fenster und Wand für den Endschalter J2 und eine Kabelbinder-Öse; untere Lasche des Wangenkanals auf z 130. Bild `cad/renders/saeule_platte_l_kabel_j2.png`.
- **Optik:** entschieden 03.12.: PETG dunkel (neue Rolle), damit der Plattenrand dunkel bleibt; 07.12.: **schwarz**, passend zum Sockel (Basis: Sockelgehäuse und Motorkasten aus PLA schwarz). **14.12.: PETG weiss** (Nutzer): weisses PETG ist vorhanden, der Plattenrand wird weiss wie die Schalen.
