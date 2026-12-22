/**
 * Projektsteuerung (M3): neu, öffnen, speichern, Punkte, Rückgängig, Autospeichern.
 * Speichern schreibt nur auf Befehl (Strg+S), Autospeichern alle 60 s nur in die Wiederherstellung (Planung 6.6).
 */
import { WERKZEUGPROFILE } from '../../core/robot/werkzeuge'
import { Verlauf } from '../../core/history/verlauf.svelte'
import { ausText, inText } from '../../core/project/datei'

const NEULADEN = 'roboter-studio.neuladen'
import { lageAusMatrix, lageIm, neueId, neuerPunktName, stellungVonPunkt, weltLage, zweigFuer, zweigVon, lageAufFlaeche } from '../../core/project/punkte'
import { leeresProjekt, type ProjektT } from '../../core/project/schema'
import { beispielProjekt } from '../../core/einstieg/einstieg'
import {
  lesen, lesenBinaer, ordnerWaehlen, schreiben, schreibenBinaer, sicherungLesen, sicherungLoeschen, sicherungSchreiben, type Ort,
} from '../../core/project/speicher'
import { SvelteMap } from 'svelte/reactivity'
import type { ObjektT, SchrittT, ZoneT } from '../../core/project/schema'
import { einheitRaten, modellPfad, neueZone, neuesObjekt, type ObjektTyp } from '../../core/zelle/zelle'
import { stlGeometrie } from '../../viewport/zellenansicht'
import { zahlText } from '../../ui/zahl'
import { vorwaerts } from '../../core/kinematics/kinematik'
import { profil } from '../../core/robot/profil'
import type { Meldung } from '../../core/jog/jog'

export class Projektsteuerung {
  verlauf = new Verlauf()
  ort = $state<Ort | null>(null)
  nurLesen = $state(false)
  meldung = $state<Meldung | null>(null)
  /** Gewähltes Objekt oder gewählte Zone im Schritt «Aufbauen» */
  auswahl = $state<string | null>(null)
  /** Inhalte importierter Modelle, Schlüssel = Pfad im Projektordner (modelle/…) */
  readonly dateien = new SvelteMap<string, ArrayBuffer>()
  /** Grösste Ausdehnung (Dateieinheiten) und Dreiecke je Modell, für die Eigenschaften */
  readonly modellInfo = new SvelteMap<string, { ausdehnung: number; masse?: [number, number, number]; dreiecke: number }>()

  private merkeModell(datei: string, daten: ArrayBuffer): boolean {
    try {
      const { geo, ausdehnung, masse, dreiecke } = stlGeometrie(daten)
      geo.dispose()
      this.dateien.set(datei, daten)
      this.modellInfo.set(datei, { ausdehnung, masse, dreiecke })
      return true
    } catch {
      return false
    }
  }
  private sicherungTakt = 0

  get projekt(): ProjektT {
    return this.verlauf.projekt
  }

  constructor() {
    this.verlauf.ersetze(leeresProjekt('Neues Projekt', profil.id))
  }

  private hinweis(was: string, tun = '', art: Meldung['art'] = 'hinweis', aktionen?: Meldung['aktionen']) {
    this.meldung = { art, was, tun, aktionen }
  }

  /** Bei ungespeicherten Änderungen erst nachfragen (in der Meldungsleiste, ohne Browser-Dialog). */
  private wennFrei(was: string, weiter: () => void) {
    if (!this.verlauf.geaendert) return weiter()
    this.hinweis(`Das Projekt «${this.projekt.name}» hat ungespeicherte Änderungen.`, `${was}?`, 'warnung', [
      { text: 'Speichern', tun: async () => { if (await this.speichern()) weiter() } },
      { text: 'Verwerfen', tun: () => { this.meldung = null; weiter() } },
      { text: 'Abbrechen', tun: () => (this.meldung = null) },
    ])
  }

  neu() {
    this.beginne('Neues Projekt anlegen', leeresProjekt('Neues Projekt', profil.id))
  }

