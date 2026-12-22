/**
 * Einstellungen der Oberfläche, die über Neustarts bleiben (Planung 4.4, 8.3, 13a):
 * Darstellung (System, hell, dunkel) und Detailstufe (einfach, erweitert).
 */
export type Darstellung = 'system' | 'hell' | 'dunkel'
export type Stufe = 'einfach' | 'erweitert'

const lies = <T extends string>(k: string, erlaubt: readonly T[], sonst: T): T => {
  const w = localStorage.getItem(k) as T | null
  return w && erlaubt.includes(w) ? w : sonst
}
const system = window.matchMedia('(prefers-color-scheme: dark)')

class Einstellungen {
  darstellung = $state<Darstellung>(lies('darstellung', ['system', 'hell', 'dunkel'], 'system'))
  stufe = $state<Stufe>(lies('stufe', ['einfach', 'erweitert'], 'erweitert'))
  private systemDunkel = $state(system.matches)
  readonly dunkel = $derived(this.darstellung === 'system' ? this.systemDunkel : this.darstellung === 'dunkel')
  readonly erweitert = $derived(this.stufe === 'erweitert')

  constructor() {
    system.addEventListener('change', (e) => {
      this.systemDunkel = e.matches
      this.anwenden()
    })
    this.anwenden()
  }
  /** Farben in CSS über data-thema (ui/tokens.css) */
  private anwenden() {
    document.documentElement.dataset.thema = this.dunkel ? 'dunkel' : 'hell'
  }
  setzeDarstellung(d: Darstellung) {
    this.darstellung = d
    localStorage.setItem('darstellung', d)
    this.anwenden()
  }
  setzeStufe(s: Stufe) {
    this.stufe = s
    localStorage.setItem('stufe', s)
  }
}

export const einstellungen = new Einstellungen()
