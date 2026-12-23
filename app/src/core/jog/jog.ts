/**
 * Jog: den Arm von Hand bewegen (Planung 6.5, 7.3, 10.2a).
 *
 * - Halten zum Fahren: solange gedrückt, fährt der Kanal; Loslassen bremst über eine Rampe.
 * - Schrittweise: ein Druck fährt genau 0,1 / 1 / 10 mm bzw. Grad, mit Rampe, und endet exakt.
 * - Gelenk-Jog: jede Achse einzeln. Kartesisch: x, y, z und Drehungen des TCP, Bezug Basis oder Werkzeug.
 * - 3D-Griff: der TCP folgt einem Zielpunkt mit begrenztem Tempo.
 * - Grenzen: App-Grenze (Firmware minus 2° Reserve); Gelenktempo aus Motor und Untersetzung;
 *   Singularitäten bremsen und halten an.
 *
 * Alles in mm und Grad. takt(dt) wird von der Oberfläche pro Bild aufgerufen (dt in s).
 * Vorerst ist der TCP der Flansch (Werkzeuge folgen mit den Werkzeugprofilen).
 */
import { profil, appGrenze, gelenkTempoMax, inAppGrenze } from '../robot/profil'
import { sperrgrund, sperrTiefe } from '../robot/sperren'
import {
  AusserReichweite,
  gliedlagenRad,
  loesungenRad,
  rueckwaertsRad,
  vorwaerts,
  zuGrad,
  zuRad,
  type Mat4,
} from '../kinematics/kinematik'
import { drehVektor, drehung, lageAus, laenge, mal3, malVek, minus, plus, position, skal, type Vek3 } from '../kinematics/lage'

export type JogModus = 'gelenk' | 'kartesisch'
export type Bezug = 'basis' | 'werkzeug'

export interface Meldung {
  art: 'hinweis' | 'warnung' | 'fehler'
  was: string
  tun: string
  /** Knöpfe in der Meldung, z. B. «Wiederherstellen» */
  aktionen?: { text: string; tun: () => void }[]
}

/** Kartesische Kanäle 0..5: x, y, z (mm), Drehung um x, y, z (Grad). */
export const KARTESISCH = ['x', 'y', 'z', 'Rx', 'Ry', 'Rz'] as const

const J = profil.jog
const S = J.singularitaet
const fmt = (v: number) => v.toFixed(1).replace('.', ',').replace('-', '−')

interface Kanal {
  ziel: number // −1, 0, +1
  ist: number // −1 … +1, folgt ziel über die Rampe
}

interface SchrittAuftrag {
  kanal: number
  rest: number // noch zu fahrender Weg mit Vorzeichen (mm oder Grad)
  richtung: number // Vorzeichen des ganzen Schritts
  endeQ?: number[] // Gelenk-Jog: genaue Endstellung
  endeLage?: Mat4 // kartesisch: genaue Endlage
}

export class Jog {
  q: number[]
  modus: JogModus = 'gelenk'
  bezug: Bezug = 'basis'
  /** Anteil der Höchstgeschwindigkeit, 0,05 … 1 (Planung: Jog höchstens 100 mm/s) */
  tempo = 0.5
  /** null = stufenlos (Halten zum Fahren) */
  schritt: number | null = null
  meldung: Meldung | null = null
  /**
   * 3D-Griff: true = Arm springt sofort auf die gezogene Lage (nur Simulation, kein echter Arm verbunden).
   * false = fährt mit echtem Tempo und Rampe hin (Pflicht, sobald ein echter Arm verbunden ist, M7).
   */
  sofortFolgen = true

  private kanaele: Kanal[] = Array.from({ length: 6 }, () => ({ ziel: 0, ist: 0 }))
  private auftrag: SchrittAuftrag | null = null
  private folgeZiel: Vek3 | null = null
  private folgeTempo = 0
  private warInRuhe = true
  private dt = 1 / 60
  /** Fahrt zu einer Stellung (PTP: alle Gelenke starten und enden gleichzeitig) */
  private ptp: { von: number[]; nach: number[]; dauer: number; t: number } | null = null

  constructor(q: number[]) {
    this.q = [...q]
  }