  /** Beispiel «Erste Schritte» (Planung 13a) */
  beispiel(danach: () => void) {
    this.beginne('Beispiel öffnen', beispielProjekt(), danach)
  }

  private beginne(was: string, p: ProjektT, danach?: () => void) {
    this.wennFrei(was, () => {
      this.verlauf.ersetze(p)
      this.ort = null
      this.nurLesen = false
      this.dateien.clear()
      this.modellInfo.clear()
      this.auswahl = null
      danach?.()
    })
  }

  oeffnen() {
    this.wennFrei('Anderes Projekt öffnen', async () => {
      try {
        const ort = await ordnerWaehlen('Projektordner öffnen')
        if (!ort) return
        const text = await lesen(ort)
        if (text === null) return this.hinweis(`Im Ordner «${ort.name}» liegt keine projekt.json.`, 'Einen Projektordner wählen oder mit «Speichern unter» einen anlegen.', 'warnung')
        const r = ausText(text)
        if (!r.ok) return this.hinweis(r.fehler, 'Datei prüfen oder eine Sicherung öffnen.', 'fehler')
        this.verlauf.ersetze(r.projekt)
        this.ort = ort
        this.nurLesen = r.nurLesen
        this.auswahl = null
        this.dateien.clear()
        this.modellInfo.clear()
        const fehlen: string[] = []
        for (const o of r.projekt.zelle.objekte) {
          if (!o.datei || this.dateien.has(o.datei)) continue
          const b = await lesenBinaer(ort, o.datei).catch(() => null)
          if (!b || !this.merkeModell(o.datei, b)) fehlen.push(o.datei)
        }
        if (fehlen.length) return this.hinweis(`Im Projektordner fehlen ${fehlen.length === 1 ? 'die Modelldatei' : 'Modelldateien'}: ${fehlen.join(', ')}.`, 'Datei wieder in den Ordner legen und das Projekt neu öffnen, oder das Modell neu importieren.', 'warnung')
        if (r.nurLesen) this.hinweis(`Das Projekt stammt aus einer neueren App (Schema ${r.schemaDatei}) und ist nur lesend geöffnet.`, 'Die App aktualisieren, um es zu ändern.', 'warnung')
        else if (r.migriertVon !== null) {
          await schreiben(ort, text, `projekt.v${r.migriertVon}.json`)
          this.hinweis(`Projekt wurde auf Schema ${r.projekt.schema} umgestellt, Original als projekt.v${r.migriertVon}.json gesichert.`, 'Mit Strg+S speichern, um die Umstellung zu behalten.')
        } else this.meldung = null
      } catch (e) {
        this.hinweis(`Öffnen ging nicht: ${(e as Error).message}`, '', 'fehler')
      }
    })
  }

  async speichern(): Promise<boolean> {
    if (this.nurLesen) {
      this.hinweis('Dieses Projekt ist nur lesend geöffnet.', '«Speichern unter» wählen oder die App aktualisieren.', 'warnung')
      return false
    }
    if (!this.ort) return this.speichernUnter()
    return this.schreibeNach(this.ort)
  }

  async speichernUnter(): Promise<boolean> {
    try {
      const ort = await ordnerWaehlen('Ordner für das Projekt wählen (am besten ein leerer Ordner)')
      if (!ort) return false
      if ((await lesen(ort)) !== null && (!this.ort || ort.name !== this.ort.name)) {
        // Fremdes Projekt nicht stillschweigend überschreiben
        this.hinweis(`Im Ordner «${ort.name}» liegt schon ein Projekt.`, 'Überschreiben?', 'warnung', [
          { text: 'Überschreiben', tun: async () => { this.meldung = null; if (await this.schreibeNach(ort)) { this.ort = ort; this.nurLesen = false } } },
          { text: 'Abbrechen', tun: () => (this.meldung = null) },
        ])
        return false
      }
      if (!(await this.schreibeNach(ort))) return false
      this.ort = ort
      this.nurLesen = false
      return true
    } catch (e) {
      this.hinweis(`Speichern ging nicht: ${(e as Error).message}`, '', 'fehler')
      return false
    }
  }

