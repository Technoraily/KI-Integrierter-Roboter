# Gutachten Druckbarkeit Säule J2: Rücken, Fuss, Boden, Deckel Rinne

- **Datum:** 15.12.2026
- **Runde:** 1
- **Geprüft:** `cad/export/stl/Saeule_J2/Schale_Ruecken.stl`, `Schale_Fuss.stl`, `Boden.stl`, `Deckel_Rinne_Boden.stl` (selbst eingelesen), `cad/skripte/saeule_j2_ruecken_fuss.py`, `saeule_j2.py` (Magnetlagen, Joch), `Druckeinstellungen.md`. Zielgerät: BambuLab A1, 0,4-mm-Düse, «0.20mm Standard @BBL A1», texturiertes PEI.
- **Methode:** `druckpruefung.py` (alle 4 «OK», Bilder angesehen). Dazu eigene Prüfung: Voxel 0,2 × 0,2 × 0,2 mm, Schicht für Schicht «neues Material über Luft» (mehr als 0,2 mm pro Schicht über die Vorschicht hinaus), Inseln, Facettenneigung, Schwerpunkt und Auflage. Schnittbilder an allen gemeldeten Stellen angesehen. Koordinaten = STL-Koordinaten (Drucklage, z = Aufbau, Bett z = 0).
- **Note gesamt: 6 / 10** (gut mit Potenzial; Boden und Deckel fertig, Rücken und Fuss je eine Stelle, die wie vorgesehen ohne Stützen nicht sauber druckt)

**Wichtig zur Druckprüfung:** `druckpruefung.py` wertet die Neigung der Dreiecke aus. Eine **waagrechte Unterkante**, an der zwei 45°-Flächen zusammenlaufen (Kiel, Dach quer zur Wand), sieht für sie wie «45°, ok» aus, beginnt aber im Druck als freie Linie in der Luft. Die beiden Hauptbefunde unten sind genau solche Kanten; die Prüfung meldet sie deshalb nicht. Vorschlag: Schichtprüfung «neues Material über Luft / Insel» (wie hier gemacht) in `druckpruefung.py` aufnehmen.

## Gemessene Grundwerte

| Teil | Körper | Masse (mm) | Bauraum A1 | 1. Schicht | Flächen nach unten flacher als 45° (nicht auf Bett) |
|---|---|---|---|---|---|
| Schale_Ruecken | 1 | 91,0 × 87,0 × 69,2 | ok | 6,5 cm² | 0 (alle Dächer und Kiele genau 45,0°) |
| Schale_Fuss | 1 | 26,0 × 69,2 × 99,7 | ok | 2,3 cm² | 214 mm² mit 19,7° (Streifen vorn, F2) |
| Boden | 1 | 152,1 × 92,0 × 19,0 | ok | 71,4 cm² | Leisten-Unterseiten z 4,0 (gewollt, mit Stützen) + Nut Ø 65 |
| Deckel_Rinne_Boden | 1 | 31,9 × 35,5 × 5,0 | ok | 6,9 cm² | nur Nasen-Unterkanten 0,3–0,4 mm (unkritisch) |

## Schale_Ruecken – Note 6, wie vorgesehen (ohne Stützen) **nicht sauber druckbar**; mit 1 gemalten Stütze druckbar

Positiv (gemessen): Lage auf der Seite ist richtig gewählt; jede Schicht ist der gleiche 2-mm-Wandring, alle Fensterdächer und Kiele sind 45,0°. Steht sehr stabil: Auflage 6,5 cm², umhüllende Fläche 54 cm², Schwerpunkt (x −10,7 / y 1,3 / z 33,8) 34 mm innerhalb der Auflage. Brim 5 mm reicht. Magnettaschen (2 Joch, 1 Bodenleiste) sind waagrechte Tropfen mit Spitze nach oben und von der Stirnfläche her zugänglich.

