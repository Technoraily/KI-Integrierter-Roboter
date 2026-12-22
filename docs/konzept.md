# Projektplan: 6-Achs-Roboterarm «von Grund auf» (PLA, BambuLab A1, AliExpress-Teile)

*Stand 12.10.2026: Gesamtkonzept 8/10, Detailkonzept 8/10, Steuerung für 7 Achsen 8/10, CAD des J2-Prüfstands 8/10; Antrieb: alle Achsen über Zahnriemen (GT2 und HTD), Schultergelenk wird als Prüfstand gebaut (`docs/pruefstand-j2.md`). Protokolle in `docs/reviews/`.*

## 1. Kontext

Ziel ist ein selbst konstruierter, vollwertiger 6-Achs-Desktop-Roboterarm – ausdrücklich **kein** abgespecktes Baukit. Er soll Aufgaben zuverlässig und so präzise wie in PLA möglich erledigen, eine saubere Verkleidung haben, mit Standardteilen von AliExpress auskommen und möglichst wenig Kaufteile brauchen. Konstruktion (Fusion 360 via MCP), bebilderte Bauanleitung und Dokumentation entstehen im Projekt selbst. Kamera-KI und automatischer Greiferwechsel folgen später, werden aber von Anfang an mechanisch/elektrisch vorgesehen.

**Festgelegt mit dem Nutzer:** 6 Achsen · ca. 400–450 mm Reichweite · 1 kg Nutzlast im ganzen Arbeitsraum · Kaufteile wenn machbar < 150 CHF für den Anfang · vorhanden: 3× NEMA 17 (17CS04A-170E), Arduino Uno + CNC-Shield + A4988, Netzteil 12 V / 4 A, Küchenwaage, Kleinteile.

**Massgebende Zahlen:** Untersetzungen, Motoren und Lasten stehen aktuell in `docs/parameter.md` und `docs/lastrechnung.md`; dieses Dokument beschreibt Architektur und Vorgehen.

**Ausgangslage:** Projektordner `C:\Claude\KI-Integrierter Roboter` ist leer, kein Git-Repo. Fusion-360-MCP antwortet (ping OK).

## 2. Zielspezifikation (messbar, wird in Phase 8 geprüft)

| Grösse | Ziel |
|---|---|
| Freiheitsgrade | 6 (Knickarm mit Zentralhand → geschlossene inverse Kinematik) |
| Reichweite Schulter → Flansch | **515 mm** (Oberarm 200, Unterarm **255**, Hand 60; Entscheid Nutzer 22.12.2026, vorher 500 mit Unterarm 240) |
| Nutzlast | **1 kg im ganzen Arbeitsraum** (Entscheid 11.10.2026, durch Lastrechnung bestätigt). Zusätzlich 150 g Reserve am Flansch für Werkzeugwechsler + Kamera |
| Wiederholgenauigkeit | ≤ ±0,5 mm, **unidirektional nach Referenzfahrt, bei gleichbleibender Last**; Wunsch ±0,3 mm |
| Gelenkgeschwindigkeit | J2/J3 ≥ 25°/s, Handachsen ≥ 90°/s (Grenze ist die Momentenkurve der Motoren, nicht die Schrittrate) |
| Grösstes Druckteil | ≤ 240 × 240 × 240 mm |

**Fehlerbudget (aus dem Flanschziel rückwärts gerechnet; 0,1° an 450 mm = 0,8 mm):**
- J1 (keine Schwerkraft-Vorspannung): Umkehrspiel ≤ 0,05° → spielfreie Bauart zwingend.
- J2/J3: durch die Schwerkraft einseitig anliegend (Ausgleichsfeder nur bei Bedarf, siehe 3.8); Umkehrspiel ≤ 0,3° zulässig, dafür Steifigkeit als Messgrösse (Nm/°).
- J4/J5: ≤ 0,15° (wirkt bis zur Greiferspitze, ~140 mm Hebel); J6: ≤ 0,3°.
- Wiederholbarkeit der Referenzsensoren wird separat gemessen – sie begrenzt die Genauigkeit direkt.

## 3. Architekturentscheide

