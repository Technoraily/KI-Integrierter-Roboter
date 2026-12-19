# Vollständige Stückliste: Säule J2 (Schulter V6)

Stand 15.12.2026 (Rücken und Fuss neu gebaut, Boden angepasst; vorher 10.12.: Gutachten R2–R4 Säule, Kassette J2 nach Gutachten Oberarm R2/R3), passend zum CAD `cad/skripte/saeule_j2.py` (Gerüst, Räder, Kabelweg, Magnete), `saeule_j2_schalen.py` (Wangenschalen) und `saeule_j2_ruecken_fuss.py` (Rücken und Fuss, neu 15.12.). Beschreibung und Montage: [saeule-j2.md](../saeule-j2.md). Gutachten: siehe `docs/reviews/`. Die Stückzahlen sind gegen das Skript gezählt (Listen `FUESSE`, `MAG_WANGE`, `MAG_FUSS`, `MAG_RUECKEN_BODEN`, `MAG_JOCH`, `KW_LA`, `M5_SAEULE`, Einsatzlöcher).

**Nicht in dieser Liste** (kommen mit dem Oberarm, `stuecklisten/oberarm-j3.md`): Scheibe 5M Z72 mit Armlagern und Kabeldose, Seitenscheiben des Oberarms, Bogennut für den Parkanschlag, Kabelkern J2 (Kassette) mit 3 × M3 × 12 und Klemmscheibe. **Neu hier (10.12.):** Endschalter J2 an der Platte L (Pos. 3.12, 4.5) und Kabelbinder neben dem Loch der Kassette (3.13).

**Status:** *da* = vorhanden · *offen* = noch zu beschaffen · *klären* = bitte nachsehen. Preise sind Schätzungen, keine geprüften Angebote.

## Übersicht

| Gruppe | Positionen | noch offen, ca. CHF |
|---|---|---|
| 1 Druckteile | 22 STL + 7 Motorkeile (Boden seit 13.12. druckbar) | Filament (PLA vorhanden, PETG ca. 220 g jetzt + 50 g Boden später; nur noch Platten, Z80, Motorkeile, Boden, Toleranzstreifen (Durchsicht 07.12., Gründe in den Druckeinstellungen)) |
| 2 Lager, Wellen, Räder, Riemen | 12 | ca. 45 |
| 3 Schrauben, Einsätze, Magnete | 18 | ca. 9 |
| 4 Antrieb und Elektrik | 3 | ca. 25 + Bremse |
| 5 Werkzeug | – | je nach Bestand |
| 6 Verbrauchsmaterial | 3 | 0 |
| **Summe noch offen** | | **rund 80 CHF ohne Bremse**, dazu was unter *klären* fehlt |

## 1 Druckteile

Allgemein: BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», Schichthöhe 0,20 mm, texturiertes PEI, kein Brim. STL **in Drucklage** in `cad/export/stl/Saeule_J2/` mit eigener `Druckeinstellungen.md`. Gramm geschätzt (Volumen aus dem CAD × Füllung).

