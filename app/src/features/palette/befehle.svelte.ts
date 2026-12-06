/**
 * Alle Befehle der App an einem Ort (Planung 6.6): die Befehlspalette (Strg+K) zeigt sie mit
 * Tastenkürzel, damit man die Kürzel nebenbei lernt. Teile der App melden ihre Befehle hier an.
 */
export interface AppBefehl {
  id: string
  titel: string
  gruppe: string
  /** Anzeige und Auslöser, z. B. «Strg+S», «Strg+Umschalt+Z», «1» */
  kuerzel?: string
  ausfuehren: () => void
  /** false = gerade nicht möglich (grau, mit Grund) */
  moeglich?: () => boolean
}

class Befehle {
  liste = $state<AppBefehl[]>([])

  anmelden(neu: AppBefehl[]): () => void {
    this.liste = [...this.liste.filter((b) => !neu.some((n) => n.id === b.id)), ...neu]
    return () => (this.liste = this.liste.filter((b) => !neu.includes(b)))
  }
}

export const befehle = new Befehle()

/** Tastenkombination eines Ereignisses in der Schreibweise der Kürzel. */
export function kombination(e: KeyboardEvent): string {
  const taste = e.key.length === 1 ? e.key.toUpperCase() : e.key
  return `${e.ctrlKey || e.metaKey ? 'Strg+' : ''}${e.shiftKey && e.key.length > 1 ? 'Umschalt+' : e.shiftKey && /[A-Z]/i.test(e.key) ? 'Umschalt+' : ''}${e.altKey ? 'Alt+' : ''}${taste}`
}

/** Einfache Suche: alle Wörter der Eingabe müssen im Titel, in der Gruppe oder im Kürzel vorkommen. */
export function suche(liste: AppBefehl[], eingabe: string): AppBefehl[] {
  const woerter = eingabe.toLowerCase().split(/\s+/).filter(Boolean)
  if (!woerter.length) return liste
  return liste.filter((b) => {
    const text = `${b.titel} ${b.gruppe} ${b.kuerzel ?? ''}`.toLowerCase()
    return woerter.every((w) => text.includes(w))
  })
}