**R1 (Hauptbefund, Insel):** Der obere Joch-Magnetzapfen (Achse in y, bei x 5,0 / z ≈ 56) hängt mit seinem 45°-Kiel in das grosse Fenster der Rückwand (Fenster x −0,4 … 13,3, z 20 … 49,2, Wand y −43,2 … −41,2). Die Kielspitze liegt bei **z 49,53, x 5,0, y −42,98 … −39,90 (3,1 mm lang)**, das Fensterdach dort aber erst bei z 54,5. Der Kiel beginnt also frei in der Luft und wächst 2,55 mm (≈ 13 Schichten) als Insel, bis er bei x 2,44 / z 52,08 bzw. x 8,5 / z 53 das Dach erreicht. Bambu meldet das ohne Stützen als «schwebende Bereiche». Folge (Vermutung): ein Fadenknäuel bzw. eine ausgefranste Kielunterseite; kleines Risiko, dass ein losgerissener Klumpen den Druck stört. Funktion des Magneten bleibt vermutlich erhalten.
Behebung: (a) sofort im Slicer mit dem Stützen-Maler eine einzelne Stütze unter die Kielspitze setzen (steht auf der Fensterunterkante z 20, dafür «nur auf Druckbett» aus); oder (b) im CAD den Zapfen vor dem Fensterschnitt einfügen und das Fensterdach so legen, dass die Kielspitze auf einer 45°-Flanke beginnt (Fensteroberkante bei x 0 um ca. 5 mm tiefer, z ≈ 44,5), oder einen 45°-Steg vom Fensterrand zur Kielspitze.

**R2 (klein, Kragarm):** Rechts vom Zapfen ist das Fensterdach waagrecht: z 54,4 von x 9,3 bis zur offenen Vorderkante x 13,3 (3,8–4 mm frei auskragend, nur an einem Ende gehalten); quer zur Wand ein 45°-Giebel. Kurz genug, druckt mit leichtem Durchhang. Ursache wie F1 (siehe dort).

**R3 (klein, Wand):** Über der Magnettasche ist die Wand am Zapfenscheitel nur **0,62 mm** (Taschenspitze z 60,98, Zapfen aussen 61,6; gleich beim unteren Zapfen). Tropfen r 3,1 hat die Spitze bei 4,38 mm, der Zapfen r 5. Unter der Regel 1,2 mm; druckt evtl. als offener Schlitz. Funktion unkritisch (Magnet sitzt im runden Teil). Behebung: Zapfen r 5,5 oder Tropfenspitze bei r 4,0 abflachen.

## Schale_Fuss – Note 5, wie vorgesehen **nicht sauber druckbar**; mit 1 gemalten Stütze + Brim innen/aussen druckbar

**F1 (Hauptbefund, Kragarm in der sichtbaren Seitenwand):** Die Seitenwand y −34,6 … −32,6 (nur diese Seite) hat unten hinten ein Fenster (z 0 … 10, linke Kante 45° von x −8,4 / z 5,4 bis x −3,8 / z 10,0). Die Oberkante des Fensters ist **waagrecht bei z 10,0 von x −3,82 bis x 12,98 = 16,8 mm**, offen zur unteren Schalenkante (x 13), also ein **frei auskragendes Wandstück 16,8 × 2 mm**, das in der Luft beginnt (nicht eine Brücke: nur ein Ende gehalten). Das 45°-Dach liegt hier quer zur Wanddicke (Giebel von z 10,0 an den Wandflächen bis z 11,0 in der Wandmitte) und hilft nicht. Die Facettenprüfung sieht nur 45° und meldet nichts. Folge (Vermutung, typisch PLA): die ersten Schichten hängen durch und rollen sich auf; ausgefranste Kante an der sichtbaren Seitenwand; ein hochstehender Faden kann an diesem 100 mm hohen, schmal stehenden Teil die Düse fangen.
Behebung sofort: Stützen-Maler, eine Stütze unter diese Kante (10 mm hoch, steht auf dem Bett, «nur auf Druckbett» geht hier). Behebung im CAD: Fensteroberkante in der Wandebene als 45°-Pultdach, das von x −3,8 zur offenen Kante hin steigt (bis z ≈ 27 bei x 13), oder das Fenster nicht bis zur offenen Kante durchziehen. **Vermutete Ursache (nicht in Fusion nachgeprüft):** `dach_kasten()` schneidet zwei Walmdächer; das Dach quer zur Wand (Spannweite nur Wanddicke + 2 × 4,6 mm) begrenzt die Höhe, und durch das Durchziehen an der offenen Kante (±20 mm) steigt das Dach in der Wandebene nicht mehr im Fenster. Betrifft vermutlich jedes «durchgezogene» Fenster (auch R2).

