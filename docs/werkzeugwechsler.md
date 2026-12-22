# Werkzeugflansch: Greiferwechsler und Kamerahalter

Stand 04.11.2026 (nach Gutachten, Runde 2), **Entwurf («nur vorsehen», `docs/konzept.md` 3.5)**. CAD: `cad/skripte/werkzeugflansch.py`, STL: `cad/export/stl/Werkzeugwechsler/`, Stückliste: [stuecklisten/werkzeugwechsler.md](stuecklisten/werkzeugwechsler.md), Gutachten: [reviews/2026-11-04-werkzeugwechsler.md](reviews/2026-11-04-werkzeugwechsler.md). Nichts ist gedruckt oder erprobt. Das Handgelenk ist noch nicht konstruiert; ob die Teile dort Platz haben, ist offen. Es gibt noch keine Bilder (Fusion hatte beim Bauen keinen aktiven Viewport).

**Ungeprüft (Netzsuche ergab keine Masse):** ISO 9409-1-31,5-4-M5 (verwendet sind nur der Lochkreis 31,5 mm und 4 × M5 aus `docs/parameter.md`; Zentriermass und Aussendurchmesser fehlen), Magnet Ø 6 × 3 mm (vorhanden), Stahlkugel Ø 6 mm, Pogo-Pins (Bohrung Ø 1,7 mm), Kameramodul (Lochbild 21 × 12,5 mm). Alle sind Startwerte; vor dem Druck am gelieferten Teil nachmessen.

**Entscheid 26.11.2026 (Nutzer):** mechanische Verriegelung mit Servo-Riegel (Magnete nur zum Zentrieren und Vorspannen) und Werkzeugerkennung über einen Codierwiderstand auf zwei Kontakten; Servo-Strom erst nach Erkennung und geschlossenem Riegel. Kein Kabel über die Trennstelle. Anforderungen in `docs/design-vorgabe.md`, Abschnitt Werkzeugwechsler.

## Pflichtenheft für die Hand (22.12.2026, alle Vorgaben des Nutzers gesammelt)

| Vorgabe | Quelle | Folge für die Hand |
|---|---|---|
| Werkzeug automatisch wechseln, kein Kabel wird mitgerissen | 25./26.11.2026 | Leitungen enden fest auf der Roboterseite |
| Mechanische Verriegelung mit kleinem Servo auf der Roboterseite, Endlage gemeldet | 26.11.2026 | Platz für Servo, Riegel und Schalter in der Hand |
| Magnete nur zum Zentrieren (Ø 6 × 3 vorhanden, am 25.11.2026 ca. 120 Stück) | 25./26.11.2026 | bleiben auf r = 27 mm |
| Werkzeugerkennung über Codierwiderstand; 5 V erst bei gültigem Werkzeug **und** geschlossenem Riegel | 26.11.2026 | 6 Federkontakte: 5 V, Masse, Signal, ID, 2 Reserve |
| Waage: **in der Werkzeugablage**, nicht mehr im Arm (Entscheid Nutzer, ersetzt 12.12.2026) | 22.12.2026 | Der Arm legt das Teil zum Wiegen kurz ab; Wägezelle zusammen mit der Ablage bei der Schiene J0 bauen |
| Kamera mit eigenem Kabel, nicht über den Wechsler | 26.11.2026 | Befestigung und Kabelweg an der Hand |
| Flansch: Lochkreis 31,5 mm, 4 × M5 | `parameter.md` | Schnittstelle bleibt |
| Hand und Platz für den Greifer dürfen etwas grösser werden, solange die Form zum Arm passt | 22.12.2026 | Spielraum für Antrieb J6, Riegel und Waage |
| Werkzeugablage am Schienenende, Greiferständer | 26.11./06.12.2026 | bei der Schiene J0 vorsehen |

**Erhalten bleiben muss:** Der Gabelgreifer (`cad/skripte/gabelgreifer.py`) passt auf `WF_Werkzeug` (4 × M3 auf r = 16 mm); die App rechnet mit 16,4 mm Wechslerhöhe.