### 3.1 Steuerung – Abweichung vom Wunsch (begründet; neu gewählt am 11.10.2026 wegen der 7. Achse)
- **Anforderung:** Arm und Schiene fahren koordiniert, z. B. bleibt der Greifer an einem Punkt im Raum stehen, während der Arm auf der Schiene fährt. Dafür müssen **alle 7 Achsen synchron von einer Steuerung** interpoliert werden.
- **Was deshalb ausscheidet:** Uno + CNC-Shield (GRBL kann 3 Achsen) und das zuvor geplante Mega-Board mit `grbl-Mega-5X` (höchstens 6 Achsen).
- **Board: BTT Octopus mit STM32F446** (v1.1 oder Pro, ca. 45 CHF): 8 Treibersockel, 8 Endschalter-Eingänge, 24 V. Beim Kauf auf die MCU **F446** achten – die Varianten mit H723 passen nicht zur Firmware. Vor der Bestellung den Schaltplan des v1.1 gegen die Pro-Pinbelegung prüfen.
- **Entscheid 26.11.2026 (Nutzer):** Die Teile werden für den **Standard-BTT-Octopus** geplant. FluidNC auf dem ESP32 war nur für die Tests am J2-Prüfstand und läuft nicht auf dem Octopus. Kabelführung und Steckerkonzept: `docs/kabelkonzept.md`; die Basis muss austauschbar sein (7. Achse später).
- **Nachtrag 27.11.2026:** Für den späteren Kauf ist der **Octopus Pro F446 V1.0** vorgemerkt (CHF 2.32 mehr als das V1.1; passt zur grblHAL-Vorlage `btt_octopus_pro_map.h`). TMC2209 nie auf die Hochspannung stecken. Noch nicht gekauft; J1 wird zuerst mit dem ESP32 (FluidNC) getestet.
- **Firmware: grblHAL mit 7 Achsen** (kann 3–8 Achsen, hat eine Board-Map für den Octopus, unterstützt G93, bis 300 kHz Schrittrate). Bleibt in der GRBL-Welt: `$`-Einstellungen, `$H`, Statusabfrage, Streaming-Protokoll. **Marlin 2.1 (bis 9 Achsen) ist die Rückfallebene.** 7 Achsen unter grblHAL sind im Feld wenig erprobt → früher Machbarkeitstest (Phase 4).
- **Achszuordnung:** J1–J3 = X/Y/Z, J4–J6 = A/B/C, Schiene J0 = U. Die Firmware behandelt alle als reine Einheiten (Grad bzw. mm).
- **Treiber:** 7× TMC2209 im Standalone-Betrieb (UART ist unter grblHAL auf diesem Board ungetestet), 24 V, Kühlkörper + Lüfter.
  - J2, J3, J5 (schwerkraftbelastet): **voller Haltestrom**, Motoren dauernd bestromt (`$1=255`).
  - J0, J1, J4, J6: Stillstandsstrom-Absenkung.
  - Offen: Im Standalone-Betrieb wird die Absenkung über den PDN-Pin je Sockel gewählt; wie das auf dem Octopus per Jumper geht, wird beim Machbarkeitstest geklärt.
- **Greifer-Servo:** Die Board-Map hat keinen Servo-Ausgang. Der Servo läuft deshalb über den **vorhandenen Arduino Uno**, den Python per USB anspricht. Vor jedem Greiferbefehl fragt Python den Status ab und wartet, bis der Planerpuffer leer und die Bewegung beendet ist («Idle») – sonst greift der Arm, während noch Sätze laufen. Alternative: einen freien Pin in der Board-Map umdefinieren.
- **Uno + CNC-Shield + A4988** bleiben im Einsatz: Prüfstand-Steuerung (Phase 2), danach Greifer-Servo und später Greiferwechsel-Station.
- **Aufgabenteilung:** Die Firmware fährt nur Gelenk-Sollwerte synchron. Kinematik, Bahnplanung und später Kamera/KI laufen in **Python auf dem PC**.
- **Koordinierte Bewegung:** Python zerlegt die Fahrt in kurze Stücke, rechnet für jeden Stützpunkt die Gelenkwinkel und sendet Sätze mit allen 7 Achsen; die Firmware interpoliert dazwischen linear und synchron.
  - Für «Greifer steht, Schiene fährt» genügt die vorhandene 6-Achs-Rückwärtskinematik mit einem um den Schienenweg verschobenen Ziel.
  - **Adaptive Stückelung:** Start bei 5 mm Schienenweg, halbieren, bis der Fehler in der Segmentmitte unter 0,05 mm liegt (nötig nahe Singularitäten).
  - **Jeder Satz mit G93** (Zeitvorgabe statt Vorschub), weil der Vorschub bei gemischten Linear- und Drehachsen sonst mehrdeutig ist.
- **Ehrliches Genauigkeitsziel für «Greifer steht»: ±0,5–1 mm.** Das verlangt Absolutgenauigkeit. Der Engpass ist nicht die Stückelung, sondern die Ausrichtung der Schiene (0,1° Richtungsfehler = 1,7 mm über 1000 mm), die Nachgiebigkeit der Antriebe und Fehler in Nullpunkten und Armlängen. Die Schienenrichtung wird deshalb vermessen und in der Software hinterlegt.

### 3.2 Antriebe
**Entscheid des Nutzers vom 11.10.2026: alle Achsen laufen nur über Zahnriemen, kein Seiltrieb.** GT2 (2-mm-Zähne) überall dort, wo die Riemenkraft klein ist; HTD (3- bzw. 5-mm-Zähne, 15 mm breit) in den Stufen mit hoher Kraft. Hintergrund und Zahlen: `docs/reviews/2026-10-11-antrieb-j2-j3.md`.

| Gelenk | Motor | Untersetzung | Stufe 1 | Stufe 2 | Stufe 3 |
|---|---|---|---|---|---|
| J0 Schiene | NEMA 17 (neu) | – | GT2 10 mm, Ritzel 20 Z, offener Riemen | – | – |
| J1 Basis | NEMA 17 (vorhanden) | 20:1 | GT2 10 mm, 20 : 80 | HTD-3M 15 mm, 16 : 80 | – |
| J2 Schulter | NEMA 17 60 mm (neu) | 72:1 | GT2 10 mm, 20 : 72 | HTD-3M 15 mm, 16 : 80 | HTD-5M **25 mm**, 18 : 72 (Entscheid 26.11.2026, Prüfstand: 16 : 64 / 18 : 90) |
| J3 Ellbogen | NEMA 17 (vorhanden), Motor nahe Schulter | 70:1 (Entscheid 26.11.2026) | GT2 10 mm, 20 : 70 | HTD-3M 15 mm, 16 : 80 | HTD-5M 15 mm, 15 : 60 |
| J4 Unterarm-Rolle | NEMA 17 (vorhanden) | 20:1 | GT2 10 mm, 20 : 100 | HTD-3M 15 mm, 16 : 64 | – |
| J5 Hand-Nicken | NEMA 17 34 mm (neu), im Unterarm | 18,75:1 | GT2 10 mm, 16 : 80 | HTD-3M 15 mm, 16 : 60 | – |
| J6 Flansch-Rolle | NEMA 14 (neu) | 8:1 | GT2 10 mm, 16 : 40 | GT2 10 mm, 16 : 50 | – |

