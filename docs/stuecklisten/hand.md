# Stückliste: Hand J6 mit Werkzeugwechsler

Stand 22.12.2026, passend zu `cad/skripte/hand_j6.py` und `hand_j6_kopf.py`. Stückzahlen gegen die Listen im Skript gezählt (`S_HK` 4, `S_ZL` 4, `S_K6` 5, `S_M6` 2, `S_BL` 2, `S_KH` 2, `KUG6` 3, `MAG6` 3, `KON6` 6). **Gutachten R3: nur Testteile druckbar (8/10), siehe `docs/reviews/2026-12-22-hand-j6.md`.** Zuerst Servo (2.5), Riegelschalter (2.7) und Ritzel (2.3) beschaffen und messen.

**Status:** *offen* = noch zu beschaffen · *klären* = bitte nachsehen · *da* = vorhanden.

## 1 Druckteile

BambuLab A1, Düse 0,4, «0.20mm Standard @BBL A1», 3 Wände, 4/4, 15 % Gyroid, Stützen aus. Lage, Brim und Nachbearbeitung je Teil: `cad/export/stl/Hand_J6/Druckeinstellungen.md`.

| Pos. | STL | Menge | Material |
|---|---|---|---|
| 1.1 | Handkoerper, Lagerkopf_J6, Motorblende_J6, Kopf_J6 | je 1 | PLA weiss |
| 1.2 | Handzapfen_L, Rad_J6_Z80, Klemmring_J6, Distanzhuelse_J6, Haltering_J6 | je 1 | PLA schwarz |
| 1.3 | Halter_KW11_J6, Kopfdeckel_J6, Kamerahalter_J6 | je 1 | PLA schwarz |
| 1.4 | Werkzeugplatte | 1 je Werkzeug | PLA schwarz |
| 1.5 | Riegel_J6 | 1 | PETG (Dauerdruck, PLA kriecht) |
| 1.6 | Riemenschutz_J6 | 1 | PLA rot |

## 2 Lager, Riemen, Antrieb

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 2.1 | Rillenkugellager 6803 (17 × 26 × 5) | 2 | J6 | offen |
| 2.2 | Zahnriemen GT2 geschlossen 180 mm, **6 breit** | 1 | J6 | offen |
| 2.3 | Ritzel GT2, 16 Zähne, Bohrung 5, für 6-mm-Riemen, höchstens 13 lang, **Bordscheibe höchstens Ø 13** | 1 | J6 | offen |
| 2.4 | NEMA 14, 35 × 35 × 26 mm, 14 Ncm, 0,4 A (z. B. 14HS10-0404S), Welle auf 15 mm kürzen | 1 | J6 | offen, Drehmomentkurve vorher ansehen |
| 2.5 | Servo MG90S | 1 | Riegel, inneres Ohr 4 mm kürzen | klären, Masse messen |
| 2.6 | Mikroschalter KW11 mit Rolle (KW11-3Z) | 1 | Nullpunkt J6 | offen |
| 2.7 | Mikroschalter D2F (12,8 × 5,8 × 6,5) ohne Hebel | 1 | Riegel zu | offen, Masse messen |

## 3 Schrauben, Kleinteile

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.1 | M3 × 10, Zylinderkopf | 7 | Kopf an Rad 5, Kamerahalter 2 | offen |
| 3.2 | M3 × 12, Zylinderkopf | 4 | Lagerkopf an Handkörper | offen |
| 3.3 | M3 × 6, Zylinderkopf, mit **kleiner** Scheibe Ø 6 (DIN 433) | 2 | Motor J6 | offen |
| 3.3a | M3 × 8, **Senkkopf** | 2 | Schalterhalter | offen |
| 3.3b | M2 × 8 | 1 | Mitnehmerstift am Servohebel, Kopf absägen | klären |
| 3.3c | Kabelbinder 2,5 × 100 | 2 | Zugentlastung | klären |
| 3.4 | M3 × 16, Zylinderkopf | 2 | Riemenschutz und Motorblende, schneidet sich ins PLA | offen |
| 3.5 | M3 × 16, **Senkkopf** | 4 | Handzapfen L | offen |
| 3.6 | Madenschraube M3 × 6 | 2 | Klemmring | offen |
| 3.7 | M2 × 10, Zylinderkopf | 2 | Schalter J6 | klären |
| 3.8 | M3-Einschmelzgewinde 5 mm (Loch Ø 4,0) | 23 | Handkörper 8, Lagerkopf 2, Rad 5, Klemmring 2, Kopf 2, Werkzeugplatte 4 | offen |
| 3.9 | M5 × 25, Zylinderkopf | 1 | Anschlag J5, schneidet sich ins PLA | offen |
| 3.10 | M5-Mutter | 1 | im Handkörper, für die J5-Achse (M5 × 40 in `unterarm.md`) | klären |
| 3.11 | M4 × 16, Zylinderkopf, auf 14,5 gekürzt, mit Mutter | 1 je Werkzeug | Zugbolzen für den Riegel | offen |
| 3.12 | Stahlkugel Ø 6 | 3 | Kupplung | offen |
| 3.13 | Magnet Ø 6 × 3 | 3, dazu 3 je Werkzeug | Zentrierung | da |
| 3.14 | Stift Ø 3 × 6 | 1 | Codierstift | offen |
| 3.15 | Federkontaktstift (Loch Ø 1,8) | 6 | Kontakte im Kopf | offen, Typ wählen |
| 3.16 | M2 × 6 Zylinderkopf DIN 84 mit Mutter | 6 je Werkzeug | Gegenkontakte | offen |
| 3.17 | Kameramodul 25 × 24 mm mit 4 × M2 × 8 und Muttern | 1 | Kamera | klären |

Die Waage gehört zur Werkzeugablage und steht nicht in dieser Liste.
