# Oberarm und Ellbogen J3 (Stand 09.12.2026, tragendes Gerüst)

CAD:
- `cad/skripte/oberarm_j3.py`: echtes Gerüst, Komponente `Oberarm_J3`, darin der Unterarm-Fuss als Platzhalter (um J3 drehbar). Dazu `Kabelkern_J2_fest` und der Vorschlag `Aenderung_Saeule_Platte_L`.
- `cad/skripte/oberarm_j3_geruest_pruefung.py`: Prüfung.
- Vorstufe: `oberarm_j3_bauraum.py` und `oberarm_j3_pruefung.py` (Bauraum).

Bilder:
- `cad/renders/oberarm_j3_geruest_*.png`: links, rechts, iso, links_iso.
- `cad/renders/j2_kabeldose_erklaerung.png`: Kabel-Uhrfeder.
- `oberarm_j3_entscheid.png`, `j3_bereich_erklaerung.png`.

Reihenfolge im Fusion-Python:
1. `basis_j1.py`
2. `arm_gestaltung_v4.py`
3. `saeule_j2_bauraum.py` (Variante `gefaltet_mitte50`)
4. `saeule_j2.py`
5. `schulter_v6_gestaltung.py`
6. `W2 = 0.0; W3 = 0.0; exec(open(".../oberarm_j3.py").read())`
7. `oberarm_j3_geruest_pruefung.py`

## Entscheide (Nutzer, 09.12.2026)

| Frage | Entscheid | Folge |
|---|---|---|
| Breite am Ellbogen | **Variante A, 156 mm** (Schulter 158) | Platten y ±35…43 wie an der Säule. **Gleiche Teile wie J2**: Doppelrad, Welle Z, Lagerschieber, Z80 mit Bordscheibe, Ritzel 5M Z18, Z72, Riemen GT2 326, 3M 318, 5M 410 × 25. Untersetzung darum **72:1** (vorher 70:1). |
| J3-Bereich | **−105° … +135°** (Entscheid 22.12.2026, vorher −110°) (+ = Unterarm nach vorn, Richtung Tisch) | Software `GELENKBEREICH` und App `kira6.json` sind angepasst (App mit 2° Reserve). Bild: `j3_bereich_erklaerung.png`. |
| Motor-Buckel | **Buckel hinten, dafür +135°** | Motor 60 mm hinter der Armachse, ca. 20 mm über die Gelenkscheiben hinaus. Die Schale lässt den Motor hinten frei (22.12.2026). |
| Kabel über J3 | **Uhrfeder-Dose links am Ellbogen** | Links ist die Kabelseite, rechts laufen die Riemen. |
| Kabel über J2 (10.12.) | **Uhrfeder auch an J2**, Kern fest an der Säulenplatte L | Schlitz und Einsätze in der Säulenplatte L |
| Armlänge (10.12.) | **Unterarm 240** (Reichweite 500) | Oberarm unverändert; J2-Sicherheit 1,6 bei 1 kg |

## Aufbau des Gerüsts

Rahmen:
- **a**: entlang des Arms ab J2.
- **d**: quer in der Armebene (+ = vorn, wenn der Arm senkrecht steht).
- **y**: quer zur Armebene (+ = rechts, Riemenseite).
- Im Bauteil (bei J2 = 0) gilt x = d und z = 200 + a.

### Oberarm-Fuss an J2

Zwei Druckteile, beide drehen mit dem Arm:
- **Z72_J2_mit_Kabeldose**: Scheibe 5M Z72, 28 mm breit (y −14…14), gedrucktes U-Profil wie die gemessene Z90. Links gehören dazu die Gelenkscheibe (24-Eck, r 62,5) und die **Kabeldose** (r 37). Ein 60°-Kegel verbindet Zahnkranz und Scheibe. Gedruckt wird mit der Fläche y +14 auf dem Bett.
- **Gelenkscheibe_J2_R**: rechts, mit 6 × M3 × 20 (r 25) in Einsätzen der Z72 befestigt. Gedruckt mit der Innenseite (y 14) auf dem Bett, dann liegt die Fase oben.

Armlager und Achse:
- Zwei Armlager 608: links in der Nabe der Z72 (y −14…−7), rechts in der Gelenkscheibe (y 26…33).
- **Stapel auf der festen J2-Achse** (ohne Vorspannung, kein Zuganker; Achse mit Klemmscheiben gegen Wandern): Kern-Kassette (in der Platte L) | 608 | Innenrohr 8,5/11,6 (23.12.: 8,2 gedruckt zu eng) | 608 | Distanzring 1,8 | Platte R. Spiel mit Passscheiben 8 × 12 × 0,1/0,2 auf der Kernspitze.

