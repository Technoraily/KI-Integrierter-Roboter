/**
 * Zelle in 3D (M4): Tisch, Box, Zylinder, Modelle (STL) und Schutzzonen.
 * Jedes Objekt ist eine Gruppe mit Ursprung in der Mitte der Grundfläche (Planung 11.2),
 * gedreht mit R = Rz · Ry · Rx (three.js-Reihenfolge «ZYX»).
 */
import * as THREE from 'three'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import type { ProjektT, ObjektT, ZoneT } from '../core/project/schema'
import { STANDARDFARBE, paletteTeile, zoneMitte } from '../core/zelle/zelle'

const KANTE = 0x1f1f21
const ZONE_FARBE = { verboten: 0xc8312a, langsam: 0xd9a400 } as const
/** Tischplatte: Oberfläche knapp unter z = 0, damit Raster und Objekte nicht flackern */
const TISCH_DICKE = 20
const TISCH_OBEN = -0.3
const KANTEN_BIS = 60_000 // Modelle mit mehr Dreiecken ohne Kantenlinien (sonst unruhig und langsam)

interface ModellGeo {
  quelle: ArrayBuffer
  geo: THREE.BufferGeometry
  /** grösste Ausdehnung in Dateieinheiten */
  ausdehnung: number
  dreiecke: number
}

const loader = new STLLoader()

/** STL lesen, auf Mitte der Grundfläche schieben. Wirft bei kaputter Datei. */
export function stlGeometrie(daten: ArrayBuffer): { geo: THREE.BufferGeometry; ausdehnung: number; masse: [number, number, number]; dreiecke: number } {
  const geo = loader.parse(daten)
  const anzahl = geo.getAttribute('position')?.count ?? 0
  if (anzahl < 3) throw new Error('Die Datei enthält keine Dreiecke.')
  geo.computeBoundingBox()
  const b = geo.boundingBox!
  geo.translate(-(b.min.x + b.max.x) / 2, -(b.min.y + b.max.y) / 2, -b.min.z)
  const g = new THREE.Vector3()
  b.getSize(g)
  // Normalen immer selbst rechnen: manche Programme schreiben «facet normal 0 0 0», dann wäre das Modell schwarz
  geo.computeVertexNormals()
  return { geo, ausdehnung: Math.max(g.x, g.y, g.z), masse: [g.x, g.y, g.z], dreiecke: anzahl / 3 }
}

export class ZellenAnsicht {
  readonly gruppe = new THREE.Group()
  private teile = new Map<string, THREE.Group>()
  private modelle = new Map<string, ModellGeo>()
  private auswahlRahmen: THREE.BoxHelper | null = null

  /** Netz-Infos eines geladenen Modells (für Meldungen beim Import). */
  modellInfo(datei: string): { ausdehnung: number; dreiecke: number } | null {
    const m = this.modelle.get(datei)
    return m ? { ausdehnung: m.ausdehnung, dreiecke: m.dreiecke } : null
  }

  teil(id: string): THREE.Group | undefined {
    return this.teile.get(id)
  }

  /** Simulation: Objekte vorübergehend an andere Weltlagen setzen (gegriffen oder abgelegt). Leer = alle zurück. */
  setzeLagen(lagen: [string, number[][]][]) {
    const neu = new Map(lagen)
    for (const [id, g] of this.teile) {
      const m = neu.get(id)
      if (m) {
        g.matrixAutoUpdate = false
        g.matrix.set(m[0][0], m[0][1], m[0][2], m[0][3], m[1][0], m[1][1], m[1][2], m[1][3], m[2][0], m[2][1], m[2][2], m[2][3], 0, 0, 0, 1)
        g.matrixWorldNeedsUpdate = true
      } else if (!g.matrixAutoUpdate) {
        g.matrixAutoUpdate = true
        g.updateMatrix()
      }
    }
  }

  aktualisiere(zelle: ProjektT['zelle'], dateien: ReadonlyMap<string, ArrayBuffer>, auswahl: string | null) {
    for (const g of this.teile.values()) {
      this.gruppe.remove(g)
      g.traverse((k) => {
        const m = k as THREE.Mesh
        if (m.geometry && !m.userData.geteilt) m.geometry.dispose()
        if (m.material) (Array.isArray(m.material) ? m.material : [m.material]).forEach((x) => x.dispose())
      })
    }
    this.teile.clear()
    if (this.auswahlRahmen) {
      this.gruppe.remove(this.auswahlRahmen)
      this.auswahlRahmen.dispose()
      this.auswahlRahmen = null
    }

    for (const o of zelle.objekte) this.neu(o.id, this.objekt(o, dateien), o.lage.xyz, o.lage.rpy)
    for (const z of zelle.zonen) {
      const { xyz } = zoneMitte(z)
      this.neu(z.id, this.zone(z), xyz, [0, 0, 0])
    }

    // nicht mehr benutzte Modelle freigeben
    const benutzt = new Set(zelle.objekte.map((o) => o.datei))
    for (const [d, m] of this.modelle) if (!benutzt.has(d)) { m.geo.dispose(); this.modelle.delete(d) }

    const g = auswahl ? this.teile.get(auswahl) : undefined
    if (g) {
      this.gruppe.updateMatrixWorld(true)
      this.auswahlRahmen = new THREE.BoxHelper(g, KANTE)
      ;(this.auswahlRahmen.material as THREE.LineBasicMaterial).depthTest = false
      this.auswahlRahmen.renderOrder = 2
      this.gruppe.add(this.auswahlRahmen)
    }
  }

  /** Auswahlrahmen nach dem Ziehen nachführen. */
  rahmenNachfuehren() {
    this.auswahlRahmen?.update()
  }

