# Stückliste: Schalen Oberarm, Unterarm und Handgabel

Stand 22.12.2026, passend zu `cad/skripte/schalen_arm.py` (Form 4) und `schalen_magnete.py`. Stückzahlen gegen das Skript gezählt (`TEIL_S` 6 Schalen, `MAG_SCHALEN` 19 Plätze, je 1 Magnet im Gerüst und 1 in der Schale).

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen.

## 1 Druckteile

BambuLab A1, Düse 0,4, «0.20mm Standard @BBL A1», Schicht 0,20, 3 Wände, 4/4, 15 % Gyroid, Stützen aus, kein Brim, flache Aussenfläche unten. Einzelheiten und Schicht für den Farbwechsel: `cad/export/stl/Schalen_Arm/Druckeinstellungen.md`.

| Pos. | STL | Menge | Material | g ca. | sitzt auf | Magnete |
|---|---|---|---|---|---|---|
| 1.1 | Schale_Oberarm_R | 1 | PLA weiss, Rand schwarz | 91 | Platte_R_Oberarm | 4 |
| 1.2 | Schale_Oberarm_L | 1 | PLA weiss, Rand schwarz | 69 | Platte_L_Oberarm | 3 |
| 1.3 | Schale_Unterarm_R | 1 | PLA weiss | 53 | Seitenplatte_R | 3 |
| 1.4 | Schale_Unterarm_L | 1 | PLA weiss | 43 | Seitenplatte_L | 3 |
| 1.5 | Schale_Handgabel_R | 1 | PLA weiss, Rand schwarz | 53 | Gabel_J5_R (2), Lasche_J5 (1) | 3 |
| 1.6 | Schale_Handgabel_L | 1 | PLA weiss, Rand schwarz | 35 | Gabel_J5_L | 3 |

## 2 Kleinteile

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 2.1 | Neodym-Magnet Ø 6 × 3 mm | 38 | 19 im Gerüst, 19 in den Schalen | da (ca. 120; Basis 31, Säule 30, Hand 3 und 3 je Werkzeug: reicht knapp) |
| 2.2 | Sekundenkleber | – | Magnete | da |
| 2.3 | PLA weiss | ca. 330 g | Schalen | klären |
| 2.4 | PLA schwarz | ca. 15 g | Rand an 4 Schalen (freiwillig) | da, Menge klären |

## 3 Was offen bleibt (Absicht)

- **Motor J3 ist hinten sichtbar.** Der Unterarm klappt beim Zurückbiegen bis dicht an ihn heran, eine Haube passt nicht. Dafür kühlt der Motor besser.
- **Vorn zwischen den Oberarm-Platten keine Blende.** Der Unterarm klappt bei J3 ab +115° genau dort hinein.
- **Zwischen den Handgabel-Schalen offen:** Dort schwenkt die Hand mit dem Motor J6.
