# HANDOFF – KI-Integrierter Roboterarm (Stand 20.12.2026; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- Nutzer baut jetzt die Säule J2. Zentrierring-Frage geklärt: Ring kommt in die Nut unten am **Säulenboden** (nie lose in den Teller, fällt aufs Lager): `docs/bauanleitung/zentrierring.md` + Bild. Spannring der Basis ist montiert.
- Am gedruckten Boden ist ca. 1 cm der rechten Kabelrinnen-Wand am Loch abgebrochen: weiterverwenden, Kante schleifen.
- **Z72 J2 (Trommel) fertig:** Gutachten 8/10 (`docs/reviews/2026-12-20-z72-j2.md`), druckpruefung OK, Projekt `Oberarm_J3/Trommel_J2_mit_Uhrfedertest.3mf` (Platte 3 = Uhrfeder-Test; `Trommel_J2.3mf` hat Bambu am 20.12. mit altem Stand überschrieben); Z72 + Gelenkscheibe R jetzt 4 Wände, 25 %. Schlitzkanten entgraten. Nichts gedruckt. **Erst Uhrfeder-Test.**
- **Rückenschale:** Nutzer findet sie unpassend. Entwurf `Saeule_J2/Schale_Ruecken_v2.stl` (Skript `saeule_j2_ruecken_v2.py`, druckpruefung OK, ohne Gutachten/Montageweg-Prüfung), optisch kaum besser -> nicht drucken. Wirklich passend nur, wenn Wangen + Rücken gemeinsam neu (Motorecke ragt über Wangenlinie).
- Wellen-Zeichnungen für den Maschinisten fertig (`docs/zeichnungen/`); Wellen noch NICHT gekürzt.
- AliExpress-Warenkorb komplett (`docs/stuecklisten/pult.md`), Nutzer bestellt selbst.
- Bauanleitung J2 (privates Artefakt): https://claude.ai/artifact/1gxuNck1goMiMSZqbHDBpY
## Entscheidungen
- 20.12.: J1 ohne Schleifring und ohne Uhrfeder, Kabel bleiben lose und verdrehen sich (ältere «Schleifring»-Stellen überholt). Uhrfeder nur J2/J3.
- 19.12.: J2-Achse 128, J3-Achse 133. 16.12.: Pult-Schrauben nennt der Nutzer beim Konstruieren; Kabel 2-adrig rot/schwarz. 15.12.: Grosse Aussenflächen eben.
## Offen
- 4 Fuss-Löcher der gedruckten Platten R/L bohren (`docs/zeichnungen/Bohrplan_Fuss_J2.pdf`, CAD-Fehler), Halt der Einsätze testen. Vor Neudruck: `.3mf` hat alte Netze, Druckprüfung der Platten ungeklärt.
- `docs/saeule-j2.md` Schritt 6 und Bauanleitung sagen noch «Zentrierring in die Nabe setzen» -> korrigieren.
- Wellen J3: Blatt RA-J2-002 braucht 2 Stück.
- Nach Lieferung: Knopf MF-B01, Ritzel messen, OLED-Lochmass, C14 mit Sicherung?, Aderendhülsen 0,5 mm², JST-XH-Belegung prüfen.
- Druckprüfung findet auf 0 auslaufende Keile nicht; J3-Fuss (r_dose 40, noch Platzhalter) hat vermutlich dieselbe Haut wie Z72 vor 20.12.
- Toleranzstreifen PETG; Kabelkanal-Rastung beim ersten Druck; Uhrfeder-Test, Not-Aus Block 2, J1-Flanke.
## Nächster Schritt
Nutzer fragen: Säulenplatten eingebaut (Löcher gebohrt, Einsätze halten)? Sieht der Rücken dann ok aus (sonst Wangen+Rücken neu, vorher Bilder)? Sonst Uhrfeder-Test oder Pult ins CAD – Nutzer wählen lassen.
## Dateien
cad/skripte/saeule_j2.py, saeule_j2_ruecken_fuss.py, saeule_j2_ruecken_v2.py, oberarm_j3.py, druckpruefung.py (grosse Netze: Voxelmethode); cad/export/stl/Saeule_J2/, Oberarm_J3/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ schalen, ruecken_fuss) in EINEM execute_code (timeout 600); Namensraum per `builtins._j2ns` behalten.
