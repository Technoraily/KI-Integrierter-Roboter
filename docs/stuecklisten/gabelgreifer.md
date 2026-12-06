# Vollständige Stückliste: Gabelgreifer V1

Stand 06.12.2026, passend zu `cad/skripte/gabelgreifer.py`. Zweck: Paletten aus einem Regal holen wie ein Gabelstapler (Einfahren, 8 mm anheben, herausziehen); kein Antrieb, das «Greifen» macht der Arm. Sitzt auf der Werkzeugseite des Werkzeugwechslers ([werkzeugwechsler.md](werkzeugwechsler.md)). In der App: Profil `app/robots/werkzeuge/gabelgreifer.json` (TCP 29 / 0 / 52,4 mm im Flanschsystem). **Status:** *da* = vorhanden · *offen* = noch zu kaufen · *klären* = bitte nachsehen.

## 1 Druckteile (STL in `cad/export/stl/Gabelgreifer/`)

| Pos. | Teil | Menge | Material | cm³ | Drucklage | Wände | Infill | Obere / untere | Stützen | Brim |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | `Gabelgreifer.stl` (65 × 64 × 66 mm) | 1 | PLA | 30,7 | Plattenrückseite unten, Zinken nach oben | 4 | Gyroid 40 % | 5 / 4 | aus | 5 mm |

Vollständige Einstellungen: `cad/export/stl/Gabelgreifer/Druckeinstellungen.md` (BambuLab A1, 0,4 mm, «0.20mm Standard @BBL A1», 0,20 mm).

Voraussetzung (eigene Stückliste): Werkzeugwechsler `WF_Master` und `WF_Werkzeug` mit 4 Einschmelzgewinden M3 für den Greifer.

## 2 Schrauben

| Pos. | Teil | Länge | Menge | Verwendung | Status |
|---|---|---|---|---|---|
| 2.1 | Zylinderkopfschraube M3, DIN 912 | 8 mm | 4 | Gabelgreifer an `WF_Werkzeug` (Lochkreis r = 16 mm; fasst 5,3 mm im Einschmelzgewinde) | klären (= Pos. 3.5 der Werkzeugwechsler-Liste) |

## 3 Kaufteile, Elektrik

Keine. Der Gabelgreifer hat keinen Antrieb und keine Sensoren.

## 4 Messmittel, Werkzeug, Verbrauchsmaterial

| Pos. | Teil | Verwendung | Status |
|---|---|---|---|
| 4.1 | Innensechskantschlüssel 2,5 mm | M3 DIN 912 anziehen | klären |
| 4.2 | Messschieber | Zinkenabstand (Innenmass 32 mm) und Zinkendicke 6 mm prüfen | da |
| 4.3 | Spachtel / Entgrater | Brim entfernen | klären |
| 4.4 | PLA ca. 35 g | Druck | da |

## Was noch zu bestellen ist

Nichts, falls 4 Schrauben M3 × 8 vorhanden sind (bitte nachsehen). Sonst M3 × 8 DIN 912 (Packung, ca. CHF 3).

## Offen

- Paletten für Versuche am echten Arm: Öffnungen für die Zinken (zwei Schlitze 10 × 10 mm, Mitte ±20 mm) – noch nicht konstruiert, in der Simulation sind Paletten einfache Kisten.
- Lastrechnung: Gabel 60 mm lang, Palette bis 150 g ergibt am Zinkenfuss rund 0,05 Nm; unkritisch, am echten Teil prüfen.
- Gutachten (Prüfverfahren) steht noch aus.
