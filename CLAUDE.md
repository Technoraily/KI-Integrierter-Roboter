# KI-Integrierter Roboterarm

Claude konstruiert alles (CAD, Doku, Software), der Nutzer druckt, baut und misst. Masse und technische Entscheide stehen in `docs/`, hier nur die Arbeitsregeln.

## Zusammenarbeit

- Deutsch (Schweiz: «ss» statt «ß», CHF). Abstände und Spiel in **mm**; bei Winkeln den Weg in mm an einer benannten Stelle dazuschreiben. Fachbegriffe der Antriebstechnik kurz erklären.
- Geplante Schritte ohne Rückfrage weiterbauen. Fragen nur bei echten Entscheiden: Gestaltung, Kauf, Installation, Abweichung vom Plan.
- Budget knapp: günstigste sichere Lösung zuerst, und prüfen, ob der Kauf jetzt nötig ist. Bestand erfragen, nicht aus Dokumenten ableiten. Bewährte Technik vor ungewohnter.
- Masse nur aus `docs/parameter.md` oder den CAD-Skripten, nie aus dem Gedächtnis. Vor einem Vorschlag prüfen, ob er schon verworfen wurde (`docs/konzept.md`, `docs/reviews/`).
- Nie «fertig» oder «druckbar» melden, solange etwas offen ist; Ungeprüftes ausdrücklich nennen. Kommt derselbe Fehler zweimal: Ursache suchen und das Teil neu aufbauen, nicht flicken.

## Druckteile konstruieren

- **Zuerst die Drucklage festlegen, dann die Form bauen.** Das Teil liegt auf seiner grössten ebenen Aussenfläche. Ausnahmen vor dem Bauen begründen.
- **Grosse Aussenflächen sind ganz eben**, nie leicht schräg, facettiert oder gewölbt. Formgebung nur an Rändern und innen.
- **Ohne Stützen:** Vorsprünge auf 60°-Konsolen (Bambu stützt 45° noch), waagrechte Löcher als Tropfen, Brücken bis ca. 10 mm, nichts beginnt frei in der Luft. Unvermeidbare Stützen begründen.
- Angebaute Teile mindestens 1 mm in die Wand hineinlegen, nie nur berühren lassen. Um Löcher mindestens 3,5 mm Material. Löcher erst nach allen Verschmelzungen bohren.
- **Werte für ALLE Teile, auch tragende: 3 Wände, 4 obere / 4 untere Schichten, 15 % Gyroid.** Mehr nur auf Wunsch des Nutzers oder nach einem Test.
- PLA ist Standard. PETG nur mit technischem Grund (Wärme, Kriechen unter Dauerlast), nie wegen der Farbe.
- Passungen aus `docs/parameter.md`, Abschnitt «Drucktoleranzen». Schrauben zuerst aus `docs/schraubenbestand.md`.
- **Gestaltung:** Schalen aus dem Teil entwickeln, das sich mitdreht (Säule, Wangen, Arm), nie aus dem festen Unterbau. Keine aufgesetzten Kapseln oder Kästen. Passt eine Form nicht, zuerst Mechanik und Bauraum lösen. Die Hülle Schulter V6 (`cad/skripte/schulter_v6_gestaltung.py`) ist verbindlich; passt etwas nicht hinein, fragen.

## Prüfen vor der Freigabe

1. Vor dem Bauen: Kollision über den Gelenkbereich, Bauraum A1, Montierbarkeit, Lastrechnung. Kritisches zuerst als kleines Testteil.
2. Genau 1 Körper je Teil, und jedes geplante Loch im fertigen Körper nachprüfen (`druckpruefung.py` merkt fehlende Löcher nicht).
3. `python cad/skripte/druckpruefung.py <datei.stl> --png <ordner>` meldet «OK», und die Bilder sind angesehen. Nach Änderungen am Prüfskript: `python cad/skripte/test_flachflaechen.py`.
4. Nach jedem STL-Export alle .3mf im Ordner nachführen (Bambu speichert eigene Netze): `python cad/skripte/projekt_3mf_abgleich.py <projekt.3mf> --ersetzen`, danach ohne `--ersetzen` «OK». Bei «Lage anders» das Teil im Slicer neu laden. Dem Nutzer sagen: Projekt neu öffnen, altes Fenster nicht speichern.
5. Gestaltung selbst ansehen: von vorn, Seite, hinten und mit J1 gedreht.
6. Gutachten: ein unabhängiger Agent bewertet mit 1–10 (dafür sind Agenten erlaubt). Ab 8 fertig, höchstens 3 Runden, Protokoll in `docs/reviews/`.

## Dokumentation

- **Stückliste** je Baugruppe in `docs/stuecklisten/` mit ALLEN Teilen, Vorlage `pruefstand-j2.md`. Stückzahlen gegen das CAD-Skript zählen.
- **Druckeinstellungen** vollständig zu jedem Druckteil in `Druckeinstellungen.md` im STL-Ordner, in Stückliste und Bauanleitung: BambuLab A1, 0,4-mm-Düse, «0.20mm Standard @BBL A1», Material, Schichthöhe, Wände, Schichten, Infill, Stützen, Brim, Lage, Nachbearbeitung.
- **Projektseite** `index.md` (Stand, Phasentabelle, Bilder) bei jedem neuen Stand nachführen, committen, pushen.

## App (`app/`)

Tauri 2 + Svelte 5, kein React, Tailwind oder shadcn (`docs/app/planung.md`). Oberflächentests im echten App-Fenster: `cargo build` in `app/src-tauri`, dann `npx playwright test`; Browser nur für den Windows-Ordnerdialog.

## Git: das Repo ist ÖFFENTLICH

- Commits nur mit `275000754+Technoraily@users.noreply.github.com`. Vor jedem Push den Diff gegen `origin/main` prüfen: keine private Mailadresse, kein Name, keine Passwörter oder Tokens, keine Pfade mit Benutzernamen.
- Hooks holen beim Start den Stand und pushen beim Beenden. Nur an einem Computer gleichzeitig arbeiten (`docs/sync-zweiter-computer.md`).

## Übergabe (HANDOFF.md)

- Beim Start nur HANDOFF.md lesen, kurz bestätigen, beim «Nächsten Schritt» weitermachen. Weitere Dateien erst bei Bedarf.
- Nach jedem grösseren Schritt ersetzen (nicht anhängen), max. 40 Zeilen: Ziel, Stand, Entscheidungen, Offen, Nächster Schritt, wichtige Dateien, Fusion-Dokument. Erledigtes streichen.
- Bei **«Feierabend», «Schluss» oder «Übergabe»** ohne Rückfrage: HANDOFF.md ersetzen, `index.md` bei neuem Stand nachführen, Datenschutz-Check, committen, `git push`, mit `git status -sb` prüfen und das Ergebnis melden. Schlägt etwas fehl: nicht pushen und offen sagen.