**Schwenk J5 mit ganzem Wechsler (gerechnet, Unterarm 255 mm, Motor J5 mittig bei 201,5 mm):** in Fusion geprüft (`unterarm_j5_bauraum.py` V2, Platzhalter), frei bis ±110°, bei 112° trifft der Flansch die Gabelplatte. Zeigt die Kamera (dreht mit J6) zur Radseite, ist auf einer Seite schon bei 102° Schluss: in der Steuerung sperren oder Kamera anders setzen.

**Platz in der Hand (gerechnet 22.12.2026, noch nicht in Fusion):** Der Motor J6 (NEMA 14, bis 34 mm lang) passt mitten auf die J5-Achse, frei bis über ±110°. Zwei Riemenstufen mit Zwischenwelle neben dem Motor passen **nicht**: J5 käme auf einer Seite nur bis 70–82°. Offen: anderer Antrieb J6 (Getriebemotor oder Riemen weiter vorn beim Flansch), Servo, Riegel, Wägezelle.

**Antrieb J6, Vergleich 22.12.2026 (gerechnet im Schnitt, **Entscheid Nutzer: Variante A, Motor oben**, dazu sucht ein zweiter Agent nach einer Lösung mit vollem Schwenk auf beiden Seiten):**

| Variante | J5 zur Motorseite | J5 Gegenseite | Sicherheit J6 / J2 bei 1 kg | Spiel | Kosten |
|---|---|---|---|---|---|
| A: ein Riemen GT2 16:80 (Räder und Riemen 180 wie J5), NEMA 14 mit 18 Ncm neben der Achse, Hand 70 mm | ca. 68° | 110° | 2,0 / 1,36 | klein | nur der geplante NEMA 14 |
| A2: gleich, Hand 60 mm | ca. 53° | 110° | 2,0 / 1,37 | klein | wie A |
| B: NEMA 14 mit Planetengetriebe 5:1 in der Achse, Hand ca. 60 mm | 110° | 110° | noch zu rechnen | 1° und mehr laut Händler (Ziel 0,3°) | ca. 35 USD ohne Versand |

**Verbessert nach der Alternativensuche (22.12.2026):** NEMA 14 mit nur 26 mm Länge (14 Ncm, z. B. 14HS10-0404S, ca. 9 USD) und Hand 75 mm. In Fusion geprüft (`cad/skripte/hand_j6_bauraum.py`): nach unten frei bis über 110°, nach oben frei bis **88°** mit Verkleidung (90° ohne), dort trifft der Motor J6 den Motor J5. Reserve bei 1 kg: J6 1,53, J5 1,51, J2 1,36, alles knapp; Drehmomentkurve des Motors vor dem Kauf ansehen. Volle 110° beidseits gibt es nur mit mehr Spiel (Planetengetriebe), mehr Teilen (Vorgelege) oder neuem Unterarm. Der Wechsler-Master wird Teil des drehenden Kopfs, die Kupplungsfläche liegt 81 mm vor J5.

**Entwurf Kopf (22.12.2026, `cad/skripte/hand_j6_kopf.py`, ersetzt den Vorschlag Riegel und `WF_Master`/`WF_Werkzeug`):** Teller Ø 80 mm. Am Werkzeug sitzt mittig eine M4-Stahlschraube, der Servo im drehenden Kopf schiebt eine Riegelplatte 5,5 mm unter ihren Kopf. Keil 4°, soll ohne Strom halten (nicht erprobt). 3 Kugeln und 3 Magnete auf r = 27 mm, 6 Kontakte auf r = 34,5 mm. In Fusion geprüft: sperrt zu, offen frei, Schwenk J5 −85° bis +110° frei, Anschläge bei −86,5° und +111,5°.
- **Lastrechnung bei 1 kg** (Massen geschätzt aus CAD-Volumen, Last 64 mm vor der Werkzeugplatte): J2 1,36, J3 1,63, J4 1,81, J5 1,52, J6 1,53 (mit den Schalen Form 4, 22.12.) (Ziel 1,5; J2 1,35).
- **Eingebaut:** Endlagenschalter Riegel (Bauform D2F), Nullpunkt J6 (KW11 mit Nocken am Kopf), Kamerahalter mit 20° Neigung, Motorblende, Riemenschutz.
- **Offen, am Teil zu prüfen:** Masse von Servo, D2F und Kamera sind aus der Erinnerung. Servomasse aus der Erinnerung, am Teil messen; inneres Servo-Ohr 4 mm kürzen. Wellenstummel Motor J6 auf 15 mm kürzen (sonst streift er den Kopf). Wand um die Einsätze im Rad J6 2,3 bis 2,8 mm (Regel 3,5 mm). J6 hat keinen mechanischen Endanschlag: Die Steuerung muss ±180° einhalten, sonst verdreht das Kabel.

