import { expect, test } from 'vitest'
import { J1_RAMPE, J1_TEMPO, zeitplan } from '../src/core/programm/zeitplan'
import { trapez, type Probe } from '../src/core/sim/simulation'

const probe = (t: number, w: number) => ({ t, q: [w, 0, 0, 0, 0, 0] }) as Probe
/** Fahrt um `weg` in `d` s mit Rampe 0,3 s, danach 1 s warten */
function fahrt(weg: number, d: number) {
  const n = Math.ceil(d / 0.02)
  const l = [probe(0, 0)]
  for (let k = 1; k <= n; k++) l.push(probe((k * d) / n, weg * trapez((k * d) / n, d, 0.3)))
  l.push(probe(d + 1, weg))
  return { proben: l }
}

test('J1 bleibt nach dem Dehnen unter Tempo und Beschleunigung des Achstests', () => {
  for (const [weg, d] of [[90, 5.3], [-160, 4.7], [3, 0.5]]) {
    const z = zeitplan(fahrt(weg, d))!
    let vv = 0
    for (let i = 1; i < z.punkte.length; i++) {
      const dt = z.punkte[i][0] - z.punkte[i - 1][0]
      const v = (z.punkte[i][1] - z.punkte[i - 1][1]) / dt
      expect(Math.abs(v)).toBeLessThanOrEqual(J1_TEMPO * 1.001)
      if (i < z.punkte.length - 1) expect(Math.abs(v - vv) / dt).toBeLessThanOrEqual(J1_RAMPE * 1.01)
      vv = v
    }
    expect(z.punkte.at(-1)![1]).toBeCloseTo(weg)
    expect([z.min, z.max]).toEqual([Math.min(0, weg), Math.max(0, weg)].map((x) => expect.closeTo(x)))
  }
})

test('Langsame Programme laufen in Echtzeit, halbes Tempo dauert doppelt so lang', () => {
  const s = fahrt(1, 5)
  expect(zeitplan(s)!.dehnung).toBe(1)
  expect(zeitplan(s, 0.5)!.dauer).toBeCloseTo(12)
})

test('Ohne Bewegung kein Zeitplan', () => {
  expect(zeitplan({ proben: [] })).toBeNull()
  expect(zeitplan({ proben: [probe(0, 0)] })).toBeNull()
})
