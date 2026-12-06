// M5: Punkte relativ zu Objekten, Ablauf mit Dauer und Kurzprüfung (Planung 6.3, 6.4)
import { describe, expect, it } from 'vitest'
import { leeresProjekt, type ProjektT, type SchrittT } from '../src/core/project/schema'
import { lageAufFlaeche, lageIm, matrixAusLage, stellungVonPunkt, weltLage, zweigFuer } from '../src/core/project/punkte'
import { neuesObjekt } from '../src/core/zelle/zelle'
import { berechneAblauf, flanschPunkt } from '../src/core/programm/ablauf'
import { ausText, inText } from '../src/core/project/datei'
import { gelenkHoechst, profil } from '../src/core/robot/profil'

const ARBEIT = [0, 30, 60, 0, 60, 0]

/** Projekt mit Würfel und Ablage, je ein Punkt oben drauf (wie im Beispiel Planung 11.2). */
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
  return p
}

describe('Punkte relativ zu Objekten', () => {
  it('Fläche oben: Werkzeug zeigt senkrecht nach unten, x zum Arm hin; J4 und J6 bleiben nahe 0°', () => {
    const l = lageAufFlaeche([280, 0, 30], [0, 0, 1])
    expect(l.xyz).toEqual([280, 0, 30])
    const m = matrixAusLage(l)
    // Spalte z des Werkzeugs zeigt nach unten, Spalte x zum Arm hin (−x)
    expect([m[0][2], m[1][2], m[2][2]].map((v) => Math.round(v) + 0)).toEqual([0, 0, -1])
    expect([m[0][0], m[1][0], m[2][0]].map((v) => Math.round(v) + 0)).toEqual([-1, 0, 0])
    const z = zweigFuer(l, ARBEIT)!
    expect(Math.abs(z.q[3])).toBeLessThan(1)
    expect(Math.abs(z.q[5])).toBeLessThan(1)
    // seitlich: ebenfalls erreichbar
    expect(zweigFuer(lageAufFlaeche([0, 260, 20], [0, 0, 1]), ARBEIT)).not.toBeNull()
  })

  it('Punkt wandert mit, wenn das Objekt verschoben und gedreht wird', () => {
    const p = beispiel()
    const pa = p.punkte[0]
    expect(pa.lage.xyz).toEqual([0, 0, 30]) // im Würfel: Mitte der Oberseite
    const w = p.zelle.objekte.find((o) => o.id === pa.bezug)!
    w.lage.xyz = [250, -60, 0]
    w.lage.rpy = [0, 0, 90]
    const welt = weltLage(p, pa)!
    expect(welt.xyz[0]).toBeCloseTo(250, 6)
    expect(welt.xyz[1]).toBeCloseTo(-60, 6)
    expect(welt.xyz[2]).toBeCloseTo(30, 6)
    expect('q' in stellungVonPunkt(p, pa)).toBe(true)
  })

  it('Bezug lösen behält die Weltlage', () => {
    const p = beispiel()
    const pa = p.punkte[0]
    const vorher = weltLage(p, pa)!
    const lokal = lageIm(p, undefined, vorher)
    expect(lokal.xyz.map((v) => Math.round(v * 1000) / 1000)).toEqual([280, 0, 30])
  })

  it('fehlendes Bezugsobjekt wird gemeldet', () => {
    const p = beispiel()
    p.zelle.objekte = p.zelle.objekte.filter((o) => o.typ === 'tisch')
    expect(weltLage(p, p.punkte[0])).toBeNull()
    expect(stellungVonPunkt(p, p.punkte[0])).toMatchObject({ grund: expect.stringMatching(/Bezugsobjekt/) })
  })
})

