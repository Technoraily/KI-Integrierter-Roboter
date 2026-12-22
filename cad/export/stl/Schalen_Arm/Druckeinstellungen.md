# Schalen Oberarm, Unterarm und Handgabel – Druckeinstellungen (22.12.2026)

Form 4, vom Nutzer am 22.12.2026 freigegeben. **Gutachten Runde 2: 8/10, druckbar** (zuerst die Probe). Skript `cad/skripte/schalen_arm.py` (Form: `schalen_form.py`, Magnetplätze: `schalen_magnete.py`). Die STL liegen in **Drucklage** auf der kleinen flachen Aussenfläche: im Slicer nicht drehen.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**.

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Höhe mm | schwarz ab Schicht (Unterkante / Oberkante) | g ca. | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Schale_Handgabel_L.stl` (**zuerst, als Probe**) | 1 | PLA weiss, Rand schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 27 | 126 (25,0 / 25,2 mm) | 35 | 3 Magnete |
| `Schale_Handgabel_R.stl` | 1 | PLA weiss, Rand schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 52 | 246 (49,0 / 49,2 mm) | 53 | 3 Magnete |
| `Schale_Oberarm_R.stl` | 1 | PLA weiss, Rand schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 42 | 197 (39,2 / 39,4 mm) | 91 | 4 Magnete |
| `Schale_Oberarm_L.stl` | 1 | PLA weiss, Rand schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 32 | 151 (30,0 / 30,2 mm) | 69 | 3 Magnete |
| `Schale_Unterarm_R.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 72 | – | 53 | 3 Magnete |
| `Schale_Unterarm_L.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flache Aussenfläche unten | 53 | – | 43 | 3 Magnete |

Zusammen ca. 344 g, aus dem CAD-Volumen gerechnet (im Slicer noch nicht ermittelt). Die Wände sind 1,6 mm dick und werden deshalb fast voll gedruckt. Die weisse Sichtseite liegt auf dem Bett: Bett vorher sauber machen.

**Schwarzer Rand (freiwillig):** In der Vorschau rechts am Schieber auf die Schicht aus der Tabelle gehen, Rechtsklick, Pause oder Filamentwechsel einfügen. Ab dort schwarz weiterdrucken, es sind nur noch die letzten 2 bis 3 mm. Ohne Wechsel bleibt der Rand weiss, passen tut es genauso.

**Druckprüfung:** alle 6 OK, je 1 Körper, keine Stützfläche, Wand 1,6 mm (Grenze der Prüfung 1,2 mm). Die schrägen Flächen stehen mindestens 45° zum Bett (wie die Fase an `Schale_Fuss`). Zwei Hinweise «Voxelkante» (Oberarm_L, Handgabel_R) sind im Schnitt angesehen: normale Wandecken mit voller Dicke.

**Noch nicht erprobt:** Haltekraft der Magnete bei schnellen Bewegungen und ob sich die grossen dünnen Schalen beim Drucken verziehen. Darum zuerst nur `Schale_Handgabel_L` drucken und aufsetzen.

**Magnete einkleben (6 × 3):**
1. Alle Magnete im **Gerüst** mit derselben Seite nach aussen (die Seite vorher mit Filzstift markieren), bis auf den Grund der 4 mm tiefen Tasche. 1 Tropfen Sekundenkleber.
2. Kleber trocknen lassen. Dann je einen Schalenmagneten auf den Gerüstmagneten setzen, so wie er von selbst haftet, und die **aussen** liegende Seite markieren. Diese Seite kommt in den Zapfen der Schale.
3. Magnet in den Zapfen kleben, er steht 1 mm vor. Schale erst nach dem Trocknen aufsetzen.

**Montage:** Schalen zuletzt, nach Riemen, Schaltern und Kabeln. Jede Schale gerade von der Seite aufsetzen, zum Abnehmen gerade zur Seite ziehen. Danach J4 einmal von Hand ganz drehen: Zwischen den Unterarm-Schalen und den Handgabel-Schalen sind 2 mm Luft. Die beiden Unterarm-Hälften haben 1 mm Fuge.

**Bereits gedruckte Platten:** Taschen mit Bohrer Ø 6,2 bohren, 4 mm tief am vollen Durchmesser gemessen (die Bohrerspitze darf tiefer gehen, sonst steht der Magnet vor). Die Plätze stehen in `schalen_magnete.py`.