| Pos. | Teil | Menge | Material | g ca. | Wände | oben/unten | Infill | Stützen | Lage auf dem Bett | Nacharbeit |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | Platte_R | 1 | PETG weiss | 68 | 4 | 4 / 4 | 25 % Gyroid | keine | Innenseite (Kragen) unten | 2 M3-Einsätze, 1 M5-Einschmelzmutter, 4 Magnete |
| 1.2 | Platte_L | 1 | PETG weiss | 64 | 4 | 4 / 4 | 25 % Gyroid | keine | Innenseite (Kragen) unten | 7 M3-Einsätze (davon 3 von **aussen** bei r 24 für den Flansch der Kern-Kassette J2), 1 M5-Einschmelzmutter, 4 Magnete; Loch Ø 32,5 für die Kassette (Nabe L entfällt), Schalterwand J2 und Kabelbinder-Öse mitgedruckt (10.12.) |
| 1.3 | Lagerschieber_R / _L | je 1 | **PLA** (07.12.) | 7 | 4 | 4 / 4 | 25 % Gyroid | keine | Innenseite unten | 608 einpressen, 1 M3-Einsatz |
| 1.4 | Doppelrad_GT2Z72_3MZ16 (**Testteil zuerst**) | 1 | **PLA** (07.12.) | 18 | 4 | 4 / 4 | 25 % Gyroid | keine | GT2-Seite unten | 2 × 688 einpressen, Gleitbuchse einkleben |
| 1.5 | Scheibe_3M_Z80 (R2 K5: ohne Aussenbord; R4: Mutterschlitz) | 1 | PETG weiss | 45 | 4 | 4 / 4 | 25 % Gyroid | keine | Seite zur Platte unten | Mutter M3 in den Schlitz |
| 1.5a | Bordscheibe_Z80 (R2 K5, lose, nach dem 3M-Riemen; R3/R4: 0,6-mm-Distanzring) | 1 | **PLA** (07.12.) | 8 | 3 | 4 / 4 | 15 % Gyroid | keine | Aussenseite unten (Ring oben) | – |
| 1.5b | Motorkeil_1_0 … _4_0 (R2 W-neu 3, Satz 7 Stück mit Quetschrippen, einer wird gebraucht) | 7 | PETG weiss | 3 (alle) | 3 | 4 / 4 | 15 % Gyroid | keine | Kragen unten, **Brim 3 mm** | 1 Tropfen Sekundenkleber beim Einbau |
| 1.6 | Huelse_WZ_links / _rechts | je 1 | **PLA** (07.12.) | 1 | 3 | – | 15 % Gyroid | keine | stehend | nach dem Messen des 5M-Ritzels evtl. neu (siehe 2.7) |
| 1.7 | Boden (R1 W4: **PETG**; R2: Rippen auf den Leisten; 13.12.: Kabelloch Ø 30; **neu 15.12.: hinten bis x −100,8, vorne bis 51,25, Mitte |y| 27,5, Magnete verlegt, Rastrille 0,35 × 1,8**) | 1 | PETG weiss | 55 | 4 | 4 / 4 | 25 % Gyroid | **nur unter den 4 Leisten** (4 mm, nur auf Druckbett) | Unterseite unten | Zentrierring einkleben, 4 Magnete (Fuss 3, Rücken 1) |
| 1.8 | Zentrierring_D65 | 1 | PLA weiss | 5 | 3 | 4 / 4 | 15 % Gyroid | keine | flach | einkleben |
| 1.9 | Querjoch | 1 | PLA weiss | 6 | 4 | 4 / 4 | 25 % Gyroid | keine | Oberseite unten | 3 M3-Einsätze, 2 Magnete |
| 1.10 | Riemenschutz (**neu 15.12.**: Strebe 3 mm nach hinten, auf der ebenen Fuss-Oberseite; alten nicht mehr verwenden) | 1 | PLA weiss | 17 | 3 | 4 / 4 | 15 % Gyroid | keine | flach | 1 Magnet |
| 1.11 | ~~Uhrfeder_Kern_Basis~~ **nicht drucken** (alte Idee; die Uhrfeder J2 ist jetzt die Kern-Kassette im Oberarm, `stuecklisten/oberarm-j3.md`) | 0 | – | – | – | – | – | – | – | – |
| 1.12 | Deckel_Rinne_Boden (**neu 15.12.**: Schürzen 1,6, Nase 0,3 × 1,4 passend zur neuen Rille) | 1 | PLA weiss | 2 | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| 1.13 | Kabelkanal_Wange (**neu 16.12.**: Laschen 3 mm höher, Rastrille 0,4 × 1,8) | 1 | PLA weiss | 6 | 3 | 4 / 4 | 15 % Gyroid | keine | geschlossene Seite unten | – |
| 1.14 | Deckel_Kabelkanal_Wange (**neu 16.12.**: Rastnase 0,45 × 1,4) | 1 | PLA weiss | 3 | 3 | 4 / 4 | 15 % Gyroid | keine | Deckelfläche unten | – |
| 1.15 | Schale_Wange_R / _L | je 1 | PLA weiss | 70 | 3 | 4 / 4 | 15 % Gyroid | **innen**, Baum, nur auf Druckbett | offene Innenseite unten | je 4 Magnete |
| 1.16 | Schale_Fuss (**neu 15.12.**: Seiten und Oberseite eben, vorne 45°-Fase) | 1 | PLA weiss | 33 | 3 | 4 / 4 | 15 % Gyroid | **keine** | flach auf der Oberseite (26 mm hoch), kein Brim | 4 Magnete (3 Boden, 1 Riemenschutz) |
| 1.17 | Schale_Ruecken (**neu 15.12.**: Seiten offen, Fase oben, Bodenleiste hinten) | 1 | PLA weiss | 41 | 3 | 4 / 4 | 15 % Gyroid | **keine** | auf der Seite (−y unten, 69 mm hoch), **Brim 5 mm** | 3 Magnete (2 Querjoch, 1 Bodenleiste) |
| 1.18 | **Toleranzstreifen_PETG (Testteil, zuerst drucken)** | 1 | PETG weiss | 38 | 3 | 4 / 4 | 15 % Gyroid | keine | flach | 608, 688, Gleitbuchse, Welle Z (D) und 2 Einsätze probieren, beste Masse melden |

