/**
 * Zelle (Planung 5.2, 6.1, 11.2): Objekte und Schutzzonen. Reine Rechnungen ohne three.js.
 * Ursprung eines Objekts = Mitte seiner Grundfläche. Masse in mm, Drehung in Grad.
 */
import type { ObjektT, ProjektT, ZoneT } from '../project/schema'
import { neueId } from '../project/punkte'

export type ObjektTyp = ObjektT['typ']

/** Farben der vorhandenen Filamente (PLA grau/rot/weiss) und Holz für den Tisch. */
export const FARBEN = [
  { name: 'Grau', wert: '#9a9893' },
  { name: 'Weiss', wert: '#ecebe7' },
  { name: 'Rot', wert: '#c22f2a' },
  { name: 'Schwarz', wert: '#2c2c2e' },
  { name: 'Holz', wert: '#c9a77c' },
] as const

export const STANDARDFARBE: Record<ObjektTyp, string> = {
  tisch: '#c9a77c',
  box: '#9a9893',
  zylinder: '#9a9893',
  palette: '#2f6fb0',
  modell: '#ecebe7',
}

const TYPNAME: Record<ObjektTyp, string> = { tisch: 'Tisch', box: 'Box', zylinder: 'Zylinder', palette: 'Palette', modell: 'Modell' }

/** Freien Platz vor dem Arm suchen, damit neue Objekte nicht aufeinander liegen. */
function freierPlatz(p: ProjektT): [number, number, number] {
  const belegt = p.zelle.objekte.filter((o) => o.typ !== 'tisch').map((o) => o.lage.xyz)
  for (let i = 0; i < 12; i++) {
    const y = [0, 120, -120, 240, -240][i % 5]
    const x = 260 + Math.floor(i / 5) * 120
    if (!belegt.some((b) => Math.abs(b[0] - x) < 60 && Math.abs(b[1] - y) < 60)) return [x, y, 0]
  }
  return [260, 0, 0]
}

function neuerName(p: ProjektT, basis: string): string {
  const namen = new Set(p.zelle.objekte.map((o) => o.name))
  for (let i = 1; ; i++) if (!namen.has(`${basis} ${i}`)) return `${basis} ${i}`
}

export function neuesObjekt(p: ProjektT, typ: ObjektTyp, extra: Partial<ObjektT> = {}): ObjektT {
  const groesse: Record<ObjektTyp, [number, number, number] | undefined> = {
    tisch: [600, 400, 0],
    box: [60, 60, 60],
    zylinder: [50, 50, 80],
    palette: [60, 60, 43],
    modell: undefined,
  }
  return {
    id: neueId('o', p),
    name: neuerName(p, extra.name ?? TYPNAME[typ]),
    typ,
    lage: { xyz: typ === 'tisch' ? [150, 0, 0] : freierPlatz(p), rpy: [0, 0, 0] },
    ...(groesse[typ] ? { groesse: groesse[typ] } : {}),
    ...(typ !== 'tisch' ? { kollision: true } : {}),
    ...extra,
    ...(extra.name ? { name: neuerName(p, extra.name) } : {}),
  }
}

export function neueZone(p: ProjektT): ZoneT {
  const [x, y] = freierPlatz(p)
  return { id: neueId('z', p), art: 'verboten', box: [[x - 50, y - 50, 0], [x + 50, y + 50, 150]] }
}

/** Zone als Mitte der Grundfläche + Grösse (für Griffe und Eingabefelder). */
export function zoneMitte(z: ZoneT): { xyz: [number, number, number]; groesse: [number, number, number] } {
  const [a, b] = z.box
  return {
    xyz: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.min(a[2], b[2])],
    groesse: [Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]), Math.abs(b[2] - a[2])],
  }
}

export function zoneAus(xyz: number[], groesse: number[]): ZoneT['box'] {
  const r = (v: number) => Math.round(v * 1000) / 1000
  return [
    [r(xyz[0] - groesse[0] / 2), r(xyz[1] - groesse[1] / 2), r(xyz[2])],
    [r(xyz[0] + groesse[0] / 2), r(xyz[1] + groesse[1] / 2), r(xyz[2] + groesse[2])],
  ]
}

/**
 * Einheit eines importierten Modells raten (Planung 6.1). Grösste Ausdehnung in Dateieinheiten.
 * sicher = false: nachfragen.
 */
