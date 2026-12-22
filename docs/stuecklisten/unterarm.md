# Stückliste: Unterarm (im Aufbau)

Stand 22.12.2026, passend zu `cad/skripte/unterarm_fuss_j3.py`, `unterarm_platten.py`, `unterarm_gehaeuse_j4.py` und `unterarm_vorn_j5.py`. Stückzahlen gegen die Listen im Skript gezählt (`W_SCHR_UA` und `OBEN` je 4 pro Seite, `PFOSTEN` 4, `EX_P` 3 je Gehäuse, `BOCK_S` 3, `SW_LOCH` 2, `RAD_S` 6 Löcher, davon 5 benutzt (`FL_S`), `MS4` 2, `MS5` 3, `SL5` 4, `LF5` 2, `SW5_L` 2). Die Hand J6 hat eine eigene Liste: [hand.md](hand.md).

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen.

## 1 Druckteile

BambuLab A1, Düse 0,4, «0.20mm Standard @BBL A1», Schicht 0,20, 3 Wände, 4/4, 15 % Gyroid, Stützen aus, kein Brim. STL und Einzelheiten: `cad/export/stl/Unterarm_J4/Druckeinstellungen.md`.

| Pos. | STL | Menge | Material | Freigabe | Lage | Nachbearbeitung |
|---|---|---|---|---|---|---|
| 1.1 | Z72_J3_mit_Kabeldose | 1 | PLA schwarz | **druckbar** (8/10) | Zahnfläche unten, Elefantenfuss-Ausgleich 0,15 mm | 10 M3-Einsätze, 1 × 608 |
| 1.2 | Gelenkscheibe_J3_R | 1 | PLA schwarz | **druckbar** (8/10) | Innenseite unten | 4 M3-Einsätze, 1 × 608 |
| 1.3 | Seitenplatte_R | 1 | PLA weiss | **druckbar** (8/10) | Innenseite unten | – |
| 1.4 | Seitenplatte_L | 1 | PLA weiss | **druckbar** (8/10) | Innenseite unten | Schlitzkanten entgraten |
| 1.5 | Doppelrad_GT2Z72_3MZ16 (Kopie aus `Saeule_J2/`) | 1 | PLA weiss | **druckbar** (8/10) | GT2-Seite unten | wie Säule |
| 1.6 | Gehaeuse_J4_unten / _oben | je 1 | PLA weiss | **druckbar** (8/10) | siehe Druckeinstellungen | 11 / 10 M3-Einsätze |
| 1.7 | Rad_J4_Z64, Zapfen_J4 | je 1 | PLA schwarz | **druckbar** (8/10) | siehe Druckeinstellungen | Rad 5 M3-Einsätze (das Loch bei 250° bleibt leer) |
| 1.8 | Exzenter_J4 | 2 | PLA schwarz | **druckbar** (8/10) | Scheibe unten | – |
| 1.9 | Pendel_J4 | 1 | PLA rot | **druckbar** (8/10) | flach | – |
| 1.10 | Anschlagbock_J4 | 1 | PLA schwarz | **druckbar** (8/10) | Deckplatte unten | Zapfen entgraten |
| 1.11 | Gabel_J5_R / _L | je 1 | PLA weiss | Gutachten 8/10, warten auf Hand | Aussenseite unten | R: 6 M3-Einsätze |
| 1.12 | Rad_J5_Z60, Doppelrad_J5 | je 1 | PLA schwarz | Gutachten 8/10, warten auf Hand | Aussenseite / GT2-Seite unten | – |
| 1.13 | Lasche_J5, Zapfen_J5 | je 1 | PLA schwarz | Gutachten 8/10, warten auf Hand | Aussenseite / Bund unten | Lasche 1 M3-Einsatz (seitlich) |
| 1.14 | Buchse_J5_innen, Buchse_J5_aussen | je 1 | PLA schwarz | Gutachten 8/10, warten auf Hand | Nase / Bund unten | innere auf die Welle kleben |
| 1.14a | Schluessel_J5 (Werkzeug) | 1 | PLA rot | Gutachten 8/10, warten auf Hand | Griff unten | – |
| 1.15 | Nase_J4 | 1 | PLA rot | Gutachten 8/10, warten auf Hand | liegend, Rückseite unten | Brim 3 mm |