- **Regel:** zulässige Riemenkraft GT2 10 mm ca. 44 N, HTD-3M 15 mm ca. 168 N, HTD-5M 15 mm ca. 268 N (Herstellertabelle, vom Gutachter nur teilweise gegengeprüft). Die letzte Stufe jedes Gelenks trägt das volle Gelenkmoment; deshalb reicht GT2 dort nur an J6 und an der Schiene.
- **J2 und J3** sind vom Gutachter durchgerechnet. **J1, J4, J5 und J6 sind eine eigene Auslegung nach derselben Regel und noch nicht begutachtet**; sie werden mit dem CAD der jeweiligen Baugruppe geprüft.
- **Trumkräfte J2:** Stufe 1: 26 N dauernd / 46 N Spitze; Stufe 2: 77 / 138 N; Stufe 3: 164 / 294 N. Stufe 3 ist in der Spitze leicht überlastet (Faktor 1,1) → falls der Prüfstand das bestätigt, 25 mm Breite.
- **Änderung 26.11.2026 (Gestaltung, Entscheid des Nutzers):** Endstufe J2 5M 18 : 72 statt 18 : 90 (Scheibe Ø 115 statt 143, damit die Schulter schlank wird), Stufe 2 dafür 3M 16 : 80; Untersetzung bleibt 72:1. Gerechnet: Trumkraft Stufe 3 steigt um Faktor 1,25 auf ca. 205 N dauernd / 368 N Spitze; 5M 25 mm trägt ca. 447 N (268 N × 25/15) → Reserve 1,2. Stufe 2 unverändert 77 / 138 N (Moment und Radius steigen beide um 1,25). Steifigkeit der Endstufe ∝ r² × Breite: 57,3² × 25 ≈ 82 000 gegen 71,6² × 15 ≈ 77 000 → etwa gleich (Schätzung, nicht gemessen). Verworfen: 5M 15 : 60 (Ø 95): Riemen in der Spitze am Limit, Endstufe ca. 25 % weicher.
- **Bauweise:** Kleine Scheiben (16–20 Zähne) sind gekaufte Aluscheiben, grosse werden gedruckt (PETG). Zwischenwellen 8 mm Stahl in 608-Lagern. Ob Zwischenstufen als ein Druckteil (grosses Rad + kleines Ritzel) auf fester Achse laufen oder auf mitdrehenden Wellen sitzen, entscheidet das CAD.
- **Erwartete Schwächen gegenüber einem spielfreien Antrieb** (Schätzung des Gutachters, der Prüfstand misst nach): 0,05–0,15° Umkehrspiel in der HTD-Endstufe (0,4–1,2 mm am Flansch) und 30–100 Nm/° Steifigkeit. J2 schwenkt über die Senkrechte, dort wechselt das Schwerkraftmoment das Vorzeichen und das Spiel wirkt voll.
- **Verworfen:** «alles GT2» auch in der Endstufe (3/10, Riemen 3- bis 6-fach überlastet); Seiltrieb (7/10, vom Nutzer nicht gewünscht); gedrucktes Zykloidgetriebe (nur letzte Rückfallebene).
- **Prüfstand:** das Schultergelenk J2 in Originalgrösse (siehe Phase 2).
- **Lastrechnung:** siehe `docs/lastrechnung.md` (1 kg ausgestreckt: Schulter 11,8 Nm, Sicherheit 1,8 bei vorsichtigem Wirkungsgrad 0,65 für drei Riemenstufen). Gerechnet wird mit dem **nutzbaren Moment bei Betriebsdrehzahl** (ca. 70 % des Haltemoments, gültig bis ca. 300–500 U/min), nicht mit dem Haltemoment. An J2 ergibt das rund 33°/s; die Schrittrate ist nicht der Engpass.
- Die Motoren werden als erster Schritt von Phase 2 **vermessen** (`docs/motorvermessung.md`: Länge, Wicklungswiderstand, Haltemoment mit Hebel + Waage, Drehzahltest an 24 V); danach wird die Tabelle fixiert.

### 3.3 Lagerung und Struktur
- **J1: zwei gekaufte Dünnringlager (6810/6813, je ~3–5 CHF)** mit ≥ 40 mm Abstand, vorgespannt, Hohlwelle für Kabel. (Gedrucktes Kugellager nur als Experiment auf dem Prüfstand – Kippspiel an J1 wirkt mit vollem Hebel.)
- J2–J6: Standard-Rillenkugellager paarweise vorgespannt.
- Tragstruktur als geschlossene Schalen; **Verkleidung als separate, geclipste/verschraubte Deckel**.
- M3/M4 + Einschmelzgewinde, Passstifte für Wiederholbarkeit.
- **Materialwahl (PETG vom Nutzer freigegeben):** PLA bleibt Standard für Tragschalen und Verkleidung (steifer). **PETG für wärme- und kriechkritische Teile:** Motorplatten, Spannelemente, Teile direkt am Motor. Bei Getriebeteilen (Riemenscheiben) entscheidet der Prüfstand zwischen PLA und PETG. Belüftete Motorräume.
- Kabelführung ist Teil der Tragstruktur-Konstruktion (Hohlwellen-Durchmesser, Verdrehwinkel), nicht Nacharbeit.

