/**
 * Ablauf eines Programms (Planung 6.4, 10.3): Schritte → einzelne Bewegungen mit geschätzter Dauer
 * und Kurzprüfung (Ziel erreichbar, Gelenkgrenzen, Verweise). Grundlage für Bahnlinien, Zeitleiste
 * und später die Simulation (M6). Die Dauer ist eine Schätzung: trapezförmiges Tempo mit fester Rampe.
 */
import { vorwaerts } from '../kinematics/kinematik'
import { gelenkHoechst, profil } from '../robot/profil'
import { stellungFuer, weltLage } from '../project/punkte'
import type { LageT, ProjektT, PunktT, SchrittT, Tempo, ZweigT } from '../project/schema'

export type Bewegung =
  | { schritt: string; art: 'ptp' | 'linear'; text: string; ziel: LageT; q: number[]; von: number[]; dauer: number }
  | { schritt: string; art: 'greifer'; text: string; aktion: 'oeffnen' | 'schliessen'; dauer: number }
  | { schritt: string; art: 'warten'; text: string; dauer: number }

export interface Ablauf {
  bewegungen: Bewegung[]
  /** Probleme je Schritt-ID (Kurzprüfung), ohne Wiederholungen */
  probleme: Map<string, string[]>
  /** Dauer je Schritt-ID in s (Wiederholen: ganzer Block mit allen Durchgängen) */
  dauer: Map<string, number>
  gesamt: number
}

const TEMPO: Tempo = 'normal'

function ptpDauer(von: number[], nach: number[], tempo: Tempo): number {
  const f = profil.programm.stufen[tempo]
  const t = Math.max(...nach.map((w, i) => Math.abs(w - von[i]) / (gelenkHoechst(profil.gelenke[i]) * f)))
  return t > 0 ? t + profil.programm.rampe_s : 0
}

function linearDauer(von: number[], nach: number[], tempo: Tempo): number {
  const a = vorwaerts(von)
  const b = vorwaerts(nach)
  const weg = Math.hypot(b[0][3] - a[0][3], b[1][3] - a[1][3], b[2][3] - a[2][3])
  // Auch Drehen braucht Zeit: Gelenkweg wie bei PTP als untere Grenze
  const t = Math.max(weg / (profil.programm.linear_max_mm_s * profil.programm.stufen[tempo] / profil.programm.stufen.schnell), ptpDauer(von, nach, tempo) - profil.programm.rampe_s)
  return t > 0 ? t + profil.programm.rampe_s : 0
}

/** Lage um dz (mm) in Welt-z verschoben (Anfahrhöhe über einem Punkt). */
function hoeher(l: LageT, dz: number): LageT {
  return { xyz: [l.xyz[0], l.xyz[1], l.xyz[2] + dz], rpy: l.rpy }
}

const runde = (v: number) => Math.round(v * 10) / 10

export function berechneAblauf(p: ProjektT, start: number[], aufgabe = p.aufgaben[0]): Ablauf {
  const bewegungen: Bewegung[] = []
  const probleme = new Map<string, string[]>()
  const dauer = new Map<string, number>()
  const punkte = new Map(p.punkte.map((x) => [x.id, x]))
  let q = [...start]

  const melde = (id: string, text: string) => {
    const l = probleme.get(id) ?? []
    if (!l.includes(text)) l.push(text)
    probleme.set(id, l)
  }

  /** Fahrt zu einer Weltlage im gegebenen Zweig; false = nicht möglich (Problem gemeldet). */
  function fahre(id: string, art: 'ptp' | 'linear', text: string, ziel: LageT | null, zweig: ZweigT, tempo: Tempo): number {
    if (!ziel) {
      melde(id, 'Das Bezugsobjekt des Punkts fehlt.')
      return 0
    }
    const r = stellungFuer(ziel, zweig)
    if ('grund' in r) {
      melde(id, `${text}: ${r.grund}`)
      return 0
    }
    const d = art === 'ptp' ? ptpDauer(q, r.q, tempo) : linearDauer(q, r.q, tempo)
    bewegungen.push({ schritt: id, art, text, ziel, q: r.q, von: q, dauer: d })
    q = r.q
    return d
  }

  function punkt(id: string, pid: string, rolle: string): PunktT | null {
    const x = punkte.get(pid)
    if (!x) melde(id, `${rolle}: Der Punkt fehlt (gelöscht?).`)
    return x ?? null
  }

  function lauf(liste: SchrittT[], zaehlen: boolean): number {
    let summe = 0
    for (const s of liste) {
      let d = 0
      switch (s.typ) {
        case 'fahren': {
          const z = punkt(s.id, s.ziel, 'Ziel')
          if (z) d = fahre(s.id, s.art, `Zu «${z.name}»`, weltLage(p, z), z.zweig, s.tempo ?? TEMPO)
          break
        }
        case 'pickplace': {
          const a = punkt(s.id, s.aufnahme, 'Aufnahme')
          const b = punkt(s.id, s.ablage, 'Ablage')
          if (!a || !b) break
          const wa = weltLage(p, a)
          const wb = weltLage(p, b)
          const h = s.anfahrhoehe_mm
          const t = s.tempo ?? TEMPO
          d += fahre(s.id, 'ptp', 'Über Aufnahme anfahren', wa && hoeher(wa, h), a.zweig, t)
          d += fahre(s.id, 'linear', 'Absenken', wa, a.zweig, 'langsam')
          bewegungen.push({ schritt: s.id, art: 'greifer', text: 'Greifen', aktion: 'schliessen', dauer: profil.programm.greifer_s })
          d += profil.programm.greifer_s
          d += fahre(s.id, 'linear', 'Heben', wa && hoeher(wa, h), a.zweig, 'langsam')
          d += fahre(s.id, 'ptp', 'Über Ablage anfahren', wb && hoeher(wb, h), b.zweig, t)
          d += fahre(s.id, 'linear', 'Absenken', wb, b.zweig, 'langsam')
          bewegungen.push({ schritt: s.id, art: 'greifer', text: 'Loslassen', aktion: 'oeffnen', dauer: profil.programm.greifer_s })
          d += profil.programm.greifer_s
          d += fahre(s.id, 'linear', 'Heben', wb && hoeher(wb, h), b.zweig, 'langsam')
          break
        }
        case 'greifer':
          d = profil.programm.greifer_s
          bewegungen.push({ schritt: s.id, art: 'greifer', text: s.aktion === 'schliessen' ? 'Greifer schliessen' : 'Greifer öffnen', aktion: s.aktion, dauer: d })
          break
        case 'warten':
          d = s.s
          bewegungen.push({ schritt: s.id, art: 'warten', text: `${s.s} s warten`, dauer: d })
          break
        case 'wiederholen':
          if (!s.schritte.length) melde(s.id, 'Der Block ist leer.')
          for (let i = 0; i < s.anzahl; i++) d += lauf(s.schritte, zaehlen && i === 0)
          break
      }
      if (zaehlen) dauer.set(s.id, runde(d))
      summe += d
    }
    return summe
  }

  const gesamt = aufgabe ? lauf(aufgabe.schritte, true) : 0
  return { bewegungen, probleme, dauer, gesamt: runde(gesamt) }
}

/** Weltposition (mm) einer Stellung, für Bahnlinien. */
export function flanschPunkt(q: number[]): [number, number, number] {
  const m = vorwaerts(q)
  return [m[0][3], m[1][3], m[2][3]]
}

