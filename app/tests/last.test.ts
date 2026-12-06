// Parität Lastrechnung TypeScript ↔ Python (software/roboterarm/lastrechnung.py), 1 kg Nutzlast
import { describe, expect, it } from 'vitest'
import { gelenkmomente, VERFUEGBAR } from '../src/core/sim/last'
import faelle from '../fixtures/last.json'

describe('Lastrechnung', () => {
  it.each(faelle)('q = $q', ({ q, m }) => {
    const ts = gelenkmomente(q, [], 1)
    ts.forEach((v, i) => expect(v).toBeCloseTo(m[i], 4))
  })
  it('verfügbares Moment J2 = 0,45 × 72 × 0,65', () => expect(VERFUEGBAR[1]).toBeCloseTo(21.06, 2))
})
