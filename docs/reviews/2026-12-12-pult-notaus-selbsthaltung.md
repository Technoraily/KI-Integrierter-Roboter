# Gutachten: Not-Aus mit Selbsthaltung (Master-Pult und Elektronikgehäuse)

Datum 12.12.2026, **Runde 1** von höchstens 3. Gutachter: unabhängig (Elektrik/Maschinensicherheit, Hobby, beaufsichtigt, nicht zertifiziert). Geprüft: `docs/schema/notaus-selbsthaltung.png`, Zeichenskript, `docs/stuecklisten/pult.md`, `docs/verdrahtung.md`, `docs/elektronikgehaeuse.md`. Datenblätter wurden nicht gelesen. Alles, was nach Datenblatt oder Handbuch klingt, steht als **[unsicher]**, weil es aus dem Gedächtnis stammt und gemessen oder nachgelesen werden muss.

## Note: 5 von 10 (gut mit Potenzial, noch nicht freigegeben)

Der Grundgedanke stimmt: Spule über den Öffner, Selbsthaltung, Diode, zweiter Kanal nur für die Firmware, kein Wiederanlauf. Der Entwurf hat aber **einen Konstruktionsfehler**, der den Not-Aus in zwei Fällen aushebelt, und mehrere Schwächen, die mit Bauteilen für unter 5 CHF behoben sind. Mit den Änderungen unten wäre ich bei 7 bis 8.

## Befunde nach Schwere

### Kritisch

**K1. Der Quittier-Taster S2 schaltet die Motorspannung direkt, nicht nur die Spule.**
Knoten C ist zugleich Spule (85), Ausgang des Kontakts 87 und Motor-Power des Octopus. S2 legt +24 V (über F3 und die 22-AWG-Ader) direkt auf C. Folgen:
- **Not-Aus gedrückt und S2 gedrückt: C hat 24 V, der Octopus hat Motorspannung.** Die Spule hat keinen Rückweg (S1 offen), das Relais bleibt ab, die Motorspannung liegt trotzdem an, solange S2 gedrückt ist.
- **S2 verschweisst oder klemmt, oder Pin 4 und Pin 5 haben Schluss:** C ist dauernd 24 V. Not-Aus und Relais wirken nicht mehr auf die Motoren.
- **Jedes Quittieren schaltet erst den Einschaltstrom der Treiberkondensatoren über S2, F3 (1 A) und 22 AWG**, bevor das Relais (einige ms später) übernimmt. Das ist genau die Belastung, die einen kleinen Leuchttaster verschweisst (Kontaktdaten des Tasters unbekannt, 16-mm-Leuchttaster sind meist nur für wenige hundert mA ausgelegt **[unsicher]**). F3 kann dabei auslösen.
- Pult.md sagt «Taster schaltet nur das Relais»: das stimmt im Plan nicht.

Behebung (billigste sichere Lösung): Spulenplus von C trennen. Eine Diode **D3 (1N4007)** von 87 nach «H» (neuer Knoten = Spule 85 = Pin 5 = Optokoppler), Kathode an H. S2 speist weiter H. Dann kann S2 nur noch die Spule treiben, nie die Motoren (D3 sperrt von H nach C). Der Haltepfad läuft 87, D3, H, Spule. Spulenspannung dann etwa 0,7 V tiefer.

**K2. Ein einziger Kontakt, keine Erkennung eines verschweissten Kontakts.**
Fällt K1 ab, der Kontakt ist aber verschweisst, bleibt die Motorspannung an, ohne dass irgendetwas es merkt (PF3 meldet nur Alarm, der Arm hält dann bestromt). Bei 24 V Gleichstrom mit Kondensatoren-Einschaltstrom ist Verschweissen nicht abwegig. Behebung siehe Alternative B (zwei Kontakte in Reihe) oder Abschnitt «Rückmeldung».

### Hoch

**H1. Kurzschluss Pin 1 gegen Pin 3 (Spule gegen 0 V) überbrückt Kanal 1.** Der Not-Aus öffnet dann nichts am Relais; nur PF3 meldet Alarm. Ein gequetschtes Kabel reicht. Der Not-Aus ist nach diesem Fehler für die Motorspannung wirkungslos und der Fehler bleibt unbemerkt. Gegenmittel: Adern von Spule (Pin 1) und 0 V (Pin 3) nicht nebeneinander im Stecker anordnen (Pin 1 neben Pin 4/5, nicht neben Pin 3), ausserdem 8-adriges Kabel mit Kanal 1 im +24-V-Zweig und Kanal 2 im 0-V-Zweig der Spule (ein Einzelfehler überbrückt dann nicht beide). Die Version mit 8 Adern ist nur optional (Kabel 8 × 0,25 mm² etwa 5 CHF [unsicher], GX16-8 etwa 3 CHF [unsicher]).

**H2. 24 V auf PF3 bei Adernschluss zerstört den Eingang.** Pin 2 liegt im Kabel neben Pin 1, 4 und 5. Schluss Pin 2 gegen Pin 4/5, oder gegen Pin 1 bei offenem Not-Aus (dann liegt Pin 1 über die Spule auf etwa 24 V), legt 24 V an einen 3,3-V-Pin des STM32F446 (dessen Pins sind 5-V-tolerant, aber nicht 24-V-tolerant). Gegenmittel am Octopus-Ende: **Reihenwiderstand 1 bis 4,7 kΩ in die Ader und Z-Diode 3,3 V (oder TVS) nach GND**, dazu 10 nF gegen Störungen der Motorkabel. Kostet unter 1 CHF. Besser: PF3 über ein Optokoppler-Modul (wie am Pult) einlesen, dann ist der Eingang galvanisch getrennt.

