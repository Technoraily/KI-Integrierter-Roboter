import { describe, expect, it } from 'vitest'
import { AUFGABEN, beispielProjekt, type Stand } from '../src/core/einstieg/einstieg'
import { Projekt, type ProjektT } from '../src/core/project/schema'
import { lageAufFlaeche, lageIm, zweigFuer } from '../src/core/project/punkte'
import { simuliere } from '../src/core/sim/simulation'

const ARBEIT = [0, 30, 60, 0, 60, 0]
const erledigt = (projekt: ProjektT, rest: Partial<Stand> = {}) =>
  AUFGABEN.filter((a) => a.erledigt({ projekt, bewegt: false, simuliert: false, ausgefuehrt: false, ...rest })).map((a) => a.id)
function punktAuf(p: ProjektT, name: string, id: string) {
  const o = p.zelle.objekte.find((x) => x.name === name)!
  const welt = lageAufFlaeche([o.lage.xyz[0], o.lage.xyz[1], o.groesse![2]], [0, 0, 1])
  const z = zweigFuer(welt, ARBEIT)
  expect(z, `${name} erreichbar`).not.toBeNull()
  p.punkte.push({ id, name, bezug: o.id, lage: lageIm(p, o.id, welt), zweig: z!.zweig })
}

describe('Geführte erste Aufgabe', () => {
  it('Beispielprojekt ist gültig und am Anfang ist nichts abgehakt', () => {
    const p = beispielProjekt()
    expect(Projekt.safeParse(p).success).toBe(true)
    expect(erledigt(p)).toEqual([])
  })

  it('hakt der Reihe nach ab, und das Programm besteht die Simulation', () => {
    const p = beispielProjekt()
    punktAuf(p, 'Würfel', 'p_a')
    expect(erledigt(p)).toEqual([])
    punktAuf(p, 'Ablage', 'p_b')
    expect(erledigt(p, { bewegt: true })).toEqual(['bewegen', 'punkte'])
    const s = { id: 's_1', typ: 'pickplace' as const, aufnahme: 'p_a', ablage: 'p_a', anfahrhoehe_mm: 50 }
    p.aufgaben[0].schritte.push(s)
    expect(erledigt(p)).toEqual(['punkte']) // Aufnahme = Ablage zählt nicht
    s.ablage = 'p_b'
    expect(erledigt(p)).toEqual(['punkte', 'pickplace'])
    expect(simuliere(p, ARBEIT).meldungen.filter((m) => m.art === 'fehler')).toEqual([])
    expect(erledigt(p, { bewegt: true, simuliert: true, ausgefuehrt: true })).toEqual(AUFGABEN.map((a) => a.id))
  })
})
