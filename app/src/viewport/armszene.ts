import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js'
import { profil, grenzzustand, type Grenzzustand } from '../core/robot/profil'

// Welt: z nach oben, Ursprung = J1-Achse auf der Tischfläche, Einheit mm (Planung 10.2a).
// Kette wie software/roboterarm/kinematik.py:
// Rz(q1)·T(H)·Ry(q2)·T(L1)·Ry(q3)·Rz(q4)·T(L2)·Ry(q5)·T(L3)·Rz(q6)
// Der Arm besteht vorerst aus Grundkörpern; die Längen stimmen, die Dicken sind Platzhalter.

const FARBE_PETG = 0xa3a29d
const FARBE_GELENK = 0x6f6e6a
const FARBE_NAHE = 0xd6ad3e // entspricht --warnung
const FARBE_GRENZE = 0xd65a3c // entspricht --fehler

function material(farbe: number) {
  return new THREE.MeshStandardMaterial({ color: farbe, roughness: 0.82, metalness: 0.0 })
}

function zylinderZ(r: number, h: number, mat: THREE.Material, z0 = 0) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40), mat)
  m.rotation.x = Math.PI / 2 // three-Zylinder steht in y; hier in z
  m.position.z = z0 + h / 2
  m.castShadow = true
  return m
}

function zylinderY(r: number, l: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, 40), mat)
  m.castShadow = true
  return m
}

function quader(bx: number, by: number, bz: number, mat: THREE.Material, z0 = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(bx, by, bz), mat)
  m.position.z = z0 + bz / 2
  m.castShadow = true
  return m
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

  constructor(private behaelter: HTMLElement, canvas: HTMLCanvasElement) {
    const gl = canvas.getContext('webgl2', { antialias: true, alpha: true })
    if (!gl) throw new Error('webgl2')
    this.renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true, alpha: true })
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap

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
    this.szene.add(new THREE.HemisphereLight(0xf4f1ea, 0x6a665e, 2.4))
    const sonne = new THREE.DirectionalLight(0xffffff, 2.2)
    sonne.position.set(600, -900, 1400)
    sonne.castShadow = true
    sonne.shadow.mapSize.set(2048, 2048)
    const s = sonne.shadow.camera as THREE.OrthographicCamera
    s.left = -800; s.right = 800; s.top = 800; s.bottom = -800; s.near = 100; s.far = 4000
    this.szene.add(sonne)

    // Tischraster: 50-mm-Felder, alle 250 mm kräftiger, 1000 × 1000 mm.
    const fein = new THREE.GridHelper(1000, 20, 0x777169, 0x5a5751)
    fein.rotation.x = Math.PI / 2
    ;(fein.material as THREE.Material).transparent = true
    ;(fein.material as THREE.Material).opacity = 0.35
    this.szene.add(fein)
    const grob = new THREE.GridHelper(1000, 4, 0x8a847a, 0x8a847a)
    grob.rotation.x = Math.PI / 2
    grob.position.z = 0.1
    ;(grob.material as THREE.Material).transparent = true
    ;(grob.material as THREE.Material).opacity = 0.55
    this.szene.add(grob)

    const boden = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.22 }))
    boden.receiveShadow = true
    this.szene.add(boden)

    // Weltachsen klein am Ursprung: x rot, y grün, z blau (übliche CAD-Farben)
    const achsen = new THREE.AxesHelper(80)
    achsen.position.z = 0.2
    this.szene.add(achsen)
  }

  private bauArm() {
    const m = profil.masse_mm
    const petg = material(FARBE_PETG)
    const neuGelenkMat = () => {
      const mat = material(FARBE_GELENK)
      this.gelenkMat.push(mat)
      return mat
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

  /** Winkel in Grad, Reihenfolge J1…J6. */
  setzeWinkel(q: number[]) {
    q.forEach((w, i) => {
      const g = profil.gelenke[i]
      const rad = THREE.MathUtils.degToRad(w)
      const grp = this.gelenke[i]
      grp.rotation.set(0, g.achse === 'y' ? rad : 0, g.achse === 'z' ? rad : 0)
      const zustand: Grenzzustand = grenzzustand(g, w)
      this.gelenkMat[i].color.setHex(
        zustand === 'grenze' ? FARBE_GRENZE : zustand === 'nahe' ? FARBE_NAHE : FARBE_GELENK,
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
