// Bündel «Lagerregal mit 9 Paletten» für die KI-Schnittstelle (Test des Gabelgreifers, 06.12.2026).
// Verwendet von tests/regal.test.ts und zum Aufbau in der App:
//   node tools/regal-ops.mjs <stand> <Palette, z. B. B2> > bündel.json ; node tools/mcp-aufruf.mjs aenderungen @bündel.json
// Masse in mm. Paletten 60 x 60 x 40. Die Gabel fährt mittig ein: Flansch 68,4 mm vor der Palettenmitte (Rippen 1 mm vor der Palette) und
// 37 mm über dem Palettenboden (Zinken 2 mm über dem Regalboden), hebt 8 mm an und zieht heraus.
// Das Regal ist auf die Reichweite des Arms gebaut (geprüft 06.12. mit allen 9 Paletten, tests/regal.test.ts):
// Reihen 88 mm auseinander, weil der Gabelträger bis 67 mm über den Palettenboden reicht (+8 mm Hub).
const E = (n, d) => (typeof process !== 'undefined' && process.env?.[n] ? Number(process.env[n]) : d)
export const FRONT = E('FRONT', 420) // Vorderkante der Regalböden (x); 10.12.2026: 360 -> 400 (Unterarm 240); 22.12.2026: 420 (Hand 72, J5 oben nur 85°)
export const BASIS = E('BASIS', 80) // Oberkante des untersten Bodens
export const TEILUNG = E('TEILUNG', 88) // Abstand der Reihen
export const SPALTE = E('SPALTE', 70) // Abstand der Spalten (y)
export const ANFAHRT = E('ANF', 100)
export const GRUND = [E('GX', 295), 0, E('GZ', 260)]   // 10.12.2026: x 220 -> 260 (Unterarm 240: bei 220 bräuchte J3 135,4°)
export const GRUND_RY = E('GRY', 90)
export const UEBERGABE = [E('UX', 200), E('UY', -310), E('UH', 120)] // Mitte x, y und Höhe des Sockels
// Werkzeugständer: Säule mit zwei Taschen für die Zinken; der Gabelgreifer steht darin mit den Zinken nach unten,
// die Platte liegt oben auf. Platz = Flanschlage angedockt: 22,4 mm über der Säule (Wechsler 16,4 + Platte 6).
export const STAENDER = [E('SX', 290), E('SY', 220), E('SH', 197.6), E('SRZ', 38)] // 23.12.2026: 230/180 -> 290/220 (echte Unterarmschalen)
export const REIHEN = [['A', 0], ['B', 1], ['C', 2]].map(([r, i]) => [r, BASIS + i * TEILUNG])
export const SPALTEN = [['1', SPALTE], ['2', 0], ['3', -SPALTE]]
const STEHER = '#2f5fa8' // blau wie im Palettenregal
const TRAVERSE = '#e08a1e' // orange Querträger
const WARE = ['#c8312a', '#2f6fb0', '#e0a020', '#3a9a4a', '#8a5ab0', '#ecebe7', '#c8312a', '#2f6fb0', '#e0a020']
/** Flansch vor der Palettenmitte: halbe Palette 30 + Platte bis Zinkenansatz 22,4 + Rippen 15 + 1 mm Luft.
 * Die Rippen des Gabelgreifers ragen 15 mm über die Platte; so bleiben sie vor der Palette (Zinken 44 mm drin). */
export const GRIFF_X = 30 + 22.4 + 15 + 1
const TIEFE = 56 // Regaltiefe: vordere und hintere Traverse
const PAL = [60, 60, 43] // Palette mit Ware: Holz 13 mm, Ware 30 mm

