\## Übergabe (HANDOFF.md)

\- Halte HANDOFF.md im Projektordner aktuell: max. 40 Zeilen, Inhalt ersetzen statt anhängen.

\- Aktualisiere sie nach jedem abgeschlossenen größeren Arbeitsschritt und sofort, wenn ich "Feierabend", "Schluss" oder "Übergabe" sage.

\- Inhalt: Ziel, Stand, Entscheidungen, Offen, Nächster Schritt, wichtige Dateien und Fusion-Dokument.

\- Keine Passwörter oder Tokens in die Datei.

\- **Feierabend-Ablauf (dauerhaft erlaubt, ohne Rückfrage):** Wenn ich "Feierabend", "Schluss" oder "Übergabe" sage: 1. HANDOFF.md ersetzen, 2. index.md nachführen, wenn es einen neuen Stand gibt, 3. Datenschutz-Check (Repo ist öffentlich: nur noreply-Mail, keine private Mailadresse, kein Name, keine Passwörter im Diff gegen origin/main), 4. committen und **pushen** (`git push`), 5. mir melden, ob der Push geklappt hat (`git status -sb` ohne "ahead"). Schlägt der Check oder der Push fehl: nicht pushen bzw. Fehler melden, nicht verschweigen.

\- Beim Start nur HANDOFF.md lesen. Weitere Dateien nur öffnen, wenn der nächste Schritt sie braucht.

\- Wurde HANDOFF.md beim Start geladen: kurz bestätigen und beim "Nächsten Schritt" weitermachen.


## Arbeitsregeln (aus dem Claude-Gedächtnis übernommen, damit sie auf jedem Computer gelten)

- Sprache Deutsch (Schweiz: «ss» statt «ß», CHF). Abstände und Spiel in **mm**; bei Winkeln immer den Weg in mm an einer benannten Stelle dazuschreiben.
- Repo ist **öffentlich** (github.com/Technoraily/KI-Integrierter-Roboter, Projektseite über GitHub Pages: `index.md`). Commits nur mit `275000754+Technoraily@users.noreply.github.com`; nie eine private Mailadresse in Dateien oder Commits. Vor jedem Push prüfen, dass nichts Privates drinsteht.
- Projektseite pflegen: bei jedem neuen Stand `index.md` (Stand, Phasentabelle, Bilder) nachführen, committen, pushen.
- Prüfverfahren: Ideen/Baugruppen von einem unabhängigen Agenten mit 1–10 bewerten lassen (0–4 unbrauchbar, 5–7 gut mit Potenzial, 8–10 fertig). Max. 3 Runden, ab 8 keine weitere. Protokoll in `docs/reviews/`.
- Stückliste je Baugruppe in `docs/stuecklisten/<baugruppe>.md` mit ALLEN Teilen (Vorlage `pruefstand-j2.md`): Positionsnummern, Druckteile, Kaufteile mit Suchbegriff und Preis, jede Schraube mit Länge/Menge/Verwendung, Elektrik, Messmittel, Werkzeug, Verbrauchsmaterial, Status (da/offen/klären), am Schluss «Was noch zu bestellen ist». Stückzahlen gegen CAD-Skript nachzählen.
- Druckeinstellungen immer vollständig zu jedem Druckteil (STL-Ordner `Druckeinstellungen.md`, Bauanleitung, Stückliste): BambuLab A1, 0,4-mm-Düse, Basis «0.20mm Standard @BBL A1», Material, Schichthöhe, Wände, obere/untere Schichten, Infill-Muster und -Dichte, Stützen, Brim, Lage auf dem Bett, Nachbearbeitung.
- **Druckwerte sparsam (verbindlich, Nutzer hat es mehrfach bemängelt):** Standard **3 Wände, 4 obere / 4 untere Schichten, 15 % Gyroid**. Nur tragende Teile (Platten mit Einsätzen/Achsbohrungen, Lagerböcke, Zahnscheiben, Motorplatten) **4 Wände, 4/4, 25 % Gyroid**. **Nie** 5+ Wände, nie 40–100 % Infill, ausser der Nutzer verlangt es oder ein Test zeigt es als nötig. Gilt für Druckeinstellungen.md, Bauanleitung und Stückliste gleichermassen; vor dem Schreiben nicht aus alten Tabellen abschreiben.

- **Möglichst ALLE Druckteile ohne Stützen** konstruieren: Druckrichtung zuerst festlegen, Vorsprünge/Magnet-Buckel auf 60°-Konsolen aus der Wand (Bambu stützt 45° noch; keine frei beginnenden Spitzen = Inseln), waagrechte Löcher als Tropfen, Keile überlappend statt flächig berührend. Vor jedem STL-Export Überhangprüfung (flacher als 60° nach unten, nicht auf dem Bett); kurze Brücken sind ok. Unvermeidbare Stützen begründen.
- **Grosse Aussenflächen komplett eben (seit 15.12.2026, verbindlich, für ALLE Druckteile, Anlass Wangen J2):** Jede grosse äussere Fläche ist eine einzige ebene Fläche, nie leicht schräg, facettiert oder gewölbt; das Teil wird auf seiner grössten ebenen Aussenfläche gedruckt (wenig Filament, keine Stützen). Formgebung nur an Rändern und auf der Innenseite. `druckpruefung.py` prüft das (Befund «Grossfläche nicht eben», Hinweis zur Drucklage, `--hinlegen` dreht auf die grösste ebene Fläche).
- **Ablauf für jedes neue oder umgebaute Druckteil (seit 15.12.2026, verbindlich, Anlass Rücken/Fuss J2: viele Runden, 2-mm-Auflage):**
  1. ZUERST Drucklage und Auflagefläche festlegen (grösste ebene Aussenfläche aufs Bett, Ausnahme nur bei offenen Profilen/Schalen, wenn jede andere Lage grosse Brücken/Stützen bräuchte – dann begründen und dem Nutzer sagen, bevor gebaut wird). Erst danach die Form bauen, nie umgekehrt.
  2. Beim Konstruieren schon in Drucklage denken: Fenster/Taschen mit 45°-Dach oder kurzer Brücke, Zapfen auf Konsolen, keine Spitzen, die in der Luft beginnen.
  3. Vor jeder Meldung «fertig»: `druckpruefung.py` (inkl. Schichtprüfung Inseln/Kragarm) «OK», Bilder angesehen, Nachbarteile auf Kollision geprüft, Gutachten ≥ 8. Nie «fertig» oder «druckbar» melden, solange ein Punkt offen ist – Ungeprüftes ausdrücklich nennen.
  4. Fehler nicht einzeln flicken, wenn derselbe Fehler zweimal kommt: Ursache suchen und das Teil gezielt neu aufbauen.
  5. Nach jeder Änderung an `druckpruefung.py`: `python cad/skripte/test_flachflaechen.py` muss «ALLE TESTS OK» melden (Testplatten eben/Knick/gewölbt/Facetten/Fase/hochkant + echte Wangen J2 als Negativbeispiel).
