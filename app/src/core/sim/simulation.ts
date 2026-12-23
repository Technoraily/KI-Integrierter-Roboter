/**
 * Simulation (Planung 5.4, 10.3, 10.4, M6): das Programm in Zeitschritten abfahren und prüfen.
 *
 * - Zeitplan: trapezförmiges Tempo mit derselben Dauer wie die Schätzung in ablauf.ts.
 * - Gelenkfahrt: Winkel linear zwischen Start und Ziel (alle Gelenke kommen gleichzeitig an).
 * - Linearfahrt: Flansch auf der Geraden, Drehung gleichmässig (Slerp), Gelenke per IK im Zweig des Ziels.
 * - Prüfungen: Gelenkgrenze, Reichweite, Zweigwechsel/Sprung, Gelenktempo, Singularität (Linearfahrt),
 *   grobe Kollision (Quader aus dem Fusion-Modell gegen Objekte, Zonen und den Arm selbst).
 * Grob heisst: die Quader sind etwas grösser als die Schalen; was hier frei ist, ist sicher frei.
 * Nicht geprüft (später): feine Kollision mit Netzen, Last und Durchhang.
 */
import { gliedlagenRad, mal, rueckwaerts, vorwaerts, zuRad, type Mat4 } from '../kinematics/kinematik'
import { appGrenze, gelenkHoechst, profil } from '../robot/profil'
import { sperrgrund } from '../robot/sperren'
import { matrixAusLage, objektMatrix, zweigVon, zweigZahl } from '../project/punkte'
import type { ProjektT } from '../project/schema'
import { berechneAblauf, type Bewegung } from '../programm/ablauf'
import kollision from '../../../robots/kira6_kollision.json'
import { WERKZEUGPROFILE, werkzeugStart } from '../robot/werkzeuge'
import { gelenkmomente, SICHERHEIT_SOLL, VERFUEGBAR, type Zusatz } from './last'

export const TAKT_S = 0.02 // 50 Proben pro Sekunde, wie die Blockrate (Planung 10.3)
const BERUEHRUNG_MM = 0.5 // Flächen, die sich nur berühren, gelten nicht als Kollision
const SPRUNG_GRAD = 20 // mehr in einem Takt: Zweigwechsel mitten in der Linearfahrt
const TISCH_DICKE = 20

export type Schwere = 'fehler' | 'warnung'

export interface SimMeldung {
  art: Schwere
  schritt: string
  /** Zeitbereich in s */
  von: number
  bis: number
  was: string
  tun: string
}

export interface Probe {
  t: number
  q: number[]
  /** Flansch in Welt, mm */
  p: [number, number, number]
  /** Tempo des Flanschs, mm/s */
  v: number
  /** Index in bewegungen */
  b: number
  /** 0 = in Ordnung, 1 = Warnung, 2 = Fehler (für die eingefärbte Bahn) */
  zustand: 0 | 1 | 2
  /** verschobene Objekte (gegriffen oder abgelegt): id → Weltlage */
  teile: [string, Mat4][]
  /** Werkzeug: Profil und Lage im Ständer (Flanschlage beim Ablegen), lage null = am Flansch */
  werkzeug: { profil: string; lage: Mat4 | null } | null
}

export interface Abschnitt {
  schritt: string
  von: number
  bis: number
}

export interface Simulation {
  proben: Probe[]
  meldungen: SimMeldung[]
  /** oberste Schritte mit Zeitbereich (Wiederholen = ganzer Block) */
  abschnitte: Abschnitt[]
  dauer: number
  fehler: number
  warnungen: number
  /** Prüfwert über Programm, Punkte, Zelle und Start: Freigabe gilt nur dafür (Planung 5.4) */
  pruefwert: string
  start: number[]
  /** Lastprüfung: grösstes Schwerkraftmoment je Gelenk (Nm) und verfügbares Moment */
  last: { gelenk: number; max_nm: number; verfuegbar_nm: number; sicherheit: number }[]
}

// ---------------------------------------------------------------------------------------------
// Quader (OBB) und Trennachsen-Test

interface Quader {
  c: number[]
  u: number[][] // drei Einheitsachsen in Welt
  e: number[] // halbe Kantenlängen
  r?: number // Radius der umhüllenden Kugel (schnelle Vorprüfung)
}