Bogennut für den Parkanschlag:
- Auf beiden Aussenseiten, r 46, Anschläge bei J2 −52° und +92° (Software −50…+90).
- Der Stift M5 sitzt fest in den Säulenplatten.

### Platten

- 8 mm, y ±35…43. Platte R **PETG** (Motor J3), Platte L **PLA** (Entscheid Nutzer 10.12.).
- Gedruckt mit der Innenseite auf dem Bett. Bock und Nabe liegen aussen.
- Die Platten liegen auf Polstern der Gelenkscheiben (r 48…59,5) und sind mit M3 befestigt:
  - rechts 4 Schrauben (45/62/78/98°);
  - links 3 Schrauben (46/61/76°), weil daneben bei 90° der Bandaustritt liegt.

Umriss der Platten:
- Hülle aus Polster, Lagerschieber Z3, J3, Querjoch und (nur rechts) Motorflansch.
- Hinten ausgeschnitten, wo bei J2 = −52° die Wange der Säule liegt.

Weitere Teile an den Platten:
- Querjoch (a 78…98) mit 3 × M3 je Seite.
- Lagerschieber Z3 mit Spannbock wie an der Säule, 10° gedreht.
- Motor 17CS04A rechts: Flansch innen, 4 Schrauben in Langlöchern ±1,5, dazu der Motorkeil.

### J3

- **J3-Achse fest**: Ø 8 × 133, links in der Nabe mit Gewindestift, rechts Anlaufbund für das Doppelrad.
- **Unterarm-Fuss** (Platzhalter): gleiche Form wie der Oberarm-Fuss, aber:
  - Dose r **40**;
  - Bogennut r **48** (43…53), aussen davon die Nockenbahn des Endschalters;
  - keine Polster (die legt der Unterarm selbst fest).
- **Anschlag J3**: M5 × 16 mit Gummiring 5 × 2 in beiden Platten bei r 48 und **248°**, also hinten unter J3 (vorn sitzt der Endschalter, bei 270° läuft das Kabel).
  - Die Anschläge liegen bei **−106° / +136°** (Software −105…+135).

### Endschalter J2 und J3 (09.12. abends, Entwurf)

Prinzip wie J1 (`kabelkonzept.md`): Mikroschalter KW11 mit Rolle als **Öffner**, Referenz in der Mitte des Bereichs.
Bild `oberarm_j3_endschalter_j3.png` und `oberarm_j3_endschalter_j2.png`.
- Der Schalter liegt **aussen an der festen Platte L**. Die Rolle greift durch ein **Fenster** in der Platte auf eine **Nockenbahn** in der linken Fläche der drehenden Scheibe (r 55…61, Gutachten R1: ±0,8 mm breiter als die Rolle).
- Nocke **hoch** (y −34,3) = Schalter gedrückt = Gelenk über 0°. **Mulde** (y −30,5) = frei = Gelenk unter 0°. Dazwischen eine Rampe über 9° (3,8 mm Hub auf 9 mm Bogen).
- Weg an der Rolle: 3,3 mm (Klickpunkt nach 2,5 mm, also 0,8 mm Reserve).
- Halter: eine **Wand** (3,6 dick) aussen auf der Platte, mit der Platte gedruckt; Schalter mit 2 × M2 × 12 und Mutter.
- **J3**: Rolle bei 280° r 58 im Oberarm, neben dem Kabelbündel (ca. 4 mm Luft). Rund um das Fenster ist überall Plattenmaterial.
- **J2**: Rolle bei 235° r 58 an der Säulenplatte L (Teil des Vorschlags unten). Die untere Lasche des Kabelkanals der Wange sass genau dort (x −36 / z 149). **10.12.: Lasche nach z 130 verschoben** (`saeule_j2.py`, Einsatz M3 in der Platte mit), 3 mm über dem Klipsdeckel des Kanals, 8,2 mm unter der Schalterwand, ringsum ≥ 5,9 mm Plattenmaterial. Schalter, Rolle und Wand berühren jetzt nichts mehr von der Säule; Abstand zur Aussenhaut der Wangenschale (Platzhalter) 7,4 mm.
- Prüfung: beide Schalter sind **frei bis +2°** und **gedrückt ab +3°** über den ganzen Bereich (J2 −52…+92, J3 −106…+136).

