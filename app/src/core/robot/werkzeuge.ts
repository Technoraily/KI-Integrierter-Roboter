/**
 * Werkzeugprofile (Planung 9.4: robots/werkzeuge/*.json). Ein Werkzeug hängt am Flansch: Modell für die
 * Ansicht, grobe Kollisionsquader im Flanschsystem (zählen in der Simulation zu Glied 6) und TCP.
 * Punkte beschreiben vorerst weiter den Flansch; der TCP ist für die KI und spätere Programme angegeben.
 */
import gabelgreifer from '../../../robots/werkzeuge/gabelgreifer.json'
import type { ProjektT } from '../project/schema'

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
