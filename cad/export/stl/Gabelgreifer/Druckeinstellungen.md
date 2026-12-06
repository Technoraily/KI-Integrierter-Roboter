# Druckeinstellungen Gabelgreifer V1

Drucker BambuLab A1, Düse 0,4 mm, Bambu Studio. Grundlage ist das Profil **«0.20mm Standard @BBL A1»**; geändert wird nur, was unten steht. Skript: `cad/skripte/gabelgreifer.py` (06.12.2026). Teil 65 × 64 × 66 mm, 30,7 cm³, genau 1 Körper (im STL nachgezählt), keine Fläche zeigt nach unten (Überhangprüfung 06.12.).

| Einstellung | Wert |
|---|---|
| Datei | `Gabelgreifer.stl` |
| Material | PLA (grau oder rot) |
| Schichthöhe | 0,20 mm |
| Wände | 4 (Zinken 6 × 8 mm werden so fast voll) |
| Obere / untere Schichten | 5 / 4 |
| Infill | Gyroid, 40 % |
| Stützen | **aus** (Zinken stehen senkrecht, Rippen und Einführschräge zeigen nach oben, Löcher senkrecht) |
| Brim | **an, 5 mm** (zwei schlanke Zinken 60 mm hoch auf 6 × 8 mm Fuss: Brim gegen Ablösen) |
| Lage auf dem Bett | Rückseite der Platte (Seite zum Werkzeugwechsler) unten, Zinken zeigen nach oben, wie exportiert |
| Druckplatte | Textured PEI oder Smooth PEI, fettfrei |

Nachbearbeitung: Brim entfernen, Senkungen der 4 Schrauben M3 prüfen (Kopf DIN 912 muss ganz versenkt sein). Montage mit 4 × M3 × 8 (DIN 912) in die Einschmelzgewinde der Werkzeugseite `WF_Werkzeug` (Lochkreis r = 16 mm). Zinken zeigen am Arm zur Flansch-x-Achse (+x); steht die Gabel waagrecht nach vorn, liegen die Zinken unten.

Filament: ca. 35 g PLA (mit Infill 40 %, Schätzung Bambu Studio noch offen).