**F2 (mittel, flacher Überhang vorne innen):** An der Innenseite der Front, wo der 45°-Innenkeil endet, bleibt ein Streifen **x 9,8 … 12,98, y −31,2 … 31,2, z 96,5 … 97,7 mit 19,7° zur Waagrechten** (2 Dreiecke je 107 mm², zusammen 214 mm² = die in den Druckeinstellungen genannten «ca. 2 cm²»). Er wächst pro Schicht 0,4–0,6 mm über die Vorschicht und endet an der freien Unterkante (x 13): also keine Brücke, sondern ein 3 mm langer, sehr flacher Überhang. Wand dort 2,0 mm. Die Angabe «druckt als kurze Brücke» in `Druckeinstellungen.md` stimmt so nicht. Folge (Vermutung): leichter Durchhang/Aufrollen der inneren Unterkante um ca. 0,3–0,5 mm, nicht sichtbar; Risiko gering. Behebung: Keil bis an die Kante führen (innere 45°-Fase bis Aussenfläche) oder Kante innen 45° anfasen.

**F3 (mittel, Standfestigkeit):** Auflage nur **2,32 cm²** (U aus 2-mm-Rändern; links fehlt wegen F1 die Seitenwand in den untersten 10 mm, dort nur ein 1,5-mm-Stummel), umhüllende Fläche 10,6 cm². Schwerpunkt (Voxel) bei x −3,1 / y 1,2 / **z 54,4**, nur **5,6 mm** innerhalb der Auflagehülle → Kippwinkel ca. 6°. Das A1 ist ein Bettschieber (Bett fährt in Y). Brim 8 mm ist nötig und reicht vermutlich; Empfehlung: Brim-Typ **«innen und aussen»** (das U ist offen, aussen allein hält die Innenkanten nicht), Teil so lassen, dass die 69-mm-Seite parallel zur Y-Achse (Fahrrichtung Bett) liegt, wie exportiert. Optional Aussenwand-Beschleunigung für das Teil senken. Ohne Brim: nicht drucken.

**F4 (klein, Kiele):** Die Kielspitzen der 2 vorderen Magnetzapfen (y ±16, z 68,6, x −8,1 … 5,1 = 13,2 mm) und des Gegenmagnet-Buckels (y 0, z 67,2, x −8,1 … −1,7 = 6,4 mm) beginnen als waagrechte Linien, die nur an der Wand gehalten sind (kein Inselbefund, aber Kragarm). Üblich druckbar mit leichtem Durchhang am freien Ende (Vermutung ≤ 0,5 mm), innen, Funktion unkritisch.

**F5 (klein, Wand):** Wie R3: Wand über den Taschen der Zapfen y ±16 nur **0,62 mm** (Taschenspitze z 80,08, Zapfen 80,70; ebenso hinterer Zapfen y 16, z 10,0/10,6). Buckel Riemenschutz: 1,62 mm, ok.

Positiv: Taschen alle als Tropfen mit Spitze nach oben, von der Stirnseite zugänglich; Innenkeil genau 45°; Wände 2,0 mm.

## Boden – Note 8, **druckbar**

