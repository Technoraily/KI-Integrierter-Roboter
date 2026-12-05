# HANDOFF – KI-Integrierter Roboterarm (Stand 05.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Low-Poly-Optik (Gestaltung V4, eigenes Design). Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis mit J1 V2.2** fertig (basis_j1.py, Gutachten 8/10, docs/basis-j1.md, Stückliste, Bauanleitung Artefakt claude.ai/artifact/R6DP6RakSRVKR3qNoXM8Qs + PDF, neues Lochbild Säule drin).
- **Säule J2** (docs/saeule-j2.md, Stückliste, 20 STL + Toleranzstreifen_PETG in cad/export/stl/Saeule_J2/): **Gutachten R1 5/10**, Befunde eingearbeitet (Abschnitt «Änderungen nach Gutachten Runde 1»): Köpfe als Körper geprüft und versenkt, Motor nur 2 Schrauben vorne (hintere lagen hinter Plattenrand), Motorweg 0…−2, Doppelrad ohne Aussenborde, Schieber +2 mm, Bock 10 mm (M3×20), Joch-Laschen 12 mm, Boden PETG, Rückenschale 3 mm Luft um Motor, Anlaufscheibe, neue Montage 15 Schritte. Alles 1 Körper, kollisionsfrei, STL neu exportiert.
- **Gutachten R2: 6/10** (docs/reviews/2026-12-03-saeule-j2.md, «## Runde 2»). Neu kritisch: K4 GT2 326 ohne Spielraum (Motor nur 0…−2) → 328 bestellen oder Weg zu J2 öffnen (Welle ≤21 mm); K5 3M lässt sich nicht auflegen → Z80-Aussenbord als lose Bordscheibe. Wichtig: Motor 2 Schrauben hält nur über Reibung → Bogenkeil im Langloch Ø24; Senkung Ø7,8; M3×10 im Motorgewinde messen; Boden (enthält Uhrfeder-Dose) nicht drucken bis Schleifring-Halterung; Schleifring-Anforderungen ergänzen (dreht/steht, Verdrehsicherung, Litzen, Länge; Variante Treiber auf Drehseite 8–12 Kreise); Toleranzstreifen Buchsenlöcher auf x 69/83/97; Z80 Gewindestift statt Klemmscheibe. Baubar ab K4/K5/Motor gelöst (Gerüst ohne Boden, erwartet 7–8).
## Entscheidungen
- Echte Teile müssen in die V6-Hülle passen, sonst Nutzer FRAGEN. Gestaltung nur aus Drehteil (CLAUDE.md). Mechanik zuerst.
- **Kabel J1: Schleifring statt Uhrfeder** (Entscheid 03.12., Uhrfeder reicht nur ±97°). Uhrfeder_Kern NICHT drucken.
- PETG grau/schwarz (neue Rolle) für Platten, Schieber, Räder, Hülsen, Boden, Testteil (~290 g). Vorhanden: 608, GT2 Z20 (Prüfstand), Gewindestift M3×6, M3×16 Sechskant (zu kurz, M3×20 nötig).
- W2 (3M/5M auf einer Welle) ohne Spannrolle: Feinabgleich über die 2 Schieber.
## Offen
- Nutzer sucht **Schleifring**: Kapsel, Körper ≤ Ø26 × 100 (im Hohlzapfen Ø30, Fenster unten z 5,5–16, Zapfen oben z 87), Flansch ≤ Ø55, ≥36 Kreise à 2 A, möglichst USB 2.0 → dann Halterung + Dose umbauen. **Vor dem Kauf mit Nutzer besprechen:** Variante Treiber auf der Drehseite (nur 8–12 Kreise, günstiger, aber Elektronik-Umbau). Nutzer notiert Litzenquerschnitt/-länge des Rings.
- GT2 326 im Handel?; Bremse ohne Datenblatt; 5M-Ritzel messen; Motor Eckfase/hintere Welle, vordere Welle ≤21 mm kürzen.
- Hintere Motor-Flanschecke: Plattenmaterial knapp (Rand x ≈ −117…−122) – Gutachter R2 bewertet.
- Vorgaben Oberarm: Seitenscheiben einzeln anschraubbar, Riemenschutz als Paket, Gabel innen bis r 76 frei, Bogennut Parkanschlag, Kabelübergabe, Endschalter J2 vor Anschlag (Referenzfahrt reduziert).
- Basis: Passprobe 6810; KW11 ausmessen. Werkzeug: Prism-Downloadmanager als MCP global eingerichtet (05.12.); Octopus-Pro-Handbuch liegt lokal in Downloads/Documents (nicht im Repo). Ab 16.12.: Octopus Pro F446, Pult. Stufe C: Stromschiene.
## Nächster Schritt
**Gutachten R2 einarbeiten** (K4 GT2-Länge/Motorweg, K5 lose Bordscheibe Z80, Bogenkeil Motor, Senkung Ø7,8, Toleranzstreifen-Löcher, Z80-Gewindestift, Doku-Widersprüche, Uhrfeder_Kern.stl aus Druckordner), dann Runde 3 (letzte); Schleifring-Modell vom Nutzer → Halterung. Erst danach drucken (zuerst Toleranzstreifen PETG + Doppelrad) und bestellen.
## Dateien
cad/skripte/saeule_j2.py → saeule_j2_schalen.py → saeule_j2_ueberhang.py → saeule_j2_stl.py; saeule_j2_testteile.py; schulter_v6_gestaltung.py, saeule_j2_bauraum.py; docs/saeule-j2.md, stuecklisten/saeule-j2.md, reviews/2026-12-03-saeule-j2.md. Fusion: Basis_J1, Schulter_V6, Saeule_J2, Saeule_J2_Schalen, Testteil_PETG (per Skript erzeugbar).
