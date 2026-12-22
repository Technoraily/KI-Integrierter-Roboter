// M6: Simulation mit Zeitplan, Prüfungen und grober Kollision (Planung 5.4, 10.4)
import { describe, expect, it } from 'vitest'
import { leeresProjekt, type ProjektT } from '../src/core/project/schema'
import { lageAufFlaeche, lageIm, zweigFuer } from '../src/core/project/punkte'
import { neuesObjekt, neueZone } from '../src/core/zelle/zelle'
import { gliedQuader, probeBei, pruefwert, simuliere, trapez, ueberlappen } from '../src/core/sim/simulation'
import { berechneAblauf } from '../src/core/programm/ablauf'
import { vorwaerts } from '../src/core/kinematics/kinematik'
import { zweigVon } from '../src/core/project/punkte'
import { lageAusMatrix } from '../src/core/project/punkte'

const ARBEIT = [0, 30, 60, 0, 60, 0]

function beispiel(): ProjektT {
  const p = leeresProjekt()
  const w = neuesObjekt(p, 'box', { name: 'Würfel', groesse: [30, 30, 30] })
  w.lage.xyz = [280, 0, 0]
  p.zelle.objekte.push(w)
  const a = neuesObjekt(p, 'box', { name: 'Ablage', groesse: [100, 80, 10] })
  a.lage.xyz = [200, 180, 0]
  p.zelle.objekte.push(a)
  for (const [id, o, z] of [['p_a', w, 30], ['p_b', a, 10]] as const) {
    const welt = lageAufFlaeche([o.lage.xyz[0], o.lage.xyz[1], z], [0, 0, 1])
    const zw = zweigFuer(welt, ARBEIT)!
    p.punkte.push({ id, name: o.name!, bezug: o.id, lage: lageIm(p, o.id, welt), zweig: zw.zweig })
  }
  p.aufgaben[0].schritte.push({ id: 's_1', typ: 'pickplace', aufnahme: 'p_a', ablage: 'p_b', anfahrhoehe_mm: 50 })
  return p
}

describe('Bausteine', () => {
  it('Trapez: 0 am Anfang, 1 am Ende, stetig und steigend', () => {
    let v = 0
    for (let t = 0; t <= 2.0001; t += 0.01) {
      const s = trapez(t, 2, 0.3)
      expect(s).toBeGreaterThanOrEqual(v - 1e-12)
      expect(s - v).toBeLessThan(0.02)
      v = s
    }
    expect(trapez(0, 2, 0.3)).toBe(0)
    expect(trapez(2, 2, 0.3)).toBe(1)
    expect(trapez(1, 2, 0.3)).toBeCloseTo(0.5, 9)
  })

  it('Quader-Test: berühren, überlappen, gedreht getrennt', () => {
    const q = (c: number[], e: number[], w = 0) => ({ c, u: [[Math.cos(w), Math.sin(w), 0], [-Math.sin(w), Math.cos(w), 0], [0, 0, 1]], e })
    expect(ueberlappen(q([0, 0, 0], [1, 1, 1]), q([1.9, 0, 0], [1, 1, 1]))).toBe(true)
    expect(ueberlappen(q([0, 0, 0], [1, 1, 1]), q([2.1, 0, 0], [1, 1, 1]))).toBe(false)
    // 45° gedreht: Ecke reicht bis 1,414
    expect(ueberlappen(q([0, 0, 0], [1, 1, 1]), q([2.3, 0, 0], [1, 1, 1], Math.PI / 4))).toBe(true)
    expect(ueberlappen(q([0, 0, 0], [1, 1, 1]), q([2.5, 0, 0], [1, 1, 1], Math.PI / 4))).toBe(false)
  })

  it('Arm stösst in üblichen Stellungen nicht an sich selbst', () => {
    for (const q of [[0, 0, 0, 0, 0, 0], ARBEIT, [45, 40, 70, 30, 50, -20], [-90, 60, 30, 0, 90, 0], [0, -30, 100, 0, 40, 0]]) {
      const g = gliedQuader(q)
      for (let a = 0; a < 7; a++)
        for (let b = a + 3; b < 7; b++) expect(g[a].some((x) => g[b].some((y) => ueberlappen(x, y))), `q=${q} ${a}-${b}`).toBe(false)
    }
  })
})