Filament gesamt ca. **PETG 220 g** jetzt (mit Toleranzstreifen, ohne Boden) **+ 50 g Boden später**, **PLA weiss 295 g** (Innenteile 85 g, seit 16.12. weiss statt grau/schwarz; Schalen 210 g) (+ ca. 40 g Stützen).

## 2 Lager, Wellen, Räder, Riemen

| Pos. | Teil | Menge | Verwendung | Suchbegriff | ca. CHF | Status |
|---|---|---|---|---|---|---|
| 2.1 | Rillenkugellager 608ZZ (8 × 22 × 7) | 2 | Welle Z in den Lagerschiebern | `608ZZ bearing` | 2 | da |
| 2.2 | Rillenkugellager 688ZZ (8 × 16 × 5) | 2 | Doppelrad auf der J2-Achse | `688ZZ bearing 8x16x5` | 3 | offen |
| 2.3 | Gleitbuchse SF-1 0810 (8 × 10 × 10, PTFE-beschichtet) | 1 | Doppelrad aussen, im 3M-Teil | `SF-1 0810 bushing 8x10x10` | 2 (10 Stk.) | offen |
| 2.4 | Silberstahl Ø 8 h6, **128 mm** (14.12.: 1 mm kürzer, damit die Wangenschale über dem Achsende 1,9 mm Wand hat; 10.12.: links 4 mm kürzer, Nabe L entfällt) | 1 | J2-Achse (fest). Links **Fläche 0,5 mm tief, 20 mm lang feilen** (für die D-Bohrung der Kern-Kassette J2). Zeichnung: `docs/zeichnungen/Wellen_J2.pdf` | `Silberstahl 8 mm` | 5 | Rohwelle da (19.12.), bearbeiten lassen |
| 2.5 | D-Welle Ø 8 (Abflachung 0,5 mm), **124 mm** (links 2 mm Überstand für die Klemmscheibe). **Fläche ab 18 mm vom linken Ende bis ans rechte Ende**, Zeichnung: `docs/zeichnungen/Wellen_J2.pdf` | 1 | Welle Z | `D shaft 8mm` oder Silberstahl Ø 8 + Fläche 0,5 mm feilen | 5 | Rohwelle da (19.12.), bearbeiten lassen |
| 2.6 | Klemmscheibe (Schnellbefestigung) für Welle Ø 8 | 3 (+2 Reserve, nur einmal verwendbar) | J2-Achse rechts 1 (2,1 mm Welle dahinter) und **links 1 auf dem Flansch der Kern-Kassette** (10.12.), Welle Z links 1. **An der Z80 keine mehr** (R2 W-neu 6: Gewindestift) | `Klemmscheibe 8 mm Starlock` | 2 | offen |
| 2.6a | Anlaufscheibe 8 × 14 × 0,5 (Messing oder PTFE) | 1 | zwischen Doppelrad und Klemmscheibe (Klemmscheibe steht still, Rad dreht) | `Passscheibe 8x14x0,5` | 1 | offen |
| 2.7 | Ritzel HTD-5M, 18 Zähne, **Bohrung 8, für 25-mm-Riemen**, mit Nabe und 2 Gewindestiften | 1 | Welle Z, Mitte | `HTD 5M pulley 18 teeth bore 8 width 25` | 8 | offen. **Nach Lieferung messen** (Gesamtlänge, Nabe, Borde): das CAD nimmt Nabe Ø 20 × 8 und Borde 1,5 an. Die Hülsen 1.6 werden danach angepasst. |
| 2.8 | Ritzel GT2, 20 Zähne, Bohrung 5, für 10-mm-Riemen, mit Borden | 1 | Motor J2 | `GT2 pulley 20 teeth bore 5mm width 10mm` | 3 | da (vom Prüfstand J2, Entscheid Nutzer 03.12.) |
| 2.9 | Zahnriemen GT2, geschlossen **326 mm** (163 Zähne), **10 mm breit** | 1 | Stufe 1 | `GT2 closed loop belt 326mm 10mm` | 3 | **gefunden (Nutzer 05.12.), noch nicht bestellt.** Motorweg +1 … −2: straff bei 0, Auflegen bei +1 (2 mm Luft), Spannen Richtung −2. Vorhandene 320/330 passen nicht. |
| 2.10 | Zahnriemen HTD-3M, **318 mm (106 Zähne)**, 15 mm breit | 1 | Stufe 2 | `HTD 3M 318 15mm` | 4 | offen (gleiches Teil wie bei J1) |
| 2.11 | Zahnriemen HTD-5M, **410 mm (82 Zähne)**, 25 mm breit | 1 | Stufe 3 zum Oberarm | `HTD 5M 410 25mm` | 8 | offen (Länge beim Händler prüfen) |
| 2.12 | O-Ring 5 × 2 (NBR, aussen Ø 9) | 4 (+2 Reserve) | Puffer Parkanschlag, **2 je Anschlag** (der Puffer ist im CAD 5 lang, ein O-Ring nur 2 hoch; Gutachten Oberarm R1) | `O-Ring 5x2 NBR` | 1 | offen |