### 3.4 Sicherheit
- Not-Aus-Taster, der die Motorspannung trennt **und der Firmware ein Signal gibt** (sonst rechnet sie mit einer verlorenen Position weiter); Sicherung; Zugentlastungen.
- Schiene: Endschalter an beiden Enden als harte Grenze.
- **Stromausfall:** Arm ist rückdrehbar. Wie schnell er ohne Strom sinkt, misst der Prüfstand J2 (Rücklauftest). Fällt er unkontrolliert, kommt die Ausgleichsfeder (3.8); sonst genügen eine definierte Parkposition und das Abschalten nur in Parkposition.
- Mechanische Endanschläge an jeder Achse + Soft-Limits in der Firmware; Quetschstellen in der Verkleidung vermeiden.

### 3.5 Vorbereitung für später (nur vorsehen)
- **Werkzeugflansch ISO 9409-1-31,5-4-M5** → Schnittstelle für Greiferwechsler (kinematische Kupplung + Magnete + Pogo-Pins).
- Kabelkanal bis zum Flansch (≥ 6 Adern + USB), Kamera-Schraubpunkte am Handgelenk.
- Erster Greifer: Servo-Parallelgreifer am ISO-Flansch (5-V-Wandler vorgesehen).

### 3.6 Software
Python-Paket: Vorwärts-/Rückwärtskinematik (analytisch), Arbeitsraum- und Momentensimulation, Stückelung koordinierter 7-Achs-Bewegungen, G-Code-Streaming, Jog-Oberfläche, Teach-&-Playback, Kalibrierung. Später: OpenCV, Hand-Auge-Kalibrierung, KI-Aufgabenplanung.

### 3.7 Schiene J0 (ergänzt 11.10.2026, Bau als Stufe C)

**Stand 22.12.2026:** konstruiert, massgebend ist [schiene-j0.md](schiene-j0.md): Holzbrett statt Aluprofile, MGN12 1200 mm, NEMA 23 mit HTD-3M 15 mm für 1 m/s. Die folgenden Punkte sind der frühere Plan.

Der ganze Roboter steht auf einem Schlitten, der ihn auf einer Schiene verfährt. Übersicht: `docs/bilder/uebersicht.png`.

- **Verfahrweg ca. 1000 mm**, Schiene rund 1250 mm lang.
- **Führung:** zwei parallele Linearführungen (MGN12) auf Aluprofilen, Spurweite ≥ 150 mm. Zwei Führungen sind nötig, weil der ausgestreckte Arm mit 1 kg ein Kippmoment von rund 12 Nm auf den Schlitten bringt.
- **Antrieb:** NEMA 17 (ein vierter 40-mm-Motor, neu) mit offenem GT2-Riemen 10 mm; Kabel in einer Schleppkette.
- **Steuerung:** als siebte Achse (U) auf demselben Board wie der Arm, voll synchron (siehe 3.1). Der separate Uno für die Schiene entfällt.
- **Kalibrierung:** Richtung der Schiene im Koordinatensystem des Arms messen und in der Software hinterlegen; Referenzfahrt-Reihenfolge für alle 7 Achsen festlegen.
- **Jetzt schon vorgesehen:** Die Basis bekommt ein Lochbild für den Schlitten (4× M5 auf 120 × 120 mm), damit die Schiene später ohne Umbau darunterkommt. Bis dahin wird die Basis mit denselben Löchern auf eine Platte geschraubt.
- **Offen für Stufe C:** Führungen und Profile mit 1250 mm Länge sind auf AliExpress teuer im Versand oder gar nicht lieferbar; evtl. Profile lokal beziehen oder die Schiene aus zwei Stücken stossen. Genauigkeit der Schiene (Ziel ≤ ±0,1 mm) und ebene Unterlage.

### 3.8 Ausgleichsfeder J2 – nur bei Bedarf (Entscheid 14.10.2026)

**Grundsatz:** Der Arm wird **ohne Feder** gebaut. Die Feder kommt nur, wenn Messungen zeigen, dass es ohne sie knapp wird. Sie macht die Schulter grösser und komplexer (lange Zugfeder, 70–110 N zusätzlich auf die Schulterlager, gespannte Feder bei der Montage).

**Die Feder wird eingebaut, wenn mindestens einer dieser Punkte eintritt:**

| Kriterium | gemessen in | Grenze |
|---|---|---|
| Sicherheit J2 mit gemessenem Motormoment | Motorvermessung (`docs/motorvermessung.md`) + Lastrechnung | < 1,5 |
| Winkeldrift im 24-h-Haltetest unter 11 Nm (Kriechen) | Prüfstand J2 | > 0,1° |
| Motor J2 wird beim Dauerhalten zu warm | Prüfstand J2 | Gehäuse > 70 °C |
| Riemenstufe 3 springt über oder rutscht | Prüfstand J2 | einmal |
| Arm fällt ohne Strom unkontrolliert | Prüfstand J2, Rücklauftest | Hebel fällt aus der Waagrechten bis zum Anschlag |

**Stand der Kriterien nach dem Prüfstand (25.11.2026):**

