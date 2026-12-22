// Legt über die KI-Schnittstelle (MCP) ein Testprogramm an, das alle sechs Achsen beansprucht, und simuliert es.
// Voraussetzung: App offen, KI-Schnittstelle an, kein echter Arm verbunden, leeres Programm.
//   node tools/testlauf-ganzer-arm.mjs          (aus dem Ordner app)
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const client = fileURLToPath(new URL('./mcp-aufruf.mjs', import.meta.url))
const ruf = (werkzeug, eingabe = {}) => {
  try {
    return JSON.parse(execFileSync(process.execPath, [client, werkzeug, JSON.stringify(eingabe)], { encoding: 'utf8' }))
  } catch (e) {
    throw new Error(`${werkzeug}: ${e.stdout || e.message}`)
  }
}

// Name → J1 … J6 in Grad. J1 nutzt 280° von 336° erlaubten.
const PUNKTE = {
  Mitte: [0, 30, 60, 0, 60, 0],
  'Links vorn': [60, 45, 45, 80, 60, -120],
  'Links hinten': [140, -10, 95, -80, -50, 120],
  'Rechts vorn': [-60, 50, 40, 45, 75, 0],
  'Rechts hinten': [-140, 0, 90, -110, 40, 150],
  'Gerade A': [-20, 30, 70, 0, 60, 0],
  'Gerade B': [20, 30, 70, 0, 60, 0],
}
const fahren = (ziel_punkt, fahrart = 'ptp', tempo = 'langsam') => ({ schritttyp: 'fahren', ziel_punkt, fahrart, tempo })
const SCHRITTE = [
  fahren('Links vorn'), fahren('Links hinten'),
  { schritttyp: 'warten', wartezeit_s: 1 },
  fahren('Rechts vorn'), fahren('Rechts hinten'),
  { schritttyp: 'warten', wartezeit_s: 1 },
  fahren('Gerade A'), fahren('Gerade B', 'linear'), fahren('Gerade A', 'linear'),
  fahren('Mitte'),
]

const projekt = ruf('projekt_lesen')
if (projekt.punkte.length || projekt.programm.length) throw new Error('Das Projekt ist nicht leer. Zuerst ein neues Projekt anlegen.')
let stand = projekt.stand
for (const [name, q] of Object.entries(PUNKTE)) {
  // Punkt und Armhaltung (Zweig) kommen aus der gestellten Haltung
  const { flansch } = ruf('arm_stellen', Object.fromEntries(q.map((w, i) => [`q${i + 1}_grad`, w])))
  stand = ruf('aenderungen', { erwarteter_stand: stand, titel: `Punkt ${name}`, operationen: [{ art: 'hinzufuegen', ziel: 'punkt', name, ...flansch }] }).stand
}
ruf('aenderungen', { erwarteter_stand: stand, titel: 'Testlauf ganzer Arm', operationen: SCHRITTE.map((s) => ({ art: 'hinzufuegen', ziel: 'schritt', ...s })) })
const m = PUNKTE.Mitte
ruf('arm_stellen', Object.fromEntries(m.map((w, i) => [`q${i + 1}_grad`, w])))
console.log(JSON.stringify(ruf('simulieren'), null, 1))
