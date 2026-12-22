# Basis mit J1 (Bauraummodell V2.2, Stand 09.12.2026, Gutachten Runde 2: 8/10)

CAD: `cad/skripte/basis_j1.py` (Fusion, Komponente `Basis_J1`; V1 in `basis_j1_v1.py`). Prüfungen: `montage_basis.py` (Endzustand, Drehung ±170°, alle Einschiebewege, Werkzeugzugang) und `kollision.py`. Stückliste: [stuecklisten/basis-j1.md](stuecklisten/basis-j1.md). Gutachten: [Runde 1](reviews/2026-11-26-basis-j1.md), [Runde 2](reviews/2026-12-09-basis-j1-r2.md). Renders: `cad/renders/basis_j1_v2_*.png`.

## Aufbau

- **Grundplatte** (ein Druckteil):
  - Achteck Ø 184 mit **fest stehendem, hohlem Lagerzapfen** (Ø 30 mm frei für die Kabel, Vorgabe ≥ 25) und 7 Rippen (5 × 10 mm).
  - Nach hinten eine Lasche für den Bock der Zwischenwelle.
  - Sie wird mit **8 Holzschrauben** auf die Holzplatte geschraubt: 4 bei r 70 und 4 bei r 40. Die bei r 40 liegen unter der Nabe und kommen vor ihr hinein.
  - Kabelfenster nach +y (24 × 10,5 mm, z 5,5–16).
- **J1-Lagerung:** zwei Dünnringlager **6810** (50 × 65 × 7) mit 40 mm Abstand in **O-Anordnung**.
  - Die Innenringe werden zusammengedrückt: unten durch den Bund (Ø 53), oben durch den Spannring.
  - Die Aussenringe liegen an den Schultern der Nabe (Ø 62, berühren die Dichtungen nicht).
  - **Vorspannung über einen O-Ring 50 × 1,5 (NBR)** in einer Nut 2,0 × 0,6 mm im Spannring (aussen Ø 56).
  - Der Spannring wird mit 3 × M3 × 10 **auf Block** gegen die Zapfenoberkante gezogen. Über dem Lager hat er 0,5 mm Freistich und berührt das Lager nur über den O-Ring (ca. 27 % verpresst).
  - Die Kraft ist damit wiederholbar und nicht «nach Gefühl». Der Spannring ist Teil der Passprobe.
- **Nabe = Drehteller** (ein Druckteil, grau):
  - Unten die **3M-Scheibe mit 80 Zähnen** (echtes Zahnprofil; Borde mit senkrechter Stufe für die Riemenkante, darüber Kegel, seit 09.12.), oben der 12-eckige Teller r 72.
  - Halbmond, Mitnehmer und oberer Bord haben 45°-Kegel bzw. -Keile. Die Nabe wird kopfüber ohne Stützen gedruckt.
  - Das untere Lager wird **von unten** eingepresst (Bohrung darunter Ø 66), das obere von oben.
  - Dazu der **Halbmond** (halber Ring r 37–44, Rampen ab r 40) für den Endschalter und ein **Mitnehmer** für den festen Anschlag.
- **Schnittstelle zur Säule** (gleich bei jeder späteren Basis):
  - Lochbild 4 × M5 bei (45, ±20), (−50, 20) und (−60, −8) (geändert 04.12. und 05.12.2026, vorher Ø 120; hinten links wegen der Kabelrinne verschoben), die Muttern sitzen unten im Teller.
  - Zentrierzapfen der Säule **Ø 65,0 in der Nabenbohrung Ø 65,2, höchstens 8 mm tief, innen ≥ Ø 58 frei**. Darunter steht der feste Spannring (Schraubenköpfe bis z 94), und die drehende Säule darf ihn nicht berühren.
- **Antrieb 20:1:**
  - Stufe 1: **GT2 20:80**, Riemen 240 mm, Achsabstand 67,3.
  - Stufe 2: **3M 16:80**, Riemen **318 mm (106 Zähne)**, 15 mm breit, Achsabstand 81,3. Damit liegt die Zwischenwelle ausserhalb des Tellers und kann von oben eingeschoben werden. Am 16er-Ritzel greifen 6,0 Zähne.
  - Der Motor **17CS04A-170E** hängt im Kasten unter der Motorplatte (PETG), 1 mm über dem Boden.