**H3. Abschalten ohne Senke: Rückspeisung der Motoren in VMOT.** Öffnet K1, sind die Treiber (TMC2209, laut Datenblatt Versorgung begrenzt auf etwa 29 V **[unsicher, Datenblatt prüfen]**) ohne Netzteil. Fällt ein Gelenk herunter (J2 fällt ohne Strom ab etwa 6,6 Nm laut Messung), erzeugen die Motoren Spannung und laden die Kondensatoren hoch. Ein **TVS an Motor-Power im Gehäuse** (Standoff etwa 26 bis 28 V, unbedingt über der eingestellten Netzteilspannung; Wert aus Datenblatt wählen, ca. 1 bis 3 CHF) begrenzt das. Zuerst messen (siehe Tests), mit einem Opfertreiber.

**H4. Quittier-Taster klemmt: automatischer Wiederanlauf.** Klemmt S2 geschlossen, zieht K1 beim Entriegeln des Pilzes oder beim Einschalten sofort an. Die Anforderung «kein automatischer Wiederanlauf» gilt dann nicht. Das Restrisiko ist im Hobbybetrieb vertretbar, wenn S2 ein robuster Taster ist und der Bediener das beim Entriegeln im Blick hat (beaufsichtigt). Billige Verbesserung, ungetestet: **Bereitschaftsrelais K2** (zweites JD2912, 2,66 CHF) plus Öffnerblock an S2 (etwa 1 CHF): K2-Spule von +24 V über den Öffner von S2 und über Kanal 1 nach 0 V; K2-Arbeitskontakt in Reihe zu S2. K2 ist nur angezogen, wenn S2 losgelassen und S1 zu ist; ein klemmender S2 hat K2 abgeschaltet, also kein Anlauf. Das Zeitverhalten (K2 darf nach dem Öffnen des S2-Öffners noch so lange anliegen, bis K1 hält, etwa 10 bis 20 ms) ist nicht belegt, **nur nach Test einbauen**. Sauber löst es ein Sicherheitsrelais mit überwachtem Reset (Alternative C).

### Mittel

**M1. Kontakt JD2912 bei 24 V Gleichstrom.** Kfz-Relais sind meist für 12/14 V Gleichstrom bemessen; die 40 A gelten dort, bei 24 V Gleichstrom ist die Schaltleistung deutlich kleiner **[unsicher, Datenblatt des gekauften Typs prüfen, Angaben auf Billigrelais sind oft optimistisch]**. Belastung hier: (a) Einschalten auf Kondensatoren: kurze, hohe Spitze, prellt, Verschweissgefahr; (b) Ausschalten mit laufenden Motoren: Strom ist der Zulaufstrom der Treiber (kleiner als die Summe der Motorströme), induktive Energie bleibt grösstenteils in den Treibern. Lichtbogen bei etwa 24 V und wenigen A ist beherrschbar, bei Dauerstrom nahe der Nennlast nicht. Gegenmittel: Strom im Betrieb messen (Zangenamperemeter oder Multimeter in Reihe), Kontakt um mindestens Faktor 3 überbemessen, Einschaltstrom begrenzen (NTC oder Vorladewiderstand sind aufwendig; erst messen, ob nötig).

**M2. Spule am Motorstrang.** Im Entwurf hängt die Spule an C, also am Motorstrang. Rückspeisung und Spannungseinbrüche der Motoren wirken direkt auf die Spule (Abfall bei Einbruch unter die Abfallspannung, Überspannung bei Rückspeisung). Mit D3 ist die Spule vom Motorstrang entkoppelt (nur noch eine Diodenstrecke), die Haltespannung sinkt um 0,7 V. Anzugs- und Abfallspannung des gekauften Relais messen (Typisch Anzug unter 75 % und Abfall über 10 % der Nennspannung **[unsicher]**). Dauerspannung der Spule (oft 110 bis 120 % der Nennspannung **[unsicher]**) gegen die am LRS-350-24 eingestellte Spannung (V ADJ bis etwa 28 V **[unsicher]**) prüfen.

**M3. Freilaufdiode verlängert die Abfallzeit.** Mit 1N4007 über der Spule fällt das Relais typisch mehrfach so langsam ab wie ohne (Grössenordnung 10 bis 40 ms statt unter 10 ms **[unsicher]**). Für einen Hobby-Not-Aus mit beaufsichtigtem Betrieb vertretbar. Schneller: Diode in Reihe mit einer Z-Diode (z. B. 1N4007 plus 27-V-Z-Diode, **nur wenn die Spulenspannung im Fall der Z-Spannung unkritisch ist**) oder TVS-Diode. Abfallzeit messen (Oszilloskop oder Handy-Zeitlupe als Näherung).

