/**
 * Punkte (Planung 11.2): gespeicherte Flanschlage plus Lösungszweig, damit der Arm den Punkt
 * später genau so wieder anfährt (gleiche Schulter, gleicher Ellbogen, gleiche Hand).
 */
import { loesungenRad, rueckwaerts, vorwaerts, zuRad, type Mat4, type Zweig } from '../kinematics/kinematik'
import { inAppGrenze, profil } from '../robot/profil'
import type { LageT, ProjektT, ZweigT } from './schema'

const GRAD = 180 / Math.PI

/** Lage aus 4×4-Matrix: rx, ry, rz in Grad mit R = Rz · Ry · Rx (gleich wie die Anzeige im Jog-Panel). */
export function lageAusMatrix(m: Mat4): LageT {
  const ry = Math.asin(Math.max(-1, Math.min(1, -m[2][0])))
  const rx = Math.atan2(m[2][1], m[2][2])
  const rz = Math.atan2(m[1][0], m[0][0])
  return { xyz: [m[0][3], m[1][3], m[2][3]], rpy: [rx * GRAD, ry * GRAD, rz * GRAD] }
}

export function matrixAusLage(l: LageT): Mat4 {
  const [a, b, c] = l.rpy.map((w) => w / GRAD)
  const [ca, sa, cb, sb, cc, sc] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b), Math.cos(c), Math.sin(c)]
  // Rz(c) · Ry(b) · Rx(a)
  return [
    [cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa, l.xyz[0]],
    [sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa, l.xyz[1]],
    [-sb, cb * sa, cb * ca, l.xyz[2]],
    [0, 0, 0, 1],
  ]
}

export const zweigName = (z: Zweig): ZweigT => ({
  schulter: z.schulter > 0 ? 'vorn' : 'hinten',
  ellbogen: z.ellbogen > 0 ? 'oben' : 'unten',
  hand: z.hand > 0 ? 'normal' : 'gekippt',
})
export const zweigZahl = (z: ZweigT): Zweig => ({
  schulter: z.schulter === 'vorn' ? 1 : -1,
  ellbogen: z.ellbogen === 'oben' ? 1 : -1,
  hand: z.hand === 'normal' ? 1 : -1,
})

/** Lösungszweig der aktuellen Stellung: der Zweig, dessen Lösung der Stellung am nächsten liegt. */
export function zweigVon(q: number[]): ZweigT {
  const jetzt = zuRad(q)
  const weg = (x: number[]) => Math.max(...x.map((w, i) => Math.abs(w - jetzt[i])))
  const kandidaten = loesungenRad(vorwaerts(q))
  if (!kandidaten.length) return { schulter: 'vorn', ellbogen: q[2] >= 0 ? 'oben' : 'unten', hand: q[4] >= 0 ? 'normal' : 'gekippt' }
  return zweigName(kandidaten.reduce((a, b) => (weg(b.q) < weg(a.q) ? b : a)).zweig)
}

/** Gelenkwinkel für einen Punkt in seinem Zweig, oder ein Grund, warum es nicht geht. */
export function stellungFuer(lage: LageT, zweig: ZweigT): { q: number[] } | { grund: string } {
  let q: number[]
  try {
    q = rueckwaerts(matrixAusLage(lage), zweigZahl(zweig))
  } catch {
    return { grund: 'Der Punkt liegt ausserhalb der Reichweite des Arms.' }
  }
  const i = q.findIndex((w, k) => !inAppGrenze(profil.gelenke[k], w))
  if (i >= 0) return { grund: `${profil.gelenke[i].name} bräuchte ${q[i].toFixed(1).replace('.', ',')}°, das liegt ausserhalb der Grenzen.` }
  return { q }
}

/** Kurze, stabile ID (Planung 11.2), z. B. p_a7; eindeutig im Projekt. */
export function neueId(praefix: string, p: ProjektT): string {
  const belegt = new Set<string>([
    ...p.punkte.map((x) => x.id),
    ...p.zelle.objekte.map((x) => x.id),
    ...p.zelle.zonen.map((x) => x.id),
    ...p.werkzeuge.map((x) => x.id),
    ...p.aufgaben.map((x) => x.id),
  ])
  for (let laenge = 2; ; laenge++) {
    for (let versuch = 0; versuch < 50; versuch++) {
      const id = `${praefix}_${Math.floor(Math.random() * 36 ** laenge).toString(36).padStart(laenge, '0')}`
      if (!belegt.has(id)) return id
    }
  }
}

/** Nächster freier Name «Punkt n». */
export function neuerPunktName(p: ProjektT): string {
  const namen = new Set(p.punkte.map((x) => x.name))
  let n = p.punkte.length + 1
  while (namen.has(`Punkt ${n}`)) n++
  return `Punkt ${n}`
}