  /** Tempo eines Kanals bei vollem Ausschlag (mm/s oder °/s). */
  tempoKanal(k: number): number {
    if (this.modus === 'gelenk') {
      const g = profil.gelenke[k]
      return Math.min(J.gelenk_max_grad_s, gelenkTempoMax(g)) * this.tempo
    }
    return (k < 3 ? J.kartesisch_max_mm_s : J.dreh_max_grad_s) * this.tempo
  }

  aktiv(): boolean {
    return this.kanaele.some((k) => k.ist !== 0 || k.ziel !== 0) || this.auftrag !== null || this.folgeZiel !== null || this.ptp !== null
  }

  setzeModus(m: JogModus) {
    this.halt(true)
    this.modus = m
  }

  setzeStellung(q: number[]) {
    this.halt(true)
    this.q = [...q]
  }

  druecke(kanal: number, richtung: 1 | -1) {
    if (this.auftrag) return // ein Schritt läuft noch
    this.meldung = null
    this.folgeZiel = null
    if (this.schritt === null) {
      this.kanaele[kanal].ziel = richtung
      return
    }
    const weg = richtung * this.schritt
    const a: SchrittAuftrag = { kanal, rest: weg, richtung }
    if (this.modus === 'gelenk') {
      const [lo, hi] = appGrenze(profil.gelenke[kanal])
      const ende = Math.min(hi, Math.max(lo, this.q[kanal] + weg))
      a.rest = ende - this.q[kanal]
      a.richtung = Math.sign(a.rest)
      if (Math.abs(a.rest) < 1e-9) {
        this.grenzMeldung(kanal)
        return
      }
      a.endeQ = [...this.q]
      a.endeQ[kanal] = ende
    } else {
      a.endeLage = this.verschobeneLage(vorwaerts(this.q), kanal, weg)
    }
    this.auftrag = a
    this.kanaele[kanal].ziel = Math.sign(a.rest)
  }

  loslassen(kanal: number) {
    if (this.schritt === null) this.kanaele[kanal].ziel = 0
  }

  /** Bremsen über die Rampe (sofort = ohne Rampe, z. B. bei Not-Halt oder Moduswechsel). */
  halt(sofort = false) {
    for (const k of this.kanaele) {
      k.ziel = 0
      if (sofort) k.ist = 0
    }
    this.auftrag = null
    this.folgeZiel = null
    this.ptp = null
    if (sofort) this.folgeTempo = 0
  }

  /**
   * Gelenkfahrt (PTP) zu einer Stellung, z. B. «Punkt anfahren». Alle Gelenke starten und enden
   * gleichzeitig; das langsamste Gelenk bestimmt die Dauer. Weicher Verlauf (Spitzentempo = 1,5 × Mittel,
   * darum Dauer × 1,5, damit kein Gelenk schneller als erlaubt dreht).
   */
  fahreZu(nach: number[]) {
    this.halt(true)
    this.meldung = null
    const dauer = Math.max(
      ...nach.map((w, i) => (Math.abs(w - this.q[i]) * 1.5) / (Math.min(J.gelenk_max_grad_s, gelenkTempoMax(profil.gelenke[i])) * this.tempo)),
    )
    if (dauer < 1e-6) return
    this.ptp = { von: [...this.q], nach: [...nach], dauer, t: 0 }
  }

  /** 3D-Griff: TCP fährt zu diesem Punkt (mm, Welt). null = loslassen. */
  folge(ziel: Vek3 | null) {
    if (ziel && this.modus !== 'kartesisch') this.modus = 'kartesisch'
    if (ziel) this.meldung = null
    this.folgeZiel = ziel
  }

  /** Ein Zeitschritt. Gibt true zurück, wenn sich die Stellung geändert hat. */
  takt(dt: number): boolean {
    dt = Math.min(dt, 0.05) // nach einem Hänger nicht springen
    this.dt = dt
    const rampe = dt / J.rampe_s
    for (const k of this.kanaele) {
      if (k.ist < k.ziel) k.ist = Math.min(k.ziel, k.ist + rampe)
      else if (k.ist > k.ziel) k.ist = Math.max(k.ziel, k.ist - rampe)
    }
    this.schrittBremsen()

    const vorher = [...this.q]
    if (this.ptp) {
      const f = this.ptp
      f.t = Math.min(f.dauer, f.t + dt)
      const s = f.t / f.dauer
      const glatt = s * s * (3 - 2 * s) // weich anfahren und bremsen
      this.q = f.von.map((w, i) => w + (f.nach[i] - w) * glatt)
      if (f.t >= f.dauer) {
        this.q = [...f.nach]
        this.ptp = null
      }
    } else if (this.modus === 'gelenk') this.taktGelenk(dt)
    else this.taktKartesisch(dt)
    this.schrittBeenden()
    this.sperrePruefen(vorher)

    const bewegt = this.q.some((w, i) => w !== vorher[i])
    this.warInRuhe = !bewegt && !this.aktiv()
    return bewegt
  }

