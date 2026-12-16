# HANDOFF – KI-Integrierter Roboterarm (Stand 16.12.2026 Feierabend; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **AliExpress-Warenkorb komplett, bereit zum Bestellen** (41 Artikel, Säule J2 + Pult). Nutzer setzt alle Häkchen selbst und bestellt selbst; Claude klickt keine Häkchen.
- 16.12. neu (alle Choice): 1N4007, Z-Diode 3,3 V, 10 nF, 2,2 kΩ 1 W, PTC RXEF050 0,5 A 72 V, Drehknöpfe Bakelit MF-B01 (RS26 + Poti), Poti WH148 B10K ohne Knopf (altes mit Kappen gelöscht), Flachsteckhülsen 6,3 mm vollisoliert (Relais). Liste + Artikelnummern: `docs/stuecklisten/pult.md`.
- Ritzel HTD-5M 18 Z 25 mm: kein Choice → JN Hardware (6.35 + 4.19 Versand, einziger Versand). SF-1 0810 20 Stk. gratis.
- Säule J2 gegen Stückliste geprüft: vollständig (688ZZ Menge 2 ist richtig). Bremse erst mit Doppelwellen-Motor.
- Nicht gekauft: Schrumpfschlauch, USB micro-B (Nutzer hat beides), Sicherung 0,5 A F3 (bleibt 1 A).
- Kabelkanal Wange + Deckel neu (Gutachten 8/10). Bambu-Projekt `Schale_J2 Alles sortiert.3mf`: **Kabelkanal muss der Nutzer neu laden**.
## Entscheidungen
- 16.12.: Pult-Schrauben nennt der Nutzer erst beim Konstruieren; Pult wird auf seine Schrauben ausgelegt (pult.md 3.0). Kabel nur 2-adrig rot/schwarz; JST-XH erst mit Octopus. Innenteile PLA weiss. 15.12.: Grosse Aussenflächen eben.
## Offen
- Nutzer prüft Bestand Aderendhülsen 0,5 mm².
- Nach Lieferung: Knopf MF-B01 (Madenschraube?), Ritzel messen (Nabe/Borde → Hülsen 1.6), OLED-Lochmass (wohl M2), C14 mit Sicherung?
- Nutzer will später JST-XH-Pins umstecken (Anleitung gegeben); Belegung vor dem Anschliessen prüfen.
- Wellen 150/200 gehärtet: Fläche 0,5 × 20 mm nur mit Diamantfeile/Dremel.
- Kabelkanal: beim ersten Druck Rastung prüfen (W1–W3). Nutzer druckt Fuss zuerst.
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke. Octopus Pro später.
## Nächster Schritt (ZUERST in der neuen Session)
Nutzer fragen, ob bestellt ist und was gedruckt wurde (Fuss, Kabelkanal). Danach Pult ins CAD (vorher Schrauben beim Nutzer erfragen) oder Druckteile J2 weiter – Nutzer entscheiden lassen.
## Dateien
docs/stuecklisten/pult.md (Warenkorb 12.12./16.12.), saeule-j2.md, oberarm-j3.md; cad/skripte/saeule_j2.py, druckpruefung.py; cad/export/stl/Saeule_J2/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_ruecken_fuss) in EINEM execute_code (timeout 600). Globals bleiben NICHT erhalten.
