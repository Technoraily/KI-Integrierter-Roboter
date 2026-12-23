---
title: KI-integrierter Roboterarm
---

Ein selbst konstruierter 6-Achs-Desktop-Roboterarm: 3D-gedruckt (PLA/PETG, BambuLab A1), NEMA-17-Schrittmotoren, alle Achsen über Zahnriemen, Standardteile von AliExpress. Später kommen eine Schiene als siebte Achse, Kamera-KI und ein automatischer Greiferwechsel dazu.

| | |
|---|---|
| Achsen | 6 (Knickarm mit Zentralhand) + Schiene als 7. Achse |
| Reichweite | 515 mm (Schulter → Flansch; Unterarm 255, Entscheid 22.12.2026) |
| Nutzlast | 1 kg im ganzen Arbeitsraum |
| Wiederholgenauigkeit (Ziel) | ≤ ±0,5 mm |
| Steuerung | BTT Octopus + grblHAL, 7 synchrone Achsen, TMC2209, 24 V |
| Software | Python auf dem PC (Kinematik, Bahnplanung, später Kamera/KI) |

![Aufbau und Antriebe](docs/bilder/uebersicht.png)

## Stand: 23. Dezember 2026

**Schulter wird gebaut.** Die Teile der Säule J2 und die Trommel sind gedruckt. Die Bauanleitung führt jetzt in einem Zug von der Säule über das Gelenkpaket bis zum Ellbogen, und die restlichen Teile für J2 und J3 liegen als [Druckprojekt](cad/export/stl/Oberarm_J3/Rest_J2_J3.3mf) bereit. Die beiden Oberarm-Platten sind bereinigt: Ein Plattenrand lief quer durch Schraubenlöcher, und eine Schraube im Querjoch liess sich nicht einsetzen.

**Die App zeigt den neuen Arm** mit Schalen und hält an, bevor der Unterarm auf den Sockel fährt (117 Tests bestanden, noch nicht am Gerät). Zudem ist die Werkzeugablage der Schiene nach dem [Gutachten](docs/reviews/2026-12-23-schiene-j0.md) (6/10) neu konstruiert; weitere Befunde an der Schiene sind noch offen.

**Bauanleitung für den Unterarm:** 26 Schritte vom Einschmelzgewinde bis zu den Schalen, mit Bildern aus den Druckdateien (gebaut wurde er noch nie). Dabei fiel auf, dass eine Anschlagschraube am Ellbogen später hinter dem grossen Zahnrad verschwindet; sie wird jetzt früher eingesetzt.

![Bauanleitung Unterarm, Schritt 16: Der Unterarm kommt auf die Achse J3](docs/bauanleitung/quellen/unterarm/jpg/16_auf_achse.jpg)

### Stand: 22. Dezember 2026

**Die App spricht jetzt mit dem Arm.** Roboter-Studio verbindet sich im Schritt «Einrichten» mit dem Arduino, dreht J1, macht die Referenzfahrt und prüft, ob der Motor Schritte verliert. Fällt die App oder das USB-Kabel aus, bleibt der Arm nach spätestens etwa 3° stehen (bei 6 °/s). Bisher nur gegen einen simulierten Arduino getestet, der Test am echten Gerät folgt ([Beschreibung](docs/grbl-j1.md)).

![Roboter-Studio: Achstest J1 nach Referenzfahrt und Schrittprüfung (Simulation)](docs/bilder/app_achstest_j1.png)

**Unterarm: Fuss, Seitenplatten und Getriebe J4 sind druckbereit, der vordere Teil mit J5 ist konstruiert** ([Druckeinstellungen](cad/export/stl/Unterarm_J4/Druckeinstellungen.md), [Stückliste](docs/stuecklisten/unterarm.md)).

- **Unterarm-Fuss** am Ellbogen (Zahnrad mit Kabeldose, Gelenkscheibe) und **zwei Seitenplatten** sind konstruiert, Gutachten nach 2 Runden 8/10. Beides kann gedruckt werden.
- **Antrieb J4** (Unterarm-Drehung) festgelegt: vorhandener NEMA-17-Motor schräg hinten links, Untersetzung 14,4:1. Gehäuse, Räder, Riemenspanner und Anschlag bei ±184° sind konstruiert, Gutachten nach 2 Runden 8/10, druckbar.
- **Vorderer Unterarm mit J5** (Handgelenk, ±110°, Untersetzung 18,75:1): konstruiert, Gutachten nach 2 Runden 8/10 ([Druckeinstellungen](cad/export/stl/Unterarm_J5/Druckeinstellungen.md)). Nach oben begrenzt die neue Hand den Schwenk auf 85°.
- **Hand mit J6 und Werkzeugwechsler** konstruiert ([Druckeinstellungen](cad/export/stl/Hand_J6/Druckeinstellungen.md), [Stückliste](docs/stuecklisten/hand.md)): Ein Servo verriegelt das Werkzeug mechanisch. Gutachten nach 3 Runden 8/10 für die Testteile; der ganze Satz wartet auf Zugversuch und Masse der Kaufteile.
- **Nutzlast bleibt 1 kg.** Mit den echten Massen von Unterarm und Schalen hat die Schulter J2 dabei rechnerisch 1,36-fache Sicherheit, der Ellbogen J3 1,63-fache.

- **Schalen für Oberarm und Unterarm:** als sechs Druckteile konstruiert, mit denselben Facetten wie die Schalen der Schulter ([Druckeinstellungen](cad/export/stl/Schalen_Arm/Druckeinstellungen.md), [Stückliste](docs/stuecklisten/schalen-arm.md)). Jede liegt beim Drucken auf einer kleinen flachen Aussenfläche, ohne Stützen. Sie halten mit Magneten und lassen sich zur Seite abziehen. Gutachten nach 2 Runden 8/10; zuerst wird eine kleine Schale zur Probe gedruckt.
- **Schiene (7. Achse) mit Werkzeugablage und Waage:** Form freigegeben ([Beschreibung](docs/schiene-j0.md)), 22 Druckteile konstruiert ([Stückliste](docs/stuecklisten/schiene-j0.md), [Druckeinstellungen](cad/export/stl/Schiene_J0/Druckeinstellungen.md), [Bohrplan](docs/zeichnungen/Bohrplan_Schiene_J0.pdf)). Ziel: 1 Meter in etwa 1,5 Sekunden. Gutachten: 6/10 am 23.12., in Überarbeitung.

