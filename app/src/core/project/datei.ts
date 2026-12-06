/**
 * projekt.json lesen und schreiben (Planung 11.2 und 11.4).
 * Schreiben: Schlüssel sortiert, 2 Leerzeichen Einzug, eine Eigenschaft pro Zeile (gut für git).
 * Lesen: JSON → Migration auf das aktuelle Schema → Prüfung mit Zod.
 */
import { AKTUELLES_SCHEMA, Projekt, type ProjektT } from './schema'

/** Migrationsschritte: Schlüssel n wandelt Schema n in n + 1. Schema 1 ist das erste, darum noch leer. */
export type Migrationen = Record<number, (alt: Record<string, unknown>) => Record<string, unknown>>
export const MIGRATIONEN: Migrationen = {}

function sortiert(wert: unknown): unknown {
  if (Array.isArray(wert)) return wert.map(sortiert)
  if (wert && typeof wert === 'object') {
    return Object.fromEntries(
      Object.keys(wert as object)
        .sort()
        .map((k) => [k, sortiert((wert as Record<string, unknown>)[k])]),
    )
  }
  return wert
}

/** Zahlen auf 0,001 mm bzw. 0,001° runden, damit git keine Rundungsrauschen-Änderungen sieht. */
function gerundet(wert: unknown): unknown {
  if (typeof wert === 'number') return Math.round(wert * 1000) / 1000 + 0 // + 0 macht −0 zu 0
  if (Array.isArray(wert)) return wert.map(gerundet)
  if (wert && typeof wert === 'object') return Object.fromEntries(Object.entries(wert).map(([k, v]) => [k, gerundet(v)]))
  return wert
}

export function inText(p: ProjektT): string {
  return JSON.stringify(sortiert(gerundet(p)), null, 2) + '\n'
}

export type LadeErgebnis =
  | { ok: true; projekt: ProjektT; migriertVon: number | null; nurLesen: false }
  | { ok: true; projekt: ProjektT; migriertVon: null; nurLesen: true; schemaDatei: number }
  | { ok: false; fehler: string }

export function ausText(text: string, migrationen: Migrationen = MIGRATIONEN, aktuell = AKTUELLES_SCHEMA): LadeErgebnis {
  let roh: unknown
  try {
    roh = JSON.parse(text)
  } catch (e) {
    return { ok: false, fehler: `Die Datei ist kein gültiges JSON (${(e as Error).message}).` }
  }
  if (!roh || typeof roh !== 'object' || typeof (roh as { schema?: unknown }).schema !== 'number') {
    return { ok: false, fehler: 'Die Datei hat keine Schema-Nummer und ist darum kein Projekt dieser App.' }
  }
  let daten = roh as Record<string, unknown>
  const start = daten.schema as number

  // Neuer als die App: nur lesend öffnen, soweit die bekannten Teile passen (Planung 11.4)
  if (start > aktuell) {
    const r = Projekt.safeParse({ ...daten, schema: aktuell })
    if (!r.success) return { ok: false, fehler: `Das Projekt hat Schema ${start}; diese App kennt nur bis ${aktuell}. Bitte die App aktualisieren.` }
    return { ok: true, projekt: r.data, migriertVon: null, nurLesen: true, schemaDatei: start }
  }

  for (let n = start; n < aktuell; n++) {
    const schritt = migrationen[n]
    if (!schritt) return { ok: false, fehler: `Für Schema ${n} → ${n + 1} fehlt ein Umstellungsschritt.` }
    daten = { ...schritt(daten), schema: n + 1 }
  }

  const r = Projekt.safeParse(daten)
  if (!r.success) {
    const f = r.error.issues[0]
    return { ok: false, fehler: `Die Projektdatei passt nicht zum Schema: ${f.path.join('.') || '(oben)'} – ${f.message}.` }
  }
  return { ok: true, projekt: r.data, migriertVon: start < aktuell ? start : null, nurLesen: false }
}
