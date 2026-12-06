// M4: Zelle – Rechnungen ohne 3D (Planung 6.1, 11.2)
import { describe, expect, it } from 'vitest'
import { einheitRaten, modellPfad, neueZone, neuesObjekt, rechne, zoneAus, zoneMitte } from '../src/core/zelle/zelle'
import { leeresProjekt } from '../src/core/project/schema'
import { ausText, inText } from '../src/core/project/datei'
import { stlGeometrie } from '../src/viewport/zellenansicht'

describe('Rechnen in Eingabefeldern', () => {
  it.each([
    ['120/2+5', 65],
    ['12,5', 12.5],
    ['−40', -40],
    ['(10+20)*3', 90],
    ['2*-3', -6],
    [' 7 ', 7],
    ['.5', 0.5],
  ])('%s = %d', (e, w) => expect(rechne(e)).toBeCloseTo(w, 9))
  it.each(['', 'abc', '1+', '2**3', 'alert(1)', '1/0', '(1'])('%s ist ungültig', (e) => expect(rechne(e)).toBeNull())
})

describe('Objekte und Zonen', () => {
  it('neues Projekt hat den Tisch 600 × 400 mm, Mitte 150 mm vor J1', () => {
    const t = leeresProjekt().zelle.objekte[0]
    expect(t).toMatchObject({ typ: 'tisch', groesse: [600, 400, 0], lage: { xyz: [150, 0, 0] } })
  })

  it('neue Objekte bekommen eigene Namen, IDs und freie Plätze', () => {
    const p = leeresProjekt()
    for (let i = 0; i < 4; i++) p.zelle.objekte.push(neuesObjekt(p, 'box'))
    const boxen = p.zelle.objekte.filter((o) => o.typ === 'box')
    expect(boxen.map((b) => b.name)).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4'])
    expect(new Set(boxen.map((b) => b.id)).size).toBe(4)
    const plaetze = boxen.map((b) => b.lage.xyz.slice(0, 2).join(','))
    expect(new Set(plaetze).size).toBe(4)
    expect(boxen.every((b) => b.kollision === true)).toBe(true)
  })

  it('Zone: Mitte/Grösse ↔ Ecken ist umkehrbar', () => {
    const p = leeresProjekt()
    const z = neueZone(p)
    const m = zoneMitte(z)
    expect(zoneAus(m.xyz, m.groesse)).toEqual(z.box)
    expect(m.groesse).toEqual([100, 100, 150])
    expect(m.xyz[2]).toBe(0)
  })

  it('Zelle mit allen Arten übersteht Speichern und Laden', () => {
    const p = leeresProjekt()
    p.zelle.objekte.push(neuesObjekt(p, 'zylinder', { farbe: '#c22f2a' }))
    p.zelle.objekte.push(neuesObjekt(p, 'modell', { name: 'halter', datei: 'modelle/halter.stl', skala: 1000 }))
    p.zelle.zonen.push(neueZone(p))
    const r = ausText(inText(p))
    expect(r.ok).toBe(true)
    if (r.ok) expect(r.projekt.zelle).toEqual(JSON.parse(inText(p)).zelle)
  })

  it('Modellpfade sind sauber und eindeutig', () => {
    const p = leeresProjekt()
    expect(modellPfad(p, 'Halter für Kiste.STL')).toBe('modelle/halter_fur_kiste.stl')
    p.zelle.objekte.push(neuesObjekt(p, 'modell', { datei: 'modelle/halter.stl' }))
    expect(modellPfad(p, 'halter.stl')).toBe('modelle/halter_2.stl')
  })
})

describe('STL-Import', () => {
  // Würfel 0,1 × 0,1 × 0,05 als ASCII-STL (2 Dreiecke reichen für die Hüllbox)
  const stl = `solid t
facet normal 0 0 1
outer loop
vertex 1 1 2
vertex 1.1 1 2
vertex 1.1 1.1 2.05
endloop
endfacet
facet normal 0 0 1
outer loop
vertex 1 1 2
vertex 1.1 1.1 2.05
vertex 1 1.1 2
endloop
endfacet
endsolid t`
  it('schiebt das Modell auf die Mitte der Grundfläche und rät Meter', () => {
    const { geo, ausdehnung, dreiecke } = stlGeometrie(new TextEncoder().encode(stl).buffer as ArrayBuffer)
    geo.computeBoundingBox()
    const b = geo.boundingBox!
    expect(b.min.z).toBeCloseTo(0, 9)
    expect((b.min.x + b.max.x) / 2).toBeCloseTo(0, 9)
    expect((b.min.y + b.max.y) / 2).toBeCloseTo(0, 9)
    expect(ausdehnung).toBeCloseTo(0.1, 6)
    expect(dreiecke).toBe(2)
    expect(einheitRaten(ausdehnung)).toMatchObject({ einheit: 'm', skala: 1000, sicher: false })
  })
  it('Einheit: 10 → nachfragen, 120 → sicher mm, 5000 → nachfragen', () => {
    expect(einheitRaten(10).sicher).toBe(false)
    expect(einheitRaten(120)).toMatchObject({ einheit: 'mm', sicher: true })
    expect(einheitRaten(5000).sicher).toBe(false)
  })
  it('meldet leere Dateien', () => {
    expect(() => stlGeometrie(new TextEncoder().encode('solid leer\nendsolid leer').buffer as ArrayBuffer)).toThrow()
  })
})