## 3 Schrauben, Einsätze, Magnete

| Pos. | Teil | Menge | Verwendung | Status |
|---|---|---|---|---|
| 3.1 | M5 × 20, Zylinderkopf ISO 4762 | 4 | Säule auf den Teller (Muttern im Teller, Basis Pos. 3.11). **Gleiche Schrauben wie Basis Pos. 3.12**, nicht doppelt zählen | da |
| 3.2 | M5 × 16, Zylinderkopf ISO 4762 | 2 | Parkanschlag (ragt 8 mm nach innen) | da |
| 3.3 | M5-Einschmelzmutter (Ø 6,4-Loch, ca. 8 mm lang) | 2 | Parkanschlag in den Platten | offen (ca. CHF 2) |
| 3.4 | M3-Einschmelzgewinde 5 mm (Loch Ø 4,0) | 14 | Füsse 4, Kabelkanal 2, Lagerschieber 2, Querjoch 3, **Kern-Kassette J2 3** (Platte L von aussen, 10.12.; Nabe L entfällt) | da |
| 3.4a | Sechskantmutter M3 (DIN 934, SW 5,5) | 1 | Z80, im Mutterschlitz für den Gewindestift (R4 K7) | da (Nutzer 05.12.: SW 5,3 mm, Dicke 2,4 mm gemessen, passt in den Schlitz 5,9 × 2,6) |
| 3.5 | M3 × 8, Zylinderkopf | 1 | Riemenschutz oben ins Querjoch | da (Sortiment) |
| 3.6 | M3 × 10, Zylinderkopf | 8 | Kabelkanal an Platte L 2, **Querjoch durch die Platten 2** (versenkt), **Füsse von unten 4** (mit Scheibe; R2: 5,5 mm im Einsatz statt 3,5) | da (Sortiment) |
| 3.6a | M3 × 8 **oder** M3 × 10, Zylinderkopf | 2 | **Motor an Platte R** (versenkt Ø 7,8, mit Scheibe). **Standard M3 × 8** (3 mm im Motor, passt bei jeder Gewindetiefe ab 4,5 mm; vergleichbare Datenblätter: «M3 Tiefe 4,5 min»). Hat der gekaufte 17HS24-2104D 6 mm oder mehr, M3 × 10 nehmen (5 mm Eingriff). Gemessen 05.12. am vorhandenen 17CS04A-170E: ca. 7 mm (anderer Motor) | da (Sortiment) |
| 3.7 | ~~M3 × 12 für den Uhrfederkern~~ | 0 | entfällt (alte Idee; Kassette J2 mit 3 × M3 × 12 steht in der Oberarm-Liste) | – |
| 3.8 | M3 × 20, **Sechskantkopf** ISO 4017 | 2 | Spannschrauben der Lagerschieber (Gabelschlüssel 5,5). R1 W3: Bock jetzt 10 mm hoch, darum 20 statt 16 mm | offen (ca. CHF 1; die vorhandenen M3 × 16 sind zu kurz) |
| 3.9b | Gewindestift M3 × 8 | 1 | Z80 auf der D-Fläche (in der Mutter, Inbus 1,5 mit dem langen Schenkel durch das Fenster). Suchbegriff `Gewindestift M3x8 Innensechskant ISO 4026` | offen (Nutzer 05.12.: nicht vorhanden, kaufen, ca. CHF 0.50) |
| 3.9 | ~~Gewindestift M3 × 6~~ | 0 | entfällt (10.12.): die J2-Achse wird jetzt von der D-Bohrung der Kern-Kassette gegen Drehen gehalten | da (bleibt Reserve) |
| 3.9a | Blechschraube 2,2 × 6,5, Linsenkopf (z. B. DIN 7981) | 3 | Bordscheibe an die Z80 (R2 K5). Suchbegriff `Blechschraube 2,2x6,5 Linsenkopf` (2,2–2,5 × 6–8 geht auch) | im Warenkorb (M2,2 × 6, 50 St., 1,30 CHF, 12.12.) |
| 3.10 | Unterlegscheibe M3 (DIN 125, Ø 7) | 6 | Motorschrauben in den Langlöchern 2, Fussschrauben 4 | da |
| 3.12 | M2 × 12, Zylinderkopf, mit Mutter M2 | je 2 | Endschalter J2 (KW11) an der Wand der Platte L, radial von aussen, Mutter innen im Fenster | da (Nutzer 16.12.) |
| 3.13 | Kabelbinder 2,5 × 100 | 1 (+2 Reserve) | Zugentlastung Bündel J2 an der Öse neben dem Schlitz (Platte L aussen) | da (Nutzer 16.12.) |
| 3.11 | Magnet Neodym 6 × 3 mm | **30** | Platten 8, Wangenschalen 8, Boden 4, Fuss-Schale 4, Riemenschutz 1, Querjoch 2, Rücken-Schale 3 (Stand 15.12.) | da (ca. 120 Stk.) |

