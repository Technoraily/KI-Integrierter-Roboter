# J1 testen mit Arduino Uno, CNC-Shield und GRBL (Stand 13.12.2026)

**Neu (22.12.2026): Achstest in der App «Roboter-Studio», Schritt «Einrichten».** `app/fenster-starten.cmd` starten, Anschluss wählen, «Verbinden». Gleiche Werte und gleicher Startblock `$N0` wie die Testseite `j1_einfach.html`; beide lassen sich abwechselnd benutzen, aber nie gleichzeitig. Unterschiede:

- Grenzen, Referenzfahrt und Überwachung laufen im Rust-Kern (`app/src-tauri/src/arm/kern.rs`), nicht im Fenster. Fahrten gehen in kurzen Stücken hinaus: Nach einem Absturz oder abgezogenem Kabel läuft bei 6 °/s höchstens ca. 2,8° nach (ca. 15 mm in 300 mm Abstand zur Achse).
- «Halten» stoppt nach 150 ms ohne Lebenszeichen. Fensterwechsel und Schrittwechsel halten J1 an.
- Es werden nur abweichende GRBL-Einstellungen geschrieben.
- Referenz grob 6 °/s, fein 0,5 °/s. Danach **±168°** mit höchstens 12 °/s: 5° vor dem Anschlag (Wunsch des Nutzers), das sind am Mitnehmer (r 50) ca. 4 mm. Auf den letzten 15° wird J1 stetig langsamer.
- **Anschlagschutz (22.12.2026):** Ursache der Anschlagfahrten: Ohne Referenz galten ±10° ab der jeweiligen Stelle, auch direkt neben dem Anschlag, und jedes Verbinden oder Quittieren begann von vorn. Jetzt fährt J1 ohne Referenz nur **zur Mitte hin** und höchstens bis der Endschalter wechselt (die Seite steht in `$N0`). Nach der Referenz vergleicht die App laufend Schalter und Winkel; weicht der Winkel beim Überfahren der Flanke um 3° bis 10° ab (verlorene Schritte), **korrigiert sie die Stellung und fährt weiter**. Erst bei über 10° Widerspruch hält J1 an und verlangt eine neue Referenz. Die Schrittprüfung korrigiert nicht, damit verlorene Schritte sichtbar bleiben. Grenzen des Schutzes: allererste Referenzfahrt (`$N0` leer), defekter Endschalter bei der Referenzfahrt, verlorene Schritte ohne Seitenwechsel.
- **Schrittprüfung:** fährt hin und her und misst die Flanke neu. Ab 0,2° Abweichung gelten Schritte als verloren (vier Vollschritte wären 0,36°, ca. 1,9 mm in 300 mm Abstand).
- **Not-Halt** (Knopf, Esc, Leertaste) ist ein Soft-Reset; danach quittieren und neu referenzieren. Er ersetzt den Pilz nicht.
- **Anschlagschutz an/aus (Wunsch des Nutzers, 22.12.2026):** Schalter im Panel, die Wahl bleibt gespeichert. Aus heisst: keine Weggrenze, kein Halt bei Widerspruch zum Endschalter, nur der mechanische Anschlag begrenzt. Die Selbstkorrektur am Endschalter und die Grenze der Schrittprüfung bleiben.
- **Anschläge gemessen (Nutzer, 22.12.2026):** ca. +178° und −168°, zusammen 346° wie im CAD (346,2°). Damit ist der Massstab 88,889 bestätigt. Die Mitte lag 5° daneben, darum Flanke jetzt **3,5°** statt gerechneter 8,5°; die Anschläge liegen neu bei ±173°.
- Protokoll jeder Sitzung: `%LOCALAPPDATA%\io.github.technoraily.roboterstudio\logs\arm_*.log`.
- Am Gerät (22.12.2026): Verbinden und Referenzfahrt zweimal gelungen. Ohne Referenz lehnt J1 die Fahrt zum Anschlag ab.
- **Falscher Massstab gefunden (22.12.2026):** Mit 177,78 Schritten/° schlug J1 bei angezeigten ca. +91° und −90° an (zusammen ca. 181° statt 346°), drehte also rund doppelt so weit wie angezeigt. Erklärung: Der TMC2209 läuft auf 1/8, das ist sein Wert, wenn MS1 und MS2 keinen Kontakt haben. Darum jetzt 88,889. Falls der Treiber doch auf 1/16 steht, fährt J1 nur halb so weit (sichere Seite). **Am Gerät bestanden (22.12.2026):** Stopp bei ±168° auf beiden Seiten, Drehrichtung (Plus = gegen den Uhrzeigersinn), Schrittprüfung ±90° × 3 mit 12 °/s ohne Last: Abweichung −0,045° (0,24 mm in 300 mm Abstand). Alle früheren J1-Tempi waren in Wirklichkeit doppelt so hoch.

