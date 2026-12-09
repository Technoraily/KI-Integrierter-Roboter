# Oberarm und Ellbogen J3 (Stand 09.12.2026, Bauraum)

CAD: `cad/skripte/oberarm_j3_bauraum.py` (Platzhalter, Komponente `Oberarm_J3_Bauraum_A`, Unterarm-Fuss darin um J3 drehbar), Prüfung `cad/skripte/oberarm_j3_pruefung.py`. Suche der Lage: 2D-Skripte im Scratchpad (Ergebnis unten). Bilder: `cad/renders/oberarm_j3_entscheid.png`, `cad/renders/j3_bereich_erklaerung.png` (Skripte `bild_oberarm_j3_bauraum.py`, `bild_j3_bereich.py`).

Reihenfolge im Fusion-Python: `basis_j1.py`, `arm_gestaltung_v4.py`, `saeule_j2_bauraum.py` (Variante `gefaltet_mitte50`), `saeule_j2.py`, `schulter_v6_gestaltung.py`, dann `oberarm_j3_bauraum.py` und `oberarm_j3_pruefung.py`.

## Entscheide (Nutzer, 09.12.2026)

| Frage | Entscheid | Folge |
|---|---|---|
| Breite am Ellbogen | **Variante A, 156 mm** (Schulter 158) | Platten y ±35…43 wie die Säule; **gleiche Teile wie J2**: Doppelrad, Welle Z, Lagerschieber, Z80 mit Bordscheibe, Ritzel 5M Z18, Z72, Riemen GT2 326, 3M 318, 5M 410 × 25. Untersetzung darum **72:1** (vorher 70:1). Unterarm-Fuss 66 mm breit. |
| J3-Bereich | **−110° … +135°** (+ = Unterarm nach vorn, Richtung Tisch) | Software `GELENKBEREICH` und App `kira6.json` angepasst, die App rechnet 2° Reserve ab. Erklärung mit Bild: `j3_bereich_erklaerung.png`. Jede Lage bleibt mit «Ellbogen oben» erreichbar; nur «Ellbogen unten» fehlt für Punkte näher als 224 mm an der Schulterachse. |
| Motor-Buckel | **Buckel hinten, dafür +135°** | Motor 60 mm hinter der Armachse, er steht ca. 20 mm über die Gelenkscheiben (r 62,5) hinaus. Die Schale formt den Buckel mit. Ohne Buckel ginge nur +125°. |
| Kabel über J3 | **Uhrfeder-Dose links am Ellbogen** (wie J1) | Linke Seite des Ellbogens ist die Kabelseite (Gegenstück zu den Riemen rechts). |

## Aufbau (Bauraum)

Rahmen: **a** entlang des Arms ab J2, **d** quer in der Armebene (+ = vorn, wenn der Arm senkrecht steht), **y** quer zur Armebene (+ = rechts, Riemenseite wie an der Säule).

- **Antrieb 72:1, gefaltet wie J2** (nur zwei Achsen im Oberarm, J3 und Welle Z3):
  - Motor 17CS04A-170E (40 mm, vorhanden) liegt quer zwischen den Platten, Flansch innen an der rechten Platte (y 35), Körper y −5 … 35. Lage **a 100,7 / d −59,7**.
  - GT2 20:72 (326, 10 mm, y 45,5 … 55,5) vom Motor auf das **Doppelrad**, das lose auf der **festen J3-Achse Ø 8** dreht.
  - 3M 16:80 (318, 15 mm, y 59,5 … 74,5) vom Doppelrad auf die Z80 der **Welle Z3**.
  - 5M 18:72 (410, 25 mm, y ±12,5) vom Ritzel auf Welle Z3 zur **Scheibe Z72 am Unterarm-Fuss**.
  - Welle Z3 in 2 × 608 in Lagerschiebern wie an der Säule, Lage **a 120,1 / d −14,1** (10° aus der Armachse nach hinten, 81,1 mm vor J3).
- **Lage gesucht (2D, dann 3D geprüft):** Bedingungen waren Motor ausserhalb r 66,5 um J2 (Riemenschutz-Band r 62), Motor nicht über dem Lagerschieber-Fenster (≥ 24 mm), 5M-Riemen frei, GT2-Riemen klar neben Welle Z3, Säule beim J2-Schwenk frei. Der Winkel der Welle Z3 bestimmt den J3-Bereich nach vorn: 5° vorn → +120°, 0° → +125°, **−10° → +135°**, −15° → +140°. Nach hinten begrenzt der Motor.
- **Bremse J3:** nur Platz (Ø 40 × 30, y −35 … −5 hinter dem Motor). Der vorhandene Motor hat keine hintere Welle (`konzept.md`); Entscheid erst nach dem Rücklauftest.
- **Vorgabe Unterarm-Fuss** (wie der Oberarm-Fuss an J2): Gabel, Mitte (|y| < 14,5) bis **r 76 um J3 frei** (dort läuft der 5M-Riemen), Seitenscheiben y ±14,5 … 33, r 62,5; Hülle des Unterarms nahe J3 höchstens r 40 bei 70 mm und r 36 bei 170 mm vor J3 (sonst wird der J3-Bereich kleiner); **kein Rucksack hinter J3**.

