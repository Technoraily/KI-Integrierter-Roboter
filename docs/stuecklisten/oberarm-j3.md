# Vollständige Stückliste: Oberarm und Ellbogen J3

Stand 10.12.2026 (Gutachten R1 6/10 eingearbeitet, siehe `docs/reviews/2026-12-10-oberarm-j3.md`), passend zum CAD `cad/skripte/oberarm_j3.py` und `kw11_kern_j2.py`. Beschreibung: [oberarm-j3.md](../oberarm-j3.md). Die Stückzahlen sind gegen das Skript gezählt (Listen `W_SCHRAUBEN_FUSS` 4, `W_SCHRAUBEN_FUSS_L` 3, `QJ_SCHRAUBEN` 3 je Seite, 6 Einsätze r 25 in der Z72, `W_KERN_J3["schrauben"]` 2, Stifte Kern J2 2, Motor 4 Langlöcher, Anschlag J3 je Seite 1).

**Nicht in dieser Liste:**
- Säulenplatte L mit Loch Ø 32,5 und 3 Einsätzen für die Kern-Kassette J2, Endschalter J2 und Kabelbinder: in `saeule-j2.md`. J2-Achse ebenfalls dort.
- Unterarm-Fuss mit den Armlagern J3 (2 × 608), Nockenbahn J3 und Kabeldose J3: kommt mit dem Unterarm.
- Schalen des Oberarms und alle Magnete dafür (auch die 7 in den Platten): in `schalen-arm.md`. Der Motor J3 bleibt offen.

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen (Bestand). Preise sind Schätzungen, keine geprüften Angebote.

## Übersicht

| Gruppe | Positionen | noch offen, ca. CHF |
|---|---|---|
| 1 Druckteile | 9 neue STL + 8 Kopien aus der Säule | Filament: PLA ca. 460 g, PETG ca. 130 g |
| 2 Lager, Wellen, Räder, Riemen | 13 | ca. 45 |
| 3 Schrauben, Einsätze | 13 | ca. 6 |
| 4 Antrieb und Elektrik | 4 | 0 bis 25 (Motor klären) |
| 5 Werkzeug | – | wie Säule |
| 6 Verbrauchsmaterial | 2 | 0 |
| **Summe noch offen** | | **rund 50 bis 75 CHF** je nach Bestand (PETG nur ca. 130 g) |

## 1 Druckteile

**23.12.2026:** Platte R, Platte L und Querjoch geändert (Plattenrand, erste Querjoch-Schraube, Kabelösen). Nur die neuen STL drucken, Einzelheiten in `Druckeinstellungen.md`.

Allgemein: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI, **Stützen aus**, kein Brim (ausser Motorkeil). Alle Teile ohne Stützen geprüft (`oberarm_j3_ueberhang.py`, 10.12.): nur kurze Brücken (Zahnlücken 3 mm, Lochdecken Ø 4, Tasche im Kern ca. 8 mm) und Tropfenlöcher mit 45°-Spitze. Gramm geschätzt aus dem CAD-Volumen. **STL in Drucklage** in `cad/export/stl/Oberarm_J3/` (10.12., `oberarm_j3_stl.py`, je 1 Körper), Einstellungen dort in `Druckeinstellungen.md`. Säulenplatten und Oberarm-Platten heissen dort `Platte_R_Oberarm` / `Platte_L_Oberarm`.

**Entscheid Nutzer 10.12. (Gutachten R1 W5):** PETG nur für die Platte R (Motor J3 sitzt darauf, Wärme bis ca. 50 °C) und die Kopien aus der Säule (Z80, Motorkeile). Z72, Gelenkscheibe R und Platte L in **PLA** (Lochleibung 9,3 MPa, PLA hält ca. 50 MPa).

Alle Teile 3 Wände, 4/4, 15 % Gyroid (Entscheid Nutzer 20.12.).

