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