Testseite: `software/j1_steuerung.html` (Doppelklick, öffnet im Browser; **Edge oder Chrome**, Firefox kann kein Web Serial). Kein Server nötig. Die Seite spricht direkt über USB mit GRBL 1.1. Vor dem Start andere Programme am COM-Port schliessen (Arduino-IDE, `j2_test.py`).

Die Werte sind gerechnet und in der **Simulation** der Seite geprüft (Knopf «Simulation»), **nicht** am echten Arm.

## Rechnung

| Grösse | Wert |
|---|---|
| Untersetzung J1 | 20:1 (GT2 20:80 = 4, 3M 16:80 = 5) |
| Mikroschritt | **1/8** (22.12.2026 aus der Anschlagfahrt geschlossen, vorher 1/16 angenommen; siehe unten) |
| Schritte pro Grad Abtrieb ($100) | 200 × 8 × 20 / 360 = **88,889** (bei 1/16 wären es 177,78) |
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

## Achse Z statt X (Stand 13.12.2026)

Treiber und Motor stecken im Steckplatz **Z**, der Endschalter an **Z−**. Beide Seiten (`j1_einfach.html`, `j1_steuerung.html`) fahren deshalb die Achse **Z** (Standard, die grosse Seite wählt die Achse über den Pin X/Y/Z):

- Einstellungen: `$102=88.889`, `$112=1200`, `$122=20`, `$132=340` (statt `$100` usw.), `$3` Richtungsmaske **4**, `$5` Öffner-Maske **4**.
- Fahrbefehl: `$J=G90G21Z…`; Position aus der dritten Zahl von `MPos`; Endschalter als `Pn:Z`.
- **Achtung Z-Endschalter:** Bei GRBL 1.1 auf dem Uno liegt der Z-Limit-Eingang am Pin **D12**. Bei vielen CNC-Shields (V3) führt der Anschluss «Z−» aber an **D11**. Ob das bei diesem Shield so ist, ist **nicht geprüft**. Reagiert die Lampe nicht, das Signal-Kabel auf den Stift **SpnEn** in der oberen Stiftreihe stecken (das ist D12). Test: Signal und GND mit einem Draht verbinden, die Lampe muss wechseln.
- Starten der Seite: `software/j1-test-starten.cmd` (lokaler Mini-Server, kein `file://`).

## Referenzfahrt (Seite `j1_einfach.html`, Stand 13.12.2026)

