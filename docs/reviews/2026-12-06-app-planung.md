# Gutachten Planungsdokument Steuer-App (`docs/app/planung.md`)

Prüfverfahren: unabhängiger Agent, Note 1–10 (0–4 unbrauchbar, 5–7 gut mit Potenzial, 8–10 fertig), höchstens 3 Runden, ab 8 keine weitere.

## Runde 1 (06.12.2026): 7/10

**Stärken:**

- Alle Anforderungen sind abgedeckt: Marktvergleich mit 12 Programmen, 13 Nutzerklagen mit je einer Antwort, fester Ablauf in 5 Schritten, Leitbild Bambu Studio, Import, Installer.
- Kapitel 8 (Gestaltung ohne KI-Look) ist konkret und prüfbar.
- Nachgerechnet und richtig: 640 Schritte pro Grad, 0,012 mm pro Schritt, 15,7 mm für 2° am Flansch, 7,5 mm Nachlauf, 33 °/s ≈ 260 mm/s, die G93-Rechnung. Die Bewegungskette stimmt mit `kinematik.py` überein.

**Mängel und Umsetzung:**

| # | Mangel | Umgesetzt |
|---|---|---|
| 1 | Kein Stopp-Verfahren für den G93-Strom; `0x85` wirkt nur auf `$J=` | Neues Kap. 7.5: Jog über `$J=` mit `0x85`; Programm und kartesischer Jog mit `!` → `Hold:0` → `~` oder `0x18` → Puffer leeren |
| 2 | Endschalter überschätzt (einseitig, weiche Grenzen erst nach der Referenz), Bremse nicht gekauft | Tabelle 7.1 korrigiert; ohne Referenz nur Gelenk-Jog; Grenzen in 7.4 neu formuliert |
| 3 | TCP und Flansch nicht getrennt, `rpy`-Konvention und Welt-Nullpunkt fehlen | Neues Kap. 10.2a Koordinatensysteme mit Bild und Zahlenbeispiel; Kap. 10.2b Lösungszweige mit Bild |
| 4 | Singularität «gestreckter Ellbogen» fehlt; Nullstellung singulär; Toleranz des Vergleichstests | Drei Arten von Singularität; kartesischer Jog erst ab \|J5\| ≥ 5°; Vergleich über FK(IK(x)) mit Toleranzen in mm |
| 5 | Gegriffenes Teil fehlt in der Simulation; Kollision von Hand und Werkzeug | Greifer hängt das Objekt an bzw. legt es ab; neue Kollisionsprüfungen; Kollisionsmodell aus Fusion-Export (Skript geplant) |
| 6 | Widersprüche: Uno/Pico, Quelle für PF3, 640 Schritte, Meldungsbeispiel | `ToolDriver` neutral und als offene Frage 7; Quelle `verdrahtung.md`; 16 Mikroschritte als Annahme gekennzeichnet; Beispiel mit 133° |
| 7 | Blockrate passt nicht zusammen, `F` je Zeile, doppelte Planung | Mindestdauer 20 ms je Block, Beispiel F3000, Firmware-Beschleunigung 1,5-mal höher als in der App |
| 8 | Simulation kann veralten; Start ab Schritt; Override; Sicherung von `$$` | Freigabe erlischt bei jeder Änderung; Start ab Schritt X mit simulierter Anfahrt; Override über `0x90…`; `$$` wird gesichert |
| 9 | Offline-Betrieb und STEP-Import | occt-import-js wird mitgeliefert, Grössenziel 30 MB |
| 10 | Prototyp zu breit | Neues Kap. 16.0 mit dem Umfang von v0.1, Zeitschätzung je Meilenstein, eigenes Befehlsmuster statt Immer, Rückfrage zur Einheit beim Import |
| 11 | Zu wenig Bilder | Kap. 5.6 mit Skizzen von 4 Bildschirmen, dazu Bilder für Koordinatensysteme und Lösungszweige |
| 12 | Preise ungeprüft | als «ungeprüft, Stand Suche 12/2026» gekennzeichnet |

## Runde 2 (06.12.2026): 8/10 – fertig, keine weitere Runde

**Begründung:** Alle 12 Mängel aus Runde 1 sind im Dokument nachweislich umgesetzt, die Zahlen stimmen mit `parameter.py`/`kinematik.py`, die grblHAL-Echtzeitbefehle sind richtig. v0.1 ist klar genug für M0. Kein Restmangel verhindert die 8.

**Restmängel und Umsetzung (Version 1.1):**

| # | Mangel | Umgesetzt |
|---|---|---|
| 1 | Kollisionsprüfung macht Pick&Place unmöglich (Greifen, Ablegen, Nachbarglieder, Säule am Tisch) | Kap. 10.4: Tabelle «Erlaubte Berührungen» wie MoveIt |
| 2 | Arm fällt bei Not-Aus (ohne Bremse); `$1=255` fehlt | Kap. 7.6 korrigiert («sackt ab, bis Bremse eingebaut»); 12.3 Pflichtwerte `$1=255`, `$20`, `$22`, `$10` |
| 3 | 200 ms Vorrat zu klein; nur Zeichen gezählt | Kap. 10.3 Punkt 6: Vorrat ≥ 2 × v/a mit Zahlenbeispiel, Zeichen und Zeit getrennt (`Bf:`), `$11` |
| 4 | Nullpunkt per «Versatz» unklar | Versatz nur in der App (`maschine.json`), Firmware in MPos, G54/G92 = 0 (7.1, 12.3) |
| 5 | Kartesischer Jog unnötig über G93 | Kap. 7.5: mehrachsige `$J=`-Stücke, F = \|Δq\|/Δt mit Beispiel; `0x85` stoppt jeden Jog |
| 6 | Singularität nur beim Start geprüft | Kap. 10.2a: Prüfung jedes Jog-Stücks, Tempo senken und anhalten |
| 7 | Nachlauf zu günstig gerechnet | Kap. 7.3: Jog-Stücke 50 ms, Jog ≤ 100 mm/s, schlimmster Fall 20 mm |
| 8 | JSON: `p_b` fehlt, Objekt-Ursprung, Tischlage, Werkzeug-Ebene | Kap. 11.2: `p_b` und Ablage ergänzt, Ursprung = Mitte Grundfläche, Tisch mit `lage`, Werkzeuge als Profil auf Projektebene |
| 9 | Esc doppelt belegt | Kap. 7.1: Esc hält immer an, solange der Arm fährt |
| 10 | Umfang widersprüchlich (Englisch, Assistent) | Englisch direkt nach v0.1, Sprachdateien ab v0.1; Assistent (simuliert) in 16.0 |
| 11 | «Kraft» beim Hobby-Servo | Schliessweg/Endstellung statt Kraft (6.4, 12.4) |
| 12 | «Einheiten» stand unter 10.2b | nach 10.2 verschoben |

Hinweis Gutachter: v0.1 ca. 15–17 Sitzungen; M1 braucht vorher den Entscheid zum J2-Bereich (offene Frage 1). Nach M2 einen echten Screenshot ins Dokument.