  private async schreibeNach(ort: Ort): Promise<boolean> {
    try {
      // Modelle zuerst, damit projekt.json nie auf eine fehlende Datei zeigt
      for (const d of new Set(this.projekt.zelle.objekte.map((o) => o.datei))) {
        const b = d ? this.dateien.get(d) : undefined
        if (d && b && (ort !== this.ort || !(await lesenBinaer(ort, d).then((x) => x?.byteLength === b.byteLength).catch(() => false))))
          await schreibenBinaer(ort, d, b)
      }
      await schreiben(ort, inText(this.projekt))
      this.verlauf.alsGespeichertMarkieren()
      await sicherungLoeschen()
      this.hinweis(`Gespeichert in «${ort.name}/projekt.json».`)
      return true
    } catch (e) {
      this.hinweis(`Speichern ging nicht: ${(e as Error).message}`, 'Schreibrechte des Ordners prüfen.', 'fehler')
      return false
    }
  }

  // ---------- Bearbeiten ----------

  umbenennenProjekt(name: string) {
    const n = name.trim()
    if (n) this.verlauf.aendern('Projekt umbenennen', (p) => void (p.name = n))
  }

  punktSpeichern(q: number[]): string {
    const lage = lageAusMatrix(vorwaerts(q))
    const zweig = zweigVon(q)
    let name = ''
    this.verlauf.aendern('Punkt speichern', (p) => {
      name = neuerPunktName(p)
      p.punkte.push({ id: neueId('p', p), name, lage, zweig })
    })
    return name
  }

  punktUmbenennen(id: string, name: string) {
    const n = name.trim()
    if (!n) return
    this.verlauf.aendern('Punkt umbenennen', (p) => {
      const x = p.punkte.find((x) => x.id === id)
      if (x) x.name = n
    })
  }

  /** Werkzeug für das Programm montieren (Profil-ID) oder abnehmen (null). Nur der Mensch (Planung 12.5.1). */
  werkzeugSetzen(profilId: string | null) {
    const prof = profilId ? WERKZEUGPROFILE[profilId] : null
    const name = prof?.name ?? ''
    this.verlauf.aendern(profilId ? `Werkzeug montieren: ${name}` : 'Werkzeug abnehmen', (p) => {
      const a = p.aufgaben[0]
      if (!a) return
      if (!profilId) {
        delete a.werkzeug
        return
      }
      let w = p.werkzeuge.find((x) => x.profil === profilId)
      if (!w) {
        const tcp = prof?.tcp ?? { xyz: [0, 0, 0], rpy: [0, 0, 0] }
        w = { id: neueId('w', p), profil: profilId, name, tcp: { xyz: [tcp.xyz[0], tcp.xyz[1], tcp.xyz[2]], rpy: [tcp.rpy[0], tcp.rpy[1], tcp.rpy[2]] }, masse_kg: prof?.masse_kg ?? 0 }
        p.werkzeuge.push(w)
      }
      a.werkzeug = w.id
    })
  }

  punktLoeschen(id: string) {
    this.verlauf.aendern('Punkt löschen', (p) => void (p.punkte = p.punkte.filter((x) => x.id !== id)))
  }

  punktErsetzen(id: string, q: number[]) {
    const lage = lageAusMatrix(vorwaerts(q))
    const zweig = zweigVon(q)
    this.verlauf.aendern('Punkt neu setzen', (p) => {
      const x = p.punkte.find((x) => x.id === id)
      if (x) Object.assign(x, { lage, zweig })
    })
  }

  /** Stellung zum Anfahren oder Meldung, warum nicht. */
  stellungVon(id: string): number[] | null {
    const x = this.projekt.punkte.find((x) => x.id === id)
    if (!x) return null
    const r = stellungVonPunkt(this.projekt, x)
    if ('grund' in r) {
      this.hinweis(`«${x.name}» lässt sich nicht anfahren: ${r.grund}`, 'Punkt neu setzen oder löschen.', 'warnung')
      return null
    }
    return r.q
  }