- **Zwischenwelle:**
  - 8 mm mit D-Flächen für die Madenschrauben, zwei 608.
  - Sie sitzt in einem **zweiteiligen Bock**: Der untere Teil mit Rücken steht auf der Lasche, der obere Arm wird flach gedruckt und mit 2 × M3-Senkschrauben und 2 Stiften aufgesetzt.
  - Befestigt mit 4 Langlöchern und M3-Muttern unten in der Lasche.
- **Spannen:**
  - **Stufe 2:** Bock **nach hinten (−x)** ziehen, mit der Spannschraube M3 × 16 aus dem festen Klotz hinter dem Bockrücken (bei y 35). Die Spannung bleibt so stehen und kriecht nicht zurück.
  - **Stufe 1:** Motor in den Langlöchern der festen Motorplatte nach hinten ziehen (Weg 4 mm vor bis 6 mm zurück, wie bei 3D-Druckern). Die Platte ist seit 02.12. mit 4 runden Löchern fest verschraubt (vorher wanderte sie 7 mm, ihre Langlöcher schnitten zwei Streifen ab).
  - Sollspannung (Richtwert, gerechnet mit geschätzter Riemenmasse, nicht geprüft):
    - 3M ca. **70 N**: freie Länge 75 mm schwingt mit ca. **270 Hz**. Bei 50 N könnte der Riemen überspringen, bevor der Motor Schritte verliert (Gutachten Runde 2).
    - GT2 ca. **20 N**: freie Länge 64,5 mm schwingt mit ca. **300 Hz**.
    - Messen mit einer Handy-App («belt tension», Gitarrenstimmer).
- **Endschalter J1:**
  - KW11 mit Rolle, **liegend** auf einem kleinen **Schalterhalter** vorne (+x). Der Schalter wird am Tisch mit 2 × M2 × 12 aufgeschraubt (Muttern unten im Halter).
  - Der Halter wird von vorne auf den Absatz der Grundplatte geschoben und mit 1 × M3 × 10 waagrecht festgeschraubt. Unter dem Teller kommt man von oben nicht an den Schalter, von vorne schon (Gehäuse ab).
  - **KW11 ausgemessen (07.12.2026, Anleitung `docs/messung-kw11.html`):** Gehäuse 19,9 × 9,5 × 6,4 mm, Rolle Ø 4,7, Rolle frei 10,0 mm über der Gehäusekante, Klick bei 7,5 mm (also nach 2,5 mm Weg), Rollenmitte 0,6 mm vom Gehäuseende, M2-Löcher 9,5 mm auseinander.
  - Weil die Rolle am Ende sitzt, liegt das Gehäuse nach −y (y −19,3 bis +0,6), damit die Rolle genau auf 0° steht. Schalter 1 mm höher (z 39,5), damit die Rolle über dem Bordkegel der Nabe läuft (0,5 mm Luft).
  - Die Rolle steht frei bei r 40,5. Der Halbmond (r 44) drückt sie 3,5 mm (Klick nach 2,5 mm, also 1,0 mm Reserve). Die Rampen beginnen bei r 40, damit die Rolle nie an eine Stufe stösst (174–186° und 348–360°, Steigung ca. 24°).
  - Nachgerechnet (Rolle als Kreis, Rechnung 07.12.): Klick bei 8,5° (Referenzflanke; **am Gerät 3,5°**, `grbl-j1.md`) und bei 178° (also hinter dem Anschlag 173,1°, 4,9° Reserve). Bei ±173,1° ist der Zustand eindeutig. **H3 gemessen (08.12.2026): 6,0 mm**, also 4,0 mm Weg bis zum Anschlag (nötig ≥ 3,8 mm): ok.
  - Der **Halbmond** drückt ihn, solange J1 auf der einen Seite steht (0° bis 180°). Aus dem Schalterzustand ist sofort klar, auf welcher Seite der Arm steht. Die **Referenz ist die Flanke bei 0°**, also in der Mitte des Bereichs. Die Referenzfahrt geht nie an den Rand.
  - **Fester Anschlag:** Der Mitnehmer an der Nabe trifft einen Finger bei 25°, seitlich vom Schalter.
    - Er greift zwischen ±171° (noch frei) und ±176° (greift), im CAD geprüft.
    - Der Pfosten ist massiv (r 52–70, 16 mm breit). Bei 1,0 A Motorstrom (ca. 104 N am Finger) ergibt das ca. 6 MPa Biegung, PLA hält quer zu den Schichten 15–25 MPa.
    - Fällt der Schalter aus, reisst so trotzdem kein Kabel ab.
  - **Seitenerkennung im CAD geprüft:** Der Schalter ist gedrückt für J1 +5° bis +175° und frei für −5° bis −175°.
  - **Schaltweg einstellen:** Zwischen der Halterlasche und dem Absatz liegt 1 Scheibe M3 (0,5 mm). **Nur 1 oder 2 Scheiben** verwenden: Mit 2 drückt der Halbmond 3,0 mm (0,5 über dem Klick), mit 1 sind es 3,5 mm. Mit 0 Scheiben wären es 4,0 mm, dann läuft der Hebel auf Block (H3 6,0 mm). Im CAD geprüft (`montage_basis.py` Punkt 6): 3,5 mm.