## 2 Lager, Riemen

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 2.1 | Rillenkugellager 608ZZ (8 × 22 × 7) | 2 | Armlager J3 | klären |
| 2.2 | Rillenkugellager 6806 (30 × 42 × 7) | 1 | J4 unten (Zapfen) | offen, erst nach dem Gehäuse J4 bestellen |
| 2.2a | Rillenkugellager 6808 (40 × 52 × 7) | 1 | J4 oben (Rad) | offen, erst nach dem Gehäuse J4 bestellen |
| 2.2b | Silberstahl Ø 8, 51 mm | 1 | Achse Doppelrad J4 in den Exzentern, Länge vor dem Sägen prüfen | offen |
| 2.2c | 688ZZ (2), Gleitbuchse SF-1 0810 (1), Anlaufscheibe 8 × 14 × 0,5 (1) | 1 Satz | Doppelrad J4 wie Säule | offen |
| 2.2d | Rillenkugellager 6804 (20 × 32 × 7) | 2 | J5: Gabel R und Lasche | offen |
| 2.2e | Rillenkugellager 6806 (30 × 42 × 7) | 1 | J5: Gabel L, Kabel durch die Mitte | offen |
| 2.2f | 688ZZ (2), Gleitbuchse SF-1 0810 (1), Anlaufscheibe 8 × 14 × 0,5 (1) | 1 Satz | Doppelrad J5 | offen |
| 2.2g | D-Welle Ø 8 (Abflachung 0,5 mm auf der ganzen Länge), 54 mm | 1 | Zwischenwelle J5, dreht beide Spannbuchsen | offen |
| 2.2h | Passscheibe DIN 988, 20 × 28 × 0,3 | 1 | J5 zwischen Rad Z60 und Lager R (nie zwischen Hand und Lager), bei Bedarf | offen |
| 2.3 | Zahnriemen GT2 geschlossen 200 mm, 10 breit | 1 | J4 Stufe 1 | offen, erst nach dem Gehäuse J4 bestellen |
| 2.4 | Zahnriemen HTD-3M 219 mm (73 Zähne), 15 breit | 1 | J4 Stufe 2 | offen, erst nach dem Gehäuse J4 bestellen |
| 2.5 | Zahnriemen GT2 geschlossen 180 mm (90 Zähne), 10 breit | 1 | J5 Stufe 1 | offen, im Handel gefunden |
| 2.6 | Zahnriemen HTD-3M 207 mm (69 Zähne), 15 breit | 1 | J5 Stufe 2 | offen, Normgrösse 207-3M-15 |

## 3 Schrauben, Einsätze

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.1 | M3 × 10, Zylinderkopf | 20 | Platten unten 8, oben 8, Gabel J5 L 4 | 5 da (Nutzer 22.12.), offen 15 |
| 3.1a | M3 × 8, Zylinderkopf | 7 | Exzenter J4 2 (je Scheibe passt genau **eine**, das ist richtig), Motor J4 2, Motor J5 3 | offen |
| 3.1d | M3 × 10, **Senkkopf** | 7 | Gabel J5 R an Rad J4 5, Fuss der Lasche J5 2 | offen |
| 3.1e | M3 × 6, **Senkkopf** | 1 | Nase J4, schneidet sich ins PLA | offen |
| 3.1g | Madenschraube M3 × 6 | 1 | Lasche J5, hält die Spannbuchse | offen |
| 3.1f | M5 × 40, Zylinderkopf | 1 | J5-Achse: Zapfen, Rad und Handzapfen | offen |
| 3.1b | M3 × 12, **Senkkopf** (DIN 7991 / ISO 10642) | 3 | Anschlagbock J4 (Kopf muss bündig sein, darüber dreht der vordere Unterarm) | offen |
| 3.1c | M2 × 12, Zylinderkopf | 4 | Endschalter J4 2, J5 2, schneidet sich 5,6 mm ins PLA | klären |
| 3.2 | M3 × 20, Zylinderkopf | 10 | Gelenkscheibe R an Z72 6, Gehäuse J4 zusammen 4 | offen |
| 3.3 | M3-Einschmelzgewinde 5 mm (Loch Ø 4,0) | 47 | Z72 10, Gelenkscheibe 4, Gehäuse J4 unten 11 und oben 10, Rad J4 5, Gabel J5 R 6, Lasche J5 1 | offen |
| 3.4 | Kabelbinder 2,5 × 100 | 3 | Seitenplatte L (Kopf innen), Schalterkabel an Gehäuse J4 oben und an Gabel J5 L | klären |

## 4 Antrieb

| Pos. | Teil | Menge | Status |
|---|---|---|---|
| 4.1 | NEMA 17, 17CS04A-170E | 1 | da |
| 4.1a | NEMA 17, 34 mm lang (Motor J5) | 1 | offen |
| 4.2 | Ritzel GT2, 20 Zähne, Bohrung 5, 10 breit | 1 | klären |
| 4.2a | Ritzel GT2, 16 Zähne, Bohrung 5, 10 breit | 1 | offen |
| 4.3 | Mikroschalter KW11 mit Rolle (KW11-3Z) | 2 (J4, J5) | offen |

Die Schalen und alle Magnete dafür (auch die 12 in Seitenplatten, Gabeln und Lasche) stehen in `schalen-arm.md`.

## Was noch zu bestellen ist

Teile für Fuss und J4 (alles ohne «J5») sind freigegeben. Am besten trotzdem erst zusammen mit J5 und der Hand bestellen.
