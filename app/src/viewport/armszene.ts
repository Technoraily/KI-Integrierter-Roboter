import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js'
import { ConvexGeometry } from 'three/examples/jsm/geometries/ConvexGeometry.js'
import { profil, grenzzustand, type Grenzzustand } from '../core/robot/profil'
import { ZellenAnsicht, stlGeometrie } from './zellenansicht'
import type { Werkzeugprofil } from '../core/robot/werkzeuge'
import type { ProjektT } from '../core/project/schema'

// Welt: z nach oben, Ursprung = J1-Achse auf der Tischfläche, Einheit mm (Planung 10.2a).
// Kette wie software/roboterarm/kinematik.py:
// Rz(q1)·T(H)·Ry(q2)·T(L1)·Ry(q3)·Rz(q4)·T(L2)·Ry(q5)·T(L3)·Rz(q6)
// Der Arm kommt aus Fusion (public/modelle/kira6.*); fehlt die Datei, steht ein facettierter Platzhalter da.

const FARBE_NAHE = 0xd6ad3e // entspricht --warnung
const FARBE_GRENZE = 0xd65a3c // entspricht --fehler

/** Farben der Umgebung; der Arm bleibt in beiden Fassungen gleich (wie gedruckt). */
interface Umgebung {
  rasterFein: [number, number] // Farbe, Deckkraft
  rasterGrob: [number, number]
  reichweite: number
}
const HELL: Umgebung = { rasterFein: [0x8d9096, 0.35], rasterGrob: [0x5f6268, 0.55], reichweite: 0x6b6e74 }
const DUNKEL: Umgebung = { rasterFein: [0x6c6f75, 0.35], rasterGrob: [0x9a9da3, 0.5], reichweite: 0x9a9da3 }
const KANTEN = 0x1f1f21
const ARM_WEISS = 0xf2f1ee
const ARM_DUNKEL = 0x2c2c2e

export type Ansicht = 'iso' | 'vorn' | 'seite' | 'oben'

export class ArmSzene {
  private renderer: THREE.WebGLRenderer
  private szene = new THREE.Scene()
  private kamera: THREE.PerspectiveCamera
  private steuerung: OrbitControls
  private gelenke: THREE.Group[] = []
  private gelenkMat: THREE.MeshStandardMaterial[] = []
  private flansch = new THREE.Group()
  private beobachter: ResizeObserver
  private bildAngefordert = false
  private griff = new THREE.Object3D()
  private griffSteuerung: TransformControls
  /** Zelle (M4) und Griffe zum Verschieben/Drehen von Objekten im Schritt «Aufbauen» */
  readonly zelle = new ZellenAnsicht()
  private objektSteuerung: TransformControls
  private ziehtObjekt = false
  private bearbeiten = false
  private auswahl: string | null = null
  private druck: { x: number; y: number } | null = null
  private griffZuletzt = 0
  onAuswahl: (id: string | null) => void = () => {}
  /** Klick auf eine Fläche im Modus «Punkt setzen» (Programmieren) */
  onFlaeche: (id: string | null, punkt: number[], normale: number[]) => void = () => {}
  private flaechenModus = false
  private bahnGruppe = new THREE.Group()
  onObjektGezogen: (id: string, xyz: [number, number, number], rz: number) => void = () => {}
  private ziehtGriff = false
  /** 3D-Griff: Zielpunkt beim Ziehen (mm, Welt), null beim Loslassen */
  onGriff: (p: [number, number, number] | null) => void = () => {}

  private gelenkFarbe: number[] = []
  private rasterMat: { fein: THREE.LineBasicMaterial; grob: THREE.LineBasicMaterial; ring: THREE.LineBasicMaterial[] } | null = null
  private dunkelAbfrage = window.matchMedia('(prefers-color-scheme: dark)')
  private farbwechsel = () => this.umgebungsfarben()

