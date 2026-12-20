# Vollständige Stückliste: Master-Pult (Bedienpult)

Stand 12.12.2026. **Entwurf, noch nicht im CAD** (kein Skript, keine STL, kein Gutachten). Stückzahlen der Schrauben sind deshalb Vorschläge und werden nach dem CAD-Skript nachgezählt. Alle Preise sind Schätzungen, ungeprüft; Varianten und Preise werden **am 16.12. neu geprüft**, nichts aus den Black-Friday-Preisen übernehmen.

**Status:** *da* = vorhanden · *offen* = kaufen · *klären* = nachsehen oder am Teil messen.

**Gestaltung (Stand 20.12.2026):** Entwurfsbilder in `docs/bilder/pult_entwurf/` (3D-Ansicht, noch keine Konstruktion), 250 × 160 mm, 15° Neigung. Vier Programm-Taster: **Referenz** (weiss), **Speichern** (weiss), **Pause** (gelb), **Start** (grün); blau = Quittieren. Offen: Einbautiefe unter dem Not-Aus (≥ 49 mm) und Druckbett-Reserve bei der Konstruktion prüfen.

## Vorgaben (Nutzer, 12.12.2026)

- Das Pult steht **frei auf dem Tisch**, zuerst nur **per Kabel**. Später soll der Arm **auch per WLAN** über das Pult bedienbar sein.
- Bestand: nur der Not-Aus (Sweideer LA155A). Alles andere ist zu kaufen.
- Die Liste vom 27.11. gilt, wird aber verbessert (siehe nächster Abschnitt).

## Was gegenüber der Liste vom 27.11. besser ist

| Änderung | Grund |
|---|---|
| **ESP32 statt Pico (Entscheid 12.12.)** | Der vorhandene ESP32-WROOM-32 (NodeMCU-32S, micro-USB) hat WLAN schon eingebaut und kostet nichts. Kabel jetzt über USB, WLAN später nur in der Software. Der Pico entfällt. |
| **1 ULN2003-Platine statt 2** | 5 Leuchttaster + Leuchtring Schlüsselschalter = 6 Lampen, eine Platine hat 7 Kanäle. Spart ca. 2 CHF. |
| **OLED 0,96" (I²C) neu** (ca. 3 CHF) | Zeigt Achse, Tempo, Verbindung (USB/WLAN) und Zustand (Not-Aus offen, Referenz fehlt). Ohne Anzeige weiss man beim WLAN nicht, ob das Pult verbunden ist. |
| **Not-Aus bleibt immer am Kabel**, auch im WLAN-Betrieb | Funk darf nie die Notabschaltung sein (Funkabriss, Verzögerung). Das Kabel zum Gehäuse bleibt, das WLAN trägt nur die Bedienung. |
| **Ausfallsicher:** Verbindungsabriss = Arm stoppt | Das Pult sendet jede halbe Sekunde ein Lebenszeichen. Bleibt es aus, hält die App den Arm an (Software, später). |
| **Steckverbinder GX16 4-polig** zum Gehäuse | Pult lässt sich vom Arm trennen. Wird der Stecker gezogen, öffnet der Not-Aus-Kreis (NC) und der Arm ist stromlos: von selbst sicher. |
| **Gewicht und Füsse** | Frei stehend: Gummifüsse und Bodenplatte mit Schraubenköpfen als Gewicht, damit das Pult beim Drücken nicht wandert. |

## Aufbau in Kürze