describe('Ablauf', () => {
  it('Pick&Place ergibt 8 Bewegungen; Absenken und Heben sind Geraden um die Anfahrhöhe', () => {
    const p = beispiel()
    p.aufgaben[0].schritte.push({ id: 's_1', typ: 'pickplace', aufnahme: 'p_a', ablage: 'p_b', anfahrhoehe_mm: 50 })
    const a = berechneAblauf(p, ARBEIT)
    expect(a.probleme.size).toBe(0)
    expect(a.bewegungen.map((b) => b.art)).toEqual(['ptp', 'linear', 'greifer', 'linear', 'ptp', 'linear', 'greifer', 'linear'])
    const [ueber, unten] = [a.bewegungen[0], a.bewegungen[1]]
    if (ueber.art !== 'ptp' || unten.art !== 'linear') throw new Error()
    const z1 = flanschPunkt(ueber.q)[2]
    const z2 = flanschPunkt(unten.q)[2]
    expect(z1 - z2).toBeCloseTo(50, 3)
    expect(z2).toBeCloseTo(30, 3)
    expect(a.dauer.get('s_1')).toBeGreaterThan(2 * profil.programm.greifer_s)
  })

  it('Gelenkfahrt: Dauer = grösster Gelenkweg / Gelenktempo + Rampe', () => {
    const p = beispiel()
    p.aufgaben[0].schritte.push({ id: 's_1', typ: 'fahren', ziel: 'p_a', art: 'ptp', tempo: 'normal' })
    const a = berechneAblauf(p, ARBEIT)
    const b = a.bewegungen[0]
    if (b.art !== 'ptp') throw new Error()
    const erwartet = Math.max(...b.q.map((w, i) => Math.abs(w - ARBEIT[i]) / (gelenkHoechst(profil.gelenke[i]) * profil.programm.stufen.normal))) + profil.programm.rampe_s
    expect(b.dauer).toBeCloseTo(erwartet, 9)
    // schneller ist kürzer
    ;(p.aufgaben[0].schritte[0] as Extract<SchrittT, { typ: 'fahren' }>).tempo = 'schnell'
    expect(berechneAblauf(p, ARBEIT).gesamt).toBeLessThan(a.gesamt)
  })

  it('Wiederholen multipliziert die Dauer; Warten und Greifer zählen', () => {
    const p = beispiel()
    p.aufgaben[0].schritte.push({ id: 's_w', typ: 'wiederholen', anzahl: 3, schritte: [{ id: 's_x', typ: 'warten', s: 0.5 }, { id: 's_g', typ: 'greifer', aktion: 'oeffnen' }] })
    const a = berechneAblauf(p, ARBEIT)
    expect(a.dauer.get('s_x')).toBe(0.5)
    expect(a.dauer.get('s_w')).toBeCloseTo(3 * (0.5 + profil.programm.greifer_s), 9)
    expect(a.bewegungen.length).toBe(6)
  })

  it('Kurzprüfung: fehlender Punkt, unerreichbares Ziel, leerer Block', () => {
    const p = beispiel()
    p.punkte.push({ id: 'p_weit', name: 'Weit weg', lage: { xyz: [900, 0, 100], rpy: [180, 0, 0] }, zweig: { schulter: 'vorn', ellbogen: 'oben', hand: 'normal' } })
    p.aufgaben[0].schritte.push(
      { id: 's_1', typ: 'fahren', ziel: 'p_weg', art: 'ptp' },
      { id: 's_2', typ: 'fahren', ziel: 'p_weit', art: 'linear' },
      { id: 's_3', typ: 'wiederholen', anzahl: 2, schritte: [] },
    )
    const a = berechneAblauf(p, ARBEIT)
    expect(a.probleme.get('s_1')?.[0]).toMatch(/Punkt fehlt/)
    expect(a.probleme.get('s_2')?.[0]).toMatch(/Reichweite/)
    expect(a.probleme.get('s_3')?.[0]).toMatch(/leer/)
  })

  it('Programm mit allen Schrittarten übersteht Speichern und Laden', () => {
    const p = beispiel()
    p.aufgaben[0].schritte.push(
      { id: 's_1', typ: 'pickplace', aufnahme: 'p_a', ablage: 'p_b', anfahrhoehe_mm: 40, tempo: 'langsam' },
      { id: 's_2', typ: 'wiederholen', anzahl: 2, schritte: [{ id: 's_3', typ: 'greifer', aktion: 'schliessen' }, { id: 's_4', typ: 'fahren', ziel: 'p_a', art: 'linear', tempo: 'schnell' }] },
    )
    const r = ausText(inText(p))
    expect(r.ok).toBe(true)
    if (r.ok) expect(inText(r.projekt)).toBe(inText(p))
  })
})
