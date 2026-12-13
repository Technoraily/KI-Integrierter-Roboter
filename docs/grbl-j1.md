# J1 testen mit Arduino Uno, CNC-Shield und GRBL (Stand 13.12.2026)

Testseite: `software/j1_steuerung.html` (Doppelklick, öffnet im Browser; **Edge oder Chrome**, Firefox kann kein Web Serial). Kein Server nötig. Die Seite spricht direkt über USB mit GRBL 1.1. Vor dem Start andere Programme am COM-Port schliessen (Arduino-IDE, `j2_test.py`).

Die Werte sind gerechnet und in der **Simulation** der Seite geprüft (Knopf «Simulation»), **nicht** am echten Arm.

## Rechnung

| Grösse | Wert |
|---|---|
| Untersetzung J1 | 20:1 (GT2 20:80 = 4, 3M 16:80 = 5) |
| Mikroschritt | 1/16 (alle drei Jumper, TMC2209 wie beim J2-Test) |
| Schritte pro Grad Abtrieb ($100) | 200 × 16 × 20 / 360 = **177,78** |
| Strom | 1,0 A, Vref = 1,0 × 1,41 = **1,41 V** (Faktor aus `docs/grbl-j2.md`; Messwiderstand 0,11 Ω nachprüfen) |
| Tempo | $110 = 1200 °/min (20 °/s), $120 = 20 °/s² |
| Bereich der Seite | ± 170° als Obergrenze |

## Was die Seite kann

- Verbinden oder Simulation, Stellung in Grad (0 = Mitte beim Verbinden), Bereichsbalken.
- **Bereich** als Software-Schutz (Standard ± 10°); jede Fahrt wird auf den Bereich begrenzt. Nur Bewegung über Knöpfe, nie `G0`; im Befehlsfeld sind nur `$`-Einstellungen erlaubt.
- Schritte ±0,1 / 1 / 5 / 10°, «halten = fahren» (Loslassen bremst sofort), «Zur Mitte», «Hier = 0».
- **Endschalter-Lampe** (Pn: aus der GRBL-Statuszeile), Pin X/Y/Z und Öffner/Schliesser einstellbar.
- **Schalter suchen** (langsam, hält beim Auslösen an, trägt den Auslösewinkel ein), **freigeben** (trägt den Freigabewinkel ein, gibt die Schalter-Hysterese).
- **Anschläge messen** («Hier = linker/rechter Anschlag»), Gesamtweg, «Bereich auf Messwerte setzen» mit 2° Sicherheitsabstand (wie die App), Messwerte kopieren.
- **J1-Voreinstellung schreiben** ($100, $110, $120, $130, $1=255, $10=1, $20/$21/$22=0, $3 Drehrichtung, $5 Öffner), Einstellungen lesen.
- **NOT-AUS (Software):** Feed-Hold plus Soft-Reset, Leertaste oder Esc. Das ist kein echter Not-Aus (Treiber kann bestromt bleiben). Echter Not-Aus bleibt das Trennen der 24 V. Danach ist die Stellung unbekannt: Nabe von Hand in die Mitte, «Hier = 0».

## Endschalter KW11 anschliessen (gemessen am Gerät, 13.12.2026)

Bild: `docs/schema/endschalter-j1-verdrahtung.png`. Fahnen **von oben gesehen, von links nach rechts: 1, 3, 2** (Aufdruck des Nutzers).

| Fahne | Funktion | Messung (Widerstand, kein Durchgangston am Multimeter) |
|---|---|---|
| 1 | **COM** → GND am Shield | in beiden Messungen dabei |
| 2 | **NC** → Signal (X-Limit, D9) | mit 1 verbunden, wenn die Rolle **nicht** gedrückt ist |
| 3 | NO, bleibt frei | mit 1 verbunden, wenn die Rolle gedrückt ist |

Mit der Rolle im Ruhezustand ist der Schalter geschlossen (Fahne 1–2). In GRBL `$5 = 1` (Öffner, Haken «Öffner» auf der Seite). Kabelbruch gilt als ausgelöst. Shield-Seite zum Testen: 2-polige Dupont-Buchse auf GND und Signal; Pinbelegung der X-Reihe am Shield prüfen (Signal gegen Pin D9 klingeln), nicht aus dem Gedächtnis annehmen.

## Ablauf der ersten Prüfung

1. **Ohne Strom:** Nabe mit allen Riemen von Hand drehen. Sie darf nirgends schleifen, am festen Anschlag schlägt der Mitnehmer an. Nabe in die Mitte stellen.
2. Vref auf 1,41 V (nur USB reicht zum Einstellen), Netzteil messen, dann 24 V an das Shield. **Not-Aus Block 2 vorher messen** (offen im HANDOFF).
3. Seite öffnen, verbinden. «J1-Voreinstellung schreiben», dann «Einstellungen lesen» und vergleichen.
4. Bereich ± 5°, Tempo 1 °/s, «Bewegung freigeben», **+0,1°** fahren: Drehrichtung prüfen. Falsch herum: Haken «Drehrichtung umkehren» ($3).
5. Endschalter von Hand auslösen: Lampe muss rot werden. Stecker abziehen: Lampe muss rot werden (Öffner, Kabelbruch gilt als ausgelöst).
6. Bereich schrittweise erweitern (± 30°, ± 90°). **«Schalter suchen»** mit 1 °/s, Auslöse- und Freigabewinkel notieren.
7. **Anschläge:** nur mit 0,1°-Schritten bei 1 °/s annähern, merken, sofort zurück. Danach «Bereich auf Messwerte setzen».

## Grenzen der Seite (ehrlich)

- Der Bereich ist nur in der Seite; die Firmware selbst begrenzt nichts ($20 = 0). Bei Verbindungsabbruch bremst die Seite nicht (GRBL fährt das laufende Fahrziel zu Ende; Fahrten sind kurz und langsam gewählt).
- Die Stellung geht bei jedem Neustart oder Not-Aus verloren, der Arduino hat keinen Geber.
- Mit einem einzigen Schalter je Achse schützt der Schalter nur eine Richtung (siehe `docs/app/planung.md`, Ebene 2).