- **ESP32 (NodeMCU-32S)** liest Schalter, Drehschalter, Poti und Taster, steuert die Lampen über den ULN2003 und die Anzeige über I²C. Er spricht über USB (später WLAN) mit der App Roboter-Studio auf dem PC.
- **Not-Aus (2NC)** läuft *nicht* über den ESP32. Kanal 1 liegt in der Spule des Motorstrom-Relais im Elektronikgehäuse, Kanal 2 am E-Stop-Eingang des Steuerboards (`docs/verdrahtung.md`). Schaltplan mit Selbsthaltung: `docs/schema/notaus-selbsthaltung.png` (Entwurf 12.12., Gutachten offen). Das Kabel braucht dafür **5 Adern** und der GX16 **5 Pins** (im Warenkorb am 12.12. geändert).
- **Wiederanlauf** nach einem Not-Aus nur von Hand: Pilztaster entriegeln, dann blauer Taster «Quittieren» (schaltet nur das Relais; der ESP32 erfährt «Relais EIN» über einen Optokoppler, nicht vom Knopf). Das Relais darf nie von selbst wieder einschalten (Selbsthaltung, Schaltplan: `docs/schema/notaus-selbsthaltung.png`, Gutachten R2 7/10).
- **Nicht-Ziel:** Das Pult ist kein zertifiziertes Sicherheitsgerät. Es ist für einen beaufsichtigten Hobbyarm gedacht.

## 1 Druckteile (alle noch zu konstruieren)

Druckeinstellungen für alle: BambuLab A1, 0,4-mm-Düse, Basis «0.20mm Standard @BBL A1», PLA, 0,20 mm, 3 Wände, 4 obere / 4 untere Schichten, Gyroid 15 %, **keine Stützen**, kein Brim, Nachbearbeitung: Grate entfernen, Löcher mit Schaber nachziehen. Das Gehäuse ist 1 Körper je Teil, Masse nach den echten Tastern.

| Pos. | Teil | Menge | Lage auf dem Bett | Hinweis |
|---|---|---|---|---|
| 1.1 | Frontplatte (Neigung ca. 20°) | 1 | Aussenseite unten, flach | Löcher für alle Bedienteile, Not-Aus Ø 22,2 mm; Innentiefe mindestens 49 mm hinter der Platte (Kontaktblöcke) |
| 1.2 | Gehäuseunterteil | 1 | Boden unten | Wände, Einschmelzgewinde-Taschen M3, Kabeldurchführung hinten |
| 1.3 | Bodenplatte (Gewicht, Füsse) | 1 | flach | Mutter- und Schraubenkopf-Taschen |
| 1.4 | ESP32-Halter (NodeMCU-32S 25,5 × 51 mm, Lochmass am Board messen) | 1 | flach | Platz für USB-Buchse, OLED-Fenster in 1.1 |

## 2 Kaufteile