**M4. F2 3 A und Kabel.** F2 3 A stammt aus dem J2-Prüfstand (ein Motor). Für den ganzen Arm (7 Treiber, J2/J3 mit stärkeren Motoren) muss die Absicherung aus dem gemessenen Dauer- und Spitzenstrom neu bestimmt werden; das gilt auch für die Leitung Netzteil, Kontakt 30/87, Octopus (mindestens 1 mm², nicht aus dem Pultkabel). 3 A löst bei gleichzeitiger Bewegung aller Achsen vermutlich aus **[Vermutung, Strom messen]**.

**M5. F3 1 A und Spulenstrom.** Der Spulenstrom des 24-V-JD2912 liegt eher bei 70 bis 100 mA als bei 150 bis 300 mA (typischer Spulenwiderstand 250 bis 350 Ω **[unsicher]**: Widerstand der echten Spule messen). Die Pultader (22 AWG, etwa 0,33 mm²) trägt das ohne Probleme. F3 darf auf 0,5 A sinken. Zusätzlich in die Pin-5-Ader eine Sicherung oder einen rückstellenden PTC (0,5 A), weil die Haltediode D3 aus dem ungesicherten Zweig hinter F2 speist (siehe Kurzschluss Pin 5 gegen Pin 3).

**M6. PF3-Polarität, Pull-up, Firmware [unsicher].** NC-Schleife nach GND ist im Ruhezustand «Low». grblHAL wertet die Steuereingänge standardmässig als «aktiv Low». Ohne Invertierung (Einstellung `$14`, Bit für Reset/E-Stop) meldet der Octopus im Ruhezustand sofort Alarm. Die internen Pull-ups müssen aktiv sein (`$17` nicht für PF3 abschalten), sonst gibt eine gebrochene Ader keinen Alarm. Prüfen, ob die Firmware den Eingang als E-Stop (`ESTOP_ENABLE`) und nicht als einfachen Reset behandelt. Alles im Machbarkeitstest, Punkt 5 in `docs/verdrahtung.md`.

**M7. Octopus: Motorspannung getrennt von Logik [unsicher].** Nach meiner Erinnerung hat der Octopus (Pro) getrennte Eingänge für Board/Heizer («POWER») und für die Motorspannung («MOTOR POWER», mehrere Gruppen, eventuell je Gruppe ein Anschluss). Die Logik (5 V/3,3 V) kommt vermutlich aus dem Boardeingang. Wenn ja: Boardeingang direkt hinter F2, nur Motor-Power-Gruppen an K1, damit Firmware und USB bei Not-Aus leben und Alarm melden. Gilt es nicht (alles über einen Eingang), startet der Octopus bei jedem Quittieren neu. Das ist sicher, aber der Positionsverlust ist dann «gratis»; trotzdem muss jede Motor-Power-Gruppe, die Strom führt, an K1. **Schaltplan des Octopus Pro V1.0 gegen die Annahme prüfen, bevor verdrahtet wird.**

### Niedrig

- **L1.** Der Optokoppler zeigt nach der Änderung «K1 hält oder S2 gedrückt», nicht «Motorspannung liegt an». Reicht für die Anzeige. Für «Motorspannung wirklich an» ein zweites Optokoppler-Modul am Octopus-Eingang (Reserve PB6/PB7/PC0) oder ein Spannungsteiler auf einen ADC-Pin.
- **L2.** Leuchttaster im Pult sind 6-V-Typen (pult.md 2.5): die Lampe nie an 24 V. Der Optokoppler-Eingang 3,6 bis 30 V ist ok, Vorwiderstand im Modul prüfen.
- **L3.** Ob die LA155A-Kontakte «zwangsöffnend» sind (Kontaktöffnung auch bei verschweisstem Kontakt), ist unbekannt. Vorausgesetzt, nicht belegt. Mindestlast 24 V bei 0,1 A: Kontakte sind dafür geeignet **[unsicher]**.
- **L4.** Ein Not-Aus «stromlos» heisst bei J2/J3: Arm fällt (ohne Bremse etwa 6,6 Nm Abfallmoment). Das ist keine Elektrikfrage, aber die Doppelwellen-Motor-Bremse (`doppelwellen-motor-link`) gehört zum Konzept, bevor jemand neben dem Arm sitzt.
- **L5.** Kein Wiederanlauf nach Netzausfall: im Entwurf erfüllt (K1 fällt ab, Quittieren nötig). Gut.

## Logik in allen Zuständen (Entwurf wie gezeichnet)

