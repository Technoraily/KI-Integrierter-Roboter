/**
 * KI-Schnittstelle (Planung 12.5): führt einen Werkzeugaufruf aus der festen Liste (server.json) aus.
 * Reine Logik ohne Oberfläche: liest und ändert das Projekt nur über den Kontext (eine Stelle für
 * Mensch und KI, Rückgängig-Eintrag «KI: …»). Kein Weg zum echten Arm (12.5.1 Punkt 1).
 */
import server from './server.json'
import { loesungenRad, vorwaerts, zuGrad } from '../kinematics/kinematik'
import { appGrenze, inAppGrenze, profil } from '../robot/profil'
import { sperrgrund } from '../robot/sperren'
import { alleSchritte, lageAufFlaeche, lageAusMatrix, lageIm, matrixAusLage, neueId, neuerPunktName, stellungVonPunkt, weltLage, zweigFuer, zweigName } from '../project/punkte'
import type { LageT, ObjektT, ProjektT, SchrittT, Tempo } from '../project/schema'
import { berechneAblauf } from '../programm/ablauf'
import { simuliere } from '../sim/simulation'
import { WERKZEUGPROFILE, werkzeugVon } from '../robot/werkzeuge'

export const WERKZEUGE = server.werkzeuge.map((w) => w.name)
const AENDERND = new Set(['aenderungen', 'arm_stellen', 'rueckgaengig'])
export const istAendernd = (werkzeug: string) => AENDERND.has(werkzeug)
export const KI_PRAEFIX = 'KI: '

export interface KiKontext {
  projekt: ProjektT
  /** «projekt_id:revision», nach einer Änderung schon der neue */
  stand(): string
  nurLesen: boolean
  armVerbunden: boolean
  /** Stellung des simulierten Arms (Grad) */
  q: number[]
  aendern(titel: string, fn: (p: ProjektT) => void): void
  armSetzen(q: number[]): void
  /** Name des obersten Rückgängig-Eintrags */
  oben(): string | null
  rueckgaengig(): void
  /** Modellgrössen für die Kollision (wie in der App) */
  masse?: (datei: string) => [number, number, number] | undefined
}

export interface KiAntwort {
  ok: boolean
  text: string
}

class KiFehler extends Error {}
const fehler = (text: string): never => {
  throw new KiFehler(text)
}

type Eingabe = Record<string, unknown>
const r1 = (v: number) => Math.round(v * 10) / 10 + 0
/** Namen aus dem Projekt: Steuerzeichen weg, höchstens 64 Zeichen (12.5.1 Punkt 6) */
export const sauber = (s: string | undefined) => (s ?? '').replace(/[\u0000-\u001f\u007f-\u009f]/g, ' ').slice(0, 64)

function lageFelder(l: LageT) {
  return {
    x_mm: r1(l.xyz[0]), y_mm: r1(l.xyz[1]), z_mm: r1(l.xyz[2]),
    rx_grad: r1(l.rpy[0]), ry_grad: r1(l.rpy[1]), rz_grad: r1(l.rpy[2]),
  }
}

const zahl = (e: Eingabe, k: string): number | undefined => {
  const v = e[k]
  if (v === undefined || v === null) return undefined
  if (typeof v !== 'number' || !Number.isFinite(v)) fehler(`«${k}» muss eine Zahl sein.`)
  return v as number
}
const text = (e: Eingabe, k: string): string | undefined => {
  const v = e[k]
  if (v === undefined || v === null) return undefined
  if (typeof v !== 'string') fehler(`«${k}» muss Text sein.`)
  return v as string
}

/** Lage aus den Feldern; fehlende Felder aus «alt» (oder 0). */
function lageAus(e: Eingabe, alt?: LageT): LageT | null {
  const keys = ['x_mm', 'y_mm', 'z_mm', 'rx_grad', 'ry_grad', 'rz_grad']
  if (!keys.some((k) => e[k] !== undefined)) return null
  const a = alt ?? { xyz: [0, 0, 0], rpy: [0, 0, 0] }
  const w = keys.map((k, i) => zahl(e, k) ?? (i < 3 ? a.xyz[i] : a.rpy[i - 3]))
  return { xyz: [w[0], w[1], w[2]], rpy: [w[3], w[4], w[5]] }
}