## Kabel J2 und J3: Uhrfeder in der linken Gelenkscheibe

Prinzip wie die Wickelfeder im Lenkrad eines Autos, Bild `j2_kabeldose_erklaerung.png`:
- Der **Kern** steht fest. **J2:** Kassette, von aussen durch das Loch Ø 32,5 der Säulenplatte L gesteckt, Flansch aussen mit 3 × M3 × 12 (r 24); D-Bohrung auf der gefeilten Fläche der Achse. **J3:** mit 2 × M3 × 20 an die Oberarm-Platte L geschraubt, bevor diese aufgesetzt wird.
- Die **Dose** dreht mit.
- Dazwischen liegt ein flaches **Band aus Litzen** 0,25 mm² (Ø 1,2): 13 Litzen nebeneinander, 3 Lagen, also ca. 16 × 3,6 mm.
- J2 führt 37 Adern (Motoren J3…J6, Endschalter J3…J6, Bremse J3, Greifer, Wechsler, USB 4). J3 führt 29 Adern.

Hub (Formel aus Gutachten Säule R1 K1):
- (2·r_m − r_K − r_D) / t, mit r_m = √((r_K² + r_D²)/2).
- Davon praktisch ca. 77 %, weil das Band Luft braucht.

| Gelenk | Kern / Dose | Hub praktisch | gebraucht | Reserve |
|---|---|---|---|---|
| J2 | r 16 / r 37 | ca. **309°** | 140° | 2,2-fach |
| J3 | r 16 / r 40 | ca. **379°** | 245° | 1,55-fach |

Enden des Bandes:
- **Innen** endet das Band in einer **Tasche im Kern** (r 9…16, ±27°). Von dort gehen die Litzen als loses Bündel durch einen **Schlitz in der Platte** (r 11,5…16,5) nach aussen.
- **Aussen** tritt das Band bei 90° (zum Arm hin) aus der Dose. Das Bündel geht durch eine Kerbe (12 mm breit, erst ab r 48, also ausserhalb der Säule) auf die Aussenseite der Platte L. Dort läuft es gerade zum Schlitz unter J3.
- Zugentlastung aussen mit Kabelbindern.
- Prüfung: Ein Platzhalter des Bündels (10 × 10 mm) bleibt im ganzen J2-Bereich frei.

**Säulenplatte L** (10.12. in `saeule_j2.py` übernommen, Masse und Werkzeuge gemeinsam in `kw11_kern_j2.py`; J2 war noch nicht gedruckt):
- Loch Ø 32,5 für die Kern-Kassette (Nabe L entfällt) und 3 Einsätze M3 von aussen bei r 24 (45°, 115°, 295°). Der Flansch der Kassette ist beim Bündel (165…245°) ausgespart und vorn bei x +25,5 flach (Wangenschale), die Tasche zeigt zum Kabelkanal der Wange (205°).
- Fenster und Wand für den Endschalter J2 (Löcher M2 als Tropfen).
- **Kabelweg J2:** Das Bündel kommt oben aus dem Wangenkanal (x −46,5 / z 178), läuft frei (Ø 10) schräg zur Platte und liegt die letzten 18 mm flach (10 × 4,8) aussen auf der Platte bis in den Schlitz. Prüfkörper `Kabel_Platzhalter_J2_Saeule`: berührt nichts, im ganzen J2-Schwenk frei, 5 mm Luft zur Anschlagschraube M5, 8 mm zur Wangenschale. Bild `cad/renders/saeule_platte_l_kabel_j2.png`.
- **Zugentlastung:** Kabelbinder-Öse aussen auf der Platte neben dem Bündel (r 22, Tunnel 4 × 1,8, mitgedruckt). Der Binder geht durch den Tunnel und um das Bündel.
- Alles ohne Stützen, Platte 1 Körper, STL neu (`Platte_L.stl`, `Kabelkanal_Wange.stl`).

Risiken:
- USB 2.0 als 4 lose Litzen im Band ist ungeprüft. Besser ist ein flaches USB-Kabel als eine der Lagen.
- Die Reibung des Bandes ist unbekannt.
- Darum zuerst ein **Testteil** (`testteil_uhrfeder.py`, Bilder `cad/renders/testteil_uhrfeder.png` und `testteil_uhrfeder_kern.png`): Grundplatte mit Kern r 16 (Tasche wie Kassette J2, Rille und Kabelbinder-Schlitze unten = Klemmsteg für das innere Bandende, Gutachten R2 N9), Dose J2 (r 37) oder J3 (r 40) auf einem 608, Fenster im Boden, Zeiger und Skala alle 30°. Von Hand drehen und den Hub ablesen.