describe('Simulation', () => {
  it('Pick&Place ohne Fehler: Dauer wie Schätzung, Teil wandert zur Ablage', () => {
    const p = beispiel()
    const sim = simuliere(p, ARBEIT)
    expect(sim.meldungen.filter((m) => m.art === 'fehler'), JSON.stringify(sim.meldungen)).toEqual([])
    expect(sim.dauer).toBeCloseTo(berechneAblauf(p, ARBEIT).gesamt, 0)
    expect(sim.abschnitte).toHaveLength(1)
    const ende = sim.proben[sim.proben.length - 1]
    const teil = ende.teile.find(([id]) => id === p.zelle.objekte[1].id)
    expect(teil).toBeTruthy()
    // Würfel liegt jetzt auf der Ablage (10 mm hoch) bei (200, 180)
    expect(teil![1][0][3]).toBeCloseTo(200, 0)
    expect(teil![1][1][3]).toBeCloseTo(180, 0)
    expect(teil![1][2][3]).toBeCloseTo(10, 0)
    expect(probeBei(sim, sim.dauer / 2)!.t).toBeLessThanOrEqual(sim.dauer / 2 + 1e-9)
  })

  it('Hindernis auf der Bahn ergibt einen Kollisionsfehler', () => {
    const p = beispiel()
    const turm = neuesObjekt(p, 'box', { name: 'Turm', groesse: [60, 60, 300] })
    turm.lage.xyz = [250, 100, 0]
    p.zelle.objekte.push(turm)
    const sim = simuliere(p, ARBEIT)
    expect(sim.meldungen.some((m) => m.art === 'fehler' && m.was.includes('«Turm'))).toBe(true)
    expect(sim.proben.some((x) => x.zustand === 2)).toBe(true)
  })

  it('Verbotene Zone auf der Bahn ist ein Fehler; ohne Kollision zählt das Objekt nicht', () => {
    const p = beispiel()
    const z = neueZone(p)
    z.box = [[200, -50, 60], [320, 200, 200]]
    p.zelle.zonen.push(z)
    expect(simuliere(p, ARBEIT).meldungen.some((m) => m.was.includes('verbotene'))).toBe(true)
    const q = beispiel()
    const turm = neuesObjekt(q, 'box', { name: 'Turm', groesse: [60, 60, 300], kollision: false })
    turm.lage.xyz = [250, 100, 0]
    q.zelle.objekte.push(turm)
    expect(simuliere(q, ARBEIT).fehler).toBe(0)
  })

  it('Fehlender Punkt erscheint als Fehler; Prüfwert ändert sich mit dem Programm', () => {
    const p = beispiel()
    const w1 = pruefwert(p, ARBEIT)
    p.punkte = p.punkte.filter((x) => x.id !== 'p_b')
    const sim = simuliere(p, ARBEIT)
    expect(sim.fehler).toBeGreaterThan(0)
    expect(sim.meldungen[0].schritt).toBe('s_1')
    expect(pruefwert(p, ARBEIT)).not.toBe(w1)
  })

  it('Gerade Fahrt durch den Fuss: Kollision oder Reichweite wird gemeldet', () => {
    const p = beispiel()
    // Ziel genau auf der anderen Seite: gerade Linie führt durch die J1-Achse
    const welt = lageAufFlaeche([-280, 0, 30], [0, 0, 1])
    const zw = zweigFuer(welt, [180, 30, 60, 0, 60, 0])
    if (!zw) return // nicht erreichbar: nichts zu prüfen
    p.punkte.push({ id: 'p_c', name: 'Hinten', lage: welt, zweig: zw.zweig })
    p.aufgaben[0].schritte = [{ id: 's_2', typ: 'fahren', ziel: 'p_a', art: 'ptp' }, { id: 's_3', typ: 'fahren', ziel: 'p_c', art: 'linear' }]
    const sim = simuliere(p, ARBEIT)
    expect(sim.fehler + sim.warnungen).toBeGreaterThan(0)
  })
})

describe('Pick&Place ohne Objekt', () => {
  it('Aufnahme als freier Punkt: Warnung «greift ins Leere», aber kein Fehler', () => {
    const p = beispiel()
    p.punkte[0].bezug = undefined
    p.punkte[0].lage = { xyz: [280, 0, 30], rpy: p.punkte[0].lage.rpy }
    const ablauf = berechneAblauf(p, ARBEIT)
    const text = ablauf.probleme.get('s_1')?.[0] ?? ''
    expect(text).toContain('ins Leere')
    expect(ablauf.warnungen.has(text)).toBe(true)
    const sim = simuliere(p, ARBEIT)
    expect(sim.meldungen.find((m) => m.was.includes('ins Leere'))?.art).toBe('warnung')
  })
})

describe('Gelenkfahrt über den Bereich', () => {
  it('fährt von +140° nach −60° über die Mitte, nie durch den Anschlag bei ±180°', () => {
    const p = leeresProjekt()
    const ziele = [[140, 0, 80, 0, 50, 120], [-60, 30, 60, 0, 60, -120]]
    ziele.forEach((q, i) => {
      const lage = lageAusMatrix(vorwaerts(q))
      p.punkte.push({ id: `p_${i}`, name: `P${i}`, lage, zweig: zweigVon(q) })
      p.aufgaben[0].schritte.push({ id: `s_${i}`, typ: 'fahren', ziel: `p_${i}`, art: 'ptp' })
    })
    const sim = simuliere(p, ARBEIT)
    expect(sim.meldungen.filter((m) => m.was.startsWith('Gelenk'))).toEqual([])
    const j1 = sim.proben.map((x) => x.q[0])
    expect(Math.max(...j1)).toBeCloseTo(140, 3)
    expect(j1.at(-1)).toBeCloseTo(-60, 3)
    expect(Math.min(...j1)).toBeCloseTo(-60, 3)
  })
})