function quaderAus(m: Mat4, min: number[], max: number[], schrumpfen = 0): Quader {
  const cl = [0, 1, 2].map((i) => (min[i] + max[i]) / 2)
  const c = [0, 1, 2].map((r) => m[r][0] * cl[0] + m[r][1] * cl[1] + m[r][2] * cl[2] + m[r][3])
  const u = [0, 1, 2].map((s) => [m[0][s], m[1][s], m[2][s]])
  const e = [0, 1, 2].map((i) => Math.max(0, (max[i] - min[i]) / 2 - schrumpfen))
  return { c, u, e, r: Math.hypot(e[0], e[1], e[2]) }
}

const dot = (a: number[], b: number[]) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

/** Trennachsen-Test für zwei gedrehte Quader (Gottschalk 1996). */
export function ueberlappen(a: Quader, b: Quader): boolean {
  // Vorprüfung: Kugeln um die Quader berühren sich nicht → sicher getrennt
  const ra = a.r ?? Math.hypot(a.e[0], a.e[1], a.e[2])
  const rb = b.r ?? Math.hypot(b.e[0], b.e[1], b.e[2])
  const dx = b.c[0] - a.c[0]
  const dy = b.c[1] - a.c[1]
  const dz = b.c[2] - a.c[2]
  if (dx * dx + dy * dy + dz * dz > (ra + rb) * (ra + rb)) return false
  const R = [0, 1, 2].map((i) => [0, 1, 2].map((j) => dot(a.u[i], b.u[j])))
  const A = R.map((r) => r.map((v) => Math.abs(v) + 1e-9))
  const d = [b.c[0] - a.c[0], b.c[1] - a.c[1], b.c[2] - a.c[2]]
  const t = [0, 1, 2].map((i) => dot(d, a.u[i]))
  for (let i = 0; i < 3; i++) {
    if (Math.abs(t[i]) > a.e[i] + b.e[0] * A[i][0] + b.e[1] * A[i][1] + b.e[2] * A[i][2]) return false
  }
  for (let j = 0; j < 3; j++) {
    const s = t[0] * R[0][j] + t[1] * R[1][j] + t[2] * R[2][j]
    if (Math.abs(s) > a.e[0] * A[0][j] + a.e[1] * A[1][j] + a.e[2] * A[2][j] + b.e[j]) return false
  }
  for (let i = 0; i < 3; i++) {
    const i1 = (i + 1) % 3
    const i2 = (i + 2) % 3
    for (let j = 0; j < 3; j++) {
      const j1 = (j + 1) % 3
      const j2 = (j + 2) % 3
      const ra = a.e[i1] * A[i2][j] + a.e[i2] * A[i1][j]
      const rb = b.e[j1] * A[i][j2] + b.e[j2] * A[i][j1]
      if (Math.abs(t[i2] * R[i1][j] - t[i1] * R[i2][j]) > ra + rb) return false
    }
  }
  return true
}

// ---------------------------------------------------------------------------------------------
// Arm: Quader je Glied aus robots/kira6_kollision.json (Gelenkrahmen, erzeugt aus dem Fusion-Modell)

const GLIED_BOXEN: { min: number[]; max: number[] }[][] = kollision.glieder.map((g) => g.boxen)
const GLIEDNAME = ['Fuss', 'Säule', 'Oberarm', 'Ellbogen', 'Unterarm', 'Handgelenk', 'Flansch']
/** Glieder, die nahe beieinander am selben Gelenk sitzen, dürfen sich berühren (Planung 10.4). */
const SELBST_PAARE: [number, number][] = []
for (let a = 0; a < 7; a++) for (let b = a + 3; b < 7; b++) SELBST_PAARE.push([a, b])

const EINHEIT: Mat4 = [
  [1, 0, 0, 0],
  [0, 1, 0, 0],
  [0, 0, 1, 0],
  [0, 0, 0, 1],
]

/** Quader je Glied; werkzeug = Quader des Werkzeugs im Flanschsystem, sie zählen zu Glied 6 (Flansch). */
export function gliedQuader(q: number[], werkzeug: { min: number[]; max: number[] }[] = []): Quader[][] {
  const lagen = [EINHEIT, ...gliedlagenRad(zuRad(q))]
  return GLIED_BOXEN.map((boxen, i) => (i === 6 ? [...boxen, ...werkzeug] : boxen).map((b) => quaderAus(lagen[i], b.min, b.max)))
}