Bei A erreicht der Arm dieselben Greiferlagen, indem J4 und J6 um 180° drehen und J5 auf die freie Seite schwenkt. Nachteil: Auf manchen Bahnen muss er dafür umschwenken.

**Vorschlag Riegel (noch nicht gerechnet):** Servo steht fest in der Hand und schiebt einen Stift durch die hohle J6-Welle; der Stift drückt Kugeln hinter einen Ring im Werkzeug, eine Feder hält ohne Strom zu. So dreht kein Servokabel mit. **Konflikt:** Die Federkontakte liegen heute auf r = 9 mm, genau dort, wo der Riegel hin muss. `WF_Master` und `WF_Werkzeug` müssen deshalb überarbeitet werden: **die vorhandenen STL nicht drucken.**

## Aufbau

| Teil | Beschreibung |
|---|---|
| `WF_Master` | Roboterseite, Ø 70 × 8 mm. Vier Löcher Ø 5,5 mm auf Lochkreis 31,5 mm, Senkung von der Kupplungsseite (Ø 9,5 × 5,5 mm) für eine **niedrige M5-Zylinderschraube (DIN 7984, Kopfhöhe 3,5 mm) mit Stahlscheibe Ø 9 × 1**: Kopf und Scheibe messen 4,5 mm, der Kopf bleibt 1,0 mm unter der Fläche (Skript prüft ≥ 0,5 mm; ein normaler M5-Zylinderkopf mit 5 mm Höhe plus Scheibe stünde über); unter der Scheibe bleiben 2,5 mm PLA. Drei Kugeltaschen und drei Magnettaschen auf r = 27 mm, sechs Pogo-Löcher auf r = 9 mm, Aufnahme für einen Codierstift Ø 3 × 6 mm bei 60° / r = 11 mm, Mittelbohrung Ø 10 mm, zwei Einschmelzgewinde M3 auf der Rückseite (r = 31 mm, bei 170° und 190°) für den Kamerahalter |
| `WF_Werkzeug` | Werkzeugseite, Ø 70 × 8 mm. Drei V-Nuten (90°, Länge r = 22 bis 32 mm), drei Magnettaschen (gespiegelte Lage), sechs Kontakte (M2 × 6 Schlitz-Zylinderschraube DIN 84 von vorn, Kopf bündig in der Senkung, Mutter in Sechskanttasche hinten; Eingriff in der Mutter nur 1,1 mm, deshalb mit einem Tropfen Kleber sichern), Codierloch Ø 3,5 mm, vier Einschmelzgewinde M3 auf Ø 32 mm (nur Startwert für den Greifer) |
| `WF_Magnetprobe` (A, B) | Zwei Blöcke 34 × 30 × 12 mm mit je einer Magnettasche und einem Kernloch Ø 3,3 mm von hinten in der Magnetachse (Ringschraube M4, selbstschneidend, axialer Zug): Haltekraft **vor** dem Druck der Platten messen |
| `WF_Kamerahalter` | Z-Form: Fuss hinter dem Master (2 × M3 × 6), Arm ausserhalb des Plattenrands (1,5 mm Abstand) nach vorn, Platte für ein 25 × 24-mm-Kameramodul (Lochbild 21 × 12,5, Ausschnitt für Linse, Schlitz 19 × 2,2 für das Flachbandkabel) |