- Die 4 Leisten hinten (Unterseite z 4,0) sind wie beschrieben nur mit Stützen druckbar: zwei sind **Inseln** (x −58,2 … −16,2, y ±35 … ±46, je ca. 4,4 cm²), zwei Kragarme bis 6,8 mm. Stützfläche ca. 14–19 cm², 4 mm hoch, auf dem Bett: in Ordnung.
- **B1 (Hinweis, prüfen):** Die Nut des Zentrierrings (Ring, ca. 3 mm breit, z 0 … 2, nach unten offen, Mitte ca. x 25 / y 0) hat eine flache Decke. Mit «Stützen an, Baum (auto), nur auf Druckbett» kann Bambu dort ebenfalls Stützen in die Nut setzen (Vermutung; hängt davon ab, ob die Nut als Brücke erkannt wird). Stützen in einer 3 × 2-mm-Nut aus PETG sind kaum sauber zu entfernen und stören den Ringsitz. **In der Vorschau prüfen**, sonst Stützen-Sperre über die Nut malen (oder nur «Stützen-Verstärker» unter die Leisten malen statt auto). Die Nutdecke selbst ist eine 3-mm-Brücke, druckt ohne Stütze.
- **B2 (Hinweis):** PETG-Stützen haften stark. Oberer Z-Abstand 0,2–0,25 mm lassen. Die gestützte Leisten-Unterseite ist Auflage der M3-Köpfe: nach dem Entfernen entgraten.
- Rastrille (0,35 tief) an den Rinnenwänden: Überhang 0,35 mm pro Kante, unkritisch. Rinnenwände 11 mm hoch, ≥ 1,6 mm dick, ok. 1. Schicht 71 cm², Haftung kein Thema.

## Deckel_Rinne_Boden – Note 9, **druckbar**

Deckelfläche unten (6,9 cm²), Schürzen 1,6 mm, Nasen 0,3 mm Überhang (z 3,6), keine Inseln, keine Brücken. Nichts zu ändern.

## Übersicht

| Nr. | Teil | Ort (STL, mm) | Grösse | Gewicht | Vorschlag |
|---|---|---|---|---|---|
| R1 | Rücken | Kielspitze x 5,0 / z 49,53 / y −43 … −39,9 | Insel 3,1 mm lang, 2,55 mm hoch frei | hoch | 1 gemalte Stütze; CAD: Fensterdach unter die Kielspitze |
| R2 | Rücken | z 54,4, x 9,3 … 13,3 | Kragarm 4 mm | gering | mit R1/F1 im `dach_kasten` beheben |
| R3 | Rücken | Zapfenscheitel z 61,0/61,6 | Wand 0,62 mm | gering | Zapfen r 5,5 oder Tropfen flacher |
| F1 | Fuss | Seitenwand y −34,6 … −32,6, z 10,0, x −3,8 … 13,0 | Kragarm 16,8 × 2 mm | hoch | 1 gemalte Stütze; CAD: Pultdach 45° in der Wandebene |
| F2 | Fuss | x 9,8 … 13,0, z 96,5 … 97,7, y ±31,2 | 3 × 62 mm mit 19,7° | mittel | Keil bis zur Kante |
| F3 | Fuss | Auflage | 2,3 cm², Schwerpunkt 5,6 mm vom Rand, z 54 | mittel | Brim 8 mm innen + aussen, 69-mm-Seite in Y |
| F4 | Fuss | Kiele z 67,2/68,6 | Kragarm 6,4/13,2 mm | gering | – |
| F5 | Fuss | Zapfenscheitel z 80,1/80,7 und 10,0/10,6 | Wand 0,62 mm | gering | wie R3 |
| B1 | Boden | Zentrierring-Nut z 0 … 2 | Ring 3 mm | prüfen | Vorschau; Stützen-Sperre |
| B2 | Boden | Leisten z 4 | Stützen PETG | Hinweis | Z-Abstand 0,2–0,25 |

## Fazit

| Teil | Note | Urteil |
|---|---|---|
| Schale_Ruecken | 6 | ohne Stützen nicht sauber (Insel R1); **mit 1 gemalten Stütze druckbar** |
| Schale_Fuss | 5 | ohne Stützen nicht sauber (Kragarm F1 an sichtbarer Seite); **mit 1 gemalten Stütze und Brim innen + aussen druckbar** |
| Boden | 8 | **druckbar** (Nut in der Vorschau prüfen) |
| Deckel_Rinne_Boden | 9 | **druckbar** |
| **Gesamt** | **6** | Für den ersten Versuch ohne CAD-Änderung: R1 und F1 im Slicer mit je einer gemalten Stütze abfangen, Fuss mit Brim innen + aussen. Sauberer: `dach_kasten()` für durchgezogene Fenster korrigieren (Dach nur in der Wandebene, 45° steigend) und Joch-Zapfen erst nach dem Fenster setzen bzw. Fensterdach unter die Kielspitze legen; danach Runde 2. |

