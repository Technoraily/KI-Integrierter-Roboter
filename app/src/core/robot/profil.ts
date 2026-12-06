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
  motordrehzahl_u_min: number
  gelenke: Gelenk[]
  programm: {
    stufen: Record<'langsam' | 'normal' | 'schnell', number>
    linear_max_mm_s: number
    rampe_s: number
    greifer_s: number
  }
  jog: {
    kartesisch_max_mm_s: number
    dreh_max_grad_s: number
    gelenk_max_grad_s: number
    rampe_s: number
    singularitaet: {
      j5_stopp_grad: number
      j5_bremsen_grad: number
      j3_stopp_grad: number
      j3_bremsen_grad: number
      mitte_stopp_mm: number
      mitte_bremsen_mm: number
    }
  }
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

/** Höchstes Gelenktempo aus Motordrehzahl und Untersetzung, °/s (z. B. J2: 400 × 6 / 72 = 33,3). */
export function gelenkTempoMax(g: Gelenk): number {
  return (profil.motordrehzahl_u_min * 6) / g.untersetzung
}

/** Liegt der Winkel innerhalb der App-Grenze (mit Reserve)? */
export function inAppGrenze(g: Gelenk, winkel: number, toleranz = 1e-6): boolean {
  const [lo, hi] = appGrenze(g)
  return winkel >= lo - toleranz && winkel <= hi + toleranz
}

/** Höchstes Gelenktempo in °/s aus Motordrehzahl und Untersetzung (z. B. J1: 400 U/min / 20 = 120 °/s). */
export function gelenkHoechst(g: Gelenk): number {
  return (profil.motordrehzahl_u_min / 60) * 360 / g.untersetzung
}
