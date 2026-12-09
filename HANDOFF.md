# HANDOFF – KI-Integrierter Roboterarm (Stand 09.12.2026 abends; Details: README.md, docs/konzept.md, index.md)
## Ziel
6-Achs-Desktop-Roboterarm (3D-Druck, NEMA 17) auf 1000-mm-Schiene (später); Hobbyarm, Nachbau ohne Fummelei. Claude konstruiert alles, Nutzer druckt/baut/misst.
## Stand
- **Basis J1 V2.2: Gutachten Runde 2 = 8/10 (fertig)** (docs/reviews/2026-12-09-basis-j1-r2.md). Fusion-Prüfung 09.12.: montage_basis.py alles ok (neu Punkt 6 Schaltweg KW11 = 3,5 mm); Säule J2 auf der Basis bei J1 ±180° ohne Kollision, Uhrfeder-Kern und Schalen gegen V6-Hülle ok.
- Umgesetzt 09.12.: Nabe Riemenborde mit senkrechter Stufe, M5-Taschen r 4,8 × 5,0 (Muttern einkleben); Grundplatte M3-Muttertaschen r 3,35; Steckerfeld-Bauraum x −174…−132, y 25…54, z ≤ 26. **STL Nabe_Drehteller und Grundplatte neu** (je 1 Körper), Druckeinstellungen, Stückliste, Bauanleitung-PDF nachgeführt.
- Offen im Druck: Grundplatte, Nabe_Drehteller (neue STL!), Spannring, Distanzring_oben.
- **Not-Aus (09.12.):** Block 1 in +24 V eingebaut; Block 2 → A0-Reset mit R1 1 kΩ (Skizze docs/schema/notaus-anschluss.png). Gehäuse notaus.py, STL neu.
- Arduino Uno (COM10): GRBL 1.1h, Z-Motor läuft ($102=3200, $112=60, $122=0.5).
- App «Roboter-Studio»: M0–M6b fertig; offen M6c, M7, M8, M9.
## Entscheidungen
- Motor darf nach Not-Aus nicht von selbst weiterlaufen (A0-Reset-Schaltung, R ≤ 4,7 kΩ).
- Endschalter J1: nur 1 oder 2 Scheiben (0 = Hebel auf Block).
## Offen
- **Nutzer, vor dem Druck der Grundplatte:** Wie sass das 6810 auf dem Probezapfen Ø 50,25 (stramm / schiebbar ohne Spiel / kippelt)? Gutachten K1: Umfangslast am Innenring. Bei Spiel: Zapfen Ø 50,40 + neue Probe oder Loctite 641.
- **Nutzer:** GT2-20-Ritzel ausmessen (Länge, Nabe Länge/Ø, Zahnbreite, Borde, Nabenseite), im CAD nur angenommen.
- Steckerfeld: Steckertyp und Adernzahl entscheiden (Kauf), Bauraum steht.
- Not-Aus: Block 2 verdrahten, A0-GND messen (ca. 5 V / gedrückt 0 V); dann Reset-Test per Serial, dann **Z-Motor 60 s** (`G91 G1 Z60 F60`, Skript bricht bei Alarm ab, neu schreiben).
- QElectroTech-Plan und verdrahtung-j2.pdf noch ohne Not-Aus. Einkauf ab 16.12.: Octopus Pro F446 + Pult, C14-Buchse.
## Nächster Schritt
Nutzer meldet Sitz 6810 auf dem Probezapfen → Grundplatte freigeben oder Zapfen anpassen; Not-Aus-Messung.
## Dateien
cad/skripte/basis_j1.py, montage_basis.py, saeule_j2.py, notaus.py; docs/basis-j1.md; cad/export/stl/Basis_J1/. Fusion: Prüfaufbau = basis_j1.py, montage_basis.py, arm_gestaltung_v4.py, saeule_j2.py (Untitled, nicht gespeichert).
