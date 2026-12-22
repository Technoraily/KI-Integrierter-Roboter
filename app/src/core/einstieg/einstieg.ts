/**
 * Einstieg (Planung 13a, M8): Beispielprojekt «Erste Schritte» und die geführte erste Aufgabe.
 * Die Aufgabe liest nur den Stand des Projekts; abgehakt wird, was wirklich getan ist.
 */
import { leeresProjekt, type ProjektT, type SchrittT } from '../project/schema'
import { alleSchritte } from '../project/punkte'
import { neuesObjekt } from '../zelle/zelle'

export function beispielProjekt(): ProjektT {
  const p = leeresProjekt('Erste Schritte')
  const wuerfel = neuesObjekt(p, 'box', { groesse: [30, 30, 30], farbe: '#c22f2a' })
  wuerfel.name = 'Würfel'
  wuerfel.lage.xyz = [280, 0, 0]
  p.zelle.objekte.push(wuerfel)
  const ablage = neuesObjekt(p, 'box', { groesse: [100, 80, 10] })
  ablage.name = 'Ablage'
  ablage.lage.xyz = [200, 180, 0]
  p.zelle.objekte.push(ablage)
  return p
}

export interface Stand {
  projekt: ProjektT
  /** Arm im 3D-Bild wurde bewegt */
  bewegt: boolean
  /** Schritt «Simulieren» offen und Programm ohne Fehler */
  simuliert: boolean
  /** ein Programm lief im Schritt «Ausführen» bis zum Ende */
  ausgefuehrt: boolean
}

export interface Aufgabe {
  id: string
  titel: string
  wie: string
  /** Schritt der Schrittleiste (0 = Einrichten), Reiter im Schritt «Programmieren» */
  schritt: number
  reiter?: 'schritte' | 'punkte'
  erledigt: (s: Stand) => boolean
}

/** Punkte, die auf einem Objekt sitzen, je Objekt gezählt */
const objekteMitPunkt = (p: ProjektT) => new Set(p.punkte.flatMap((x) => (x.bezug && p.zelle.objekte.some((o) => o.id === x.bezug) ? [x.bezug] : [])))

export const AUFGABEN: Aufgabe[] = [
  { id: 'bewegen', titel: 'Arm bewegen', wie: 'Bei «Bewegen» eine Pfeiltaste gedrückt halten. Loslassen hält an.', schritt: 2, erledigt: (s) => s.bewegt },
  {
    id: 'punkte', titel: 'Zwei Punkte setzen', schritt: 2, reiter: 'punkte',
    wie: '«Punkt auf Objekt setzen» wählen und oben auf den roten Würfel klicken. Dann dasselbe auf der grauen Ablage.',
    erledigt: (s) => objekteMitPunkt(s.projekt).size >= 2,
  },
  {
    id: 'pickplace', titel: 'Pick&Place anlegen', schritt: 2, reiter: 'schritte',
    wie: 'Unten «Pick&Place» hinzufügen. Aufnahme ist der Würfel, Ablage die graue Platte.',
    erledigt: (s) => {
      const da = new Set(s.projekt.punkte.map((x) => x.id))
      return alleSchritte(s.projekt.aufgaben[0]?.schritte ?? []).some(
        (x: SchrittT) => x.typ === 'pickplace' && x.aufnahme !== x.ablage && da.has(x.aufnahme) && da.has(x.ablage),
      )
    },
  },
  { id: 'simulieren', titel: 'Simulieren', wie: 'Schritt 4 öffnen und mit der Leertaste abspielen. Es muss «Keine Fehler» stehen.', schritt: 3, erledigt: (s) => s.simuliert },
  {
    id: 'ausfuehren', titel: 'Ausführen, simuliert', schritt: 0,
    wie: 'In Schritt 1 mit «Simulation (ohne Arduino)» verbinden und referenzieren, Schritt 4 kurz öffnen, dann in Schritt 5 starten.',
    erledigt: (s) => s.ausgefuehrt,
  },
]
