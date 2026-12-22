# Parameterliste

Zentrale Masse des Arms. Dieselben Namen werden als Benutzerparameter in Fusion 360 und als Konstanten im Python-Paket (`software/roboterarm/parameter.py`) verwendet.

Status: **Startwert** = aus dem Konzept, noch nicht geprüft · **gerechnet** = von Lastrechnung bzw. Gutachten getragen, aber mit angenommenen Motormomenten und Riemenwerten · **fix** = steht fest.

## Geometrie

| Name | Wert | Bedeutung | Status |
|---|---|---|---|
| `L_oberarm` | 200 mm | Achse J2 → Achse J3 | gerechnet |
| `L_unterarm` | 255 mm | Achse J3 → Handgelenkmitte (J5) | Entscheid Nutzer 22.12.2026 (vorher 240; sonst schwenkt J5 mit Werkzeugflansch nur ca. 60°). Lastrechnung bei 1 kg mit richtiger Motorlage J5: mit den echten Massen von Unterarm und Schalen: J2 **1,36** (Entscheid Nutzer 22.12.2026: 1 kg Nutzlast bleibt, ca. 1,4 genügt; Motorkraft später messen), J3 1,63; Motormomente angenommen |
| `L_hand` | 72 mm | Handgelenkmitte → Flanschfläche; Vorderseite der Werkzeugplatte liegt 16,4 mm davor (88,4 mm) | Hand J6, 22.12.2026 (vorher 60) |
| `H_schulter` | 200 mm | Tischfläche → Achse J2 | Entscheid 26.11.2026 (vorher Startwert 170 mm; Bildvorlage, mehr Platz für Basis, Steckerfeld und Bremse) |
| `D_flansch_lochkreis` | 31,5 mm | Werkzeugflansch ISO 9409-1, 4× M5 | fix |
| `Bauraum_max` | 240 mm | grösste Kantenlänge eines Druckteils | fix |
| `a_lochbild_basis` | 120 mm | Lochbild Basis ↔ Schlitten/Grundplatte, 4× M5 im Quadrat | Startwert |
| `L_verfahrweg` | 1000 mm | Verfahrweg der Schiene J0 (Stufe C) | fix |
| `b_spur` | ≥ 150 mm | Abstand der beiden Linearführungen | Startwert |

## Gelenke und Riemenstufen

Zähnezahlen als Ritzel : Rad. GT2 = 2-mm-Teilung, 10 mm breit; 3M/5M = HTD mit 3- bzw. 5-mm-Teilung, 15 mm breit.

| Gelenk | Bereich | Untersetzung | Motor | Stufe 1 | Stufe 2 | Stufe 3 | Status |
|---|---|---|---|---|---|---|---|
| J0 Schiene | 1000 mm (±500) | 72 mm je Umdrehung | NEMA 23, ca. 76 mm, 1,9 Nm (neu); NEMA 17 mit Adapter möglich | HTD-3M 15 mm, Ritzel 24, offen | – | – | Auslegung 22.12.2026 auf 1 m/s und 2 m/s² ([schiene-j0.md](schiene-j0.md)), gerechnet, nicht gemessen |
| J1 | ±170° | 20 | 17CS04A-170E (vorhanden) | GT2 20 : 80 | 3M 16 : 80 | – | Startwert |
| J2 | −50…+90° (Entscheid 06.12.2026 wegen Schulter V6, vorher ±90°) | 72 | NEMA 17, 60 mm (neu) | GT2 20 : 72 | 3M 16 : 80 | 5M 18 : 72, **25 mm breit** | Entscheid 26.11.2026 (Optik, kleinere Endscheibe Ø 115 statt 143); 3,6 × 5 × 4 = 72; Prüfstand lief mit 3M 16 : 64 / 5M 18 : 90 |
| J3 | −105…+135° (Entscheid 22.12.2026, vorher −110°: Schale am Unterarm oben geschlossen; mechanischer Anschlag −106/+136°; + = Unterarm nach vorn) | 72 | 17CS04A-170E (vorhanden) | GT2 20 : 72 (Riemen 326) | 3M 16 : 80 (318) | 5M 18 : 72, **25 mm breit** (410) | Entscheid 09.12.2026: gleiche Teile wie J2 (Oberarm Variante A, `docs/oberarm-j3.md`); 3,6 × 5 × 4 = 72; vorher 70:1 mit 5M 15 : 60 |
| J4 | ±180° | 14,4 | 17CS04A-170E (vorhanden) | GT2 20 : 72 (Riemen 200) | 3M 16 : 64 (Riemen 219) | – | Entscheid 22.12.2026, Motor schräg hinten links |
| J5 | −85° (oben) bis +110° (unten) | 18,75 | NEMA 17, 34 mm (neu) | GT2 16 : 80 (Riemen 180) | 3M 16 : 60 (Riemen 207) | – | Bauraum mit ganzem Werkzeugwechsler geprüft 22.12.2026 (Unterarm 255, Motor mittig bei 201,5 mm), frei bis ±110°; Sicherheit 1,71 bei 1 kg (Motormoment angenommen); Verfügbarkeit Riemen 180 ungeprüft |
| J6 | ±175° | 5 | NEMA 14, 26 mm, 14 Ncm (neu) | GT2 16 : 80 (Riemen 180) | – | – | Hand J6, 22.12.2026; Reserve bei 1 kg 1,53 gerechnet, Drehmomentkurve vor dem Kauf ansehen |