  /** ID des Objekts unter dem Zeiger, sonst null. Zonen nur, wenn kein Objekt davor liegt. */
  treffer(strahl: THREE.Raycaster): string | null {
    const liste = strahl.intersectObjects([...this.teile.values()], true).filter((t) => (t.object as THREE.Mesh).isMesh)
    return (liste[0]?.object.userData.id as string | undefined) ?? null
  }

  /** Fläche unter dem Zeiger (ohne Schutzzonen): Objekt-ID, Punkt und Flächennormale in Weltkoordinaten. */
  flaeche(strahl: THREE.Raycaster): { id: string; punkt: number[]; normale: number[] } | null {
    const teile = [...this.teile.values()].filter((g) => !String(g.userData.id).startsWith('z_'))
    const t = strahl.intersectObjects(teile, true).find((x) => (x.object as THREE.Mesh).isMesh && x.face)
    if (!t || !t.face) return null
    const n = t.face.normal.clone().transformDirection(t.object.matrixWorld)
    const r = (v: number) => Math.round(v * 10) / 10
    return { id: t.object.userData.id as string, punkt: [r(t.point.x), r(t.point.y), r(t.point.z)], normale: [n.x, n.y, n.z] }
  }

  private neu(id: string, inhalt: THREE.Object3D[], xyz: number[], rpy: number[]) {
    const g = new THREE.Group()
    g.position.set(xyz[0], xyz[1], xyz[2])
    g.rotation.set(...(rpy.map((w) => THREE.MathUtils.degToRad(w)) as [number, number, number]), 'ZYX')
    g.userData.id = id
    for (const k of inhalt) {
      k.userData.id = id
      g.add(k)
    }
    this.teile.set(id, g)
    this.gruppe.add(g)
  }

  private koerper(geo: THREE.BufferGeometry, farbe: string, kanten = true, geteilt = false): THREE.Object3D[] {
    const mat = new THREE.MeshStandardMaterial({ color: farbe, roughness: 0.8, metalness: 0, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })
    const m = new THREE.Mesh(geo, mat)
    m.castShadow = true
    m.receiveShadow = true
    m.userData.geteilt = geteilt
    const teile: THREE.Object3D[] = [m]
    if (kanten) {
      const k = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), new THREE.LineBasicMaterial({ color: KANTE, transparent: true, opacity: 0.55 }))
      teile.push(k)
    }
    return teile
  }

  private objekt(o: ObjektT, dateien: ReadonlyMap<string, ArrayBuffer>): THREE.Object3D[] {
    const farbe = o.farbe ?? STANDARDFARBE[o.typ]
    const [a, b, c] = o.groesse ?? [50, 50, 50]
    switch (o.typ) {
      case 'tisch': {
        const geo = new THREE.BoxGeometry(a, b, TISCH_DICKE).translate(0, 0, TISCH_OBEN - TISCH_DICKE / 2)
        const t = this.koerper(geo, farbe)
        t[0].castShadow = false
        return t
      }
      case 'box':
        return this.koerper(new THREE.BoxGeometry(a, b, c).translate(0, 0, c / 2), farbe)
      case 'palette': {
        const holz: THREE.BufferGeometry[] = []
        const ware: THREE.Object3D[] = []
        for (const s of paletteTeile([a, b, c])) {
          const gr = [0, 1, 2].map((i) => s.max[i] - s.min[i]) as [number, number, number]
          const geo = new THREE.BoxGeometry(...gr).translate(...([0, 1, 2].map((i) => (s.min[i] + s.max[i]) / 2) as [number, number, number]))
          if (s.holz) holz.push(geo)
          else ware.push(...this.koerper(geo, farbe))
        }
        return [...holz.flatMap((g) => this.koerper(g, '#b8925c')), ...ware]
      }
      case 'zylinder': {
        const geo = new THREE.CylinderGeometry(1, 1, 1, 40).rotateX(Math.PI / 2).translate(0, 0, 0.5).scale(a / 2, b / 2, c)
        return this.koerper(geo, farbe)
      }
      case 'modell': {
        const m = o.datei ? this.modellGeo(o.datei, dateien) : null
        if (!m) {
          // Datei fehlt (z. B. nach Wiederherstellung): Platzhalter-Würfel aus Linien
          const geo = new THREE.BoxGeometry(50, 50, 50).translate(0, 0, 25)
          const k = new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineDashedMaterial({ color: KANTE, dashSize: 6, gapSize: 4 }))
          k.computeLineDistances()
          const unsichtbar = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ visible: false }))
          return [unsichtbar, k]
        }
        const teile = this.koerper(m.geo, farbe, m.dreiecke <= KANTEN_BIS, true)
        const s = o.skala ?? 1
        for (const t of teile) t.scale.setScalar(s)
        return teile
      }
    }
  }

  private modellGeo(datei: string, dateien: ReadonlyMap<string, ArrayBuffer>): ModellGeo | null {
    const quelle = dateien.get(datei)
    if (!quelle) return null
    const alt = this.modelle.get(datei)
    if (alt && alt.quelle === quelle) return alt
    try {
      const { geo, ausdehnung, dreiecke } = stlGeometrie(quelle)
      const m = { quelle, geo, ausdehnung, dreiecke }
      alt?.geo.dispose()
      this.modelle.set(datei, m)
      return m
    } catch {
      return null
    }
  }

  private zone(z: ZoneT): THREE.Object3D[] {
    const { groesse } = zoneMitte(z)
    const geo = new THREE.BoxGeometry(...groesse).translate(0, 0, groesse[2] / 2)
    const farbe = ZONE_FARBE[z.art]
    const flaeche = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: farbe, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }))
    flaeche.renderOrder = 1
    const kante = new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineBasicMaterial({ color: farbe }))
    return [flaeche, kante]
  }
}