| Pos. | Teil | Menge | Suchbegriff | ca. CHF | Status |
|---|---|---|---|---|---|
| 2.1 | **Not-Aus Sweideer LA155A**, Pilz Ø 22 mm, 2 Kontaktblöcke je 1 Öffner (NC) | 1 | – | – | **da, ausgemessen 09.12.2026**: Gewinde Ø 21,4, Montagebohrung Ø 22,2 mm (`cad/skripte/notaus.py`), Gewinde 11,4 mm lang, Haltering Ø 28,8, Pilz Ø 38,6 (Nachbarn mit Abstand setzen), Strecke Gewindeanfang bis Unterkante Kontaktblöcke 49 mm; beide Kontakte am 09.12. mit Multimeter gemessen (0,2–0,4 Ω zu, offen bei gedrückt) |
| 2.2 | **ESP32-WROOM-32 NodeMCU-32S** (Bestand, bisher J1-Test mit FluidNC; für das Pult frei machen oder ein zweites kaufen) | 1 | – | 0 | da |
| 2.3 | Schlüsselschalter 16 mm, rastend, 2 Stellungen, 1NO1NC, Leuchtring 3–6 V weiss | 1 | `16mm key switch latching 2 position LED` | 8 | offen; Schlüsselgrösse und Lochmass prüfen |
| 2.4 | Leuchttaster 16 mm, 6 V: weiss | 2 | `16mm LED push button momentary 6V white` | 6 | offen |
| 2.5 | Leuchttaster 16 mm, 6 V: gelb, blau, grün | je 1 | wie oben | 9 | offen; Blau schaltet nur das Relais (ein Schliesser genügt) |
| 2.6 | Drehschalter 1P12T (RS26) mit Knopf | 1 | `RS26 1P12T rotary switch` | 3 | offen; Stoppring auf 7 Stellungen einstellen |
| 2.7 | Kippschalter MTS-123, 3-stellig, (on)-off-(on) federnd | 1 | `MTS-123 toggle switch momentary` | 2 | offen; Lochmass 6 mm prüfen |
| 2.8 | Poti 10 kΩ, linear, mit Knopf | 1 | `10k linear potentiometer shaft 6mm` | 2 | offen |
| 2.9 | ULN2003-Platine (7 Kanäle) | 1 | `ULN2003 driver board` | 2 | offen |
| 2.10 | OLED 0,96", I²C, SSD1306 | 1 | `0.96 OLED I2C SSD1306` | 3 | offen |
| 2.11 | Steckverbinder GX16, 4-polig (Stecker + Buchse, mit Kabelklemme) | 1 Satz | `GX16 4 pin aviation connector` | 5 | offen |
| 2.12 | Kabel 4-adrig 0,5 mm², ca. 1,5 m (Pult → Gehäuse) | 1 | `4 core 0.5mm cable` | 3 | offen |
| 2.13 | USB-Kabel micro-B auf USB-A, 1,5 m, mit Daten | 1 | – | 4 | **klären** |
| 2.14 | Gummifüsse selbstklebend Ø 12 | 4 | `rubber feet self adhesive` | 2 | klären |
| 2.16 | Optokoppler-Modul 24 V → 3,3 V (1 Kanal), meldet «Relais EIN» an den ESP32 (3,3 V) | 1 | `optocoupler isolation module 24V 3.3V` | 2 | offen; Eingangsspannung 24 V und Ausgang 3,3 V prüfen |
| 2.15 | Relais im Gehäuse: Kfz-Relais 24 V Spule, 30–40 A, ohne Sockel: Flachsteckhülsen 6,3 mm vollisoliert direkt auf die Pins, Relais mit seiner Lasche an einen gedruckten Halter im Gehäuse schrauben (Entscheid 16.12.), Freilaufdiode 1N4007 | 1 | `24V automotive relay 40A socket` | 6 | offen; **gehört zum Elektronikgehäuse, nicht zum Pult** |

## 3 Schrauben, Muttern, Gewindeeinsätze (Vorschläge, nach CAD nachzählen)

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.0 | **Schrauben (3.2–3.6) nennt der Nutzer, wenn das Pult konstruiert wird (16.12.); Pult wird auf seine Schrauben ausgelegt. Nichts dafür kaufen.** | – | – | – |
| 3.1 | M3 Einschmelzgewinde (Ø 4,0 mm Bohrung, 5 mm lang) | 6 | Gehäuseunterteil für Frontplatte | im Warenkorb 16.12. (50 Stück) |
| 3.2 | M3 × 8 (Vorschlag; Nutzer hat z. B. Linsenkopf) | 6 | Frontplatte an Unterteil (Platte 3 mm + Einsatz 5 mm) | **vor dem Konstruieren mit Nutzer festlegen** |
| 3.3 | M3 Einschmelzgewinde | 4 | Bodenplatte | im Warenkorb (gleiche Packung) |
| 3.4 | M3 × 10 (Vorschlag; Zylinderkopf in Senkung wäre möglich) | 4 | Bodenplatte an Unterteil | **vor dem Konstruieren mit Nutzer festlegen** |
| 3.5 | M2,5 × 6 oder M2 × 6 Schrauben + Muttern | 4 | ESP32-Halter, nach Lochmass der Platine | **vor dem Konstruieren mit Nutzer festlegen** |
| 3.6 | wahrscheinlich M2 (nicht M3: OLED-Löcher meist ca. Ø 2, ungeprüft, nach Lieferung messen) | 2–4 | OLED an Frontplatte | **vor dem Konstruieren mit Nutzer festlegen** |