Nicht geprüft: Masshaltigkeit, Kollisionen im Zusammenbau, Fusion-Modell selbst (nur die STL).

---

# Runde 2 (15.12.2026, abends)

- **Geprüft:** `Schale_Ruecken.stl`, `Schale_Fuss.stl`, `Riemenschutz.stl` (neu exportiert 21:46), `Boden.stl`, `Deckel_Rinne_Boden.stl` (Kurzkontrolle), `saeule_j2_ruecken_fuss.py`, `saeule_j2.py` Abschnitt 7, `Druckeinstellungen.md`.
- **Methode:** `druckpruefung.py` (mit neuer Schichtprüfung) auf alle 5 Dateien, Bilder angesehen. Eigene Prüfung unabhängig davon: Voxel 0,2 mm, Schicht für Schicht «neues Material mehr als 1 Voxel (45°) über die Vorschicht hinaus», Inseln, grösster Abstand zum getragenen Material; Neigung aller Dreiecke nach unten; Wandstärke (3D-Abstandsfeld); Schnittbilder an allen gemeldeten Stellen (Ablage Scratchpad `gutachten2`). Koordinaten = STL-Drucklage, Bett z = 0.
- **Note gesamt: 8 / 10** – alle fünf Teile **druckbar** ohne CAD-Änderung. Die Hauptbefunde aus Runde 1 (R1, F1) sind tatsächlich behoben, nicht nur umgangen.

## Gemessene Grundwerte

| Teil | Körper | Masse (mm) | 1. Schicht | Volumen | Überhänge (eigene Schichtprüfung) |
|---|---|---|---|---|---|
| Schale_Ruecken | 1 | 91,0 × 87,0 × 69,2 | 6,5 cm² | 33,8 cm³ | 1 Brücke z 48,0 (siehe R4), 1 Brücke z 62,6 ca. 10 mm; keine Insel |
| Schale_Fuss | 1 | 100,7 × 69,2 × 25,9 | **51,4 cm²** | 26,8 cm³ | keine (Fase 42,6°, siehe F6); keine Insel |
| Riemenschutz | 1 | 148,7 × 135,8 × 26,0 | 7,8 cm² | 19,9 cm³ | nur Scheitel der Magnettasche z 16,1 (0,8 mm); keine Insel |
| Boden | 1 | 152,1 × 92,0 × 19,0 | 71,4 cm² | 67,9 cm³ | wie Runde 1: 2 Inseln + 2 Kragarme an den Leisten z 4,0 (gewollt, Stützen), Nutdecke z 2,0 (Brücke 3 mm) |
| Deckel_Rinne_Boden | 1 | 31,9 × 35,5 × 5,0 | 6,9 cm² | 1,57 cm³ | keine |

`druckpruefung.py`: Rücken, Fuss, Riemenschutz, Deckel «OK». Boden «2 Befunde» (Inseln an den Leisten) – richtig, weil er mit Stützen gedruckt wird; für die Freigabe mit `--stuetzen` laufen lassen, dann nur Hinweis.

## Schale_Ruecken – Note 8, **druckbar** (keine Stützen, Brim 5 mm)