// ---------------------------------------------------------------------------------------------
// Zelle

interface Hindernis {
  id: string
  name: string
  tisch: boolean
  /** lokale Grenzen um den Ursprung (Mitte der Grundfläche) */
  min: number[]
  max: number[]
  m: Mat4
}

type MasseVon = (datei: string) => [number, number, number] | undefined

function hindernisse(p: ProjektT, masse: MasseVon): Hindernis[] {
  const l: Hindernis[] = []
  for (const o of p.zelle.objekte) {
    if (o.typ !== 'tisch' && o.kollision === false) continue
    const m = objektMatrix(p, o.id)
    if (!m) continue
    let g: number[] | undefined = o.groesse
    if (o.typ === 'modell') {
      const roh = o.datei ? masse(o.datei) : undefined
      g = roh && roh.map((v) => v * (o.skala ?? 1))
    }
    if (!g) continue
    const tisch = o.typ === 'tisch'
    l.push({
      id: o.id,
      name: o.name ?? o.id,
      tisch,
      min: [-g[0] / 2, -g[1] / 2, tisch ? -TISCH_DICKE : 0],
      max: [g[0] / 2, g[1] / 2, tisch ? 0 : g[2]],
      m,
    })
  }
  return l
}

// ---------------------------------------------------------------------------------------------
// Zeitplan

/** Anteil des Wegs nach Zeit t bei Dauer d und Rampe r (trapezförmiges Tempo). */
export function trapez(t: number, d: number, r: number): number {
  if (d <= 0) return 1
  const ta = Math.min(r, d / 2)
  const v = 1 / (d - ta) // Reisetempo: Fläche unter dem Trapez = 1
  if (t <= 0) return 0
  if (t >= d) return 1
  if (t < ta) return (v * t * t) / (2 * ta)
  if (t > d - ta) {
    const s = d - t
    return 1 - (v * s * s) / (2 * ta)
  }
  return v * (t - ta / 2)
}

// Quaternionen für die Drehung der Linearfahrt
function quat(m: Mat4): number[] {
  const tr = m[0][0] + m[1][1] + m[2][2]
  let w: number, x: number, y: number, z: number
  if (tr > 0) {
    const s = Math.sqrt(tr + 1) * 2
    w = s / 4
    x = (m[2][1] - m[1][2]) / s
    y = (m[0][2] - m[2][0]) / s
    z = (m[1][0] - m[0][1]) / s
  } else if (m[0][0] > m[1][1] && m[0][0] > m[2][2]) {
    const s = Math.sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2
    w = (m[2][1] - m[1][2]) / s
    x = s / 4
    y = (m[0][1] + m[1][0]) / s
    z = (m[0][2] + m[2][0]) / s
  } else if (m[1][1] > m[2][2]) {
    const s = Math.sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2
    w = (m[0][2] - m[2][0]) / s
    x = (m[0][1] + m[1][0]) / s
    y = s / 4
    z = (m[1][2] + m[2][1]) / s
  } else {
    const s = Math.sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2
    w = (m[1][0] - m[0][1]) / s
    x = (m[0][2] + m[2][0]) / s
    y = (m[1][2] + m[2][1]) / s
    z = s / 4
  }
  return [w, x, y, z]
}

function slerp(a: number[], b0: number[], s: number): number[] {
  let b = b0
  let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
  if (c < 0) {
    b = b.map((v) => -v)
    c = -c
  }
  if (c > 0.9995) {
    const r = a.map((v, i) => v + s * (b[i] - v))
    const n = Math.hypot(...r)
    return r.map((v) => v / n)
  }
  const th = Math.acos(c)
  const sa = Math.sin((1 - s) * th) / Math.sin(th)
  const sb = Math.sin(s * th) / Math.sin(th)
  return a.map((v, i) => sa * v + sb * b[i])
}

function matrixAus(qq: number[], p: number[]): Mat4 {
  const [w, x, y, z] = qq
  return [
    [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), p[0]],
    [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), p[1]],
    [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y), p[2]],
    [0, 0, 0, 1],
  ]
}