| Kriterium | Ergebnis |
|---|---|
| Rücklauf ohne Strom | **eingetreten**: bei 1,9 Nm bleibt der Hebel stehen (max. 1 mm), bei 11,4 Nm fällt er sofort auf die Querstrebe. Die Schwelle dazwischen ist nicht gemessen. |
| Kriechen | nicht eingetreten: 60 min bei 11,4 Nm, Drift 0,06°, Rest −3 Striche (Haltetest bewusst auf 60 min gekürzt, Hobbyarm) |
| Motor zu warm | nicht eingetreten: Motor nach 15 min unter Last nicht warm |
| Riemenstufe 3 springt | nicht eingetreten |
| Sicherheit J2 mit gemessenem Motormoment | noch offen (Motorvermessung) |

**Entscheid zum Rücklauf (25.11.2026, nach Gutachten Runde 1):** Gemessen: 1,9 Nm hält, 3,56 kg (6,6 Nm, das ist der gestreckte leere Arm ohne Feder) und 11,4 Nm fallen in unter 1 s. Die Haltegrenze des stromlosen Antriebs liegt damit **zwischen 1,9 und 6,6 Nm**. Mit Teilausgleich trägt J2 gestreckt leer 2,6 Nm (liegt im unbekannten Bereich, ob er hält, ist offen) und gestreckt mit 1 kg 7,8 Nm (über 6,6 Nm, fällt sicher). **Die Feder allein deckt den Stromausfall mit Last also nie ab.** Das Kriterium «Arm fällt ohne Strom» ist eingetreten; der Entscheid fällt zugunsten von Parkposition und Haltebremse (3.9). Die Feder bleibt eine Option zur Entlastung von Motor und Bremse und für mehr Nutzlast (ca. 0,8 kg bei gestrecktem Arm: 4 Nm / (9,81 × 0,53 m), Lastschwerpunkt 530 mm; nicht im Massenmodell gerechnet).

**Gate-Kriterium Steifigkeit nicht erfüllt:** Gate Phase 2 verlangt Steifigkeit J2 ≥ 30 Nm/° (Abschnitt 5, Punkt 2). Gemessen sind ca. 17 bis 18 Nm/°, nach 60 min Dauerlast ca. 15 Nm/°. Folge: Eine Momentenänderung von 5 Nm an J2 gibt ca. 0,29° statt 0,17° bei 30 Nm/°, am Flansch bei 530 mm ca. 2,7 mm statt 1,5 mm (gerechnet, lastabhängig und wiederholbar). Das Gate ist damit **offen**: Entscheidung zwischen Verbessern (Riemen, Scheiben, mehr Wände), Software-Ausgleich des lastabhängigen Durchhangs und Kamera (beides noch nicht ausgearbeitet, Abschnitt 5 Punkt 11) oder Nutzlast senken.

**Falls nötig, so ausgelegt** (Zahlen aus dem Massenmodell, Stand 14.10.2026):

- **Teilausgleich, rund 4 Nm × sin(J2).** Ein voller Ausgleich (6,6 Nm) würde den gebeugten Arm nach oben drücken. Das Moment wechselte dann das Vorzeichen, und das Getriebespiel wirkte voll.
- **Wirkung:** gestreckt mit 1 kg 11,8 → 7,8 Nm; gestreckt leer 6,6 → 2,6 Nm; Ellbogen 90° leer 4,4 → 0,4 Nm (bleibt positiv).
- **Grobe Federdaten:** Anlenkpunkte je 50–80 mm von der Achse, Federrate 0,6–1,6 N/mm, Kraft bis 70–110 N, Federweg 70–110 mm.
- Die Feder greift an der Basis und am Oberarm an. Die Z90 und der Riemen werden dabei entlastet, die Schulterlager zusätzlich belastet.

**Vorsorge ohne Mehraufwand:** Beim CAD der Schulter wird ein Bauraum für die Feder freigehalten, **wenn das nichts kostet**. Es wird nicht konstruiert und nichts bestellt, bevor ein Kriterium eintritt.

### 3.9 Stromausfall: Parkposition, Haltebremse, Dämpfung (Entscheid 25.11.2026)

**Anlass:** Rücklauftest J2 (`docs/messprotokoll-j2.md`, Test 5): Haltegrenze des stromlosen Antriebs zwischen 1,9 und 6,6 Nm; bei 6,6 Nm und 11,4 Nm fällt der Hebel in unter 1 s auf den Anschlag. Gewählt werden drei Massnahmen, die sich ergänzen. Die Ausgleichsfeder (3.8) deckt den Stromausfall mit Last allein nie ab (7,8 Nm gegen eine Haltegrenze unter 6,6 Nm) und bleibt eine Option zur Entlastung.

**Grenzen der Messung:** Die Messung lief mit `$MD` (Treiber aus), nicht mit gezogenem Netzteil. Bei echtem Netzausfall können die Treiberausgänge anders wirken (Dämpfung durch Dioden im Treiber). Einmal mit abgeschaltetem Netzteil wiederholen (Fangschnur, 1 kg), vor einer endgültigen Entscheidung. Das Eigengewicht des Hebels (0,1 bis 0,15 Nm) ist in den Momenten nicht abgezogen (Abweichung ca. 2 bis 8 %, bei 1,9 Nm am grössten). Motortyp am Prüfstand: 17HS24-2104S (NEMA 17, 60 mm, 0,76 Nm bei 2,1 A, Einzelwelle, `docs/grbl-j2.md`); der Treiber stand dabei auf ca. 0,9 A.

