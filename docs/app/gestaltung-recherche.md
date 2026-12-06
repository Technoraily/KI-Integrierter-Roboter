# Gestaltung der Steuer-App: Recherche gegen den KI-Look (06.12.2026)

Anlass: Die Stilentwürfe «ruhig», «Facette», «Instrument» und «Werkplan» wirkten auf den Nutzer «wie KI» und ohne eigenes Merkmal. Diese Recherche klärt, warum, und leitet eine Richtung aus dem Produkt selbst ab.

## 1. Warum unsere Entwürfe nach KI aussehen

Neben den bekannten Mustern (Violett-Verlauf, Inter, drei Karten mit Icon) gibt es inzwischen **«geschmackvolle» Standards zweiter Ordnung**, die genauso typisch sind (Katalog von avoid-ai-design):

| Muster im Katalog | Bei uns |
|---|---|
| Nahschwarz mit **einem** Akzent; Espresso/Dunkelbraun mit **Orange** (SD2, SD9) | «ruhig», «Facette», «Instrument»: warmes Schwarz + Signal-Orange |
| Haarlinien, Radius null, Zeitungs-Optik (SD3) | «Werkplan» |
| **Mono-Schrift für kleine Beschriftungen** (SD4) | «Werkplan», Anzeigen in «Instrument» |
| Raster-Hintergrund (L10) | Tischraster in allen Varianten (dort aber fachlich nötig) |
| Lucide-Icons unverändert, Icon im Rundkästchen (I3, K6) | in der Planung (Kap. 8.3) vorgesehen |
| Grauer 1-px-Rahmen um jede Karte, Karten in Karten (K2, K11) | «Instrument» |

Der Kern: Der KI-Look ist laut den Quellen weniger ein Stil als **das Fehlen von Entscheidungen**. Die Abhilfe heisst: **«Start from the product, not from a style»**. Schriften, Farben und Formen kommen aus Gegenständen der eigenen Fachwelt, nicht aus einer Stil-Liste. Dazu gehören ausserdem: eine klare Hauptsache pro Bildschirm, Abstände mit Rhythmus, gestaltete Leer-, Lade- und Fehlerzustände sowie konkrete Texte.

## 2. Was die Fachwelt eines Roboterarms hergibt

| Gegenstand aus der Fachwelt | Was daraus folgt |
|---|---|
| **Der eigene Arm** (Low-Poly-Schalen V6, gedruckt in PLA/PETG grau, rot, weiss) | Der Arm in der App ist *dieser* Arm (Netze aus Fusion), nicht ein Platzhalter. Farben aus den echten Filamenten statt aus einer Palette. |
| **Bedienfelder von Maschinen** (ISO 7000 / IEC 60417: genormte Symbole auf Geräten, z. B. für Not-Halt, Referenzpunkt, Schrittbetrieb) | Eigene Symbole nach den Regeln dieser Normen zeichnen (einfache Grundformen, klare Bedeutung, für Bildschirme nach ISO 80416-4), nicht Lucide. |
| **ISA-101** (Norm für Bedienoberflächen in Industrieanlagen): neutraler, heller Grauton als Grund, Farbe **nur** für Abweichungen und Alarme, Analoganzeigen mit Grenzen | Ruhige, helle Grundfläche; Gelb und Rot bedeuten wirklich etwas; Gelenke als Anzeige mit Normal- und Grenzbereich. Dunkel bleibt als Option. |
| **Typenschild** der Maschine (Pflicht nach Maschinenrichtlinie: Typ, Daten, Hersteller) | Kopf der App als Typenschild des Arms: 6 Achsen, Reichweite 450 mm, Nutzlast 1 kg, Betrieb (Typbezeichnung auf Wunsch des Nutzers weggelassen). |
| **DIN 1451** (Normschrift auf Schildern und Typenschildern) | Freie Umsetzung **D-DIN** (SIL Open Font License 1.1) für Zahlen, Beschriftungen und Titel. |
| **ISO 3098** (Normschrift auf technischen Zeichnungen) | Freie Schrift **osifont** (GPL mit Font-Ausnahme) nur für Masse in der 3D-Ansicht. |
| **Teenage Engineering** (OP-1): Einschränkung als Gestaltung, wenige Möglichkeiten pro Schritt, grafische Darstellung statt Listen | Gelenke nicht als Liste, sondern **am Bild des Arms**: Jeder Winkel steht dort, wo das Gelenk ist. |
| **Otl Aicher** (Piktogramme München 1972): festes Raster, Grundformen, konsequente Winkel | Ein Symbolraster (z. B. 24 px, Strich 2 px, nur 0°/45°/90°) für alle eigenen Symbole. |