**Kinematische Kupplung:** Drei Stahlkugeln (Lagerkugeln Ø 6 mm) sitzen halb eingesenkt im Master (auf Kleber). Die Werkzeugplatte hat drei radiale 90°-V-Nuten. Weil die Werkzeugplatte beim Kuppeln um die x-Achse gedreht wird, liegen ihre Nuten und Magnete auf den gespiegelten Winkeln (Nuten 270°, 150°, 30°). **Im CAD geprüft (Boolean-Schnitt):** Die Platten überschneiden sich nicht (Spalt 0,4 mm); die Kugel Ø 6,0 liegt in allen drei Nuten tangential an (ab Ø 6,2 berührt sie in allen drei Nuten das gleiche Volumen); der Kamerahalter überschneidet weder Master noch Werkzeugplatte; der Codierstift sitzt in der richtigen Lage im Loch und stösst bei 120° Verdrehung auf Material. Das sagt nichts über den gedruckten Sitz: V-Nuten und Kugeltaschen aus PLA haben Fertigungsabweichungen. Der Spalt von 0,4 mm hängt an der Kleberschicht unter der Kugel und an der Schichtstufung der 45°-Flanken, grob ±0,15 mm. **Vor allem anderen den Master (oder eine Teilprobe) drucken und die Kugeltasche prüfen:** Das Taschenspiel Ø 6,15 mm ist knapp; gedruckte Bohrungen brauchen im Projekt oft 0,2 mm Zugabe.

**Codierung:** Ein Stahlstift Ø 3 × 6 mm (Stift, 4,5 mm im Master eingepresst, steht 1,5 mm vor) fasst in ein Loch der Werkzeugplatte. Weil Kugeln und Nuten dreizählig symmetrisch sind, verhindert nur dieser Stift eine Drehung um 120°. Die **Magnete sind alle gleich gepolt** (Master Nordpol nach aussen, Werkzeug Südpol nach aussen); so ziehen alle drei Paare voll an. Polung mit einem Kompass oder Probemagneten prüfen.

**Kontakte:** Sechs Federkontaktstifte (Pogo) im Master (Haltesitz: Bohrung = Pin-Durchmesser + 0,1 mm, von vorn eingedrückt; ein Anschlag fehlt, die Pins werden hinten angelötet), auf der Werkzeugseite die Köpfe von M2-Schrauben. Der Pin-Hub muss mehr als den Spalt 0,4 mm abdecken; der Typ ist nicht gewählt. Die Pin-Spitze läuft auf dem Schraubenkopf (Stahl auf Stahl): Reibung und Kontaktwiderstand sind nicht geprüft, eine Verzinnung oder Goldung der Köpfe wäre eine Verbesserung. Die Pins ordnet das 60°-Raster, die Aderbelegung muss nach dem Codierstift festgelegt werden (Kurzschlussgefahr bei 5 V und Servosignal, falls ein Aufsatz falsch läuft). Für ≥ 6 Adern plus USB (`konzept.md` 3.5) ist das knapp: Servo (3 Adern) plus 5 V und Masse sind möglich, USB am Greifer nicht. Die Kamera am Handgelenk hat ihr eigenes Kabel und läuft nicht über den Wechsler.

## Haltekraft (Rechnung mit angenommener Magnetkraft)

Die entscheidende Zahl fehlt: die Zugkraft F_M eines Magnetpaares über 0,4 mm Spalt. Dafür gibt es die Magnetprobe: Je eine Ringschraube M4 in die Rückseite von Block A und B schrauben (die Magnete sitzen bündig in den Taschen der Gegenseiten), Block A auf Block B legen, ein Blatt Karton von 0,4 mm dazwischen. Block B an der Ringschraube festhalten (Haken an einem schweren Gegenstand oder Schraubstock), die Federwaage in die Ringschraube von Block A haken und senkrecht zu den Flächen langsam ziehen; Wert in N = Anzeige in kg × 9,81. Dieselbe Probe misst nur die Axialkraft. Die Kippfestigkeit der fertigen Platten ist eine zweite Messung (Platten kuppeln, Hebelarm mit Gewicht anhängen), weil beim Kippen die Kraft schnell abfällt.