function invers(m: Mat4): Mat4 {
  const r = [0, 1, 2].map((i) => [m[0][i], m[1][i], m[2][i]])
  const t = [0, 1, 2].map((i) => -(r[i][0] * m[0][3] + r[i][1] * m[1][3] + r[i][2] * m[2][3]))
  return [[...r[0], t[0]], [...r[1], t[1]], [...r[2], t[2]], [0, 0, 0, 1]]
}

/** Winkel möglichst nahe am vorigen wählen (±360°), damit J4/J6 nicht scheinbar springen. */
function naheAn(q: number[], vorher: number[]): number[] {
  return q.map((w, i) => {
    let v = w
    while (v - vorher[i] > 180) v -= 360
    while (v - vorher[i] < -180) v += 360
    return v
  })
}

// ---------------------------------------------------------------------------------------------

/** Kurzer, stabiler Prüfwert (FNV-1a) über alles, was die Simulation beeinflusst. */
export function pruefwert(p: ProjektT, start: number[]): string {
  const s = JSON.stringify([p.zelle, p.punkte, p.aufgaben, start.map((w) => Math.round(w * 1000) / 1000), profil.id])
  let h = 0x811c9dc5
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i)
    h = Math.imul(h, 0x01000193)
  }
  return (h >>> 0).toString(16).padStart(8, '0')
}

const fmt = (v: number, n = 1) => v.toFixed(n).replace('.', ',').replace('-', '−')