- **Kabelweg:**
  - Aus dem Zapfen durch das Fenster nach +y, unter der Nabe (10,3 mm frei, z 5,0 bis 15,3; das Bündel muss flach **höchstens 8,5 mm** hoch liegen), entlang y 40–50 nach hinten.
  - Mit **2 Kabelbindern durch die Ösen** in der Grundplatte flach niederhalten, damit nichts an der drehenden Nabe streift.
  - Über die Bocklasche (z 15–26) in den Kasten zum Steckerfeld.
  - Im CAD als Platzhalterkörper geprüft: Er wird bei keiner Drehlage berührt.
- **Steckerfeld:** Platzhalter im Kasten (+y-Seite). Das Kabel zum Octopus führt hinten durch eine **Kabelverschraubung M16** (bei y 30).
  - Bauraum an der +y-Wand (09.12.): bei y 51–54 nur bis **z 26**, darüber liegen die 60°-Keile der Motorplatten-Auflagen (bei y 54 ab z 26,6). Der Platzhalter ging vorher bis z 30 und schnitt die Keile.
- **Schalen** (tragen nichts):
  - **Sockelgehäuse** und **Farbring** sind zweiteilig (links/rechts), weil der Teller grösser ist als ihr Loch.
  - Halt mit Magneten an der Grundplatte und an der vorderen Fuge, 2 Zylinderstifte richten aus.
  - Die **Kastenkappe** (weiss, massiv modelliert, mit 15 % Füllung gedruckt) sitzt mit 4 Magneten.
  - Die Zylinderstifte werden **im Gehäuse festgeklebt**, nicht in der Grundplatte.
  - Alle Magnete 6 × 3 (28 Stück). Magnet-Buckel sitzen auf 60°-Konsolen, die aus der Wand bzw. Ecke wachsen (30.11.: vorher frei beginnende Kegel = Insel, brauchten Stützen). Waagrechte Löcher (Kabelaustritt, Quermagnet) als Tropfen mit 60°-Flanken. Motorkasten und Sockelgehäuse drucken ohne Stützen; übrig sind nur Brücken (Kabelloch-Deckel 8,7 mm, Magnettaschen-Böden Ø 6,2 mm).

## Rechnung

- **Kippmoment auf die Lager:**
  - Höchstens ca. 12–15 Nm (grösstes J2-Moment 11,8 Nm laut `lastrechnung.md` plus Säule).
  - Das gibt bei 40 mm Abstand ca. **375 N radial je Lager**.
  - Ein 6810 trägt laut Katalog ca. 6 kN (nicht im Datenblatt geprüft), also grosse Reserve. Flächenpressung im PLA-Sitz ca. 0,8 N/mm².