  rueckgaengig() {
    const n = this.verlauf.rueckgaengig()
    this.hinweis(n ? `Rückgängig: ${n}.` : 'Nichts mehr rückgängig zu machen.', n ? 'Armbewegungen sind nicht rückgängig zu machen.' : '')
  }

  wiederholen() {
    const n = this.verlauf.wiederholen()
    this.hinweis(n ? `Wiederholt: ${n}.` : 'Nichts zu wiederholen.')
  }

  /** Bezug eines Punkts ändern; die Weltlage bleibt gleich (Planung 6.3). */
  punktBezug(id: string, bezug: string | undefined) {
    this.verlauf.aendern(bezug ? 'Punkt an Objekt binden' : 'Punkt vom Objekt lösen', (p) => {
      const x = p.punkte.find((x) => x.id === id)
      if (!x) return
      const w = weltLage(p, x)
      if (!w) return
      x.lage = lageIm(p, bezug, w)
      if (bezug) x.bezug = bezug
      else delete x.bezug
    })
  }

  punktLageSetzen(id: string, lage: { xyz: [number, number, number]; rpy: [number, number, number] }) {
    this.verlauf.aendern('Punkt verschieben', (p) => {
      const x = p.punkte.find((x) => x.id === id)
      if (x) x.lage = lage
    })
  }

  /**
   * Punkt auf einer Objektfläche (Planung 6.3, Weg 2): Werkzeug zeigt senkrecht hinein, Punkt wandert
   * mit dem Objekt. Zweig = erreichbarer Zweig, der der aktuellen Stellung am nächsten liegt.
   */
  punktAufFlaeche(objekt: string | null, welt: number[], normale: number[], q: number[]): string {
    const lage = lageAufFlaeche(welt, normale)
    const z = zweigFuer(lage, q)
    let name = ''
    let id = ''
    this.verlauf.aendern('Punkt auf Objekt setzen', (p) => {
      const o = objekt ? p.zelle.objekte.find((x) => x.id === objekt) : undefined
      const bezug = o && o.typ !== 'tisch' ? o.id : undefined
      name = o && o.typ !== 'tisch' ? `${o.name ?? 'Objekt'} oben` : neuerPunktName(p)
      if (p.punkte.some((x) => x.name === name)) name = `${name} ${p.punkte.length + 1}`
      id = neueId('p', p)
      p.punkte.push({ id, name, lage: lageIm(p, bezug, lage), zweig: z?.zweig ?? zweigVon(q), ...(bezug ? { bezug } : {}) })
    })
    this.auswahl = id
    if (!z) this.hinweis(`«${name}» liegt so, dass der Arm ihn nicht erreicht.`, 'Punkt näher an den Arm legen oder Objekt verschieben.', 'warnung')
    else this.hinweis(`«${name}» gesetzt: Werkzeug zeigt senkrecht in die Fläche.`, 'Verschiebt man das Objekt, wandert der Punkt mit.')
    return id
  }

  // ---------- Programm (Schritt «Programmieren») ----------

  /** Liste, die den Schritt enthält, und seine Stelle darin. */
  private finde(liste: SchrittT[], id: string): { liste: SchrittT[]; i: number; eltern: SchrittT[] | null; elternI: number } | null {
    const suche = (l: SchrittT[], eltern: SchrittT[] | null, elternI: number): ReturnType<Projektsteuerung['finde']> => {
      for (let i = 0; i < l.length; i++) {
        if (l[i].id === id) return { liste: l, i, eltern, elternI }
        const s = l[i]
        if (s.typ === 'wiederholen') {
          const r = suche(s.schritte, l, i)
          if (r) return r
        }
      }
      return null
    }
    return suche(liste, null, -1)
  }