- **R1 behoben (nachgemessen):** Unter dem oberen Joch-Zapfen hat das Fenster jetzt eine gerade Decke bei **z 48,0**. Der Zapfen (r 5,8, Mitte x 5,0 / z 56,3) beginnt mit seiner Kielspitze bei **z 48,4**, also 2 Schichten über der Brücke und direkt auf ihr; der Kiel ragt nur 1,2 mm (y −41,2 … −40,0) über die Wandinnenfläche hinaus und hängt dort seitlich an der Wand. Keine Insel mehr (eigene Schichtprüfung und `druckpruefung.py` übereinstimmend). Der untere Zapfen (z ≈ 12,6) beginnt mit der Kielspitze bei z 4,5 an der Wand über der Randfase, ebenfalls ohne Insel.
- **R2 behoben:** Der waagrechte Kragarm z 54,4 bei x 9,3 … 13,3 ist weg (in der flachen Decke aufgegangen). Kein anderes Fensterdach mehr mit Kragarm; das zweite Fenster in der Schrägwand hat bei z 62,6 eine gerade Decke von ca. 10 mm zwischen zwei 45°-Schrägen (x 34,8 … 40,2, y −5,7 … 3,7), beidseitig getragen: unkritisch.
- **R3 behoben:** Wand über der Taschenspitze jetzt **1,4 mm** (Taschenspitze z 61,0, Zapfen aussen z 62,4; rechnerisch 5,8 − 3,1·√2 = 1,42). Beim unteren Zapfen gleich.
- **R4 (neu, mittel, Optik): Die Brücke ist nicht gerade, sondern geknickt.** Das Fenster unter dem Zapfen läuft um die Ecke der Rückwand: die Decke z 48,0 reicht von x −0,4 (y −42,2) bis zur Ecke x 15,7 und weiter in der Schrägwand bis x 21,5 / y −31,2. Freie Länge entlang der Wand ca. **28 mm** mit einem Knick von ca. 60° nach 16 mm (gerader Abstand der Auflagen 24,5 mm; `druckpruefung.py` nennt «26 mm Spannweite»). Beide Enden sind getragen, also keine Insel und kein Kragarm. Aber: Eine 2-mm-Wand über Luft druckt Bambu als Überhang-Umfänge (langsam, voller Lüfter); an einem Knick ziehen sich die frei gespannten Fäden zur Innenseite der Ecke. **Vermutung (nicht gedruckt):** Durchhang in der Mitte 0,5–1,5 mm, Ecke von aussen leicht abgerundet/eingezogen; die Kante liegt auf der sichtbaren Rückseite. Funktion (Zapfen und Tasche liegen 0,4 … 10,8 mm neben der linken Auflage, Tasche erst ab z 53,6) nicht betroffen. Die Fensterhöhe (z 20 … 48 = Riemenschutzbreite 26 mm + Luft) und das Herumlaufen um die Ecke folgen dem Band; eine Mittelstütze ist dort nicht möglich.
  Vorschlag: (a) in der Bambu-Vorschau prüfen, dass z 48,0 als Brücke/Überhang 100 % langsam gedruckt wird; (b) wer sicher gehen will: in Bambu das Teil bei z 44 und z 58 schneiden und nur diesen 14-mm-Ring als Test drucken (ca. 20 min); (c) Druckeinstellungen.md korrigieren: «gerade Brücke 26 mm» stimmt nicht, richtig «geknickte Brücke ca. 28 mm um die Ecke».
- **R5 (Hinweis):** Die senkrechten Fensterseiten in der Schrägwand (x 20,5 / y −31,1 und x 31,3 / y −17,7, z 20 … 48) sind achsparallel geschnitten und treffen die Schrägwand unter ca. 68°: spitze Ecke, unter 1,2 mm nur auf ca. 0,5 mm Länge. Unkritisch (Spaltfüllung).
- **R6 (Hinweis Drucklage):** `druckpruefung.py` meldet, dass die grösste ebene Aussenfläche (25 cm², Normale −x) nicht unten liegt. Die gewählte Lage auf der Seite ist richtig (begründet in Druckeinstellungen.md: offene Seiten, sonst Stützen in allen Fenstern); die Regel «auf der grössten ebenen Fläche drucken» ist hier zu Recht ausgesetzt.

## Schale_Fuss – Note 9, **druckbar** (keine Stützen, kein Brim)

