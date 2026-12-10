import { describe, expect, it } from 'vitest'
import { Jog } from '../src/core/jog/jog'
import { vorwaerts } from '../src/core/kinematics/kinematik'
import { appGrenze, profil } from '../src/core/robot/profil'

const ARBEIT = [0, 30, 60, 0, 60, 0]
const DT = 1 / 60

function laufe(j: Jog, sekunden: number) {
  // ganze Zahl Takte (t += DT bis t < s liefe wegen Rundung einen Takt zu viel)
  for (let n = Math.round(sekunden / DT); n > 0; n--) j.takt(DT)
}
const pos = (q: number[]) => {
  const m = vorwaerts(q)
  return [m[0][3], m[1][3], m[2][3]]
}

describe('Gelenk-Jog', () => {
  it('fährt beim Halten mit Rampe an und bremst nach dem Loslassen weich', () => {
    const j = new Jog(ARBEIT)
    j.druecke(0, 1)
    j.takt(DT)
    const erster = j.q[0]
    expect(erster).toBeGreaterThan(0)
    expect(erster).toBeLessThan(j.tempoKanal(0) * DT * 0.2) // erstes Bild: noch langsam
    laufe(j, 1)
    const v = (j.q[0] - erster) / 1
    expect(v).toBeGreaterThan(j.tempoKanal(0) * 0.85)
    j.loslassen(0)
    const beimLoslassen = j.q[0]
    laufe(j, 1)
    const nachlauf = j.q[0] - beimLoslassen
    // Bremsweg bei linearer Rampe: v · Rampe / 2
    expect(nachlauf).toBeCloseTo((j.tempoKanal(0) * profil.jog.rampe_s) / 2, 0)
    expect(j.aktiv()).toBe(false)
  })

  it('ein Schritt von 1° endet genau auf +1,0°', () => {
    const j = new Jog(ARBEIT)
    j.schritt = 1
    j.druecke(5, 1)
    laufe(j, 2)
    expect(j.q[5]).toBeCloseTo(1, 9)
    expect(j.aktiv()).toBe(false)
  })

  it('ein Schritt von 0,1° endet genau', () => {
    const j = new Jog(ARBEIT)
    j.schritt = 0.1
    j.druecke(1, -1)
    laufe(j, 1)
    expect(j.q[1]).toBeCloseTo(29.9, 9)
  })

  it('hält an der App-Grenze (J2 +88°) mit Meldung', () => {
    const j = new Jog([0, 85, 0, 0, 0, 0])
    j.tempo = 1
    j.druecke(1, 1)
    laufe(j, 3)
    expect(j.q[1]).toBe(appGrenze(profil.gelenke[1])[1])
    expect(j.q[1]).toBe(88)
    expect(j.meldung?.was).toContain('J2')
  })

  it('kein Gelenk ist schneller als Motor und Untersetzung (J2 höchstens 33,3 °/s)', () => {
    const j = new Jog(ARBEIT)
    j.tempo = 1
    j.druecke(1, 1)
    const a = j.q[1]
    laufe(j, 1)
    expect(j.q[1] - a).toBeLessThanOrEqual(33.4)
  })
})

describe('Kartesischer Jog', () => {
  it('z hoch fährt gerade: x und y bleiben, Tempo stimmt', () => {
    const j = new Jog(ARBEIT)
    j.setzeModus('kartesisch')
    const p0 = pos(j.q)
    j.druecke(2, 1)
    laufe(j, 1.5)
    j.loslassen(2)
    laufe(j, 1)
    const p1 = pos(j.q)
    expect(Math.abs(p1[0] - p0[0])).toBeLessThan(1e-6)
    expect(Math.abs(p1[1] - p0[1])).toBeLessThan(1e-6)
    // 50 mm/s × (1,5 s − Rampe/2 + Rampe/2) = 75 mm
    expect(p1[2] - p0[2]).toBeCloseTo(75, 0)
    expect(j.meldung).toBeNull()
  })

  it('Ausrichtung des Flansches bleibt beim Verschieben gleich', () => {
    const j = new Jog(ARBEIT)
    j.setzeModus('kartesisch')
    const r0 = vorwaerts(j.q)
    j.druecke(0, -1)
    laufe(j, 0.5)
    j.loslassen(0)
    laufe(j, 0.5)
    const r1 = vorwaerts(j.q)
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) expect(r1[a][b]).toBeCloseTo(r0[a][b], 9)
  })

  it('Schritt 10 mm in y endet genau', () => {
    const j = new Jog(ARBEIT)
    j.setzeModus('kartesisch')
    j.schritt = 10
    const p0 = pos(j.q)
    j.druecke(1, 1)
    laufe(j, 2)
    const p1 = pos(j.q)
    expect(p1[1] - p0[1]).toBeCloseTo(10, 6)
    expect(p1[0] - p0[0]).toBeCloseTo(0, 6)
  })

  it('startet nicht in der Nullstellung (Handgelenk gestreckt)', () => {
    const j = new Jog([0, 0, 0, 0, 0, 0])
    j.setzeModus('kartesisch')
    j.druecke(0, 1)
    laufe(j, 0.5)
    expect(j.q).toEqual([0, 0, 0, 0, 0, 0])
    expect(j.meldung?.art).toBe('fehler')
    expect(j.meldung?.was).toContain('J5')
  })

  it('hält am Rand der Reichweite an, statt den Arm zu überstrecken', () => {
    const j = new Jog(ARBEIT)
    j.setzeModus('kartesisch')
    j.tempo = 1
    j.druecke(0, 1)
    laufe(j, 10)
    expect(j.meldung).not.toBeNull()
    expect(Math.abs(j.q[2])).toBeGreaterThanOrEqual(profil.jog.singularitaet.j3_stopp_grad - 1e-9)
    expect(j.aktiv()).toBe(false)
  })

  it('3D-Griff (echter Arm): TCP fährt mit Tempo zum Zielpunkt und hält dort', () => {
    const j = new Jog(ARBEIT)
    j.sofortFolgen = false
    const p0 = pos(j.q)
    const ziel: [number, number, number] = [p0[0] - 40, p0[1] + 60, p0[2] + 30]
    j.folge(ziel)
    laufe(j, 4)
    const p1 = pos(j.q)
    for (let i = 0; i < 3; i++) expect(p1[i]).toBeCloseTo(ziel[i], 1)
  })

  it('3D-Griff (Simulation): Arm steht nach einem Takt am Ziel, Drehung bleibt', () => {
    const j = new Jog(ARBEIT)
    const p0 = pos(j.q)
    const ziel: [number, number, number] = [p0[0] - 40, p0[1] + 60, p0[2] + 30]
    j.folge(ziel)
    laufe(j, 0.02)
    const p1 = pos(j.q)
    for (let i = 0; i < 3; i++) expect(p1[i]).toBeCloseTo(ziel[i], 6)
    expect(j.aktiv()).toBe(false)
    // unerreichbar weit weg: Arm bleibt stehen und meldet es
    const vorher = [...j.q]
    j.folge([2000, 0, 300])
    laufe(j, 0.02)
    expect(j.q).toEqual(vorher)
    expect(j.meldung).not.toBeNull()
  })
})