- **Riemenkräfte J1:**
  - Mit vollem Motorstrom wären beide Riemen überlastet: 8,4 Nm am Gelenk ergeben 3M 220 N (zulässig 168 N) und GT2 66 N (zulässig 44 N).
  - J1 braucht nur Beschleunigung, ca. **1,5 Nm** (0,4 kg·m² × 2 rad/s² + Reibung).
  - **Darum Motorstrom J1 auf 1,0 A begrenzen** (ca. 5 Nm am Gelenk): 3M 131 N, GT2 39 N, beide unter der Grenze. Bei einem Zusammenstoss verliert der Motor Schritte, bevor ein Riemen Schaden nimmt.
  - Die 608 der Zwischenwelle liegen nur mit dem Aussenring auf (Freigang Ø 13 im Bock), der drehende Innenring schleift nicht.
- **Kippsicherheit des ganzen Roboters:**
  - Mit 1 kg ausgestreckt kippt er um die Vorderkante einer 300 × 250-Platte mit ca. 7,8 Nm.
  - Basis, Motor und Platte halten nur ca. 3–4 Nm dagegen.
  - **Die Holzplatte muss mit 2 Schraubzwingen am Regal festgemacht oder angeschraubt werden.** Lose aufgestellt kippt der Arm.
- **Spiel J1:** gleich gebaut wie J2 (vorgespannte Riemen, gemessen unter 0,01°). Für J1 ist das erwartet, aber **nicht gemessen**.

## Montage (Reihenfolge einhalten, sonst passen die geschlossenen Riemen nicht)

Mit Bildern: [Bauanleitung Basis J1 (PDF)](bauanleitung/Bauanleitung_Basis_J1.pdf), Bilder aus `cad/skripte/anleitung_basis_bilder.py`, PDF aus `bauanleitung/quellen/basis_j1/pdf_erzeugen.py`.


1. **Einsätze und Muttern vor dem Anschrauben:**
   - Einschmelzgewinde: Zapfen 3, Bock 3 (2 oben im Rücken, 1 hinten im Rücken für die Spannschraube), Kasten 4, GT2-80-Scheibe 2.
   - Absatz vorne: 1 Einschmelzgewinde waagrecht für den Schalterhalter.
   - **4 M3-Muttern** von unten in die Lasche (Tropfen Kleber).
   - 4 M5-Muttern unten in den Teller **einkleben** (sonst drückt die Schraube sie heraus).
   - Welle: 2 D-Flächen 0,5 mm tief anfeilen. GT2-Scheibe: Mitte **42,5 mm** vom unteren Wellenende. 3M-Ritzel: seine Nabe liegt **28 bis 39 mm** vom unteren Ende; Welle trocken aufstecken, durch das Gewindeloch anzeichnen, dann feilen.
