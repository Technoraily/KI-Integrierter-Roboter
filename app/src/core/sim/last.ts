/**
 * Lastprüfung: Schwerkraftmoment je Gelenk (Nm), Zeile für Zeile aus software/roboterarm/lastrechnung.py.
 * Massen und Antriebe: robots/kira6_last.json (aus parameter.py erzeugt; Massen geschätzt, Motormomente angenommen).
 * Beschleunigungsmomente sind nicht gerechnet: dafür gilt wie in Python die Sicherheit 1,5.
 */
import last from '../../../robots/kira6_last.json'
import { ACHSEN, gliedlagenRad, zuRad } from '../kinematics/kinematik'

const G = 9.81
export const SICHERHEIT_SOLL = 1.5
/** verfügbares Moment am Gelenk (Nm) = Motormoment × Untersetzung × Wirkungsgrad */
export const VERFUEGBAR = last.antriebe.map((a) => a.motormoment_nm * a.untersetzung * a.wirkungsgrad)

/** Zusatzmasse am Flansch (Werkzeug, gegriffenes Teil): Ort im Flanschsystem in mm. */
export interface Zusatz { ort: number[]; kg: number }

/** Betrag des Schwerkraftmoments an jedem Gelenk (Nm) in Stellung q (Grad); nutzlast am Python-Nutzlastort. */
export function gelenkmomente(q: readonly number[], zusatz: Zusatz[] = [], nutzlast = 0): number[] {
  const lagen = gliedlagenRad(zuRad(q))
  const summen = Array.from({ length: 6 }, () => [0, 0, 0, 0]) // m·x, m·y, m·z (mm·kg), m
  const dazu = (glied: number, ort: number[], kg: number) => {
    const s = summen[glied - 1]
    for (let k = 0; k < 3; k++) s[k] += kg * ort[k]
    s[3] += kg
  }
  for (const m of last.massen) dazu(m.glied, m.ort_mm, m.kg)
  if (nutzlast) dazu(6, last.ort_nutzlast_mm, nutzlast)
  for (const z of zusatz) dazu(6, z.ort, z.kg)
  const momente = Array(6).fill(0)
  const m1 = [0, 0, 0]
  let masse = 0
  for (let i = 5; i >= 0; i--) {
    const L = lagen[i]
    const s = summen[i]
    for (let r = 0; r < 3; r++) m1[r] += L[r][0] * s[0] + L[r][1] * s[1] + L[r][2] * s[2] + L[r][3] * s[3]
    masse += s[3]
    const c = ACHSEN[i] === 'z' ? 2 : 1
    const a = [L[0][c], L[1][c], L[2][c]]
    const h = [0, 1, 2].map((r) => (m1[r] - masse * L[r][3]) / 1000) // m·kg
    // achse · (h × (0, 0, −G))
    const kreuz = [h[1] * -G, -h[0] * -G, 0]
    momente[i] = Math.abs(a[0] * kreuz[0] + a[1] * kreuz[1] + a[2] * kreuz[2])
  }
  return momente
}