![Ganzer Arm mit den Schalen an Oberarm und Unterarm](cad/renders/arm_ansicht_links.png)

So soll der ganze Arm aussehen. Die weissen Schalen sind konstruiert, aber noch nicht gedruckt.

![Ganzer Arm von hinten](cad/renders/arm_ansicht_hinten.png)

![Schiene mit Arm, Werkzeugablage und Waage](cad/renders/schiene_j0.png)

![Hand mit Motor J6, Werkzeugteller und Kamerahalter](cad/renders/hand_j6.png)

![Vorderer Unterarm mit dem Antrieb J5](cad/renders/unterarm_vorn_j5_rechts.png)

![Getriebe J4 mit abgenommenem Deckel](cad/renders/unterarm_getriebe_j4_offen.png)


![Unterarm-Fuss mit Seitenplatten und Platzhalter für den Antrieb J4](cad/renders/unterarm_platten_links.png)

### Stand: 20. Dezember 2026

**Uhrfeder-Test bestanden.** Die Kabel an Schulter und Ellbogen sollen sich in einer Dose wie eine Uhrfeder auf- und abwickeln. Ein Schnelltest mit einem gewöhnlichen Ladekabel zeigt: Der Drehweg reicht an beiden Gelenken. Mit dem echten Kabelband aus 37 Adern wird die Reibung noch geprüft. Neu entschieden: Alle Druckteile werden mit 3 Wänden und 15 % Füllung gedruckt.

![Uhrfeder-Test](docs/bilder/uhrfedertest/kabel4.png)

**Bedienpult** in Fusion konstruiert (250 × 160 mm, Schrift erhaben, Farbfelder als eigene Platten); noch nicht gedruckt. Bambu-Projekt mit allen Teilen liegt bereit (ca. 14,5 h Druckzeit).

![Bedienpult](docs/bilder/pult_fusion_schraeg.png)

**Trommel J2 druckfertig.** Das grosse Zahnrad am Gelenk J2 (mit Kabeldose) hat das Gutachten mit 8/10 bestanden. Eine hauchdünne Stelle am Kabelaustritt ist entfernt, und die Druckprüfung misst Wandstärken jetzt auch bei grossen Teilen ohne Fehlalarme. Gedruckt wird erst nach dem Uhrfeder-Test.

Dazu neu: eine [Lochprobe fürs Bedienpult](cad/export/stl/Pult/Druckeinstellungen.md) mit erstem Entwurf der Frontplatte und eine bebilderte Bauanleitung für den Oberarm (noch nie nachgebaut).

![Entwurf Bedienpult](docs/bilder/pult_layout.png)

### Stand: 19. Dezember 2026

**Säule J2: Bauanleitung mit Bildern, Wellen-Zeichnungen, ein Fehler im CAD gefunden.** Für die Säule gibt es eine Schritt-für-Schritt-Anleitung mit Bildern aus dem CAD. Die Wellen für J2 und J3 sind als Zeichnungen für den Maschinisten fertig ([J2](docs/zeichnungen/Wellen_J2.pdf), [J3](docs/zeichnungen/Welle_J3_Achse.pdf)). Beim Drucken der beiden Säulenplatten zeigte sich, dass die vier Löcher für die Gewindeeinsätze in den Füssen fehlten: Sie wurden beim Zusammenfügen der Körper wieder gefüllt. Das Skript ist korrigiert und kontrolliert jetzt jedes dieser Löcher; die gedruckten Platten werden nach einem [Bohrplan](docs/zeichnungen/Bohrplan_Fuss_J2.pdf) nachgebohrt.

![Säule J2 zusammengebaut](docs/bauanleitung/quellen/saeule_j2/jpg/00_alles.jpg)

**Abends:** Beim Zusammenbau war unklar, wohin der Zentrierring gehört; dafür gibt es jetzt eine [bebilderte Erklärung](docs/bauanleitung/zentrierring.md). Die Trommel am Gelenk J2 (Zahnrad mit Kabeldose) wurde nach der Druckprüfung an Kabelaustritt und Nockenrand verstärkt; gedruckt wird sie erst nach dem Uhrfeder-Test. Für die Rückenschale gibt es einen zweiten Entwurf, der noch nicht überzeugt.

### Stand: 16. Dezember 2026

**Säule J2: Kabelkanal neu, Innenteile in Weiss, Einkauf vorbereitet.** Beim Nachprüfen der älteren Säulen-Teile war nur der Kabelkanal an der Wange wirklich zu dünn (unter 1 mm über den Schraubenlöchern). Er und sein Deckel sind neu gebaut, mit höheren Laschen und einer sauberen Rastung (Gutachten 8/10). Alle Innenteile, die bisher grau geplant waren, werden jetzt in weissem PLA gedruckt. Die Druckprüfung und der Abgleich der Bambu-Projekte erkennen jetzt auch kleine Formänderungen.

- **Einkauf:** Die Teile für Säule J2 und Bedienpult sind zusammengestellt und gegen die Stücklisten geprüft. Zu grosse Packungen wurden getauscht, der falsche Kippschalter durch den richtigen federnden ersetzt (MTS-123). Abends kamen die Elektronik-Kleinteile für die Not-Aus-Schaltung dazu (Dioden, Z-Diode, Widerstände, Kondensator, rückstellende Sicherung), Drehknöpfe, ein Poti ohne Knopf und vollisolierte Flachsteckhülsen fürs Relais. Die Bestellung ist bereit.

### Stand: 15. Dezember 2026

