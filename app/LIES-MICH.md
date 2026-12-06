# Roboter-Studio (Steuer-App, Prototyp)

Planung: `../docs/app/planung.md`. Stand: **M0** (Gerüst, Oberfläche im Browser; Tauri-Fenster folgt) und **M1** (Kinematik in TypeScript, gleich wie Python).

## Starten

- Windows: `starten.cmd` doppelklicken. Der Browser öffnet sich mit der App.
- Von Hand: `npm install` (einmal), dann `npm run dev` und die angezeigte Adresse öffnen.
- Stellung über die Adresse vorgeben: `?q=0,30,60,0,60,0` (J1…J6 in Grad).

Voraussetzung: Node.js 20 oder neuer. Für das eigene App-Fenster (Tauri) braucht es zusätzlich Rust und die C++-Bauwerkzeuge von Visual Studio; das kommt später in M0 dazu.

## Was M0 kann

- Feste Schrittleiste (Tasten 1–5), Farben und Schriften nach Planung Kap. 8.3, IBM Plex lokal
- 3D-Ansicht (three.js, WebGL2) mit Arm aus Grundkörpern, Längen aus `robots/kira6.json`
- Gelenke von Hand stellen (Grenzbalken mit 2°-Reserve, gelb nahe an der Grenze, rot an der Grenze)
- Lage des Flansches; stimmt mit `software/roboterarm/kinematik.py` überein (geprüft 06.12.2026)

## Tests

- `npm test`: Kinematik TypeScript gegen Python (`fixtures/kinematik.json`, 1004 Stellungen × 8 Lösungszweige) und Roboterprofil gegen `parameter.py`.
- Referenz neu erzeugen, wenn sich `software/roboterarm` ändert: `python app/tools/gen_fixtures.py` (aus dem Repo-Ordner).

Noch **nicht**: Kollision, Programme, Simulation über die Zeit, Hardware.
