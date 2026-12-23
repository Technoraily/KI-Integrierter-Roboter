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