**Säule J2: Rücken und Fuss neu gebaut, druckbar (Gutachten Runde 2: 8/10).** Die beiden Abdeckungen hinter und unter der Schulter wurden von Grund auf neu konstruiert, diesmal zuerst von der Drucklage her: Der Fuss liegt mit seiner ganz ebenen Oberseite auf dem Bett, der Rücken wächst als offenes Profil auf der Seite gerade nach oben – beide ohne Stützen. Riemenschutz, Boden und Rinnendeckel sind angepasst, das Bambu-Projekt ist nachgeführt.

- **Regel «grosse Aussenflächen ganz eben»** für alle Druckteile: Die Druckprüfung findet jetzt schräge, geknickte oder gewölbte Flächen (ab ca. 0,3°) und meldet, wenn ein Teil nicht auf seiner grössten ebenen Fläche liegt. Ein Selbsttest (`cad/skripte/test_flachflaechen.py`) beweist das mit Testplatten und den bereits gedruckten Wangen als Negativbeispiel.
- **Schichtprüfung:** Die Druckprüfung rechnet jetzt Schicht für Schicht wie der Drucker und findet Stellen, die in der Luft beginnen, sowie frei hängende Kragarme und Brücken.

![Säule J2 von hinten: der Rücken (rot) deckt Motor und Riemen ab und hält mit drei Magneten](cad/renders/saeule_j2_ruecken.png)

### Stand: 10. Dezember 2026

**Oberarm J3: Gerüst fertig zum Drucken (Gutachten nach 3 Runden 8/10).** Die STL liegen in Drucklage bereit, mit Stückliste und Druckeinstellungen.

- **Uhrfeder J2 als Kassette:** Der Kern der Kabel-Uhrfeder an der Schulter wird von aussen durch ein Loch in die Säule gesteckt und angeschraubt, wie die Wickelfeder im Lenkrad eines Autos. So kann man den Oberarm von oben einsetzen und die Litzen danach seitlich einlegen. Die Einbaubewegung prüft das CAD jedes Mal mit.
- **Unterarm 240 mm** (vorher 190): Reichweite jetzt 500 mm. Die Lastrechnung reicht noch (Sicherheit J2 ca. 1,6, J3 ca. 2,0 bei 1 kg Nutzlast).
- **Endschalter J2 und J3** sind eingebaut, auch an der Säule, ohne Kollision. Kabelweg des J3-Motors und Zugentlastungen festgelegt.
- **Testteil Uhrfeder:** Kern und Dose in Originalgrösse zum Drehen von Hand. Es wird zuerst gedruckt, damit Hub und Reibung des Kabelbands gemessen sind, bevor die grossen Teile kommen.

![Testteil Uhrfeder: Grundplatte mit Kern und Dose auf einem Kugellager](cad/renders/testteil_uhrfeder.png)

### Stand: 9. Dezember 2026

**Oberarm J3: Das tragende Gerüst steht.**

Die Teile:
- Zwei 8-mm-Platten aus PETG.
- Der Oberarm-Fuss an der Schulter: grosses Zahnrad mit seitlichen Scheiben und zwei Kugellagern.
- Querjoch, Lagerschieber, Motorflansch.
- Am Ellbogen dieselben Räder wie an J2.

Die Kabel laufen über beide Gelenke durch eine «Uhrfeder». Das ist ein flaches Band aus Litzen in einer Dose im Zahnrad, wie die Wickelfeder im Lenkrad eines Autos. Gerechnet reicht sie an J2 für etwa 309°, gebraucht werden 140°. An J3 reicht sie für etwa 379°, gebraucht werden 245°.

Im CAD geprüft:
- Die Schulter schwenkt von −52° bis +92° ohne Berührung.
- Am Ellbogen greift zuerst der gummigepufferte Anschlag (−106° / +136°), alles andere bleibt frei.

Neu als Entwurf: die **Endschalter für J2 und J3**. Ein kleiner Rollenschalter sitzt aussen an der festen Platte. Seine Rolle greift durch ein Fenster auf eine Nockenbahn in der drehenden Scheibe. Über 0° ist er gedrückt, unter 0° frei; das prüft das CAD über den ganzen Bereich. An J3 passt er. An J2 stösst er noch an den Kabelkanal der Säule; das löse ich als Nächstes.

Offen ist eine Rückfrage zur Säulenplatte L: Sie braucht zwei Gewindeeinsätze, einen Kabelschlitz für den Kern der Uhrfeder und jetzt auch das Fenster für den Endschalter J2. Danach folgen ein Testteil der Uhrfeder und die Schale ([Beschreibung](docs/oberarm-j3.md)).

![Endschalter J3 aussen an der Oberarm-Platte, neben dem Kabelbündel](cad/renders/oberarm_j3_endschalter_j3.png)

![Kabel-Uhrfeder im Zahnrad J2: Schnitt und Prinzip](cad/renders/j2_kabeldose_erklaerung.png)

![Gerüst Oberarm J3 von rechts vorn](cad/renders/oberarm_j3_geruest_iso.png)

**J1 läuft am Gerät (13.12.2026):** Der Motor der Basis J1 dreht, der Endschalter wird erkannt, und eine Testseite im Browser (Arduino Uno mit CNC-Shield, GRBL) fährt J1 und macht die **Referenzfahrt** auf die Flanke des Halbmonds. Danach ist der ganze Bereich bis ±160° frei, der feste Anschlag (±173°) wird nie erreicht. Die Referenzfahrt klappt auch, wenn der Arm am Anschlag steht: Die Richtung merkt sich der Arduino selbst. Noch offen: Flanke ausmessen, Kabel-Verdrilltest.

**Oberarm J3: Lage des Antriebs festgelegt.** Der Ellbogen wird gebaut wie die Schulter J2: gleiche Räder, Wellen und Riemen, 72:1. Der J3-Motor liegt hinten im Oberarm (ein Buckel auf der Rückseite), die Kabel laufen links in einer Uhrfeder-Dose über das Gelenk. Im CAD geprüft: Die Schulter schwenkt von −50° bis +90° frei. Der Unterarm klappt nach vorn bis +135° und nach hinten bis −110°, weiter hinten stossen Motor und Riemen an. Nächster Schritt sind die echten Teile ([Beschreibung](docs/oberarm-j3.md)).