// ---------- Verweise ----------

function findeObjekt(p: ProjektT, ref: string | undefined, wozu = 'Objekt'): ObjektT {
  if (!ref) fehler(`${wozu}: id oder name fehlt.`)
  const o = p.zelle.objekte.find((x) => x.id === ref)
  if (o) return o
  const k = p.zelle.objekte.filter((x) => (x.name ?? x.id) === ref)
  if (k.length === 1) return k[0]
  if (k.length > 1) fehler(`${wozu} «${sauber(ref)}» ist mehrdeutig: ${k.map((x) => x.id).join(', ')}.`)
  return fehler(`${wozu} «${sauber(ref)}» gibt es nicht. Vorhanden: ${p.zelle.objekte.map((x) => sauber(x.name ?? x.id)).join(', ') || 'keine'}.`)
}
function findePunkt(p: ProjektT, ref: string | undefined, wozu = 'Punkt') {
  if (!ref) fehler(`${wozu}: id oder name fehlt.`)
  const o = p.punkte.find((x) => x.id === ref)
  if (o) return o
  const k = p.punkte.filter((x) => x.name === ref)
  if (k.length === 1) return k[0]
  if (k.length > 1) fehler(`${wozu} «${sauber(ref)}» ist mehrdeutig: ${k.map((x) => x.id).join(', ')}.`)
  return fehler(`${wozu} «${sauber(ref)}» gibt es nicht. Vorhandene Punkte: ${p.punkte.map((x) => sauber(x.name)).join(', ') || 'keine'}.`)
}
function findeSchritt(liste: SchrittT[], id: string | undefined): { liste: SchrittT[]; i: number } {
  if (!id) fehler('Schritt: id fehlt.')
  const suche = (l: SchrittT[]): { liste: SchrittT[]; i: number } | null => {
    for (let i = 0; i < l.length; i++) {
      if (l[i].id === id) return { liste: l, i }
      const s = l[i]
      if (s.typ === 'wiederholen') {
        const r = suche(s.schritte)
        if (r) return r
      }
    }
    return null
  }
  return suche(liste) ?? fehler(`Schritt «${sauber(id)}» gibt es nicht. Schritte lesen mit projekt_lesen.`)
}

// ---------- Texte ----------

function schrittBeschreibung(p: ProjektT, s: SchrittT): Record<string, unknown> {
  const pn = (id: string) => sauber(p.punkte.find((x) => x.id === id)?.name ?? `? (${id})`)
  switch (s.typ) {
    case 'fahren': return { id: s.id, schritttyp: 'fahren', ziel_punkt: pn(s.ziel), fahrart: s.art, tempo: s.tempo ?? 'normal' }
    case 'pickplace': return { id: s.id, schritttyp: 'pickplace', aufnahme: pn(s.aufnahme), ablage: pn(s.ablage), anfahrhoehe_mm: s.anfahrhoehe_mm, hub_mm: s.hub_mm ?? 0, tempo: s.tempo ?? 'normal' }
    case 'greifer': return { id: s.id, schritttyp: 'greifer', greifer: s.aktion }
    case 'warten': return { id: s.id, schritttyp: 'warten', wartezeit_s: s.s }
    case 'werkzeug': return { id: s.id, schritttyp: 'werkzeug', werkzeug_aktion: s.aktion, platz: pn(s.platz), werkzeug: s.profil, anfahrt_mm: s.anfahrt_mm ?? 90 }
    case 'wiederholen': return { id: s.id, schritttyp: 'wiederholen', anzahl: s.anzahl, schritte: s.schritte.map((x) => schrittBeschreibung(p, x)) }
  }
}

function objektBeschreibung(o: ObjektT) {
  return {
    id: o.id, name: sauber(o.name ?? o.id), typ: o.typ, ...lageFelder(o.lage),
    ...(o.groesse ? { groesse_x_mm: o.groesse[0], groesse_y_mm: o.groesse[1], groesse_z_mm: o.groesse[2] } : {}),
    ...(o.datei ? { datei: sauber(o.datei) } : {}),
    kollision: o.kollision ?? o.typ !== 'tisch', ...(o.farbe ? { farbe: o.farbe } : {}),
  }
}

