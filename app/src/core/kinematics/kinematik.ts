/**
 * Vorwärts- und Rückwärtskinematik, Zeile für Zeile aus software/roboterarm/kinematik.py.
 *
 * Kette (Nullstellung: Arm senkrecht nach oben, alle Winkel 0):
 *   Rz(q1) · T(H) · Ry(q2) · T(L1) · Ry(q3) · Rz(q4) · T(L2) · Ry(q5) · T(L3) · Rz(q6)
 *
 * Einheiten: Längen in mm. Die Funktionen mit «Rad» rechnen in Radiant wie Python;
 * die übrigen nehmen und liefern Grad (so rechnet der Rest der App, Planung 10.2).
 * Python bleibt die Referenz: tests/kinematik.test.ts vergleicht mit fixtures/kinematik.json.
 */
import { profil } from '../robot/profil'

/** 4×4-Matrix, zeilenweise: m[zeile][spalte]. */
export type Mat4 = number[][]

const RAD = Math.PI / 180
const m = profil.masse_mm

export const ACHSEN = ['z', 'y', 'y', 'z', 'y', 'z'] as const
/** Verschiebung entlang z vor dem jeweiligen Gelenk, mm */
export const VERSATZ = [0, m.h_schulter, m.l_oberarm, 0, m.l_unterarm, m.l_hand] as const

export function einheit(): Mat4 {
  return [
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, 1],
  ]
}

export function mal(a: Mat4, b: Mat4): Mat4 {
  const r = einheit()
  for (let i = 0; i < 4; i++)
    for (let j = 0; j < 4; j++) {
      let s = 0
      for (let k = 0; k < 4; k++) s += a[i][k] * b[k][j]
      r[i][j] = s
    }
  return r
}

function rot(achse: 'y' | 'z', winkel: number): Mat4 {
  const c = Math.cos(winkel)
  const s = Math.sin(winkel)
  const t = einheit()
  if (achse === 'z') {
    t[0][0] = c; t[0][1] = -s
    t[1][0] = s; t[1][1] = c
  } else {
    t[0][0] = c; t[0][2] = s
    t[2][0] = -s; t[2][2] = c
  }
  return t
}

function schub(z: number): Mat4 {
  const t = einheit()
  t[2][3] = z
  return t
}

/** Lage (4×4) jedes Glieds 1..6 in Weltkoordinaten; Glied 6 ist der Flansch. */
export function gliedlagenRad(q: readonly number[]): Mat4[] {
  let t = einheit()
  const lagen: Mat4[] = []
  for (let i = 0; i < 6; i++) {
    t = mal(mal(t, schub(VERSATZ[i])), rot(ACHSEN[i], q[i]))
    lagen.push(t)
  }
  return lagen
}

export function vorwaertsRad(q: readonly number[]): Mat4 {
  return gliedlagenRad(q)[5]
}

export class AusserReichweite extends Error {
  constructor() {
    super('Ziel ausserhalb der Reichweite')
  }
}

export type Vorzeichen = 1 | -1

/**
 * Gelenkwinkel (rad) eines Lösungszweigs für eine Flanschlage.
 * ellbogen wählt das Vorzeichen von q3, hand das von q5,
 * schulter = −1 dreht J1 um 180° und greift über Kopf nach hinten.
 * Grenzen werden hier nicht geprüft, siehe loesungen().
 */
