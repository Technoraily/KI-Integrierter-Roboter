// Bündel «Lagerregal mit 9 Paletten» für die KI-Schnittstelle (Test des Gabelgreifers, 06.12.2026).
// Verwendet von tests/regal.test.ts und zum Aufbau in der App:
//   node tools/regal-ops.mjs <stand> <Palette, z. B. B2> > bündel.json ; node tools/mcp-aufruf.mjs aenderungen @bündel.json
// Masse in mm. Paletten 60 x 60 x 40. Die Gabel fährt mittig ein: Flansch 52,4 mm vor der Palettenmitte und
// 37 mm über dem Palettenboden (Zinken 2 mm über dem Regalboden), hebt 8 mm an und zieht heraus.
// Das Regal ist auf die Reichweite des Arms gebaut (geprüft 06.12. mit allen 9 Paletten, tests/regal.test.ts):
// Reihen 88 mm auseinander, weil der Gabelträger bis 67 mm über den Palettenboden reicht (+8 mm Hub).
const E = (n, d) => (typeof process !== 'undefined' && process.env?.[n] ? Number(process.env[n]) : d)
export const FRONT = E('FRONT', 360) // Vorderkante der Regalböden (x)
export const BASIS = E('BASIS', 80) // Oberkante des untersten Bodens
export const TEILUNG = E('TEILUNG', 88) // Abstand der Reihen
export const SPALTE = E('SPALTE', 70) // Abstand der Spalten (y)
export const ANFAHRT = E('ANF', 80)
export const GRUND = [E('GX', 220), 0, E('GZ', 260)]
export const GRUND_RY = E('GRY', 90)
export const UEBERGABE = [E('UX', 200), E('UY', -220), E('UH', 120)] // Mitte x, y und Höhe des Sockels
export const REIHEN = [['A', 0], ['B', 1], ['C', 2]].map(([r, i]) => [r, BASIS + i * TEILUNG])
export const SPALTEN = [['1', SPALTE], ['2', 0], ['3', -SPALTE]]
const HOLZ = '#b08a5a'
const FARBEN = ['#c8312a', '#2f6fb0', '#e0a020', '#3a9a4a', '#8a5ab0', '#c8312a', '#2f6fb0', '#e0a020', '#3a9a4a']
const TIEFE = 70 // Regalböden
const PAL = [60, 60, 40]

export function regalOps(palette = 'B2') {
  const ops = []
  const box = (name, x, y, z, gx, gy, gz, farbe) => ops.push({ art: 'hinzufuegen', ziel: 'objekt', typ: 'box', name, x_mm: x, y_mm: y, z_mm: z, groesse_x_mm: gx, groesse_y_mm: gy, groesse_z_mm: gz, farbe })
  const mx = FRONT + TIEFE / 2
  const breite = 2 * SPALTE + PAL[1] + 16
  const dach = BASIS + 3 * TEILUNG
  REIHEN.forEach(([r, z]) => box('Regal Boden ' + r, mx, 0, z - 8, TIEFE, breite, 8, HOLZ))
  box('Regal Dach', mx, 0, dach - 8, TIEFE, breite, 8, HOLZ)
  box('Regal Wand links', mx, breite / 2 + 4, 0, TIEFE, 8, dach, HOLZ)
  box('Regal Wand rechts', mx, -breite / 2 - 4, 0, TIEFE, 8, dach, HOLZ)
  let i = 0
  for (const [r, zb] of REIHEN) for (const [c, y] of SPALTEN) {
    box('Palette ' + r + c, FRONT + 2 + PAL[0] / 2, y, zb, PAL[0], PAL[1], PAL[2], FARBEN[i++])
    // Gabel waagrecht ins Regal (+x), Zinken unten
    ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Griff ' + r + c, bezug: 'Palette ' + r + c, x_mm: -52.4, y_mm: 0, z_mm: 37, rx_grad: 0, ry_grad: 90, rz_grad: 0 })
  }
  const [ux, uy, uh] = UEBERGABE
  box('Übergabe', ux, uy, 0, 70, 70, uh, '#3c3c3f')
  // Ablage oben auf der Übergabe: Gabel zeigt nach -y (rx 90, ry 90), Palette landet mittig
  ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Übergabe Ablage', bezug: 'Übergabe', x_mm: 0, y_mm: 52.4, z_mm: uh, rx_grad: 90, ry_grad: 90, rz_grad: 0 })
  ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Grundstellung', x_mm: GRUND[0], y_mm: GRUND[1], z_mm: GRUND[2], rx_grad: 0, ry_grad: GRUND_RY, rz_grad: 0 })
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'fahren', ziel_punkt: 'Grundstellung', fahrart: 'ptp', tempo: 'normal' })
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'pickplace', aufnahme: 'Griff ' + palette, ablage: 'Übergabe Ablage', anfahrhoehe_mm: ANFAHRT, hub_mm: 8, tempo: 'normal' })
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'fahren', ziel_punkt: 'Grundstellung', fahrart: 'ptp', tempo: 'normal' })
  return ops
}

if (process.argv[1]?.endsWith('regal-ops.mjs')) {
  const [stand, palette = 'B2'] = process.argv.slice(2)
  console.log(JSON.stringify({ erwarteter_stand: stand, titel: `Lagerregal mit 9 Paletten, holt ${palette}`, operationen: regalOps(palette) }))
}
