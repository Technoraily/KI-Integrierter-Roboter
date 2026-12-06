import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js'
import { ConvexGeometry } from 'three/examples/jsm/geometries/ConvexGeometry.js'
import { profil, grenzzustand, type Grenzzustand } from '../core/robot/profil'

// Welt: z nach oben, Ursprung = J1-Achse auf der Tischfläche, Einheit mm (Planung 10.2a).
// Kette wie software/roboterarm/kinematik.py:
// Rz(q1)·T(H)·Ry(q2)·T(L1)·Ry(q3)·Rz(q4)·T(L2)·Ry(q5)·T(L3)·Rz(q6)
// Der Arm besteht vorerst aus Grundkörpern; die Längen stimmen, die Dicken sind Platzhalter.

const FARBE_NAHE = 0xd6ad3e // entspricht --warnung
const FARBE_GRENZE = 0xd65a3c // entspricht --fehler

/** Stilrichtungen zur Auswahl (Gestaltungsentscheid offen, 06.12.2026). */
export type Stil = 'typenschild' | 'ruhig' | 'facette' | 'instrument' | 'werkplan'

interface StilDaten {
  segmente: number // Ecken der Zylinder
  flach: boolean // Facetten sichtbar (flatShading)
  arm: number
  gelenke: number[] // Grundfarbe je Gelenk J1…J6
  kanten: number | null // Kantenlinien wie in einer Zeichnung
  rasterFein: [number, number] // Farbe, Deckkraft
  rasterGrob: [number, number]
  reichweite: { farbe: number; gestrichelt: boolean; teilung: boolean } | null
  punkteRaster: boolean
  schalen?: boolean // Low-Poly-Schalen wie V6 statt Grundkörper
}

