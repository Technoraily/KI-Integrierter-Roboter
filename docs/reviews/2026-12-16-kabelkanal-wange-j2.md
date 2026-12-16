# Gutachten Kabelkanal Wange J2 (16.12.2026)

Anlass: Nachprüfung älterer Säulen-STL mit der verschärften `druckpruefung.py`. Echte Mängel nur am Kabelkanal:
über den M3-Tropfenlöchern der Laschen 0,6–0,9 mm Material, Rastrille liess 1,0 mm Wand, Deckelnase 0,8 hoch.

## Änderung (cad/skripte/saeule_j2.py, «16.12.»)
- Laschen KW_LA 3 mm höher (x bis −44 bzw. −30): über der Tropfenspitze 3,6–3,9 mm.
- Rastrille 0,4 tief (Wand 1,2), zuerst 1,6, nach R1 1,8 hoch auf Schichtgrenzen (9,2 … 11,0 im Druck).
- Deckelnase 0,45 × 1,4 (Luft 0,15 radial, axial 0,4 unten / 0,2 oben), Einführstufe 0,2 × 0,2, Schürze bis zur Nase.
- Geprüft: Kollision der neuen Laschen gegen alle Körper = 0, ganz innerhalb der Wangen-Schale L (2,4 mm innen);
  Kanal ∩ Deckel = 0; je 1 Körper; druckpruefung.py beide «OK»; Schnitte angesehen.

## Runde 1: 7/10 (Lasche 8, Rastung 6, Druckbarkeit 8), keine K
- W: Rille zwischen zwei Schichten → kann im Slicer auf 1,4 schrumpfen → **umgesetzt** (1,8 hoch, Schichtgrenzen).
- W: keine Einführschräge an der Nase → **umgesetzt** (Stufe 0,2 × 0,2; eine 0,4 hohe Stufe liess nur 1,0 mm volle Nase).
- W: Kopf M3 (Ø 5,5) reicht bis 0,55 mm an die Kante XA → höchstens Scheibe Ø 7, von Hand anziehen (Hinweis in Druckeinstellungen).
- W: seitlich vom Loch 2,3 mm, zur Bettseite 1,6 mm (< 3,5-mm-Regel). Lasche ist ein voller Block 9,6 × 5,8 × 8, die
  Schraube drückt nur in Längsrichtung; bleibt so (sonst Einsätze in Platte L verschieben).

Nach Umsetzung der beiden Rastungs-Wünsche ist die Rastung gleich wie im Boden (15.12., dort 8/10) aufgebaut.
## Runde 2: 8/10 (Lasche 8, Rastung 8, Druckbarkeit 8) – fertig, keine K
Umsetzung der R1-Wünsche richtig. Offene Wünsche (nicht umgesetzt, beim ersten Druck prüfen):
- W1: Schürze 1,2 mm (Grenze); falls nötig RA+0,2 … RA+1,6.
- W2: Hinterschnitt 0,25 (Boden 0,30); hält der Deckel nicht: Nase RA−0,3.
- W3: Einführstufe wirkt kaum; besser 45°-Fase 0,3 an der Oberkante XB der Kanalwand.

## Übrige Befunde der Nachprüfung (keine Änderung)
Bordscheibe (genau 1,20 mm, Rauschen am Kreisrand → Skript korrigiert), Lagerschieber (Lagerbord 1,0, kein Platz:
608 7 mm in 8-mm-Platte), Motorkeile (Keile 1,0–4,0 sind ihre Funktion), Zahnscheiben (Zähne), Doppelrad (Wand
0,9–1,0 unter den Z16-Zahnlücken zur Gleitbuchse, bekannt «Testteil Z16», beim Einbau ansehen), Platten R/L (wenige mm³
an Ring M5, Schalterwand-Enden, Kanten).
