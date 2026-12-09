# HANDOFF – KI-Integrierter Roboterarm (Stand 09.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis J1 V2.2** (basis_j1.py, Gutachten 8/10, docs/basis-j1.md): alle Kaufteile da, alle STL exportiert. Offen im Druck: Grundplatte, Nabe_Drehteller, Spannring, Distanzring_oben (Stützen aus).
- **Not-Aus (09.12.):** Taster Sweideer LA155A, 2 Blöcke je 1 Öffner (beide gemessen: ca. 0,2–0,4 Ω, offen bei gedrückt). Block 1 (11-12) in der +24-V-Leitung zwischen F2 und Shield-VIN: vom Nutzer eingebaut. Gehäuse `notaus.py` neu (Innentiefe 60, Loch Ø 22,2, Kabellöcher als Tropfen), STL neu, je 1 Körper. Masse: Gewinde 21,4, Ring 28,8, Pilz 38,6, Blöcke 29,9 × 33,7, Gewindeanfang bis Unterkante 49 mm.
- Schema (KiCad-Skript `kicad_j2_schema.py`, Bild `kicad_j2_bild.py`, Skizze `notaus_anleitung_bild.py`, docs/schema/verdrahtung-j2.md) zeigt S1, W6 (Block 2 an A0), W7 (an 5V), R1 1 kΩ.
- Arduino Uno (COM10): GRBL 1.1h, Z-Motor läuft ($102=3200 = 1 mm/Umdrehung, $112=60, $122=0.5), Zustand Idle, Z = 0.
- App «Roboter-Studio»: M0–M6b fertig; offen M6c, M7, M8, M9.
## Entscheidungen
- **Motor darf nach Not-Aus nicht von selbst weiterlaufen** (Nutzerwunsch): Block 2 (21-22) hält A0 (GRBL-Reset) über 5V auf High, R1 1 kΩ zieht A0 beim Öffnen auf 0 V. 10 kΩ ist zu hoch, 4,7 kΩ oder kleiner. Am Uno gibt es kein `$14`, daher diese Schaltung.
- Echte Teile in die V6-Hülle, Gestaltung nur aus Drehteil, Sockel schwarz, PETG nur zwingend.
## Offen
- **Nutzer:** Block 2 verdrahten (Kabel 1 oben → 5V, Kabel 2 unten → A0, R1 A0 → GND), dann Multimeter A0-GND: ca. 5 V, gedrückt 0 V (Skizze docs/schema/notaus-anschluss.png). Pinlage am Shield nicht aus dem Datenblatt belegt, dass A0 bei GRBL 1.1h Reset ist: ungeprüft.
- **Nicht vergessen (Nutzer: «merk dir das»):** erst Reset-Test per Serial (Pilz im Stillstand), dann **Z-Motor 60 s laufen lassen** (`G91 G1 Z60 F60`, COM10, Skript bricht bei Alarm/Reset ab und sendet nichts mehr, Skript lag im Scratchpad, neu schreiben).
- Not-Aus-Deckel zuerst allein drucken (Ø 22,2 prüfen); Abflachung am Gewinde? Klemmenlage am Block ungeprüft (Kabellochhöhe 14 mm).
- QElectroTech-Plan (`cad/qet/j2-pruefstand.qet`) und Vorschaubild in index.md noch ohne Not-Aus; verdrahtung-j2.pdf neu erzeugen (war gesperrt).
- Einkauf ab 16.12.: Octopus Pro F446 + Pult, C14-Einbaubuchse mit Sicherungshalter und Netzschalter. Mit Octopus: Block 2 als Öffner an PF3.
## Nächster Schritt
Nutzer meldet Verdrahtung und Messwerte; Reset-Test, dann Z-Lauf 60 s. Danach Basis montieren, sobald Grundplatte/Nabe gedruckt sind.
## Dateien
cad/skripte/notaus.py, kicad_j2_schema.py, basis_j1.py; docs/schema/, docs/grbl-j2.md, docs/stuecklisten/werkstattteile.md. Fusion: neues leeres Dokument nötig (notaus.py löscht alle Bauteile).
