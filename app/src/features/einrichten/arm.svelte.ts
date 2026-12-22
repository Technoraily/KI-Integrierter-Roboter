/**
 * Verbindung zum echten Arm (Planung 7.3, 12; Stand: Achstest J1). Gefahren, begrenzt und überwacht wird im
 * Rust-Kern (src-tauri/src/arm). Hier: Befehle schicken, Status anzeigen, alle 50 ms ein Lebenszeichen.
 */
import { invoke } from '@tauri-apps/api/core'
import { listen } from '@tauri-apps/api/event'
import { istTauri } from '../../core/project/speicher'
import type { Meldung } from '../../core/jog/jog'

/** Programm am Arm; `zeit` und `dauer` in s am Gerät */
export interface Lauf {
  phase: 'anfahrt' | 'laeuft' | 'pause' | 'messen' | 'fertig' | 'abgebrochen'
  zeit: number
  dauer: number
  folge_max: number
  abweichung: number | null
}
export interface ArmStatus {
  phase: 'getrennt' | 'verbindet' | 'bereit' | 'stumm' | 'nothalt'
  simulation: boolean
  port: string
  taetigkeit: 'halten' | 'fahren' | 'referenz' | 'pruefung' | 'programm' | null
  winkel: number | null
  referenziert: boolean
  /** Anschlagschutz an: Grenzen und Halt bei Widerspruch zum Endschalter */
  schutz: boolean
  grenze: number
  tempo_max: number
  schalter: boolean
  stift: string
  umgekehrt: boolean
  halbmond: number
  meldung: Meldung | null
  pruefung: { runde: number; runden: number; abweichung: number | null } | null
  lauf: Lauf | null
}
export interface Anschluss {
  port: string
  titel: string
  arduino: boolean
}

const GETRENNT: ArmStatus = {
  phase: 'getrennt', simulation: false, port: '', taetigkeit: null, winkel: null, referenziert: false, schutz: true, grenze: 10,
  tempo_max: 3, schalter: false, stift: 'X', umgekehrt: false, halbmond: 0, meldung: null, pruefung: null, lauf: null,
}
export const SIMULATION = 'simulation'

export class ArmVerbindung {
  status = $state.raw<ArmStatus>(GETRENNT)
  anschluesse = $state.raw<Anschluss[]>([])
  protokoll = $state.raw<string[]>([])
  /** Meldung der Oberfläche selbst, z. B. wenn der Anschluss belegt ist */
  private eigene = $state.raw<Meldung | null>(null)
  private weggeklickt = $state('')
  readonly verfuegbar = istTauri()
  readonly verbunden = $derived(this.status.phase !== 'getrennt')
  readonly faehrt = $derived(this.status.taetigkeit !== null)
  readonly meldung = $derived.by(() => {
    const m = this.eigene ?? this.status.meldung
    return m && JSON.stringify(m) !== this.weggeklickt ? m : null
  })
  private haelt = false

  /** Beim Start der App: Ereignisse abonnieren. Nach einem Neuladen lebt die Verbindung im Kern weiter. */
  async starten(): Promise<() => void> {
    if (!this.verfuegbar) return () => {}
    const weg = await Promise.all([
      listen<ArmStatus>('arm-status', (e) => this.uebernehme(e.payload)),
      listen<string>('arm-protokoll', (e) => (this.protokoll = [...this.protokoll.slice(-299), e.payload])),
    ])
    this.uebernehme(await invoke<ArmStatus>('arm_status'))
    await this.suche()
    const takt = setInterval(() => {
      if (this.verbunden) this.befehl({ art: 'lebt', halten: this.haelt })
    }, 50)
    return () => {
      clearInterval(takt)
      weg.forEach((w) => w())
    }
  }

  private uebernehme(s: ArmStatus) {
    if (!s.meldung) this.weggeklickt = ''
    this.status = s
  }

  async suche() {
    if (this.verfuegbar) this.anschluesse = await invoke<Anschluss[]>('arm_ports')
  }

  async verbinden(port: string) {
    this.eigene = null
    this.weggeklickt = ''
    this.protokoll = []
    try {
      await invoke('arm_verbinden', { port })
    } catch (x) {
      this.eigene = { art: 'fehler', was: String(x), tun: 'Danach nochmals «Verbinden».' }
    }
  }

  befehl(b: { art: string; [k: string]: unknown }) {
    if (this.verfuegbar) void invoke('arm_befehl', { befehl: b })
  }

  halten(richtung: 1 | -1, tempo: number) {
    this.haelt = true
    this.befehl({ art: 'halten', richtung, tempo })
  }
  /** Sanft bremsen, die Stellung bleibt gültig. */
  halt() {
    this.haelt = false
    if (this.verbunden) this.befehl({ art: 'halt' })
  }
  notHalt() {
    this.haelt = false
    this.befehl({ art: 'not_halt' })
  }
  meldungWeg() {
    this.weggeklickt = JSON.stringify(this.eigene ?? this.status.meldung)
    this.eigene = null
  }
}