## Prüfungen (09.12.2026)

| Prüfung | Ergebnis |
|---|---|
| J2-Schwenk −50 … +90° (5°-Schritte), alle Oberarm-Platzhalter gegen Säule J2, Schulter V6 und Bauraum J2 | **keine Überschneidung** |
| J3-Schwenk, Unterarm-Platzhalter gegen Oberarm (1°-Schritte an den Enden) | frei von **−114° bis +137°**; erste Berührung −115° (Motor) und +138° (Hülle 5M-Riemen, 3,5 mm über Teilkreis). Endanschläge darum bei ca. −112° und +137°, Software −108 … +133. |
| Lastrechnung (`software/roboterarm`, neues Massenmodell mit Motor hinten im Oberarm) | J2: 12,2 Nm bei 1 kg, Sicherheit **1,7** (Ziel ≥ 1,5); J3: 5,4 Nm, verfügbar 13,1 Nm, Sicherheit **2,4** |

## Lastrechnung J3 (Auslegung grosszügig)

Auslegung: statisch **8 Nm** (5,4 Nm × 1,5), Spitze **12 Nm** (Beschleunigung, Anfahren). Riemenwerte wie in `saeule-j2.md`.

| Stelle | Rechnung | Ergebnis |
|---|---|---|
| 5M 25 mm an Z72 (r 57,3) | 12 Nm / 0,0573 m | 209 N, zulässig ca. 447 N → **2,1-fach** |
| 3M 15 mm an Z80 (r 38,2) | 12 / 4 = 3 Nm an Welle Z3 → 3 / 0,0382 | 79 N, zulässig 168 N → **2,1-fach** |
| GT2 10 mm am Motorritzel (r 6,37) | Motor bei 12 Nm am Gelenk: 12 / 72 / 0,65 = 0,26 Nm → 40 N; Motor voll (0,42 Nm) 66 N | im Betrieb unter 44 N; nur der Fehlerfall (Motor voll gegen Anschlag) liegt darüber, wie an J2 |
| J3-Achse Ø 8 zwischen den Platten | 5M-Zug 209 N + Unterarm und Last ca. 20 N über die Armlager im Unterarm-Fuss (ca. 15 mm neben den Platten) | M ≈ 1,7 Nm je Seite → σ ≈ 35 MPa (Silberstahl ≥ 400 MPa) |
| J3-Achse aussen (Doppelrad) | GT2 66 N + 3M 79 N, ca. 20 mm neben Platte R | σ ≈ 57 MPa, Durchbiegung < 0,01 mm |
| Lochleibung Platte (8 mm) an der Achse | 230 N / 2 / (8 × 8 mm) | 1,8 MPa |
| Steifigkeit J3 | gleiche Riemen und Achsabstände wie J2 (gemessen ca. 17 Nm/°) | 5,4 Nm → ca. 0,3° → 1,4 mm am Flansch (250 mm), Ausgleich in der Software wie J2 |
| Halten ohne Strom | Motor kleiner als an J2 (dort fällt der Arm ohne Strom ab 6,6 Nm) | J3 fällt mit 1 kg vermutlich ab, darum **Rücklauftest** am ersten Aufbau, danach Entscheid Bremse |

## Offen (nächste Schritte)

- **Oberarm-Fuss an J2:** Scheibe 5M Z72 mit Armlagern (2 × 608 in den Seitenscheiben, Abstand ca. 58 mm), Seitenscheiben (y ±14,5 … 33, r 62,5, einzeln anschraubbar) mit Bogennut für den Parkanschlag, Verbindung zu den Platten (y ±35 … 43) mit Schrauben im freien Sektor vorn (Platten erst ab r 50 um J2, hinten ab r 55), Endschalter J2, Kabelübergabe aus der linken Wange (z 178) in den Oberarm.
- **Platten** (Umriss, Lagerschieber-Fenster Z3, Motorflansch mit Langlöchern und Keil wie J2, J3-Achse), **Querverbindungen** zwischen den Platten (wo der Unterarm nicht durchschwenkt), **Endanschläge J3**.
- **Uhrfeder-Dose J3** links: Adern zählen (J4 bis J6, Greifer, Wechsler, Kamera), Windungen für 245° nachrechnen (an J1 reichte die Uhrfeder nur für ±97°, hier 245° gesamt).
- Schale mit Buckel (fliessend aus dem Oberarm), Gutachten, Stückliste `stuecklisten/oberarm-j3.md`, STL, Druckeinstellungen, Bauanleitung.