Oberarm J3 (Bauraum 09.12.2026, Rahmen a entlang Arm ab J2, d quer, + = vorn): Welle Z3 bei a 120,1 / d −14,1 (10° aus der Armachse nach hinten, 81,1 mm vor J3), Motor J3 bei a 100,7 / d −59,7 (GT2 326 straff, Achsabstand 115,8 mm). Platten y ±35…43 wie die Säule. Massgebend: `cad/skripte/oberarm_j3_bauraum.py`.

Riemenlängen J2 (Prüfstand, alte Stufen 2 und 3): 3M 252 mm, 5M 525 mm; Achsabstände im Prüfstand 51,3 / 61,3 / 111,5 mm (Stufen 2 und 3 mit Spannrolle). Massgebend für alle Masse des Prüfstands sind die Konstanten in `cad/skripte/j2_pruefstand.py`; Beschreibung in `docs/pruefstand-j2.md`. Die übrigen Längen legt das CAD fest.

## Gemeinsam

| Name | Wert | Bedeutung | Status |
|---|---|---|---|
| `d_achse` | 8 mm | Stahlachsen der Zwischenwellen, in 608-Lagern | Startwert |

## Drucktoleranzen

Werden nach einem Toleranz-Testdruck auf dem A1 festgelegt (Phase 2). Testteil: `cad/skripte/toleranztest.py`, STL in `cad/export/stl/Toleranztest/`, Auswertung dort in `Druckeinstellungen.md`. Bis zur Messung gelten die Startwerte.

| Name | Wert | Bedeutung |
|---|---|---|
| `tol_lagersitz` | 0,20 mm (gemessen 18.10., liegend) | Übermass Bohrung für Kugellager-Aussenring. Test Reihe A: 22,20 mm sitzt besser als 22,25 mm und lässt sich noch gut eindrücken; kleinere Bohrungen waren zu eng |
| `tol_lagersitz_stehend` | > 0,30 mm (gemessen 18.10.) | waagrechte Bohrung (Druck hochkant, «Saggen» der Decke): 22,10 / 22,20 / 22,30 passten alle nicht |
| `tol_passung` | 0,10 mm (gemessen 18.10., Reihe D, Zapfen Ø 10) | **Standard für Haltesitz** (Zentrierung, Formschluss, Zapfen bleibt von selbst): Loch Ø 10,10 mm. Zapfen nicht drehbar, von Hand nur streng wieder herauszubekommen |
| `tol_passung_steck` | 0,20 mm (gemessen 18.10., Reihe D) | **Steckpassung** (oft lösbar, drehbar): Loch Ø 10,20 mm. Von Hand einpressbar, fällt nicht heraus, lässt sich aber drehen (kein Halt gegen Verdrehen). 10,30 mm fiel fast heraus, 10,40 mm sitzt lose |
| `d_einschmelz_M3` | 4,0 mm (gemessen 20.10., Reihe C, mit Lötkolben) | Bohrung für M3-Einschmelzgewinde (Messing Ø 5 × 4 mm): 4,0 mm sitzt mit Wärme am besten. 4,2 mm liess sich kalt nicht mehr eindrücken, hält aber warm schlechter; 4,4 mm hat keinen Halt. Kaltes Eindrücken sagt also nichts über den warmen Sitz |
| `d_einschmelz_M4` | offen | Bohrung für M4-Einschmelzgewinde |

## Schnittstelle Basis ↔ Säule (J1-Teller, Stand 26.11.2026)

Gilt für jede Basis (heute auf der Holzplatte, später auf der Schiene J0), Quelle `cad/skripte/basis_j1.py`:

| Mass | Wert |
|---|---|
| Lochbild | 4 × M5 bei (x 45, y ±20), (x −50, y 20) und (x −60, y −8), x nach vorn (Stand 05.12.2026, wie `basis_j1.py` `M5_POS`); Muttern M5 unten im Teller. **Geändert 04.12.2026** (vorher Ø 120 bei 45°): so liegen alle Schrauben unter der Schale der Säule (Schulter V6) und sind von oben erreichbar; unsymmetrisch, die Säule passt nur in einer Richtung. Schraube M5 × 20 |
| Auflagefläche | Teller-Oberseite z = 103,5 mm über der Holzplatte, 12-Eck r 72 |
| Zentrierung | Zapfen der Säule Ø 65,0 in der Nabenbohrung Ø 65,2, **höchstens 8 mm tief**, innen **≥ Ø 58 frei** (darunter steht der feste Spannring mit Schraubenköpfen bis z 94) |
| Kabeldurchgang | Hohlzapfen Ø 30 mm frei, steht still (Kabel drehen mit der Säule, Schlaufe in der Säule) |
| J1-Bereich | ±170°, fester Anschlag ca. ±173°, Referenz an der Halbmond-Flanke bei 0° |