| Pos. | Teil | Menge | Material | g ca. | Wände | oben/unten | Infill | Stützen | Lage auf dem Bett | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | Z72_J2_mit_Kabeldose (Zahnrad 5M Z72 + linke Gelenkscheibe + Dose + Nocke J2) | 1 | PLA schwarz | 200 | 3 | 4 / 4 | 15 % Gyroid | keine | Zahnfläche y +14 unten, **Elefantenfuss-Ausgleich 0,15 mm** (Zähne beginnen auf dem Bett) | 9 M3-Einsätze (6 für die Gelenkscheibe R, 3 Polster), 608 in die Nabe |
| 1.2 | Gelenkscheibe_J2_R | 1 | PLA schwarz | 110 | 3 | 4 / 4 | 15 % Gyroid | keine | Innenseite (y 14) unten, Fase oben | 4 M3-Einsätze (Polster), 608 einpressen |
| 1.3 | Platte_R (Oberarm) | 1 | PETG weiss | 80 | 3 | 4 / 4 | 15 % Gyroid | keine | Innenseite unten | 1 M5-Einschmelzmutter (Anschlag J3) |
| 1.4 | Platte_L (Oberarm, mit Wand Endschalter J3, Kabelschlitz J3) | 1 | PLA schwarz | 62 | 3 | 4 / 4 | 15 % Gyroid | keine | Innenseite unten | 3 M3-Einsätze (Kern J3 2, Nabe J3 1), 1 M5-Einschmelzmutter; 2 Kabelbinder-Ösen mitgedruckt |
| 1.5 | Querjoch_Oberarm | 1 | PLA weiss | 35 | 3 | 4 / 4 | 15 % Gyroid | keine | **stehend** (Stirnseite y −35 unten), 60 × 20 auf dem Bett, 70 hoch; die 60-mm-Seite in Fahrrichtung des Betts (y), **Brim 5 mm** | 6 M3-Einsätze (3 je Seite) |
| 1.6 | Kabelkern_J2 (**Kassette**: Kern, Zapfen, Flansch aussen, D-Bohrung) | 1 | PLA weiss | 14 | 3 | 4 / 4 | 15 % Gyroid | keine | **Flansch aussen unten** (Tasche durchgehend, nur die Taschendecke ca. 8 mm als Brücke) | keine Einsätze; 3 × M3 × 12 von aussen in die Säulenplatte L |
| 1.7 | Kabelkern_J3 | 1 | PLA weiss | 8 | 3 | 4 / 4 | 15 % Gyroid | keine | Plattenseite unten | – |
| 1.8 | Innenrohr_J2 / _J3 (8,5 / 11,6 × 33, Fase 0,5; `rohre_ringe_stl.py`) | je 1 | PLA weiss | 2 | 3 | – | 15 % Gyroid | keine | stehend | – |
| 1.9 | Distanzring_J2 (8,5 / 11,6 × **1,8**, Fase 0,5) und _J3 (× 1,8 / 2,0 / 2,2) | J2 1, J3 3 | PLA weiss | 0,2 | 3 | – | 15 % Gyroid | keine | flach | J2: mit Fett ans Lager kleben, Spiel mit Passscheiben (3.6b); J3: den mit Spiel ≈ 0 nehmen |
| 1.11 | **Testteil Uhrfeder, zuerst drucken** (`cad/export/stl/Testteil_Uhrfeder/`): Grundplatte_Kern, Dose_J2, Dose_J3 | je 1 | PLA (beliebige Farbe) | ca. 30 + 22 + 25 | 3 | 4 / 4 | 15 % Gyroid | keine | Grundplatte flach unten; Dosen **umgedreht** (Boden oben im Modell auf dem Bett) | 1 × 608 auf den Zapfen; Band, 2 Kabelbinder. Ablauf in `cad/export/stl/Testteil_Uhrfeder/Druckeinstellungen.md` |
| 1.10 | **Kopien aus der Säule** (gleiche STL in `cad/export/stl/Saeule_J2/`, Druckeinstellungen dort): Lagerschieber_R + _L, Scheibe_3M_Z80, Bordscheibe_Z80, Doppelrad_GT2Z72_3MZ16, Huelse_WZ_links + _rechts, Motorkeil (Satz, einer wird gebraucht) | je 1 | wie Säule | ca. 90 | – | – | – | keine | wie Säule | wie Säule |

Filament gesamt ca. **PLA 460 g** (Z72 200, Scheibe R 110, Platte L 62, Querjoch, Kerne, Rohre, Lagerschieber, Doppelrad, Bordscheibe, Hülsen) und **PETG ca. 130 g** (Platte R 80, Z80 45, Motorkeile 3).

## 2 Lager, Wellen, Räder, Riemen