export function regalOps(palette = 'B2', werkzeugwechsel = true) {
  const ops = []
  const box = (name, x, y, z, gx, gy, gz, farbe, typ = 'box') => ops.push({ art: 'hinzufuegen', ziel: 'objekt', typ, name, x_mm: x, y_mm: y, z_mm: z, groesse_x_mm: gx, groesse_y_mm: gy, groesse_z_mm: gz, farbe })
  // Palettenregal: Steher an den Fachgrenzen, je Ebene eine vordere und hintere Traverse; darunter offen
  const hoehe = BASIS + 2 * TEILUNG + 70
  const grenzen = [-1.5, -0.5, 0.5, 1.5].map((f) => f * SPALTE)
  const breite = 3 * SPALTE + 6
  grenzen.forEach((y, i) => {
    box(`Steher ${i + 1} vorn`, FRONT + 3, y, 0, 6, 6, hoehe, STEHER)
    box(`Steher ${i + 1} hinten`, FRONT + TIEFE - 3, y, 0, 6, 6, hoehe, STEHER)
  })
  for (const [r, z] of REIHEN) {
    box(`Traverse ${r} vorn`, FRONT + 3, 0, z - 8, 6, breite, 8, TRAVERSE)
    box(`Traverse ${r} hinten`, FRONT + TIEFE - 3, 0, z - 8, 6, breite, 8, TRAVERSE)
  }
  let i = 0
  for (const [r, zb] of REIHEN) for (const [c, y] of SPALTEN) {
    // Palette liegt auf den Traversen, 2 mm vor der vorderen Kante
    box('Palette ' + r + c, FRONT - 2 + PAL[0] / 2, y, zb, PAL[0], PAL[1], PAL[2], WARE[i++], 'palette')
    // Gabel waagrecht (+x) in die Einfahröffnungen: Zinken 3…9 mm über dem Palettenboden, Deck ab 10 mm
    ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Griff ' + r + c, bezug: 'Palette ' + r + c, x_mm: -GRIFF_X, y_mm: 0, z_mm: 38, rx_grad: 0, ry_grad: 90, rz_grad: 0 })
  }
  const [ux, uy, uh] = UEBERGABE
  box('Übergabe', ux, uy, 0, 70, 70, uh, '#3c3c3f')
  // Ablage oben auf der Übergabe: Gabel zeigt nach -y (rx 90, ry 90), Palette landet mittig
  ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Übergabe Ablage', bezug: 'Übergabe', x_mm: 0, y_mm: GRIFF_X, z_mm: uh, rx_grad: 90, ry_grad: 90, rz_grad: 0 })
  if (werkzeugwechsel) {
    const [sx, sy, sh, srz] = STAENDER
    box('Werkzeugständer', sx, sy, 0, 70, 70, sh, '#6b6b70')
    ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Platz Gabelgreifer', bezug: 'Werkzeugständer', x_mm: 0, y_mm: 0, z_mm: sh + 22.4, rx_grad: 0, ry_grad: 180, rz_grad: srz })
  }
  ops.push({ art: 'hinzufuegen', ziel: 'punkt', name: 'Grundstellung', x_mm: GRUND[0], y_mm: GRUND[1], z_mm: GRUND[2], rx_grad: 0, ry_grad: GRUND_RY, rz_grad: 0 })
  const wz = (aktion) => ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'werkzeug', werkzeug_aktion: aktion, platz: 'Platz Gabelgreifer', werkzeug: 'gabelgreifer', anfahrt_mm: 120 })
  if (werkzeugwechsel) wz('aufnehmen')
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'fahren', ziel_punkt: 'Grundstellung', fahrart: 'ptp', tempo: 'normal' })
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'pickplace', aufnahme: 'Griff ' + palette, ablage: 'Übergabe Ablage', anfahrhoehe_mm: ANFAHRT, hub_mm: 8, tempo: 'normal' })
  ops.push({ art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'fahren', ziel_punkt: 'Grundstellung', fahrart: 'ptp', tempo: 'normal' })
  if (werkzeugwechsel) wz('ablegen')
  return ops
}

if (process.argv[1]?.endsWith('regal-ops.mjs')) {
  const [stand, palette = 'B2'] = process.argv.slice(2)
  console.log(JSON.stringify({ erwarteter_stand: stand, titel: `Lagerregal mit 9 Paletten, holt ${palette}`, operationen: regalOps(palette) }))
}