- **Druckprüfung Pflicht (seit 14.12.2026):** Jede neue STL muss `python cad/skripte/druckpruefung.py <datei.stl> --png <ordner>` mit «OK» bestehen (1 Körper, keine Stäbe/Splitter, Wand ≥ 1,2 mm, kein nicht stützbarer Überhang), und die Bilder werden angesehen, bevor der Nutzer die Datei bekommt. Freischnitte innerer Teile in Schalen über `teil_frei()` (Wand bleibt ≥ 1,6 mm oder sauberes Fenster mit Rand).
- **Bambu-Projekte (.3mf) nachführen (seit 14.12.2026):** Bambu speichert die Netze im .3mf; eine neu exportierte STL ändert das Projekt NICHT. Nach jedem STL-Export alle .3mf im selben Ordner mit `python cad/skripte/projekt_3mf_abgleich.py <projekt.3mf> --ersetzen` nachführen und erst bei «OK» (ohne --ersetzen) dem Nutzer geben; «Lage anders» = Teil im Slicer neu laden. Dem Nutzer sagen, das Projekt neu zu öffnen und das alte Fenster nicht zu speichern. (Anlass: Wangen druckten mit 0-mm-Wand aus altem Netz.)
- **Vor jedem STL-Export Körper zählen:** Jedes Druckteil muss genau 1 Körper sein (Fusion `body.lumps.count == 1`, danach im STL nachzählen). Löcher, Aussparungen und Fasen dürfen nichts abschneiden; ringsum um Löcher mindestens 3,5 mm Material. (Anlass 02.12.: Motorplatte hatte 2 lose Streifen.)
- Versionen: mehrere sind ok, aber jede durchdacht und schnell. Masse nur aus `docs/parameter.md` bzw. CAD-Skripten, nie aus dem Gedächtnis. Vorher prüfen, ob eine Idee schon verworfen wurde (`docs/konzept.md`, `docs/reviews/`). Vor jeder Version: Kollision, Bauraum A1, Montierbarkeit, Lastrechnung, Gutachten. Kritisches zuerst als kleines Testteil.
- Gemessene Drucktoleranz (A1, Toleranztest 18.10.2026): Kugellagersitz 608 liegend gedruckt = Bohrung Ø 22,20 mm (Übermass 0,20 mm), gilt als Standard für alle Skripte. Waagrechte (stehend gedruckte) Lagersitze: 22,10 bis 22,30 passten nicht (Saggen der Decke), dort Tropfenform/Stützen statt nur grösseres Mass. Passung gedruckter Zapfen Ø 10 mm: Haltesitz (Standard, bleibt von selbst, schwer lösbar) Loch Ø 10,10 mm (Übermass 0,10 mm); Steckpassung (lösbar, fällt nicht heraus, aber drehbar, kein Halt gegen Verdrehen) Ø 10,20 mm. M3-Einschmelzgewinde (Test 20.10. mit Lötkolben): Bohrung Ø 4,0 mm; kaltes Eindrücken von Hand taugt nicht zur Beurteilung. Weitere Werte in `docs/parameter.md`.
- Budget knapp: zuerst die günstigste sichere Lösung nennen und prüfen, ob der Kauf jetzt nötig ist. Bestand beim Nutzer erfragen, nicht aus den Dokumenten ableiten.
- **Gestaltung fliesst mit dem Drehteil:** Schalen und Abdeckungen immer aus dem Teil entwickeln, das sich mitdreht (über J1: Säule, Wangen, Arm), nie an den festen Unterbau (Basis, J1-Kasten) anlehnen – sonst steht es beim Drehen heraus. Keine aufgesetzten Kapseln, Rundstäbe oder Kästen; alles soll ineinander fliessen. Entwürfe vor dem Zeigen selbst von vorn, Seite, hinten und mit J1 gedreht ansehen. Umsetzen statt aufzählen, was nicht geht.
- Verbreitete, bewährte Technik (wie bei kommerziellen Produkten) vor ungewohnten Lösungen. Fachbegriffe der Antriebstechnik kurz erklären.

## Synchronisation zwischen Computern

Hooks in `.claude/settings.json` holen beim Start den Stand von GitHub (`.claude/hooks/sync-start.sh`) und pushen beim Beenden automatisch (`.claude/hooks/sync-end.sh`). Einrichtung: `docs/sync-zweiter-computer.md`. Immer nur an einem Computer gleichzeitig arbeiten.
