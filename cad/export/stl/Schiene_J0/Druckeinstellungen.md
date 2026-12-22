# Schiene J0 – Druckeinstellungen (22.12.2026)

**Gutachten läuft, noch nicht drucken.** Skript `cad/skripte/schiene_j0.py`. Die STL liegen in **Drucklage**: im Slicer nicht drehen.

Drucker BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, **Stützen aus**. Material je Zeile. Bei `Motorhaube_J0` auf Wunsch zwei Filamentwechsel: rot ab 32,0 mm, wieder schwarz ab 35,0 mm (ergibt den roten Streifen).

| STL | Stück | Material | Schicht | Wände | oben/unten | Infill | Stützen | Brim | Lage auf dem Bett | Höhe mm | g je Stück ca. | Nachbearbeitung |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Riemenhalter_J0.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Seite mit den zwei Mutterschlitzen unten, Riemenschlitz oben offen | 52,5 | 27 | je 2 M3-Einsätze von oben |
| `Riemendeckel_J0.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | 3,5 | 4 | – |
| `Umlenkrad_3M_Z24.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | glatter Bord unten | 19,8 | 5 | 2 Lager 688ZZ einlegen |
| `Umlenkgabel_J0.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | offene U-Form liegt flach | 24 | 9 | M4-Mutter innen einlegen |
| `Umlenkbock_J0.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Fuss unten | 42,5 | 43 | 2 M3-Einsätze hinten |
| `Umlenkhaube_J0.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Dach unten | 46 | 61 | – |
| `Motorbock_J0.stl` | 1 | **PETG** schwarz (Motor wird warm) | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Fuss unten | 60 | 48 | 2 M3-Einsätze hinten, 2 M5-Muttern in die unteren Taschen |
| `Motorhaube_J0.stl` | 1 | PLA schwarz, Streifen rot (freiwillig) | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Dach unten | 65 | 83 | – |
| `Wagenblock_J0.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Fläche mit den 8 kleinen Löchern (Wagenseite) unten | 36 | 78 | je 3 M4-Muttern seitlich einschieben |
| `Schalterhalter_J0.stl` | 2 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Fuss unten | 19 | 5 | je 2 M2-Muttern von unten |
| `Kettenwanne_breit_J0.stl` | 3 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Boden unten | 12 | 54 | – |
| `Kettenwanne_schmal_J0.stl` | 3 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Boden unten | 12 | 25 | – |
| `Kettenhalter_fest_J0.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Fuss unten | 32 | 11 | – |
| `Kettenhalter_beweglich_J0.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Flansch unten, Wand steht | 47,2 | 16 | – |
| `Schienenlehre_J0.stl` | 1 | PLA, Farbe egal | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | glatte Seite unten, Nuten oben | 15,8 | 33 | Nuten entgraten |
| `Ablage_Ruecken_L.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Rückseite unten | 40 | 139 | 3 M4-Muttern einschieben |
| `Ablage_Ruecken_R.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Rückseite unten | 40 | 139 | 3 M4-Muttern einschieben |
| `Ablage_Gabel.stl` | 3 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Unterseite unten | 17 | 47 | Führungen innen entgraten |
| `Waage_Boden.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Boden unten | 18 | 49 | 2 M3-Einsätze seitlich |
| `Waage_Haube.stl` | 1 | PLA schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Dach unten | 30 | 60 | – |
| `Waage_Teller.stl` | 1 | PLA weiss | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | Teller unten, Sockel steht | 14,3 | 29 | – |
| `Adapter_NEMA17_J0.stl` | (1) | **PETG** schwarz | 0,20 | 3 | 4 / 4 | 15 % Gyroid | keine | nein | flach | 6,5 | 13 | nur für den kleinen Motor |

Zusammen 31 Teile, ca. 1,33 kg (aus dem Volumen geschätzt), ohne Adapter.

**Zuerst als Probe drucken:** `Riemenhalter_J0`, `Riemendeckel_J0` und `Umlenkrad_3M_Z24` je einmal. Der Riemen HTD-3M muss sich von der Seite in den Schlitz schieben lassen und darf sich längs nicht bewegen. Er muss sauber um das Rad laufen, und die Lager müssen von Hand einpressbar sein.

**Druckprüfung:** 20 von 22 Teilen OK, je 1 Körper, alle Löcher im CAD nachgeprüft, keine Stützen. Meldungen bei `Riemenhalter_J0` und `Umlenkrad_3M_Z24` sind die Stege zwischen den Riemenzähnen (0,95 mm, vom Zahnprofil vorgegeben) und der dünne Rand am Rad. `Riemenhalter_J0` steht absichtlich auf der kleineren Fläche, damit der gezahnte Schlitz ohne Überhang entsteht.
