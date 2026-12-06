/**
 * Ablauf eines Programms (Planung 6.4, 10.3): Schritte → einzelne Bewegungen mit geschätzter Dauer
 * und Kurzprüfung (Ziel erreichbar, Gelenkgrenzen, Verweise). Grundlage für Bahnlinien, Zeitleiste
 * und später die Simulation (M6). Die Dauer ist eine Schätzung: trapezförmiges Tempo mit fester Rampe.
 */
import { vorwaerts } from '../kinematics/kinematik'
import { gelenkHoechst, profil } from '../robot/profil'
import { matrixAusLage, stellungFuer, weltLage } from '../project/punkte'
import { WERKZEUGPROFILE } from '../robot/werkzeuge'
import type { LageT, ProjektT, PunktT, SchrittT, Tempo, ZweigT } from '../project/schema'

/** Angaben für die Simulation (M6): welches Objekt berührt werden darf, welches Teil gegriffen wird. */
export interface Kontakt {
  /** Objekte, die Hand und gegriffenes Teil in diesem Abschnitt berühren dürfen (Planung 10.4, erlaubte Berührungen) */
  erlaubt?: string[]
  /** Pick&Place beginnt: dieses Teil wird gegriffen; liegt es nicht (mehr) an der Aufnahme, kommt ein neues dorthin */
  neuesTeil?: string
  /** Flanschlage beim Greifen (Welt), um zu prüfen, ob das Teil schon dort liegt */
  griff?: LageT
}

export type Bewegung =
  | ({ schritt: string; art: 'ptp' | 'linear'; text: string; ziel: LageT; q: number[]; von: number[]; dauer: number; tempo: Tempo } & Kontakt)
  | ({ schritt: string; art: 'greifer'; text: string; aktion: 'oeffnen' | 'schliessen'; dauer: number; objekt?: string } & Kontakt)
  | { schritt: string; art: 'warten'; text: string; dauer: number }
  | ({ schritt: string; art: 'werkzeug'; text: string; aktion: 'koppeln' | 'loesen'; profil: string; dauer: number } & Kontakt)