| Zustand | Ergebnis | Bewertung |
|---|---|---|
| Einschalten, S1 zu | K1 ab, C = 0 V, kein Strom für Motoren | ok |
| S2 drücken, S1 zu | Spule zieht an, K1 hält über 87, C = 24 V | ok |
| Halten | Selbsthaltung über 30/87 | ok |
| Not-Aus (S1 offen) | Spule stromlos, K1 fällt ab, C fällt (Kondensatoren), PF3 offen = Alarm | ok |
| Entriegeln | K1 bleibt ab | ok |
| **Not-Aus und S2 gedrückt** | **C = 24 V über S2, Motoren unter Spannung** | **Fehler K1** |
| Stecker ab | Spule stromlos, PF3 offen (Alarm, wenn Pull-up) | sicher |
| Ader Pin 1 / 3 | Spule stromlos | sicher |
| Ader Pin 2 | PF3 floating oder hoch: Alarm nur mit Pull-up, Invertierung | bedingt (M6) |
| Ader Pin 4 oder 5 | S2 wirkungslos, K1 kann nicht anziehen; Anzeige falsch | sicher |
| **Schluss Pin 4 gegen 5** | **C dauernd 24 V, Not-Aus wirkungslos** | **Fehler K1** |
| **Schluss Pin 1 gegen 3** | Kanal 1 überbrückt, K1 bleibt, PF3 meldet nur Alarm | Fehler H1 |
| Schluss Pin 1 gegen 4 | 24 V auf Pin 1: Spule rückwärts, D1 leitet von Pin 1 nach C: **C wird 24 V** (Motor-Power ohne K1), F3 bis zum Auslösen belastet | Fehler (mit D3 behoben) |
| Schluss Pin 2 gegen 4/5/1 | 24 V am PF3 | Fehler H2 |
| S2 verschweisst | siehe K1; mit D3: Anlauf beim Entriegeln | H4 |
| Kontakt 30/87 verschweisst | Motorspannung bleibt, kein Hinweis | K2 |

Mit D3 und den Änderungen unten sind Schluss 4/5 und Schluss 1/4 für die Motorspannung ungefährlich (Spule wird nur schwach oder gar nicht gespeist), H1 und H4 bleiben als bekanntes Restrisiko.

## Änderungen am Schaltplan (konkret)

1. **D3 1N4007** zwischen Kontakt 87 (Anode) und neuem Knoten H (Kathode). H = Spule 85, Pin 5, Optokoppler, S2-Ausgang. Motor-Power bleibt allein an 87.
2. **D1 1N4007 (oder Diode + Z-Diode) direkt an den Spulenklemmen 85/86**, nicht an C.
3. **F3 auf 0,5 A**, dazu **Sicherung oder PTC 0,5 A in Pin 5** zwischen H und GX16.
4. **PF3: Reihenwiderstand 2,2 kΩ, Z-Diode 3,3 V nach GND, 10 nF** direkt am Octopus; Pull-up bestätigen, `$14` setzen.
5. **TVS an Motor-Power** (Standoff über Netzteilspannung, unter Treiberlimit), nach Messung.
6. **Steckerbelegung:** Pin 1 (Spule) und Pin 3 (0 V) nicht benachbart legen; Pin 2 (PF3) nicht neben 24-V-Adern, oder 8-adrig mit Trennung.
7. **Octopus:** Boardspannung getrennt hinter F2 (nach Prüfung), Motor-Power-Gruppen an 87. Leitung F2 bis Octopus aus dem Strom bemessen (mindestens 1 mm²).
8. Plan und `pult.md` anpassen: «Taster schaltet nur das Relais» gilt erst nach D3.
9. Optional: Bereitschaftsrelais K2 gegen klemmendes S2 (nur nach Test); Rückmeldung «Motorspannung an» an Reserve-Eingang.

## Alternativen mit Preisgrössenordnung (Schätzung, ungeprüft)

- **A. Wie Entwurf plus D3 und Schutzbauteile (empfohlen als erster Schritt):** unter 5 CHF zusätzlich. Ein Kontakt, kein Schweisserkennung.
- **B. Zwei Relais mit parallelen Spulen** (K1 JD2912 für Motorspannung, K2 JD2912 als Haltekontakt und zweiter Kontakt in Reihe zur Motorspannung, Rückmeldung über die Hilfskontakte): etwa 3 bis 6 CHF mehr, redundant, ein verschweisster Kontakt wird durch den zweiten abgeschaltet (der Fehler wird nur erkannt, wenn man ihn misst). Oder ein 2-poliges Leistungsrelais 24 V mit Sockel (z. B. Omron MY2-Klasse, etwa 8 bis 15 CHF mit Sockel, **nur 5 A bis 10 A Nennstrom, zum gemessenen Motorstrom passend prüfen**).
- **C. Sicherheitsrelais-Modul mit überwachtem Reset und Querschlusserkennung** (Pilz, Schmersal, Omron; neu etwa 60 bis 150 CHF, gebraucht billiger; günstige Fernostmodule sind unbelegt): löst H1 und H4 sauber, übersteigt das Budget; erst bei Betrieb ohne Beaufsichtigung oder bei Nutzung mit Dritten.
- **D. DC-Schütz 24 V** (zum Beispiel 9-A-Klasse, etwa 30 bis 50 CHF): bessere Gleichstrom-Schaltleistung (mit Löschkammern, Datenblatt prüfen), sinnvoll nur, wenn die Messung (M1) den Relaiskontakt ausschliesst.
- **Halbleiterschalter (MOSFET) als Not-Aus-Trenner:** nicht empfohlen, weil ein defekter MOSFET meist durchlegiert (leitend bleibt).
- **Funkenlöschglied (RC-Glied) über dem Kontakt:** bei Gleichstrom mit Kondensatorlast selten nötig; ein Leckstrom durch RC hält die Treiber leicht unter Spannung. Wenn nötig, besser TVS an der Last.

## Offene Messungen und Tests

