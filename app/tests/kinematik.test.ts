// Parität TypeScript ↔ Python (Planung 10.2 und 16.2). Referenz: fixtures/kinematik.json,
// erzeugt mit `python app/tools/gen_fixtures.py`.
import { describe, expect, it } from 'vitest'
import ref from '../fixtures/kinematik.json'
import { profil } from '../src/core/robot/profil'
import {
  AusserReichweite,
  loesungenRad,
  naechsteLoesung,
  rueckwaertsRad,
  vorwaerts,
  vorwaertsRad,
  type Mat4,
  type Vorzeichen,
} from '../src/core/kinematics/kinematik'

const TOL_MM = 1e-6
const TOL_ROT = 1e-9

function abweichung(a: Mat4, b: Mat4) {
  let lage = 0
  let dreh = 0
  for (let i = 0; i < 3; i++) {
    lage = Math.max(lage, Math.abs(a[i][3] - b[i][3]))
    for (let j = 0; j < 3; j++) dreh = Math.max(dreh, Math.abs(a[i][j] - b[i][j]))
  }
  return { lage, dreh }
}

describe('Roboterprofil = parameter.py', () => {
  it('Längen', () => {
    for (const [k, v] of Object.entries(ref.parameter.masse_mm))
      expect(profil.masse_mm[k as keyof typeof profil.masse_mm]).toBeCloseTo(v, 9)
  })
  it('Gelenkbereiche (J2 −50…+90 seit 06.12.2026)', () => {
    expect(profil.gelenke.map((g) => [g.min, g.max])).toEqual(ref.parameter.gelenkbereich_grad)
  })
  it('Untersetzungen', () => {
    expect(profil.gelenke.map((g) => g.untersetzung)).toEqual(ref.parameter.untersetzung)
  })
})

describe(`Vorwärtsrechnung, ${ref.faelle.length} Stellungen`, () => {
  it('Lage auf 1e-6 mm, Drehung auf 1e-9', () => {
    let max = { lage: 0, dreh: 0 }
    for (const f of ref.faelle) {
      const a = abweichung(vorwaerts(f.q), f.lage)
      max = { lage: Math.max(max.lage, a.lage), dreh: Math.max(max.dreh, a.dreh) }
    }
    expect(max.lage).toBeLessThan(TOL_MM)
    expect(max.dreh).toBeLessThan(TOL_ROT)
  })
  it('Nullstellung zeigt senkrecht nach oben (727 mm, Unterarm 255, Hand 72)', () => {
    const t = vorwaerts([0, 0, 0, 0, 0, 0])
    expect(t[2][3]).toBeCloseTo(727, 9)
  })
})

describe('Rückwärtsrechnung, alle 8 Zweige', () => {
  it('Vorwärts(Rückwärts(Lage)) = Lage, und wo Python keine Lösung hat, auch TypeScript nicht', () => {
    let max = { lage: 0, dreh: 0 }
    let geprueft = 0
    for (const f of ref.faelle) {
      for (const z of f.zweige) {
        const rufe = () => rueckwaertsRad(f.lage, z.ellbogen as Vorzeichen, z.hand as Vorzeichen, z.schulter as Vorzeichen)
        if (z.q === null) {
          expect(rufe).toThrow(AusserReichweite)
          continue
        }
        const a = abweichung(vorwaertsRad(rufe()), f.lage)
        max = { lage: Math.max(max.lage, a.lage), dreh: Math.max(max.dreh, a.dreh) }
        geprueft++
      }
    }
    expect(geprueft).toBeGreaterThan(8000)
    expect(max.lage).toBeLessThan(TOL_MM)
    expect(max.dreh).toBeLessThan(TOL_ROT)
  })

  it('Zweigwahl bestimmt die Vorzeichen von q3 und q5 wie in Python', () => {
    for (const f of ref.faelle.filter((f) => f.art === 'zufall').slice(0, 200))
      for (const z of f.zweige) {
        const q = rueckwaertsRad(f.lage, z.ellbogen as Vorzeichen, z.hand as Vorzeichen, z.schulter as Vorzeichen)
        expect(Math.sign(q[2]) || 1).toBe(z.ellbogen)
        expect(Math.sign(q[4]) || 1).toBe(z.hand)
      }
  })

  it('Anzahl Lösungen innerhalb der Grenzen wie in Python', () => {
    const abweichend = ref.faelle.filter((f) => loesungenRad(f.lage).length !== f.anzahl_in_grenzen)
    expect(abweichend.length).toBe(0)
  })

  it('die Ausgangsstellung ist die nächste Lösung', () => {
    for (const f of ref.faelle.filter((f) => f.art === 'zufall').slice(0, 300)) {
      const q = naechsteLoesung(f.lage, f.q)
      expect(Math.max(...q.map((w, i) => Math.abs(w - f.q[i])))).toBeLessThan(1e-6)
    }
  })

  it('Ziel ausser Reichweite', () => {
    expect(() => rueckwaertsRad(ref.ausser_reichweite.lage)).toThrow(AusserReichweite)
    expect(loesungenRad(ref.ausser_reichweite.lage)).toEqual([])
  })

  it('Singularitäten: Lage stimmt trotzdem', () => {
    for (const f of ref.faelle.filter((f) => f.art === 'singulaer')) {
      const a = abweichung(vorwaertsRad(rueckwaertsRad(f.lage)), f.lage)
      expect(a.lage).toBeLessThan(TOL_MM)
      expect(a.dreh).toBeLessThan(TOL_ROT)
    }
  })
})
