/**
 * Zeitplan für J1 aus der Simulation (Planung 5.5, M7). Die Simulation rechnet mit dem Tempo des fertigen
 * Arms; der Achstest mit GRBL fährt langsamer. Darum wird die Zeit für alle Achsen gleich gedehnt.
 */
import type { Simulation } from '../sim/simulation'

export const J1_TEMPO = 12 // °/s, wie TEMPO_REF im Kern
export const J1_RAMPE = 15 // °/s², etwas unter $122 = 20, damit J1 aufholen kann

export interface Zeitplan {
  /** Stützstellen für J1: Zeit in s (schon gedehnt), Winkel in Grad */
  punkte: [number, number][]
  /** Programmzeit am Gerät / Zeit in der Simulation */
  dehnung: number
  dauer: number
  /** Bereich von J1 */
  min: number
  max: number
}

export function zeitplan(sim: Pick<Simulation, 'proben'>, anteil = 1): Zeitplan | null {
  const l = sim.proben.filter((x, i, a) => i === 0 || x.t > a[i - 1].t + 1e-9)
  if (l.length < 2) return null
  let v = 0
  let a = 0
  let vv = 0
  for (let i = 1; i < l.length; i++) {
    const dt = l[i].t - l[i - 1].t
    const vn = (l[i].q[0] - l[i - 1].q[0]) / dt
    v = Math.max(v, Math.abs(vn))
    a = Math.max(a, Math.abs(vn - vv) / Math.min(dt, i > 1 ? l[i - 1].t - l[i - 2].t : dt))
    vv = vn
  }
  a = Math.max(a, Math.abs(vv) / (l[l.length - 1].t - l[l.length - 2].t))
  const dehnung = Math.max(1, v / J1_TEMPO, Math.sqrt(a / J1_RAMPE)) / anteil
  const w = l.map((x) => x.q[0])
  const t0 = l[0].t
  return {
    punkte: l.map((x) => [(x.t - t0) * dehnung, x.q[0]]),
    dehnung,
    dauer: (l[l.length - 1].t - t0) * dehnung,
    min: Math.min(...w),
    max: Math.max(...w),
  }
}