## 4 Elektrik, Verdrahtung

| Pos. | Teil | Menge | Status |
|---|---|---|---|
| 4.1 | Litze 0,25 mm² (Signale), ca. 3 m, bunt | 1 | klären |
| 4.2 | Dupont-Kabel Buchse-Buchse und Stecker-Buchse | 1 Satz | klären |
| 4.3 | Schrumpfschlauch, Lötzinn, Lötkolben | 1 | **da** (Lötkolben vorhanden, Einschmelztest 20.10.) |
| 4.4 | Aderendhülsen 0,5 mm², Schraubklemmen am Relais | 1 Satz | klären |
| 4.5 | Widerstände 1 kΩ, falls ein Leuchttaster 6 V keine eigene Vorwiderstand hat | 6 | klären |

## 5 Pins ESP32 (NodeMCU-32S), Entwurf, noch nicht am Gerät getestet

Mit der Widerstandsleiter für den Achswahl-Drehschalter braucht das Pult nur **18 GPIO** statt 24. Es bleiben 4 Reserve (39, 15, 2, 5).

| Funktion | GPIO | Beschaltung |
|---|---|---|
| Achswahl (Drehschalter RS26, 7 von 12 Stellungen) | 34 (ADC1, nur Eingang) | Widerstandsleiter, s. u. |
| Poti Tempo | 35 (ADC1, nur Eingang) | Schleifer an 35, Enden an 3,3 V und GND |
| Optokoppler «Relais EIN» | 36 (nur Eingang) | externer Pull-up 10 kΩ nach 3,3 V; Modulausgang zieht nach GND (Pegel am Modul prüfen) |
| Wipptaster − | 32 | Kontakt nach GND, interner Pull-up |
| Wipptaster + | 33 | Kontakt nach GND, interner Pull-up |
| Schlüsselschalter | 25 | Schliesser nach GND, interner Pull-up |
| Taster weiss 1 / weiss 2 | 26 / 27 | Schliesser nach GND, interner Pull-up |
| Taster gelb / grün | 14 / 13 | Schliesser nach GND, interner Pull-up |
| Lampen weiss 1, weiss 2, gelb, grün, Schlüssel, Reserve | 16, 17, 18, 19, 23, 4 | je an einen ULN2003-Eingang; Lampenminus am Ausgang, Plus 5 V |
| OLED SDA / SCL | 21 / 22 | I²C, 3,3 V |

Der blaue Quittier-Taster hat keinen GPIO: er schaltet nur das Relais im Gehäuse. Gemieden: Strapping-Pins 0, 2, 5, 12, 15 und ADC2 (stört WLAN).

**Widerstandsleiter Achswahl:** 8 Widerstände 2,2 kΩ in Reihe von 3,3 V nach GND. Die 7 Stellungen des Drehschalters greifen die Knoten 1 bis 7 ab (Spannung ca. 0,41 V, 0,83 V … 2,89 V, Abstand 0,41 V). Der Schleifer geht an GPIO 34, Dämpfung 11 dB, 4 bis 8 Messungen mitteln. Schwellen nach dem Aufbau am Gerät einlesen (der ESP32-ADC ist nicht linear). Zwischen zwei Rastungen kann kurz «kein Kontakt» auftreten: Wert nur übernehmen, wenn er 50 ms stabil ist.

**Offen:** Lampen 6 V an 5 V mit oder ohne Vorwiderstand (Lampe messen); ob der Octopus-/USB-Strom für 4 Lampen reicht (ca. 4 × 20 mA); das Board-Lochmass für den Halter.

## 6 Messmittel und Werkzeug

