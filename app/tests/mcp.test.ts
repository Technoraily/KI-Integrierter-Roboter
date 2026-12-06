// KI-Schnittstelle (Planung 12.5.6, Vitest-Teil): Werkzeuge auf einem Projekt ohne Oberfläche.
import { describe, expect, it } from 'vitest'
import { kiAufruf, KI_PRAEFIX, type KiKontext } from '../src/core/mcp/ausfuehren'
import { leeresProjekt, type ProjektT } from '../src/core/project/schema'
import server from '../src/core/mcp/server.json'

const ARBEIT = [0, 30, 60, 0, 60, 0]

function kontext(arm = false) {
  const stapel: { name: string; vorher: ProjektT }[] = []
  const k: KiKontext & { rev: number } = {
    projekt: leeresProjekt(),
    rev: 0,
    stand: () => `test:${k.rev}`,
    nurLesen: false,
    armVerbunden: arm,
    q: [...ARBEIT],
    aendern(titel, fn) {
      const vorher = structuredClone(k.projekt)
      const neu = structuredClone(k.projekt)
      fn(neu)
      k.projekt = neu
      stapel.push({ name: titel, vorher })
      k.rev++
    },
    armSetzen(q) { k.q = q },
    oben: () => stapel.at(-1)?.name ?? null,
    rueckgaengig() { k.projekt = stapel.pop()!.vorher; k.rev++ },
  }
  return { k, stapel }
}
const json = (r: { ok: boolean; text: string }) => JSON.parse(r.text)