![Oberarm J3: Lage des Antriebs und Breite am Ellbogen](cad/renders/oberarm_j3_entscheid.png)

**Not-Aus für den Prüfstand:** Der Pilztaster ist ausgemessen (zwei Öffner-Kontaktblöcke), das Gehäuse ist an seine Masse angepasst und als STL neu exportiert. Ein Block trennt die 24 V, der zweite setzt über den Reset-Eingang des Arduino die Steuerung zurück, damit der Motor nach dem Entriegeln nicht von selbst weiterläuft. Schema und Verdrahtungsliste sind nachgeführt ([Liste](docs/schema/verdrahtung-j2.md), [Skizze](docs/schema/notaus-anschluss.png)). Noch ungetestet am Gerät.

**Basis J1: Gutachten Runde 2 mit 8/10.** Im CAD ist die Säule J2 auf die Basis gesetzt und J1 rundum gedreht: keine Kollision mit Basis, Uhrfeder-Kern und Schalen. Aus dem Gutachten umgesetzt: Die Riemenborde an der Nabe haben jetzt eine senkrechte Stufe (der Riemen kann nicht mehr aufsteigen), die Muttertaschen sind grösser, und der Endschalter wird nur noch mit 1 oder 2 Scheiben eingestellt. Grundplatte und Drehteller sind neu exportiert, die Bauanleitung ist nachgeführt ([Gutachten](docs/reviews/2026-12-09-basis-j1-r2.md)).

### Stand: 8. Dezember 2026

**Basis J1: Passproben bestanden, alle STL fertig:** Die Kaufteile sind da und die meisten Druckteile gedruckt. Beide Passproben für das grosse Lager passen (Sitz Ø 65,2, Zapfen 50,25 mm). Das längere Zahnriemen-Ritzel aus dem J2-Prüfstand ist eingearbeitet, Grundplatte, Drehteller und Spannring sind exportiert. Nebenbei läuft ein Arduino mit GRBL wieder und dreht einen Schrittmotor.

### Stand: 7. Dezember 2026

**Endschalter J1 nach Messung angepasst:** Der gekaufte KW11 wurde mit einer [bebilderten Messanleitung](docs/messung-kw11.html) ausgemessen. Seine Rolle sitzt am Ende statt in der Mitte, und er schaltet erst nach 2,5 mm Weg. Mit den angenommenen Massen hätte er nie ausgelöst. Jetzt liegt der Schalter verschoben, sodass die Rolle genau auf 0° steht, und die Rampen am Halbmond-Nocken beginnen tiefer. Nachgerechnet schaltet er bei 8,5° (Referenz) und bei 178°, hinter dem Anschlag. Der Schalterhalter ist als STL fertig. Ausserdem: Der Sockel wird schwarz (PLA), und PETG gibt es nur noch, wo Wärme oder Dauerlast es verlangen. In der Säule sind dadurch vier Teile auf PLA zurückgestellt.

### Stand: 3. Dezember 2026

Die Schulter J2 hat ihre Form gefunden (**Schulter V6**). Der Motor liegt quer in der Mitte der Säule unter dem Riemen, die Bremse in der linken Wange, die Riemen in der rechten; beide Wangen sind gleich breit, und alles dreht mit J1 mit, nichts lehnt sich an den Kasten darunter. Der Antrieb ist «gefaltet»: Ein Doppelrad läuft lose auf der J2-Achse, darum gibt es nur noch zwei Achsen (J2 und Welle Z). Gleiche Kraft wie am Prüfstand (72:1), J2 schwenkt von −50° bis +90°. Die grosse Riemenscheibe ist hinter dunklen Seitenscheiben und einem festen Riemenschutz verborgen. Das tragende Gerüst ist begonnen (Seitenplatten 8 mm, Boden), dafür wurden die vier Schrauben zwischen Säule und Teller unter die Schale verlegt. Zuvor verglichen: Planeten- und Wellgetriebe sind an J2 zu schwach (11,8 Nm nötig).

![Schulter V6 aus sieben Blickwinkeln, auch mit J1 gedreht](cad/renders/schulter_v6_gestaltung.png)

![Riemenschutz an J2](cad/renders/schulter_v6_riemenschutz.png)

**Abends:** Das Gerüst der Säule ist komplett (Lagerschieber zum Spannen von Welle Z, Motorhalter, Parkanschlag mit Gummipuffer bei −48°, Räder und Wellen). Die Kabel laufen durch eine **Kabel-Uhrfeder** (flaches Kabelband als Spirale in einer Dose, wie im Lenkrad eines Autos) statt sich im Hohlzapfen zu verdrillen, danach in einer offenen Rinne mit Klipsdeckel hoch in die linke Wange. Dazu die **echten Schalen**: zwei Wangen, Fuss und Rücken aus PLA, 2 mm Wand, mit Magneten 6 × 3 mm ohne Werkzeug abnehmbar.

![Echte Schalen der Säule J2](cad/renders/saeule_j2_schalen_uebersicht.png)

**Später am Abend:** Die Säule J2 ist durchgeprüft: Montagewege im CAD, Überhänge (Stützen nur innen in den Schalen und unter 4 kurzen Bodenleisten), jedes Teil genau 1 Körper, Lastrechnung. Dabei gefunden und behoben: Das Doppelrad wurde vom Riemen über seine Lager gekippt (ca. 740 N am äusseren Lager), eine Gleitbuchse am anderen Ende senkt das auf ca. 160 N. Fertig sind 20 STL-Dateien in Drucklage mit Druckeinstellungen und die [Stückliste](docs/stuecklisten/saeule-j2.md). Die Bauanleitung der Basis J1 zeigt das neue Lochbild für die Säule. Das unabhängige Gutachten (Runde 1: 5/10) fand u. a., dass die Kabel-Uhrfeder nur ca. ±97° schafft, zwei Schraubenköpfe im Riemen lagen und sich zwei geschlossene Riemen nicht auflegen liessen. Alles ist eingearbeitet; für die Kabel durch J1 war darum ein Schleifring geplant (später verworfen: die Kabel bleiben lose und verdrehen sich).