| Pos. | Teil | Status |
|---|---|---|
| 6.1 | Schieblehre (Tastermasse messen) | **da** |
| 6.2 | Multimeter (Durchgang Kontaktblöcke, Not-Aus-Kreis) | klären |
| 6.3 | Lötkolben, Seitenschneider, Abisolierzange | klären |
| 6.4 | Schlüssel für Einsatz Einschmelzgewinde | da |

## 7 Testteile vor dem Gehäuse

Kritisches zuerst klein: **Lochprobe** (Platte mit je drei Löchern für Not-Aus 22/22,3/22,6 mm, Taster 16 mm 16,0/16,2/16,4 mm, Poti 6 mm, Kippschalter 6 mm, Drehschalter, Schlüsselschalter). So sitzt jedes Teil beim ersten Gehäuse. **Konstruiert 20.12.** (`cad/export/stl/Pult/Lochprobe_Pult.stl`, Einstellungen dort); Frontplatten-Entwurf `docs/bilder/pult_layout.png`, noch nicht bestätigt.

## Was noch zu bestellen ist (ca. 65 CHF, ungeprüfte Schätzung, davon 6 CHF Relais für das Gehäuse)

ESP32 (Bestand), Schlüsselschalter, 5 Leuchttaster, Drehschalter RS26, Kippschalter MTS-123, Poti, ULN2003, OLED, GX16, Kabel, USB-Kabel, Gummifüsse, Relais (Gehäuse). Dazu die Kleinteile aus Gruppe 3 und 4, wo *klären* steht. Der Not-Aus ist da.

## Offen

- Ablauf **Selbsthaltung des Relais** (kein automatisches Wiederanlaufen nach Not-Aus): Schaltplan zeichnen, im Gutachten prüfen.
- **WLAN-Protokoll** (Pult ↔ App): festlegen, wenn die App v0.4 erreicht (`docs/app/planung.md`).
- **Stromversorgung im WLAN-Betrieb:** Pult braucht dann eine USB-Netzteil- oder Powerbank-Versorgung. Das Not-Aus-Kabel bleibt.
- Reihenfolge: zuerst die Lochprobe drucken und am echten Not-Aus messen, dann das Gehäuse zeichnen.

## Warenkorb AliExpress 12.12.2026 (nichts bestellt, nur im Warenkorb)

Stand 12.12. abends: 19 Positionen, 84,05 CHF inkl. Versand 2,64 (nur Octopus mit Standardversand, alles andere Choice). Preise am 16.12. vor dem Kauf nochmals prüfen.
Neu heute: Octopus Pro F446 V1.0 (35,01), Relais JD2912 24 V (2,66), C14 AC-01C (2,53; Ausschnitt 59 × 49 mm, im Gehäuse-Skript anpassen), GX16 5-polig (2,57), OLED (1,75), Optokoppler PC817 (1,40), Kabel 5-adrig 22AWG 3 m (3,67), USB micro-B 2 m (1,66), Gummifüsse 11×9×6 mm ×8 (1,25; Befestigung kleben oder schrauben, klären).
Entfernt: beide Picos (ESP32 übernimmt), Zange (Nutzer).
Auffällig: ULN2003 steht 2× im Warenkorb (1 genügt, Reserve ok); weisse Leuchttaster 2× (richtig); Sicherung 10 A für die C14-Buchse ist nicht sicher dabei, klären.

Nachträge aus dem Gutachten (Schaltplan `docs/schema/notaus-selbsthaltung.png`, Protokoll `docs/reviews/2026-12-12-pult-notaus-selbsthaltung.md`): zusätzlich zu kaufen: Dioden 1N4007 (3 Stück), Z-Diode 3,3 V, Kondensator 10 nF, Widerstände 2,2 kΩ (1 W und 0,5 W), PTC 0,5 A (≥ 24 V), Sicherung 0,5 A für F3, TVS-Diode (Wert nach Messung). Preise ungeprüft, zusammen unter 5 CHF; beim Bestand fragen.