// ---------- Bündel ----------

const HEIKEL = 'Das ändert nur der Mensch (heikle Änderung: sie könnte die Simulation entschärfen, ohne dass es zur Wirklichkeit passt). Vorschläge zum Bestätigen kommen mit M6c. Bitte den Menschen fragen.'
const FARBEN = /^#[0-9a-f]{6}$/i

function operation(p: ProjektT, e: Eingabe, q: number[]): string {
  const art = text(e, 'art')
  const ziel = text(e, 'ziel')
  const ref = text(e, 'id') ?? text(e, 'name')
  const neuerName = text(e, 'neuer_name')

  if (ziel === 'objekt') {
    if (art === 'hinzufuegen') {
      const typ = text(e, 'typ') ?? 'box'
      if (typ !== 'box' && typ !== 'zylinder' && typ !== 'palette') fehler('typ: box, zylinder oder palette (Tisch und Modelle legt der Mensch an).')
      const id = neueId('o', p)
      const g: [number, number, number] = [zahl(e, 'groesse_x_mm') ?? 50, zahl(e, 'groesse_y_mm') ?? 50, zahl(e, 'groesse_z_mm') ?? 50]
      if (g.some((v) => v <= 0)) fehler('Grössen müssen grösser als 0 sein.')
      const farbe = text(e, 'farbe')
      if (farbe && !FARBEN.test(farbe)) fehler('farbe wie #c8312a.')
      const name = text(e, 'name') ?? `${typ === 'box' ? 'Box' : 'Zylinder'} ${p.zelle.objekte.length}`
      if (p.zelle.objekte.some((x) => x.name === name)) fehler(`Ein Objekt «${sauber(name)}» gibt es schon.`)
      p.zelle.objekte.push({
        id, name, typ: typ as 'box' | 'zylinder' | 'palette', lage: lageAus(e) ?? { xyz: [200, 0, 0], rpy: [0, 0, 0] }, groesse: g,
        ...(farbe ? { farbe } : {}), ...(e.kollision === false ? { kollision: false } : {}),
      })
      return `${id}, ${sauber(name)}`
    }
    const o = findeObjekt(p, ref)
    const scharf = o.typ === 'tisch' || (o.kollision ?? true)
    if (art === 'entfernen') {
      if (scharf) fehler(HEIKEL)
      p.zelle.objekte = p.zelle.objekte.filter((x) => x !== o)
      return `${o.id} entfernt`
    }
    if (art === 'aendern') {
      const lage = lageAus(e, o.lage)
      const g = ['groesse_x_mm', 'groesse_y_mm', 'groesse_z_mm'].some((k) => e[k] !== undefined)
      if (scharf && (lage || g || e.typ !== undefined || e.kollision !== undefined)) fehler(HEIKEL)
      if (lage) o.lage = lage
      if (g) o.groesse = [zahl(e, 'groesse_x_mm') ?? o.groesse?.[0] ?? 50, zahl(e, 'groesse_y_mm') ?? o.groesse?.[1] ?? 50, zahl(e, 'groesse_z_mm') ?? o.groesse?.[2] ?? 50]
      if (e.kollision !== undefined) o.kollision = e.kollision === true
      const farbe = text(e, 'farbe')
      if (farbe) {
        if (!FARBEN.test(farbe)) fehler('farbe wie #c8312a.')
        o.farbe = farbe
      }
      if (neuerName) o.name = neuerName
      return `${o.id} geändert`
    }
    return fehler('objekt: art hinzufuegen, aendern oder entfernen.')
  }

  if (ziel === 'zone') {
    if (art !== 'hinzufuegen') fehler(HEIKEL)
    const zonenart = text(e, 'zonenart') ?? 'verboten'
    if (zonenart !== 'verboten' && zonenart !== 'langsam') fehler('zonenart: verboten oder langsam.')
    const w = ['min_x_mm', 'min_y_mm', 'min_z_mm', 'max_x_mm', 'max_y_mm', 'max_z_mm'].map((k) => zahl(e, k) ?? fehler(`${k} fehlt.`))
    if (w[0] >= w[3] || w[1] >= w[4] || w[2] >= w[5]) fehler('min muss kleiner als max sein.')
    const id = neueId('z', p)
    p.zelle.zonen.push({ id, art: zonenart as 'verboten' | 'langsam', box: [[w[0], w[1], w[2]], [w[3], w[4], w[5]]] })
    return id
  }

  if (ziel === 'punkt') {
    const bezugText = text(e, 'bezug')
    const bezugVon = (alt?: string) =>
      bezugText === undefined ? alt : bezugText === 'welt' ? undefined : (() => {
        const o = findeObjekt(p, bezugText, 'Bezug')
        if (o.typ === 'tisch') return undefined // der Tisch bewegt sich nicht: Welt
        return o.id
      })()
    const lageNeu = (bezug: string | undefined, alt?: LageT): LageT | null => {
      if (e.auf_objekt_oben === true) {
        const o = findeObjekt(p, bezugText, 'Bezug (für auf_objekt_oben)')
        const om = matrixAusLage(o.lage)
        const h = o.groesse?.[2] ?? 0
        const welt = [0, 1, 2].map((i) => om[i][0] * 0 + om[i][1] * 0 + om[i][2] * h + om[i][3])
        const l = lageAufFlaeche(welt, [om[0][2], om[1][2], om[2][2]])
        return lageIm(p, bezug, l)
      }
      return lageAus(e, alt)
    }
    const zweigFuerPunkt = (bezug: string | undefined, lage: LageT, name: string) => {
      const welt = bezug ? mal4(p, bezug, lage) : lage
      const z = zweigFuer(welt, q)
      if (!z) fehler(`Punkt «${sauber(name)}» ist nicht erreichbar (Weltlage ${JSON.stringify(lageFelder(welt))}). Mit «erreichbar» prüfen.`)
      return z!.zweig
    }
    if (art === 'hinzufuegen') {
      const bezug = bezugVon()
      const lage = lageNeu(bezug) ?? fehler('Lage fehlt (x_mm … rz_grad) oder auf_objekt_oben = true.')
      const name = text(e, 'name') ?? neuerPunktName(p)
      if (p.punkte.some((x) => x.name === name)) fehler(`Einen Punkt «${sauber(name)}» gibt es schon.`)
      const id = neueId('p', p)
      p.punkte.push({ id, name, lage, zweig: zweigFuerPunkt(bezug, lage, name), ...(bezug ? { bezug } : {}) })
      return `${id}, ${sauber(name)}`
    }
    const pk = findePunkt(p, ref)
    if (art === 'entfernen') {
      p.punkte = p.punkte.filter((x) => x !== pk)
      return `${pk.id} entfernt (Schritte, die ihn nutzen, zeigen jetzt ein Problem)`
    }
    if (art === 'aendern') {
      const bezug = bezugVon(pk.bezug)
      let lage = lageNeu(bezug, pk.lage)
      if (!lage && bezug !== pk.bezug) {
        // nur Bezug wechseln: Weltlage bleibt
        const w = weltLage(p, pk) ?? pk.lage
        lage = lageIm(p, bezug, w)
      }
      if (lage) {
        pk.lage = lage
        pk.zweig = zweigFuerPunkt(bezug, lage, pk.name)
      }
      if (bezug) pk.bezug = bezug
      else delete pk.bezug
      if (neuerName) {
        if (p.punkte.some((x) => x !== pk && x.name === neuerName)) fehler(`Einen Punkt «${sauber(neuerName)}» gibt es schon.`)
        pk.name = neuerName
      }
      return `${pk.id} geändert`
    }
    return fehler('punkt: art hinzufuegen, aendern oder entfernen.')
  }

  if (ziel === 'schritt') {
    const prog = p.aufgaben[0] ?? fehler('Das Projekt hat kein Programm.')
    const tempo = (v: string | undefined): Tempo | undefined => {
      if (v === undefined) return undefined
      if (v !== 'langsam' && v !== 'normal' && v !== 'schnell') fehler('tempo: langsam, normal oder schnell.')
      return v as Tempo
    }
    const pid = (k: string, pflicht: boolean) => {
      const v = text(e, k)
      if (v === undefined) return pflicht ? fehler(`${k} fehlt.`) : undefined
      return findePunkt(p, v, k).id
    }
    if (art === 'hinzufuegen') {
      const typ = text(e, 'schritttyp') ?? fehler('schritttyp fehlt.')
      const id = neueId('s', p)
      const s: SchrittT =
        typ === 'fahren' ? { id, typ, ziel: pid('ziel_punkt', true)!, art: text(e, 'fahrart') === 'linear' ? 'linear' : 'ptp', tempo: tempo(text(e, 'tempo')) ?? 'normal' }
        : typ === 'pickplace' ? { id, typ, aufnahme: pid('aufnahme', true)!, ablage: pid('ablage', true)!, anfahrhoehe_mm: zahl(e, 'anfahrhoehe_mm') ?? 50, ...(zahl(e, 'hub_mm') ? { hub_mm: zahl(e, 'hub_mm') } : {}), tempo: tempo(text(e, 'tempo')) ?? 'normal' }
        : typ === 'greifer' ? { id, typ, aktion: text(e, 'greifer') === 'oeffnen' ? 'oeffnen' : 'schliessen' }
        : typ === 'warten' ? { id, typ, s: Math.max(0, zahl(e, 'wartezeit_s') ?? 1) }
        : typ === 'wiederholen' ? { id, typ, anzahl: Math.max(1, Math.round(zahl(e, 'anzahl') ?? 2)), schritte: [] }
        : typ === 'werkzeug' ? { id, typ, aktion: text(e, 'werkzeug_aktion') === 'ablegen' ? 'ablegen' : 'aufnehmen', platz: pid('platz', true)!, profil: werkzeugProfil(text(e, 'werkzeug')), ...(zahl(e, 'anfahrt_mm') !== undefined ? { anfahrt_mm: Math.max(0, zahl(e, 'anfahrt_mm')!) } : {}) }
        : fehler('schritttyp: fahren, pickplace, greifer, warten, wiederholen oder werkzeug.')
      const nach = text(e, 'nach')
      const block = text(e, 'in_block')
      if (block) {
        const f = findeSchritt(prog.schritte, block)
        const b = f.liste[f.i]
        if (b.typ !== 'wiederholen') fehler(`in_block: «${block}» ist kein Wiederholen-Block.`)
        ;(b as Extract<SchrittT, { typ: 'wiederholen' }>).schritte.push(s)
      } else if (nach) {
        const f = findeSchritt(prog.schritte, nach)
        f.liste.splice(f.i + 1, 0, s)
      } else prog.schritte.push(s)
      return id
    }
    const f = findeSchritt(prog.schritte, text(e, 'id'))
    const s = f.liste[f.i]
    if (art === 'entfernen') {
      f.liste.splice(f.i, 1)
      return `${s.id} entfernt`
    }
    if (art === 'umordnen') {
      const r = zahl(e, 'richtung')
      if (r !== 1 && r !== -1) fehler('richtung: -1 (nach oben) oder 1 (nach unten).')
      const j = f.i + r!
      if (j < 0 || j >= f.liste.length) fehler('Der Schritt steht schon am Rand seiner Liste.')
      ;[f.liste[f.i], f.liste[j]] = [f.liste[j], f.liste[f.i]]
      return `${s.id} umgeordnet`
    }
    if (art === 'aendern') {
      const t = tempo(text(e, 'tempo'))
      if (s.typ === 'fahren') {
        s.ziel = pid('ziel_punkt', false) ?? s.ziel
        const fa = text(e, 'fahrart')
        if (fa) s.art = fa === 'linear' ? 'linear' : 'ptp'
        if (t) s.tempo = t
      } else if (s.typ === 'pickplace') {
        s.aufnahme = pid('aufnahme', false) ?? s.aufnahme
        s.ablage = pid('ablage', false) ?? s.ablage
        s.anfahrhoehe_mm = zahl(e, 'anfahrhoehe_mm') ?? s.anfahrhoehe_mm
        const hub = zahl(e, 'hub_mm')
        if (hub !== undefined) s.hub_mm = Math.max(0, hub)
        if (t) s.tempo = t
      } else if (s.typ === 'greifer') {
        const g = text(e, 'greifer')
        if (g) s.aktion = g === 'oeffnen' ? 'oeffnen' : 'schliessen'
      } else if (s.typ === 'warten') s.s = Math.max(0, zahl(e, 'wartezeit_s') ?? s.s)
      else if (s.typ === 'werkzeug') {
        const a = text(e, 'werkzeug_aktion')
        if (a) s.aktion = a === 'ablegen' ? 'ablegen' : 'aufnehmen'
        s.platz = pid('platz', false) ?? s.platz
        if (text(e, 'werkzeug')) s.profil = werkzeugProfil(text(e, 'werkzeug'))
        const an = zahl(e, 'anfahrt_mm')
        if (an !== undefined) s.anfahrt_mm = Math.max(0, an)
      } else s.anzahl = Math.max(1, Math.round(zahl(e, 'anzahl') ?? s.anzahl))
      return `${s.id} geändert`
    }
    return fehler('schritt: art hinzufuegen, aendern, entfernen oder umordnen.')
  }
  return fehler('ziel: objekt, zone, punkt oder schritt.')
}