**Kabelweg Motor J3 und Endschalter J3** (Gutachten klein 8, 10.12.): Das Motorkabel (4 Adern) geht vom hinteren Motordeckel innen schräg unter dem Querjoch durch zum **Loch Ø 6** in der Platte L (x −14 / z 272, ringsum ≥ 3,5 mm Material), aussen kurz hoch und über der Öse r 70 ins Bündel. Prüfkörper `Kabel_Platzhalter_Motor_J3`: 1,3 mm Luft zum Querjoch, berührt sonst nichts. Das Kabel wird vor dem Crimpen des Steckers durchgezogen (ein JST-Stecker passt nicht durch Ø 6, Gutachten R3). Der Endschalter J3 sitzt schon aussen, seine 2 Adern gehen direkt ins Bündel.

## Prüfungen

| Prüfung | Ergebnis |
|---|---|
| Stand: alle Teile paarweise (Oberarm, Unterarm-Platzhalter, Kern, Säule J2, Schulter V6) | **keine Überschneidung** (erwartet nur Riemen auf Rädern, Z80/Welle wie Säule, Motorkeil mit Quetschrippen, Gummiring auf Schraube) |
| J2-Schwenk −52 … +92° (Anschläge), Schritt 5° | **frei**. Vorher stiessen die Platten bei −50/−45 an die Säule. Behoben mit hinterem Ausschnitt und Polster bis 104°. |
| J3-Schwenk, 1°-Schritte an den Enden | Zuerst greift der **Anschlag** (−112 / +137). Andere Teile berühren sich erst bei −113 / +138. |
| Fest gegen fest (10.12.): Kern J2, Schalter J2 und Zusatzwand gegen die Säule (Platte L mit Fenster) | **keine Überschneidung**; Abstand Schalter zur Aussenhaut 7,4 mm |
| Überhang und Körper (10.12., `oberarm_j3_ueberhang.py`) | alle 11 neuen Druckteile **1 Körper**, **ohne Stützen**: Z72 mit Dose auf der rechten Fläche (+y unten), nur Brücken 3 mm über den Zahnlücken und Lochdecken Ø 4; Platten innen unten, nur Tropfenlöcher (45°-Spitze) und eine 5-mm-Brücke am Bock; Kabelkerne mit der Plattenseite unten, Decke der Tasche als Brücke ca. 8 mm; Rohre, Ringe, Gelenkscheibe R, Querjoch nur Lochdecken. Kopien aus der Säule sind dort geprüft. |
| Nach Gutachten R1 und R2 (10.12.): Kern-Kassette J2, Polster r 53,5, Lippe Dose, Ösen, Passlöcher, Motorkabel J3 | Stand, J2-Schwenk, Fest gegen fest **frei**; Schalter frei bis +2° / gedrückt ab +3°; alle 11 Teile 1 Körper, stützfrei. **Einbau** (Prüfskript Abschnitt 5): Paket (Z72, Scheibe R, 2 × 608, Rohr, Distanzring) gerade von oben 150 mm abgesenkt und Kassette 60 mm axial von aussen eingeschoben: **keine Berührung** |
| Lastrechnung (`software/roboterarm`) | J2: 12,2 Nm bei 1 kg, Sicherheit **1,7**. J3: 5,4 Nm, verfügbar 13,1 Nm, Sicherheit **2,4**. |

## Lastrechnung J3 (Auslegung grosszügig)

Auslegung: statisch **8 Nm** (5,4 Nm × 1,5), Spitze **12 Nm** (Beschleunigung, Anfahren). Riemenwerte wie in `saeule-j2.md`.

