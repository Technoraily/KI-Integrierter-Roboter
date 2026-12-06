// Gabelgreifer am Regal: jede der 9 Paletten lässt sich holen (Simulation ohne Fehler), über die KI-Schnittstelle gebaut.
import { describe, expect, it } from 'vitest'
import { kiAufruf, type KiKontext } from '../src/core/mcp/ausfuehren'
import { leeresProjekt, type ProjektT } from '../src/core/project/schema'
// @ts-expect-error reines JS-Hilfsskript
import { GRUND, GRUND_RY, regalOps, REIHEN, SPALTEN } from '../tools/regal-ops.mjs'

function kontext(): KiKontext {
  const k: KiKontext = {
    projekt: leeresProjekt(),
    stand: () => 'test:0',
    nurLesen: false,
    armVerbunden: false,
    q: [0, 30, 60, 0, 60, 0],
    aendern(_t, fn) {
      const neu = structuredClone(k.projekt) as ProjektT
      fn(neu)
      k.projekt = neu
    },
    armSetzen() {},
    oben: () => null,
    rueckgaengig() {},
  }
  return k
}

describe('Regal mit Gabelgreifer', () => {
  const alle: string[] = REIHEN.flatMap(([r]: [string]) => SPALTEN.map(([c]: [string]) => r + c))
  it.each(alle)('Palette %s holen: Simulation ohne Fehler', (pal) => {
    const k = kontext()
    // Werkzeug montiert der Mensch; hier direkt im Projekt
    k.projekt.werkzeuge.push({ id: 'w1', profil: 'gabelgreifer', name: 'Gabelgreifer', tcp: { xyz: [29, 0, 52.4], rpy: [0, 0, 0] }, masse_kg: 0.06 })
    k.projekt.aufgaben[0].werkzeug = 'w1'
    const g = JSON.parse(kiAufruf('erreichbar', { x_mm: GRUND[0], y_mm: GRUND[1], z_mm: GRUND[2], rx_grad: 0, ry_grad: GRUND_RY, rz_grad: 0 }, k).text)
    k.q = g.naechster.q
    const r = kiAufruf('aenderungen', { erwarteter_stand: 'test:0', titel: 'Regal', operationen: regalOps(pal) }, k)
    expect(r.ok, r.text).toBe(true)
    const sim = JSON.parse(kiAufruf('simulieren', {}, k).text)
    expect(sim.fehler, JSON.stringify(sim.meldungen, null, 1)).toBe(0)
    const ab = JSON.parse(kiAufruf('ablauf_lesen', {}, k).text)
    expect(JSON.stringify(ab)).toContain('"hub_mm":8')
  })
})