- **Kippmoment** (Kippkante durch zwei Kugeln, hier die Kugeln bei 210° und 330°, Kante 13,5 mm von der Mitte): Zwei Magnete (30° und 150°) liegen 27 mm von der Kante auf der abhebenden Seite; der dritte (270°) liegt 13,5 mm jenseits der Kante und wirkt kippfördernd. M_halt ≈ (27 + 27 − 13,5) mm × F_M = **0,0405 m × F_M**. Gegenprobe: Drei Magnete halten in der Plattenmitte, Abstand zur Kante 13,5 mm: 3 F_M × 13,5 mm = 40,5 mm × F_M.
- **Annahme zur Last (nirgends im Konzept belegt):** Nutzlast 1 kg 100 mm vor der Platte und 0,15 kg Greifer 50 mm davor ergeben (0,100 + 0,0075) × 9,81 ≈ 1,05 Nm bei **waagrechtem Werkzeug**. Beschleunigungen und der Schub in der Plattenebene (rund 11 N, nur durch die Nutflanken und Reibung übertragen) sind nicht gerechnet.
- Daraus folgt F_M ≥ **26 N** (Sicherheit 1) bzw. **52 N** (Sicherheit 2) je Magnetpaar. Die Federkraft der Pogo-Pins (grob 0,5 bis 1 N je Pin, ungeprüft) drückt die Platten auseinander und zieht davon ab.
- **Magnete Ø 6 × 3 mm (vorhanden, Sorte und Stückzahl nicht bekannt):** Die Haftfläche ist 0,36-mal so gross wie bei Ø 10 mm; die Zugkraft sinkt grob im selben Mass (Schätzung, nicht geprüft), ein Paar Ø 6 × 3 zieht also eher mit wenigen N als mit 10 bis 15 N. Drei Magnete je Platte ergeben dann vielleicht 10 bis 15 N insgesamt. **Erwartung: nur für ein leichtes Werkzeug mit Achse nach unten** (rund 11 N für 1,15 kg sind knapp), für 1 kg bei waagrechtem Werkzeug (26 N je Paar) reichen sie bei weitem nicht. Mehr Magnete je Platte (z. B. zwei Magnete nebeneinander an jeder Stelle) oder grössere Magnete oder eine Verriegelung wären nötig; die Magnetprobe liefert die Zahl.
- Reicht F_M nicht: dickere Magnete (am Rand fehlt bei Ø 12 mm der Platz, dann Platte grösser) oder eine **mechanische Verriegelung** (Riegel mit Servo, offene Idee 6 in `docs/offene-ideen.md`). Die Entscheidung fällt nach der Magnetprobe. Kugel-in-V-Nut mit Magnetvorspannung ist bei leichten Lasten (Messtaster, Tool-Docks im 3D-Druck) üblich, für 1 kg waagrecht ohne Verriegelung nicht.

## Gewicht (Schätzung aus den Volumina, nach dem Druck wiegen)

Reserve am Flansch laut `konzept.md`: 150 g. Roboterseite: Master 23 bis 26 g, drei Magnete 5 g, Kugeln 3 g, Stift, Pogo und Schrauben 4 g, Kamerahalter 13 g, Kameramodul 3 g, Schrauben 3 g, zusammen etwa **55 g**. Werkzeugseite (zählt zur Nutzlast): Platte 23 bis 26 g, drei Magnete 5 g, Schrauben 3 g, etwa 33 g.

## Kamerahalter

`docs/konzept.md` sagt «Kamera-Schraubpunkte am Handgelenk». Das Handgelenk existiert noch nicht; der Halter hängt deshalb mit zwei M3 am Master. Die Kamera blickt parallel zur Werkzeugachse nach vorn, die Modulmitte 54,5 mm neben der Achse. **Eine Neigung ist Pflicht:** Auf 100 mm Abstand liegt die Werkzeugachse 28,6° neben der Bildmitte, und ein Kameramodul hat nur etwa ±31° horizontal und ±24° vertikal (aus der Erinnerung, ungeprüft); je nach Einbaulage liegt der Greifer am Rand oder ausserhalb. Neigung und Abstand sind noch nicht festgelegt. Wo der Flachbandstecker auf der Platine sitzt und ob der Schlitz (19 × 2,2 mm) reicht, hängt vom gewählten Modul ab; die 4-mm-Platte hat keine Vertiefung für einen Stecker auf der Plattenseite. Kamera, Linse und Lochbild nicht gewählt.

Nicht gelöst: Platz am Handgelenk (Fuss 4 mm hinter dem Master bei r = 24,5 bis 40,5 mm), Kabelführung der Kamera, Neigung, Befestigung des Greifers an der Werkzeugplatte (nur ein Startwert-Lochbild), Greifer breiter als r = 36,5 mm kollidiert mit dem Kamerahalter-Arm.
