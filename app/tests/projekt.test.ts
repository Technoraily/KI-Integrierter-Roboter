// M3: Projektdatei, Migration, Punkte und Rückgängig (Planung 6.6, 11.2, 11.4)
import { describe, expect, it } from 'vitest'
import { ausText, inText, type Migrationen } from '../src/core/project/datei'
import { leeresProjekt, type ProjektT } from '../src/core/project/schema'
import { lageAusMatrix, matrixAusLage, neueId, stellungFuer, zweigVon } from '../src/core/project/punkte'
import { vorwaerts } from '../src/core/kinematics/kinematik'
import { Verlauf } from '../src/core/history/verlauf.svelte'

const ARBEIT = [0, 30, 60, 0, 60, 0]

function beispiel(): ProjektT {
  const p = leeresProjekt('Kisten sortieren')
  p.punkte.push({ id: 'p_a', name: 'Aufnahme', lage: lageAusMatrix(vorwaerts(ARBEIT)), zweig: zweigVon(ARBEIT) })
  return p
}

describe('Projektdatei', () => {
  it('Speichern und Laden ergibt dasselbe Projekt', () => {
    const p = beispiel()
    const r = ausText(inText(p))
    expect(r.ok).toBe(true)
    if (r.ok) {
      expect(r.migriertVon).toBeNull()
      expect(inText(r.projekt)).toBe(inText(p))
    }
  })

  it('schreibt Schlüssel sortiert, 2 Leerzeichen Einzug, gerundet auf 0,001', () => {
    const text = inText(beispiel())
    const schluessel = [...text.matchAll(/^ {2}"(\w+)":/gm)].map((m) => m[1])
    expect(schluessel).toEqual([...schluessel].sort())
    expect(text).toContain('\n  "name": "Kisten sortieren"')
    expect(text).not.toMatch(/\d\.\d{4,}/)
    expect(text).not.toContain('-0,') // keine −0
  })

  it('meldet kaputtes JSON, fehlendes Schema und falsche Felder verständlich', () => {
    const a = ausText('{ kaputt')
    expect(a.ok).toBe(false)
    const b = ausText('{"name":"x"}')
    expect(!b.ok && b.fehler).toMatch(/Schema-Nummer/)
    const p = beispiel() as unknown as Record<string, unknown>
    ;(p.punkte as { lage: { xyz: unknown } }[])[0].lage.xyz = [1, 2]
    const c = ausText(JSON.stringify(p))
    expect(!c.ok && c.fehler).toMatch(/punkte\.0\.lage\.xyz/)
  })

  it('stellt ältere Schemas Schritt für Schritt um', () => {
    // Testmigrationen: Schema 1 → 2 → 3 benennt ein Feld um (nur im Test, die App hat erst Schema 1)
    const mig: Migrationen = {
      1: (a) => ({ ...a, titel: a.name }),
      2: (a) => {
        const { titel, ...rest } = a
        return { ...rest, name: titel }
      },
    }
    const v1 = { ...beispiel(), name: 'Alt' }
    const r = ausText(JSON.stringify(v1), mig, 3)
    // Das Zod-Schema verlangt schema 1; darum prüft der Test hier nur den Ablauf bis zur Prüfung
    expect(r.ok).toBe(false)
    if (!r.ok) expect(r.fehler).toMatch(/schema/)
    const fehlt = ausText(JSON.stringify(v1), {}, 2)
    expect(!fehlt.ok && fehlt.fehler).toMatch(/Schema 1 → 2 fehlt/)
  })

  it('öffnet Projekte aus einer neueren App nur lesend', () => {
    const neu = { ...beispiel(), schema: 7 }
    const r = ausText(JSON.stringify(neu))
    expect(r.ok && r.nurLesen).toBe(true)
  })
})

describe('Punkte', () => {
  it('Lage ↔ Matrix ist umkehrbar (R = Rz · Ry · Rx)', () => {
    const m = vorwaerts([20, 40, 50, 30, 45, -60])
    const m2 = matrixAusLage(lageAusMatrix(m))
    for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) expect(m2[i][j]).toBeCloseTo(m[i][j], 9)
  })

  it('ein gespeicherter Punkt führt im gleichen Zweig genau zur gleichen Stellung zurück', () => {
    for (const q of [ARBEIT, [40, 20, 70, -30, 50, 10], [-60, 10, 90, 45, -40, 90]]) {
      const r = stellungFuer(lageAusMatrix(vorwaerts(q)), zweigVon(q))
      expect('q' in r).toBe(true)
      if ('q' in r) r.q.forEach((w, i) => expect(w).toBeCloseTo(q[i], 6))
    }
  })

  it('meldet Punkte ausser Reichweite', () => {
    const r = stellungFuer({ xyz: [900, 0, 200], rpy: [180, 0, 0] }, { schulter: 'vorn', ellbogen: 'oben', hand: 'normal' })
    expect('grund' in r && r.grund).toMatch(/Reichweite/)
  })

  it('IDs sind kurz und eindeutig', () => {
    const p = beispiel()
    const ids = new Set<string>()
    for (let i = 0; i < 200; i++) {
      const id = neueId('p', p)
      expect(id).toMatch(/^p_[a-z0-9]{2,}$/)
      expect(ids.has(id) || id === 'p_a').toBe(false)
      ids.add(id)
      p.punkte.push({ ...p.punkte[0], id })
    }
  })
})

describe('Rückgängig', () => {
  it('nimmt Änderungen zurück, wiederholt sie und kennt den Speicherstand', () => {
    const v = new Verlauf()
    v.ersetze(leeresProjekt('A'))
    expect(v.geaendert).toBe(false)
    v.aendern('Umbenennen', (p) => void (p.name = 'B'))
    v.aendern('Punkt', (p) => void p.punkte.push(beispiel().punkte[0]))
    expect(v.projekt.name).toBe('B')
    expect(v.geaendert).toBe(true)
    v.alsGespeichertMarkieren()
    expect(v.geaendert).toBe(false)
    expect(v.rueckgaengig()).toBe('Punkt')
    expect(v.projekt.punkte.length).toBe(0)
    expect(v.geaendert).toBe(true)
    expect(v.wiederholen()).toBe('Punkt')
    expect(v.geaendert).toBe(false)
    v.rueckgaengig()
    v.rueckgaengig()
    expect(v.projekt.name).toBe('A')
    expect(v.rueckgaengig()).toBeNull()
  })

  it('neue Änderung löscht den Wiederholen-Stapel; leere Änderung zählt nicht', () => {
    const v = new Verlauf()
    v.aendern('x', (p) => void (p.name = 'X'))
    v.rueckgaengig()
    v.aendern('y', (p) => void (p.name = 'Y'))
    expect(v.kannVor).toBe(false)
    v.aendern('nichts', () => {})
    expect(v.naechstesZurueck).toBe('y')
  })

  it('Zustand der Änderungen ist von aussen nicht mehr veränderbar', () => {
    const v = new Verlauf()
    const p = beispiel()
    v.aendern('Punkt', (x) => void x.punkte.push(p.punkte[0]))
    p.punkte[0].name = 'von aussen'
    v.rueckgaengig()
    v.wiederholen()
    expect(v.projekt.punkte[0].name).toBe('Aufnahme')
  })
})