export function simuliere(p: ProjektT, start: number[], masse: MasseVon = () => undefined): Simulation {
  const ablauf = berechneAblauf(p, start)
  const hin = hindernisse(p, masse)
  // Werkzeug: am Flansch (zählt zur Kollision des Flanschs) oder im Ständer
  const ws = werkzeugStart(p)
  let werkzeug: { profil: string; lage: Mat4 | null } | null = ws ? { profil: ws.profil.id, lage: ws.lage && matrixAusLage(ws.lage) } : null
  // Massen am Flansch: Werkzeug (Schwerpunkt = Mitte seiner Quader) und gegriffenes Teil (Schätzwert je Typ)
  const MASSE_TYP: Record<string, number> = { palette: 0.15, box: 0.1, zylinder: 0.1, modell: 0.1 }
  const objektMasse = new Map(p.zelle.objekte.map((o) => [o.id, o.masse_kg ?? MASSE_TYP[o.typ] ?? 0]))
  const lastMax = Array(6).fill(0)
  const mitte = (boxen: { min: number[]; max: number[] }[]): number[] => {
    let v = 0
    const s = [0, 0, 0]
    for (const b of boxen) {
      const w = (b.max[0] - b.min[0]) * (b.max[1] - b.min[1]) * (b.max[2] - b.min[2])
      for (let k = 0; k < 3; k++) s[k] += (w * (b.min[k] + b.max[k])) / 2
      v += w
    }
    return v ? s.map((x) => x / v) : [0, 0, 0]
  }
  const zusatz = (): Zusatz[] => {
    const z: Zusatz[] = []
    if (werkzeug && !werkzeug.lage) {
      const w = WERKZEUGPROFILE[werkzeug.profil]
      if (w) z.push({ ort: mitte(w.kollision), kg: w.masse_kg })
    }
    if (gegriffen) {
      const h = objekte.get(gegriffen.id)
      if (h) {
        const c = [0, 1, 2].map((k) => (h.min[k] + h.max[k]) / 2)
        const r = gegriffen.rel
        z.push({ ort: [0, 1, 2].map((i) => r[i][0] * c[0] + r[i][1] * c[1] + r[i][2] * c[2] + r[i][3]), kg: objektMasse.get(gegriffen.id) ?? 0 })
      }
    }
    return z
  }
  let werkzeugBoxen = werkzeug && !werkzeug.lage ? (WERKZEUGPROFILE[werkzeug.profil]?.kollision ?? []) : []
  const zonen = p.zelle.zonen
  const S = profil.jog.singularitaet
  const grenzen = profil.gelenke.map(appGrenze)
  const hoechst = profil.gelenke.map(gelenkHoechst)
  const langsamMax = profil.programm.linear_max_mm_s * profil.programm.stufen.langsam / profil.programm.stufen.schnell
  const objektName = new Map(p.zelle.objekte.map((o) => [o.id, o.name]))

  const proben: Probe[] = []
  const roh: { art: Schwere; schritt: string; t: number; schluessel: string; was: string; tun: string }[] = []
  let zeit = 0
  let q = [...start]
  // verschobene Teile: id → Weltlage; gegriffen: id und Lage relativ zum Flansch
  const teile = new Map<string, Mat4>()
  let gegriffen: { id: string; rel: Mat4 } | null = null

  const melde = (art: Schwere, b: Bewegung, schluessel: string, was: string, tun: string, t = zeit) =>
    roh.push({ art, schritt: b.schritt, t, schluessel, was, tun })

  // Probleme aus der Kurzprüfung (fehlende Punkte, unerreichbare Ziele) sind Fehler am Schrittanfang
  const schrittStart = new Map<string, number>()

  function pruefe(b: Bewegung, qn: number[], qv: number[], dt: number, linear: boolean, erlaubt: string[] = []): 0 | 1 | 2 {
    let zustand: 0 | 1 | 2 = 0
    const fehler = (k: string, was: string, tun: string) => {
      melde('fehler', b, k, was, tun)
      zustand = 2
    }
    const warnung = (k: string, was: string, tun: string) => {
      melde('warnung', b, k, was, tun)
      if (zustand < 1) zustand = 1
    }
    // Gelenkgrenzen
    qn.forEach((w, i) => {
      const [lo, hi] = grenzen[i]
      if (w < lo - 1e-6 || w > hi + 1e-6)
        fehler(`grenze${i}`, `Gelenk ${i + 1} käme auf ${fmt(w)}° (erlaubt ${fmt(lo, 0)}…${fmt(hi, 0)}°).`, 'Punkt anders anfahren (andere Armhaltung) oder Zwischenpunkt einfügen.')
    })
    const sperre = sperrgrund(qn)
    if (sperre) fehler('sperre', sperre, 'Punkt höher oder weiter vom Arm weg legen, oder Zwischenpunkt einfügen.')
    // Gelenktempo und Sprünge
    if (dt > 0) {
      qn.forEach((w, i) => {
        const d = Math.abs(w - qv[i])
        if (linear && d > SPRUNG_GRAD)
          fehler(`sprung${i}`, `Gelenk ${i + 1} springt um ${fmt(d, 0)}°: die gerade Fahrt wechselt die Armhaltung.`, 'Als Gelenkfahrt fahren oder Zwischenpunkt einfügen.')
        else if (d / dt > hoechst[i] * 1.001)
          fehler(`tempo${i}`, `Gelenk ${i + 1} müsste ${fmt(d / dt, 0)} °/s drehen (höchstens ${fmt(hoechst[i], 0)} °/s).`, 'Langsamer fahren oder Abstand zur Singularität vergrössern.')
      })
    }
    // Singularitäten nur bei gerader Fahrt (bei Gelenkfahrt harmlos)
    if (linear) {
      const mitte = gliedlagenRad(zuRad(qn))[4]
      if (Math.abs(qn[4]) < S.j5_stopp_grad) warnung('sing5', `Hand fast gerade (J5 = ${fmt(qn[4])}°): J4 und J6 drehen sehr schnell.`, 'Punkt so wählen, dass J5 deutlich gebeugt ist.')
      if (Math.abs(qn[2]) < S.j3_stopp_grad) warnung('sing3', 'Arm fast gestreckt (J3 nahe 0°): Rand der Reichweite.', 'Punkt näher an den Arm legen.')
      if (Math.hypot(mitte[0][3], mitte[1][3]) < S.mitte_stopp_mm) warnung('singm', 'Handgelenk fast über der Drehachse J1.', 'Bahn weiter vom Fuss des Arms weg legen.')
    }
    // Kollision (grob)
    const glieder = gliedQuader(qn, werkzeugBoxen)
    // Lastprüfung (statisch, Sicherheit 1,5 für Beschleunigung)
    gelenkmomente(qn, zusatz()).forEach((m, g) => {
      if (m > lastMax[g]) lastMax[g] = m
      const v = VERFUEGBAR[g]
      if (m > v) fehler(`last${g}`, `Gelenk ${g + 1} braucht ${fmt(m)} Nm, der Antrieb schafft nur ${fmt(v)} Nm.`, 'Last verringern, Teil näher am Arm tragen oder anders anfahren.')
      else if (m * SICHERHEIT_SOLL > v) warnung(`lastw${g}`, `Gelenk ${g + 1}: ${fmt(m)} Nm von ${fmt(v)} Nm, weniger als 1,5-fache Reserve für Beschleunigung.`, 'Langsamer fahren oder Last näher am Arm tragen.')
    })
    const flansch = vorwaerts(qn)
    const teilQ = gegriffen && teilQuader(gegriffen.id, mal(flansch, gegriffen.rel))
    for (const h of hin) {
      const lage = teile.get(h.id) ?? h.m
      if (gegriffen?.id === h.id) continue
      const hq = quaderAus(lage, h.min, h.max, BERUEHRUNG_MM)
      for (let g = 0; g < 7; g++) {
        if (h.tisch && g <= 1) continue // Fuss und Säule stehen auf dem Tisch
        if (erlaubt.includes(h.id) && g >= 5) continue // Hand an Aufnahme/Ablage
        if (glieder[g].some((k) => ueberlappen(k, hq))) {
          fehler(`koll${g}${h.id}`, `${GLIEDNAME[g]} stösst an «${h.name}».`, 'Punkt höher legen, Objekt verschieben oder Zwischenpunkt einfügen.')
          break
        }
      }
      if (teilQ && !erlaubt.includes(h.id) && ueberlappen(teilQ, hq))
        fehler(`teil${h.id}`, `Das gegriffene Teil «${objektName.get(gegriffen!.id)}» stösst an «${h.name}».`, 'Anfahrhöhe erhöhen oder Bahn anders legen.')
    }
    for (const [a, c] of SELBST_PAARE) {
      if (glieder[a].some((x) => glieder[c].some((y) => ueberlappen(x, y))))
        fehler(`selbst${a}${c}`, `${GLIEDNAME[c]} stösst an ${GLIEDNAME[a] === 'Fuss' ? 'den Fuss' : `die ${GLIEDNAME[a]}`}.`, 'Andere Armhaltung wählen (Punkt neu setzen) oder Zwischenpunkt einfügen.')
    }
    if (teilQ) {
      for (let g = 0; g <= 3; g++)
        if (glieder[g].some((k) => ueberlappen(k, teilQ)))
          fehler(`teilarm${g}`, `Das gegriffene Teil stösst an ${GLIEDNAME[g] === 'Fuss' ? 'den Fuss' : `die ${GLIEDNAME[g]}`}.`, 'Andere Armhaltung wählen.')
    }
    // Schutzzonen
    for (const z of zonen) {
      const [lo, hi] = z.box
      const zq = quaderAus(EINHEIT, lo.map((v, i) => Math.min(v, hi[i])), lo.map((v, i) => Math.max(v, hi[i])))
      const drin = glieder.slice(2).some((l) => l.some((k) => ueberlappen(k, zq))) || (teilQ && ueberlappen(teilQ, zq))
      if (!drin) continue
      if (z.art === 'verboten') fehler(`zone${z.id}`, 'Der Arm fährt in eine verbotene Schutzzone.', 'Bahn um die Zone herum legen (Zwischenpunkt).')
      else if (dt > 0) {
        const v = Math.hypot(...[0, 1, 2].map((i) => flansch[i][3] - vorwaerts(qv)[i][3])) / dt
        if (v > langsamMax + 1e-6) warnung(`zone${z.id}`, `In der Langsam-Zone fährt der Arm ${fmt(v, 0)} mm/s (höchstens ${fmt(langsamMax, 0)} mm/s).`, 'Tempo «langsam» wählen.')
      }
    }
    return zustand
  }

  const objekte = new Map(hin.map((h) => [h.id, h]))
  function teilQuader(id: string, m: Mat4): Quader | null {
    const h = objekte.get(id)
    return h ? quaderAus(m, h.min, h.max, BERUEHRUNG_MM) : null
  }

  function probe(b: Bewegung, i: number, qn: number[], zustand: 0 | 1 | 2) {
    const m = vorwaerts(qn)
    const pv = proben[proben.length - 1]
    const pos: [number, number, number] = [m[0][3], m[1][3], m[2][3]]
    const dt = pv ? zeit - pv.t : 0
    const v = pv && dt > 0 ? Math.hypot(pos[0] - pv.p[0], pos[1] - pv.p[1], pos[2] - pv.p[2]) / dt : 0
    if (gegriffen) teile.set(gegriffen.id, mal(m, gegriffen.rel))
    proben.push({ t: zeit, q: qn, p: pos, v, b: i, zustand, teile: [...teile], werkzeug })
  }

  // Startstellung
  if (ablauf.bewegungen.length) probe(ablauf.bewegungen[0], 0, q, 0)

  // jeder Schritt (auch in Blöcken) → oberster Schritt, für die Abschnitte der Zeitleiste
  const oben = new Map<string, string>()
  const merke = (l: ProjektT['aufgaben'][number]['schritte'], wurzel?: string) => {
    for (const s of l) {
      oben.set(s.id, wurzel ?? s.id)
      if (s.typ === 'wiederholen') merke(s.schritte, wurzel ?? s.id)
    }
  }
  merke(p.aufgaben[0]?.schritte ?? [])
  const bereich = new Map<string, Abschnitt>()

  ablauf.bewegungen.forEach((b, i) => {
    if (!schrittStart.has(b.schritt)) schrittStart.set(b.schritt, zeit)
    const o = oben.get(b.schritt) ?? b.schritt
    if (!bereich.has(o)) bereich.set(o, { schritt: o, von: zeit, bis: zeit })
    if (!schrittStart.has(o)) schrittStart.set(o, zeit)
    if (b.art === 'warten') {
      zeit += b.dauer
      probe(b, i, q, 0)
      return
    }
    if (b.art === 'werkzeug') {
      if (b.aktion === 'koppeln') {
        if (werkzeug && !werkzeug.lage) melde('fehler', b, 'wz-doppelt', 'Es hängt schon ein Werkzeug am Flansch.', 'Zuerst das Werkzeug ablegen.')
        werkzeug = { profil: b.profil, lage: null }
        werkzeugBoxen = WERKZEUGPROFILE[b.profil]?.kollision ?? []
      } else {
        if (!werkzeug || werkzeug.lage) melde('fehler', b, 'wz-fehlt', 'Am Flansch hängt kein Werkzeug, das abgelegt werden könnte.', 'Zuerst ein Werkzeug aufnehmen.')
        werkzeug = { profil: b.profil, lage: vorwaerts(q) }
        werkzeugBoxen = []
      }
      zeit += b.dauer
      probe(b, i, q, 0)
      return
    }
    if (b.art === 'greifer') {
      const flansch = vorwaerts(q)
      if (b.objekt) {
        if (b.aktion === 'schliessen') {
          const lage = teile.get(b.objekt) ?? objekte.get(b.objekt)?.m ?? objektMatrix(p, b.objekt)
          if (lage) gegriffen = { id: b.objekt, rel: mal(invers(flansch), lage) }
        } else if (gegriffen?.id === b.objekt) {
          teile.set(b.objekt, mal(flansch, gegriffen.rel))
          gegriffen = null
        }
      }
      zeit += b.dauer
      probe(b, i, q, 0)
      return
    }
    // Pick&Place beginnt: Liegt das Teil (z. B. schon umgesetzt) dort, wo gegriffen wird, bleibt es dort.
    // Sonst kommt ein neues Teil an die Aufnahme (Wiederholen: nächstes Teil am selben Ort).
    if (b.neuesTeil && teile.has(b.neuesTeil)) {
      const jetzt = teile.get(b.neuesTeil)!
      const h = objekte.get(b.neuesTeil)
      const g = b.griff ? matrixAusLage(b.griff) : null
      let dort = false
      if (h && g) {
        const inv = invers(jetzt)
        const l = [0, 1, 2].map((r) => inv[r][0] * g[0][3] + inv[r][1] * g[1][3] + inv[r][2] * g[2][3] + inv[r][3])
        const rand = 70 // Flansch sitzt beim Greifen bis rund eine Werkzeuglänge vor dem Teil
        dort = l.every((v, k) => v >= h.min[k] - rand && v <= h.max[k] + rand)
      }
      if (!dort) teile.delete(b.neuesTeil)
    }
    const n = Math.max(1, Math.ceil(b.dauer / TAKT_S))
    const dt = b.dauer / n
    const linear = b.art === 'linear'
    const qa = [...q]
    // Gelenkfahrt: immer innerhalb der Grenzen, auch wenn der Weg über ±180° kürzer wäre (dort ist der Anschlag)
    const qz = linear ? naheAn(b.q, qa) : [...b.q]
    const ma = vorwaerts(qa)
    const mz = vorwaerts(b.q)
    const qa4 = quat(ma)
    const qz4 = quat(mz)
    const zweig = zweigZahl(zweigVon(b.q))
    let ok = true
    for (let k = 1; k <= n; k++) {
      zeit += dt
      const s = trapez(k * dt, b.dauer, profil.programm.rampe_s)
      let qn: number[]
      if (!linear) qn = qa.map((w, j) => w + s * (qz[j] - w))
      else {
        const pos = [0, 1, 2].map((r) => ma[r][3] + s * (mz[r][3] - ma[r][3]))
        try {
          qn = naheAn(rueckwaerts(matrixAus(slerp(qa4, qz4, s), pos), zweig), q)
        } catch {
          if (ok) melde('fehler', b, 'reichweite', `${b.text}: Die gerade Bahn verlässt die Reichweite.`, 'Als Gelenkfahrt fahren oder Zwischenpunkt einfügen.')
          ok = false
          qn = qa.map((w, j) => w + s * (qz[j] - w)) // zur Anzeige weiter wie Gelenkfahrt
        }
      }
      const z = pruefe(b, qn, q, dt, linear && ok, b.erlaubt)
      q = qn
      probe(b, i, q, ok ? z : 2)
    }
    q = qz
  })
  // Ende je Abschnitt aus den Proben
  for (const pr of proben) {
    const b = ablauf.bewegungen[pr.b]
    const a = b && bereich.get(oben.get(b.schritt) ?? b.schritt)
    if (a && pr.t > a.bis) a.bis = pr.t
  }

  // Kurzprüfung: Probleme, die gar keine Bewegung ergeben haben
  for (const [id, liste] of ablauf.probleme) {
    const t = schrittStart.get(id) ?? 0
    for (const was of liste) roh.push({ art: ablauf.warnungen.has(was) ? 'warnung' : 'fehler', schritt: id, t, schluessel: `kurz${was}`, was, tun: 'Im Schritt «Programmieren» beheben.' })
  }

  // Gleiche Meldungen desselben Schritts zu einem Zeitbereich zusammenfassen
  const meldungen: SimMeldung[] = []
  const offen = new Map<string, SimMeldung>()
  for (const r of roh.sort((a, b) => a.t - b.t)) {
    const k = `${r.schritt}|${r.schluessel}`
    const m = offen.get(k)
    if (m && r.t - m.bis <= TAKT_S * 3) {
      m.bis = r.t
      continue
    }
    const neu: SimMeldung = { art: r.art, schritt: r.schritt, von: r.t, bis: r.t, was: r.was, tun: r.tun }
    offen.set(k, neu)
    meldungen.push(neu)
  }
  meldungen.sort((a, b) => (a.art === b.art ? a.von - b.von : a.art === 'fehler' ? -1 : 1))

  // Abschnitte der obersten Schritte (Schritte ohne Bewegung: Länge 0 an ihrer Stelle)
  const abschnitte: Abschnitt[] = []
  let t0 = 0
  for (const s of p.aufgaben[0]?.schritte ?? []) {
    const a = bereich.get(s.id) ?? { schritt: s.id, von: t0, bis: t0 }
    abschnitte.push(a)
    t0 = a.bis
  }

  return {
    proben,
    meldungen,
    abschnitte,
    dauer: zeit,
    fehler: meldungen.filter((m) => m.art === 'fehler').length,
    warnungen: meldungen.filter((m) => m.art === 'warnung').length,
    pruefwert: pruefwert(p, start),
    start: [...start],
    last: lastMax.map((m, g) => ({ gelenk: g + 1, max_nm: Math.round(m * 100) / 100, verfuegbar_nm: Math.round(VERFUEGBAR[g] * 100) / 100, sicherheit: m > 0 ? Math.round((VERFUEGBAR[g] / m) * 10) / 10 : 99 })),
  }
}

/** Probe zum Zeitpunkt t (binäre Suche). */
export function probeBei(sim: Simulation, t: number): Probe | null {
  const l = sim.proben
  if (!l.length) return null
  let a = 0
  let b = l.length - 1
  while (a < b) {
    const m = (a + b + 1) >> 1
    if (l[m].t <= t + 1e-9) a = m
    else b = m - 1
  }
  return l[a]
}