export function einheitRaten(ausdehnung: number): { skala: number; einheit: 'mm' | 'cm' | 'm'; sicher: boolean } {
  if (ausdehnung < 2) return { skala: 1000, einheit: 'm', sicher: false } // 0,1 → wohl Meter
  if (ausdehnung < 15) return { skala: 1, einheit: 'mm', sicher: false } // 10: mm oder cm?
  if (ausdehnung > 3000) return { skala: 1, einheit: 'mm', sicher: false } // grösser als jede Zelle
  return { skala: 1, einheit: 'mm', sicher: true }
}

/**
 * Zahl aus einem Eingabefeld, auch als Rechnung («120/2+5», Komma als Dezimalzeichen, «−»).
 * Nur Zahlen, + − * / und Klammern; null, wenn es keine gültige Rechnung ist.
 */
export function rechne(eingabe: string): number | null {
  const s = eingabe.replace(/\s+/g, '').replace(/,/g, '.').replace(/[−–]/g, '-')
  if (!s || !/^[0-9.+\-*/()]+$/.test(s)) return null
  let i = 0
  const zahl = (): number => {
    if (s[i] === '(') {
      i++
      const v = summe()
      if (s[i++] !== ')') throw 0
      return v
    }
    if (s[i] === '-' || s[i] === '+') {
      const vz = s[i++] === '-' ? -1 : 1
      return vz * zahl()
    }
    const m = /^\d*\.?\d+|^\d+\./.exec(s.slice(i))
    if (!m) throw 0
    i += m[0].length
    return parseFloat(m[0])
  }
  const produkt = (): number => {
    let v = zahl()
    while (s[i] === '*' || s[i] === '/') v = s[i++] === '*' ? v * zahl() : v / zahl()
    return v
  }
  const summe = (): number => {
    let v = produkt()
    while (s[i] === '+' || s[i] === '-') v = s[i++] === '+' ? v + produkt() : v - produkt()
    return v
  }
  try {
    const v = summe()
    return i === s.length && Number.isFinite(v) ? v : null
  } catch {
    return null
  }
}

/** Dateiname für den Projektordner: modelle/<name>.stl, ohne Sonderzeichen, eindeutig. */
export function modellPfad(p: ProjektT, dateiname: string): string {
  // NFKD zerlegt «ü» in «u» + Akzentzeichen; \p{M} entfernt die Akzentzeichen
  const basis = dateiname.replace(/\.[^.]+$/, '').normalize('NFKD').replace(/\p{M}/gu, '').replace(/[^\w-]+/g, '_').replace(/^_+|_+$/g, '').toLowerCase() || 'modell'
  const belegt = new Set(p.zelle.objekte.map((o) => o.datei))
  let pfad = `modelle/${basis}.stl`
  for (let i = 2; belegt.has(pfad); i++) pfad = `modelle/${basis}_${i}.stl`
  return pfad
}

/**
 * Palette (verkleinerte Europalette mit Ware): unten Kufen, dazwischen Klötze in drei Reihen quer zur
 * Einfahrrichtung x, oben das Deck, darauf die Ware. Einfahröffnungen für die Gabel liegen zwischen den
 * Klötzen: in y von 6 bis 26 mm neben der Mitte (Zinken des Gabelgreifers bei ±16…24 mm), in z von 2 bis 10 mm.
 * Für die Kollision zählt die ganze Hülle (groesse).
 */
export const PALETTE = { kufe: 2, oeffnung: 8, deck: 3, klotzMitte: 6, oeffnungBis: 26 } as const
export function paletteTeile(g: [number, number, number]): { min: number[]; max: number[]; holz: boolean }[] {
  const [a, b, c] = g
  const { kufe, oeffnung, deck, klotzMitte, oeffnungBis } = PALETTE
  const unten = kufe + oeffnung
  const t: { min: number[]; max: number[]; holz: boolean }[] = []
  for (const [y0, y1] of [[-b / 2, -oeffnungBis], [-klotzMitte, klotzMitte], [oeffnungBis, b / 2]]) {
    t.push({ min: [-a / 2, y0, 0], max: [a / 2, y1, kufe], holz: true }) // Kufe
    for (const x of [-a / 2, -5, a / 2 - 10]) t.push({ min: [x, y0, kufe], max: [x + 10, y1, unten], holz: true }) // Klötze
  }
  for (let i = 0; i < 5; i++) {
    const w = (b - 4 * 3) / 5
    const y0 = -b / 2 + i * (w + 3)
    t.push({ min: [-a / 2, y0, unten], max: [a / 2, y0 + w, unten + deck], holz: true }) // Deckbretter
  }
  t.push({ min: [-a / 2 + 2, -b / 2 + 2, unten + deck], max: [a / 2 - 2, b / 2 - 2, Math.max(unten + deck + 1, c)], holz: false }) // Ware
  return t
}
