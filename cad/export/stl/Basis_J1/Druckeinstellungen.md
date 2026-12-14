# Druckeinstellungen Basis J1

Stand 26.11.2026, Bauraummodell V2.2 (`cad/skripte/basis_j1.py`). Die STL-Dateien liegen **so, wie das Teil im Arm sitzt**. Wo «umdrehen» steht, das Teil im Slicer um 180° kippen («Auf Fläche legen»).

Gemeinsam: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI, kein Brim, **keine Stützen** (ausser wo angegeben). Brücken (Ø 6,2-Taschenböden, 8,7-mm-Deckel Kabelloch) brauchen keine. **In Bambu Studio «Stützen aktivieren» AUS lassen.** Ist es an (Baum auto), stützt Bambu auch diese kurzen Brücken, weil «Brücken nicht stützen» im Profil aus ist; dünne Bäume im Kasteninneren können umfallen und den Druck verderben. Stand STL Sockelgehäuse: 30.11.2026, Motorkasten: 30.11.2026 abends (Fix: Motorauflagen hatten 0,5–0,8 mm Luft zur Seitenwand und hingen frei, Slicer stützte sie, sie fielen beim Druck ab; jetzt 1,2 mm in die Wand verschmolzen, mit Bambu Studio nachgeslict: keine Stützen mehr unter den Auflagen).

## Jetzt druckbar (hängt nicht von der 6810-Passprobe ab)

| Datei | Menge | Material | Wände | oben / unten | Infill | Lage auf dem Bett | Nacharbeit |
|---|---|---|---|---|---|---|---|
| `Passprobe_6810_Sitz_Magnet.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Bund unten) | – |
| `Passprobe_6810_Zapfen.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Fuss unten) | **zuerst** 3 Einschmelzgewinde oben setzen |
| `Spannring_fuer_Probe.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | **umdrehen** (Nut oben) | O-Ring OD 53 × 1,5 einlegen |
| `Motorkasten.stl` | 1 | **PLA schwarz** | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Boden unten) | 4 Einschmelzgewinde in den Auflagen, 4 Magnete oben |
| `Motorplatte.stl` | 1 | **PETG weiss** | 4 | 4 / 4 | 25 % Gyroid | flach | – |
| `Sockelgehaeuse_links.stl`, `_rechts.stl` | je 1 | **PLA schwarz** | 4 | 4 / 4 | 25 % Gyroid | **umdrehen** (Deckel unten) | Magnete, 1 Zylinderstift 3 × 12 je Hälfte einkleben |
| `Farbring_J1_links.stl`, `_rechts.stl` | je 1 | PLA rot | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Magnettaschen unten) | Magnete |
| `Kastenkappe.stl` | 1 | PLA weiss | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Rand unten) | Magnete |
| `Bock_unten.stl` | 1 | PLA grau | 4 | 4 / 4 | 25 % Gyroid | wie exportiert (Laschen unten) | 3 Einschmelzgewinde, unteres 608 einpressen |
| `Bock_Deckel.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | **umdrehen** (Lagersitz oben) | oberes 608 einpressen |
| `Distanzring_unten.stl`, `_oben.stl` | je 1 | PLA grau | 3 | – | 15 % Gyroid | flach | – |
| `Scheibe_GT2_80Z.stl` | 1 | PLA grau | 4 | 4 / 4 | 25 % Gyroid | **umdrehen** (obere Bordscheibe unten, Nabe oben) | 2 Einschmelzgewinde radial |
| `Schalterhalter.stl` (Stand 07.12.2026, KW11 ausgemessen) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | **umdrehen** (Schalterauflage unten, Lasche zeigt nach oben, Muttertaschen oben offen) | 2 Muttern M2 einlegen; das M3-Loch in der Lasche (Ø 3,4) ist eine kurze Brücke, keine Stützen |

**Magnete:** Sekundenkleber in die Tasche, **Polung mit dem Gegenstück prüfen** (müssen sich anziehen).

## Nach bestandener Passprobe (STL vom 08.12.2026, Zapfen Ø 50,25; Grundplatte und Nabe neu vom 09.12.2026, Gutachten R2)

| Datei | Menge | Material | Wände | oben / unten | Infill | Lage auf dem Bett | Nacharbeit |
|---|---|---|---|---|---|---|---|
| `Grundplatte.stl` (STL 09.12.2026: M3-Muttertaschen Eckmass 6,7) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | wie exportiert (Platte unten) | 4 Einschmelzgewinde (Zapfen 3, Absatz 1), 4 M3-Muttern unten (Tropfen Kleber), 4 Magnete |
| `Nabe_Drehteller.stl` (STL 09.12.2026 abends: alle Unterseiten mind. 61° steil, Lagerabsatz als Schräge, unterer Bord als Schräge; geprüft ohne Überhang) | 1 | PLA grau | 4 | 4 / 4 | 25 % Gyroid | **umdrehen** (Teller unten) | 4 M5-Muttern **einkleben**; Lagersitze nicht nacharbeiten. Einzige waagrechte Stellen: kurze Brücken (ca. 1,7 mm) über den Zahnlücken am unteren Bord, keine Stützen |
| `Anschlagring_6810_oben.stl` (neu 09.12.2026) | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | **umdrehen**: breite, flache Seite aufs Bett | keine; kommt vor dem oberen 6810 in die Nabe (flache Seite nach oben) |
| `Spannring.stl` | 1 | PLA grau | 3 | 4 / 4 | 15 % Gyroid | **umdrehen** (Nut oben) | O-Ring einlegen |
| `Distanzring_oben.stl` (neu, 2,0 statt 2,5 hoch) | 1 | PLA grau | 3 | – | 15 % Gyroid | flach | ersetzt den bisher gedruckten, nichts schleifen |

Alle ohne Stützen.

## Passprobe: was prüfen und melden

1. **Ring (Ø 65,2):** Das 6810 von oben bis auf den Bund drücken. Fällt es hinein, geht es von Hand mit Druck (so soll es sein), oder klemmt es?
2. **Zapfen (Ø 50,25 gezeichnet, Stand 08.12.2026):** Nach dem Setzen der Einsätze das 6810 aufschieben. Ist es lose oder kippelt es, ist es leicht schiebbar ohne Spiel (so soll es sein), oder klemmt es? Hat sich der Zapfen ausgebeult?
3. **Spannring:** Mit O-Ring und 3 × M3 × 10 bis auf Block anziehen. Dreht das Lager danach noch leicht, aber ohne Spiel?
4. **Magnete:** Fallen sie heraus, halten sie ohne Kleber, oder passen sie nicht hinein?
5. Wenn möglich mit dem Messschieber an 2 Stellen messen: Innen-Ø Ring, Aussen-Ø Zapfen.