- **F1, F2, F3, F4 entfallen (nachgemessen):** Teil liegt flach auf der Oberseite: **1. Schicht 51,4 cm²** (vorher 2,3), 25,9 mm hoch, Schwerpunkt tief – kippt nicht, Brim unnötig. Die Oberseite ist eine einzige ebene Fläche (5115 mm² mit Normale genau −z). Die Seitenwände, die vordere Fase und die Zapfen wachsen alle aus dieser Platte nach oben; kein Material beginnt über Luft, keine Brücke, keine Insel (eigene Schichtprüfung: null Stellen mit mehr als 45°). Das frühere Fenster in der Seitenwand y −34,6 … −32,6 ist jetzt eine nach oben offene Ausklinkung (x 44,4 … 50,4, ab z 4,5): kein Überhang.
- **F5 behoben:** Magnetzapfen stehen im Druck senkrecht (Ø 11,6), Taschen Ø 6,2 zeigen nach oben, offen, von innen erreichbar (Fuss unten und hinten offen). Gegenmagnet-Buckel (y 0, x ≈ −24): Tasche nach oben offen, Haut 3 mm zur Oberseite. Wände rund um die Taschen ≥ 2,5 mm, an der Tropfenspitze ≥ 2,7 mm.
- **F6 (neu, klein): Die vordere Fase ist im Druck 42,6°, nicht 45°.** Sie ist im Zusammenbau 45° zur Waagrechten gebaut (Ebene x + z = C_FASE). Die Oberseite, auf der das Teil liegt, ist aber 2,4° geneigt (3 mm auf 70,5 mm, `FUSS_OBEN`). Gemessen: 1700 mm² mit Neigung **42,6°** zum Bett, als 2-mm-Wand nach aussen überhängend, auf der **sichtbaren Vorderseite**. Pro Schicht 0,22 mm Versatz bei 0,42 mm Linienbreite: druckt ohne Stütze (Bambu stützt ab 30°), Unterseite etwas rauer als die Seiten (Vermutung, typisch). Weicht von der Projektregel (≥ 45°) leicht ab. Vorschlag: Fase im CAD auf 47,4° zur Waagrechten legen (= 45° zur Oberseite), dann im Druck genau 45°; bei Gelegenheit, nicht nötig für den ersten Druck. Druckeinstellungen.md «0 cm² Überhang» ist entsprechend zu präzisieren («keine Fläche flacher als 30°; Fase 42,6°»).
- **F7 (Hinweis):** Letzte Schicht der Seitenwand y −34,6 bei x 43,6 / z 25,6: Splitter 0,4 mm (Ecke Ausklinkung / schräge Oberkante). Eine Schicht, unkritisch.

## Riemenschutz – Note 8, **druckbar** (keine Stützen)

- Band r 60,3 … 62 (Wand 1,7 mm) steht 26 mm hoch, jede Schicht ist das gleiche Profil; einzige Überhänge sind Löcher.
- **Übergang Strebe/Band sauber:** Die Strebe überdeckt das Bandende; Bandende stumpf 1,7 mm (x 26,6 / y 54,3), dazwischen eine spitze Kerbe bis x 32,5 / y 54,2 (Luft, keine dünne Wand). Der Hinweis «Voxelkante bei x 26 y 54 z 0» von `druckpruefung.py` ist diese stumpfe Spitze in der 1. Schicht, im Schnitt angesehen: in Ordnung. Strebe dort ca. 6 mm dick.
- **RS1 (klein, Passung): Magnettasche ist ein runder, im Druck waagrechter Zylinder Ø 6,2** (x 41,7 … 47,6, z 9,9 … 16,1, 3,2 tief von der Strebenunterseite y 67,7, Restwand dahinter 4,5 mm), **kein Tropfen** wie alle anderen Taschen. Der Scheitel (ca. 4,4 mm breit flacher als 45°) druckt als kurze Brücke; erwarteter Durchhang 0,2–0,4 mm (Vermutung) → Magnet 6 × 3 klemmt evtl. Vorschlag: im CAD Tropfen mit Spitze +y (Zusammenbau) bzw. oben im Druck wie `tropfen()`; bis dahin Tasche mit Ø-6-Bohrer oder Feile nacharbeiten. Verstösst gegen die Projektregel «waagrechte Löcher als Tropfen».
- M3-Loch und Senkung sind Tropfen (Spitze oben): in Ordnung. Ein senkrechter Strich durch beide Löcher in meinen Voxelbildern (x −68,9) ist ein Rechenfehler der Voxelung: Strahltest an x −68,83 / −68,95 / −69,3 zeigt das Loch frei (z 11,3 … 15,35).

