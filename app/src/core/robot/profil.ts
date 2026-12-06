import roh from '../../../robots/kira6.json'

export interface Gelenk {
  name: string
  achse: 'y' | 'z'
  min: number
  max: number
  untersetzung: number
  firmware: string
}

export interface Roboterprofil {
  id: string
  name: string
  masse_mm: { h_schulter: number; l_oberarm: number; l_unterarm: number; l_hand: number }
  reserve_grad: number
  gelenke: Gelenk[]
}

export const profil = roh as Roboterprofil

/** Grenze der App: Firmware-Grenze minus Reserve (Planung 7.4). */
export function appGrenze(g: Gelenk): [number, number] {
  return [g.min + profil.reserve_grad, g.max - profil.reserve_grad]
}

/** Abstand zur nächsten App-Grenze in Grad. */
export function abstandZurGrenze(g: Gelenk, winkel: number): number {
  const [lo, hi] = appGrenze(g)
  return Math.min(winkel - lo, hi - winkel)
}

export type Grenzzustand = 'frei' | 'nahe' | 'grenze'

export function grenzzustand(g: Gelenk, winkel: number): Grenzzustand {
  const a = abstandZurGrenze(g, winkel)
  if (a <= 0.05) return 'grenze'
  if (a < 10) return 'nahe'
  return 'frei'
}
