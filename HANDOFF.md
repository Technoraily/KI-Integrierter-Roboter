# HANDOFF – KI-Integrierter Roboterarm (Stand 14.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Oberarm J3 Gerüst: Gutachten abgeschlossen 8/10** (R1 6, R2 7, R3 8; docs/reviews/2026-12-10-oberarm-j3.md). R3 eingearbeitet: Montage Achse zuerst, dann Kassette; Flansch r 29,5, vorn flach x 25,5 (stiess an Wangenschale), Schraube 45°; Lochfase; Prüfskript gegen echte Schalen.
  - **Kern J2 = Kassette von aussen** (wie Lenkrad-Wickelfeder): Säulenplatte L Loch Ø 32,5 + 3 Einsätze aussen r 24, Kern mit Flansch (3 × M3 × 12), D-Bohrung auf gefeilter Fläche der J2-Achse (jetzt 129), Nabe L + Gewindestift entfallen, Klemmscheibe links. Grund: Litzen konnten mit Kern im Paket nicht durch den Schlitz.
  - Paket (Z72, Scheibe R, 2 × 608, Rohr, Distanzring 1,8 mit Fett) gerade von oben, bei J2 = +20°; Spiel mit Passscheiben 8 × 12 auf der Kernspitze. Einbau im Prüfskript (Abschnitt 5): frei.
  - Ausserdem: Polster r 53,5, Lippe Dose, 2 Ösen, Passlöcher Ø 3,2, Nockenbahn r 55…61, Motorkabel J3 durch Loch Ø 6 unter dem Querjoch, Montagefolge (Kern J3 vor Platte L anschrauben).
  - Alle Prüfungen frei, 11 Druckteile 1 Körper stützfrei; Säulen-STL Platte_L neu.