1. Spulenwiderstand, Anzugs- und Abfallspannung des gekauften JD2912 (Multimeter, Netzteil V ADJ vorsichtig absenken; Anzug und Abfall notieren).
2. **Schlüsseltest:** Not-Aus gedrückt, S2 gedrückt: Spannung an Motor-Power-Klemme muss 0 V bleiben (vor und nach D3).
3. Abfallzeit K1 mit D1 (und mit Z-Diode) messen; Spannungsabfall von C nach Abschalten (Voltmeter oder Oszilloskop).
4. Motorstrom im Betrieb (alle Achsen, Spitze) und Einschaltstrom beim Schliessen von K1 (Zangenamperemeter, Oszilloskop falls vorhanden **[Bestand klären]**); Kontaktwiderstand nach 100 Schaltspielen.
5. Rückspeisung: Gelenk von Hand abfahren, Motor-Power-Spannung mit Peak-Hold-Multimeter, erst mit Opfertreiber (billige TMC2209).
6. Aderbruch-Test je Pin (abziehen, Ader trennen) und Querschluss je Aderpaar mit Klemmleitungen, **bei abgeschalteter Motorspannung und gezogenem Octopus-Eingang PF3** (nur Verhalten von K1 und Meldung am Pult beobachten).
7. grblHAL: Invertierung (`$14`), Pull-up (`$17`), `ESTOP_ENABLE`, Alarm bei Aderbruch Pin 2, Verhalten beim Entriegeln.
8. S2 klemmend simulieren (Klebeband): Anlauf beim Entriegeln beobachten; dann Variante K2 testen (Zeitverhalten).
9. Octopus Pro V1.0: Schaltplan oder Boardbild, ob Boardversorgung und Motor-Power getrennte Eingänge haben (M7).
10. LA155A: Zwangsöffnung prüfen (Pilz drücken, Block mit Ohmmeter beobachten; nur wirklich belegt mit Datenblatt).

## Entscheid Runde 1

Note 5. Änderungen 1 bis 4 und 6 einarbeiten, danach **Runde 2** (Ziel mindestens 8).

---

## Runde 2

Datum 12.12.2026, **Runde 2** von höchstens 3. Gleicher Gutachter-Rahmen. Geprüft: Protokoll Runde 1, überarbeiteter Schaltplan (PNG und Zeichenskript, Diodenrichtungen und Knoten im Skript nachgezählt), `docs/stuecklisten/pult.md`. Keine Datenblätter gelesen; Werte aus dem Gedächtnis stehen als **[unsicher]**. Entscheid des Nutzers (ein Kontakt, K2 nur nach Test, optional) wird respektiert und nur als Restrisiko bewertet.

### Note: 7 von 10 (gut, ein neuer Befund N1 vor Freigabe beheben, dann 8)

### Schaltplan: Logik gezeichnet richtig
- D3: Anode an C (87), Kathode an H. Richtig. D1: Anode an 86, Kathode an H, also Freilauf über der Spule, ausserhalb des Steckers (S1 öffnet keinen induktiven Strom mehr, Verbesserung). Z 3,3 V: Kathode an PF3, Anode an 0 V. Richtig. PTC sitzt hinter dem Knoten H (D3, Spule, D1, dann PTC, Pin 5). Richtig. Octopus Motor-Power und TVS nur an C. Richtig. Optokoppler am Pult an H hinter dem PTC.
- Kleinigkeit: Titel noch «Entwurf nach Gutachten Runde 1»; `pult.md` Zeilen 29 und 127 sagen noch «Schaltung noch offen».

### Befunde Runde 1: Stand
- K1 (S2 schaltet Motoren): behoben. Not-Aus plus S2 gibt C = 0 V, weil D3 von H nach C sperrt.
- K2 (ein Kontakt): bewusst offen, als Restrisiko benannt (Entscheid Nutzer). Siehe Empfehlung R2 unten.
- H1 (Schluss Pin 1 gegen 3): nur **teilweise** gemindert. Pin 2 dazwischen trennt nur im Stecker (Lötkelche, Schmutz, Wasser). Im 5-adrigen Kabel gibt es keine feste Reihenfolge; ein Quetschen überbrückt 1, 2 und 3 gemeinsam. Bleibt Restrisiko: Not-Aus wirkt auf K1 nicht, nur PF3 meldet Alarm. Ehrlich so nennen.
- H2 (24 V auf PF3): behoben (R, Z, 10 nF). Rechnung: bei 24 V Schluss 9,4 mA, bei 28 V 11,2 mA; Verlust im Widerstand 0,2 bis 0,28 W, **R mindestens 0,5 W** (0,25 W ist bei 28 V überlastet). Z-Diode 30 bis 40 mW ok.
- H3 (Rückspeisung): TVS im Plan, Wert nach Messung. Als offen benannt, ok.
- H4 (S2 klemmt): Restrisiko benannt, ok (beaufsichtigt).
- M2 (Spule am Motorstrang): **nicht wirklich behoben**, siehe N1.
- M5 (F3 0,5 A, PTC): umgesetzt. Spulenstrom plus Optokoppler liegt deutlich unter 0,5 A **[Spulenwiderstand messen]**. PTC-Nennspannung muss mindestens 24 V (besser 30 V oder mehr) betragen **[unsicher, am gekauften Typ prüfen]**; Haltestrom sinkt im warmen Gehäuse.
- M1, M3, M4, M6, M7, L1 bis L5: unverändert offen, stehen unter «Messen». Kein Fehler des Plans.

### Neue Befunde

