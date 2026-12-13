# Druckliste Säule J2, Testteile und Oberarm J3 (Stand 13.12.2026)

Alle STL liegen schon in Drucklage (nicht drehen, nur auf dem Bett verteilen). BambuLab A1, Düse 0,4 mm, Basis «0.20mm Standard @BBL A1», texturiertes PEI, Details je Teil in `cad/export/stl/<Ordner>/Druckeinstellungen.md`. **Gramm** aus den Stücklisten (Schätzung). **Zeiten** grob gerechnet mit ca. 14 g/h plus 20 min Aufheizen und Wechsel; der Slicer zeigt es genau (Abweichung bis ca. ±40 %). Die Bettaufteilung ist per Rechnung auf 250 × 250 mm mit 6 mm Abstand geprüft, nicht im Slicer ausprobiert.

| Nr. | Material | Farbe | Teile auf dem Bett | Stützen | g ca. | Zeit ca. |
|---|---|---|---|---|---|---|
| **A** | **Testteile zuerst** | | | | | |
| 1 | PLA | grau/beliebig | Grundplatte_Kern, Dose_J2, Dose_J3 | ohne | 77 | 5 h 48 min |
| 2 | PETG | dunkel (weiss geht für den Test) | Toleranzstreifen_PETG | ohne | 38 | 3 h 01 min |
| **B** | **Säule J2, PLA grau/schwarz (sicher, kein Test nötig)** | | | | | |
| 3 | PLA | grau/schwarz | Riemenschutz, Bordscheibe_Z80, Doppelrad_GT2Z72_3MZ16, Zentrierring_D65 | ohne | 48 | 3 h 44 min |
| 4 | PLA | grau/schwarz | Lagerschieber_R, Lagerschieber_L, Querjoch, Kabelkanal_Wange, Deckel_Kabelkanal_Wange, Deckel_Rinne_Boden, Huelse_WZ_links, Huelse_WZ_rechts | ohne | 33 | 2 h 39 min |
| **C** | **Säule J2, PETG (Farbe klären: nur weiss da, schwarz bei Amazon)** | | | | | |
| 5 | PETG | dunkel | Platte_R, Scheibe_3M_Z80 | ohne | 113 | 8 h 22 min |
| 6 | PETG | dunkel | Boden, Motorkeil_1,0, Motorkeil_1,5, Motorkeil_2,0, Motorkeil_2,5, Motorkeil_3,0, Motorkeil_3,5, Motorkeil_4,0 | Boden: nur unter den 4 Leisten hinten (Baum, «nur auf Druckbett»); Motorkeile: Brim 3 mm | 54 | 4 h 07 min |
| 7 | PETG | dunkel | Platte_L (erst nach Uhrfeder-Test) | ohne | 64 | 4 h 52 min |
| **D** | **Säule J2, Schalen PLA weiss (Stützen nur innen: Baum, «nur auf Druckbett»)** | | | | | |
| 8 | PLA | weiss | Schale_Wange_R, Schale_Ruecken, Schale_Fuss | innen, Baum | 137 | 10 h 05 min |
| 9 | PLA | weiss | Schale_Wange_L | innen, Baum | 70 | 5 h 18 min |
| **E** | **Oberarm J3** | | | | | |
| 10 | PLA | schwarz | Z72_J2_mit_Kabeldose, Platte_L_Oberarm | ohne | 262 | 19 h 01 min |
| 11 | PLA | schwarz | Gelenkscheibe_J2_R | ohne | 110 | 8 h 09 min |
| 12 | PETG | schwarz (oder weiss) | Platte_R_Oberarm | ohne | 80 | 6 h 01 min |
| 13 | PLA | grau | Querjoch_Oberarm (stehend), Kabelkern_J2, Kabelkern_J3, Innenrohr_J2, Innenrohr_J3, Distanzring_J2, Distanzring_J3_1,8, Distanzring_J3_2,0, Distanzring_J3_2,2 | ohne; Querjoch mit Brim 5 mm | 61 | 4 h 41 min |

**Summe:** 13 Betten, ca. 1147 g, ca. 85 h 49 min.

## Reihenfolge und Hinweise

1. **Zuerst A (Testteile).** Uhrfeder-Test: Hub, Reibung, Litzen melden. Toleranzstreifen: beste Masse für 608, 688, Buchse, D-Bohrung und M3-Einsätze melden.
2. **B danach:** PLA, bewährte Masse, kein Risiko. Das Doppelrad ist ein Testteil: 688 einpressen, Buchse einkleben, beide Riemen auflegen.
3. **C (PETG):** `Platte_L` erst nach dem Uhrfeder-Test (Loch Ø 32,5 und 3 Einsätze für die Kassette). **Boden:** Stützen nur unter den 4 Leisten hinten (Baum, «nur auf Druckbett»). Der Boden hängt am Kabel-Verdrilltest (Pos. 4.3).
4. **D (Schalen weiss)** zuletzt, sie sind nur Verkleidung.
5. **E (Oberarm):** `Z72_J2_mit_Kabeldose` mit Elefantenfuss-Ausgleich (schon im STL), `Querjoch_Oberarm` **stehend mit 5 mm Brim**, von den Distanzringen J3 den mit Spiel ≈ 0 nehmen. Bauanleitung Oberarm fehlt noch.
6. **Basis J1:** `Nabe_Drehteller` und `Anschlagring_6810_oben` druckst du schon neu (nicht in dieser Liste).
7. **PETG-Farbe:** Du hast nur weisses PETG. Weiss geht technisch, dann wird der Plattenrand weiss statt dunkel.
