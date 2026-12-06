/**
 * Projektdatei projekt.json (Planung 11.2), Schema 1.
 * Einheiten immer mm und Grad. Ursprung = J1-Achse auf der Tischfläche (Planung 10.2a).
 * Zod prüft beim Laden; die TypeScript-Typen kommen aus demselben Schema.
 */
import { z } from 'zod'

export const AKTUELLES_SCHEMA = 1

const zahl = z.number().finite()
const vek3 = z.tuple([zahl, zahl, zahl])
/** Lage: Position in mm, Drehung als rx, ry, rz in Grad mit R = Rz · Ry · Rx (Planung 10.2a). */
export const Lage = z.object({ xyz: vek3, rpy: vek3 })
const id = z.string().regex(/^[a-z]+_[a-z0-9]+$/, 'ID wie p_a7')

export const Zweig = z.object({
  schulter: z.enum(['vorn', 'hinten']),
  ellbogen: z.enum(['oben', 'unten']),
  hand: z.enum(['normal', 'gekippt']),
})

export const Objekt = z.object({
  id,
  name: z.string().optional(),
  typ: z.enum(['tisch', 'box', 'zylinder', 'modell']),
  lage: Lage,
  groesse: vek3.optional(),
  datei: z.string().optional(),
  kollision: z.boolean().optional(),
})

export const Zone = z.object({
  id,
  art: z.enum(['verboten', 'langsam']),
  box: z.tuple([vek3, vek3]),
})

export const Werkzeug = z.object({
  id,
  profil: z.string(),
  name: z.string(),
  tcp: Lage,
  masse_kg: zahl.nonnegative(),
  weg_mm: z.tuple([zahl, zahl]).optional(),
})

export const Punkt = z.object({
  id,
  name: z.string().min(1),
  /** Bezug: Objekt-ID, sonst Welt */
  bezug: id.optional(),
  lage: Lage,
  zweig: Zweig,
})

export type SchrittT =
  | { id: string; typ: 'pickplace'; aufnahme: string; ablage: string; anfahrhoehe_mm: number }
  | { id: string; typ: 'fahren'; ziel: string; art: 'ptp' | 'linear' }
  | { id: string; typ: 'warten'; s: number }
  | { id: string; typ: 'wiederholen'; anzahl: number; schritte: SchrittT[] }

export const Schritt: z.ZodType<SchrittT> = z.lazy(() =>
  z.discriminatedUnion('typ', [
    z.object({ id: z.string(), typ: z.literal('pickplace'), aufnahme: id, ablage: id, anfahrhoehe_mm: zahl.nonnegative() }),
    z.object({ id: z.string(), typ: z.literal('fahren'), ziel: id, art: z.enum(['ptp', 'linear']) }),
    z.object({ id: z.string(), typ: z.literal('warten'), s: zahl.nonnegative() }),
    z.object({ id: z.string(), typ: z.literal('wiederholen'), anzahl: z.number().int().positive(), schritte: z.array(Schritt) }),
  ]),
)

export const Aufgabe = z.object({
  id,
  name: z.string(),
  werkzeug: id.optional(),
  schritte: z.array(Schritt),
})

export const Projekt = z.object({
  schema: z.literal(AKTUELLES_SCHEMA),
  roboter: z.string(),
  name: z.string().min(1),
  zelle: z.object({ objekte: z.array(Objekt), zonen: z.array(Zone) }),
  werkzeuge: z.array(Werkzeug),
  punkte: z.array(Punkt),
  aufgaben: z.array(Aufgabe),
})

export type ProjektT = z.infer<typeof Projekt>
export type PunktT = z.infer<typeof Punkt>
export type ZweigT = z.infer<typeof Zweig>
export type LageT = z.infer<typeof Lage>

export function leeresProjekt(name = 'Neues Projekt', roboter = 'kira6'): ProjektT {
  return {
    schema: AKTUELLES_SCHEMA,
    roboter,
    name,
    zelle: { objekte: [], zonen: [] },
    werkzeuge: [],
    punkte: [],
    aufgaben: [{ id: 'a_1', name: 'Hauptprogramm', schritte: [] }],
  }
}
