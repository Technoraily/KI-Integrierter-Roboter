# Stückliste: Schiene J0 mit Werkzeugablage und Waage

Stand 22.12.2026, passend zu `cad/skripte/schiene_j0.py`. Stückzahlen gegen das Skript gezählt.

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen. **Erst nach dem Gutachten bestellen.** Preise sind grobe Schätzungen, nicht geprüft.

## 1 Druckteile

BambuLab A1, Düse 0,4 mm, «0.20mm Standard @BBL A1», Schicht 0,20, 3 Wände, 4 / 4, 15 % Gyroid, keine Stützen, kein Brim. Lage und Nachbearbeitung: `cad/export/stl/Schiene_J0/Druckeinstellungen.md`.

| Pos. | STL | Menge | Material | g je Stück |
|---|---|---|---|---|
| 1.1 | Riemenhalter_J0 | 2 | PLA schwarz | 27 |
| 1.2 | Riemendeckel_J0 | 2 | PLA schwarz | 4 |
| 1.3 | Umlenkrad_3M_Z24 | 1 | PLA weiss | 5 |
| 1.4 | Umlenkgabel_J0 | 1 | PLA weiss | 9 |
| 1.5 | Umlenkbock_J0 | 1 | PLA schwarz | 43 |
| 1.6 | Umlenkhaube_J0 | 1 | PLA schwarz | 61 |
| 1.7 | Motorbock_J0 | 1 | **PETG** schwarz (Motor wird warm) | 48 |
| 1.8 | Motorhaube_J0 | 1 | PLA schwarz, Streifen rot (freiwillig) | 83 |
| 1.9 | Wagenblock_J0 | 2 | PLA schwarz | 78 |
| 1.10 | Schalterhalter_J0 | 2 | PLA schwarz | 5 |
| 1.11 | Kettenwanne_breit_J0 | 3 | PLA schwarz | 54 |
| 1.12 | Kettenwanne_schmal_J0 | 3 | PLA schwarz | 25 |
| 1.13 | Kettenhalter_fest_J0 | 1 | PLA schwarz | 11 |
| 1.14 | Kettenhalter_beweglich_J0 | 1 | PLA schwarz | 16 |
| 1.15 | Schienenlehre_J0 | 1 | PLA, Farbe egal | 33 |
| 1.16 | Ablage_Ruecken_L | 1 | PLA schwarz | 139 |
| 1.17 | Ablage_Ruecken_R | 1 | PLA schwarz | 139 |
| 1.18 | Ablage_Gabel | 3 | PLA weiss | 47 |
| 1.19 | Waage_Boden | 1 | PLA schwarz | 49 |
| 1.20 | Waage_Haube | 1 | PLA schwarz | 60 |
| 1.21 | Waage_Teller | 1 | PLA weiss | 29 |
| 1.22 | Adapter_NEMA17_J0 | 1, nur bei NEMA 17 | **PETG** schwarz | 13 |

Dazu je Werkzeug eine `Werkzeugplatte` aus `Hand_J6/` (seit 22.12.2026 mit zwei seitlichen Nuten für die Ablage: **ältere Datei nicht mehr verwenden**).

## 2 Holz (Zuschnitt im Baumarkt, Plan: `docs/zeichnungen/Bohrplan_Schiene_J0.pdf`)

| Pos. | Teil | Menge | Mass | Status | ca. CHF |
|---|---|---|---|---|---|
| 2.1 | Brett, möglichst Multiplex | 1 | 1520 × 325 × 18 mm | offen | 25 |
| 2.2 | Ansatz für die Waage | 1 | 180 × 115 × 18 mm | offen | dabei |
| 2.3 | Schlittenplatte | 1 | 295 × 190 × 18 mm | offen | dabei |

## 3 Antrieb und Führung