## Boden – Note 8, **druckbar** (unverändert gegenüber Runde 1)

Masse, 1. Schicht (71,39 cm²), Leisten-Inseln/Kragarme z 4,0 und Nutdecke z 2,0 stimmen mit Runde 1 überein (Datei um 21:46 neu geschrieben, Geometrie gleich). B1 (Nut in der Vorschau prüfen, ggf. Stützen-Sperre) und B2 (PETG Z-Abstand 0,2–0,25) gelten weiter. Rinnenwand an der Rastrille 1,13–1,25 mm (Voxel bzw. 1,6 − 0,35): an der Grenze, wie Runde 1 akzeptiert.

## Deckel_Rinne_Boden – Note 9, **druckbar** (unverändert)

31,9 × 35,5 × 5,0, 1. Schicht 6,89 cm², keine Überhänge, keine Inseln. Urteil Runde 1 gilt.

## Übersicht Runde 2

| Nr. | Teil | Ort (STL, mm) | Grösse | Gewicht | Vorschlag |
|---|---|---|---|---|---|
| R1–R3 | Rücken | – | – | behoben | – |
| R4 | Rücken | Fensterdecke z 48,0, x −0,4 … 15,7 … 21,5 / y −31,2 | geknickte Brücke ca. 28 mm | mittel (Optik) | Vorschau prüfen, optional Testring z 44 … 58; Doku korrigieren |
| R5 | Rücken | Fensterseiten Schrägwand | spitze Ecke 0,5 mm | Hinweis | – |
| R6 | Rücken | Drucklage | – | Hinweis | Lage richtig, Abweichung von Regel begründet |
| F1–F5 | Fuss | – | – | behoben | – |
| F6 | Fuss | vordere Fase, x −50 … −29 | 1700 mm² mit 42,6° | klein | Fase 47,4° im Zusammenbau; Doku präzisieren |
| F7 | Fuss | x 43,6 / z 25,6 | Splitter 1 Schicht | Hinweis | – |
| RS1 | Riemenschutz | Magnettasche x 44,6 / z 13 | Ø 6,2 rund waagrecht | klein | Tropfen; sonst nacharbeiten |
| B1, B2 | Boden | wie Runde 1 | – | Hinweis | wie Runde 1; Prüfung mit `--stuetzen` |

## Fazit Runde 2

| Teil | Note R1 | Note R2 | Urteil |
|---|---|---|---|
| Schale_Ruecken | 6 | **8** | **druckbar** ohne Stützen; geknickte 28-mm-Brücke in der Vorschau ansehen |
| Schale_Fuss | 5 | **9** | **druckbar** ohne Stützen und ohne Brim |
| Riemenschutz | – | **8** | **druckbar**; Magnettasche evtl. nacharbeiten |
| Boden | 8 | **8** | **druckbar** (mit Stützen an den Leisten) |
| Deckel_Rinne_Boden | 9 | **9** | **druckbar** |
| **Gesamt** | 6 | **8** | Fertig nach Prüfverfahren (ab 8 keine weitere Runde). Empfohlen, aber nicht Bedingung: RS1 als Tropfen, F6 auf 45° im Druck, Druckeinstellungen.md bei Rücken («geknickte Brücke ca. 28 mm») und Fuss («Fase 42,6°») richtigstellen. |

Nicht geprüft: Masshaltigkeit, Kollisionen im Zusammenbau, Fusion-Modell selbst, Bambu-Projekt (.3mf). Alle Aussagen zu Durchhang und Oberflächengüte sind Erfahrungswerte (Vermutung), nicht gedruckt.