**A. Parkposition (Regel und Firmware, kostet nichts).**
- Der Arm wird nur in der Parkposition abgeschaltet: Hebel liegt auf einem Anschlag, trägt kein Moment.
- Firmware: Befehl «Park» fährt langsam in die Parkposition, erst danach darf Motor aus ($MD) bzw. das Netzteil aus. Beim Lagern gilt dasselbe.
- Grenze: Bei Not-Aus oder Stromausfall mitten in der Bewegung hilft die Regel nicht. Dafür B und C.

**B. Haltebremse an J2 (stromlos geschlossen).**
- Auslegung: Moment am Motor = Moment am Gelenk / 72. Ohne Feder 11,8 Nm / 72 = **0,16 Nm** (ohne Wirkungsgrad), mit Teilausgleich 7,8 Nm / 72 = 0,11 Nm. Eine Bremse mit **0,25 Nm** Haltemoment gibt damit ca. 1,5-fache Sicherheit ohne Feder (ca. 2,3-fach mit Feder). Rechnung grob, Wirkungsgrad der Stufen nicht berücksichtigt. Das ist für das Halten konservativ: Beim Rückdrehen kommt am Motor nur Moment × Wirkungsgrad / Untersetzung an (bei 0,65 etwa 0,11 statt 0,16 Nm). Nicht abgedeckt ist die dynamische Last (Bremsen bei Not-Aus mit Restgeschwindigkeit). Das Haltemoment 0,25 Nm ist eine Annahme aus Produktseiten, ohne Datenblatt; am gekauften Teil nachmessen.
- Bauart: Schrittmotor NEMA 17 mit stromlos haltender Bremse an der hinteren Welle (24 V, kleiner Strom), geschaltet über einen MOSFET mit Freilaufdiode, Signal von der Steuerung und vom Not-Aus (Bremse fällt ein, wenn die Spannung weg ist).
- Preis (Websuche, nicht geprüft, Stand 25.11.2026): Motor mit Bremse ca. USD 47 bis 60, einzeln. Ob ein solcher Motor in die J2-Halterung passt (Länge, Wellenende hinten) und ob der Motor bisher eine hintere Welle hat, ist **nicht geprüft**. Nichts bestellen vor dem Phase-2-Gate.
- **Nicht jedes Gelenk braucht eine Bremse.** J1 trägt keine Schwerkraft. Die vorhandenen Motoren 17CS04A-170E (J1, J3, J4) haben keine hintere Welle, ein Nachrüsten ist nicht sinnvoll; eine Wellenverlängerung mit Einzelbremse kostet gleich viel wie ein Motor mit Bremse und belastet Welle und Lager (nicht geprüft). Darum: Motor mit Bremse **nur dort, wo nötig**, der vorhandene Motor bleibt als Reserve.
- **Moment je Gelenk bei 1 kg ausgestreckt** (`docs/lastrechnung.md`) und Moment am Motor (geteilt durch die Untersetzung, ohne Wirkungsgrad): J2 11,76 Nm / 72 = 0,16 Nm; **J3 5,42 Nm / 70 = 0,08 Nm**; J4 1,66 Nm / 20 = 0,08 Nm; J5 1,68 Nm / 18,75 = 0,09 Nm; J6 0,29 Nm / 8 = 0,04 Nm. Bremse 0,25 Nm genügt damit bei jedem Gelenk, bei J2 knapp (1,5-fach).
- **Hochrechnung der Haltegrenze (Annahme: sie liegt im Motor, nicht im Riemen):** Gemessen an J2 (Untersetzung 72) zwischen 1,9 und 6,6 Nm am Gelenk, also 0,03 bis 0,09 Nm am Motor. Dasselbe am Motor ergibt an J3 (70:1) 1,8 bis 6,4 Nm gegen 5,42 Nm Last, an J4 (20:1) 0,5 bis 1,8 Nm gegen 1,66 Nm, an J5 (18,75:1) 0,5 bis 1,7 Nm gegen 1,68 Nm. **J3 liegt mit 1 kg ausgestreckt im Unsicherheitsbereich, J4 und J5 an der Grenze.** Das ist eine Rechnung aus einer einzigen Messung, nicht gemessen; bei den anderen Motoren (Reibung, Riemen) kann die Grenze anders liegen. Am Prüfstand sass ein 60-mm-Motor mit 0,75 Nm, die Motoren an J1, J3 und J4 sind 40 mm lang mit 0,42 Nm (Datenblatt). Rast- und Lagerreibung sind dort vermutlich kleiner, **die Hochrechnung auf J3 bis J5 ist darum nicht übertragbar** und wird nur als Warnzeichen geführt (eher fällt es dort früher). Für J3 gilt: Rücklauftest direkt am J3 (am gebauten Arm oder an einem Hebel mit dem 17CS04A-170E), Bremse für J3 erst danach entscheiden.
- **Vorschlag:** Bremse an J2. J3 vorbereiten (Bauraum hinter dem Motor frei halten), bestellen erst nach einem Rücklauftest an J3 (die Hochrechnung allein genügt nicht). J4/J5 nach dem Bau am Arm prüfen, J1 und J6 keine.
- Die Bremse ist eine Haltebremse, keine Betriebsbremse: nur bei Stillstand oder Notfall einfallen lassen.

**Bremszustand je Betriebszustand (Entwurf):**