  /** Unterarm gegen Sockel: hält davor an. Aus einer gesperrten Stellung heraus darf man fahren, nur nicht tiefer hinein. */
  private sperrePruefen(vorher: number[]) {
    if (sperrTiefe(this.q) <= sperrTiefe(vorher) + 1e-6) return
    const was = sperrgrund(this.q)
    if (!was) return
    this.q = vorher
    this.stopp({ art: 'warnung', was, tun: 'J3 zurückfahren oder J2 weiter aufrichten.' })
  }

  // ---------- Schrittweise ----------

  private schrittBremsen() {
    const a = this.auftrag
    if (!a) return
    const k = this.kanaele[a.kanal]
    const v = Math.abs(k.ist) * this.tempoKanal(a.kanal)
    const bremsweg = (v * J.rampe_s) / 2
    if (Math.abs(a.rest) <= bremsweg + 1e-9) k.ziel = 0
  }

  private schrittBeenden() {
    const a = this.auftrag
    if (!a) return
    const k = this.kanaele[a.kanal]
    const fertig = (k.ziel === 0 && k.ist === 0) || a.rest * a.richtung <= 1e-9
    if (!fertig) return
    if (a.endeQ) this.q = [...a.endeQ]
    else if (a.endeLage) {
      const q = this.loese(a.endeLage)
      if (q && this.pruefeSchritt(this.q, q)) this.q = q
    }
    k.ziel = 0
    k.ist = 0
    this.auftrag = null
  }

  private schrittWeg(kanal: number, weg: number) {
    if (this.auftrag && this.auftrag.kanal === kanal) this.auftrag.rest -= weg
  }

  // ---------- Gelenk-Jog ----------

  private taktGelenk(dt: number) {
    this.kanaele.forEach((k, i) => {
      if (k.ist === 0) return
      const g = profil.gelenke[i]
      const [lo, hi] = appGrenze(g)
      const dq = k.ist * this.tempoKanal(i) * dt
      const neu = this.q[i] + dq
      if (neu < lo || neu > hi) {
        this.q[i] = neu < lo ? lo : hi
        k.ziel = 0
        k.ist = 0
        this.auftrag = null
        this.grenzMeldung(i)
        return
      }
      this.q[i] = neu
      this.schrittWeg(i, dq)
    })
  }

  private grenzMeldung(i: number) {
    const g = profil.gelenke[i]
    const [lo, hi] = appGrenze(g)
    const w = Math.abs(this.q[i] - lo) < Math.abs(this.q[i] - hi) ? lo : hi
    this.meldung = {
      art: 'warnung',
      was: `${g.name} steht an der Grenze ${fmt(w)}° (Firmware-Grenze ${w < 0 ? fmt(g.min) : fmt(g.max)}° minus ${profil.reserve_grad}° Reserve).`,
      tun: 'In die andere Richtung fahren.',
    }
  }

  // ---------- Kartesischer Jog ----------

  private verschobeneLage(t: Mat4, kanal: number, weg: number): Mat4 {
    const v: Vek3 = [0, 0, 0]
    const w: Vek3 = [0, 0, 0]
    if (kanal < 3) v[kanal] = weg
    else w[kanal - 3] = (weg * Math.PI) / 180
    return this.bewegeLage(t, v, w)
  }

  /** v in mm, w als Drehvektor in rad, beides im gewählten Bezug. */
  private bewegeLage(t: Mat4, v: Vek3, w: Vek3): Mat4 {
    const r = drehung(t)
    const p = position(t)
    if (this.bezug === 'basis') return lageAus(mal3(drehVektor(w), r), plus(p, v))
    return lageAus(mal3(r, drehVektor(w)), plus(p, malVek(r, v)))
  }