**N1 (hoch). D3 leitet von C nach H: C kann die Spule selbst anziehen lassen.** Die Aussage «Spule vom Motorstrang entkoppelt» stimmt nur in einer Richtung. Ist C nach dem Abfallen von K1 noch geladen (Treiberkondensatoren, Entladezeit unbekannt, vermutlich Sekunden bis Minuten, wenn nur Ruhestrom der Treiber zieht **[Annahme, messen]**) und wird der Pilz schnell entriegelt (S1 zu), fliesst Strom von C über D3 und die Spule über Pin 1 und S1 nach 0 V. Liegt C − 0,7 V über der Anzugsspannung (typisch etwa 75 % der Nennspannung, also um 18 V **[unsicher]**), zieht K1 **ohne S2** wieder an und hält dann über das Netzteil: automatischer Wiederanlauf, genau das, was die Schaltung verhindern soll. Gleiches gilt bei Rückspeisung eines fallenden Gelenks (J2 fällt ab etwa 6,6 Nm), wenn S1 geschlossen ist. Behebung billig: **Entladewiderstand von C nach 0 V** (zum Beispiel 2,2 kΩ, 1 W: etwa 0,26 W Dauerverlust; Zeitkonstante mit angenommenen 1 mF etwa 2 s, Kapazität und Zeit messen), sodass C nach dem Abfallen in unter einer Sekunde unter etwa 8 V fällt. Bleibt der Widerstand unwirksam (zu langsam), ist die Schaltung ohne Wirkung gegen das Quittier-Fenster. Zusätzlich im Test: Not-Aus, sofort entriegeln, Spannung an C mitlesen; K1 darf nicht anziehen. Der Entladewiderstand lastet C dauernd mit rund 11 mA: unkritisch.

**N2 (mittel). Haltespannung hängt am Motorstrang.** Ein Spannungseinbruch auf C (Netzteil an der Strombegrenzung, Anlaufspitze aller Achsen) unter die Abfallspannung lässt K1 unter Last abfallen (sicher, aber lästig, Lichtbogen am Kontakt); ein Einbruch kurz vor der Abfallgrenze kann klappern. Haltespannung ist C − 0,7 V (etwa 23,3 V bei 24 V), das ist unkritisch gegenüber Dauerspannung der Spule **[Spulenangabe unsicher]**; bei V ADJ über etwa 26 V Dauerspannung der Spule prüfen. C unter Volllast mit dem Multimeter (Min-Max) messen. Beim Quittieren mit sehr kurzem Tastendruck kann das Prellen des Kontakts vor Selbsthaltung die Spule kurz unterbrechen; D1 hält den Fluss einige ms, Nuisance, kein Sicherheitsproblem.

**N3 (mittel, latent). D3 durchlegiert (Kurzschluss) bleibt unbemerkt.** Dann ist K1-Fehler aus Runde 1 wieder da (Not-Aus plus S2 gedrückt gibt Motorspannung). Einzelfehler, bleibt wie beim verschweissten Kontakt unentdeckt. Gegenmittel ohne Zusatzteile: **Schlüsseltest (Not-Aus plus S2, C muss 0 V bleiben) bei Inbetriebnahme und danach regelmässig**, ins Protokoll aufnehmen. D3 durch 1N5408 (3 A) statt 1N4007 ersetzen, falls ein Schluss am Pin 5 (siehe unten) D3 belastet **[Diodenwerte unsicher]**.

### Kombinationen und Aderbruch (Schaltplan wie gezeichnet)

| Fall | Ergebnis | Bewertung |
|---|---|---|
| Pin 4 gegen Pin 5 | S2 überbrückt, K1 zieht bei geschlossenem S1 sofort an (kein Quittieren). Not-Aus wirkt weiter. | Restrisiko wie H4, aber dauerhaft und unbemerkt. **Einschalttest**: S1 zu, nichts gedrückt, K1 muss abgefallen bleiben. |
| Pin 1 gegen Pin 4 | S1 offen: 24 V an 86, D1 leitet nach H, Spule fast spannungslos, K1 fällt oder bleibt ab. D3 sperrt, C bleibt 0 V. S1 zu: F3 (0,5 A) schliesst über S1 kurz, F3 löst (S2 dann tot). | sicher |
| Pin 1 gegen Pin 5 | Spule überbrückt, K1 kann nicht anziehen oder fällt ab. | sicher |
| Pin 5 gegen Pin 3 (0 V) | H nahe 0 V, K1 zieht nicht an; bei laufendem K1 fällt er ab, weil H zusammenbricht. Kurzer Strom über D3 und PTC, bis K1 fällt (einige 10 ms) und PTC auslöst. | sicher (D3 belastet, N3) |
| Pin 1 gegen Pin 3 | Kanal 1 überbrückt, K1 bleibt, nur PF3 meldet Alarm. | Restrisiko H1 |
| Pin 1 gegen Pin 2 (durch Spule) | Pin 2 und Pin 1 hängen über die Spule an H. Strom über 2,2 kΩ und Z: etwa 8 mA, weit unter Anzug und Halten, K1 fällt oder bleibt ab. PF3 steht auf 3,3 V = Alarm. | sicher (Strom gerechnet, Spulenwerte unsicher) |
| Pin 2 gegen Pin 4 oder 5 | PF3 durch R und Z auf 3,3 V begrenzt, Alarm. | sicher (R mindestens 0,5 W) |
| Pin 4 und 5 und 1 zusammen | Wie 4 gegen 5, K1 hält nur, wenn S1 zu ist. Not-Aus öffnet S1: Spule aus. | wie 4/5 |
| Aderbruch Pin 1 oder 3 | Spule stromlos, K1 fällt. | sicher |
| Aderbruch Pin 2 | PF3 über Pull-up hoch = Alarm, wenn Pull-up aktiv und Invertierung gesetzt (M6, noch nicht getestet). | bedingt |
| Aderbruch Pin 4 | S2 tot, K1 kann nicht anziehen. | sicher |
| Aderbruch Pin 5 | S2 tot, **Optokoppler zeigt «aus», obwohl K1 hält** (H nur im Gehäuse). Anzeige falsch. | Anzeige, nicht Sicherheit |