  /** Neuer Schritt nach dem gewählten (Planung 6.4); in einen gewählten Wiederholen-Block hinein. */
  schrittHinzu(typ: SchrittT['typ']) {
    const auswahl = this.auswahl
    let neu = ''
    this.verlauf.aendern('Schritt hinzufügen', (p) => {
      const prog = p.aufgaben[0]
      const id = neueId('s', p)
      const pk = p.punkte
      const letzterPunkt = pk.at(-1)?.id ?? ''
      const s: SchrittT =
        typ === 'fahren' ? { id, typ, ziel: auswahl && pk.some((x) => x.id === auswahl) ? auswahl : letzterPunkt, art: 'ptp', tempo: 'normal' }
        : typ === 'pickplace' ? { id, typ, aufnahme: pk.at(-2)?.id ?? letzterPunkt, ablage: letzterPunkt, anfahrhoehe_mm: 50, tempo: 'normal' }
        : typ === 'greifer' ? { id, typ, aktion: 'schliessen' }
        : typ === 'warten' ? { id, typ, s: 1 }
        : typ === 'werkzeug' ? { id, typ, aktion: 'aufnehmen', platz: auswahl && pk.some((x) => x.id === auswahl) ? auswahl : letzterPunkt, profil: 'gabelgreifer' }
        : { id, typ, anzahl: 3, schritte: [] }
      const f = auswahl ? this.finde(prog.schritte, auswahl) : null
      if (f && f.liste[f.i].typ === 'wiederholen') (f.liste[f.i] as Extract<SchrittT, { typ: 'wiederholen' }>).schritte.push(s)
      else if (f) f.liste.splice(f.i + 1, 0, s)
      else prog.schritte.push(s)
      neu = id
    })
    this.auswahl = neu
  }

  schrittAendern(id: string, was: string, fn: (s: SchrittT) => void) {
    this.verlauf.aendern(was, (p) => {
      const f = this.finde(p.aufgaben[0].schritte, id)
      if (f) fn(f.liste[f.i])
    })
  }

  schrittLoeschen(id: string) {
    this.verlauf.aendern('Schritt löschen', (p) => {
      const f = this.finde(p.aufgaben[0].schritte, id)
      if (f) f.liste.splice(f.i, 1)
    })
    if (this.auswahl === id) this.auswahl = null
  }

  schrittVerdoppeln(id: string) {
    let neu = ''
    this.verlauf.aendern('Schritt verdoppeln', (p) => {
      const f = this.finde(p.aufgaben[0].schritte, id)
      if (!f) return
      const vergeben = new Set<string>()
      const frisch = () => {
        let i: string
        do i = neueId('s', p)
        while (vergeben.has(i))
        vergeben.add(i)
        return i
      }
      const neueIds = (s: SchrittT): SchrittT => {
        const k = { ...structuredClone(s), id: frisch() } as SchrittT
        if (k.typ === 'wiederholen') k.schritte = k.schritte.map(neueIds)
        return k
      }
      const k = neueIds(f.liste[f.i])
      f.liste.splice(f.i + 1, 0, k)
      neu = k.id
    })
    if (neu) this.auswahl = neu
  }

  /**
   * Schritt um eins nach oben/unten. Am Rand eines Blocks springt er hinaus; trifft er auf einen
   * Wiederholen-Block, geht er hinein (wie Ziehen, aber mit Tastatur: Alt+↑/↓).
   */
  schrittVerschieben(id: string, richtung: -1 | 1) {
    this.verlauf.aendern(richtung < 0 ? 'Schritt nach oben' : 'Schritt nach unten', (p) => {
      const prog = p.aufgaben[0].schritte
      const f = this.finde(prog, id)
      if (!f) return
      const [s] = f.liste.splice(f.i, 1)
      const ziel = f.i + richtung
      if (ziel < 0 || ziel > f.liste.length) {
        // aus dem Block hinaus
        if (!f.eltern) return void f.liste.splice(f.i, 0, s)
        f.eltern.splice(f.elternI + (richtung > 0 ? 1 : 0), 0, s)
        return
      }
      const nachbar = richtung < 0 ? f.liste[ziel] : f.liste[f.i]
      if (nachbar && nachbar.typ === 'wiederholen' && s.typ !== 'wiederholen') {
        if (richtung < 0) nachbar.schritte.push(s)
        else nachbar.schritte.unshift(s)
        return
      }
      f.liste.splice(ziel, 0, s)
    })
  }