**5. Dezember:** Gutachten Runde 2 (6/10), Runde 3 (7/10) und eine ausnahmsweise Schlussrunde 4 sind eingearbeitet, das **Gerüst der Säule ist baubar** (Gutachter: nach den letzten zwei Punkten 8/10). Der Motor lässt sich jetzt +1 bis −2 mm verschieben, damit passt ein GT2-Riemen mit 326 oder 328 mm. Ein kleiner gedruckter Keil mit Quetschrippen hält ihn danach fest. Die grosse 3M-Scheibe hat eine abschraubbare Bordscheibe, so lässt sich der Riemen ohne Gewalt auflegen. Dabei kam ein alter Fehler zum Vorschein: Die Bremse streifte in der hinteren Motorlage Platte und Schale, das ist jetzt frei. Den Boden wollte ich erst nach dem Schleifring-Entscheid drucken (inzwischen ohne Schleifring). Als Erstes werden der PETG-Toleranzstreifen und das Doppelrad gedruckt.

![Kabel-Uhrfeder von oben](cad/renders/saeule_j2_uhrfeder_oben.png)

### Stand: 2. Dezember 2026

Die Motorplatte der Basis war fehlerhaft: Ihre Langlöcher schnitten zusammen mit der Magnet-Aussparung und der Fase zwei schmale Streifen ganz ab, beim Druck hingen sie lose. Jetzt ist die Platte fest verschraubt, und der GT2-Riemen wird wie bei 3D-Druckern über den Motor in seinen Langlöchern gespannt. Alle Stege sind mindestens 3,6 mm breit, der Motorkasten hat passende Böcke für die Einschmelzgewinde. Neu wird vor jedem STL-Export geprüft, dass jedes Druckteil aus genau einem Körper besteht. Bauanleitung, Bilder und Stückliste sind nachgeführt.

![Bauanleitung Basis J1, Schritt 10: Motor und feste Motorplatte](docs/bauanleitung/quellen/basis_j1/bilder/10_motor_gt2.png)

### Stand: 30. November 2026

Motorkasten und Sockelgehäuse der Basis sind überarbeitet und drucken jetzt ohne Stützen: Die Magnet-Buckel sitzen auf 60°-Konsolen, die aus der Wand wachsen, waagrechte Löcher sind tropfenförmig. Die STL-Dateien sind neu exportiert. Am Abend kam ein Fehler im Motorkasten ans Licht: Die Motorauflagen hatten 0,5 bis 0,8 mm Luft zur Wand und fielen beim ersten Druck ab. Sie sind jetzt mit der Wand verschmolzen, mit Bambu Studio nachgeslict und neu exportiert.

Neu ist die **[Bauanleitung der Basis J1 (PDF)](docs/bauanleitung/Bauanleitung_Basis_J1.pdf)**: 14 Schritte mit Bildern aus dem CAD (grau = schon verbaut, orange = neu), in der Reihenfolge, die die Montageprüfung vorgibt.

![Bauanleitung Basis J1, Schritt 5](docs/bauanleitung/quellen/basis_j1/bilder/05_nabe_riemen_3m.png)

### Stand: 6. Dezember 2026

**Neu:** Die **Steuer-App** ist geplant ([Planungsdokument](docs/app/planung.md), Gutachten nach 2 Runden 8/10). Wie bei Bambu Studio führt ein fester Ablauf durch fünf Schritte: Einrichten, Aufbauen, Programmieren, Simulieren, Ausführen. Ausführen ist erst möglich, wenn die Simulation ohne Fehler durchgelaufen ist. Technik: Tauri 2, Svelte 5 und three.js, mit eigener Gestaltung. Der erste Prototyp (v0.1) bewegt am Gerät bisher nur J1, alles andere läuft in der Simulation.

### Stand: 27. November 2026

Die Kaufteile für die Basis mit J1 sind angekommen. Der erste Gelenktest läuft mit dem vorhandenen ESP32 (FluidNC) vom J2-Prüfstand; das Steuerboard (vorgemerkt: BTT Octopus Pro mit F446) und ein Bedienpult mit Tastern folgen später.

### Stand: 26. November 2026 (abends)

**Neu:** Das Aussehen des Arms ist festgelegt (Low-Poly-Schalen im Stil des Arctos-Arms, eigenes Design), und die erste Baugruppe ist fertig konstruiert: die **Basis mit J1**. Sie hat einen festen Hohlzapfen für die Kabel, zwei vorgespannte Dünnringlager, zwei Riemenstufen (20:1), einen Endschalter mit Halbmond-Nocken und einen festen Anschlag bei ±173°. Im CAD wurden jeder Montageschritt, die Drehung über ±170° und der Werkzeugzugang zu jeder Schraube geprüft. Gutachten nach drei Runden plus Nachprüfung: 8/10. Für J2 wird die letzte Riemenscheibe kleiner (Ø 115 statt 143, dafür 25 mm breiter Riemen), damit die Schulter schlanker wird.

![Basis J1 aussen](cad/renders/basis_j1_v2_aussen.png)
![Basis J1 innen](cad/renders/basis_j1_v2_innen.png)

### Stand: 25. November 2026

