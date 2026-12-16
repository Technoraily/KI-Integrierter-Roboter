# HANDOFF – KI-Integrierter Roboterarm (Stand 16.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **16.12.: AliExpress-Warenkorb** (Nutzer bestellt selbst, Claude nie): 34 Artikel, 25 angewählt, ca. CHF 89.88. Getauscht: Gewindestifte (Nutzer: M3 × 8 Flachspitze 50 Stk.), Kippschalter MTS-123 federnd 1 Stk., ULN2003 ×1. Neu: Silikonlitze 2-adrig rot/schwarz 24 AWG 5 m, Dupont F-F 40 × 20 cm (Nutzer), Welle 150 mm + Starlock M8 wieder drin. Octopus verschoben (vom Nutzer gelöscht).
- Ohne Häkchen (vom Nutzer so gelassen): Pult-Taster (Leuchttaster ×5, Schlüsselschalter, Poti, RS26, ULN2003), M3-Einsätze.
- Bestand bestätigt: KW11, M2 × 12 + Mutter, Kabelbinder, Fett (vom A1). Relais ohne Sockel: Flachsteckhülsen + gedruckter Halter.
- 16.12.: Innenteile PLA weiss; Kabelkanal Wange + Deckel neu (Gutachten 8/10); druckpruefung.py / projekt_3mf_abgleich.py verbessert.
- Bambu-Projekt `Schale_J2 Alles sortiert.3mf`: **Kabelkanal muss der Nutzer neu laden** («Lage anders»).
## Entscheidungen
- 16.12.: Kabel jetzt nur 2-adrig rot/schwarz; Farbsets/Armbündel erst, wenn Motorlage klar. JST-XH erst mit Octopus.
- 16.12.: Innenteile PLA weiss. 15.12.: Grosse Aussenflächen eben.
## Offen
- Warenkorb: Ritzel HTD-5M 18Z und Gleitbuchse SF-1 0810 sind **nicht Choice** → CHF 4.19 Versand.
- Pult fehlt noch: Drehknopf RS26, Knopf Poti (6 mm), Widerstände 2,2 kΩ ×8 + Gutachten-Teile (1N4007 ×3, Z-Diode 3,3 V, 10 nF, PTC/Sicherung 0,5 A) – Sortiment?; USB micro-B (Bestand fragen); Schrumpfschlauch.
- Wellen 150/200 sind gehärtet verchromt: Fläche 0,5 × 20 mm nur mit Diamantfeile/Dremel.
- Kabelkanal: beim ersten Druck Rastung prüfen (W1–W3). Nutzer druckt Fuss zuerst. Wangen-Schalen J2 nicht eben (nur auf Wunsch).
- Nutzer: Uhrfeder-Test, Not-Aus Block 2, J1-Flanke.
## Nächster Schritt (ZUERST in der neuen Session)
Für Ritzel HTD-5M (18 Z, Bohrung 8, für 25-mm-Riemen, mit Nabe) und Gleitbuchse SF-1 0810 Choice-Angebote suchen, damit die CHF 4.19 Versand wegfallen; Nutzer fragen, dann tauschen. Danach Pult-Kleinteile (Knöpfe, Widerstände/Dioden-Sortiment) suchen. Häkchen nur einzeln über `.cart-product-checkbox label` setzen (Sammelklick verschob die Auswahl).
## Dateien
docs/stuecklisten/pult.md (Warenkorb-Abschnitte 12.12./16.12.), saeule-j2.md, oberarm-j3.md; cad/skripte/saeule_j2.py, druckpruefung.py; cad/export/stl/Saeule_J2/.
Fusion: basis_j1, arm_gestaltung_v4, saeule_j2 (+ saeule_j2_ruecken_fuss) in EINEM execute_code (timeout 600). Globals bleiben NICHT erhalten.
