// Grobe Kollisionskörper des Arms aus dem Fusion-Modell (public/modelle/kira6.*), Planung 10.4.
// Je Glied werden die Eckpunkte entlang der längsten Richtung in Scheiben von höchstens 60 mm
// geschnitten; jede Scheibe wird ein achsparalleler Quader im Gelenkrahmen (in der Welt: gedrehter Quader).
// Aufruf: node tools/gen_kollision.mjs  → robots/kira6_kollision.json
import { readFileSync, writeFileSync } from 'node:fs'

const meta = JSON.parse(readFileSync('public/modelle/kira6.json', 'utf8'))
const bin = readFileSync('public/modelle/kira6.bin')
const ab = bin.buffer.slice(bin.byteOffset, bin.byteOffset + bin.byteLength)
const SCHEIBE = 60
const punkte = Array.from({ length: 7 }, () => [])
for (const t of meta.teile) {
  const f = new Float32Array(ab, t.pos[0], t.pos[1])
  for (let i = 0; i < f.length; i += 3) punkte[t.glied].push([f[i], f[i + 1], f[i + 2]])
}
const r1 = (v) => Math.round(v * 10) / 10
const glieder = punkte.map((p, glied) => {
  if (!p.length) return { glied, boxen: [] }
  const min = [0, 1, 2].map((a) => Math.min(...p.map((v) => v[a])))
  const max = [0, 1, 2].map((a) => Math.max(...p.map((v) => v[a])))
  const ax = [0, 1, 2].reduce((b, a) => (max[a] - min[a] > max[b] - min[b] ? a : b), 0)
  const n = Math.max(1, Math.ceil((max[ax] - min[ax]) / SCHEIBE))
  const breite = (max[ax] - min[ax]) / n
  const boxen = []
  for (let k = 0; k < n; k++) {
    const lo = min[ax] + k * breite
    const hi = k === n - 1 ? max[ax] + 1e-6 : lo + breite
    const s = p.filter((v) => v[ax] >= lo && v[ax] <= hi)
    if (!s.length) continue
    const ausd = [0, 1, 2].map((a) => (a === ax ? breite : Math.max(...s.map((v) => v[a])) - Math.min(...s.map((v) => v[a]))))
    if (Math.min(...ausd) < 1) continue // nur ein paar Punkte in einer Ebene
    boxen.push({
      min: [0, 1, 2].map((a) => r1(a === ax ? lo : Math.min(...s.map((v) => v[a])))),
      max: [0, 1, 2].map((a) => r1(a === ax ? Math.min(hi, max[ax]) : Math.max(...s.map((v) => v[a])))),
    })
  }
  return { glied, boxen }
})
writeFileSync(
  'robots/kira6_kollision.json',
  JSON.stringify({ quelle: 'erzeugt von tools/gen_kollision.mjs aus public/modelle/kira6.*', einheit: 'mm', scheibe_mm: SCHEIBE, glieder }, null, 1) + '\n',
)
for (const g of glieder) console.log(g.glied, g.boxen.length, g.boxen.map((b) => b.min.map((v, i) => r1(b.max[i] - v)).join('×')).join(' | '))