Die Messphase am J2-Prüfstand ist durch (24 V, ESP32 mit FluidNC). Mit echten Gewichten (3,56 kg und 6,13 kg) liegt die Steifigkeit bei **ca. 17 bis 18 Nm/°** (Ziel 30, nicht erreicht; nach einer Stunde Dauerlast ca. 15 Nm/°). Das Umkehrspiel ist klein (unter 0,01° im ersten Test, 0,125° beim Rütteln von Hand). Das Kriechen unter 11,4 Nm ist in einer Stunde vernachlässigbar (0,06°), der Motor blieb kalt, Riemen und Scheiben zeigten keine Schäden. **Rücklauftest ohne Strom:** Der Hebel hält bei 1,9 Nm, fällt aber bei 6,6 Nm und 11,4 Nm in unter einer Sekunde. Darum kommen für den Arm drei Massnahmen in Frage: eine Parkposition (Abschalten nur in Ruhestellung), eine Haltebremse an J2 und J3 und eine Dämpfung am Anschlag. Die Genauigkeit soll zuerst per Software-Ausgleich und Kamera erreicht werden, nicht durch teurere Motoren. Stand 26. November: Das Datenblatt der vorhandenen Motoren (0,42 Nm, 1,7 A) ist gefunden und die Lastrechnung damit neu gerechnet (J3 mit 70:1 hat genug Reserve). Die Steuerung wird für den BTT Octopus geplant, die Basis wird austauschbar gebaut (die 7. Achse kommt später), und ein Kabelkonzept mit steckbaren, unverwechselbaren Kabelbäumen ist die Grundlage für die Konstruktion von unten nach oben.

Frühere Planung (4. November): Das Konzept steht und ist begutachtet. Als Erstes werden die vorhandenen Motoren vermessen, denn die Lastrechnung hängt von ihrem Moment ab. Dafür gibt es einen Motorprüfstand, der ganz ohne Kaufteile auskommt (Gutachten 8/10). Danach wird das Schultergelenk J2 als Prüfstand gebaut, weil dort das grösste Risiko liegt: Drei Riemenstufen (72:1) müssen 11,8 Nm übertragen, ohne zu viel Spiel und Nachgiebigkeit. Dessen CAD ist fertig und begutachtet (8/10).

| Phase | Inhalt | Stand |
|---|---|---|
| 0 | Projektgerüst | fertig |
| 1 | Detailkonzept, Kinematik, Lastrechnung | fertig, Gutachten 8/10 |
| 2 | Motorvermessung | Motorprüfstand fertig, Gutachten 8/10 – drucken, messen |
| 2 | Prüfstand Schultergelenk J2 | CAD fertig, Gutachten 8/10 – aufgebaut, Messphase durch (Spiel klein, Steifigkeit ca. 17 Nm/°, Kriechen unkritisch, fällt ohne Strom bei Last) – Entscheid Feder/Bremse/Parkposition offen |
| 2 | Elektronikgehäuse J2 (Netzteil, Arduino, C14, Sicherung, Klemmenabdeckung) | Entwurf, Gutachten 7/10 – Passproben drucken, Masse an den Teilen prüfen, Freigabe 230-V-Seite durch Elektriker |
| 2 | Steuerung J2: GRBL-Einstellungen, Testprogramme, Messprotokoll mit Auswertung | Weblösung `software/j2_steuerung.html` (ESP32/FluidNC und Uno/Grbl) am Gerät getestet; Messanleitung mit Bildern und Rechner in `docs/messung-anleitung.html` |
| 2 | Toleranztest und Standardteile (Endschalter-Halter, Kabelhalter, Not-Aus-Gehäuse) | CAD fertig, STL exportiert – drucken, Passungen messen |
| 2 | Zubehör J2 (Referenzschalter im Querträger mit Probe, Motorkabelklemme) | Entwurf, Gutachten 8/10 (Runde 3) – Schalter kaufen, Probe drucken und messen |
| 2b | Machbarkeitstest Steuerung (7 Achsen) | offen |
| 3–4 | CAD und Bau Basis, Schulter, Oberarm | Basis J1 konstruiert (8/10), Teile angekommen; Säule/Schulter J2 konstruiert, STL + Stückliste, Gutachten nach 4 Runden 8/10 (Gerüst baubar; Kabel an J1 lose, kein Schleifring), Rücken und Fuss neu und druckbar (15.12., Gutachten 8/10); Oberarm J3: Gerüst mit Kabel-Uhrfeder und Endschaltern fertig, Gutachten 8/10, STL + Stückliste + Druckeinstellungen (10.12.); Uhrfeder-Test bestanden; Schalen als Druckteile konstruiert (22.12.) |
| 5 | Hand, Flansch, Greifer (Vorbereitung: Greiferwechsler und Kamerahalter am Werkzeugflansch) | Hand J6 mit Servo-Riegel konstruiert, Testteile 8/10 – Kaufteile messen, Zugversuch, dann der ganze Satz |
| 6–9 | Verkleidung, Elektronik, Software, Dokumentation | Steuer-App geplant ([Planung](docs/app/planung.md), Tauri + Svelte + three.js, Gutachten 8/10) – Prototyp M0 läuft im Browser (3D-Arm mit Gelenkreglern), M1 Kinematik fertig (gleich wie Python, geprüft), M2 Bewegen von Hand (Gelenke, gerade in x/y/z, 3D-Griff) fertig, M3 Projekt speichern/öffnen, Rückgängig, Punkte und Befehlspalette fertig, M4 Zelle aufbauen (Tisch, Kisten, Zylinder, eigene STL-Modelle, Schutzzonen, Griffe zum Verschieben) fertig, M5 Programmieren (Punkte, die mit Objekten mitwandern, Schrittliste mit Pick&Place und Wiederholen, geschätzte Dauer, Warnungen) fertig; M6 Simulieren (Programm abspielen, Prüfung auf Gelenkgrenzen, Reichweite, Tempo, Singularitäten und Kollision mit Kisten, Zonen und dem Arm selbst; «Ausführen» bleibt gesperrt, bis alles frei ist) fertig; KI-Schnittstelle (MCP) gebaut: KI-Programme bauen Zellen und Programme in der Simulation, den echten Arm nie; Lastprüfung (Moment je Gelenk) in der Simulation; Demo Palettenregal mit Gabelgreifer und Greiferständer; eigene Gestaltung «Typenschild» mit dem echten Arm aus Fusion als Prototyp ([Recherche](docs/app/gestaltung-recherche.md)); Achstest J1 am Gerät bestanden (Referenzfahrt, Stopp vor den Anschlägen, keine Schritte verloren); M7 Ausführen als Vorstufe gebaut: J1 fährt das Programm, J2 bis J6 laufen im Bild mit; erstes Programm am Gerät ohne Schrittverlust gefahren (126 s, J1 ±140°); Pause und Not-Halt am Gerät geprüft; M8 Einstieg gebaut (Einrichtungs-Assistent, Beispielprojekt, geführte erste Aufgabe, hell/dunkel, einfache Ansicht), Assistent und Beispielprogramm am Gerät bestanden; Rest offen |
| 10 | Schiene (7. Achse); Vorbereitung: Kettenklemme für die Schleppkette, Alternative Stromschiene (Idee) | Kettenklemme: Entwurf, Gutachten 7/10; Schiene mit Ablage und Waage: konstruiert (22.12.), Gutachten R1 6/10, in Überarbeitung – Bau erst in Stufe C |

