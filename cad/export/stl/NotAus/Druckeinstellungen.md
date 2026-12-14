# Druckeinstellungen Not-Aus-Gehäuse

Drucker BambuLab A1, Düse 0,4 mm, Bambu Studio. Grundlage ist das Profil **«0.20mm Standard @BBL A1»**; geändert wird nur, was unten steht. Beide Teile passen zusammen auf ein Druckbett (Gehäuse mit Ohren 98 × 66 mm, Deckel 66 × 66 mm).

## Für alle Teile gleich

| Einstellung | Wert |
|---|---|
| Material | PLA (Bambu PLA Basic oder Generic PLA) |
| Schichthöhe | 0,20 mm |
| Obere / untere Schichten | 5 / 4 |
| Infill-Muster | Gyroid |
| Stützen | **aus** (Kabelöffnungen Ø 9 mm sind als Tropfen mit 45°-Spitze geformt, daher ohne Stütze druckbar) |
| Brim | aus |
| Druckplatte | Textured PEI oder Smooth PEI, vorher fettfrei |

## Je Teil

| Datei | Lage auf dem Druckbett | Wände | Infill | Hinweis |
|---|---|---|---|---|
| `NotAus_Gehaeuse.stl` | Boden unten, offen nach oben (wie exportiert) | 4 | 25 % Gyroid | Sicherheitsteil: Ohren und Dome nicht ausdünnen, Wände 4 |
| `NotAus_Deckel.stl` | flach, Montagebohrung wie exportiert | 3 | 15 % Gyroid | Bohrung Ø 22,2 mm (Gewinde gemessen Ø 21,4): **zuerst den Deckel allein drucken** und den Taster einsetzen. Zu eng: Rundfeile; Deckel passt er nicht, Mass im Skript ändern |

Nachbearbeitung: Einschmelzgewinde M3 (4 Stück) in die Dome des Gehäuses mit dem Lötkolben einsetzen (Bohrung 4,0 mm als Startwert, danach nach Toleranztest). Fäden aus den Kabelöffnungen entfernen.

Stand 09.12.2026: Innentiefe 60 mm (Gehäuse aussen 98 × 66 × 63 mm), angepasst an den Sweideer LA155A (Strecke Gewindeanfang bis Unterkante Blöcke 49 mm). Beide STL im Skript geprüft: je 1 Körper, kein Überhang flacher als 45°.

Filament gesamt: ca. 40–55 g PLA.