| Pos. | Teil | Menge | Verwendung | Suchbegriff | ca. CHF | Status |
|---|---|---|---|---|---|---|
| 2.1 | Rillenkugellager 608ZZ (8 × 22 × 7) | 4 | 2 Armlager J2 (Z72-Nabe, Gelenkscheibe R), 2 Welle Z3 in den Lagerschiebern | `608ZZ bearing` | 4 | klären (Bestand) |
| 2.2 | Rillenkugellager 688ZZ (8 × 16 × 5) | 2 | Doppelrad auf der J3-Achse | `688ZZ bearing 8x16x5` | 3 | offen |
| 2.3 | Gleitbuchse SF-1 0810 (8 × 10 × 10) | 1 | Doppelrad aussen | `SF-1 0810 bushing` | – | offen (aus der 10er-Packung der Säule) |
| 2.4 | Silberstahl Ø 8 h9, 133 mm | 1 | J3-Achse (fest), rund, ohne Fläche. Zeichnung: `docs/zeichnungen/Welle_J3_Achse.pdf` | `Silberstahl 8 mm` | 5 | offen (abschneiden, Enden fasen) |
| 2.5 | D-Welle Ø 8, 124 mm | 1 | Welle Z3 (gleich wie Welle Z der Säule, Zeichnung RA-J2-002) | `D shaft 8mm` | 5 | offen |
| 2.6 | Klemmscheibe für Welle Ø 8 | 2 (+2 Reserve) | J3-Achse aussen 1, Welle Z3 links 1 | `Klemmscheibe 8 mm Starlock` | 2 | offen |
| 2.7 | Anlaufscheibe 8 × 14 × 0,5 | 1 | zwischen Doppelrad und Klemmscheibe | `Passscheibe 8x14x0,5` | 1 | offen |
| 2.8 | Ritzel HTD-5M, 18 Zähne, Bohrung 8, 25 mm | 1 | Welle Z3 | `HTD 5M pulley 18 teeth bore 8 width 25` | 8 | offen (nach Lieferung messen wie Säule) |
| 2.9 | Ritzel GT2, 20 Zähne, Bohrung 5, 10 mm | 1 | Motor J3 | `GT2 pulley 20 teeth bore 5mm width 10mm` | 3 | klären |
| 2.10 | Zahnriemen GT2 geschlossen 326 mm, 10 mm | 1 | Stufe 1 J3 | `GT2 closed loop belt 326mm 10mm` | 3 | offen (gleich wie Säule) |
| 2.11 | Zahnriemen HTD-3M 318 mm, 15 mm | 1 | Stufe 2 J3 | `HTD 3M 318 15mm` | 4 | offen |
| 2.12 | Zahnriemen HTD-5M 410 mm, 25 mm | 1 | Stufe 3 zum Unterarm | `HTD 5M 410 25mm` | 8 | offen |
| 2.13 | O-Ring 5 × 2 (NBR) | 4 (+2 Reserve) | Puffer Anschlag J3, 2 je Anschlag (Puffer 5 lang, O-Ring 2 hoch) | `O-Ring 5x2 NBR` | 1 | offen (zusammen mit der Säule) |

## 3 Schrauben, Einsätze

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.1 | M5 × 16, Zylinderkopf ISO 4762 | 2 | Anschlag J3 (ragt 8 mm nach innen in die Bogennut) | klären |
| 3.2 | M5-Einschmelzmutter (Loch Ø 6,4) | 2 | Anschlag J3 in den Platten | offen (ca. CHF 2) |
| 3.3 | M3-Einschmelzgewinde 5 mm (Loch Ø 4,0) | **24** | Z72: 6 Gelenkscheibe + 3 Polster; Gelenkscheibe R: 4 Polster; Querjoch 6; Lagerschieber 2; Nabe J3 1; Kern J3 2 (Platte L) | klären (Menge) |
| 3.4 | M3 × 10, Zylinderkopf | 13 | Platten auf die Polster 7 (rechts 4, links 3; Schraubenkreis r 53,5, Passloch Ø 3,2 in der Platte), Querjoch 6; alle versenkt (Ø 6,2 × 3,5) | klären |
| 3.5 | M3 × 10, Zylinderkopf, mit Scheibe M3 | 4 | Motor J3 in den Langlöchern der Platte R (versenkt Ø 7,8). Motor 17CS04A: Gewindetiefe ca. 7 mm gemessen (05.12.) | klären |
| 3.6 | M3 × 20, Zylinderkopf | 8 | Gelenkscheibe R an die Z72 6 (Senkung Ø 6,5 × 3,5, **ausserhalb der Säule anziehen**), Kabelkern J3 2 (Senkung Ø 6,5 × 6) | offen |
| 3.6a | M3 × 12, Zylinderkopf | 3 | Flansch der Kern-Kassette J2 an die Säulenplatte L (von aussen, Einsätze in der Säulenplatte, Gutachten R2) | klären |
| 3.6b | Passscheibe DIN 988 8 × 12 × 0,1 und × 0,2 | je 2 | auf die Spitze der Kassette, nur wenn der Arm axial mehr als 0,2 mm Spiel hat | offen (ca. CHF 2) |
| 3.7 | M3 × 20, **Sechskantkopf** ISO 4017 | 2 | Spannschrauben der Lagerschieber Z3 | offen |
| 3.8 | Unterlegscheibe M3 (DIN 125) | 4 | Motorschrauben | klären |
| 3.9 | Gewindestift M3 × 8 + Mutter M3 | je 1 | Z80 auf der D-Fläche | offen |
| 3.10 | Gewindestift M3 × 6 | 1 | J3-Achse in der Nabe der Platte L | klären |
| 3.11 | Blechschraube 2,2 × 6,5, Linsenkopf | 3 | Bordscheibe an die Z80 | offen |
| 3.12 | M2 × 12, Zylinderkopf, mit Mutter M2 | je 2 | Endschalter J3 an der Wand der Platte L | klären |
| 3.13 | Kabelbinder 2,5 × 100 | 3 | Ösen auf der Platte L: Bandaustritt J2 (r 70) und Schlitz J3; einer Reserve | klären |