export function rueckwaertsRad(
  ziel: Mat4,
  ellbogen: Vorzeichen = 1,
  hand: Vorzeichen = 1,
  schulter: Vorzeichen = 1,
): number[] {
  // Handgelenkmitte = Flansch minus L_hand entlang der Werkzeug-z-Achse
  const mitte = [0, 1, 2].map((i) => ziel[i][3] - m.l_hand * ziel[i][2])

  const q1 = Math.atan2(schulter * mitte[1], schulter * mitte[0])
  const radial = schulter * Math.hypot(mitte[0], mitte[1])
  const hoehe = mitte[2] - m.h_schulter

  const l1 = m.l_oberarm
  const l2 = m.l_unterarm
  const c3 = (radial ** 2 + hoehe ** 2 - l1 ** 2 - l2 ** 2) / (2 * l1 * l2)
  if (Math.abs(c3) > 1 + 1e-9) throw new AusserReichweite()
  const q3 = ellbogen * Math.acos(Math.max(-1, Math.min(1, c3)))
  const q2 = Math.atan2(radial, hoehe) - Math.atan2(l2 * Math.sin(q3), l1 + l2 * Math.cos(q3))

  // Rest ist eine ZYZ-Zerlegung: R36 = Rz(q4) · Ry(q5) · Rz(q6), R36 = R03ᵀ · R
  const r03 = mal(rot('z', q1), rot('y', q2 + q3))
  const r36 = [0, 1, 2].map((i) => [0, 1, 2].map((j) => r03[0][i] * ziel[0][j] + r03[1][i] * ziel[1][j] + r03[2][i] * ziel[2][j]))
  const s5 = Math.hypot(r36[0][2], r36[1][2])
  let q4: number, q5: number, q6: number
  if (s5 < 1e-9) {
    // Singularität: J4 und J6 fluchten, q4 frei gewählt
    q4 = 0
    if (r36[2][2] > 0) {
      q5 = 0
      q6 = Math.atan2(r36[1][0], r36[0][0])
    } else {
      // Hand ganz zurückgeklappt: R36 = Ry(π) · Rz(q6)
      q5 = Math.PI
      q6 = Math.atan2(r36[1][0], -r36[0][0])
    }
  } else {
    q5 = hand * Math.atan2(s5, r36[2][2])
    q4 = Math.atan2(hand * r36[1][2], hand * r36[0][2])
    q6 = Math.atan2(hand * r36[2][1], -hand * r36[2][0])
  }
  return [q1, q2, q3, q4, q5, q6]
}

/** Liegen alle sechs Winkel (rad) im Gelenkbereich der Firmware (profil min/max)? */
export function inGrenzenRad(q: readonly number[], toleranz = 1e-9): boolean {
  return profil.gelenke.every((g, i) => g.min * RAD - toleranz <= q[i] && q[i] <= g.max * RAD + toleranz)
}

export interface Zweig {
  schulter: Vorzeichen
  ellbogen: Vorzeichen
  hand: Vorzeichen
}

export const ZWEIGE: Zweig[] = []
for (const schulter of [1, -1] as const)
  for (const ellbogen of [1, -1] as const)
    for (const hand of [1, -1] as const) ZWEIGE.push({ schulter, ellbogen, hand })

/** Alle Lösungszweige (bis 8) innerhalb der Gelenkgrenzen, in rad. */
export function loesungenRad(ziel: Mat4): { zweig: Zweig; q: number[] }[] {
  const gefunden: { zweig: Zweig; q: number[] }[] = []
  for (const zweig of ZWEIGE) {
    let q: number[]
    try {
      q = rueckwaertsRad(ziel, zweig.ellbogen, zweig.hand, zweig.schulter)
    } catch (e) {
      if (e instanceof AusserReichweite) return []
      throw e
    }
    if (inGrenzenRad(q)) gefunden.push({ zweig, q })
  }
  return gefunden
}

/** Lösung innerhalb der Grenzen mit dem kleinsten grössten Gelenkweg ab qAktuell (rad). */
export function naechsteLoesungRad(ziel: Mat4, qAktuell: readonly number[]): number[] {
  const kandidaten = loesungenRad(ziel)
  if (!kandidaten.length) throw new Error('Ziel nicht innerhalb der Gelenkgrenzen erreichbar')
  const weg = (q: number[]) => Math.max(...q.map((w, i) => Math.abs(w - qAktuell[i])))
  return kandidaten.reduce((a, b) => (weg(b.q) < weg(a.q) ? b : a)).q
}

// ---- Grad-Schnittstelle für die übrige App ----

export const zuRad = (q: readonly number[]) => q.map((w) => w * RAD)
export const zuGrad = (q: readonly number[]) => q.map((w) => w / RAD)

export function vorwaerts(qGrad: readonly number[]): Mat4 {
  return vorwaertsRad(zuRad(qGrad))
}

export function rueckwaerts(ziel: Mat4, zweig: Zweig): number[] {
  return zuGrad(rueckwaertsRad(ziel, zweig.ellbogen, zweig.hand, zweig.schulter))
}

export function naechsteLoesung(ziel: Mat4, qAktuellGrad: readonly number[]): number[] {
  return zuGrad(naechsteLoesungRad(ziel, zuRad(qAktuellGrad)))
}
