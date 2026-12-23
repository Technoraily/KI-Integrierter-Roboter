// Sperre J2 × J3: der Unterarm darf vorn nicht auf Sockelgehäuse, Grundplatte und Motorkasten fahren.
// Karte aus dem CAD (cad/skripte/arm_sperren.py): höchstes freies J3 je J2 und J1.
import { describe, expect, it } from 'vitest'
import { j3Hoechst, sperrgrund, type Sperrkarte } from '../src/core/robot/sperren'

// kleine Karte zum Nachrechnen: bei J2 60° vorn (J1 0) bis 120°, hinten (J1 10) nur bis 90°
const K: Sperrkarte = { j1: [0, 10, 20], j2: [40, 60], j3_max: [[135, 135, 130], [120, 90, 100]] }

describe('Sperrkarte lesen', () => {
  it('genau auf einem Rasterpunkt gilt dessen Wert minus 2° Reserve', () => {
    expect(j3Hoechst(0, 60, K)).toBe(118)
  })
  it('zwischen Rasterpunkten gilt der strengste Nachbar', () => {
    expect(j3Hoechst(3, 60, K)).toBe(88)
    expect(j3Hoechst(0, 45, K)).toBe(118)
    expect(j3Hoechst(15, 50, K)).toBe(88)
  })
  it('unter dem kleinsten J2 der Karte ist nichts gesperrt', () => {
    expect(j3Hoechst(0, 39.9, K)).toBe(Infinity)
  })
  it('ausserhalb des Rasters gilt der Randwert', () => {
    expect(j3Hoechst(25, 70, K)).toBe(98)
  })
})

describe('Sperrgrund', () => {
  it('nennt Gelenk, Winkel und höchsten Wert', () => {
    const g = sperrgrund([0, 60, 119, 0, 0, 0], K)
    expect(g).toContain('Unterarm')
    expect(g).toContain('118')
  })
  it('ist leer, wenn die Stellung frei ist', () => {
    expect(sperrgrund([0, 60, 118, 0, 0, 0], K)).toBeNull()
    expect(sperrgrund([0, 0, 133, 0, 0, 0], K)).toBeNull()
  })
})

// ---- echte Karte und Einbau ----
import { Jog } from '../src/core/jog/jog'
import { vorwaerts } from '../src/core/kinematics/kinematik'
import { appGrenze, profil } from '../src/core/robot/profil'
import { lageAusMatrix, stellungFuer, zweigFuer, zweigVon } from '../src/core/project/punkte'
import { leeresProjekt } from '../src/core/project/schema'
import { simuliere } from '../src/core/sim/simulation'
import { kiAufruf, type KiKontext } from '../src/core/mcp/ausfuehren'

const TIEF = [0, 80, 120, 0, 40, 0] // Unterarm läge auf der Grundplatte
const DAVOR = [0, 80, 90, 0, 40, 0]
const lage = (q: number[]) => lageAusMatrix(vorwaerts(q))

describe('Karte aus dem CAD', () => {
  it('sperrt vorn die Stellung auf der Grundplatte und lässt die davor frei', () => {
    expect(sperrgrund(TIEF)).not.toBeNull()
    expect(sperrgrund(DAVOR)).toBeNull()
  })
  it('ist hinten beim Motorkasten strenger als vorn', () => {
    expect(sperrgrund([-165, 80, 90, 0, 40, 0])).not.toBeNull()
  })
  it('lässt übliche Stellungen frei', () => {
    for (const q of [[0, 0, 0, 0, 0, 0], [0, 30, 60, 0, 60, 0], [-90, 60, 30, 0, 90, 0], [168, 20, 133, 0, 0, 0]]) expect(sperrgrund(q), String(q)).toBeNull()
  })
})

describe('Bewegen von Hand', () => {
  it('Gelenkfahrt J3 hält vor der Sperre an und meldet sie', () => {
    const j = new Jog(DAVOR)
    j.tempo = 1
    j.druecke(2, 1)
    for (let i = 0; i < 600; i++) j.takt(1 / 60)
    expect(sperrgrund(j.q)).toBeNull()
    expect(j.q[2]).toBeGreaterThan(95)
    expect(j.q[2]).toBeLessThan(appGrenze(profil.gelenke[2])[1] - 10)
    expect(j.meldung?.was).toContain('Sockel')
    expect(j.aktiv()).toBe(false)
  })
  it('aus einer gesperrten Stellung kommt man heraus, aber nicht tiefer hinein', () => {
    const raus = new Jog(TIEF)
    raus.druecke(2, -1)
    for (let i = 0; i < 30; i++) raus.takt(1 / 60)
    expect(raus.q[2]).toBeLessThan(TIEF[2] - 0.5)
    const rein = new Jog(TIEF)
    rein.druecke(2, 1)
    for (let i = 0; i < 30; i++) rein.takt(1 / 60)
    expect(rein.q[2]).toBe(TIEF[2])
  })
})

describe('Punkte, Simulation und KI-Schnittstelle', () => {
  it('ein Punkt in der Sperre gilt als nicht anfahrbar', () => {
    const r = stellungFuer(lage(TIEF), zweigVon(TIEF))
    expect('grund' in r && r.grund).toContain('Sockel')
    const z = zweigFuer(lage(TIEF), TIEF)
    if (z) expect(sperrgrund(z.q)).toBeNull()
  })
  it('die Simulation meldet einen Fehler, wenn die Fahrt durch die Sperre geht', () => {
    // Start und Ziel frei, dazwischen dreht J1 über den Motorkasten hinten
    const von = [-100, 80, 92, 0, 40, 0]
    const nach = [-168, 45, 100, 0, 40, 0]
    expect(sperrgrund(von)).toBeNull()
    expect(sperrgrund(nach)).toBeNull()
    const p = leeresProjekt()
    p.zelle.objekte = p.zelle.objekte.filter((o) => o.typ !== 'tisch')
    p.punkte.push({ id: 'p_z', name: 'Ziel', lage: lage(nach), zweig: zweigVon(nach) } as (typeof p.punkte)[number])
    p.aufgaben[0].schritte.push({ id: 's_1', typ: 'fahren', ziel: 'p_z', art: 'ptp', tempo: 'normal' } as (typeof p.aufgaben)[number]['schritte'][number])
    const s = simuliere(p, von, () => undefined)
    expect(JSON.stringify(s)).toContain('Sockel')
  })
  it('arm_stellen lehnt eine gesperrte Stellung ab', () => {
    let gesetzt = false
    const k = { projekt: leeresProjekt(), stand: () => 'x:0', nurLesen: false, armVerbunden: false, q: DAVOR, aendern() {}, armSetzen() { gesetzt = true }, oben: () => null, rueckgaengig() {} } as unknown as KiKontext
    const r = kiAufruf('arm_stellen', Object.fromEntries(TIEF.map((w, i) => [`q${i + 1}_grad`, w])), k)
    expect(r.ok).toBe(false)
    expect(r.text).toContain('Sockel')
    expect(gesetzt).toBe(false)
  })
})