## 4 Antrieb und Elektrik

| Pos. | Teil | Menge | Verwendung | ca. CHF | Status |
|---|---|---|---|---|---|
| 4.1 | Schrittmotor NEMA 17, 60 mm. **Vorläufig: vorhandener 17HS24-2104S (Einzelwelle, vom J2-Prüfstand), Tausch später** gegen Doppelwelle OMC 17HS24-2104D (20–25 CHF) oder Motor mit Bremse 17HS24-2004D-B070 (Stepperonline, ca. 28 €, Bremse 0,7 N·m, Länge 60 + 31 mm, Versand teuer, Nutzer kauft selbst) | 1 | J2 | 0 (später 20–30) | da (vorläufig). Beim Tausch nachmessen: Eckfase (CAD: 3 mm), Länge hintere Welle. Ohne Bremse fällt J2 stromlos ab: Arm beim Abschalten stützen |
| 4.2 | Haltebremse für die hintere Motorwelle (nur mit Doppelwellen-Motor). Im AliExpress-Warenkorb: MartAtHome 24 V für NEMA 17, 16,22 CHF (Haltemoment unbekannt); entfällt beim Motor B070 mit eingebauter Bremse | 1 | J2 | 16 | **klären: kein Datenblatt.** Im CAD ist nur ein Platzhalter Ø 40 × 30. Halter folgt mit dem Datenblatt. |
| 4.3 | ~~Kapsel-Schleifring J1 (36 Kreise)~~ **entfällt (Entscheid Nutzer 12.12.2026: zu teuer).** Stattdessen: Kabelbündel (feine, weiche Silikonlitzen, ca. 10 mm) frei verdrillt im Hohlzapfen Ø 30, freie Länge ≥ 150–200 mm (Faustregel, ungeprüft); alle Endschalter teilen eine Masseleitung (spart ca. 4 Adern) | – | alle Kabel durch J1 | – | – | **Teststück folgt später** (Rohr Ø 30 × 200, Bündel von Hand ±170° mehrere hundert Mal drehen); bis dahin offen, ob es hält. Rückfall: kleiner Ring mit 12 Kreisen + Steuerplatine auf der Drehseite |
| 4.5 | Mikroschalter KW11 mit Rolle (wie J1, ausgemessen 07.12.) | 1 | Endschalter J2 als Öffner, Rolle durch das Fenster der Platte L auf die Nocke der Z72 | `KW11-3Z roller lever micro switch` | 0.50 | da (Nutzer 16.12.) |
| 4.4 | Silikonlitzen (dünn, weich) | nach Kabelkonzept | Motor, Bremse, Endschalter, Arm | – | klären (folgt mit `docs/kabelkonzept.md`) |