- **STL + Druckeinstellungen Oberarm** in cad/export/stl/Oberarm_J3/ (Drucklage, 13 Dateien, je 1 Körper; oberarm_j3_stl.py). Projektseite index.md nachgeführt.
- **Testteil Uhrfeder** gezeichnet (testteil_uhrfeder.py): Grundplatte mit Kern, Dose J2/J3 auf 608, Skala; STL + Druckeinstellungen in cad/export/stl/Testteil_Uhrfeder/. Zuerst drucken.
- **Unterarm 240 mm** umgesetzt (Software, App-Tests 97/97). Z72, Scheibe R, Platte L in PLA, nur Platte R PETG.
- Basis J1 fertig (8/10); Nabe + Anschlagring neu – Nutzer druckt neu. Not-Aus Block 2 ungetestet.
- **Master-Pult 12.12.:** Stückliste docs/stuecklisten/pult.md (ESP32 NodeMCU-32S statt Pico, Pin-Belegung 18 GPIO, Widerstandsleiter Achswahl). AliExpress-Warenkorb gefüllt (19 Pos., 84,05 CHF, GX16 + Kabel jetzt 5-adrig, nichts bezahlt; Octopus Standardversand). Idee 9 Waage im Arm: docs/offene-ideen.md.
- **Boden Säule J2 neu 13.12. (druckbar):** Dose und Uhrfeder-Kern entfallen, Kabelloch Ø 30 in der Mitte mit Fase 4 mm, Rinne ab r 14, Wände und Deckel ab r 19; Bündel Ø 10 steigt aus dem Hohlzapfen und biegt mit R 20 (Mittelpunkt z 96,5) in die Rinne (Kollision 0). Boden, Zentrierring, Deckel_Rinne_Boden neu exportiert (je 1 Körper im STL nachgezählt, Überhänge nur wie vorher bei den Leisten hinten). Kein Gutachten gemacht. Verdrillen ±170° nur auf ca. 80 mm freier Länge im Hohlzapfen (Faustregel 150 mm): Teststück zuerst. Fusion braucht ein Assembly-Dokument (Part Design geht nicht); Aufruf: basis_j1, arm_gestaltung_v4, saeule_j2 in einem execute_code.
- **J1 am Gerät 13.12.:** Motor läuft, Treiber/Motor an Z, Endschalter-Anschluss per Finder gefunden. Seite software/j1_einfach.html (Start: j1-test-starten.cmd) mit Referenzfahrt (Flanke von freier Seite, danach Mitte = 0, Bereich ±160°, Anschlag ±173° wird nie erreicht; Flanke 8,5° neben Mitte nur gerechnet, noch messen). Doku docs/grbl-j1.md. Grosse Seite j1_steuerung.html für Anschläge/Bereich. Referenzfahrt merkt Halbmond-Richtung/Drehrichtung/Schalter-Stift im Arduino ($N0), Start auch vom Anschlag; Nutzer meldet 13.12.: funktioniert perfekt am Gerät.
- **J2-Warenkorb 12.12.:** nur J2/Säule angehakt (16 Pos., ca. 59 CHF; Bremse entfernt, 688ZZ ×2 auf Wunsch wieder drin; alles inkl. Pult ca. 142 CHF; PETG schwarz 1 kg kauft Nutzer bei Amazon), Pult-Teile abgehakt (bleiben im Korb). Neu: Riemen HTD5M 25 × 410 für 10,25 (alter 11,84 abgehakt), Blechschrauben M2,2 × 6 (50 St., 1,30). Motor: vorläufig vorhandener 17HS24-2104S, Doppelwelle/Bremse später (Bremse später, B070 nur bei Stepperonline). **Schleifring entfällt**: Kabel im Hohlzapfen verdrillen, Teststück später (Stückliste Pos. 4.3).
- **Druckwerte 14.12. vereinheitlicht:** Standard 3 Wände, 4/4, 15 % Gyroid; tragend 4 Wände, 4/4, 25 %; nie 5+ Wände/40–100 % (CLAUDE.md, alle Druckeinstellungen.md und Stücklisten angepasst; Reviews unverändert).
- **Schale_Ruecken.stl defekt (14.12., in Bambu Studio sichtbar):** Netz geschlossen, aber Wände/Decke oben durch die vielen abgezogenen Freiräume (Motor/Bremse +3 mm, Riemen, Querjoch u.a.) zerfetzt: Splitter, frei endende Wandstücke, Decke fast weg (Schnitte z 40/72/74). Fuss und Wangen vermutlich ähnlich, ungeprüft.
- **Bambu-MCP (14.12.):** `bambu-printer` im User-Scope eingerichtet (nicht im Projekt, Repo öffentlich), A1 per WLAN, Status lesbar, nichts gedruckt. Befehle ohne LAN-Modus evtl. abgelehnt. Nutzer will KEINEN LAN-Only-Modus. Neustart von Claude Code nötig, damit er erscheint.
## Entscheidungen
- 12.12. Nutzer: ESP32 (vorhanden) steuert das Pult; Repliken ok, Not-Aus bleibt am Kabel.
- 09.12. Nutzer: Variante A 156 mm, 72:1, J3 −110…+135, Motor-Buckel hinten, Uhrfeder links.
- 10.12. Nutzer: Uhrfeder J2 ok (Kern fest an Säulenplatte L); Unterarm 240 mm; Z72, Scheibe R, Platte L in PLA, nur Platte R PETG.
- Claude: Kern J2 als Kassette von aussen (Stifte verworfen: Litzen nicht montierbar).
## Offen
- Offen aus R3: zweites Testteil (Platte mit Loch + Kassette) nach dem Bandtest; Klemmscheibe links evtl. Stellring.
- App 3D-Modell/Kollisionsboxen noch Unterarm 190.
- Nutzer: Testteil Uhrfeder drucken + Hub/Reibung melden. Claude: Anleitung; Schale mit Buckel.
- Bestand erfragen: KW11, Kabelbinder, M3 × 8/12 (Zylinderkopf), Passscheiben 8 × 12, Lagerfett. Nutzer glaubt M5 in 8/12/16/20 mm zu haben, noch prüfen. Gekauft Nov: M2 × 12 + Muttern, M3 × 10/16 Titan, Scheiben M3.
- Pult: Schaltplan Selbsthaltung docs/schema/notaus-selbsthaltung.png (R1 5, R2 7, R3 8/10 nur nach Entriegel-/Schlüssel-/Einschalttest; ein Kontakt, Entscheid Nutzer; Protokoll docs/reviews/2026-12-12-pult-notaus-selbsthaltung.md); Kauf am 16.12. durch Nutzer (Preise prüfen), ESP32 für Pult freimachen, Lochprobe drucken, Selbsthaltungs-Schaltplan mit Gutachten, C14-Ausschnitt 59 × 49 im Gehäuse-Skript.
- USB im Band ungeprüft. Bremse J3 nach Rücklauftest.
- **Nutzer:** Nabe + Anschlagring drucken, GT2-20-Ritzel ausmessen, Wellenlänge 17CS04A messen, Not-Aus Block 2 messen, Sperrholz kaufen.
## Nächster Schritt
Zuerst Schale_Ruecken (dann Fuss/Wangen) neu: gleichmässige Wand (min. 1,2 mm), saubere Ausschnitte, geschlossene Decke, Mindestwanddicken-Prüfung im Export; V6-Hülle bleibt. Nutzer hat noch nicht bestätigt. Danach:
J1: Flanke ausmessen (8,5° gerechnet), Kabel-Verdrilltest Pos. 4.3, Not-Aus Block 2 messen. Nutzer druckt Testteil Uhrfeder und meldet Hub/Reibung/Litzen. Claude: Bauanleitung Oberarm (Artefakt), danach Schale mit Buckel.
## Dateien
cad/skripte/oberarm_j3.py, kw11_kern_j2.py, oberarm_j3_geruest_pruefung.py, oberarm_j3_ueberhang.py, saeule_j2.py, testteil_uhrfeder.py; docs/oberarm-j3.md, docs/reviews/2026-12-10-oberarm-j3.md.
Fusion (Untitled): basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_schalen), oberarm_j3. Jeder execute_code-Aufruf hat eigenen Namensraum: saeule_j2 + schalen + stl in EINEM Aufruf; oberarm: `W2 = 0.0; W3 = 0.0; exec(...)`, Timeout 600.