## 4 Antrieb und Elektrik

| Pos. | Teil | Menge | Verwendung | ca. CHF | Status |
|---|---|---|---|---|---|
| 4.1 | Schrittmotor NEMA 17, 40 mm, 17CS04A-170E (Welle 24 mm) | 1 | J3 | 0–20 | klären: ist der gemessene Motor (Prüfstand) frei für J3? |
| 4.2 | Mikroschalter KW11 mit Rolle | 1 | Endschalter J3 (Öffner) | 0.50 | klären |
| 4.3 | Band für die Uhrfedern: Litzen 0,25 mm² (J2 37 Adern, J3 29 Adern), besser als verbundenes Flachband | Länge J2 **486 mm**, J3 **586 mm** (L = π(r_D² − r_K²)/(2t), Mitte bei Gelenk 0) plus Enden | Band 16 × 3,6 in den Dosen | – | klären (erst nach dem Testteil Uhrfeder) |
| 4.4 | Haltebremse J3 | 0–1 | nur wenn der Rücklauftest es verlangt (Platz Ø 40 × 30 hinter dem Motor) | ? | später |

## 5 Werkzeug

Wie Säule: Lötkolben mit Einschmelzspitze (M3, M5), Inbus 1,5 / 2,5 / 3 / 4, Kreuzschlitz klein, Gabelschlüssel 5,5, Messschieber, Säge und Feile für Silberstahl. Dazu Spitzzange und Gabelschlüssel 4 (Muttern M2 im Fenster der Endschalter), Stab Ø 8 zum Ausrichten der Lager, Fett (Distanzring J2 ankleben), Feile (Fläche an der J2-Achse).

## 6 Verbrauchsmaterial

| Pos. | Teil | Verwendung | Status |
|---|---|---|---|
| 6.1 | Sekundenkleber | Gleitbuchse, Motorkeil | da |
| 6.2 | Lagerfett (wenig) | Gleitbuchse, Achsen | klären |

## Was noch zu bestellen ist

- **Sicher offen:** 688ZZ (2), Silberstahl Ø 8 (133), D-Welle Ø 8 (124), Klemmscheiben (2 + 2), Anlaufscheibe, Ritzel 5M Z18, Riemen GT2 326, 3M 318, 5M 410 × 25, O-Ringe, M5-Einschmelzmuttern (2), M3 × 20 Zylinderkopf (8), M3 × 20 Sechskant (2), Gewindestift M3 × 8 mit Mutter, Blechschrauben 2,2 × 6,5 (3), M3 × 12 (3), Passscheiben 8 × 12 × 0,1/0,2 (je 2), O-Ringe 5 × 2 (4 + 2), PETG weiss ca. 130 g (Platte R, Z80, Motorkeile; vorhanden, 14.12.).
- **Am besten zusammen mit der Säule bestellen** (gleiche Teile doppelt): Riemen, Ritzel, 688ZZ, Achsen, Klemmscheiben.
- **Erst nach dem Gutachten bestellen.** **Klären (Bestand):** 608ZZ (4), M3-Einsätze (24), M3 × 10 (17), M5 × 16 (2), M2 × 12 mit Mutter (2), KW11, Motor 17CS04A, Ritzel GT2 Z20, Kabelbinder.