## 5 Werkzeug

Lötkolben mit Einschmelzspitze (M3 und M5), Inbus 1,5 (Gewindestifte) / 2,5 / 3 / 4, kleiner Kreuzschlitz (Blechschrauben), Gabelschlüssel 5,5, Messschieber, Feile (D-Fläche, falls nötig), Säge für Silberstahl (oder auf Länge bestellen).

## 6 Verbrauchsmaterial

| Pos. | Teil | Verwendung | Status |
|---|---|---|---|
| 6.1 | Sekundenkleber | Magnete, Zentrierring, Gleitbuchse | da |
| 6.2 | Lagerfett (wenig) | Gleitbuchse, J2-Achse | da: Fett aus dem Zubehör des Bambu A1 (Nutzer 16.12.) |
| 6.3 | PETG **weiss** (vorhanden, ca. 270 g nötig inkl. Boden) | alle PETG-Teile der Säule | da (Entscheid Nutzer 14.12.: weiss statt schwarz, keine neue Rolle) |

## Was noch zu bestellen ist

- **Sicher offen:** 688ZZ (2), SF-1 0810 (1), Silberstahl Ø 8 (128 mm), D-Welle Ø 8 (124 mm), Klemmscheiben Ø 8 (3 + 2 Reserve), Gewindestift M3 × 8 (1), Blechschrauben 2,2 × 6,5 (3), GT2-Riemen 326 × 10 mm (gefunden, vorhandene 320/330 passen nicht), Anlaufscheibe 8 × 14 × 0,5, Sechskantschrauben M3 × 20 (2), Ritzel 5M Z18 B8 25 mm, Riemen 3M-318-15 und 5M-410-25, O-Ringe 5 × 2, M5-Einschmelzmuttern (2). PETG: weiss vorhanden, nichts zu kaufen (14.12.). **Motor:** vorläufig vorhandener 17HS24-2104S, Doppelwelle/Bremse später (Stand 12.12.).
- **Warenkorb AliExpress (12.12.):** fast alles drin (Lager, Gleitbuchse, Wellen 150 + 200 mm, Anlaufscheiben, Klemmscheiben, Gewindestifte, Sechskantschrauben, Riemen, Ritzel, O-Ringe, M3/M5-Einsätze, Bremse). **Aus dem Warenkorb entfernt 12.12. (Nutzer):** Motorbremse (erst mit Doppelwellen-Motor). **688ZZ (2 Stück, MOCHU, je 2,23 CHF) auf Wunsch des Nutzers wieder im Warenkorb** (er hat ca. 10 Lager, Typ ungeprüft; das Doppelrad braucht 688ZZ 8 × 16 × 5, nicht 608ZZ). Mikroschalter KW11: Nutzer hat 4. PETG: weiss vorhanden und wird verwendet (Entscheid 14.12.; Bedarf Säule ca. 270 g inkl. Boden, Oberarm ca. 80 g). Silikonlitzen: noch nicht bestellt (erst Kabelkonzept: AWG 24–26, Längen). **Neu 12.12.:** Riemen HTD5M 25 × 410 (anderer Händler, 10,25 CHF), Blechschrauben ZONSANTA M2,2 × 6 Rundkopf (50 St., 1,30 CHF, statt 6,5 mm: 6 mm liegt im erlaubten Bereich). **Nicht drin:** Motor. **Schleifring entfällt** (Pos. 4.3, Kabel verdrillt im Hohlzapfen, Teststück später). **Schon gekauft (Nov 2026):** M2 × 12 (100) + Muttern M2 (25), Titan-Zylinderkopf M3 × 10 (20) und M3 × 16 (10), Scheiben M3 (DIN125 und DIN9021, je 100), Gewindestift M3 × 6 (50, Z80 braucht aber M3 × 8).
- **Gutachten Runde 3: 7/10, Gerüst baubar** (Auflagen eingearbeitet). Bestellen, sobald GT2-Länge und Gewindetiefe geklärt sind. **Klären:** Bremse (Datenblatt), **Schleifring für J1** (Nutzer sucht; Masse in `docs/saeule-j2.md`).
- **Vorhanden (Nutzer 03.12.):** 608ZZ, GT2-Ritzel Z20 (vom Prüfstand), Gewindestift M3 × 6. (Sechskant M3 × 16 vorhanden, werden aber zu kurz, siehe 3.8.)
