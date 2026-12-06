/**
 * Projektsteuerung (M3): neu, öffnen, speichern, Punkte, Rückgängig, Autospeichern.
 * Speichern schreibt nur auf Befehl (Strg+S), Autospeichern alle 60 s nur in die Wiederherstellung (Planung 6.6).
 */
import { Verlauf } from '../../core/history/verlauf.svelte'
import { ausText, inText } from '../../core/project/datei'
import { lageAusMatrix, neueId, neuerPunktName, stellungFuer, zweigVon } from '../../core/project/punkte'
import { leeresProjekt, type ProjektT } from '../../core/project/schema'
import {
  lesen, ordnerWaehlen, schreiben, sicherungLesen, sicherungLoeschen, sicherungSchreiben, type Ort,
} from '../../core/project/speicher'
import { vorwaerts } from '../../core/kinematics/kinematik'
import { profil } from '../../core/robot/profil'
import type { Meldung } from '../../core/jog/jog'

export class Projektsteuerung {
  verlauf = new Verlauf()
  ort = $state<Ort | null>(null)
  nurLesen = $state(false)
  meldung = $state<Meldung | null>(null)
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
    this.wennFrei('Neues Projekt anlegen', () => {
      this.verlauf.ersetze(leeresProjekt('Neues Projekt', profil.id))
      this.ort = null
      this.nurLesen = false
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
    const r = stellungFuer(x.lage, x.zweig)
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

  // ---------- Wiederherstellung ----------

  async starteAutospeichern() {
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
