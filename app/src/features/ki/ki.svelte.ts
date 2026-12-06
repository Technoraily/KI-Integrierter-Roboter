/**
 * KI-Schnittstelle in der Oberfläche (Planung 12.5.2): nimmt Aufrufe vom Rust-Kern («mcp-aufruf»),
 * arbeitet sie der Reihe nach ab (Promise-Kette, keine Zeitgeber) und antwortet mit «mcp_antwort».
 * Geändert wird nur über die Projektsteuerung, mit Rückgängig-Eintrag «KI: …».
 * Ein/Aus bleibt über einen Neustart erhalten (localStorage), standardmässig aus.
 */
import { invoke } from '@tauri-apps/api/core'
import { listen } from '@tauri-apps/api/event'
import { istAendernd, kiAufruf } from '../../core/mcp/ausfuehren'
import { istTauri } from '../../core/project/speicher'
import type { Projektsteuerung } from '../projekt/projekt.svelte'

interface Aufruf {
  kennung: number
  werkzeug: string
  eingabe: unknown
  frist_ms: number
  client: string
}
export interface KiStatus {
  an: boolean
  port: number | null
  port_gewechselt: boolean
  verbunden: boolean
  aufrufe: number
}
export interface Protokolleintrag {
  zeit: Date
  client: string
  werkzeug: string
  ok: boolean
  kurz: string
}

const SPEICHER = 'roboterstudio.ki-an'

export class KiSchnittstelle {
  status = $state<KiStatus>({ an: false, port: null, port_gewechselt: false, verbunden: false, aufrufe: 0 })
  protokoll = $state<Protokolleintrag[]>([])
  fehler = $state<string | null>(null)
  readonly verfuegbar = istTauri()
  private kette: Promise<void> = Promise.resolve()

  constructor(
    private projekt: Projektsteuerung,
    private arm: {
      q: () => number[]
      setzen: (q: number[]) => void
      /** Mensch arbeitet gerade (Griff ziehen, Arm fährt): Ändern wartet */
      beschaeftigt: () => boolean
      /** Schritt «Ausführen» aktiv oder echter Arm verbunden */
      nurLesen: () => boolean
      masse: (datei: string) => [number, number, number] | undefined
    },
  ) {}

  /** Beim Start: Ereignisse abonnieren, bereit melden, gespeicherten Zustand wiederherstellen. */
  async starten(): Promise<() => void> {
    if (!this.verfuegbar) return () => {}
    // Nur die zuletzt gestartete Oberfläche antwortet (nach einem Neuladen im Entwicklungsmodus kann eine
    // alte Kopie noch zuhören und sonst mit einem veralteten Projekt antworten).
    const g = globalThis as { __kiGeneration?: number }
    const generation = (g.__kiGeneration = (g.__kiGeneration ?? 0) + 1)
    const weg1 = await listen<Aufruf>('mcp-aufruf', (e) => {
      if (g.__kiGeneration !== generation) return
      const empfangen = performance.now()
      this.kette = this.kette.then(() => this.bearbeite(e.payload, empfangen))
    })
    const weg2 = await listen<KiStatus>('mcp-status', (e) => (this.status = e.payload))
    await invoke('mcp_bereit')
    this.status = await invoke<KiStatus>('mcp_status')
    if (localStorage.getItem(SPEICHER) === 'an' && !this.status.an) await this.schalten(true)
    return () => {
      weg1()
      weg2()
    }
  }

  async schalten(an: boolean) {
    if (!this.verfuegbar) return
    try {
      this.status = await invoke<KiStatus>('mcp_einschalten', { an })
      localStorage.setItem(SPEICHER, an ? 'an' : 'aus')
      this.fehler = null
    } catch (x) {
      this.fehler = String(x)
    }
  }

  async neuerSchluessel() {
    if (!this.verfuegbar) return
    this.status = await invoke<KiStatus>('mcp_neuer_schluessel')
  }

  private async bearbeite(a: Aufruf, empfangen: number) {
    let ok = false
    let text = ''
    try {
      // Mensch arbeitet gerade: Ändern wartet bis zu 5 s (12.5.2)
      if (istAendernd(a.werkzeug)) {
        const bis = performance.now() + 5000
        while (this.arm.beschaeftigt() && performance.now() < bis) await new Promise((r) => setTimeout(r, 50))
        if (this.arm.beschaeftigt()) throw new Error('Die App wartet auf den Menschen (er bewegt gerade den Arm). Bitte gleich nochmals.')
      }
      // abgelaufene Aufrufe verwerfen: der Kern hat schon «Zustand unklar» geantwortet
      if (performance.now() - empfangen > a.frist_ms) return
      const v = this.projekt.verlauf
      const r = kiAufruf(a.werkzeug, a.eingabe, {
        projekt: v.projekt,
        stand: () => `${v.projektId}:${v.revision}`,
        nurLesen: this.projekt.nurLesen,
        // unmittelbar vor dem Ausführen nochmals prüfen (12.5.1 Punkt 2)
        armVerbunden: this.arm.nurLesen(),
        q: this.arm.q(),
        aendern: (titel, fn) => v.aendern(titel, fn),
        armSetzen: (q) => this.arm.setzen(q),
        oben: () => v.naechstesZurueck,
        rueckgaengig: () => this.projekt.rueckgaengig(),
        masse: this.arm.masse,
      })
      ok = r.ok
      text = r.text
    } catch (x) {
      text = x instanceof Error ? x.message : String(x)
    }
    this.protokoll = [{ zeit: new Date(), client: a.client, werkzeug: a.werkzeug, ok, kurz: ok ? 'ok' : text.slice(0, 120) }, ...this.protokoll].slice(0, 200)
    await invoke('mcp_antwort', { kennung: a.kennung, ok, text })
  }
}
