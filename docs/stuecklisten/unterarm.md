# Stückliste: Unterarm (im Aufbau)

Stand 22.12.2026, passend zu `cad/skripte/unterarm_fuss_j3.py`, `unterarm_platten.py` und `unterarm_j4_bauraum.py`. Stückzahlen gegen die Listen im Skript gezählt (`W_SCHR_UA` und `OBEN` je 4 pro Seite, `PFOSTEN` 4, `EX_P` 3 je Gehäuse, `BOCK_S` 3, `SW_LOCH` 2, `RAD_S` 6, `MS4` 3, 6 Löcher bei r 25). **Unvollständig:** vorderer Unterarm sowie die Hand J5/J6 fehlen noch.

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen.

## 1 Druckteile

BambuLab A1, Düse 0,4, «0.20mm Standard @BBL A1», Schicht 0,20, 3 Wände, 4/4, 15 % Gyroid, Stützen aus, kein Brim. STL und Einzelheiten: `cad/export/stl/Unterarm_J4/Druckeinstellungen.md`.

| Pos. | STL | Menge | Material | Freigabe | Lage | Nachbearbeitung |
|---|---|---|---|---|---|---|
| 1.1 | Z72_J3_mit_Kabeldose | 1 | PLA schwarz | **druckbar** (8/10) | Zahnfläche unten, Elefantenfuss-Ausgleich 0,15 mm | 10 M3-Einsätze, 1 × 608 |
| 1.2 | Gelenkscheibe_J3_R | 1 | PLA schwarz | **druckbar** (8/10) | Innenseite unten | 4 M3-Einsätze, 1 × 608 |
| 1.3 | Seitenplatte_R | 1 | PLA weiss | warten auf Gehäuse J4 | Innenseite unten | – |
| 1.4 | Seitenplatte_L | 1 | PLA weiss | warten auf Gehäuse J4 | Innenseite unten | Schlitzkanten entgraten |
| 1.5 | Doppelrad_GT2Z72_3MZ16 (Kopie aus `Saeule_J2/`) | 1 | PLA weiss | warten auf Gehäuse J4 | GT2-Seite unten | wie Säule |

| 1.6 | Gehaeuse_J4_unten / _oben | je 1 | PLA weiss | warten auf Gutachten | siehe Druckeinstellungen | 11 / 10 M3-Einsätze |
| 1.7 | Rad_J4_Z64, Zapfen_J4 | je 1 | PLA schwarz | warten auf Gutachten | siehe Druckeinstellungen | Rad 6 M3-Einsätze |
| 1.8 | Exzenter_J4 | 2 | PLA schwarz | warten auf Gutachten | Scheibe unten | – |
| 1.9 | Pendel_J4 | 1 | PLA rot | warten auf Gutachten | flach | – |
| 1.10 | Anschlagbock_J4 | 1 | PLA schwarz | warten auf Gutachten | Deckplatte unten | Zapfen entgraten |

## 2 Lager, Riemen

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 2.1 | Rillenkugellager 608ZZ (8 × 22 × 7) | 2 | Armlager J3 | klären |
| 2.2 | Rillenkugellager 6806 (30 × 42 × 7) | 1 | J4 unten (Zapfen) | offen, erst nach dem Gehäuse J4 bestellen |
| 2.2a | Rillenkugellager 6808 (40 × 52 × 7) | 1 | J4 oben (Rad) | offen, erst nach dem Gehäuse J4 bestellen |
| 2.2b | Silberstahl Ø 8, ca. 49 mm | 1 | Achse Doppelrad J4 in den Exzentern, Länge vor dem Sägen prüfen | offen |
| 2.2c | 688ZZ (2), Gleitbuchse SF-1 0810 (1), Anlaufscheibe 8 × 14 × 0,5 (1) | 1 Satz | Doppelrad J4 wie Säule | offen |
| 2.3 | Zahnriemen GT2 geschlossen 200 mm, 10 breit | 1 | J4 Stufe 1 | offen, erst nach dem Gehäuse J4 bestellen |
| 2.4 | Zahnriemen HTD-3M 219 mm (73 Zähne), 15 breit | 1 | J4 Stufe 2 | offen, erst nach dem Gehäuse J4 bestellen |

## 3 Schrauben, Einsätze

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.1 | M3 × 10, Zylinderkopf | 16 | Platten unten 8, oben 8 | 5 da (Nutzer 22.12.), offen 11 |
| 3.1a | M3 × 8, Zylinderkopf | 9 | Exzenter 6 (3 je Scheibe), Motor J4 3 | offen |
| 3.1b | M3 × 12, **Senkkopf** (DIN 7991 / ISO 10642) | 3 | Anschlagbock J4 (Kopf muss bündig sein, darüber dreht der vordere Unterarm) | offen |
| 3.1c | M2 × 12, Zylinderkopf | 2 | Endschalter J4, schneidet sich 5,6 mm ins PLA | klären |
| 3.2 | M3 × 20, Zylinderkopf | 10 | Gelenkscheibe R an Z72 6, Gehäuse J4 zusammen 4 | offen |
| 3.3 | M3-Einschmelzgewinde 5 mm (Loch Ø 4,0) | 41 | Z72 10, Gelenkscheibe 4, Gehäuse J4 unten 11 und oben 10, Rad J4 6 | offen |
| 3.4 | Kabelbinder 2,5 × 100 | 2 | Seitenplatte L (Kopf innen), Schalterkabel an Gehäuse J4 oben | klären |

## 4 Antrieb

| Pos. | Teil | Menge | Status |
|---|---|---|---|
| 4.1 | NEMA 17, 17CS04A-170E | 1 | da |
| 4.2 | Ritzel GT2, 20 Zähne, Bohrung 5, 10 breit | 1 | klären |
| 4.3 | Mikroschalter KW11 mit Rolle (KW11-3Z) | 1 | offen |

## Was noch zu bestellen ist

**Jetzt nichts.** Gesammelt bestellen, wenn das Gehäuse J4 das Gutachten bestanden hat.