  private taktKartesisch(dt: number) {
    const t = vorwaerts(this.q)
    let v: Vek3 = [0, 0, 0]
    let w: Vek3 = [0, 0, 0]
    let kanalWeg = 0

    if (this.folgeZiel && this.sofortFolgen) {
      // Simulation: direkt zur gezogenen Lage, Drehung bleibt; nur Grenzen und Umklappen verhindern
      const ziel = lageAus(drehung(t), this.folgeZiel)
      this.folgeZiel = null
      const q = this.loese(ziel)
      if (!q) return void (this.meldung = this.grundOhneLoesung(ziel))
      if (Math.max(...q.map((x, i) => Math.abs(x - this.q[i]))) > 45) {
        this.meldung = {
          art: 'warnung',
          was: 'Dorthin müsste der Arm umklappen (andere Armhaltung).',
          tun: 'In kleineren Schritten ziehen oder im Modus «Gelenke» umstellen.',
        }
        return
      }
      this.meldung = null
      this.q = q
      return
    }
    if (this.folgeZiel) {
      const d = minus(this.folgeZiel, position(t))
      const abstand = laenge(d)
      const vmax = J.kartesisch_max_mm_s * this.tempo
      const a = vmax / J.rampe_s
      this.folgeTempo = Math.min(this.folgeTempo + a * dt, vmax, Math.sqrt(2 * a * abstand))
      if (abstand < 0.01) {
        this.folgeTempo = 0
        return
      }
      const schritt = Math.min(abstand, this.folgeTempo * dt)
      v = skal(d, schritt / abstand)
      // der Griff arbeitet immer im Bezug Basis
      const alt = this.bezug
      this.bezug = 'basis'
      this.schritt3(t, v, w, 0)
      this.bezug = alt
      return
    }

    if (this.kanaele.every((k) => k.ist === 0)) return
    v = [0, 1, 2].map((i) => this.kanaele[i].ist * this.tempoKanal(i) * dt) as Vek3
    w = [3, 4, 5].map((i) => (this.kanaele[i].ist * this.tempoKanal(i) * dt * Math.PI) / 180) as Vek3
    if (this.auftrag) kanalWeg = this.kanaele[this.auftrag.kanal].ist * this.tempoKanal(this.auftrag.kanal) * dt
    this.schritt3(t, v, w, kanalWeg)
  }

  /** Versucht einen kartesischen Teilschritt; verkleinert ihn bei zu hohem Gelenktempo oder nahe einer Singularität. */
  private schritt3(t: Mat4, v: Vek3, w: Vek3, kanalWeg: number) {
    if (this.warInRuhe && Math.abs(this.q[4]) < S.j5_stopp_grad) {
      this.stopp({
        art: 'fehler',
        was: `Hand zu gerade (J5 = ${fmt(this.q[4])}°). Gerade fahren geht erst ab |J5| ≥ ${S.j5_stopp_grad}°, sonst drehen J4 und J6 beliebig schnell.`,
        tun: '«Arbeitsstellung» wählen oder J5 im Modus «Gelenke» etwas drehen.',
      })
      return
    }

    let faktor = 1
    for (let versuch = 0; versuch < 4; versuch++) {
      const ziel = this.bewegeLage(t, skal(v, faktor), skal(w, faktor))
      const q = this.loese(ziel)
      if (!q) {
        this.stopp(this.grundOhneLoesung(ziel))
        return
      }
      // Gelenktempo: kein Gelenk schneller als Motor und Untersetzung erlauben
      const r = Math.max(...q.map((x, i) => Math.abs(x - this.q[i]) / (gelenkTempoMax(profil.gelenke[i]) * this.dt)))
      if (r > 40) {
        this.stopp({
          art: 'fehler',
          was: 'Der Arm müsste hier in einen anderen Lösungszweig springen (Gelenke würden umklappen).',
          tun: 'Im Modus «Gelenke» eine andere Stellung wählen und von dort gerade fahren.',
        })
        return
      }
      if (r > 1) {
        faktor /= r
        continue
      }
      // Singularitäten: beim Annähern bremsen, an der Grenze halten
      const brems = this.singularitaetFaktor(this.q, q)
      if (brems === 0) return
      if (brems < 0.999 && versuch < 3) {
        faktor *= Math.max(brems, 0.05)
        continue
      }
      if (!this.pruefeSchritt(this.q, q)) return
      this.q = q
      if (kanalWeg) this.schrittWeg(this.auftrag!.kanal, kanalWeg * faktor)
      return
    }
    this.stopp({
      art: 'warnung',
      was: 'Ein Gelenk müsste hier schneller drehen, als Motor und Untersetzung erlauben.',
      tun: 'Tempo senken oder eine Stellung mit stärker gebeugtem Arm wählen.',
    })
  }

