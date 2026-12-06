/**
 * Werkzeugprofile (Planung 9.4: robots/werkzeuge/*.json). Ein Werkzeug hängt am Flansch: Modell für die
 * Ansicht, grobe Kollisionsquader im Flanschsystem (zählen in der Simulation zu Glied 6) und TCP.
 * Punkte beschreiben vorerst weiter den Flansch; der TCP ist für die KI und spätere Programme angegeben.
 */
import gabelgreifer from '../../../robots/werkzeuge/gabelgreifer.json'
import type { LageT, ProjektT, SchrittT } from '../project/schema'
import { weltLage } from '../project/punkte'

export interface Werkzeugprofil {
  id: string
  name: string
  modelle: { datei: string; farbe: string }[]
  tcp: { xyz: number[]; rpy: number[] }
  masse_kg: number
  hub_mm: number
  kollision: { min: number[]; max: number[]; teil: string }[]
}

export const WERKZEUGPROFILE: Record<string, Werkzeugprofil> = { gabelgreifer }

/** Werkzeug des Programms (Aufgabe 1), oder null = blanker Flansch. */
export function werkzeugVon(p: ProjektT): Werkzeugprofil | null {
  const id = p.aufgaben[0]?.werkzeug
  const w = id ? p.werkzeuge.find((x) => x.id === id) : undefined
  return w ? (WERKZEUGPROFILE[w.profil] ?? null) : null
}

/** Schritte flach (auch in Wiederholen-Blöcken), in Programmreihenfolge. */
function flach(l: SchrittT[]): SchrittT[] {
  return l.flatMap((s) => (s.typ === 'wiederholen' ? [s, ...flach(s.schritte)] : [s]))
}

/**
 * Werkzeug beim Programmstart: am Flansch (montiert) oder im Ständer, falls das Programm es erst aufnimmt.
 * lage = Flanschlage im Ständer (Welt); null = am Flansch.
 */
export function werkzeugStart(p: ProjektT): { profil: Werkzeugprofil; lage: LageT | null } | null {
  const montiert = werkzeugVon(p)
  if (montiert) return { profil: montiert, lage: null }
  const s = flach(p.aufgaben[0]?.schritte ?? []).find((x) => x.typ === 'werkzeug' && x.aktion === 'aufnehmen')
  if (!s || s.typ !== 'werkzeug') return null
  const prof = WERKZEUGPROFILE[s.profil]
  const pt = p.punkte.find((x) => x.id === s.platz)
  const lage = pt && weltLage(p, pt)
  return prof && lage ? { profil: prof, lage } : null
}