  constructor(private behaelter: HTMLElement, canvas: HTMLCanvasElement) {
    const gl = canvas.getContext('webgl2', { antialias: true, alpha: true })
    if (!gl) throw new Error('webgl2')
    this.renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true, alpha: true })
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = THREE.PCFShadowMap

    this.kamera = new THREE.PerspectiveCamera(32, 1, 5, 20000)
    this.kamera.up.set(0, 0, 1)
    this.steuerung = new OrbitControls(this.kamera, canvas)
    this.steuerung.target.set(0, 0, 260)
    this.steuerung.enableDamping = false
    this.steuerung.addEventListener('change', () => this.zeichnen())
    this.ansicht('iso')

    this.bauUmgebung()
    this.bauArm()

    // 3D-Griff am Flansch: nur Verschieben, Drehen folgt später
    this.szene.add(this.griff)
    this.griffSteuerung = new TransformControls(this.kamera, canvas)
    this.griffSteuerung.setMode('translate')
    this.griffSteuerung.setSize(0.7)
    this.griffSteuerung.attach(this.griff)
    this.szene.add(this.griffSteuerung.getHelper())
    this.griffSteuerung.addEventListener('change', () => this.zeichnen())
    this.griffSteuerung.addEventListener('dragging-changed', (e) => {
      this.ziehtGriff = Boolean(e.value)
      this.steuerung.enabled = !this.ziehtGriff
      if (!this.ziehtGriff) {
        this.onGriff(null)
        this.griffAufFlansch()
      }
    })
    this.griffSteuerung.addEventListener('objectChange', () => {
      if (this.ziehtGriff) this.onGriff([this.griff.position.x, this.griff.position.y, this.griff.position.z])
    })

    // Objekt-Griffe: Fangen auf 1 mm und 5° (Planung 6.1)
    this.szene.add(this.zelle.gruppe)
    this.objektSteuerung = new TransformControls(this.kamera, canvas)
    this.objektSteuerung.setSize(0.8)
    this.objektSteuerung.setTranslationSnap(1)
    this.objektSteuerung.setRotationSnap(THREE.MathUtils.degToRad(5))
    this.objektSteuerung.setSpace('world')
    this.szene.add(this.objektSteuerung.getHelper())
    this.objektSteuerung.addEventListener('change', () => {
      if (this.ziehtObjekt) this.zelle.rahmenNachfuehren()
      this.zeichnen()
    })
    this.objektSteuerung.addEventListener('dragging-changed', (e) => {
      this.ziehtObjekt = Boolean(e.value)
      this.steuerung.enabled = !this.ziehtObjekt
      // Der Griff hört vor uns auf pointerdown/-up: Zeitpunkt merken, damit der Klick nicht als Auswahl zählt
      this.griffZuletzt = performance.now()
      const o = this.objektSteuerung.object
      if (!this.ziehtObjekt && o?.userData.id) {
        const p = o.position
        const r = (v: number) => Math.round(v * 1000) / 1000
        this.onObjektGezogen(o.userData.id as string, [r(p.x), r(p.y), r(p.z)], r(THREE.MathUtils.radToDeg(o.rotation.z)))
      }
    })
    canvas.addEventListener('pointerdown', this.drueckt)
    canvas.addEventListener('pointerup', this.loslassen)

    this.beobachter = new ResizeObserver(() => this.groesse())
    this.beobachter.observe(behaelter)
    this.groesse()
  }

  private bauUmgebung() {
    // Weisse Schalen brauchen viel Grundlicht, sonst wirken sie grau
    this.szene.add(new THREE.HemisphereLight(0xffffff, 0x9c9a94, 3.2))
    const fuell = new THREE.DirectionalLight(0xffffff, 0.9)
    fuell.position.set(-900, 700, 600)
    this.szene.add(fuell)
    const sonne = new THREE.DirectionalLight(0xffffff, 2.2)
    sonne.position.set(600, -900, 1400)
    sonne.castShadow = true
    sonne.shadow.mapSize.set(2048, 2048)
    const s = sonne.shadow.camera as THREE.OrthographicCamera
    s.left = -800; s.right = 800; s.top = 800; s.bottom = -800; s.near = 100; s.far = 4000
    this.szene.add(sonne)

    // Tischraster: 50-mm-Felder, alle 250 mm kräftiger, 1000 × 1000 mm
    const fein = new THREE.GridHelper(1000, 20)
    fein.rotation.x = Math.PI / 2
    const grob = new THREE.GridHelper(1000, 4)
    grob.rotation.x = Math.PI / 2
    grob.position.z = 0.1
    this.szene.add(fein, grob)

    // Reichweite des Flansches um die J1-Achse (L_oberarm + L_unterarm + L_hand) mit Teilung alle 10°
    const m = profil.masse_mm
    const r = m.l_oberarm + m.l_unterarm + m.l_hand
    const kreis = new THREE.BufferGeometry().setFromPoints(
      Array.from({ length: 181 }, (_, i) => new THREE.Vector3(r * Math.cos((i / 180) * Math.PI * 2), r * Math.sin((i / 180) * Math.PI * 2), 0.4)),
    )
    const ringMat = new THREE.LineBasicMaterial()
    this.szene.add(new THREE.Line(kreis, ringMat))
    const pts: THREE.Vector3[] = []
    for (let w = 0; w < 360; w += 10) {
      const a = (w * Math.PI) / 180
      const l = w % 30 === 0 ? 22 : 10
      pts.push(new THREE.Vector3(r * Math.cos(a), r * Math.sin(a), 0.4), new THREE.Vector3((r - l) * Math.cos(a), (r - l) * Math.sin(a), 0.4))
    }
    const teilMat = new THREE.LineBasicMaterial()
    this.szene.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), teilMat))

    this.rasterMat = { fein: fein.material as THREE.LineBasicMaterial, grob: grob.material as THREE.LineBasicMaterial, ring: [ringMat, teilMat] }
    this.umgebungsfarben()
    this.dunkelAbfrage.addEventListener('change', this.farbwechsel)

    const boden = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.22 }))
    boden.receiveShadow = true
    boden.position.z = -0.6 // knapp unter der Tischplatte (zellenansicht.ts), sonst flackert es
    this.szene.add(boden)

    // Weltachsen klein am Ursprung: x rot, y grün, z blau (übliche CAD-Farben)
    const achsen = new THREE.AxesHelper(80)
    achsen.position.z = 0.2
    this.szene.add(achsen)
  }

  /** Raster und Reichweitenring passend zu Hell/Dunkel des Betriebssystems. */
  private umgebungsfarben() {
    if (!this.rasterMat) return
    const u = this.dunkelAbfrage.matches ? DUNKEL : HELL
    const setze = (ma: THREE.LineBasicMaterial, farbe: number, deck = 1) => {
      ma.color.setHex(farbe)
      ma.vertexColors = false
      ma.transparent = deck < 1
      ma.opacity = deck
      ma.needsUpdate = true
    }
    setze(this.rasterMat.fein, u.rasterFein[0], u.rasterFein[1])
    setze(this.rasterMat.grob, u.rasterGrob[0], u.rasterGrob[1])
    for (const ma of this.rasterMat.ring) setze(ma, u.reichweite)
    this.zeichnen()
  }

  private bauArm() {
    this.bauSchalenArm()
  }

  /**
   * Arm aus facettierten Schalen nach dem Vorbild der V6-Hülle (cad/renders/schulter_v6_ganzer_arm.png).
   * Vorläufig: Formen aus achteckigen Schnitten, bis die echten Netze aus Fusion kommen. Längen aus dem Profil.
   */
  private bauSchalenArm() {
    const m = profil.masse_mm
    const WEISS = ARM_WEISS
    const DUNKEL = ARM_DUNKEL
    const ROT = 0xb02a2e
    const GELENKE = [WEISS, WEISS, WEISS, WEISS, WEISS, DUNKEL]
    const mat = (farbe: number) =>
      new THREE.MeshStandardMaterial({ color: farbe, roughness: 0.85, metalness: 0, flatShading: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })
    const weiss = mat(WEISS)
    const dunkel = mat(DUNKEL)
    const rot = mat(ROT)
    const kantenMat = new THREE.LineBasicMaterial({ color: KANTEN })

    // Achteckiger Schnitt quer zur Gliedachse z (rx, ry Halbachsen) bzw. quer zu y für Gelenknaben
    const schnittZ = (z: number, rx: number, ry: number) =>
      Array.from({ length: 8 }, (_, i) => {
        const a = (i / 8) * Math.PI * 2 + Math.PI / 8
        return new THREE.Vector3(rx * Math.cos(a), ry * Math.sin(a), z)
      })
    const schnittY = (y: number, r: number) =>
      Array.from({ length: 8 }, (_, i) => {
        const a = (i / 8) * Math.PI * 2 + Math.PI / 8
        return new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a))
      })
    const huelle = (punkte: THREE.Vector3[], ma: THREE.Material) => {
      const k = new THREE.Mesh(new ConvexGeometry(punkte), ma)
      k.castShadow = true
      k.receiveShadow = true
      k.add(new THREE.LineSegments(new THREE.EdgesGeometry(k.geometry, 12), kantenMat))
      return k
    }
    const gelenkMat = (i: number) => {
      const g = mat(GELENKE[i])
      this.gelenkFarbe.push(GELENKE[i])
      this.gelenkMat.push(g)
      return g
    }
    // Gelenknabe quer (Achse y): Schale mit Fasen, dunkle Deckel aussen
    const nabe = (r: number, b: number, ma: THREE.Material) => {
      const n = new THREE.Group()
      n.add(huelle([...schnittY(-b / 2, r * 0.84), ...schnittY(-b / 2 + 8, r), ...schnittY(b / 2 - 8, r), ...schnittY(b / 2, r * 0.84)], ma))
      for (const s of [-1, 1]) n.add(huelle([...schnittY(s * (b / 2 - 1), r * 0.7), ...schnittY(s * (b / 2 + 4), r * 0.6)], dunkel))
      return n
    }

    // Fester Fuss: dunkles Achteck, roter Ring als Trennfuge zum Drehteil J1
    this.szene.add(huelle([...schnittZ(0, 98, 98), ...schnittZ(60, 98, 98), ...schnittZ(66, 92, 92)], dunkel))
    this.szene.add(huelle([...schnittZ(66, 92, 92), ...schnittZ(72, 92, 92)], rot))

    const j1 = new THREE.Group()
    this.szene.add(j1)
    j1.add(huelle([...schnittZ(72, 88, 88), ...schnittZ(84, 84, 84)], gelenkMat(0)))
    // Säule: verjüngt sich zur Schulter, leicht nach hinten versetzt wie die V6-Wangen
    j1.add(huelle([...schnittZ(84, 66, 74), ...schnittZ(130, 58, 70), ...schnittZ(m.h_schulter - 30, 46, 64)], weiss))

    const j2 = new THREE.Group()
    j2.position.z = m.h_schulter
    j1.add(j2)
    j2.add(nabe(54, 150, gelenkMat(1)))
    j2.add(huelle([...schnittZ(20, 40, 50), ...schnittZ(70, 38, 50), ...schnittZ(m.l_oberarm - 40, 30, 42), ...schnittZ(m.l_oberarm - 10, 28, 40)], weiss))

    const j3 = new THREE.Group()
    j3.position.z = m.l_oberarm
    j2.add(j3)
    j3.add(nabe(42, 110, gelenkMat(2)))
    const j4 = new THREE.Group()
    j3.add(j4)
    j4.add(huelle([...schnittZ(34, 34, 34), ...schnittZ(46, 34, 34)], gelenkMat(3)))
    j4.add(huelle([...schnittZ(46, 32, 34), ...schnittZ(110, 28, 30), ...schnittZ(m.l_unterarm - 30, 24, 26)], weiss))

    const j5 = new THREE.Group()
    j5.position.z = m.l_unterarm
    j4.add(j5)
    j5.add(nabe(29, 70, gelenkMat(4)))
    j5.add(huelle([...schnittZ(18, 23, 23), ...schnittZ(m.l_hand - 16, 20, 20)], weiss))

    const j6 = new THREE.Group()
    j6.position.z = m.l_hand
    j5.add(j6)
    // Flansch wie gedruckt: roter Ring, dunkle Scheibe (ISO 9409-1, Lochkreis 31,5 mm)
    j6.add(huelle([...schnittZ(-16, 25, 25), ...schnittZ(-9, 25, 25)], rot))
    j6.add(huelle([...schnittZ(-9, 23, 23), ...schnittZ(0, 21, 21)], gelenkMat(5)))

    this.flansch = new THREE.Group()
    j6.add(this.flansch)
    this.flansch.add(new THREE.AxesHelper(45))
    this.gelenke = [j1, j2, j3, j4, j5, j6]
    void this.ladeModell()
  }

  /**
   * Echte Schalen aus Fusion (public/modelle/kira6.json + .bin, erzeugt aus dem Dokument «J2 Arm»).
   * Ersetzt die Platzhalter, sobald geladen; fehlt die Datei, bleiben sie stehen.
   */
  private async ladeModell() {
    let meta: { teile: { glied: number; farbe: [number, number, number]; pos: [number, number]; idx: [number, number] }[] }
    let bin: ArrayBuffer
    try {
      const basis = import.meta.env.BASE_URL + 'modelle/kira6'
      const [a, b] = await Promise.all([fetch(basis + '.json'), fetch(basis + '.bin')])
      if (!a.ok || !b.ok) return
      meta = await a.json()
      bin = await b.arrayBuffer()
    } catch {
      return
    }
    const eltern = [this.szene as THREE.Object3D, ...this.gelenke]
    // Platzhalter entfernen (alles ausser Untergruppen und Flansch)
    for (const e of eltern) {
      for (const k of [...e.children]) if (k instanceof THREE.Mesh) e.remove(k)
    }
    const kantenMat = new THREE.LineBasicMaterial({ color: KANTEN })
    const neueGelenkMat: (THREE.MeshStandardMaterial | null)[] = Array(6).fill(null)
    const neueFarbe: number[] = Array(6).fill(0)
    for (const teil of meta.teile) {
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(bin, teil.pos[0], teil.pos[1]), 3))
      g.setIndex(new THREE.BufferAttribute(new Uint32Array(bin, teil.idx[0], teil.idx[1]), 1))
      const farbe = new THREE.Color(teil.farbe[0] / 255, teil.farbe[1] / 255, teil.farbe[2] / 255).getHex()
      const hell = teil.farbe[0] > 200 && teil.farbe[2] > 200
      const ma = new THREE.MeshStandardMaterial({ color: farbe, roughness: 0.85, flatShading: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })
      const k = new THREE.Mesh(g, ma)
      k.castShadow = true
      k.receiveShadow = true
      k.add(new THREE.LineSegments(new THREE.EdgesGeometry(g, 25), kantenMat))
      eltern[teil.glied].add(k)
      // Grenzanzeige: die weissen Schalen des Glieds färben sich (sonst das grösste Teil)
      const i = teil.glied - 1
      if (i >= 0 && (hell || !neueGelenkMat[i])) {
        neueGelenkMat[i] = ma
        neueFarbe[i] = farbe
      }
    }
    neueGelenkMat.forEach((ma, i) => {
      if (ma) {
        this.gelenkMat[i] = ma
        this.gelenkFarbe[i] = neueFarbe[i]
      }
    })
    this.setzeWinkel(this.gelenke.map((g, i) => THREE.MathUtils.radToDeg(profil.gelenke[i].achse === 'y' ? g.rotation.y : g.rotation.z)))
  }

  /** Werkzeug am Flansch (Profil aus robots/werkzeuge), null = blanker Flansch. */
  private werkzeugGruppe = new THREE.Group()
  private werkzeugId: string | null = null
  /** lage = Flanschlage (Welt, 4×4) im Ständer; ohne lage hängt das Werkzeug am Flansch. */
  async setzeWerkzeug(w: Werkzeugprofil | null, lage: number[][] | null = null) {
    // Ort wechseln ohne neu zu laden
    if ((w?.id ?? null) === this.werkzeugId) {
      this.werkzeugOrt(lage)
      return
    }
    this.werkzeugId = w?.id ?? null
    this.werkzeugGruppe.parent?.remove(this.werkzeugGruppe)
    this.werkzeugGruppe = new THREE.Group()
    this.werkzeugOrt(lage)
    if (!w) return
    const gruppe = this.werkzeugGruppe
    const kanten = new THREE.LineBasicMaterial({ color: KANTEN })
    for (const m of w.modelle) {
      try {
        const r = await fetch(import.meta.env.BASE_URL + m.datei)
        if (!r.ok) continue
        const { geo } = stlGeometrie(await r.arrayBuffer())
        const k = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: m.farbe, roughness: 0.8, flatShading: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }))
        k.castShadow = true
        k.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), kanten))
        if (gruppe === this.werkzeugGruppe) gruppe.add(k)
      } catch {
        /* Modell fehlt: Werkzeug zählt trotzdem für die Kollision */
      }
    }
    this.zeichnen()
  }

  private werkzeugOrt(lage: number[][] | null) {
    const g = this.werkzeugGruppe
    const ziel = lage ? this.szene : this.flansch
    if (g.parent !== ziel) {
      g.parent?.remove(g)
      ziel.add(g)
    }
    if (lage) {
      g.matrixAutoUpdate = false
      const m = lage
      g.matrix.set(m[0][0], m[0][1], m[0][2], m[0][3], m[1][0], m[1][1], m[1][2], m[1][3], m[2][0], m[2][1], m[2][2], m[2][3], 0, 0, 0, 1)
      g.matrixWorldNeedsUpdate = true
    } else {
      g.matrixAutoUpdate = true
      g.matrix.identity()
      g.position.set(0, 0, 0)
      g.rotation.set(0, 0, 0)
      g.updateMatrix()
    }
    this.zeichnen()
  }

  /** Winkel in Grad, Reihenfolge J1…J6. */
  setzeWinkel(q: number[]) {
    q.forEach((w, i) => {
      const g = profil.gelenke[i]
      const rad = THREE.MathUtils.degToRad(w)
      const grp = this.gelenke[i]
      grp.rotation.set(0, g.achse === 'y' ? rad : 0, g.achse === 'z' ? rad : 0)
      const zustand: Grenzzustand = grenzzustand(g, w)
      this.gelenkMat[i].color.setHex(
        zustand === 'grenze' ? FARBE_GRENZE : zustand === 'nahe' ? FARBE_NAHE : this.gelenkFarbe[i],
      )
    })
    if (!this.ziehtGriff) this.griffAufFlansch()
    this.zeichnen()
  }

  private griffAufFlansch() {
    this.szene.updateMatrixWorld(true)
    this.flansch.getWorldPosition(this.griff.position)
  }

  private punkteGruppe = new THREE.Group()

  /** Gespeicherte Punkte als kleine Achsenkreuze (x rot, y grün, z blau), Matrix je Punkt (mm, Welt). Der gewählte ist grösser. */
  setzePunkte(lagen: number[][][], gewaehlt = -1) {
    if (!this.punkteGruppe.parent) this.szene.add(this.punkteGruppe)
    for (const k of [...this.punkteGruppe.children]) {
      this.punkteGruppe.remove(k)
      ;(k as THREE.AxesHelper).dispose()
    }
    for (const [i, m] of lagen.entries()) {
      const kreuz = new THREE.AxesHelper(i === gewaehlt ? 60 : 30)
      kreuz.matrixAutoUpdate = false
      kreuz.matrix.set(...(m.flat() as [number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number]))
      this.punkteGruppe.add(kreuz)
    }
    this.zeichnen()
  }

  /**
   * Zelle zeichnen. bearbeiten = Schritt «Aufbauen»: Objekte per Klick wählen, Griffe am gewählten Objekt,
   * der Flansch-Griff ist dann ausgeblendet.
   */
  setzeZelle(zelle: ProjektT['zelle'], dateien: ReadonlyMap<string, ArrayBuffer>, auswahl: string | null, bearbeiten: boolean) {
    if (this.ziehtObjekt) return // während des Ziehens nicht neu bauen
    this.zelle.aktualisiere(zelle, dateien, bearbeiten ? auswahl : null)
    this.zelle.setzeLagen(this.teilLagen)
    this.bearbeiten = bearbeiten
    this.auswahl = auswahl
    const ziel = bearbeiten && auswahl ? this.zelle.teil(auswahl) : undefined
    const istTisch = ziel && zelle.objekte.find((o) => o.id === auswahl)?.typ === 'tisch'
    if (ziel && !istTisch) this.objektSteuerung.attach(ziel)
    else this.objektSteuerung.detach()
    this.armGriffZeigen()
  }

  /** Flansch-Griff aus (Schritt «Simulieren»: der Arm zeigt dort die Simulation, Ziehen hätte keine sichtbare Wirkung). */
  private armGriffAus = false
  setzeArmGriff(an: boolean) {
    this.armGriffAus = !an
    this.armGriffZeigen()
  }
  private armGriffZeigen() {
    const an = !this.bearbeiten && !this.armGriffAus
    this.griffSteuerung.enabled = an
    this.griffSteuerung.getHelper().visible = an
    this.zeichnen()
  }

  /** Griff verschiebt (x, y, z) oder dreht (nur um die Hochachse z). */
  setzeGriffModus(modus: 'translate' | 'rotate') {
    this.objektSteuerung.setMode(modus)
    this.objektSteuerung.showX = modus === 'translate'
    this.objektSteuerung.showY = modus === 'translate'
    this.zeichnen()
  }

  private drueckt = (e: PointerEvent) => {
    this.druck = { x: e.clientX, y: e.clientY }
  }

  private loslassen = (e: PointerEvent) => {
    const d = this.druck
    this.druck = null
    if (!d || e.button !== 0 || (!this.bearbeiten && !this.flaechenModus)) return
    if (this.ziehtObjekt || this.objektSteuerung.dragging || performance.now() - this.griffZuletzt < 300) return
    if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 4) return // war ein Drehen der Ansicht
    const rect = this.renderer.domElement.getBoundingClientRect()
    const ndc = new THREE.Vector2(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1)
    const strahl = new THREE.Raycaster()
    strahl.setFromCamera(ndc, this.kamera)
    if (this.flaechenModus) {
      const f = this.zelle.flaeche(strahl)
      if (f) this.onFlaeche(f.id, f.punkt, f.normale)
      else {
        // Kein Objekt getroffen: Schnitt mit der Tischebene z = 0
        const t = new THREE.Vector3()
        if (strahl.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 0, 1), 0), t)) this.onFlaeche(null, [t.x, t.y, 0].map((v) => Math.round(v * 10) / 10), [0, 0, 1])
      }
      return
    }
    const id = this.zelle.treffer(strahl)
    if (id !== this.auswahl) this.onAuswahl(id)
  }

  /**
   * Bahnlinien des Programms (Planung 5.3): Gelenkfahrt gestrichelt (der Flansch fährt dabei keine
   * Gerade), Linearfahrt durchgezogen; Linien des gewählten Schritts dunkel.
   */
  setzeBahn(stuecke: { a: number[]; b: number[]; art: 'ptp' | 'linear'; gewaehlt: boolean }[]) {
    if (!this.bahnGruppe.parent) this.szene.add(this.bahnGruppe)
    for (const k of [...this.bahnGruppe.children]) {
      this.bahnGruppe.remove(k)
      const l = k as THREE.Line
      l.geometry.dispose()
      ;(l.material as THREE.Material).dispose()
    }
    for (const s of stuecke) {
      const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...s.a), new THREE.Vector3(...s.b)])
      const farbe = s.gewaehlt ? 0x1f1f21 : 0x6f6d68
      const mat = s.art === 'ptp'
        ? new THREE.LineDashedMaterial({ color: farbe, dashSize: 8, gapSize: 6, transparent: !s.gewaehlt, opacity: 0.8 })
        : new THREE.LineBasicMaterial({ color: farbe, transparent: !s.gewaehlt, opacity: 0.8 })
      const l = new THREE.Line(geo, mat)
      if (s.art === 'ptp') l.computeLineDistances()
      this.bahnGruppe.add(l)
    }
    this.zeichnen()
  }

  /** Simulation: Bahn des Flansches als eine Linie, eingefärbt nach Zustand (0 ok, 1 Warnung, 2 Fehler). */
  setzeSimBahn(punkte: [number, number, number][], zustand: number[]) {
    this.setzeBahn([])
    if (punkte.length < 2) return
    const farben = [new THREE.Color(0x3c3c3f), new THREE.Color(0xd9a400), new THREE.Color(0xc8312a)]
    const pos = new Float32Array(punkte.length * 3)
    const col = new Float32Array(punkte.length * 3)
    punkte.forEach((p, i) => {
      pos.set(p, i * 3)
      const c = farben[zustand[i] ?? 0]
      col.set([c.r, c.g, c.b], i * 3)
    })
    const geo = new THREE.BufferGeometry()
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3))
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3))
    this.bahnGruppe.add(new THREE.Line(geo, new THREE.LineBasicMaterial({ vertexColors: true })))
    this.zeichnen()
  }

  private teilLagen: [string, number[][]][] = []
  /** Simulation: gegriffene und abgelegte Teile an ihre Lage zum Zeitpunkt setzen. */
  setzeTeilLagen(lagen: [string, number[][]][]) {
    this.teilLagen = lagen
    this.zelle.setzeLagen(lagen)
    this.zeichnen()
  }

  /** Klick in 3D setzt einen Punkt auf die getroffene Fläche (statt Objekte zu wählen). */
  setzeFlaechenModus(an: boolean) {
    this.flaechenModus = an
    this.renderer.domElement.style.cursor = an ? 'crosshair' : ''
  }

  /** Lage des Flansches in Weltkoordinaten, mm. */
  flanschLage(): [number, number, number] {
    this.szene.updateMatrixWorld(true)
    const v = new THREE.Vector3()
    this.flansch.getWorldPosition(v)
    return [v.x, v.y, v.z]
  }

  ansicht(a: Ansicht) {
    const ziel = new THREE.Vector3(0, 0, 260)
    const pos: Record<Ansicht, [number, number, number]> = {
      iso: [1150, -1150, 850],
      vorn: [1800, 0, 300],
      seite: [0, -1800, 300],
      oben: [0, -1, 2000],
    }
    this.kamera.position.set(...pos[a])
    this.steuerung.target.copy(ziel)
    this.steuerung.update()
    this.zeichnen()
  }

  private groesse() {
    const b = this.behaelter.clientWidth
    const h = this.behaelter.clientHeight
    if (!b || !h) return
    this.renderer.setSize(b, h, false)
    this.kamera.aspect = b / h
    this.kamera.updateProjectionMatrix()
    this.zeichnen()
  }

  /** Zeichnet nur bei Bedarf, nicht 60-mal pro Sekunde im Leerlauf. */
  zeichnen() {
    if (this.bildAngefordert) return
    this.bildAngefordert = true
    requestAnimationFrame(() => {
      this.bildAngefordert = false
      this.renderer.render(this.szene, this.kamera)
    })
  }

  grafikInfo(): string {
    const gl = this.renderer.getContext()
    const ext = gl.getExtension('WEBGL_debug_renderer_info')
    const name = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)
    return `WebGL2 · ${String(name).replace(/^ANGLE \((.*)\)$/, '$1')}`
  }

  aufraeumen() {
    this.beobachter.disconnect()
    this.dunkelAbfrage.removeEventListener('change', this.farbwechsel)
    this.griffSteuerung.dispose()
    this.objektSteuerung.dispose()
    this.renderer.domElement.removeEventListener('pointerdown', this.drueckt)
    this.renderer.domElement.removeEventListener('pointerup', this.loslassen)
    this.steuerung.dispose()
    this.renderer.dispose()
  }
}