  // ---------- Zelle (Schritt «Aufbauen») ----------

  objektHinzu(typ: Exclude<ObjektTyp, 'modell'>) {
    let id = ''
    this.verlauf.aendern(`${typ === 'tisch' ? 'Tisch' : typ === 'box' ? 'Box' : typ === 'palette' ? 'Palette' : 'Zylinder'} hinzufügen`, (p) => {
      const o = neuesObjekt(p, typ)
      id = o.id
      p.zelle.objekte.push(o)
    })
    this.auswahl = id
  }

  zoneHinzu() {
    let id = ''
    this.verlauf.aendern('Schutzzone hinzufügen', (p) => {
      const z = neueZone(p)
      id = z.id
      p.zelle.zonen.push(z)
    })
    this.auswahl = id
  }

  /** Objekt ändern (ein Eintrag im Rückgängig-Verlauf). */
  objektAendern(id: string, was: string, fn: (o: ObjektT) => void) {
    this.verlauf.aendern(was, (p) => {
      const o = p.zelle.objekte.find((x) => x.id === id)
      if (o) fn(o)
    })
  }

  zoneAendern(id: string, was: string, fn: (z: ZoneT) => void) {
    this.verlauf.aendern(was, (p) => {
      const z = p.zelle.zonen.find((x) => x.id === id)
      if (z) fn(z)
    })
  }

  entfernen(id: string) {
    if (id.startsWith('s_')) return this.schrittLoeschen(id)
    if (id.startsWith('p_')) return this.punktLoeschen(id)
    const name = this.projekt.zelle.objekte.find((o) => o.id === id)?.name ?? 'Schutzzone'
    this.verlauf.aendern(`«${name}» löschen`, (p) => {
      p.zelle.objekte = p.zelle.objekte.filter((o) => o.id !== id)
      p.zelle.zonen = p.zelle.zonen.filter((z) => z.id !== id)
    })
    if (this.auswahl === id) this.auswahl = null
  }

  duplizieren(id: string) {
    let neu = ''
    this.verlauf.aendern('Duplizieren', (p) => {
      const o = p.zelle.objekte.find((x) => x.id === id)
      if (o) {
        const { id: _alt, ...rest } = structuredClone($state.snapshot(o)) as ObjektT
        const k = neuesObjekt(p, o.typ, { ...rest, name: o.name?.replace(/\s\d+$/, '') })
        k.lage.xyz = [o.lage.xyz[0] + 20, o.lage.xyz[1] + 20, o.lage.xyz[2]]
        neu = k.id
        p.zelle.objekte.push(k)
      }
      const z = p.zelle.zonen.find((x) => x.id === id)
      if (z) {
        const k = { ...structuredClone(z), id: neueId('z', p) }
        k.box = [[z.box[0][0] + 20, z.box[0][1] + 20, z.box[0][2]], [z.box[1][0] + 20, z.box[1][1] + 20, z.box[1][2]]]
        neu = k.id
        p.zelle.zonen.push(k)
      }
    })
    if (neu) this.auswahl = neu
  }