  /** Nächste Lösung zur aktuellen Stellung (Grad) oder null. */
  private loese(ziel: Mat4): number[] | null {
    const kandidaten = loesungenRad(ziel)
    if (!kandidaten.length) return null
    const jetzt = zuRad(this.q)
    const weg = (q: number[]) => Math.max(...q.map((w, i) => Math.abs(w - jetzt[i])))
    const best = kandidaten.reduce((a, b) => (weg(b.q) < weg(a.q) ? b : a))
    return zuGrad(best.q)
  }

  private grundOhneLoesung(ziel: Mat4): Meldung {
    try {
      const q = zuGrad(rueckwaertsRad(ziel, this.q[2] >= 0 ? 1 : -1, this.q[4] >= 0 ? 1 : -1))
      const i = q.findIndex((w, k) => !inAppGrenze(profil.gelenke[k], w))
      if (i >= 0) {
        const g = profil.gelenke[i]
        const [lo, hi] = appGrenze(g)
        return {
          art: 'warnung',
          was: `${g.name} bräuchte ${fmt(q[i])}°, die App erlaubt ${fmt(lo)}° bis ${fmt(hi)}°.`,
          tun: 'In eine andere Richtung fahren oder im Modus «Gelenke» umstellen.',
        }
      }
    } catch (e) {
      if (!(e instanceof AusserReichweite)) throw e
    }
    return { art: 'warnung', was: 'Der Punkt liegt ausserhalb der Reichweite des Arms.', tun: 'Näher an den Arm zurückfahren.' }
  }

  /** Prüft App-Grenzen der neuen Stellung; hält sonst an. */
  private pruefeSchritt(alt: number[], neu: number[]): boolean {
    const i = neu.findIndex((w, k) => !inAppGrenze(profil.gelenke[k], w))
    if (i < 0) return true
    this.q = [...alt]
    this.grenzMeldung(i)
    this.halt(true)
    return false
  }

  /** 1 = frei, 0 = anhalten, dazwischen bremsen. Bremst nur, wenn der Schritt näher an die Singularität führt. */
  private singularitaetFaktor(alt: number[], neu: number[]): number {
    const mitteAbstand = (q: number[]) => {
      const m = gliedlagenRad(zuRad(q))[4]
      return Math.hypot(m[0][3], m[1][3])
    }
    const pruefungen = [
      { a: Math.abs(alt[4]), n: Math.abs(neu[4]), stopp: S.j5_stopp_grad, bremsen: S.j5_bremsen_grad,
        was: `Hand fast gerade (J5 = ${fmt(neu[4])}°): J4 und J6 müssten sehr schnell drehen.`,
        tun: 'J5 im Modus «Gelenke» etwas drehen, dann weiter gerade fahren.' },
      { a: Math.abs(alt[2]), n: Math.abs(neu[2]), stopp: S.j3_stopp_grad, bremsen: S.j3_bremsen_grad,
        was: 'Arm fast gestreckt (J3 nahe 0°): Rand der Reichweite.',
        tun: 'Näher an den Arm zurückfahren.' },
      { a: mitteAbstand(alt), n: mitteAbstand(neu), stopp: S.mitte_stopp_mm, bremsen: S.mitte_bremsen_mm,
        was: 'Handgelenk fast über der Drehachse J1: J1 müsste sehr schnell drehen.',
        tun: 'Weiter vom Fuss des Arms weg fahren.' },
    ]
    let f = 1
    for (const p of pruefungen) {
      if (p.n >= p.a) continue // entfernt sich
      if (p.n <= p.stopp) {
        this.stopp({ art: 'warnung', was: p.was, tun: p.tun })
        return 0
      }
      if (p.n < p.bremsen) f = Math.min(f, (p.n - p.stopp) / (p.bremsen - p.stopp))
    }
    return f
  }

  private stopp(m: Meldung) {
    this.meldung = m
    this.halt(true)
  }
}