/** Werkzeugprofil prüfen (ID oder Name aus robots/werkzeuge). */
function werkzeugProfil(v: string | undefined): string {
  const w = Object.values(WERKZEUGPROFILE).find((x) => x.id === v || x.name === v)
  return w ? w.id : fehler(`Werkzeug «${sauber(v ?? '')}» gibt es nicht. Vorhanden: ${Object.keys(WERKZEUGPROFILE).join(', ')}.`)
}

/** Weltlage einer Lage im Objekt. */
function mal4(p: ProjektT, bezug: string, lage: LageT): LageT {
  const w = weltLage(p, { id: 'p_x', name: 'x', bezug, lage, zweig: { schulter: 'vorn', ellbogen: 'oben', hand: 'normal' } })
  return w ?? lage
}

// ---------- Werkzeuge ----------

function stellungInfo(q: number[]) {
  return { q_grad: q.map(r1), flansch: lageFelder(lageAusMatrix(vorwaerts(q))) }
}

export function kiAufruf(werkzeug: string, eingabeRoh: unknown, k: KiKontext): KiAntwort {
  const e = (eingabeRoh && typeof eingabeRoh === 'object' ? eingabeRoh : {}) as Eingabe
  const antwort = (daten: Record<string, unknown>): KiAntwort => ({ ok: true, text: JSON.stringify({ ...daten, stand: k.stand() }, null, 1) })
  try {
    if (!WERKZEUGE.includes(werkzeug)) fehler(`Unbekanntes Werkzeug «${sauber(werkzeug)}».`)
    if (istAendernd(werkzeug)) {
      if (k.armVerbunden) fehler('Ein echter Arm ist verbunden: die KI darf nur lesen. Zum Ändern den Arm trennen.')
      if (k.nurLesen && werkzeug !== 'arm_stellen') fehler('Das Projekt ist nur lesend geöffnet (aus einer neueren App-Version). Ändern geht erst nach dem Aktualisieren der App.')
      const erwartet = text(e, 'erwarteter_stand')
      if (werkzeug === 'aenderungen' && !erwartet) fehler('erwarteter_stand fehlt (aus der letzten Antwort, z. B. projekt_lesen).')
      if (erwartet && erwartet !== k.stand()) {
        const [pid, rev] = erwartet.split(':')
        const [jetztId, jetztRev] = k.stand().split(':')
        if (pid !== jetztId) fehler('Inzwischen ist ein anderes Projekt geöffnet. Bitte mit projekt_lesen neu beginnen.')
        fehler(`Das Projekt wurde inzwischen geändert (Revision ${jetztRev} statt ${rev}). Bitte neu lesen.`)
      }
    }
    const p = k.projekt
    switch (werkzeug) {
      case 'roboter_lesen':
        return antwort({
          name: profil.name,
          koordinaten: 'Ursprung J1-Achse auf der Tischfläche; x vorn, y links, z oben; mm, Grad; R = Rz·Ry·Rx',
          masse_mm: profil.masse_mm,
          reichweite_mm: profil.masse_mm.l_oberarm + profil.masse_mm.l_unterarm + profil.masse_mm.l_hand,
          gelenke: profil.gelenke.map((g) => {
            const [lo, hi] = appGrenze(g)
            return { name: g.name, achse: g.achse, min_grad: r1(lo), max_grad: r1(hi) }
          }),
          tempo_stufen: profil.programm.stufen,
          linear_max_mm_s: profil.programm.linear_max_mm_s,
        })
      case 'projekt_lesen': {
        const name = (id?: string) => (id ? sauber(p.zelle.objekte.find((o) => o.id === id)?.name ?? id) : 'welt')
        return antwort({
          projekt: sauber(p.name),
          nur_lesen: k.nurLesen,
          objekte: p.zelle.objekte.map(objektBeschreibung),
          zonen: p.zelle.zonen.map((z) => ({ id: z.id, zonenart: z.art, min_mm: z.box[0], max_mm: z.box[1] })),
          punkte: p.punkte.map((pk) => {
            const w = weltLage(p, pk)
            const st = stellungVonPunkt(p, pk)
            return {
              id: pk.id, name: sauber(pk.name), bezug: name(pk.bezug), lage: lageFelder(pk.lage),
              ...(w ? { welt: lageFelder(w) } : {}), zweig: pk.zweig,
              erreichbar: 'q' in st ? true : sauber(st.grund),
            }
          }),
          werkzeug: (() => {
            const w = werkzeugVon(p)
            return w
              ? { name: w.name, tcp_im_flansch: lageFelder({ xyz: w.tcp.xyz as LageT['xyz'], rpy: w.tcp.rpy as LageT['rpy'] }), hub_mm_empfohlen: w.hub_mm, kollision_im_flansch: w.kollision, hinweis: 'Punkte beschreiben weiter den Flansch; den TCP selbst umrechnen.' }
              : 'keins (blanker Flansch); montieren kann nur der Mensch (Befehl «Werkzeug montieren»)'
          })(),
          programm: (p.aufgaben[0]?.schritte ?? []).map((s) => schrittBeschreibung(p, s)),
        })
      }
      case 'ablauf_lesen': {
        const a = berechneAblauf(p, k.q)
        const alle = alleSchritte(p.aufgaben[0]?.schritte ?? [])
        return antwort({
          gesamt_s: a.gesamt,
          schritte: alle.map((s) => ({ ...schrittBeschreibung(p, s), dauer_s: a.dauer.get(s.id), probleme: a.probleme.get(s.id) ?? [] })),
        })
      }
      case 'stellung_lesen':
        return antwort(stellungInfo(k.q))
      case 'erreichbar': {
        const lage = lageAus(e) ?? fehler('Lage fehlt.')
        const bezugText = text(e, 'bezug')
        const welt = bezugText ? mal4(p, findeObjekt(p, bezugText, 'Bezug').id, lage) : lage
        const alle = loesungenRad(matrixAusLage(welt))
        const zweige = alle.map((l) => {
          const q = zuGrad(l.q)
          const i = q.findIndex((w, j) => !inAppGrenze(profil.gelenke[j], w))
          const grund = i >= 0 ? `${profil.gelenke[i].name} bräuchte ${r1(q[i])}°` : sperrgrund(q)
          return { zweig: zweigName(l.zweig), q_grad: q.map(r1), ok: !grund, ...(grund ? { grund } : {}) }
        })
        const ok = zweige.filter((z) => z.ok)
        return antwort({
          welt: lageFelder(welt),
          erreichbar: ok.length > 0,
          ...(alle.length ? {} : { grund: 'ausserhalb der Reichweite (Abstand Handgelenk zu Schulter zu gross oder zu klein)' }),
          zweige,
          naechster: zweigFuer(welt, k.q) ? { ...zweigFuer(welt, k.q)!, q: zweigFuer(welt, k.q)!.q.map(r1) } : null,
        })
      }
      case 'simulieren': {
        const t0 = performance.now()
        const sim = simuliere(structuredClone($snapshot(p)), [...k.q], k.masse)
        const nummer = new Map<string, string>()
        const lauf = (l: SchrittT[], vor: string) => l.forEach((s, i) => {
          const n = vor ? `${vor}.${i + 1}` : String(i + 1)
          nummer.set(s.id, n)
          if (s.typ === 'wiederholen') lauf(s.schritte, n)
        })
        lauf(p.aufgaben[0]?.schritte ?? [], '')
        return antwort({
          ergebnis: sim.fehler ? `${sim.fehler} Fehler` : 'Keine Fehler',
          fehler: sim.fehler,
          warnungen: sim.warnungen,
          dauer_s: r1(sim.dauer),
          start_q_grad: sim.start.map(r1),
          last_nm: sim.last,
          freigabe: sim.fehler === 0 && sim.proben.length > 0 ? 'Programm wäre für Ausführen freigegeben (der Mensch startet es)' : 'gesperrt',
          meldungen: sim.meldungen.slice(0, 40).map((m) => ({ art: m.art, schritt: nummer.get(m.schritt) ?? m.schritt, schritt_id: m.schritt, von_s: r1(m.von), bis_s: r1(m.bis), was: m.was, tun: m.tun })),
          rechenzeit_ms: Math.round(performance.now() - t0),
        })
      }
      case 'aenderungen': {
        const titel = sauber(text(e, 'titel') ?? fehler('titel fehlt.')) || 'Änderung'
        const ops = Array.isArray(e.operationen) ? (e.operationen as Eingabe[]) : fehler('operationen muss eine Liste sein.')
        if (!ops.length) fehler('operationen ist leer.')
        if (ops.length > 200) fehler('Höchstens 200 Operationen je Bündel.')
        const arbeit = structuredClone($snapshot(p))
        const ergebnisse: string[] = []
        ops.forEach((op, i) => {
          try {
            ergebnisse.push(`${i + 1} → ${operation(arbeit, op ?? {}, k.q)}`)
          } catch (x) {
            if (x instanceof KiFehler) fehler(`Operation ${i + 1}: ${x.message} Es wurde nichts geändert.`)
            throw x
          }
        })
        k.aendern(KI_PRAEFIX + titel, (q) => {
          q.zelle = arbeit.zelle
          q.punkte = arbeit.punkte
          q.aufgaben = arbeit.aufgaben
        })
        return antwort({ ergebnis: ergebnisse, hinweis: `In der App sichtbar; Rückgängig-Eintrag «${KI_PRAEFIX}${titel}»` })
      }
      case 'arm_stellen': {
        const q = [1, 2, 3, 4, 5, 6].map((i) => zahl(e, `q${i}_grad`) ?? fehler(`q${i}_grad fehlt.`))
        const i = q.findIndex((w, j) => !inAppGrenze(profil.gelenke[j], w))
        if (i >= 0) {
          const [lo, hi] = appGrenze(profil.gelenke[i])
          fehler(`${profil.gelenke[i].name} = ${q[i]}° liegt ausserhalb ${r1(lo)}° … ${r1(hi)}°.`)
        }
        const sperre = sperrgrund(q)
        if (sperre) fehler(sperre)
        k.armSetzen(q)
        return antwort({ ...stellungInfo(q), hinweis: 'nur der simulierte Arm' })
      }
      case 'rueckgaengig': {
        const oben = k.oben()
        if (!oben) fehler('Es gibt nichts zurückzunehmen.')
        if (!oben!.startsWith(KI_PRAEFIX)) fehler(`Zuoberst liegt «${sauber(oben!)}» vom Menschen; das nimmt nur er zurück.`)
        k.rueckgaengig()
        return antwort({ zurueckgenommen: oben })
      }
    }
    return fehler(`Werkzeug «${werkzeug}» ist nicht umgesetzt.`)
  } catch (x) {
    if (x instanceof KiFehler) return { ok: false, text: x.message }
    return { ok: false, text: `Interner Fehler: ${x instanceof Error ? x.message : String(x)}. Bitte projekt_lesen und neu versuchen.` }
  }
}

/** Projekt als einfache Daten (ohne Svelte-Proxy), auch ausserhalb von Svelte nutzbar. */
function $snapshot<T>(x: T): T {
  return JSON.parse(JSON.stringify(x)) as T
}