### Weitere Hinweise
- PTC und F3 sind nicht selektiv (gleicher Strompfad bei Schluss Pin 5); ob Schmelzsicherung oder PTC zuerst anspricht, ist egal, beide lassen nur S2 tot. Nur bei F3-Auslösung ist Austausch nötig.
- Der Pegel auf PF3 bei Pull-up und Z 3,3 V mit 2,2 kΩ in Reihe muss am Octopus mit Multimeter geprüft werden (Z-Leckstrom knapp unter 3,3 V kann den Hochpegel senken; muss über der Schaltschwelle des Eingangs liegen **[Wert unsicher]**).
- Beim JD2912 gibt es meist neben 87 einen Öffneranschluss 87a **[Typ prüfen]**: 87a öffnet, wenn der Anker (auch verschweisst) in Arbeitsstellung bleibt. Als Spiegelkontakt auf einen Reserve-Eingang gelegt (über Teiler) erkennt das einen verschweissten Kontakt bei abgefallener Spule (Kosten nahezu null). Optional, ungetestet.

### Empfehlungen (vor Freigabe)
1. **N1: Entladewiderstand an C einzeichnen und einbauen, Entriegel-Test.** Das hebt die Note auf 8.
2. R2: «Rückmeldung C» (Spannungsteiler oder zweiter Optokoppler auf Reserve-Eingang) nicht optional, sondern empfohlen: PF3 Alarm und C hoch länger als einige hundert ms bedeutet «Kontakt verschweisst oder Schluss Pin 1 gegen 3», Pult/Firmware zeigt Warnung. Das macht den gewählten einen Kontakt deutlich verträglicher (Kosten unter 2 CHF).
3. Tests ergänzen: Einschalttest (Pin 4 gegen 5), Schlüsseltest regelmässig, Entriegel-Fenster, C unter Volllast, PF3-Pegel.
4. Text und Plan nachführen: R 0,5 W, Titel, `pult.md` «Schaltung noch offen».

### Entscheid Runde 2
Note 7. Mit N1 behoben (Entladewiderstand eingezeichnet und Entriegel-Test bestanden) gilt 8. Eine kurze Runde 3 nur zur Kontrolle von N1, falls der Nutzer sie will; sonst nach Einarbeiten von N1 und Tests freigabefähig als Hobby-Not-Aus (beaufsichtigt, nicht zertifiziert).

---

## Runde 3

Datum 12.12.2026, **Runde 3** von höchstens 3 (letzte). Geprüft: Protokoll Runde 1 und 2, Schaltplan (PNG) und Zeichenskript (R3 von C nach 0 V, PF3-R 0,5 W, Titel Runde 2). Keine Datenblätter gelesen, keine Kapazitäten oder Spulenwerte bekannt; Werte aus dem Gedächtnis oder Annahmen sind **[unsicher]**. Entscheid des Nutzers (ein Kontakt) wird respektiert.

### Note: 8 von 10 (freigabefähig für beaufsichtigten Hobbybetrieb, nicht zertifiziert, unter der Bedingung «Entriegel-Test bestanden»)

