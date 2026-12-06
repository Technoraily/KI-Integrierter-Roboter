// Kurztexte der Schritte für Liste, Zeitleiste und Eigenschaften (Planung 6.4).
import type { ProjektT, SchrittT } from '../../core/project/schema'
import { zahlText } from '../../ui/zahl'
import { WERKZEUGPROFILE } from '../../core/robot/werkzeuge'

export const SCHRITT_NAME: Record<SchrittT['typ'], string> = {
  fahren: 'Fahren',
  pickplace: 'Pick&Place',
  greifer: 'Greifer',
  warten: 'Warten',
  wiederholen: 'Wiederholen',
  werkzeug: 'Werkzeug',
}

export function schrittText(s: SchrittT, p: ProjektT): string {
  const name = (id: string) => p.punkte.find((x) => x.id === id)?.name ?? '?'
  switch (s.typ) {
    case 'fahren':
      return `${s.art === 'linear' ? 'Gerade' : 'Fahren'} zu «${name(s.ziel)}»`
    case 'pickplace':
      return `«${name(s.aufnahme)}» → «${name(s.ablage)}»`
    case 'greifer':
      return s.aktion === 'schliessen' ? 'Greifer schliessen' : 'Greifer öffnen'
    case 'warten':
      return `${zahlText(s.s)} s warten`
    case 'wiederholen':
      return `Wiederholen × ${s.anzahl}`
    case 'werkzeug':
      return `${WERKZEUGPROFILE[s.profil]?.name ?? s.profil} ${s.aktion === 'aufnehmen' ? 'aufnehmen' : 'ablegen'} («${name(s.platz)}»)`
  }
}

export const symbolVon = (s: SchrittT) => (s.typ === 'fahren' && s.art === 'linear' ? 'linear' : s.typ)

export const sekunden = (v: number | undefined) => (v === undefined ? '' : `${zahlText(v)} s`)
