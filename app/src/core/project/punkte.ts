/**
 * Punkte (Planung 11.2): gespeicherte Flanschlage plus Lösungszweig, damit der Arm den Punkt
 * später genau so wieder anfährt (gleiche Schulter, gleicher Ellbogen, gleiche Hand).
 */
import { loesungenRad, mal, rueckwaerts, vorwaerts, zuGrad, zuRad, type Mat4, type Zweig } from '../kinematics/kinematik'
import { inAppGrenze, profil } from '../robot/profil'
import { sperrgrund } from '../robot/sperren'
import type { LageT, ProjektT, PunktT, SchrittT, ZweigT } from './schema'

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
  const sperre = sperrgrund(q)
  return sperre ? { grund: sperre } : { q }
}

/** Kurze, stabile ID (Planung 11.2), z. B. p_a7; eindeutig im Projekt. */
export function neueId(praefix: string, p: ProjektT): string {
  const belegt = new Set<string>([
    ...p.punkte.map((x) => x.id),
    ...p.zelle.objekte.map((x) => x.id),
    ...p.zelle.zonen.map((x) => x.id),
    ...p.werkzeuge.map((x) => x.id),
    ...p.aufgaben.map((x) => x.id),
    ...p.aufgaben.flatMap((a) => alleSchritte(a.schritte).map((s) => s.id)),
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

/** Alle Schritte, auch in Wiederholen-Blöcken, in Reihenfolge. */
export function alleSchritte(liste: SchrittT[]): SchrittT[] {
  return liste.flatMap((s) => (s.typ === 'wiederholen' ? [s, ...alleSchritte(s.schritte)] : [s]))
}

function invers(m: Mat4): Mat4 {
  // Starre Bewegung: R^T und −R^T·t
  const r = [0, 1, 2].map((i) => [0, 1, 2].map((j) => m[j][i]))
  const t = [0, 1, 2].map((i) => -(r[i][0] * m[0][3] + r[i][1] * m[1][3] + r[i][2] * m[2][3]))
  return [[...r[0], t[0]], [...r[1], t[1]], [...r[2], t[2]], [0, 0, 0, 1]]
}

/** Lage eines Objekts als Matrix (Ursprung Mitte Grundfläche), null wenn es das Objekt nicht gibt. */
export function objektMatrix(p: ProjektT, id: string): Mat4 | null {
  const o = p.zelle.objekte.find((x) => x.id === id)
  return o ? matrixAusLage(o.lage) : null
}

/** Weltlage eines Punkts; bei «bezug» wandert er mit dem Objekt (Planung 6.3). null = Bezug fehlt. */
export function weltLage(p: ProjektT, punkt: PunktT): LageT | null {
  if (!punkt.bezug) return punkt.lage
  const o = objektMatrix(p, punkt.bezug)
  return o ? lageAusMatrix(mal(o, matrixAusLage(punkt.lage))) : null
}

/** Weltlage → Lage im Bezug (oder Welt). */
export function lageIm(p: ProjektT, bezug: string | undefined, welt: LageT): LageT {
  if (!bezug) return welt
  const o = objektMatrix(p, bezug)
  return o ? lageAusMatrix(mal(invers(o), matrixAusLage(welt))) : welt
}

/** Stellung für einen gespeicherten Punkt (mit Bezug), oder ein Grund. */
export function stellungVonPunkt(p: ProjektT, punkt: PunktT): { q: number[] } | { grund: string } {
  const w = weltLage(p, punkt)
  if (!w) return { grund: 'Das Bezugsobjekt des Punkts gibt es nicht mehr.' }
  return stellungFuer(w, punkt.zweig)
}

/**
 * Lage auf einer Fläche (Planung 6.3, Weg 2): Werkzeugachse z zeigt senkrecht in die Fläche hinein,
 * x zeigt zum Arm hin (waagrecht Richtung J1-Achse). So steht die Hand wie von selbst, J4 und J6
 * bleiben nahe 0°. (Mit x entlang Welt-x bräuchten J4 oder J6 genau ±180°, 2° ausserhalb der App-Grenze.)
 * Oben auf einem Objekt vor dem Arm (y = 0) ergibt das rpy = (0, 180, 0).
 */
export function lageAufFlaeche(punkt: number[], normale: number[]): LageT {
  const n = normale.map((v) => v / Math.hypot(...normale))
  const z = n.map((v) => -v)
  const radial = Math.hypot(punkt[0], punkt[1])
  let x = radial > 1 ? [-punkt[0] / radial, -punkt[1] / radial, 0] : [-1, 0, 0]
  if (Math.abs(x[0] * z[0] + x[1] * z[1] + x[2] * z[2]) > 0.95) x = [0, 0, 1] // Fläche zeigt zum Arm: x nach oben
  const d = x[0] * z[0] + x[1] * z[1] + x[2] * z[2]
  x = x.map((v, i) => v - d * z[i])
  const lx = Math.hypot(...x)
  x = x.map((v) => v / lx)
  const y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
  const m: Mat4 = [
    [x[0], y[0], z[0], punkt[0]],
    [x[1], y[1], z[1], punkt[1]],
    [x[2], y[2], z[2], punkt[2]],
    [0, 0, 0, 1],
  ]
  const l = lageAusMatrix(m)
  const r = (v: number) => Math.round(v * 1000) / 1000 + 0 // +0: keine −0
  return { xyz: l.xyz.map(r) as LageT['xyz'], rpy: l.rpy.map(r) as LageT['rpy'] }
}

/** Erreichbarer Zweig für eine Weltlage, am nächsten zur Stellung q; null = nicht erreichbar. */
export function zweigFuer(welt: LageT, q: number[]): { zweig: ZweigT; q: number[] } | null {
  const jetzt = zuRad(q)
  const weg = (x: number[]) => Math.max(...x.map((w, i) => Math.abs(w - jetzt[i])))
  const k = loesungenRad(matrixAusLage(welt)).filter((l) => zuGrad(l.q).every((w, i) => inAppGrenze(profil.gelenke[i], w)) && !sperrgrund(zuGrad(l.q)))
  if (!k.length) return null
  const best = k.reduce((a, b) => (weg(b.q) < weg(a.q) ? b : a))
  return { zweig: zweigName(best.zweig), q: zuGrad(best.q) }
}
