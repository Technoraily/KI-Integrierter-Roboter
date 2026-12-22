# Roboter-Studio (Steuer-App, Prototyp)

Planung: `../docs/app/planung.md`. Stand: **M0** (Gerüst, Oberfläche im Browser; Tauri-Fenster folgt) und **M1** (Kinematik in TypeScript, gleich wie Python).

## Starten

- Windows, eigenes Fenster: `fenster-starten.cmd` doppelklicken (braucht Rust und die C++-Bauwerkzeuge von Visual Studio; der erste Start baut einige Minuten).
- Windows, im Browser: `starten.cmd` doppelklicken.
- Von Hand: `npm install` (einmal), dann `npm run dev` und die angezeigte Adresse öffnen.
- Stellung über die Adresse vorgeben: `?q=0,30,60,0,60,0` (J1…J6 in Grad).

Voraussetzung: Node.js 20 oder neuer. Für das eigene App-Fenster (Tauri) zusätzlich Rust (rustup) und «Desktopentwicklung mit C++» aus dem Visual Studio Installer.

## Was M0 kann

- Feste Schrittleiste (Tasten 1–5), Farben und Schriften nach Planung Kap. 8.3, IBM Plex lokal
- 3D-Ansicht (three.js, WebGL2) mit Arm aus Grundkörpern, Längen aus `robots/kira6.json`
- Gelenke von Hand stellen (Grenzbalken mit 2°-Reserve, gelb nahe an der Grenze, rot an der Grenze)
- Lage des Flansches; stimmt mit `software/roboterarm/kinematik.py` überein (geprüft 06.12.2026)

## Arm verbinden (Achstest J1)

- Schritt «Einrichten»: Anschluss oder «Simulation (ohne Arduino)» wählen, verbinden, fahren, referenzieren, Schrittprüfung. Nur im App-Fenster. Einzelheiten: `../docs/grbl-j1.md`.
- Kerntests: `cargo test arm::` in `src-tauri` (simulierter Arduino, virtuelle Zeit).

## Tests

- `npm test`: Kinematik TypeScript gegen Python (`fixtures/kinematik.json`, 1004 Stellungen × 8 Lösungszweige) und Roboterprofil gegen `parameter.py`.
- Referenz neu erzeugen, wenn sich `software/roboterarm` ändert: `python app/tools/gen_fixtures.py` (aus dem Repo-Ordner).

## Bewegen (M2)

- Links «Bewegen»: **Gelenke** oder **Gerade (x y z)**. Pfeiltasten ◀ ▶ gedrückt halten = fahren, loslassen = sanft halten.
- Schritt 0,1 / 1 / 10 fährt pro Klick genau so weit; ∞ = stufenlos.
- Tastatur im Modus «Gerade»: Pfeile = x/y, Bild↑/↓ = z, Esc = Halt.
- In 3D an den Pfeilen am Flansch ziehen: der Arm folgt.
- Oberflächentests: `npm run test:e2e` (nutzt Microsoft Edge).

Einstieg: «Erste Aufgabe» am linken Rand (über Strg+K wieder holbar), Taste `?` zeigt alle Tasten, «Mit Assistent» führt durchs Verbinden. Unten links: einfache oder erweiterte Ansicht, hell oder dunkel.

Programme laufen im Schritt «Ausführen»: J1 fährt am Gerät, J2 bis J6 nur im 3D-Bild. Noch **nicht**: andere Achsen als J1.