export interface Ablauf {
  bewegungen: Bewegung[]
  /** Probleme je Schritt-ID (Kurzprüfung), ohne Wiederholungen */
  probleme: Map<string, string[]>
  /** Texte in «probleme», die nur Warnungen sind (Programm läuft trotzdem); alle anderen sind Fehler */
  warnungen: Set<string>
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

/**
 * Anfahrpunkt wie bei Industrierobotern: um d mm entgegen der Werkzeugachse z zurück (Approach-Vektor).
 * Greift die Hand von oben (z zeigt nach unten), ist das genau «d mm darüber»; greift sie waagrecht
 * (z. B. in ein Regalfach), fährt sie waagrecht hinein und zieht das Teil gerade heraus.
 */
function zurueck(l: LageT, d: number): LageT {
  const m = matrixAusLage(l)
  return { xyz: [l.xyz[0] - d * m[0][2], l.xyz[1] - d * m[1][2], l.xyz[2] - d * m[2][2]], rpy: l.rpy }
}

const runde = (v: number) => Math.round(v * 10) / 10

/** Dauer einer Gelenkfahrt (für die Simulation gleich wie in der Schätzung). */
export { ptpDauer, linearDauer }

/** Liste erlaubter Berührungen ohne Lücken */
function beruehrt(...ids: (string | undefined | null)[]): string[] | undefined {
  const l = ids.filter((x): x is string => !!x)
  return l.length ? l : undefined
}

export function berechneAblauf(p: ProjektT, start: number[], aufgabe = p.aufgaben[0]): Ablauf {
  const bewegungen: Bewegung[] = []
  const probleme = new Map<string, string[]>()
  const dauer = new Map<string, number>()
  const warnungen = new Set<string>()
  const punkte = new Map(p.punkte.map((x) => [x.id, x]))
  let q = [...start]

  const melde = (id: string, text: string) => {
    const l = probleme.get(id) ?? []
    if (!l.includes(text)) l.push(text)
    probleme.set(id, l)
  }

  /** Fahrt zu einer Weltlage im gegebenen Zweig; false = nicht möglich (Problem gemeldet). */
  function fahre(id: string, art: 'ptp' | 'linear', text: string, ziel: LageT | null, zweig: ZweigT, tempo: Tempo, kontakt: Kontakt = {}): number {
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
    bewegungen.push({ schritt: id, art, text, ziel, q: r.q, von: q, dauer: d, tempo, ...kontakt })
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
          const h = s.anfahrhoehe_mm
          const t = s.tempo ?? TEMPO
          // Gegriffen wird das Objekt, auf dem die Aufnahme liegt (ausser dem Tisch); abgelegt auf das der Ablage
          const teil = a.bezug && p.zelle.objekte.find((o) => o.id === a.bezug && o.typ !== 'tisch')?.id
          const unten = b.bezug
          if (!teil) {
            const w = 'Die Aufnahme liegt auf keinem Objekt: der Greifer greift ins Leere. Punkt mit «Punkt auf Objekt setzen» oben auf das Teil legen.'
            warnungen.add(w)
            melde(s.id, w)
          }
          // Liegt die Ablage auf einem Objekt (Fläche), kommt das Teil darauf: der Flansch hält das Teil an
          // seiner Oberseite, also legt er um die Höhe des Teils (Aufnahmepunkt über dessen Grundfläche) höher ab.
          // Ein freier Punkt (ohne Bezug) ist dagegen genau die Lage des Flansches beim Loslassen.
          const teilHoehe = teil && b.bezug ? Math.max(0, a.lage.xyz[2]) : 0
          const wbRoh = weltLage(p, b)
          const wb = wbRoh && hoeher(wbRoh, teilHoehe)
          d += fahre(s.id, 'ptp', 'Vor Aufnahme anfahren', wa && zurueck(wa, h), a.zweig, t, { neuesTeil: teil || undefined, griff: wa ?? undefined })
          d += fahre(s.id, 'linear', 'Einfahren', wa, a.zweig, 'langsam', { erlaubt: beruehrt(a.bezug) })
          bewegungen.push({ schritt: s.id, art: 'greifer', text: 'Greifen', aktion: 'schliessen', dauer: profil.programm.greifer_s, objekt: teil || undefined, erlaubt: beruehrt(a.bezug) })
          d += profil.programm.greifer_s
          // Hub (Gabelgreifer): nach dem Greifen anheben, an der Ablage erst über der Fläche einfahren, dann absenken
          const hub = s.hub_mm ?? 0
          const waOben = wa && hoeher(wa, hub)
          const wbOben = wb && hoeher(wb, hub)
          if (hub > 0) d += fahre(s.id, 'linear', 'Anheben', waOben, a.zweig, 'langsam', { erlaubt: beruehrt(a.bezug) })
          d += fahre(s.id, 'linear', 'Herausziehen', waOben && zurueck(waOben, h), a.zweig, 'langsam', { erlaubt: beruehrt(a.bezug) })
          d += fahre(s.id, 'ptp', 'Vor Ablage anfahren', wbOben && zurueck(wbOben, h), b.zweig, t)
          d += fahre(s.id, 'linear', 'Einfahren', wbOben, b.zweig, 'langsam', { erlaubt: beruehrt(unten) })
          if (hub > 0) d += fahre(s.id, 'linear', 'Absenken', wb, b.zweig, 'langsam', { erlaubt: beruehrt(unten) })
          bewegungen.push({ schritt: s.id, art: 'greifer', text: 'Loslassen', aktion: 'oeffnen', dauer: profil.programm.greifer_s, objekt: teil || undefined, erlaubt: beruehrt(unten) })
          d += profil.programm.greifer_s
          d += fahre(s.id, 'linear', 'Wegfahren', wb && zurueck(wb, h), b.zweig, 'langsam', { erlaubt: beruehrt(unten, teil || undefined) })
          break
        }
        case 'greifer':
          d = profil.programm.greifer_s
          bewegungen.push({ schritt: s.id, art: 'greifer', text: s.aktion === 'schliessen' ? 'Greifer schliessen' : 'Greifer öffnen', aktion: s.aktion, dauer: d })
          break
        case 'werkzeug': {
          // Wie im Industrieroboter: über dem Platz anfahren, gerade andocken, Riegel, gerade heraus
          const pl = punkt(s.id, s.platz, 'Werkzeugplatz')
          if (!pl) break
          if (!WERKZEUGPROFILE[s.profil]) {
            melde(s.id, `Das Werkzeug «${s.profil}» ist unbekannt.`)
            break
          }
          const w = weltLage(p, pl)
          const anf = s.anfahrt_mm ?? 90
          const staender = beruehrt(pl.bezug)
          const auf = s.aktion === 'aufnehmen'
          d += fahre(s.id, 'ptp', auf ? 'Über Werkzeugplatz' : 'Über Werkzeugplatz (mit Werkzeug)', w && zurueck(w, anf), pl.zweig, TEMPO)
          d += fahre(s.id, 'linear', auf ? 'Andocken' : 'Werkzeug einsetzen', w, pl.zweig, 'langsam', { erlaubt: staender })
          const dw = profil.programm.greifer_s * 2
          bewegungen.push({ schritt: s.id, art: 'werkzeug', text: auf ? 'Verriegeln' : 'Entriegeln', aktion: auf ? 'koppeln' : 'loesen', profil: s.profil, dauer: dw, erlaubt: staender })
          d += dw
          d += fahre(s.id, 'linear', auf ? 'Werkzeug herausheben' : 'Wegfahren', w && zurueck(w, anf), pl.zweig, 'langsam', { erlaubt: staender })
          break
        }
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
  return { bewegungen, probleme, warnungen, dauer, gesamt: runde(gesamt) }
}

/** Weltposition (mm) einer Stellung, für Bahnlinien. */
export function flanschPunkt(q: number[]): [number, number, number] {
  const m = vorwaerts(q)
  return [m[0][3], m[1][3], m[2][3]]
}