2. Grundplatte (8 Holzschrauben) und Kasten (3 Holzschrauben) auf die Holzplatte schrauben, Holzplatte am Regal festmachen.
3. Unteren Bockteil mit 608 auf die Lasche setzen, **2–3 mm nach vorne (+x) geschoben** (4 × M3 × 10 mit Scheibe, locker). Die **Spannschraube** M3 × 16 mit **4 Scheiben M3** (2 mm) unter dem Kopf, oder M3 × 14 mit 1 Scheibe, durch den Klotz (nur Durchgangsloch, kein Gewinde) in den Einsatz im Rücken nur ansetzen; gespannt wird erst in Schritt 9.
4. Unteres 6810 **von unten** in die Nabe drücken.
5. **3M-Riemen um die Nabenscheibe legen**, Nabe mit dem Mitnehmer **seitlich (−y)** von oben auf den Zapfen setzen (genau nach hinten bleiben bei vorgeschobenem Bock nur 0,25 mm zur GT2-80). Den Riemen dabei nach hinten zum Bock führen.
6. Anschlagring (2 mm) von oben in die Nabe legen, breite flache Seite nach oben; er setzt sich in die Schräge unter dem Lagersitz. Dann oberes 6810 von oben in die Nabe und auf den Zapfen drücken. **Vorher messen:** Oberkante Innenring zur Zapfenoberkante soll bündig sein (0 ± 0,1 mm, Messschieber-Tiefenmass); steht der Ring vor oder zurück, stimmt die O-Ring-Vorspannung nicht. O-Ring in den Spannring legen, Spannring mit 3 × M3 × 10 **bis auf Block** anziehen. (Später mit der Säule J2: Kern der Kabel-Uhrfeder darauf, dann 3 × **M3 × 12**.)
7. Den oberen Bockarm (mit 608) **ca. 11 mm über dem Bock von hinten einschieben** und dann auf die 2 Stifte absenken. Von oben geht es nicht, weil der Teller darüber liegt. Mit 2 × M3 × 16 Senkkopf festschrauben.
8. Die Welle von oben durch das obere 608 schieben und dabei der Reihe nach aufreihen:
   - Distanzring oben.
   - GT2-80-Scheibe, **den GT2-Riemen vorher umlegen**.
   - 3M-Ritzel, **es muss im 3M-Riemen liegen**.
   - Distanzring unten, dann ins untere 608.

   Danach die Madenschrauben auf die D-Flächen anziehen.
9. Stufe 2 spannen: Spannschraube anziehen, bis die Sollspannung erreicht ist, dann die 4 Bockschrauben festziehen.
10. Motor unter die Motorplatte (4 × M3 × 10 mit grosser Scheibe, nur leicht), GT2-20-Ritzel auf die Welle, Platte mit Motor in den Kasten und mit 4 × M3 × 10 festschrauben. Motor nach vorne, GT2-Riemen auflegen, Motor nach hinten spannen, Motorschrauben festziehen.
11. Endschalter am Tisch auf den Halter schrauben (2 × M2 × 12, Muttern unten). Den Halter mit der Rolle voran von vorne auf den Absatz schieben und mit M3 × 10 festschrauben. Kabel anstecken.
12. Gehäusehälften aufsetzen (Stifte, Magnete), Farbring aufsetzen, Kappe aufsetzen.

**Abnehmen der Schalen** (für Service): zuerst die Kappe, dann den Farbring, dann jede Gehäusehälfte 4 mm anheben (Stifte), 3 mm nach vorne und seitlich wegziehen. **Riemenwechsel 3M:** Der Riemen umschliesst den Zapfen. Dafür müssen Arm und Nabe herunter, das ist bei dieser Bauart normal.

## Prüfung 09.12.2026 (Fusion, basis_j1.py + montage_basis.py + saeule_j2.py)

- `montage_basis.py`: alle Punkte ok (Endzustand, Drehung ±170°, Anschlag ±176° greift, Montagewege 3a–3h, Werkzeugzugang, Wand um 13 Einsätze).
  - Neu als gewollt eingetragen: Presssitz 6810 auf dem Zapfen (CAD Ø 50,25 gegen 50,0) und der KW11-Hebel, den der Halbmond wegdrückt (3,7 mm³, Grenze 5 mm³). Der Hebel ist in freier Lage modelliert.
- **Säule J2 auf der Basis:** J1 gedreht −180…+180° (15°-Schritte) gegen alle festen Basisteile: keine Berührung. Zentrierring Ø 65 (innen Ø 59, 6 mm tief) und Lochbild M5 passen.
- **Uhrfeder-Kern** (fest auf dem Spannring, M3 × 12): berührt keine drehenden Säulenteile. Die Köpfe der Spannringschrauben sitzen dann auf dem Kern, nicht mehr auf dem Spannring.
- **Schalen:** Sockelgehäuse, Farbring und Kastenkappe gegen die drehende Hülle Schulter V6 (±180°): keine Berührung.

## Offen

- **Passprobe 6810** zuerst:
  - Sitz Ø 65,2 (08.12. bestanden) und Zapfen Ø 50,25 (08.12.: Ø 49,9 war zu lose, kam als 49,55 heraus) mit 3 Einsätzen, dazu 3 Magnettaschen und der echte Spannring mit O-Ring.
  - Die Einsätze vor dem Messen setzen.
  - Danach die Masse im Skript nachführen.