## Motorprüfstand

Ein gedruckter Halter für einen NEMA 17. Gemessen wird mit einer Wasserflasche an der Schnur und der Küchenwaage: Haltemoment am Waagebalken (100 mm), Moment bei Drehzahl mit einer Seiltrommel (Radius 20 und 10 mm) und Schrittverlust unter Last.

| | |
|---|---|
| ![Motorprüfstand](cad/renders/Motorpruefstand_iso.png) | ![Aufstellung an der Tischkante](docs/bauanleitung/quellen/motorpruefstand/bilder/06_test_a.png) |
| Halter, Motor und Waagebalken | Aufstellung an der Tischkante, Test A |

[Bauanleitung (PDF)](docs/bauanleitung/Bauanleitung_Motorpruefstand.pdf) · [Messungen](docs/motorvermessung.md) · [Stückliste](docs/stuecklisten/motorpruefstand.md)

## Prüfstand Schultergelenk J2

Der Prüfstand ist das spätere Schultergelenk in Originalgrösse. Er misst Umkehrspiel, Steifigkeit, Kriechen und Erwärmung des Antriebs, bevor der Arm konstruiert wird.

![Riementrieb des Prüfstands, rechte Wange ausgeblendet](cad/renders/J2_Pruefstand_Riementrieb.png)

Vom Motor (rechts) geht es über einen GT2-Riemen auf die erste Zwischenwelle, von dort über einen HTD-3M-Riemen auf die zweite und über einen HTD-5M-Riemen auf die grosse 90er-Scheibe am Abtrieb. Die Stufen 1 und 3 liegen in derselben Ebene, deshalb ist das Gelenk nur 56 mm breit. Zwei Spannrollen drücken von aussen auf die Riemenrücken.

| | |
|---|---|
| ![Prüfstand von schräg vorn](cad/renders/J2_Pruefstand_iso.png) | ![Prüfstand offen](cad/renders/J2_Pruefstand_offen.png) |
| Zusammengebaut, mit Messuhrhalter | Ohne rechte Wange |
| ![Ansicht von rechts](cad/renders/J2_Pruefstand_rechts.png) | ![Ansicht von oben](cad/renders/J2_Pruefstand_oben.png) |
| Von rechts: Zugangsbohrungen für die Schrauben | Von oben: zwei Riemenebenen, Motor aussen |

Für die Messung wird der Prüfstand auf ein Brett geschraubt und an der Tischkante festgezwungen. Am Hebel hängen bis zu 6,3 kg:

![Befestigung auf dem Grundbrett](docs/bilder/pruefstand_befestigung.png)

Mehr dazu: [Bauanleitung (PDF)](docs/bauanleitung/Bauanleitung_J2_Pruefstand.pdf) · [Beschreibung des Prüfstands](docs/pruefstand-j2.md) mit Teileliste, Montagefolge und Messablauf · [Druckeinstellungen](cad/export/stl/J2_Pruefstand/Druckeinstellungen.md).

### Elektronikgehäuse (Entwurf)

Ein Gehäuse für Netzteil, Arduino mit CNC-Shield, Netzeingang und Sicherung, mit festen Schraubpunkten und einer Haube über der offenen Klemmleiste des Netzteils (Berührschutz). Der Entwurf ist begutachtet (7/10) und für die Passproben reif, aber nicht druckfertig, bevor die Masse an den gekauften Teilen geprüft sind und ein Elektriker die 230-V-Seite freigegeben hat.

| | |
|---|---|
| ![Geschlossen](cad/renders/Elektronikgehaeuse_geschlossen.png) | ![Offen von oben](cad/renders/Elektronikgehaeuse_offen_oben.png) |
| Geschlossen: Netzblende vorne, Lüftung | Offen: Netzteil, Haube über der Klemmleiste, Dome für den Arduino |

Mehr dazu: [Beschreibung](docs/elektronikgehaeuse.md) · [Stückliste](docs/stuecklisten/elektronikgehaeuse.md) · [Gutachten](docs/reviews/2026-10-28-elektronikgehaeuse.md) · [GRBL-Einstellungen und Testprogramme](docs/grbl-j2.md) · [Messprotokoll](docs/messprotokoll-j2.md).

### Zubehör und Vorbereitung für später (Entwürfe, nichts gedruckt)

Sie wurden am 4. November von unabhängigen Gutachtern geprüft (drei Runden; die Noten gelten für das, was ohne die Kaufteile prüfbar ist). Alle Masse zu Kaufteilen (Schalter, ISO-Flansch, Magnete, Pogo-Pins, Kamera, Kettenglied) sind Startwerte; jedes Teil mit solchen Annahmen hat eine Probe oder eine Messvorschrift vor dem Druck.

