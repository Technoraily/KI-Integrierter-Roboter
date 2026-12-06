// Kleine Hilfen für Lagen (4×4, Längen in mm), ohne three.js, damit Kern und Tests unabhängig bleiben.
import { einheit, type Mat4 } from './kinematik'

export type Vek3 = [number, number, number]
export type Mat3 = number[][]

export function position(m: Mat4): Vek3 {
  return [m[0][3], m[1][3], m[2][3]]
}

export function drehung(m: Mat4): Mat3 {
  return [0, 1, 2].map((i) => [m[i][0], m[i][1], m[i][2]])
}

export function lageAus(r: Mat3, p: Vek3): Mat4 {
  const m = einheit()
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) m[i][j] = r[i][j]
    m[i][3] = p[i]
  }
  return m
}

export function mal3(a: Mat3, b: Mat3): Mat3 {
  return [0, 1, 2].map((i) => [0, 1, 2].map((j) => a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]))
}

export function malVek(r: Mat3, v: Vek3): Vek3 {
  return [0, 1, 2].map((i) => r[i][0] * v[0] + r[i][1] * v[1] + r[i][2] * v[2]) as Vek3
}

export const plus = (a: Vek3, b: Vek3): Vek3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
export const minus = (a: Vek3, b: Vek3): Vek3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
export const skal = (a: Vek3, s: number): Vek3 => [a[0] * s, a[1] * s, a[2] * s]
export const laenge = (a: Vek3) => Math.hypot(a[0], a[1], a[2])

/** Drehmatrix aus Drehvektor (Achse × Winkel in rad), Rodrigues-Formel. */
export function drehVektor(w: Vek3): Mat3 {
  const t = laenge(w)
  if (t < 1e-15) return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
  const [x, y, z] = skal(w, 1 / t)
  const c = Math.cos(t)
  const s = Math.sin(t)
  const v = 1 - c
  return [
    [c + x * x * v, x * y * v - z * s, x * z * v + y * s],
    [y * x * v + z * s, c + y * y * v, y * z * v - x * s],
    [z * x * v - y * s, z * y * v + x * s, c + z * z * v],
  ]
}