- **3M-16-Ritzel eingearbeitet (08.12.2026):** gemessen 29,0 mm (Bord 1,5, Zähne 15,6, Übergang 1,0, Nabe 10,9 Ø 18, kein oberer Bord). Einbau mit der Nabe oben: GT2-80 sitzt 0,5 mm höher, Distanzring_oben ist 2,0 mm, die 3M-Zähne der Nabe liegen 1,7 mm tiefer (z 17,8–33,8). Die Rippen sind ab r 31 nur noch 13,5 mm hoch (Nabe beginnt bei 15,3).
- GT2-20-Ritzel: Die Zähne müssen mit der GT2-80 fluchten (z 55–66, also 11–22 mm über dem Motorflansch). Im CAD angenommen: Nabe Ø 16 unten (5,5–11 mm über dem Flansch), Zähne 11 mm, Bord 0,8 oben. **Am echten Ritzel nicht gemessen.**
- Steckerfeld konstruieren (mit der Säule, wenn die Kabelzahl feststeht). Kabelschlaufe für ±170° in der Säule.
- **Gutachten R2 K1, Innenring 6810 auf dem Zapfen:** Die Last dreht mit dem Arm, der Innenring steht (Umfangslast). Üblich ist dann ein fester Sitz. Der Zapfen ist auf Schiebesitz ausgelegt. Bei 0,1 mm Spiel wären das ca. 0,14° Kippen, am Flansch (450 mm) ca. 1,1 mm. **Nutzer 09.12.: Das 6810 sass auf dem Probezapfen perfekt** (kein Spiel spürbar). Zapfen bleibt Ø 50,25, Grundplatte freigegeben. Beobachten: Zeigt J1 nach dem Einlaufen Spiel (Arm wackelt am Teller), Lagerkleber Loctite 641 (lösbar, ca. 10 CHF) auf den Zapfen.
- Motorschrauben M3 × 10: Gewindetiefe am Motor messen (ungeprüft).
- **Druckabbruch Nabe (09.12. abends):** Der flache Absatz Ø 62/65,2 unter dem oberen 6810 war kopfüber gedruckt ein 1,6-mm-Überhang, der Druck brach dort ab (ca. 23,5 mm Höhe). Jetzt 61°-Schräge in der Nabe plus loser **Anschlagring** (r 30,5–32,55, 2 mm, aussen passende Schräge), der den flachen Anschlag für den Aussenring gibt (O-Anordnung: der Absatz trägt die Vorspannung). Gleich mitgezogen: unterer Riemenbord 61°-Kegel bis r 39,2 statt flacher Stufe (Führung unten übernimmt der Bord des 3M-Ritzels), Kegel über Bord oben, Halbmond und Mitnehmerkeil von 45° auf 61°, Kegel jetzt auch über der Rampe 174–180°. Prüfung: Überhang ≥ 61° mit feinem Netz nur noch Brücken über den Zahnlücken, 1 Körper, Montageprüfung 1–6 grün.
- **Spannschraube (09.12. nachgerechnet):** M3 × 16 mit nur 1 Scheibe sass 0,5 mm vor der Spannlage am Grund der 6-mm-Bohrung auf (Spalt Klotz–Rücken im CAD 1,0 mm, gespannt ca. 0,4–1,0). Gedruckter Bock: 4 Scheiben (2 mm) unter den Kopf → 0,4 mm Luft bei Spalt 0,4, 3 mm im Gewinde bei Spalt 3. Oder M3 × 14 + 1 Scheibe (0,9 mm Luft, 2,5 mm im Gewinde bei Spalt 3). Skript/STL Bock_unten: Bohrung jetzt 10 tief.
- Aus Gutachten R2 bewusst offen: Klotz der Spannschraube 12 mm lang; Wand um die Einsätze im Zapfen innen 2,5 mm (seit Runde 1 so).