- **Referenzschalter J2** ([Beschreibung](docs/zubehoer-j2.md)): Querträger mit Tasche für einen Mikroschalter KW12-3, der 0,4° vor dem mechanischen Anschlag auslöst (gerechnet, abhängig vom gekauften Schalter); dazu die Schalterprobe und eine Klemme für das Motorkabel. Der Querträger mit Schalter gilt nur für Messungen ohne grosse Last.
- **Greiferwechsler und Kamerahalter** ([Beschreibung](docs/werkzeugwechsler.md)): kinematische Kupplung (drei Kugeln in V-Nuten), Magnete, Pogo-Pins, Codierstift. Im CAD geprüft: Platten überschneiden sich nicht, Kugeln liegen in allen Nuten an, der Stift sperrt falsche Drehlagen. Die Haltekraft der Magnete reicht voraussichtlich nicht für 1 kg bei waagrechtem Werkzeug; die Magnetprobe liefert die Zahl.
- **Schiene: Kettenklemme** ([Beschreibung](docs/schiene-kabelfuehrung.md)): Notbehelf für eine Schleppkette ohne Anschlussstücke; besser ist die Kette mit Anschlussstücken zu kaufen. Die Rechnung zeigt zudem, dass 10 × 15 mm für alle Leitungen eines 6-Achs-Arms knapp ist.

Nicht gebaut und warum: ein Sicherungshalter für F1 ohne Löten (Reihenklemmen sind 57 mm tief, im Gehäuse sind 46 mm frei; [Befund](docs/elektronikgehaeuse.md)) und eine Drehmoment-Messvorrichtung (der Motorprüfstand und der Lasthebel messen es schon). Weitere offene Ideen: [Liste](docs/offene-ideen.md).

### Elektrik des Prüfstands (Entwurf)

Netzteil (Mean Well LRS-350-24) → Kfz-Sicherung 3 A → CNC-Shield mit TMC2209 → NEMA-17-Motor. Die 230-V-Seite ist ein Entwurf und wird von einem Elektriker geprüft, bevor etwas an Netzspannung angeschlossen wird. Das Schema gibt es zweimal aus derselben [Verdrahtungsliste](docs/schema/verdrahtung-j2.md): in KiCad (zum Lernen, [PDF](docs/schema/j2-pruefstand-kicad.pdf)) und in QElectroTech als Stromlaufplan (Datei `cad/qet/j2-pruefstand.qet`). Beide werden per Skript erzeugt.

![Stromlaufplan in QElectroTech](docs/schema/j2-pruefstand-qet-vorschau.png)

## Unterlagen

- [Konzept und Projektplan](docs/konzept.md)
- [Anforderungen](docs/anforderungen.md) und [Parameterliste](docs/parameter.md)
- [Lastrechnung](docs/lastrechnung.md)
- [Basis mit J1](docs/basis-j1.md) mit [Stückliste](docs/stuecklisten/basis-j1.md) und [Bauanleitung (PDF)](docs/bauanleitung/Bauanleitung_Basis_J1.pdf)
- [Stückliste der Kaufteile](docs/bom.md)
- [Prüfstand Schultergelenk J2](docs/pruefstand-j2.md) mit [vollständiger Stückliste](docs/stuecklisten/pruefstand-j2.md) und [Bauanleitung (PDF)](docs/bauanleitung/Bauanleitung_J2_Pruefstand.pdf)
- [Motorvermessung](docs/motorvermessung.md) mit [Bauanleitung des Motorprüfstands (PDF)](docs/bauanleitung/Bauanleitung_Motorpruefstand.pdf) und [Stückliste](docs/stuecklisten/motorpruefstand.md)
- [Verdrahtung](docs/verdrahtung.md)
- [Elektronikgehäuse J2](docs/elektronikgehaeuse.md) mit [Stückliste](docs/stuecklisten/elektronikgehaeuse.md)
- [Aufbauanleitung J2 (Lieferung bis erster Test)](docs/aufbauanleitung-j2.md)
- [GRBL-Einstellungen J2](docs/grbl-j2.md) und [Messprotokoll J2](docs/messprotokoll-j2.md) · [Messanleitung mit Bildern](docs/messung-anleitung.html) · [Bohrbild für das Grundbrett](docs/bohrbild-brett.html)
- [Zubehör J2](docs/zubehoer-j2.md) mit [Stückliste](docs/stuecklisten/j2-zubehoer.md) · [Schiene: Kabelführung](docs/schiene-kabelfuehrung.md) mit [Stückliste](docs/stuecklisten/schiene-kette.md) · [Werkzeugwechsler und Kamerahalter](docs/werkzeugwechsler.md) mit [Stückliste](docs/stuecklisten/werkzeugwechsler.md) · [Offene Ideen](docs/offene-ideen.md)

**Gutachten.** Jede Idee und jede Baugruppe wird von einem unabhängigen Gutachter mit 1–10 bewertet, höchstens drei Runden:

- [Gesamtkonzept](docs/reviews/2026-10-11-konzept.md) · [Detailkonzept](docs/reviews/2026-10-11-detailkonzept.md)
- [Antrieb von Schulter und Ellbogen](docs/reviews/2026-10-11-antrieb-j2-j3.md) · [Steuerung für 7 Achsen](docs/reviews/2026-10-11-steuerung-7-achsen.md)
- [CAD des J2-Prüfstands](docs/reviews/2026-10-12-pruefstand-j2.md) · [Motorprüfstand](docs/reviews/2026-10-14-motorpruefstand.md) · [Elektronikgehäuse](docs/reviews/2026-10-28-elektronikgehaeuse.md)
- [Zubehör J2](docs/reviews/2026-11-04-j2-zubehoer.md) · [Werkzeugwechsler und Kamerahalter](docs/reviews/2026-11-04-werkzeugwechsler.md) · [Kettenklemme](docs/reviews/2026-11-04-schiene-kette.md)

**Dateien zum Nachbauen.** Die Druckteile des Prüfstands liegen als STL unter `cad/export/stl/J2_Pruefstand/`, die Baugruppe als STEP unter `cad/export/step/`. Die Geometrie entsteht aus dem Skript `cad/skripte/j2_pruefstand.py`, das die Baugruppe in Fusion 360 aufbaut. Die Teile des Motorprüfstands liegen unter `cad/export/stl/Motorpruefstand/`, erzeugt von `cad/skripte/motorpruefstand.py`.