| Zustand | Bremse | Bemerkung |
|---|---|---|
| Betrieb, Bewegung | offen (bestromt) | Firmware öffnet vor dem ersten Schritt, wartet kurz (Zeit aus Datenblatt) |
| Pause, Motor bestromt | offen oder geschlossen | geschlossen spart Motorstrom und Wärme |
| Stromausfall, Not-Aus | geschlossen (fällt ein) | bremst mit Restgeschwindigkeit, Aufprall siehe C; Bremse dafür nicht ausgelegt, nur Halten |
| Referenzieren | offen | Arm muss frei fahren |
| Montage, Handverstellen | von Hand zu lösen (Hebel oder Netzteil mit Schalter nur für die Bremse) | beim Kauf prüfen, ob die Bremse einen Handlüfthebel hat; Stromaufnahme (24 V) beziffern. Arm vorher abstützen oder in Parkposition bringen, sonst fällt er beim Lösen |

**Alternativen für knappes Budget, kurz bewertet (ungeprüft):** mechanische Sperre (Stift oder Sperrklinke in Scheibe) hält nur an festen Stellen, nicht stufenlos; Gegengewicht statt Feder kostet nur Masse, macht den Arm schwerer und verlängert den Hebel; Getriebeänderung (mehr Untersetzung) erhöht das Haltemoment am Gelenk, verlangsamt aber den Arm; Bremse auf der letzten Stufe braucht ein grosses Moment und Platz; Schneckentrieb ist selbsthemmend, aber mit Zahnriemen nicht vereinbar. Diese Alternativen werden erst geprüft, wenn eine Bremse am Motor nicht passt.

**C. Dämpfung am Anschlag (Aufprall).**
- Weicher Anschlag an Parkposition und an den Endanschlägen (TPU oder Gummi, ca. 3 bis 5 mm), damit ein Fall den Hebel und die Querstrebe schont. Aufprallenergie des Armes im Fall ist noch nicht gerechnet (die 1,85 J der Prüfstand-Lastrechnung gelten nur für den Prüfstand).
- Sehr günstig, zuerst als Testteil drucken.

**Reihenfolge:** A zuerst (Software und Regel), C parallel (billig), B vor dem Konstruieren der Schulter entscheiden, weil sie den Motor und die Halterung ändert.

## 4. Kosten Kaufteile (AliExpress, ehrlich gerechnet)

Der Arm wird in Ausbaustufen gebaut. Das ursprüngliche Startbudget von 150 CHF reicht nach den Erweiterungen (1 kg aussen, 7 synchrone Achsen) nur noch für die erste Bestellung (Prüfstand, ca. 95 CHF):

| Stufe | Inhalt | CHF |
|---|---|---|
| **A – Prüfstand + J1–J3** | Board (BTT Octopus), 3× TMC2209 + Kühlung, Lager, Riemen/Scheiben, Feder (nur bei Bedarf, 3.8), Schrauben/Einsätze, Endschalter, Not-Aus, Kabel, dazu J2-Motor, 24-V-Netzteil, Messuhr, Thermometer (Details: `docs/bom.md`) | **~200** |
| **B – Hand J4–J6 + Greifer** | 2 Motoren, Lager, Riemen/Scheiben, Servo, 5-V-Wandler, Kabel | **~65** |
| Reserve 15 % | | ~40 |
| **Arm gesamt realistisch** | | **~310** |
| **C – Schiene 1000 mm** (später) | 2 Linearführungen, Aluprofile, Motor, Riemen, Schleppkette, Endschalter | **~100–120** |

Mit Schiene rund 425 CHF. Alle Preise sind Schätzungen. Filament: ca. 2–2,5 kg PLA + ca. 0,5 kg PETG.

## 5. Vorgehen in Phasen (jede endet mit einem Gate)

0. **Projektgerüst** – Ordner, lokales Git-Repo, `README.md`, Anforderungen, Parameterliste. Das Projekt läuft vollständig lokal (Entscheid vom 11.10.2026: keine Cloud-Sitzung, kein GitHub-Repo).
1. **Detailkonzept** (abgeschlossen, Gutachten 8/10) – Python-Kinematik mit Arbeitsraum- und Momentensimulation (bestätigt Armlängen und Untersetzungen **vor** dem CAD); definitive BOM Stufe A mit AliExpress-Suchbegriffen. *Gate: Agent-Review.*
2. **Getriebe-Prüfstand (Risiko zuerst)** – erster Schritt: Haltemoment der vorhandenen Motoren mit gedrucktem Hebel und Waage messen (`docs/motorvermessung.md`) und die Lastrechnung damit bestätigen. Dann das J2-Modul (drei Riemenstufen) in Fusion konstruieren, drucken und mit Uno + CNC-Shield antreiben. *Gate mit Grenzwerten:* Umkehrspiel gemäss Fehlerbudget (unbelastet und unter ±2 Nm Wechsellast); Steifigkeit J2 ≥ 30 Nm/°; 24-h-Haltetest unter 11 Nm (am 25.11.2026 für den Hobbyarm auf 60 min gekürzt, siehe `docs/messprotokoll-j2.md`) mit Winkeldrift ≤ 0,1° (Kriechen der Lagersitze, Riemenspannung); Spiel nach 10 000 Zyklen; Erwärmung. Besteht das Modul, wird es Standard für J2 und (kleiner) J3; sonst wird die Endstufe verbreitert oder die Nutzlast gesenkt.
2b. **Machbarkeitstest Steuerung** – sobald das Board da ist, ohne Mechanik: grblHAL mit 7 Achsen, 7 Treiber, die vorhandenen Motoren reihum umgesteckt, Streaming mit G93 aus Python, Not-Aus-Signal, Servo-Weg (Prüfpunkte in `docs/verdrahtung.md`). **Abbruchkriterium:** Lässt sich grblHAL nicht mit 7 Achsen kompilieren und flashen, oder fahren nicht alle 7 Achsen in einem Satz synchron, wird auf Marlin gewechselt.
3. **CAD Stufe A:** Kaufteil-Dummys → Basis/J1 → Schulter/J2 → Oberarm/J3, inkl. Kabelführung, Endanschlägen, Sensoren. Pro Baugruppe Interferenz-/Druckbarkeitsprüfung + Agent-Review.
4. **Bau Stufe A** – drucken, montieren, Board + Firmware in Betrieb nehmen (inkl. Not-Aus, Referenzfahrt), mit Testgewicht anstelle der Hand prüfen (Genauigkeit, Haltetest).
5. **CAD + Bau Stufe B:** Unterarm/J4 → Handgelenk J5/J6 → Flansch → Greifer.
6. **Verkleidung und Elektronikgehäuse.**
7. **Elektronik & Firmware komplett** – Verdrahtungsplan, grblHAL mit 7 Achsen, Referenzfahrt, Soft-Limits, Not-Aus.
8. **Software & Kalibrierung** – Jog-UI, Wiederholgenauigkeit messen, Abgleich mit Abschnitt 2.
9. **Dokumentation finalisieren** – Bauanleitung mit Renderings/Explosionsbildern, BOM, Verdrahtung, Inbetriebnahme, Fehlersuche.
10. **Stufe C: Schiene J0** – Schlitten, Führungen, Riemenantrieb, siebte Achse am Board, Kalibrierung der Schienenrichtung, koordinierte Bewegungen in der Python-Software.
11. **Später:** Kamera-KI, Greiferwechsler, evtl. Closed-Loop-Motoren.