- Referenz = **Flanke des Halbmonds** (Mitte des Bereichs, siehe `basis-j1.md`). Die Seite fährt sie **immer von der freien Seite** an: grob 3°/s, zurück, dann genau mit 0,3°/s. Gesetzt wird 0 an der Position der Statuszeile, die zuerst «ausgelöst» meldet (Genauigkeit etwa 0,05°).
- Suchweg höchstens ±40° ab Start (Kabelbündel). Nabe vorher von Hand in die Mitte stellen. Das ist **nicht** das GRBL-`$H` (dessen Suchweg ist 1,5 × `$132` und würde das Kabel verdrehen).
- Der Draht des Endschalters ist wählbar: **X−** (D9, getestet) oder **SpnEn** (D12 = Z-Eingang von GRBL 1.1). «Z−» am Shield hängt vermutlich an D11 und liefert kein Signal.
- **Ganzer Bereich (Stand 13.12.2026):** Nach der Referenzfahrt rechnet die Seite von der Flanke auf die Mitte um (Flanke 8,5° neben der Mitte, **nur gerechnet**, `basis-j1.md`), fährt in die Mitte (= 0) und erlaubt **±160°** mit 6°/s. Der feste Anschlag greift ab 171° (±173,1°), Abstand also mind. 11°. «Hier ist 0» oder ein Neustart setzt zurück auf ±10°. Wenn die Flanke gemessen ist, kann `FLANKE_GRAD` und `GRENZE_REF` in `j1_einfach.html` angepasst werden.
- **Start am Anschlag (Stand 13.12.2026):** Die erste Referenzfahrt merkt sich **im Arduino** (GRBL-Startblock `$N0`, harmloser Wartebefehl `G4P0.0xx`, dessen Zahl Halbmond-Richtung, Drehrichtung und Schalter-Stift kodiert), nicht im Browser. Das gilt für jeden Browser und jede Adresse. Danach fährt sie gezielt vom Anschlag weg (Suchweg 170° bzw. 185°) statt beide Richtungen zu probieren. **Die allererste Referenzfahrt** (noch nichts gespeichert) darf nicht am Anschlag starten: Nabe vorher in die Mitte (±40°). «Richtung umkehren» dreht den gespeicherten Wert mit um. Nur in der Simulation getestet (Speichern, Neu-Verbinden, gezieltes Fahren).
- Referenzfahrt am echten Gerät: Der Nutzer meldet «perfekt geklappt» (Stand vor Beschleunigung und Bereichsöffnung); die schnellere Fahrt (8°/s grob, 0,5°/s fein) und der ganze Bereich sind nur in der Simulation getestet.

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

## Programme (App, Schritt «Ausführen»)

J1 fährt den J1-Anteil des Programms, J2 bis J6 bewegen sich nur im 3D-Bild.

- **Zeitplan:** aus der Simulation, für alle Achsen gleich gedehnt, bis J1 höchstens 12 °/s und 15 °/s² braucht (`app/src/core/programm/zeitplan.ts`). Zusätzlich 25, 50 oder 100 % Tempo.
- **Voraussetzungen:** Referenz, Simulation ohne Fehler, J1 innerhalb ±168° (auch bei ausgeschaltetem Anschlagschutz), Rückfrage vor dem Start.
- **Pause:** Knopf, Schrittwechsel, Fensterwechsel oder Ausfall der Oberfläche. «Weiter» fährt an derselben Stelle der Bahn weiter.
- **Abbruch mit Meldung:** Abstand zum Zeitplan über 6° (31 mm in 300 mm Abstand) oder Endschalter passt mehr als 3° (16 mm) nicht zum Winkel. Im zweiten Fall ist eine neue Referenzfahrt nötig.
- **Danach:** auf Wunsch wird die Flanke nachgemessen. Unter 0,2° (1 mm) gilt als «keine Schritte verloren».
- **Geprüft** am nachgebildeten Arduino: Abstand zum Zeitplan höchstens 0,95°. Am Gerät bestanden 22.12.2026 (Testprogramm ganzer Arm, 100 % Tempo, 126 s, J1 ±140°, ohne Säule): Abstand zum Zeitplan höchstens 0,83° (4,3 mm in 300 mm Abstand), Endschalter danach −0,011° (0,06 mm). Pause, Weiter, Schrittwechsel, Abbrechen und Not-Halt während eines Programms am Gerät geprüft (22.12.2026, 4 Pausen; nach dem Not-Halt verlangt die App eine neue Referenzfahrt).