| Stelle | Rechnung | Ergebnis |
|---|---|---|
| 5M 25 mm an Z72 (r 57,3) | 12 Nm / 0,0573 m | 209 N, zulässig ca. 447 N → **2,1-fach** |
| 3M 15 mm an Z80 (r 38,2) | 12 / 4 = 3 Nm an Welle Z3 → 3 / 0,0382 | 79 N, zulässig 168 N → **2,1-fach** |
| GT2 10 mm am Motorritzel (r 6,37) | 12 / 72 / 0,65 = 0,26 Nm → 40 N; Motor voll (0,42 Nm) 66 N | im Betrieb unter 44 N; nur der Fehlerfall (Motor voll gegen Anschlag) liegt darüber, wie an J2 |
| J3-Achse Ø 8 zwischen den Platten | 5M-Zug 209 N + ca. 20 N, ca. 15 mm neben den Platten | M ≈ 1,7 Nm je Seite → σ ≈ 35 MPa (Silberstahl ≥ 400 MPa) |
| J3-Achse aussen (Doppelrad) | GT2 66 N + 3M 79 N, ca. 20 mm neben Platte R | σ ≈ 57 MPa, Durchbiegung < 0,01 mm |
| Lochleibung Platte (8 mm) an der Achse | 230 N / 2 / (8 × 8 mm) | 1,8 MPa |
| **Fuss J2 → Platten** (neu, Gutachten R2 N7 nachgerechnet) | J2 höchstens ca. 21 Nm (12,2 × 1,7). Schlimmster Fall: alles über die 3 Schrauben links, r 53,5 → 21 / 0,0535 / 3 = 131 N je Schraube | Lochleibung **PLA** (Platte L) 131 / (3 × 4,5) ≈ 10 MPa (PLA ca. 50 MPa) → ca. 5-fach; Einsatz Ø 4 × 6,5: 5,0 MPa |
| **Gelenkscheibe R an Z72** (neu) | halbes Moment 10,5 Nm über 6 × M3 bei r 25 | 70 N je Schraube, Lochleibung 70 / (3 × 6,5) = 3,6 MPa → ca. 14-fach |
| Steifigkeit J3 | gleiche Riemen und Achsabstände wie J2 (gemessen ca. 17 Nm/°) | 5,4 Nm → ca. 0,3° → 1,4 mm am Flansch (250 mm), Ausgleich in der Software wie J2 |
| Halten ohne Strom | Motor kleiner als an J2 (dort fällt der Arm ohne Strom ab 6,6 Nm) | J3 fällt mit 1 kg vermutlich ab, darum **Rücklauftest** am ersten Aufbau, danach Entscheid Bremse |

### Arm länger? (Idee Nutzer 09.12., gerechnet 10.12.; **Entscheid Nutzer 10.12.: Unterarm 240**)

`software/roboterarm/lastrechnung.py` mit geänderten Längen; Masse von Struktur und Verkleidung mit der Länge hochgerechnet. Sicherheit (Soll ≥ 1,5) mit 1 kg / 0,5 kg im ganzen Arbeitsraum:

| Variante | Reichweite Flansch | J2 | J3 |
|---|---|---|---|
| heute: Oberarm 200, Unterarm 190 | 449 mm | 1,73 / 2,2 | 2,42 / 3,45 |
| **Unterarm 240** | 499 mm | **1,58** / 2,0 | **2,05** / 2,9 |
| Oberarm 250 + Unterarm 240 | 549 mm | 1,39 / 1,75 (zu knapp bei 1 kg) | 2,05 / 2,9 |
| Unterarm 290 | 549 mm | 1,45 / 1,84 (zu knapp bei 1 kg) | 1,76 / 2,5 |

Folge: +50 mm am Unterarm geht **ohne Änderung am Oberarm** (der Unterarm ist noch nicht gezeichnet). Mehr geht nur mit 0,5 kg Nutzlast oder mehr Untersetzung an J2.

Umgesetzt 10.12.: `parameter.py` (L_UNTERARM 0,240, Massen Unterarm × 1,26 → J2 1,6, J3 2,0 bei 1 kg), `docs/parameter.md`, App-Profil `kira6.json`, Testdaten neu (`app/tools/gen_fixtures.py`, neu `app/tools/gen_last.py`), Demo-Regal 40 mm weiter vorn (bei x 360 hätte J3 über 134° gebraucht). **Offen:** 3D-Modell der App (`public/modelle/kira6.*`) und Kollisionsboxen zeigen noch den Unterarm 190.

## Vorgabe Unterarm-Fuss (für die nächste Baugruppe)

- Gabel. Die Mitte (|y| < 14,5) muss bis **r 76 um J3** frei bleiben, dort läuft der 5M-Riemen.
- Seitenscheiben y ±14,5…33, r 62,5.
- Dose links r 40, Bogennut r 43…53 aussen auf beiden Scheiben (Tiefe 6,5), links aussen die Nockenbahn r 55…61.
- Hülle nahe J3 höchstens r 40 bei 70 mm und r 36 bei 170 mm vor J3. **Kein Rucksack hinter J3.**
- **Hinter dem Anschlag mindestens 2° Luft** (der Gummiring federt ca. 1,5° nach): frei bis −113 / +138.