## 3. Richtung «Typenschild» (umgesetzt 06.12.2026, vom Nutzer angenommen; alte Stile gelöscht)

1. **Der echte Arm** in 3D aus den Fusion-Körpern der V6-Hülle, eingefärbt wie gedruckt.
2. **Gelenkkarte statt Liste:** eine Seitenansicht des Arms als Strichbild; an jedem Gelenk eine kleine Anzeige mit Winkel, Grenzbereich und ◀ ▶.
3. **Eigene Symbole** nach ISO-7000-Regeln und Aicher-Raster; die Gelenksymbole zeigen den Arm mit dem betroffenen Gelenk und dem Drehpfeil.
4. **Typenschild** als Kopf: echte Daten des Arms, geprägt wirkendes Schild mit D-DIN.
5. **Farbe nach ISA-101:** heller Grund, Farbe nur bei Abweichung; Orange nur für die eine Hauptaktion.
6. **Masse in 3D** in ISO-3098-Schrift (osifont), z. B. Abstand Flansch–Tisch.

Umsetzung: `app/src/ui/stile.css` (Abschnitt Typenschild), `features/typenschild/Typenschild.svelte`, `features/gelenkkarte/GelenkKarte.svelte`, Symbole in `features/jog/JogPanel.svelte`, Modell `app/public/modelle/kira6.json` + `.bin` (Export aus Fusion «J2 Arm», je Glied im Gelenkrahmen; Kontrolle: Flansch in Fusion-Stellung = App auf 0,1 mm). Schrift Barlow (OFL) statt D-DIN, weil als npm-Paket verfügbar. osifont noch nicht eingebaut (kein npm-Paket); Masse vorerst Barlow kursiv. Rot der Farbringe nur am Arm und für Alarme, aktive Bedienelemente schwarz.

Prüfung wie in Kap. 8.7 der Planung, dazu der Katalog aus Abschnitt 1 als Prüfliste.

## Quellen

- avoid-ai-design (Katalog der KI-Muster): https://github.com/funboy322/avoid-ai-design
- SaaS UI Looks AI-Generated? 7 Fixes: https://www.saasui.design/blog/saas-ui-looks-ai-generated
- Why AI Design Looks Generic: https://superdesign.dev/blog/why-ai-design-looks-generic
- AI slop UI: https://smoothui.dev/blog/ai-design-slop
- ISA-101 / High Performance HMI: https://control.com/technical-articles/going-gray/ · https://blog.isa.org/the-high-performance-hmi · https://www.controleng.com/high-performance-hmis-designs-to-improve-operator-effectiveness/
- ISO 7000 / IEC 60417: https://www.iso.org/publication/PUB400008.html · https://safetyculture.com/topics/iso-7000 · ISO 6405-1 (Symbole für Bedienelemente, Verweis auf ISO 80416-4): https://standards.iteh.ai/catalog/standards/iso/95fc1b23-7473-43ad-ad65-29e320280365/iso-6405-1-2017
- osifont (ISO 3098): https://fedoraproject.org/wiki/OSI_fonts · https://packages.debian.org/unstable/fonts-osifont
- D-DIN (OFL): https://www.fontsquirrel.com/fonts/d-din · https://github.com/playbeing/dinish
- Teenage Engineering: https://blakecrosley.com/de/guides/design/teenage-engineering · https://designwanted.com/teenage-engineering-creating-design-perspective
- Nothing (Punktmatrix, sparsamer Einsatz ab OS 5): https://www.fontsinuse.com/typefaces/233367/ndot · https://nothing.community/d/61468-nothing-os-50-coming-soon
- Otl Aicher und Icon-Raster: https://blog.streamlinehq.com/grids-and-keyshapes · https://www.ibm.com/design/language/iconography/pictograms/design/
- KUKA iiQKA (3D-Szene als Kern der Bedienung): https://www.kuka.com/iiQKA-OS · https://www.therobotreport.com/kuka-iiqka-os-promises-to-be-easy-to-use/
- Plasticity (CAD mit eigener Bedienlogik): https://doc.plasticity.xyz/plasticity-essentials/user-interface-overview

Hinweis: Viele Quellen sind Blogs oder Herstellerseiten. Norminhalte (ISA-101, ISO 7000, ISO 80416-4) sind nur über Zusammenfassungen gesichtet, die Normen selbst sind kostenpflichtig.