## Warenkorb AliExpress 16.12.2026 (Claude, nichts bestellt)

Getauscht (alles Choice, Variante auf der Produktseite geprüft): Gewindestifte DIN916 M3 × 8 100 Stück CHF 2.96 statt 250 Stück CHF 5.71; Kippschalter **MTS-123 (on)-off-(on) federnd**, 1 Stück CHF 2.29 (Artikel 1005003560952632) statt 3 Stück CHF 5.49; ULN2003 1 statt 2. Zusammen ca. CHF 8 weniger.
Geprüft, keine kleinere Packung oder kein günstigeres Choice-Angebot: Riemen 5M-410 × 25 (CHF 13.39), Welle 8 × 200, M3 × 20 Sechskant (nur 25er), Einsätze M5 8 mm (kleinere Packungen nur 9–12 mm lang), O-Ringe 9 × 5 × 2, Passscheiben 8 × 14 × 0,5, Poti (5er), RS26 (2er), Leuchttaster.
Kabel: Silikonlitze 2-adrig rot/schwarz 24 AWG 5 m, CHF 3.37 (Artikel 1005006870500650, Choice) für Endschalter und Pult; Farbsets erst beim Armbündel. Octopus Pro F446: Nutzer löscht sie selbst, verschoben bis mehr Achsen laufen. Offen: RS26 braucht einen Drehknopf (nicht im Warenkorb gesehen); Auswahl der Häkchen im Warenkorb hat sich während der Arbeit verschoben – vor dem Bestellen prüfen.

Später am 16.12. (alles Choice, Nutzer hat kein Sortiment; Häkchen setzt der Nutzer selbst):
- Dioden 1N4007, 100 Stück, CHF 1.13 (Artikel 1005007612816832)
- Z-Diode 3,3 V 0,5 W BZX55C, 50 Stück, CHF 1.09 (1005010146208787; Gutachten verlangt nur 30–40 mW)
- Kondensator 10 nF 50 V, 100 Stück, CHF 1.72 (32917207284)
- Widerstand 2,2 kΩ 1 W 1 %, 20 Stück, CHF 1.84 (1005006546596146): für alle 10 Stellen (Leiter 8×, PF3 0,5 W, R3 1 W)
- PTC RXEF050 0,5 A 72 V, 10 Stück, CHF 2.46 (32832472188)
- Drehknopf Bakelit MF-B01 23 × 15 mm, 6 mm Bohrung, 10 Stück, CHF 2.80 (1005005757444633): für RS26 und Poti. Befestigung (Madenschraube) am gelieferten Teil prüfen.
- Poti getauscht: das alte (diymore, 5 Stück mit Kappen, CHF 3.00) gelöscht; neu WH148 B10K linear, 15-mm-Achse 6 mm gerändelt, mit Mutter und Scheibe, **ohne Knopf**, 5 Stück, CHF 2.01 (1005003188234062, Choice). Knopf kommt aus der MF-B01-Packung.
- Flachsteckhülsen 6,3 mm **vollisoliert** (Nylon FDFN/MDFN, rot 1,25-250 für 0,5–1,5 mm²), 10 Sets (10 Buchsen + 10 Stecker), CHF 1.76 (1005008076611874): für das Relais (4 Pins). Aderendhülsen und Pult-Schrauben: Nutzer prüft Bestand.
- Nicht gekauft: Schrumpfschlauch und USB micro-B (Nutzer hat beides), Sicherung 0,5 A für F3 (F3 bleibt 1 A, laut Gutachten zulässig; PTC schützt Pin 5).
- Ritzel HTD-5M 18 Z 25 mm: kein Choice-Angebot; bleibt bei JN Hardware (CHF 6.35 + 4.19 Versand, günstigste Variante geprüft). Gleitbuchse SF-1 0810 bleibt (20 Stück, CHF 4.64, versandkostenfrei; Choice wäre CHF 7.73 für 10).