| Pos. | Teil | Menge | Bemerkung | Status | ca. CHF |
|---|---|---|---|---|---|
| 3.1 | Linearführung MGN12, 1200 mm | 2 | gleiche Lieferung, damit sie gleich hoch sind | offen | 35 |
| 3.2 | Wagen MGN12**H** (lang, 45,4 mm) | 4 | meist 2 je Führung dabei | offen | dabei |
| 3.3 | Motor NEMA 23, ca. 76 mm lang, 1,9 Nm, 3 A | 1 | Welle Ø 6,35 oder 8 mm, mindestens 21 mm lang | offen | 28 |
| 3.4 | Treiber für 3 A und 48 V | 1 | externer Treiber (z. B. DM542T). **Vor dem Kauf prüfen**, ob ein Steckplatz am Octopus Pro mit 48 V reicht, dann entfällt er | klären | 20 |
| 3.5 | Netzteil 36–48 V, mindestens 150 W | 1 | der Not-Aus muss es mit abschalten | offen | 25 |
| 3.6 | Zahnrad HTD-3M, 24 Zähne, für 15-mm-Riemen | 1 | **Bohrung gleich wie die Motorwelle**, Bord höchstens Ø 28 | offen | 6 |
| 3.7 | Riemen HTD-3M, 15 mm breit, **offen**, 3 m | 1 | gebraucht werden ca. 2,55 m | offen | 12 |
| 3.8 | Kugellager 688ZZ (8 × 16 × 5) | 2 | Umlenkrad | klären | 2 |
| 3.9 | Stahlwelle Ø 8 × 31 mm | 1 | Reststück der anderen Wellen | klären | – |
| 3.10 | Gummipuffer Ø 20 × 15 mm mit Gewinde M6 × 18 | 2 | Endanschläge | offen | 4 |
| 3.11 | Mikroschalter KW11 mit Rolle | 2 | beide Enden, Öffner in Reihe | da (10 Stück gekauft) | – |

## 4 Schleppkette

| Pos. | Teil | Menge | Bemerkung | Status | ca. CHF |
|---|---|---|---|---|---|
| 4.1 | Schleppkette innen 15 × 20 mm, Biegeradius 28 mm, 1 m, **mit Anschlussstücken** | 1 | gebraucht werden ca. 0,65 m. Aussen höchstens 23 × 28 mm | offen | 9 |
| 4.2 | Schrauben für die Anschlussstücke (M3 oder M4) | 4–8 | nach dem Kauf messen | klären | – |
| 4.3 | Doppelseitiges Klebeband | ca. 2 m | hält die 6 Kettenwannen | klären | – |

## 5 Waage

| Pos. | Teil | Menge | Bemerkung | Status | ca. CHF |
|---|---|---|---|---|---|
| 5.1 | Wägezelle 5 kg, Balken 80 × 12,7 × 12,7 mm | 1 | 2 × M4 und 2 × M5, je 15 mm auseinander. **Vor dem Druck messen** | offen | 4 |
| 5.2 | HX711-Platine | 1 | im Sockel mit Klebeband | offen | 2 |

## 6 Schrauben

| Pos. | Teil | Menge | Wofür | Status |
|---|---|---|---|---|
| 6.1 | M3 × 8 | 24 | Wagen 16, Riemendeckel 4, Motorhaube 2, Waage 2 (mit NEMA 17: + 4) | klären (Bestand nicht gezählt) |
| 6.2 | M3 × 16 | 2 | Umlenkhaube | klären |
| 6.3 | M4 × 25 mit Scheibe | 17 | Wagenblöcke 6, Riemenhalter 4, Gabeln 6, Spannschraube 1 | klären |
| 6.4 | Mutter M4 | 17 | zu 6.3 | klären |
| 6.5 | M4 × 20 | 2 | Waage, Teller | klären |
| 6.6 | M5 × 16 | 6 | Motor 4, Wägezelle 2 | klären |
| 6.7 | Mutter M5 | 4 | Motor | klären |
| 6.8 | Mutter M6 mit Scheibe | 2 | Gummipuffer | klären |
| 6.9 | M2 × 12 mit Mutter | 4 | 2 Endschalter | klären |
| 6.10 | M3-Einschmelzgewinde Ø 5 × 4 | 10 | Riemenhalter 4, Motorbock 2, Umlenkbock 2, Waage 2 | klären |
| 6.11 | Holzschraube 4 × 20 Senkkopf | 23 | Motorbock 5, Umlenkbock 4, Kettenhalter 2, Ablage 6, Waage 6 | klären |
| 6.12 | Holzschraube 3,5 × 16 | 8 | Schalterhalter 4, Kettenhalter beweglich 4 | klären |
| 6.13 | Holzschraube 3 × 16, Kopf höchstens Ø 6 | 48 | Führungen, jedes zweite Loch | klären |
| 6.14 | Holzschrauben der Basis J1 | 8 | wie heute, **höchstens 16 mm im Holz** | da |

**Grobe Summe ohne Filament und Kleinschrauben: ca. CHF 170.** Mit dem kleinen NEMA 17 und dem vorhandenen 24-V-Netz wären es ca. CHF 60 weniger, dafür dauert 1 Meter ca. 2,5 statt 1,5 s.