Die Dokumentation wächst in jeder Phase mit.

## 6. Prüfverfahren (Regel des Nutzers)
Jede zu prüfende Idee/Baugruppe geht an einen **unabhängigen Agenten**: Note 1–10 (0–4 unbrauchbar · 5–7 gut mit Verbesserungspotenzial · 8–10 nahezu perfekt). **Maximal 3 Runden pro Aufgabe**, danach bleibt der Stand. Protokoll in `docs/reviews/`.

## 7. Fusion-360-Arbeitsweise
- Ein Bauteil = eine Komponente, klare Namen (`J2_Gehaeuse_A`). Masse als Benutzerparameter (`create_parameter`) oder – wie beim J2-Prüfstand – als Konstanten in einem Skript unter `cad/skripte/`, das die Baugruppe in Fusion neu aufbaut.
- MCP-Einheit: **cm**. Eine Operation pro Aufruf, Ergebnis prüfen.
- Kontrolle: `check_interference`, `create_section_analysis`, `get_physical_properties` (Massen → Lastrechnung nachführen), `add_joint` für Bewegungsprüfung.
- Ausgabe: `export_stl`/`export_step` je Teil, `render_view`/`export_view_sheet` für Anleitungsbilder.
- Drucktoleranzen als Parameter (Lagersitz, Passung, Einschmelzgewinde) – nach einem Toleranz-Testdruck kalibrieren.

## 8. Projektstruktur (wird angelegt)
```
README.md
docs/        anforderungen.md, konzept.md, lastrechnung.md, bom.md, sicherheit.md,
             bauanleitung/ (Schritte + Bilder), verdrahtung.md, reviews/
cad/         export/stl, export/step, renders/
firmware/    grblHAL-Konfiguration
software/    Python-Paket (Kinematik, Simulation, Steuerung, UI), tests/
```

## 9. Verifikation
- Simulation (Phase 1): Momente aller Gelenke über den Arbeitsraum < verfügbares Moment mit Sicherheit ≥ 1,5.
- Prüfstand: Messwerte gegen Fehlerbudget Abschnitt 2.
- CAD: keine Interferenzen über den Gelenkbereich, Teile im Bauraum, Fusion-Massen bestätigen die Lastrechnung.
- Software: Unit-Tests FK→IK→FK.
- Gesamt: Referenzfahrt-Wiederholbarkeit; 50× Punkt anfahren mit Messuhr; 1 kg ausgestreckt 30 min halten (Erwärmung, Kriechen); Not-Aus- und Stromausfalltest.

## 10. Hauptrisiken
- Getriebespiel/-verschleiss → Prüfstand mit Gate in Phase 2, bevor der Arm konstruiert wird.
- PLA-Kriechen, Motorwärme → PETG-Motorplatten, Lüftung, 24-h-Haltetest; Federausgleich als Reserve (3.8).
- Schrittverlust (offener Regelkreis) → Sicherheit ≥ 1,8 an allen Gelenken (vorsichtig gerechnet), Referenzfahrt, späterer Closed-Loop-Pfad.
- Budget: Arm rund 310 CHF, mit Schiene rund 425 CHF statt der anfangs gewünschten 150 → Ausbaustufen, erste Bestellung ca. 95 CHF.
- Riemenantrieb an J2/J3: Umkehrspiel und Nachgiebigkeit der HTD-Endstufe sind nur geschätzt; drei Stufen brauchen Platz (ca. 60–70 mm Breite) → Prüfstand misst beides, bevor der Arm konstruiert wird.
- Motormomente der vorhandenen Motoren sind noch Annahmen → Messung als erster Schritt von Phase 2; J3 ist am empfindlichsten.
