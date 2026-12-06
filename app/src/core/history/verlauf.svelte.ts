/**
 * Rückgängig/Wiederholen für jede Änderung am Projekt (Planung 6.6, 9: «Kein Rückgängig» ist ein
 * bekannter Mangel von Pendant-Software). Befehlsmuster: jeder Befehl kann ausführen und zurücknehmen.
 * Umsetzung über Zustandsbilder des Projekts: einfach und sicher, weil Projekte klein sind.
 * Echte Armbewegungen sind kein Teil des Projekts und darum nicht rückgängig zu machen.
 */
import { leeresProjekt, type ProjektT } from '../project/schema'

export interface Befehl {
  name: string
  ausfuehren(): void
  zuruecknehmen(): void
}

const kopie = <T>(x: T): T => structuredClone($state.snapshot(x)) as T

const neueProjektId = () => Math.random().toString(36).slice(2, 10)

export class Verlauf {
  projekt = $state<ProjektT>(leeresProjekt())
  /** Stand für die KI-Schnittstelle (Planung 12.5.2): zufällige ID je geöffnetem Projekt, Revision je Änderung */
  projektId = $state(neueProjektId())
  revision = $state(0)
  private zurueck = $state<Befehl[]>([])
  private vor = $state<Befehl[]>([])
  /** Stand beim letzten Speichern: Länge des Stapels und der letzte Befehl darauf */
  private gespeichert = $state<{ tiefe: number; oben: Befehl | null }>({ tiefe: 0, oben: null })

  kannZurueck = $derived(this.zurueck.length > 0)
  kannVor = $derived(this.vor.length > 0)
  naechstesZurueck = $derived(this.zurueck.at(-1)?.name ?? null)
  naechstesVor = $derived(this.vor.at(-1)?.name ?? null)
  geaendert = $derived(this.zurueck.length !== this.gespeichert.tiefe || (this.zurueck.at(-1) ?? null) !== this.gespeichert.oben)

  /** Eine Änderung am Projekt als rückgängig machbarer Befehl. */
  aendern(name: string, aenderung: (p: ProjektT) => void) {
    const vorher = kopie(this.projekt)
    const arbeit = kopie(this.projekt)
    aenderung(arbeit)
    // nochmals kopieren: die Änderung kann fremde Objekte eingefügt haben, die sich später ändern
    const nachher = kopie(arbeit)
    if (JSON.stringify(vorher) === JSON.stringify(nachher)) return // nichts geändert, kein Eintrag
    const b: Befehl = {
      name,
      ausfuehren: () => (this.projekt = kopie(nachher)),
      zuruecknehmen: () => (this.projekt = kopie(vorher)),
    }
    b.ausfuehren()
    this.zurueck.push(b)
    this.vor = []
    this.revision++
  }

  rueckgaengig(): string | null {
    const b = this.zurueck.pop()
    if (!b) return null
    b.zuruecknehmen()
    this.vor.push(b)
    this.revision++
    return b.name
  }

  wiederholen(): string | null {
    const b = this.vor.pop()
    if (!b) return null
    b.ausfuehren()
    this.zurueck.push(b)
    this.revision++
    return b.name
  }

  /** Neues oder geöffnetes Projekt: Verlauf beginnt leer. ungespeichert = z. B. aus der Wiederherstellung. */
  ersetze(p: ProjektT, ungespeichert = false) {
    this.projekt = kopie(p)
    this.projektId = neueProjektId()
    this.revision = 0
    this.zurueck = []
    this.vor = []
    if (ungespeichert) this.gespeichert = { tiefe: -1, oben: null }
    else this.alsGespeichertMarkieren()
  }

  alsGespeichertMarkieren() {
    this.gespeichert = { tiefe: this.zurueck.length, oben: this.zurueck.at(-1) ?? null }
  }
}