const STILE: Record<Stil, StilDaten> = {
  // Richtung «Typenschild» (docs/app/gestaltung-recherche.md): der Arm wie gedruckt (weisse Facettenschalen,
  // schwarze Kanten, dunkler Fuss, rote Ringe), heller ISA-101-Grund, Farbe sonst nur bei Abweichung.
  typenschild: {
    segmente: 8, flach: true, arm: 0xf2f1ee, gelenke: [0xf2f1ee, 0xf2f1ee, 0xf2f1ee, 0xf2f1ee, 0xf2f1ee, 0x2c2c2e], kanten: 0x1f1f21,
    rasterFein: [0x8d9096, 0.35], rasterGrob: [0x5f6268, 0.55], reichweite: { farbe: 0x6b6e74, gestrichelt: false, teilung: true }, punkteRaster: false,
    schalen: true,
  },
  ruhig: {
    segmente: 40, flach: false, arm: 0xa3a29d, gelenke: Array(6).fill(0x6f6e6a), kanten: null,
    rasterFein: [0x5a5751, 0.35], rasterGrob: [0x8a847a, 0.55], reichweite: null, punkteRaster: false,
  },
  // Low-Poly wie die Schalen des Arms (Gestaltung V4/V6): Facetten, Gelenkkappen in Signal-Orange
  facette: {
    segmente: 8, flach: true, arm: 0xb4b1aa, gelenke: Array(6).fill(0xd9822b), kanten: null,
    rasterFein: [0x5a5751, 0.25], rasterGrob: [0x8a847a, 0.45], reichweite: { farbe: 0xd9822b, gestrichelt: true, teilung: false }, punkteRaster: false,
  },
  // Messgerät: jedes Gelenk hat seine Farbe, in 3D und in der Liste gleich
  instrument: {
    segmente: 48, flach: false, arm: 0xc9c7c1, gelenke: [0x4fa3a5, 0x5b8fd6, 0x6fb36f, 0xc9a77c, 0x8aa1b1, 0xc48aa8], kanten: null,
    rasterFein: [0x5a5751, 0.0], rasterGrob: [0x8a847a, 0.3], reichweite: { farbe: 0x8a847a, gestrichelt: false, teilung: true }, punkteRaster: true,
  },
  // Technische Zeichnung: helle Körper mit dunklen Kanten, blaues Raster, Massring
  werkplan: {
    segmente: 32, flach: false, arm: 0xdfe4ea, gelenke: Array(6).fill(0xb9c3cf), kanten: 0x1b2a3a,
    rasterFein: [0x6d8fb3, 0.25], rasterGrob: [0x9ab8d8, 0.5], reichweite: { farbe: 0xd9822b, gestrichelt: false, teilung: true }, punkteRaster: false,
  },
}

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
  private ziehtGriff = false
  /** 3D-Griff: Zielpunkt beim Ziehen (mm, Welt), null beim Loslassen */
  onGriff: (p: [number, number, number] | null) => void = () => {}

  private st: StilDaten
  private gelenkFarbe: number[] = []

  constructor(private behaelter: HTMLElement, canvas: HTMLCanvasElement, stil: Stil = 'ruhig') {
    this.st = STILE[stil]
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

    this.beobachter = new ResizeObserver(() => this.groesse())
    this.beobachter.observe(behaelter)
    this.groesse()
  }

  private bauUmgebung() {
    // Weisse Schalen brauchen mehr Grundlicht, sonst wirken sie grau
    this.szene.add(this.st.schalen ? new THREE.HemisphereLight(0xffffff, 0x9c9a94, 3.2) : new THREE.HemisphereLight(0xf4f1ea, 0x6a665e, 2.4))
    if (this.st.schalen) {
      const fuell = new THREE.DirectionalLight(0xffffff, 0.9)
      fuell.position.set(-900, 700, 600)
      this.szene.add(fuell)
    }
    const sonne = new THREE.DirectionalLight(0xffffff, 2.2)
    sonne.position.set(600, -900, 1400)
    sonne.castShadow = true
    sonne.shadow.mapSize.set(2048, 2048)
    const s = sonne.shadow.camera as THREE.OrthographicCamera
    s.left = -800; s.right = 800; s.top = 800; s.bottom = -800; s.near = 100; s.far = 4000
    this.szene.add(sonne)

    // Tischraster: 50-mm-Felder, alle 250 mm kräftiger, 1000 × 1000 mm.
    const st = this.st
    if (st.rasterFein[1] > 0) {
      const fein = new THREE.GridHelper(1000, 20, st.rasterFein[0], st.rasterFein[0])
      fein.rotation.x = Math.PI / 2
      ;(fein.material as THREE.Material).transparent = true
      ;(fein.material as THREE.Material).opacity = st.rasterFein[1]
      this.szene.add(fein)
    }
    const grob = new THREE.GridHelper(1000, 4, st.rasterGrob[0], st.rasterGrob[0])
    grob.rotation.x = Math.PI / 2
    grob.position.z = 0.1
    ;(grob.material as THREE.Material).transparent = true
    ;(grob.material as THREE.Material).opacity = st.rasterGrob[1]
    this.szene.add(grob)

    if (st.punkteRaster) {
      // Punkte alle 50 mm statt feiner Linien
      const pos: number[] = []
      for (let x = -500; x <= 500; x += 50) for (let y = -500; y <= 500; y += 50) pos.push(x, y, 0.2)
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
      this.szene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0x8a847a, size: 2.5, sizeAttenuation: false })))
    }

    if (st.reichweite) {
      // Reichweite des Flansches um die J1-Achse: L_oberarm + L_unterarm + L_hand
      const m = profil.masse_mm
      const r = m.l_oberarm + m.l_unterarm + m.l_hand
      const kreis = new THREE.BufferGeometry().setFromPoints(
        Array.from({ length: 181 }, (_, i) => new THREE.Vector3(r * Math.cos((i / 180) * Math.PI * 2), r * Math.sin((i / 180) * Math.PI * 2), 0.4)),
      )
      const lmat = st.reichweite.gestrichelt
        ? new THREE.LineDashedMaterial({ color: st.reichweite.farbe, dashSize: 14, gapSize: 9 })
        : new THREE.LineBasicMaterial({ color: st.reichweite.farbe })
      const linie = new THREE.Line(kreis, lmat)
      linie.computeLineDistances()
      this.szene.add(linie)
      if (st.reichweite.teilung) {
        // Teilstriche alle 10°, alle 30° länger
        const pts: THREE.Vector3[] = []
        for (let w = 0; w < 360; w += 10) {
          const a = (w * Math.PI) / 180
          const l = w % 30 === 0 ? 22 : 10
          pts.push(new THREE.Vector3(r * Math.cos(a), r * Math.sin(a), 0.4), new THREE.Vector3((r - l) * Math.cos(a), (r - l) * Math.sin(a), 0.4))
        }
        this.szene.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: st.reichweite.farbe })))
      }
    }

    const boden = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.22 }))
    boden.receiveShadow = true
    this.szene.add(boden)

    // Weltachsen klein am Ursprung: x rot, y grün, z blau (übliche CAD-Farben)
    const achsen = new THREE.AxesHelper(80)
    achsen.position.z = 0.2
    this.szene.add(achsen)
  }

  private bauArm() {
    if (this.st.schalen) return this.bauSchalenArm()
    const m = profil.masse_mm
    const st = this.st
    // Mit Kantenlinien: Flächen leicht nach hinten versetzen, sonst verdecken sie die Linien
    const mat = (farbe: number) =>
      new THREE.MeshStandardMaterial({
        color: farbe, roughness: 0.8, metalness: 0, flatShading: st.flach,
        polygonOffset: st.kanten !== null, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
      })
    const petg = mat(st.arm)
    const neuGelenkMat = () => {
      const i = this.gelenkMat.length
      const m2 = mat(st.gelenke[i])
      this.gelenkFarbe.push(st.gelenke[i])
      this.gelenkMat.push(m2)
      return m2
    }
    const kanten = (k: THREE.Mesh) => {
      if (st.kanten !== null) k.add(new THREE.LineSegments(new THREE.EdgesGeometry(k.geometry, 20), new THREE.LineBasicMaterial({ color: st.kanten })))
      return k
    }
    const zylinderZ = (r: number, h: number, ma: THREE.Material, z0 = 0) => {
      const k = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, st.segmente), ma)
      k.rotation.x = Math.PI / 2 // three-Zylinder steht in y; hier in z
      k.position.z = z0 + h / 2
      k.castShadow = true
      return kanten(k)
    }
    const zylinderY = (r: number, l: number, ma: THREE.Material) => {
      const k = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, st.segmente), ma)
      k.castShadow = true
      return kanten(k)
    }
    const quader = (bx: number, by: number, bz: number, ma: THREE.Material, z0 = 0) => {
      const k = new THREE.Mesh(new THREE.BoxGeometry(bx, by, bz), ma)
      k.position.z = z0 + bz / 2
      k.castShadow = true
      return kanten(k)
    }

    // Fester Unterbau
    const basis = zylinderZ(85, 70, petg)
    basis.receiveShadow = true
    this.szene.add(basis)

    // J1 dreht um z
    const j1 = new THREE.Group()
    this.szene.add(j1)
    j1.add(zylinderZ(80, 14, neuGelenkMat(), 70))
    j1.add(quader(110, 120, m.h_schulter - 84, petg, 84))

    // J2 auf Höhe H dreht um y
    const j2 = new THREE.Group()
    j2.position.z = m.h_schulter
    j1.add(j2)
    j2.add(zylinderY(52, 150, neuGelenkMat()))
    j2.add(quader(64, 70, m.l_oberarm, petg))

    // J3 dreht um y, J4 direkt danach um z
    const j3 = new THREE.Group()
    j3.position.z = m.l_oberarm
    j2.add(j3)
    j3.add(zylinderY(40, 96, neuGelenkMat()))
    const j4 = new THREE.Group()
    j3.add(j4)
    j4.add(zylinderZ(34, 14, neuGelenkMat(), 30))
    j4.add(zylinderZ(30, m.l_unterarm - 44, petg, 44))

    // J5 in der Handgelenkmitte dreht um y
    const j5 = new THREE.Group()
    j5.position.z = m.l_unterarm
    j4.add(j5)
    j5.add(zylinderY(27, 66, neuGelenkMat()))
    j5.add(zylinderZ(24, m.l_hand - 12, petg))

    // J6 am Ende der Hand dreht um z
    const j6 = new THREE.Group()
    j6.position.z = m.l_hand
    j5.add(j6)
    j6.add(zylinderZ(26, 12, neuGelenkMat(), -12))

    this.flansch = new THREE.Group()
    j6.add(this.flansch)
    const tcpAchsen = new THREE.AxesHelper(45)
    this.flansch.add(tcpAchsen)

    this.gelenke = [j1, j2, j3, j4, j5, j6]
  }

  /**
   * Arm aus facettierten Schalen nach dem Vorbild der V6-Hülle (cad/renders/schulter_v6_ganzer_arm.png).
   * Vorläufig: Formen aus achteckigen Schnitten, bis die echten Netze aus Fusion kommen. Längen aus dem Profil.
   */
  private bauSchalenArm() {
    const m = profil.masse_mm
    const st = this.st
    const WEISS = 0xf2f1ee
    const DUNKEL = 0x2c2c2e
    const ROT = 0xb02a2e
    const mat = (farbe: number) =>
      new THREE.MeshStandardMaterial({ color: farbe, roughness: 0.85, metalness: 0, flatShading: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })
    const weiss = mat(WEISS)
    const dunkel = mat(DUNKEL)
    const rot = mat(ROT)
    const kantenMat = new THREE.LineBasicMaterial({ color: st.kanten ?? 0x1f1f21 })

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
      const g = mat(st.gelenke[i])
      this.gelenkFarbe.push(st.gelenke[i])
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
    const kantenMat = new THREE.LineBasicMaterial({ color: this.st.kanten ?? 0x1f1f21 })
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
    this.griffSteuerung.dispose()
    this.steuerung.dispose()
    this.renderer.dispose()
  }
}