  /** STL importieren (Planung 6.1): Einheit raten, im Zweifel nachfragen. */
  async modellImportieren(datei: File) {
    if (!/\.stl$/i.test(datei.name)) {
      return this.hinweis(`«${datei.name}» ist keine STL-Datei.`, 'In v0.1 gehen nur STL-Dateien; OBJ und STEP folgen.', 'warnung')
    }
    const daten = await datei.arrayBuffer()
    let info: { ausdehnung: number; masse: [number, number, number]; dreiecke: number }
    try {
      info = stlGeometrie(daten)
    } catch {
      return this.hinweis(`«${datei.name}» liess sich nicht lesen.`, 'Datei im CAD-Programm neu als STL exportieren.', 'fehler')
    }
    const geraten = einheitRaten(info.ausdehnung)
    let id = ''
    this.verlauf.aendern('Modell importieren', (p) => {
      const pfad = modellPfad(p, datei.name)
      this.dateien.set(pfad, daten)
      this.modellInfo.set(pfad, info)
      const o = neuesObjekt(p, 'modell', { name: datei.name.replace(/\.[^.]+$/, ''), datei: pfad, skala: geraten.skala })
      id = o.id
      p.zelle.objekte.push(o)
    })
    this.auswahl = id
    const mm = (s: number) => zahlText(info.ausdehnung * s)
    const setze = (s: number) => () => {
      this.objektAendern(id, 'Einheit des Modells', (o) => void (o.skala = s))
      this.meldung = null
    }
    if (!geraten.sicher) {
      this.hinweis(
        `«${datei.name}» ist in der Datei ${zahlText(info.ausdehnung, 3)} Einheiten gross. Angenommen: ${geraten.einheit}, also ${mm(geraten.skala)} mm.`,
        'Stimmt die Einheit?',
        'hinweis',
        [
          { text: `${mm(1)} mm (Millimeter)`, tun: setze(1) },
          { text: `${mm(10)} mm (Zentimeter)`, tun: setze(10) },
          { text: `${mm(1000)} mm (Meter)`, tun: setze(1000) },
        ],
      )
    } else if (info.dreiecke > 200_000) {
      this.hinweis(`«${datei.name}» hat ${zahlText(info.dreiecke, 0)} Dreiecke; das macht die Ansicht langsam.`, 'Im CAD-Programm gröber exportieren (Vereinfachen folgt in einer späteren Version).', 'warnung')
    } else this.hinweis(`«${datei.name}» importiert, ${mm(geraten.skala)} mm gross.`, 'Mit den Griffen an die richtige Stelle schieben.')
  }

  // ---------- Wiederherstellung ----------

  /** Beim Neuladen des Fensters (z. B. Entwicklungsmodus): Projekt synchron in die Sitzung schreiben. */
  merkeFuerNeuladen() {
    try {
      sessionStorage.setItem(NEULADEN, JSON.stringify({ text: inText(this.projekt), ungespeichert: this.verlauf.geaendert }))
    } catch {
      /* zu gross oder gesperrt: dann bleibt die normale Wiederherstellung */
    }
  }

  async starteAutospeichern() {
    // Nur neu geladen (gleiche Sitzung): Projekt ohne Rückfrage zurückholen
    const nl = sessionStorage.getItem(NEULADEN)
    sessionStorage.removeItem(NEULADEN)
    if (nl) {
      const { text, ungespeichert } = JSON.parse(nl) as { text: string; ungespeichert: boolean }
      const r = ausText(text)
      if (r.ok) this.verlauf.ersetze(r.projekt, ungespeichert)
      this.sicherungTakt = window.setInterval(() => void this.sichern(), 60_000)
      return
    }
    const s = await sicherungLesen()
    if (s) {
      const r = ausText(s.text)
      if (r.ok) {
        const zeit = new Date(s.zeit).toLocaleString('de-CH', { dateStyle: 'short', timeStyle: 'short' })
        this.hinweis(`Es gibt eine automatische Sicherung von «${r.projekt.name}» vom ${zeit}, die nicht gespeichert wurde.`, 'Wiederherstellen?', 'hinweis', [
          { text: 'Wiederherstellen', tun: () => { this.verlauf.ersetze(r.projekt, true); this.ort = null; this.hinweis('Sicherung wiederhergestellt.', 'Mit «Speichern unter» in einen Ordner schreiben.') } },
          { text: 'Verwerfen', tun: async () => { await sicherungLoeschen(); this.meldung = null } },
        ])
      }
    }
    this.sicherungTakt = window.setInterval(() => void this.sichern(), 60_000)
  }

  async sichern() {
    if (!this.verlauf.geaendert) return
    await sicherungSchreiben({ zeit: new Date().toISOString(), ort: this.ort?.name ?? null, text: inText(this.projekt) }).catch(() => {})
  }

  stoppeAutospeichern() {
    clearInterval(this.sicherungTakt)
  }
}
