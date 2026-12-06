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
  /** Masse in kg (für die Lastprüfung); fehlt sie, gilt ein Schätzwert je Typ */
  masse_kg: zahl.nonnegative().optional(),
  typ: z.enum(['tisch', 'box', 'zylinder', 'palette', 'modell']),
  lage: Lage,
  groesse: vek3.optional(),
  datei: z.string().optional(),
  /** Modell: Faktor von der Dateieinheit auf mm (1 = mm, 1000 = Meter) */
  skala: zahl.positive().optional(),
  /** Anzeigefarbe als #rrggbb */
  farbe: z.string().regex(/^#[0-9a-f]{6}$/i).optional(),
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

export type Tempo = 'langsam' | 'normal' | 'schnell'
export type SchrittT =
  | { id: string; typ: 'pickplace'; aufnahme: string; ablage: string; anfahrhoehe_mm: number; hub_mm?: number; tempo?: Tempo }
  | { id: string; typ: 'fahren'; ziel: string; art: 'ptp' | 'linear'; tempo?: Tempo }
  | { id: string; typ: 'greifer'; aktion: 'oeffnen' | 'schliessen' }
  /** Werkzeugwechsel am Ständer: platz = Flanschlage im angedockten Zustand, profil = robots/werkzeuge/<profil>.json */
  | { id: string; typ: 'werkzeug'; aktion: 'aufnehmen' | 'ablegen'; platz: string; profil: string; anfahrt_mm?: number }
  | { id: string; typ: 'warten'; s: number }
  | { id: string; typ: 'wiederholen'; anzahl: number; schritte: SchrittT[] }

const tempo = z.enum(['langsam', 'normal', 'schnell'])
export const Schritt: z.ZodType<SchrittT> = z.lazy(() =>
  z.discriminatedUnion('typ', [
    z.object({ id: z.string(), typ: z.literal('pickplace'), aufnahme: id, ablage: id, anfahrhoehe_mm: zahl.nonnegative(), hub_mm: zahl.nonnegative().optional(), tempo: tempo.optional() }),
    z.object({ id: z.string(), typ: z.literal('werkzeug'), aktion: z.enum(['aufnehmen', 'ablegen']), platz: id, profil: z.string().min(1), anfahrt_mm: zahl.nonnegative().optional() }),
    z.object({ id: z.string(), typ: z.literal('fahren'), ziel: id, art: z.enum(['ptp', 'linear']), tempo: tempo.optional() }),
    z.object({ id: z.string(), typ: z.literal('greifer'), aktion: z.enum(['oeffnen', 'schliessen']) }),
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
export type ObjektT = z.infer<typeof Objekt>
export type ZoneT = z.infer<typeof Zone>

export function leeresProjekt(name = 'Neues Projekt', roboter = 'kira6'): ProjektT {
  return {
    schema: AKTUELLES_SCHEMA,
    roboter,
    name,
    // Tisch voreingestellt (Planung 6.1): 600 × 400 mm, Mitte 150 mm vor der J1-Achse, Oberfläche z = 0
    zelle: { objekte: [{ id: 'o_tisch', name: 'Tisch', typ: 'tisch', lage: { xyz: [150, 0, 0], rpy: [0, 0, 0] }, groesse: [600, 400, 0] }], zonen: [] },
    werkzeuge: [],
    punkte: [],
    aufgaben: [{ id: 'a_1', name: 'Hauptprogramm', schritte: [] }],
  }
}