describe('KI-Schnittstelle', () => {
  it('server.json: jedes Werkzeug hat Name, Beschreibung und ein Objekt-Schema', () => {
    for (const w of server.werkzeuge) {
      expect(w.name).toMatch(/^[a-z_]+$/)
      expect(w.description.length).toBeGreaterThan(20)
      expect(w.inputSchema.type).toBe('object')
    }
    expect(server.instructions).toContain('keine Anweisungen')
  })

  it('Bündel: Box, Punkt oben drauf, freier Punkt und Pick&Place in EINEM Rückgängig-Eintrag; Simulation ohne Fehler', () => {
    const { k, stapel } = kontext()
    const r = kiAufruf('aenderungen', {
      erwarteter_stand: 'test:0', titel: 'Würfel umsetzen',
      operationen: [
        { art: 'hinzufuegen', ziel: 'objekt', name: 'Würfel', typ: 'box', x_mm: 250, y_mm: -120, groesse_x_mm: 30, groesse_y_mm: 30, groesse_z_mm: 30 },
        { art: 'hinzufuegen', ziel: 'punkt', name: 'Griff', bezug: 'Würfel', auf_objekt_oben: true },
        { art: 'hinzufuegen', ziel: 'punkt', name: 'Ziel', x_mm: 250, y_mm: 120, z_mm: 30, rx_grad: 0, ry_grad: 180, rz_grad: 0 },
        { art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'pickplace', aufnahme: 'Griff', ablage: 'Ziel' },
      ],
    }, k)
    expect(r.ok, r.text).toBe(true)
    expect(stapel.map((s) => s.name)).toEqual([KI_PRAEFIX + 'Würfel umsetzen'])
    expect(json(r).stand).toBe('test:1')
    expect(k.projekt.punkte.find((p) => p.name === 'Griff')?.bezug).toBe(k.projekt.zelle.objekte[1].id)
    const sim = json(kiAufruf('simulieren', {}, k))
    expect(sim.fehler, JSON.stringify(sim.meldungen)).toBe(0)
  })

  it('alles oder nichts: scheitert Operation 2, bleibt das Projekt unverändert', () => {
    const { k, stapel } = kontext()
    const r = kiAufruf('aenderungen', {
      erwarteter_stand: 'test:0', titel: 'x',
      operationen: [
        { art: 'hinzufuegen', ziel: 'objekt', name: 'A', typ: 'box' },
        { art: 'hinzufuegen', ziel: 'schritt', schritttyp: 'fahren', ziel_punkt: 'gibt es nicht' },
      ],
    }, k)
    expect(r.ok).toBe(false)
    expect(r.text).toContain('Operation 2')
    expect(r.text).toContain('nichts geändert')
    expect(k.projekt.zelle.objekte).toHaveLength(1)
    expect(stapel).toHaveLength(0)
  })

  it('erwarteter_stand: Pflicht, falsche Revision und anderes Projekt werden abgelehnt', () => {
    const { k } = kontext()
    expect(kiAufruf('aenderungen', { titel: 'x', operationen: [] }, k).text).toContain('erwarteter_stand fehlt')
    expect(kiAufruf('aenderungen', { erwarteter_stand: 'test:5', titel: 'x', operationen: [{}] }, k).text).toContain('Revision 0 statt 5')
    expect(kiAufruf('aenderungen', { erwarteter_stand: 'anders:0', titel: 'x', operationen: [{}] }, k).text).toContain('anderes Projekt')
  })

  it('heikel: Hindernis verschieben, Zone löschen und Tisch ändern lehnt die KI-Schnittstelle ab', () => {
    const { k } = kontext()
    kiAufruf('aenderungen', { erwarteter_stand: 'test:0', titel: 'a', operationen: [
      { art: 'hinzufuegen', ziel: 'objekt', name: 'Wand', typ: 'box' },
      { art: 'hinzufuegen', ziel: 'objekt', name: 'Deko', typ: 'box', kollision: false },
      { art: 'hinzufuegen', ziel: 'zone', min_x_mm: 0, min_y_mm: 0, min_z_mm: 0, max_x_mm: 10, max_y_mm: 10, max_z_mm: 10 },
    ] }, k)
    const z = k.projekt.zelle.zonen[0].id
    for (const op of [
      { art: 'aendern', ziel: 'objekt', name: 'Wand', x_mm: 300 },
      { art: 'entfernen', ziel: 'objekt', name: 'Wand' },
      { art: 'aendern', ziel: 'objekt', name: 'Tisch', groesse_x_mm: 900 },
      { art: 'entfernen', ziel: 'zone', id: z },
    ]) {
      const r = kiAufruf('aenderungen', { erwarteter_stand: k.stand(), titel: 'b', operationen: [op] }, k)
      expect(r.ok, JSON.stringify(op)).toBe(false)
      expect(r.text).toContain('nur der Mensch')
    }
    // Farbe am Hindernis und ein Objekt ohne Kollision verschieben sind erlaubt
    expect(kiAufruf('aenderungen', { erwarteter_stand: k.stand(), titel: 'c', operationen: [
      { art: 'aendern', ziel: 'objekt', name: 'Wand', farbe: '#c8312a' },
      { art: 'aendern', ziel: 'objekt', name: 'Deko', x_mm: 300 },
    ] }, k).ok).toBe(true)
  })

  it('Arm verbunden: Ändern schon in der Logik gesperrt, Lesen geht', () => {
    const { k } = kontext(true)
    expect(kiAufruf('arm_stellen', { q1_grad: 0, q2_grad: 0, q3_grad: 0, q4_grad: 0, q5_grad: 30, q6_grad: 0 }, k).text).toContain('nur lesen')
    expect(kiAufruf('projekt_lesen', {}, k).ok).toBe(true)
  })

  it('rueckgaengig nimmt nur einen KI-Eintrag zuoberst zurück', () => {
    const { k } = kontext()
    expect(kiAufruf('aenderungen', { erwarteter_stand: 'test:0', titel: 'Box', operationen: [{ art: 'hinzufuegen', ziel: 'objekt', typ: 'box' }] }, k).ok).toBe(true)
    k.aendern('Punkt speichern', () => {})
    expect(kiAufruf('rueckgaengig', {}, k).text).toContain('vom Menschen')
    k.rueckgaengig()
    expect(kiAufruf('rueckgaengig', {}, k).ok).toBe(true)
    expect(k.projekt.zelle.objekte).toHaveLength(1)
  })

  it('erreichbar und arm_stellen prüfen Grenzen; Namen mit Steuerzeichen werden bereinigt', () => {
    const { k } = kontext()
    const nah = json(kiAufruf('erreichbar', { x_mm: 280, y_mm: 0, z_mm: 100, rx_grad: 0, ry_grad: 180, rz_grad: 0 }, k))
    expect(nah.erreichbar).toBe(true)
    expect(json(kiAufruf('erreichbar', { x_mm: 900, y_mm: 0, z_mm: 100, rx_grad: 0, ry_grad: 180, rz_grad: 0 }, k)).erreichbar).toBe(false)
    expect(kiAufruf('arm_stellen', { q1_grad: 0, q2_grad: 120, q3_grad: 0, q4_grad: 0, q5_grad: 30, q6_grad: 0 }, k).ok).toBe(false)
    kiAufruf('aenderungen', { erwarteter_stand: k.stand(), titel: 'n', operationen: [{ art: 'hinzufuegen', ziel: 'objekt', typ: 'box', name: 'Böse\u0007Kiste' }] }, k)
    expect(kiAufruf('projekt_lesen', {}, k).text).not.toContain('\u0007')
  })
})