### N1: nur abgeschwächt, nicht ausgeschlossen
- Die Verdrahtung ist richtig: R3 hängt an C (Knoten 87/D3-Anode/Octopus), nicht an H. Die Spule am Quittieren (S2 speist H, D3 sperrt) wird von R3 nicht belastet; R3 belastet nur C. Haltespannung (C minus 0,7 V an H) und Einschalten ändern sich nicht: R3 liegt hinter dem Kontakt, nimmt dort 24 V / 2,2 kΩ = 10,9 mA (0,26 W; bei 28 V 0,36 W), das ist gegenüber 1 W Nennleistung genug Reserve und für den Kontakt vernachlässigbar.
- **Korrektur an meiner Runde 2:** Dort stand, C falle «in unter einer Sekunde unter etwa 8 V». Das stimmt für 1 mF **nicht**: τ = 2,2 kΩ · 1 mF = 2,2 s, von 24 V auf 8 V dauert 1,1 · τ = 2,4 s. Die Kapazität der Treiber und des Octopus an C ist unbekannt (nicht gemessen), also ist τ unbekannt.
- Massgebend ist nicht 8 V, sondern die Anzugsspannung der Spule (Annahme etwa 75 % der Nennspannung = 18 V **[unsicher]**, messen): K1 kann nur anziehen, wenn C minus 0,7 V darüber liegt. Von 24 V auf etwa 18,7 V dauert t = τ · ln(24/18,7) = 0,25 τ (bei 1 mF etwa 0,55 s, bei 3 mF etwa 1,7 s). **Wer den Pilz schneller als dieses Fenster aus- und wieder entriegelt, kann K1 weiter ohne S2 anziehen.** Beim Anziehen zieht die Spule (Widerstand 250 bis 350 Ω **[unsicher]**, viel kleiner als 2,2 kΩ) C zusätzlich herunter; ein Anzug braucht aber nur einige 10 ms, dann hält das Netzteil.
- Wirkung: das Wiederanlauf-Fenster ist von «Sekunden bis Minuten» auf «Bruchteile von τ» verkleinert. Ein schnelles Drehen des Pilzes ist üblicherweise nicht unter etwa einer halben Sekunde möglich, aber das ist eine Annahme, keine Messung. Das ist dieselbe Risikoklasse wie «S2 klemmt» (H4): beaufsichtigt vertretbar, aber ehrlich als Restrisiko zu nennen, nicht als «behoben».
- Rückspeisung (fallendes Gelenk bei geschlossenem S1): R3 mit 11 mA begrenzt nichts. Ob die Generatorspannung der Motoren über die Treiber C auf Anzugsniveau hebt, ist ungemessen. Das ist H3 (TVS, Messung); N1 deckt es nicht ab.
- Billigerer Hebel falls die Messung nicht reicht: R3 kleiner (zum Beispiel 680 Ω bei etwa 0,85 W Dauerverlust, dann Bauteil mit 3 W und Wärme im Gehäuse beachten) verkürzt τ um den Faktor 3. Nicht einzeichnen, solange der Test besteht.

### Neue Fehler durch R3
- R3 offen (Bruch, kalte Lötstelle): N1 ist wieder voll da, **unbemerkt** (Einzelfehler). Gegenmittel nur der wiederkehrende Entriegel-Test (siehe unten). R3 kurz (Schluss): C ist dauernd 0 V, K1-Kontakt schliesst auf Kurzschluss, F2 löst aus: laut, aber sicher.
- Keine Auswirkung auf PF3, den Optokoppler am Pult (hängt an H) oder die Not-Aus-Wirkung. Die Schaltlogik aus Runde 2 ist unverändert richtig.
- PF3-Widerstand 0,5 W ist nach meiner Rechnung (9,4 mA bei 24 V, 11,2 mA bei 28 V = 0,2 bis 0,28 W) in Ordnung.

### N2, N3, Restrisiken: ehrlich benannt?
- **N2 (Haltespannung am Motorstrang, Einbruch lässt K1 unter Last abfallen):** im Plan nicht genannt, durch R3 nicht verändert. Bleibt offen: C unter Volllast messen.
- **N3 (D3 durchlegiert, unbemerkt):** im Plan nicht genannt. Bleibt offen: Schlüsseltest (Not-Aus plus S2: C muss 0 V bleiben) bei Inbetriebnahme und regelmässig.
- Der «Offen»-Text im Bild nennt Restrisiken S2 klemmt, Schluss Pin 1 gegen 3 und einen Kontakt, aber **nicht** das Rest-Fenster von N1, N2, N3 und nicht die Rückspeisung. Schritt 5 im Bild («K1 bleibt abgefallen») gilt nur, wenn C beim Entriegeln schon unter der Anzugsspannung liegt. Der Satz «1 und 3 sind getrennt durch 2» beschreibt nur die Steckerbelegung, nicht das Kabel (Quetschung überbrückt 1, 2, 3 gemeinsam).

### Bedingungen für die Freigabe (Note 8 gilt nur mit diesen)
1. **Entriegel-Test:** Not-Aus drücken, Pilz so schnell wie möglich entriegeln, K1 darf nicht anziehen; dabei C mit Multimeter (Min-Max) oder Oszilloskop mitlesen. 10-mal, auch mit dem schnellsten Entriegeln, das möglich ist.
2. **τ messen:** Spannung an C nach dem Abfallen in Sekunden notieren und mit der gemessenen Anzugsspannung vergleichen; Zeit von 24 V bis zur Anzugsspannung ins Protokoll (daraus folgt das echte Fenster).
3. Schlüsseltest (D3), Einschalttest (Pin 4 gegen 5), C unter Volllast, Anzug/Abfall der Spule, Rückspeisung mit Opfertreiber, Abfallzeit: wie in Runde 1 und 2 aufgeführt.
4. Plan und Text nachführen: Restrisiken N1-Fenster, N2, N3, Rückspeisung in «Offen» ergänzen; Schritt 5 einschränken.
5. Empfohlen unverändert: Rückmeldung C auf einen Reserve-Eingang (Warnung bei C hoch und PF3 Alarm).

### Entscheid Runde 3
Note 8, freigabefähig als beaufsichtigter Hobby-Not-Aus, nicht zertifiziert, **wenn** der Entriegel-Test besteht und die Restrisiken oben im Plan stehen. Besteht der Test nicht, R3 verkleinern (oder Kapazität an C messen und neu bewerten); eine weitere Runde ist dann nur für diese Änderung nötig. Für unbeaufsichtigten Betrieb oder Dritte nicht geeignet (Alternative C aus Runde 1).
