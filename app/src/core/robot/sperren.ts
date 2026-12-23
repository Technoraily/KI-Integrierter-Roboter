/**
 * Sperre J2 × J3 (× J1): bei weit vorgeneigtem Oberarm trifft der Unterarm sonst auf Sockelgehäuse, Grundplatte
 * oder Motorkasten. Die stehen fest, darum hängt die Grenze auch von J1 ab.
 * Die Karte kommt aus dem CAD (cad/skripte/arm_sperren.py) und enthält je J2 und J1 das höchste freie J3.
 */
import { profil } from './profil'

export interface Sperrkarte {
  j1: number[]
  j2: number[]
  /** höchstes freies J3 in Grad, [j2][j1] */
  j3_max: number[][]
}

/** Rasterstellen links und rechts von w (auf einem Rasterpunkt nur dieser); ausserhalb der Rand. */
function nachbarn(raster: number[], w: number): number[] {
  const rechts = raster.findIndex((r) => r >= w - 1e-9)
  if (rechts < 0) return [raster.length - 1]
  if (rechts === 0 || raster[rechts] <= w + 1e-9) return [rechts]
  return [rechts - 1, rechts]
}

/** Höchstes erlaubtes J3 mit Reserve; zwischen Rasterpunkten gilt der strengste Nachbar. */
export function j3Hoechst(j1: number, j2: number, karte: Sperrkarte): number {
  if (j2 < karte.j2[0]) return Infinity
  const werte = nachbarn(karte.j2, j2).flatMap((z) => nachbarn(karte.j1, j1).map((s) => karte.j3_max[z][s]))
  return Math.min(...werte) - profil.reserve_grad
}

/** Warum die Stellung gesperrt ist, oder null. */
export function sperrgrund(q: readonly number[], karte: Sperrkarte): string | null {
  const hi = j3Hoechst(q[0], q[1], karte)
  if (q[2] <= hi + 1e-6) return null
  const g = (v: number) => v.toFixed(0).replace('-', '−')
  return `Unterarm käme auf den Sockel: J3 darf hier höchstens ${g(Math.floor(hi))}° sein (J2 = ${g(q[1])}°).`
}