## Montage Oberarm (Gutachten R1 W6)

1. Einsätze einschmelzen (Z72 9, Platten, Querjoch; Säulenplatte L 3 von aussen für die Kassette). Fläche an der J2-Achse feilen (0,5 tief, 20 lang).
2. **Paket ausserhalb der Säule**: 608 in die Z72, 5M-Riemen und Riemenschutz auf, Innenrohr, Gelenkscheibe R mit 608; 6 × M3 × 20 handfest, Stab Ø 8 durch beide Lager, dann über Kreuz anziehen (später kein Zugang mehr). Distanzring J2 (1,8) mit Fett an den Innenring des rechten Lagers kleben.
3. Uhrfeder J2: Band in die Dose legen (aussen durch den Bandaustritt, Kabelbinder an der Öse); das innere Ende kommt in Schritt 4 in die Tasche der Kassette. Zuerst am **Testteil Uhrfeder** üben.
4. Arm auf J2 = +20° (Mitte des Bereichs, Marken auf Z72 und Säulenplatte L), Paket **gerade von oben** in die Säule senken. **Zuerst die Achse J2** von links durch das leere Loch Ø 32,5 (Fläche auf 25°), **dann** die Kern-Kassette über das gefeilte Ende schieben (Litzen seitlich in die Tasche, inneres Bandende in die Tasche, 3 × M3 × 12), Klemmscheibe. Danach Parkanschlag M5 und Endschalter J2 (siehe `saeule-j2.md`, Schritt 8–9a).
5. J3 vormontieren an der **Platte R**: **zuerst Anschlag M5 × 16 von aussen, innen 2 O-Ringe auf die Spitze** (23.12.: der Rand der Z80 deckt die Schraube später ganz ab), dann Motor J3, Riemen 3M/GT2, Z80 auf der Welle, Lager J3 (Zugang unter der Z80 nur jetzt). Ritzel 5M und linke Hülse noch weglassen.
6. Querjoch an die Platte R (3 × M3 × 10), Platte R an die Polster der **Gelenkscheibe R** (4 × M3 × 10, Passlöcher).
7. Unterarm (Fuss mit 5M-Riemen und Uhrfeder-Band J3 in der Dose, Seitenplatten, Getriebe J4) auf die Achse J3 schieben, **gleichzeitig das Ritzel 5M im Riemen auf die Welle Z3**, dann linke Hülse. Der Weg ist mit eingesetzten Anschlagschrauben frei (gerechnet 23.12. bei J3 −20 bis +100°, `bauanleitung/quellen/unterarm/pruefen.py`).
8. **Platte L zuletzt** axial aufsetzen (Gutachten R2 N3): **vorher** Anschlag M5 × 16 mit 2 O-Ringen in die Platte (die O-Ringe passen nicht durch die Einschmelzmutter) und den Kern J3 mit 2 × M3 × 20 an die Platte schrauben (Schrauben kommen von der Lagerseite, später kein Zugang), Litzen J3 durch den Schlitz, inneres Bandende in die Tasche; dann Platte mit Kern axial auf die Achse in die Dose schieben, Polster 3 × M3 × 10, Querjoch 3 × M3 × 10. Motorkabel J3 durch das Loch Ø 6 unter dem Querjoch, Bündel mit Kabelbindern an den 2 Ösen.

## Offen (nächste Schritte)

- **Testteil Uhrfeder drucken und testen** (gezeichnet 10.12., `testteil_uhrfeder.py`): Hub, Reibung, passen 37 Litzen durch die Tasche?
- Schalen: am 22.12.2026 als Druckteile konstruiert (`schalen_arm.py`, `docs/stuecklisten/schalen-arm.md`), rechts bis y 82. Kein Buckel über dem Motor J3: Der Unterarm klappt bei J3 −105° bis dicht an ihn heran, der Motor bleibt sichtbar.
- Bauanleitung als Artefakt steht (20.12., `docs/bauanleitung/quellen/oberarm_j3/`, noch nie nachgebaut). STL und Druckeinstellungen erledigt 10.12. (`cad/export/stl/Oberarm_J3/`), Gutachten abgeschlossen 8/10.
- Bremse J3: Entscheid nach dem Rücklauftest (Platz Ø 40 × 30 hinter dem Motor).
